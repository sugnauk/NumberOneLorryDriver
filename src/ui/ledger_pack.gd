extends RefCounted
## Packs a set of crate footprints, turned or mirrored, into the most square
## rectangle it can, like a finished game of Tetris. Deterministic: the same
## pieces always give the same picture. Holes are allowed only when the cell
## count cannot fill a near-square rectangle exactly.

const Cargo = preload("res://src/game/cargo.gd")

const NODE_LIMIT := 60000

static var _cache := {}

var W := 0
var H := 0
var grid: PackedInt32Array
var ids: Array = []
var orients: Array = []      # per piece: Array of {cells, sym}
var used: PackedByteArray
var placed: Array = []       # per piece: {sym, offset} or null
var holes := 0
var nodes := 0


## Result: {w, h, pieces: [{id, sym, offset, cells}]}.
static func pack(piece_ids: Array) -> Dictionary:
	var key := ",".join(piece_ids)
	if _cache.has(key):
		return _cache[key]
	var area := 0
	for id in piece_ids:
		area += (Cargo.FOOTPRINTS[Cargo.OBJECTS[id][2]] as Array).size()
	var biggest := 1
	for id in piece_ids:
		for c in Cargo.FOOTPRINTS[Cargo.OBJECTS[id][2]]:
			biggest = maxi(biggest, maxi(c.x, c.y) + 1)
	# candidate rectangles: fewest holes first, then most square, landscape before portrait
	var rects := []
	for h in range(1, area + 1):
		for w in range(h, area + 1):
			if w * h < area or w * h > area + maxi(2, area / 6) or w < biggest:
				continue
			if float(w) / float(h) > 2.2:
				continue
			rects.append(Vector2i(w, h))
	rects.sort_custom(func(a, b):
		var sa: int = a.x * a.y - area + (a.x - a.y) * 2
		var sb: int = b.x * b.y - area + (b.x - b.y) * 2
		return sa < sb or (sa == sb and a.x > b.x))
	var res := {}
	for r in rects:
		var p := new()
		if p._solve(piece_ids, r.x, r.y, r.x * r.y - area):
			res = p._result()
			break
	if res.is_empty():   # never expected; fall back to a row
		res = {"w": area, "h": 1, "pieces": []}
	_cache[key] = res
	return res


func _solve(piece_ids: Array, w: int, h: int, spare: int) -> bool:
	W = w
	H = h
	holes = spare
	ids = piece_ids.duplicate()
	# big pieces first: they are the hard ones to fit late
	ids.sort_custom(func(a, b):
		var na: int = Cargo.FOOTPRINTS[Cargo.OBJECTS[a][2]].size()
		var nb: int = Cargo.FOOTPRINTS[Cargo.OBJECTS[b][2]].size()
		return na > nb or (na == nb and a < b))
	grid = PackedInt32Array()
	grid.resize(W * H)
	grid.fill(-1)
	used = PackedByteArray()
	used.resize(ids.size())
	placed = []
	placed.resize(ids.size())
	orients = []
	for id in ids:
		orients.append(_orients(Cargo.FOOTPRINTS[Cargo.OBJECTS[id][2]]))
	nodes = 0
	return _search(0)


static func _orients(fp: Array) -> Array:
	var out := []
	var seen := {}
	for s in Cargo.SYMS:
		var moved := []
		for c in fp:
			moved.append(Vector2i(s[0] * c.x + s[1] * c.y, s[2] * c.x + s[3] * c.y))
		var mn := Vector2i(999, 999)
		for c in moved:
			mn = Vector2i(mini(mn.x, c.x), mini(mn.y, c.y))
		var norm := []
		for c in moved:
			norm.append(c - mn)
		# row-major order so cells[0] is the anchor that lands on the first free cell
		norm.sort_custom(func(a, b): return a.y < b.y or (a.y == b.y and a.x < b.x))
		var k := str(norm)
		if seen.has(k):
			continue
		seen[k] = true
		out.append({"cells": norm, "sym": s, "shift": -mn})
	return out


func _search(start: int) -> bool:
	nodes += 1
	if nodes > NODE_LIMIT:
		return false
	var at := start
	while at < W * H and grid[at] != -1:
		at += 1
	if at >= W * H:
		for i in range(ids.size()):
			if used[i] == 0:
				return false
		return true
	var ax := at % W
	var ay := at / W
	var tried := {}
	for i in range(ids.size()):
		if used[i] == 1:
			continue
		var fam: String = Cargo.OBJECTS[ids[i]][2]
		if tried.has(fam):      # identical shapes are interchangeable here
			continue
		tried[fam] = true
		for o in orients[i]:
			var cells: Array = o.cells
			var dx: int = ax - cells[0].x
			var dy: int = ay - cells[0].y
			var ok := true
			for c in cells:
				var x: int = c.x + dx
				var y: int = c.y + dy
				if x < 0 or x >= W or y >= H or grid[y * W + x] != -1:
					ok = false
					break
			if not ok:
				continue
			for c in cells:
				grid[(c.y + dy) * W + c.x + dx] = i
			used[i] = 1
			placed[i] = {"o": o, "at": Vector2i(dx, dy)}
			if _search(at + 1):
				return true
			used[i] = 0
			placed[i] = null
			for c in cells:
				grid[(c.y + dy) * W + c.x + dx] = -1
	if holes > 0:
		holes -= 1
		grid[at] = -2
		if _search(at + 1):
			return true
		grid[at] = -1
		holes += 1
	return false


func _result() -> Dictionary:
	var pieces := []
	for i in range(ids.size()):
		var o: Dictionary = placed[i].o
		var at: Vector2i = placed[i].at
		var cells := []
		for c in o.cells:
			cells.append(c + at)
		# canonical cell c lands on S*c + offset
		pieces.append({"id": ids[i], "sym": o.sym, "offset": o.shift + at, "cells": cells})
	return {"w": W, "h": H, "pieces": pieces}
