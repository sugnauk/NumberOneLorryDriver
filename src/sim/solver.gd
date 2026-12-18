extends RefCounted
## Deterministic puzzle solver.
##
## Two strategies, chosen automatically:
##
## * lazy (default) - constraint search driven by the simulation itself.
##   The simulator asks the solver about each cell it inspects. Undecided
##   cells are branched on: empty, holding cargo of a behavioural *class*
##   (crate, east arrow, phase-0 crate...), or, for cargo with identity
##   (parcels, wheeled crates, delivery cargo) a concrete placement. The
##   simulation is replayed after each decision. Cells the inspection never
##   looks at are never enumerated. At each winning inspection an exact-cover
##   packing check confirms the real cargo can realise the chosen classes
##   (failing inspections only get a capacity check: they feed statistics).
##
## * brute - enumerates every legal arrangement and simulates it. Used when
##   cargo moves during the inspection (conveyor belts) and as a cross-check
##   in the regression tests.
##
## Results: complete, classes (distinct winning inspections), wins, samples
## (one replayable placement list per class), min_turns, fail_reasons,
## difficulty estimate.

const Level = preload("res://src/sim/level.gd")
const Simulator = preload("res://src/sim/simulator.gd")

var L          # original level
var SL         # solver level: original + proxy pieces
var mov: Array[int] = []
var cands: Array = []          # per movable piece: [{place, keys, support, min, cls}]
var type_of: Array[int] = []   # movable k -> type id (identical pieces share it)
var type_rep: Array[int] = []  # type id -> first movable k
var type_count: Array[int] = []
var by_first: Array = []       # type id -> {min key: [cand idx]}
var identity: Array[bool] = [] # movable k -> needs concrete placement
var cls_proxy: Array[int] = [] # class id -> proxy piece index in SL
var cls_names: Array[String] = []
var occ := PackedInt32Array()
var empty := PackedByteArray()
var virt := PackedInt32Array()
var required := PackedInt32Array()
var pending := -1
var lazy_place: Array = []
var chosen: Array = []
var chosen_idx: Array = []
var same_as_prev: Array = []
var node_limit := 2000000
var time_limit_ms := 0         # 0 = no limit; otherwise the search stops (incomplete) after this long
var _deadline := 0
var _pack_calls := 0
var _pack_memo := {}           # failed packing states of the current leaf
var _pack_span := -1           # widest key range of any candidate placement
var _must_suffix := PackedInt32Array()  # number of must-cover keys at or after each key
var _type_size: Array[int] = []
var nodes := 0
var leaves := 0
var arrangements := 0
var wins := 0
var classes := {}
var fail_reasons := {}
var near_misses := 0
var complete := true
var max_classes := 64
var give_up_classes := 0       # >0: stop (too_many = true) once more classes than this are found
var too_many := false
var stop_at_first := false
var mode := "auto"
var pack_sample: Array = []
var stride := 0
var nkeys := 0
var impossible := false


func _init(level) -> void:
	L = level
	mov = L.movable_indices()
	stride = L.w * L.h
	nkeys = stride * Level.MAX_LAYERS
	occ.resize(nkeys)
	occ.fill(0)
	for i in range(L.pieces.size()):
		var p: Dictionary = L.pieces[i]
		if p.fixed:
			for c in L.cells_of(i, p.place):
				for l in range(int(p.place.layer), int(p.place.layer) + int(p.height)):
					occ[l * stride + c.y * L.w + c.x] += 1
	var raised := false
	for v in L.floor_h:
		raised = raised or v > 0
	var stacking := bool(L.goals.get("stacking", false))
	var layers := [0, 1] if (stacking or raised) else [0]
	var cls_index := {}
	var proxies := []
	for k in range(mov.size()):
		var i: int = mov[k]
		var piece: Dictionary = L.pieces[i]
		var ident: bool = piece.kind in ["parcel", "wheel"] or int(piece.deliver) > 0
		identity.append(ident)
		var list := []
		var seen := {}
		for layer in layers:
			for rot in range(4):
				var shape: Array = L.shapes[i][rot]
				for y in range(L.h):
					for x in range(L.w):
						var pl := {"x": x, "y": y, "rot": rot, "layer": layer}
						var keys := PackedInt32Array()
						var ok := true
						for off in shape:
							var c: Vector2i = Vector2i(x, y) + off
							if not L.in_bounds(c) or not L.cargo_allowed(i, c, layer):
								ok = false
								break
							for l in range(layer, layer + int(piece.height)):
								keys.append(l * stride + c.y * L.w + c.x)
						if not ok:
							continue
						keys.sort()
						var sig := str(keys)
						var cname := _class_name(piece, rot)
						if piece.kind == "arrow":
							sig += cname
						if seen.has(sig):
							continue
						seen[sig] = true
						var cid := -1
						if not ident:
							if not cls_index.has(cname):
								cls_index[cname] = cls_names.size()
								cls_names.append(cname)
								var proxy := {"shape": [[0, 0]], "kind": piece.kind, "fixed": true, "proxy": true,
									"at": [-50, -50], "rot": rot, "dir": piece.dir, "phase": piece.phase,
									"solid": piece.solid_start}
								if piece.kind == "toggle":
									proxy["group"] = L.groups[piece.group]
								proxies.append(proxy)
							cid = cls_index[cname]
						list.append({"place": pl, "keys": keys, "support": _support_keys(i, pl), "min": keys[0], "cls": cid})
		if list.is_empty():
			impossible = true
		cands.append(list)
		same_as_prev.append(k > 0 and _identical(mov[k - 1], i))
		var t := -1
		for k2 in range(k):
			if _identical(mov[k2], i):
				t = type_of[k2]
				break
		if t < 0:
			t = type_rep.size()
			type_rep.append(k)
			type_count.append(0)
			var m := {}
			for j in range(list.size()):
				var mk: int = list[j].min
				if not m.has(mk):
					m[mk] = []
				m[mk].append(j)
			by_first.append(m)
		type_of.append(t)
		type_count[t] += 1
	# solver level with proxy pieces appended (never placed on the board)
	var d: Dictionary = L.source.duplicate(true)
	var plist: Array = d.get("pieces", []).duplicate(true)
	var base := plist.size()
	for p in proxies:
		plist.append(p)
	d["pieces"] = plist
	SL = Level.from_dict(d)
	for c in range(proxies.size()):
		cls_proxy.append(base + c)
	chosen.resize(mov.size())
	chosen_idx.resize(mov.size())


static func _class_name(piece: Dictionary, rot: int) -> String:
	match piece.kind:
		"arrow":
			return "arrow%d" % Level.arrow_dir(piece, rot)
		"phase":
			return "phase%d" % int(piece.phase)
		"toggle":
			return "toggle%d%s" % [int(piece.group), str(piece.solid_start)]
	return str(piece.kind)


func _identical(a: int, b: int) -> bool:
	var pa: Dictionary = L.pieces[a]
	var pb: Dictionary = L.pieces[b]
	for f in ["kind", "dir", "group", "phase", "deliver", "solid_start", "height"]:
		if pa[f] != pb[f]:
			return false
	return str(L.shapes[a][0]) == str(L.shapes[b][0])


func _support_keys(i: int, pl: Dictionary) -> PackedInt32Array:
	var out := PackedInt32Array()
	var layer := int(pl.layer)
	for c in L.cells_of(i, pl):
		if layer > L.fh(c):
			out.append((layer - 1) * stride + c.y * L.w + c.x)
	return out


## The lazy search assumes cargo never moves once placed. That only fails
## when belts can carry wheeled crates, or turntables can turn an arrow crate;
## those levels use exhaustive (brute force) search instead.
func uses_belts() -> bool:
	var belts := false
	var spins := false
	for t in L.tiles:
		belts = belts or t == Level.BELT
		spins = spins or t == Level.SPIN_CW or t == Level.SPIN_CCW
	for i in range(L.pieces.size()):
		var p: Dictionary = L.pieces[i]
		if p.kind == "magnet":
			return true
		if belts and p.kind == "wheel":
			return true
		if spins and p.kind == "arrow" and L.shapes[i][0].size() == 1:
			return true
	return false


func solve() -> Dictionary:
	var t0 := Time.get_ticks_msec()
	_deadline = t0 + time_limit_ms if time_limit_ms > 0 else 0
	var used := mode
	if used == "auto":
		used = "brute" if uses_belts() else "lazy"
	if not impossible:
		if used == "lazy":
			_lazy_setup()
			_lazy()
		else:
			_dfs(0)
	return {
		"mode": used,
		"complete": complete,
		"too_many": too_many,
		"nodes": nodes,
		"leaves": leaves,
		"arrangements": arrangements,
		"wins": wins,
		"classes": classes.size(),
		"min_turns": _min_turns(),
		"samples": classes.values(),
		"fail_reasons": fail_reasons,
		"near_misses": near_misses,
		"difficulty": estimate_difficulty(),
		"ms": Time.get_ticks_msec() - t0,
	}


func _min_turns() -> int:
	var best := -1
	for c in classes.values():
		if best < 0 or int(c.turns) < best:
			best = int(c.turns)
	return best


func _stop() -> bool:
	if _deadline > 0 and complete and Time.get_ticks_msec() > _deadline:
		complete = false
	return not complete or (stop_at_first and wins > 0)


func _record(s, placements: Array) -> void:
	arrangements += 1
	if s.won:
		wins += 1
		var sig: String = s.signature()
		if not classes.has(sig) and classes.size() < max_classes:
			classes[sig] = {"placements": placements, "turns": s.total_turns, "touched": s.touched.keys()}
			if give_up_classes > 0 and classes.size() > give_up_classes:
				too_many = true
				complete = false
	else:
		var why: String = s.fail
		var cut := why.find(": ")
		if cut >= 0:
			why = why.substr(cut + 2)
		fail_reasons[why] = int(fail_reasons.get(why, 0)) + 1
		if s.unmet_goals().size() == 1:
			near_misses += 1


# --- brute force ---------------------------------------------------------------

func _dfs(k: int) -> void:
	if _stop():
		return
	nodes += 1
	if nodes > node_limit:
		complete = false
		return
	if k == mov.size():
		for kk in range(mov.size()):
			for key in cands[kk][chosen_idx[kk]].support:
				if occ[key] == 0:
					return
		leaves += 1
		var s = Simulator.new(L, chosen, false)
		s.run()
		var copy := []
		for p in chosen:
			copy.append(p.duplicate())
		_record(s, copy)
		return
	var list: Array = cands[k]
	var start := 0
	if same_as_prev[k]:
		start = int(chosen_idx[k - 1]) + 1
	for j in range(start, list.size()):
		var cand: Dictionary = list[j]
		var free := true
		for key in cand.keys:
			if occ[key] != 0:
				free = false
				break
		if not free:
			continue
		for key in cand.keys:
			occ[key] += 1
		chosen[k] = cand.place
		chosen_idx[k] = j
		_dfs(k + 1)
		for key in cand.keys:
			occ[key] -= 1
		if _stop():
			return


# --- lazy constraint search ----------------------------------------------------

var cell_budget := 0                  # cargo cells not yet accounted for
var cls_cover := []                   # key -> [class ids possible there]
var cls_cells := PackedInt32Array()   # cells currently assigned per class
var cls_cap := PackedInt32Array()     # max cells per class over all pieces


func _lazy_setup() -> void:
	empty.resize(nkeys)
	empty.fill(1)
	virt.resize(nkeys)
	virt.fill(-1)
	required.resize(nkeys)
	required.fill(0)
	lazy_place.resize(mov.size())
	lazy_place.fill(null)
	cls_cover.resize(nkeys)
	for key in range(nkeys):
		cls_cover[key] = []
	cls_cells.resize(cls_names.size())
	cls_cells.fill(0)
	cls_cap.resize(cls_names.size())
	cls_cap.fill(0)
	for k in range(mov.size()):
		var seen_cls := {}
		for cand in cands[k]:
			for key in cand.keys:
				empty[key] = 0
				if cand.cls >= 0 and not cls_cover[key].has(cand.cls):
					cls_cover[key].append(cand.cls)
			if cand.cls >= 0:
				seen_cls[cand.cls] = cand.keys.size()
		for c in seen_cls:
			cls_cap[c] += int(seen_cls[c])
		cell_budget += cands[k][0].keys.size()


func _lazy() -> void:
	if _stop():
		return
	nodes += 1
	if nodes > node_limit:
		complete = false
		return
	pending = -1
	var s = Simulator.new(SL, lazy_place, false, self)
	if not s.done:
		s.run()
	if pending < 0:
		_lazy_leaf(s)
		return
	var key := pending
	# option 1: nothing there
	if required[key] == 0:
		empty[key] = 1
		_lazy()
		empty[key] = 0
		if _stop():
			return
	if cell_budget <= 0:
		return
	# option 2: cargo of some behavioural class
	for c in cls_cover[key]:
		if cls_cells[c] >= cls_cap[c]:
			continue
		virt[key] = cls_proxy[c]
		cls_cells[c] += 1
		cell_budget -= 1
		_lazy()
		cell_budget += 1
		cls_cells[c] -= 1
		virt[key] = -1
		if _stop():
			return
	# option 3: a specific piece with identity
	for k in range(mov.size()):
		if not identity[k] or lazy_place[k] != null or (same_as_prev[k] and lazy_place[k - 1] == null):
			continue
		for cand in cands[k]:
			if not (key in cand.keys) or not _fits_lazy(cand):
				continue
			_put(k, cand, true)
			_lazy()
			_put(k, cand, false)
			if _stop():
				return


func _fits_lazy(cand: Dictionary) -> bool:
	for key in cand.keys:
		if occ[key] != 0 or empty[key] != 0 or virt[key] >= 0:
			return false
	for key in cand.support:
		if occ[key] == 0 and empty[key] != 0:
			return false
	return true


func _put(k: int, cand: Dictionary, on: bool) -> void:
	var dlt := 1 if on else -1
	for key in cand.keys:
		occ[key] += dlt
	for key in cand.support:
		required[key] += dlt
	cell_budget -= dlt * cand.keys.size()
	lazy_place[k] = cand.place if on else null


func _lazy_leaf(s) -> void:
	leaves += 1
	var counts := type_count.duplicate()
	var remaining := 0
	for k in range(mov.size()):
		if lazy_place[k] != null:
			counts[type_of[k]] -= 1
		else:
			remaining += cands[k][0].keys.size()
	var avail := 0
	for key in range(nkeys):
		if occ[key] == 0 and empty[key] == 0:
			avail += 1
	if avail < remaining:
		return
	if not s.won:
		# Failures only feed statistics (reasons, near misses, rarity), so they are
		# counted after the cheap capacity check; only wins need the exact packing.
		_record(s, [])
		return
	var placed := lazy_place.duplicate()
	if _pack_span < 0:
		_pack_span = 0
		for per_piece in cands:
			for cand in per_piece:
				var lo := 1 << 30
				var hi := -1
				for key in cand.keys:
					lo = mini(lo, key)
					hi = maxi(hi, key)
				_pack_span = maxi(_pack_span, hi - lo)
	_pack_memo.clear()
	_must_suffix.resize(nkeys + 1)
	_must_suffix[nkeys] = 0
	for key in range(nkeys - 1, -1, -1):
		var m := 1 if (empty[key] == 0 and (virt[key] >= 0 or required[key] > 0)) else 0
		_must_suffix[key] = _must_suffix[key + 1] + m
	if _type_size.is_empty():
		for t in range(type_rep.size()):
			_type_size.append(cands[type_rep[t]][0].keys.size() if not cands[type_rep[t]].is_empty() else 0)
	if avail < remaining or not _pack(0, avail - remaining, counts, placed):
		return
	_record(s, pack_sample)


## Exact-cover style packing over keys in increasing order. At the first
## undecided key either start a piece whose smallest key is this one, or leave
## it empty (spending slack). Cells holding a class proxy must be covered by a
## piece of that class; required (support) cells must be covered.
func _pack(pos: int, slack: int, counts: Array, placed: Array) -> bool:
	_pack_calls += 1
	if _deadline > 0 and (_pack_calls & 1023) == 0 and Time.get_ticks_msec() > _deadline:
		complete = false
	if not complete:
		return false
	var k := pos
	while k < nkeys and (occ[k] != 0 or empty[k] != 0):
		k += 1
	var left := 0
	for c in counts:
		left += c
	if left == 0:
		for key in range(k, nkeys):
			if occ[key] == 0 and empty[key] == 0 and (virt[key] >= 0 or required[key] > 0):
				return false
		pack_sample = []
		for p in placed:
			pack_sample.append(p.duplicate() if p != null else null)
		return true
	if k >= nkeys:
		return false
	# Pieces are anchored at their smallest key, so everything before k is
	# settled and nothing reaches beyond k + span: this window, the slack and
	# the remaining piece counts fully determine whether a packing exists.
	var sig := PackedByteArray()
	sig.resize(_pack_span + 1)
	for o in range(_pack_span + 1):
		var key2 := k + o
		if key2 < nkeys:
			sig[o] = (1 if occ[key2] != 0 else 0) | (2 if empty[key2] != 0 else 0)
	# cells that must be covered cannot outnumber the cargo still to place
	var cells_left := 0
	for t in range(counts.size()):
		cells_left += counts[t] * _type_size[t]
	var covered_must := 0
	for o in range(_pack_span + 1):
		var key3 := k + o
		if key3 < nkeys and occ[key3] != 0 and (virt[key3] >= 0 or required[key3] > 0):
			covered_must += 1
	if _must_suffix[k] - covered_must > cells_left:
		return false
	var memo_key := "%d|%d|%s|%s" % [k, slack, str(counts), sig.hex_encode()]
	if _pack_memo.has(memo_key):
		return false
	var found := _pack_branch(k, slack, counts, placed)
	if not found and complete:
		_pack_memo[memo_key] = true
	return found


func _pack_branch(k: int, slack: int, counts: Array, placed: Array) -> bool:
	var must := virt[k] >= 0 or required[k] > 0
	for t in range(counts.size()):
		if counts[t] <= 0 or not by_first[t].has(k):
			continue
		var rep: int = type_rep[t]
		for j in by_first[t][k]:
			var cand: Dictionary = cands[rep][j]
			var ok := true
			for key in cand.keys:
				if occ[key] != 0 or empty[key] != 0:
					ok = false
					break
				if virt[key] >= 0 and (cand.cls < 0 or cls_proxy[cand.cls] != virt[key]):
					ok = false
					break
			if not ok:
				continue
			for key in cand.support:
				if occ[key] == 0:
					ok = false
					break
			if not ok:
				continue
			for key in cand.keys:
				occ[key] += 1
			counts[t] -= 1
			var slot := _slot_for(t, placed)
			placed[slot] = cand.place
			var res := _pack(k + 1, slack, counts, placed)
			placed[slot] = null
			counts[t] += 1
			for key in cand.keys:
				occ[key] -= 1
			if res:
				return true
	if not must and slack > 0:
		empty[k] = 1
		var res2 := _pack(k + 1, slack - 1, counts, placed)
		empty[k] = 0
		if res2:
			return true
	return false


func _slot_for(t: int, placed: Array) -> int:
	for k in range(mov.size()):
		if type_of[k] == t and placed[k] == null:
			return k
	return -1


## Rough 0-10 difficulty: rarer winning outcomes, larger searches and longer
## programmes score higher. Mathematical rarity is only a hint, not a fun metric.
func estimate_difficulty() -> float:
	if arrangements == 0 or wins == 0:
		return -1.0
	var rarity := log(float(arrangements) / float(wins)) / log(10.0)
	var breadth := log(float(maxi(nodes, 1))) / log(10.0)
	var prog := 0
	for d in L.inspectors:
		prog += d.program.size()
	return snappedf(clampf(rarity * 1.6 + breadth * 0.6 + prog * 0.08 + (L.inspectors.size() - 1) * 0.8, 0.0, 10.0), 0.1)


static func solve_level(level, limit := 2000000) -> Dictionary:
	var s = load("res://src/sim/solver.gd").new(level)
	s.node_limit = limit
	return s.solve()
