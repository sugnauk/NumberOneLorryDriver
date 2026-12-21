extends RefCounted
## Themed lorries and recognisable cargo. Each level's lorry has a theme (a
## house move, a band on tour, a garden centre) and every plain crate in it is
## shown as a real object from that theme, chosen by its footprint. Repeats of
## a shape in one level take different objects where possible.
## Presentation only: the simulation still sees a plain crate.
## Models are built by tools/blender/build_cargo.py on the canonical
## footprints in FOOTPRINTS; a piece is matched to one by turning or
## mirroring it.

const MODELS := "res://assets/models/cargo/"

const THEMES := {
	"removals": "House move",
	"music": "Band on tour",
	"garden": "Garden & leisure",
	"zoo": "Exotic animals",
	"boats": "Boatyard",
	"racing": "Race team",
	"winter": "Ski chalet",
	"curios": "Auction house",
	"fair": "Fun fair",
	"museum": "Natural history museum",
	"food": "Food market",
	"gym": "Gym fit-out",
	"mixed": "Mixed load",
}
const THEME_ORDER := ["removals", "music", "garden", "zoo", "boats", "racing", "winter", "curios", "fair", "museum", "food", "gym"]

# canonical footprints, grid cells (x right, y down)
const FOOTPRINTS := {
	"1": [Vector2i(0, 0)],
	"I2": [Vector2i(0, 0), Vector2i(1, 0)],
	"I3": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0)],
	"L3": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1)],
	"I4": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(3, 0)],
	"L4": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(0, 1)],
	"T4": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(1, 1)],
	"O4": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)],
	"S4": [Vector2i(1, 0), Vector2i(2, 0), Vector2i(0, 1), Vector2i(1, 1)],
}

# id -> [name, theme, footprint, card colour]
const OBJECTS := {
	"armchair": ["Armchair", "removals", "1", Color("#c9a24a")],
	"washer": ["Washing machine", "removals", "1", Color("#e8e6e0")],
	"fridge": ["Retro fridge", "removals", "1", Color("#e9e4d6")],
	"wardrobe": ["Wardrobe", "removals", "I2", Color("#9a6a3c")],
	"bathtub": ["Roll-top bath", "removals", "I2", Color("#f1efe8")],
	"sofa": ["Three-seater sofa", "removals", "I3", Color("#4f8580")],
	"bookcase": ["Bookcase", "removals", "I3", Color("#9a6a3c")],
	"corner_sofa": ["Corner sofa", "removals", "L3", Color("#c46a3c")],
	"desk": ["Corner desk", "removals", "L3", Color("#c9a26b")],
	"dining_table": ["Dining table", "removals", "I4", Color("#9a6a3c")],
	"rolled_rug": ["Rolled-up rug", "removals", "I4", Color("#a5523f")],
	"kitchen": ["Fitted kitchen", "removals", "L4", Color("#6f8f5a")],
	"double_bed": ["Double bed", "removals", "O4", Color("#5f7896")],
	"round_table": ["Round table", "removals", "O4", Color("#9a6a3c")],
	"amp": ["Guitar amp", "music", "1", Color("#3a3d44")],
	"kick_drum": ["Bass drum", "music", "1", Color("#c0392b")],
	"guitar_case": ["Electric guitar", "music", "I2", Color("#d9473f")],
	"keyboard": ["Synth keyboard", "music", "I2", Color("#3a3d44")],
	"speaker_stack": ["PA speakers", "music", "I3", Color("#3a3d44")],
	"double_bass": ["Double bass", "music", "I3", Color("#b8622a")],
	"dj_booth": ["DJ decks", "music", "L3", Color("#c8ccd2")],
	"light_truss": ["Lighting rig", "music", "I4", Color("#c8ccd2")],
	"piano": ["Grand piano", "music", "L4", Color("#2a2b30")],
	"drum_kit": ["Drum kit", "music", "T4", Color("#2f4f9a")],
	"mixing_desk": ["Mixing desk", "music", "O4", Color("#3a3d44")],
	"gnome": ["Garden gnome", "garden", "1", Color("#d9473f")],
	"lawnmower": ["Lawnmower", "garden", "1", Color("#3f9a4a")],
	"garden_bench": ["Garden bench", "garden", "I2", Color("#b8834a")],
	"wheelbarrow": ["Wheelbarrow", "garden", "I2", Color("#4a8a4a")],
	"picnic_table": ["Picnic table", "garden", "I3", Color("#b8834a")],
	"sun_lounger": ["Sun lounger", "garden", "I3", Color("#3f7fd0")],
	"rattan_set": ["Rattan corner set", "garden", "L3", Color("#8a6440")],
	"canoe": ["Canoe", "garden", "I4", Color("#e07a2a")],
	"ladder": ["Ladder", "garden", "I4", Color("#c8ccd2")],
	"trampoline": ["Trampoline", "garden", "O4", Color("#3f7fd0")],
	"hot_tub": ["Hot tub", "garden", "O4", Color("#5fc4d8")],
	"play_tunnel": ["Play tunnel", "garden", "S4", Color("#f2c84b")],
	"slide": ["Playground slide", "garden", "S4", Color("#d9473f")],
	"parrot_cage": ["Parrot in a cage", "zoo", "1", Color("#d4a640")],
	"tortoise": ["Giant tortoise", "zoo", "1", Color("#7a6a3a")],
	"penguins": ["Penguins on ice", "zoo", "I2", Color("#3f6f9a")],
	"crocodile": ["Crocodile", "zoo", "I3", Color("#4a6a3a")],
	"flamingos": ["Flamingo pool", "zoo", "L3", Color("#f08aa8")],
	"zebra": ["Zebra", "zoo", "I4", Color("#f1efe8")],
	"giraffe_crate": ["Giraffe", "zoo", "L4", Color("#e8a23a")],
	"meerkats": ["Meerkat burrow", "zoo", "T4", Color("#c8a070")],
	"elephant": ["Baby elephant", "zoo", "O4", Color("#9aa0a8")],
	"monkey_frame": ["Monkey climbing frame", "zoo", "S4", Color("#8a5a3a")],
	"outboard": ["Outboard motor", "boats", "1", Color("#2a2d33")],
	"anchor": ["Anchor and chain", "boats", "1", Color("#3a3d44")],
	"jet_ski": ["Jet ski", "boats", "I2", Color("#3fb0d8")],
	"dinghy": ["Rowing dinghy", "boats", "I3", Color("#3f6f9a")],
	"buoys": ["Navigation buoys", "boats", "L3", Color("#d9473f")],
	"speedboat": ["Speedboat", "boats", "I4", Color("#f1efe8")],
	"sail_dinghy": ["Sailing dinghy", "boats", "L4", Color("#e8b030")],
	"swan_pedalo": ["Swan pedalo", "boats", "T4", Color("#f1efe8")],
	"hovercraft": ["Hovercraft", "boats", "O4", Color("#d9473f")],
	"jetty": ["Jetty section", "boats", "S4", Color("#a07a50")],
	"tyre_stack": ["Race tyres", "racing", "1", Color("#1c1d21")],
	"fuel_rig": ["Fuel rig", "racing", "1", Color("#d9473f")],
	"chequered_flags": ["Chequered flags", "racing", "I2", Color("#f1efe8")],
	"front_wing": ["Front wing", "racing", "I3", Color("#1c1d21")],
	"engine": ["V8 engine", "racing", "L3", Color("#9aa3ab")],
	"chassis": ["Race car chassis", "racing", "I4", Color("#d9473f")],
	"tyre_warmers": ["Tyre warmers", "racing", "L4", Color("#d9473f")],
	"podium": ["Winners' podium", "racing", "T4", Color("#f2c84b")],
	"kart": ["Racing kart", "racing", "O4", Color("#3f7fd0")],
	"kerbs": ["Chicane kerbs", "racing", "S4", Color("#d9473f")],
	"home_office": ["Home office", "removals", "T4", Color("#c9a26b")],
	"bbq": ["Barbecue", "garden", "T4", Color("#3a3d44")],
	"merch_table": ["Merch stall", "music", "T4", Color("#1c1d21")],
	"ski_boots": ["Ski boots & helmet", "winter", "1", Color("#3f7fd0")],
	"snowboard": ["Snowboard", "winter", "I2", Color("#2fb5a8")],
	"skis": ["Skis & poles", "winter", "I3", Color("#d9473f")],
	"rink_corner": ["Ice-rink corner", "winter", "L3", Color("#cfeaf2")],
	"bobsleigh": ["Bobsleigh", "winter", "I4", Color("#d9473f")],
	"toboggan_bend": ["Toboggan-run bend", "winter", "L4", Color("#cfeaf2")],
	"snowplough": ["Snowplough", "winter", "T4", Color("#f28a2a")],
	"igloo": ["Igloo", "winter", "O4", Color("#f4f8fb")],
	"ski_jump": ["Ski jump", "winter", "S4", Color("#3f7fd0")],
	"diving_helmet": ["Diving helmet", "curios", "1", Color("#b87333")],
	"armour": ["Suit of armour", "curios", "1", Color("#b8bec6")],
	"telescope": ["Brass telescope", "curios", "1", Color("#d4a640")],
	"phone_box": ["Phone box", "curios", "1", Color("#c8201e")],
	"traffic_light": ["Old traffic light", "curios", "1", Color("#2a2d33")],
	"grandfather_clock": ["Grandfather clock", "curios", "I2", Color("#6a3a1f")],
	"coffin": ["Coffin", "curios", "I2", Color("#5a2f18")],
	"torpedo": ["Torpedo (inert)", "curios", "I2", Color("#5a6470")],
	"stuffed_shark": ["Stuffed shark", "curios", "I3", Color("#6a7a88")],
	"pew": ["Church pew", "curios", "I3", Color("#7a4a28")],
	"pommel_horse": ["Pommel horse", "curios", "I3", Color("#7a4a28")],
	"totem_pole": ["Totem pole", "curios", "I3", Color("#2fb5a8")],
	"shop_counter": ["Shop counter", "curios", "L3", Color("#6a2f1a")],
	"lamppost": ["Victorian lamppost", "curios", "I4", Color("#2a3a2f")],
	"pipe_organ": ["Pipe organ", "curios", "T4", Color("#7a4a28")],
	"biplane": ["Biplane", "curios", "T4", Color("#c8401e")],
	"balloon_basket": ["Balloon basket", "curios", "O4", Color("#c8a060")],
	"submarine": ["Mini submarine", "curios", "O4", Color("#f2c84b")],
	"sea_serpent": ["Sea serpent", "curios", "S4", Color("#3aa86a")],
	"jukebox": ["Jukebox", "fair", "1", Color("#8a2a1a")],
	"gumball": ["Gumball machine", "fair", "1", Color("#d9473f")],
	"candyfloss": ["Candy-floss machine", "fair", "1", Color("#f08aa8")],
	"dodgem": ["Dodgem car", "fair", "1", Color("#d9473f")],
	"arcade": ["Arcade cabinet", "fair", "I2", Color("#7a4aa8")],
	"bowling_lane": ["Bowling lane", "fair", "I3", Color("#d8b47a")],
	"rocket_ride": ["Rocket ride", "fair", "I3", Color("#f1efe8")],
	"hook_a_duck": ["Hook-a-duck", "fair", "L3", Color("#f2d43b")],
	"quarter_pipe": ["Skate quarter-pipe", "fair", "L3", Color("#3a6ab0")],
	"inflatable_snake": ["Inflatable snake", "fair", "I4", Color("#3f9a4a")],
	"coaster_car": ["Roller-coaster cars", "fair", "L4", Color("#d9473f")],
	"kiddie_jet": ["Kiddie-ride jet", "fair", "T4", Color("#2fb5a8")],
	"bouncy_castle": ["Bouncy castle", "fair", "O4", Color("#3f7fd0")],
	"teacup": ["Teacup ride", "fair", "O4", Color("#f08aa8")],
	"water_slide": ["Water slide", "fair", "S4", Color("#f2c84b")],
	"dragon_costume": ["Dragon costume", "fair", "S4", Color("#d9473f")],
	"surfboard": ["Surfboard", "boats", "I2", Color("#f28a2a")],
	"kayak": ["Sea kayak", "boats", "I3", Color("#f28a2a")],
	"longboard": ["Surf longboard", "boats", "I4", Color("#2fb5a8")],
	"paddling_pool": ["Paddling pool", "garden", "1", Color("#5ab4e0")],
	"golf_buggy": ["Golf buggy", "garden", "I3", Color("#3f9a4a")],
	"trex_skull": ["T. rex skull", "museum", "1", Color("#e8dcbc")],
	"raptor": ["Raptor skeleton", "museum", "I2", Color("#e8dcbc")],
	"stegosaurus": ["Stegosaurus skeleton", "museum", "I3", Color("#e8dcbc")],
	"dimetrodon": ["Dimetrodon skeleton", "museum", "L3", Color("#e8dcbc")],
	"spinosaurus": ["Spinosaurus skeleton", "museum", "I4", Color("#e8dcbc")],
	"brachiosaurus": ["Brachiosaurus skeleton", "museum", "L4", Color("#e8dcbc")],
	"pterosaur": ["Pterosaur skeleton", "museum", "T4", Color("#e8dcbc")],
	"ankylosaurus": ["Ankylosaurus skeleton", "museum", "O4", Color("#e8dcbc")],
	"plesiosaur": ["Plesiosaur skeleton", "museum", "S4", Color("#e8dcbc")],
	"coffee_sack": ["Sack of coffee beans", "food", "1", Color("#b8925a")],
	"rice_sack": ["Sack of rice", "food", "1", Color("#f4f2ea")],
	"flour_sack": ["Sack of flour", "food", "1", Color("#ece4d0")],
	"veg_crate": ["Crate of veg", "food", "1", Color("#7ab84a")],
	"fish_box": ["Box of sardines", "food", "1", Color("#a8b8c8")],
	"fish_tray": ["Fishmonger's tray", "food", "I2", Color("#c8a8a0")],
	"tuna": ["Bluefin tuna", "food", "I3", Color("#1f3a6a")],
	"market_barrow": ["Fruit barrow", "food", "I3", Color("#2f6f4a")],
	"rice_stack": ["Stacked rice sacks", "food", "L3", Color("#f4f2ea")],
	"swordfish": ["Swordfish", "food", "I4", Color("#3a3a6a")],
	"checkout": ["Supermarket checkout", "food", "L4", Color("#2a5aa8")],
	"manta_ray": ["Manta ray", "food", "T4", Color("#3a3a4a")],
	"prize_pumpkin": ["Prize pumpkin", "food", "O4", Color("#f28a1a")],
	"coffee_pallet": ["Pallet of coffee", "food", "O4", Color("#b8925a")],
	"banana_boxes": ["Banana boxes", "food", "S4", Color("#f2d43b")],
	"doughnuts": ["Doughnut trays", "food", "S4", Color("#e88aa8")],
	"kettlebells": ["Kettlebell set", "gym", "1", Color("#d9372d")],
	"swiss_ball": ["Swiss ball", "gym", "1", Color("#3fa0e0")],
	"spin_bike": ["Spin bike", "gym", "I2", Color("#d9372d")],
	"punch_bag": ["Punch bag", "gym", "I2", Color("#b8261e")],
	"barbell": ["Loaded barbell", "gym", "I3", Color("#2a6ac0")],
	"weight_bench": ["Weight bench", "gym", "I3", Color("#c0392b")],
	"dumbbell_rack": ["Dumbbell rack", "gym", "L3", Color("#1c1d21")],
	"treadmill": ["Treadmill", "gym", "I4", Color("#2e3135")],
	"rowing_machine": ["Rowing machine", "gym", "I4", Color("#9aa3ab")],
	"squat_rack": ["Squat rack", "gym", "L4", Color("#1c1d21")],
	"cable_machine": ["Cable crossover", "gym", "T4", Color("#3a3d42")],
	"boxing_ring": ["Boxing ring", "gym", "O4", Color("#e8e2d2")],
	"gym_mats": ["Gym floor mats", "gym", "S4", Color("#2a6ac0")],
}

const BOXES := ["boxes_a", "boxes_b", "boxes_c"]
const BOXES_NAME := "Boxed goods"
const BOXES_COLOR := Color("#bf9563")


## One theme per lorry. A theme whose objects cover every crate shape in the level is
## preferred; one that falls short by a single crate is next (that crate travels as
## boxed goods); otherwise, and deliberately now and then, the lorry is a mixed load.
static func theme_of(L) -> String:
	var need := {}
	for i in range(L.pieces.size()):
		var p: Dictionary = L.pieces[i]
		if p.kind != "crate" or int(p.height) != 1:
			continue
		var f := fit(L.shapes[i][0])
		if not f.is_empty():
			need[f.fam] = int(need.get(f.fam, 0)) + 1
	# sha256, not hash(): similar ids ("4-1", "4-2") must not get similar picks
	var h := (str(L.id) + "/theme").sha256_text().substr(0, 7).hex_to_int()
	if int(L.chapter) > 1 and h % 7 == 0:
		return "mixed"
	var best := []
	var best_short := 99
	for th in THEME_ORDER:
		var short := 0
		for fam in need:
			short += maxi(0, int(need[fam]) - _count(th, fam))
		if short < best_short:
			best_short = short
			best = [th]
		elif short == best_short:
			best.append(th)
	if best_short > 1:
		return "mixed"
	return best[h % best.size()]


static func _count(theme: String, fam: String) -> int:
	var n := 0
	for id in OBJECTS:
		if OBJECTS[id][1] == theme and OBJECTS[id][2] == fam:
			n += 1
	return n


static func _norm(cells: Array) -> Array:
	var mn := Vector2i(999, 999)
	for c in cells:
		mn = Vector2i(mini(mn.x, c.x), mini(mn.y, c.y))
	var out := []
	for c in cells:
		out.append(c - mn)
	out.sort_custom(func(a, b): return a.x < b.x or (a.x == b.x and a.y < b.y))
	return out


## The 8 ways to turn or mirror a cell: [xx, xy, yx, yy] for (x, y) -> (xx*x + xy*y, yx*x + yy*y).
const SYMS := [[1, 0, 0, 1], [0, -1, 1, 0], [-1, 0, 0, -1], [0, 1, -1, 0],
	[-1, 0, 0, 1], [0, 1, 1, 0], [1, 0, 0, -1], [0, -1, -1, 0]]


## How to place a footprint's model onto these cells: {fam, sym, offset}, or {} if no footprint fits.
static func fit(cells: Array) -> Dictionary:
	var target := _norm(cells)
	var tmin := Vector2i(999, 999)
	for c in cells:
		tmin = Vector2i(mini(tmin.x, c.x), mini(tmin.y, c.y))
	for fam in FOOTPRINTS:
		var fp: Array = FOOTPRINTS[fam]
		if fp.size() != cells.size():
			continue
		for s in SYMS:
			var moved := []
			for c in fp:
				moved.append(Vector2i(s[0] * c.x + s[1] * c.y, s[2] * c.x + s[3] * c.y))
			var mmin := Vector2i(999, 999)
			for c in moved:
				mmin = Vector2i(mini(mmin.x, c.x), mini(mmin.y, c.y))
			if _norm(moved) == target:
				return {"fam": fam, "sym": s, "offset": tmin - mmin}
	return {}


## Transform that puts a footprint model (built on canonical cells) onto the piece's cells.
static func model_transform(f: Dictionary) -> Transform3D:
	var s: Array = f.sym
	# grid x -> world x, grid y -> world z
	var basis := Basis(Vector3(s[0], 0, s[2]), Vector3(0, 1, 0), Vector3(s[1], 0, s[3]))
	return Transform3D(basis, Vector3(f.offset.x, 0, f.offset.y))


## Per piece: {id, name, color, fit} for a recognisable object, {boxes: true, ...} for odd
## shapes, or {} for pieces that keep their special look.
##
## seed < 0 keeps the old per-level themed pick (stable, for the title diorama
## and tests); any other seed draws a random object for each shape from every
## theme (crocodiles beside grand pianos), never the same object twice.
static func assign(L, seed := -1) -> Array:
	var theme := theme_of(L) if seed < 0 else "mixed"
	var out := []
	var used := {}
	var seed_: int = absi(hash(str(L.id))) if seed < 0 else absi(seed)
	for i in range(L.pieces.size()):
		var p: Dictionary = L.pieces[i]
		if p.kind != "crate" or int(p.height) != 1:
			out.append({})
			continue
		var f := fit(L.shapes[i][0])
		var pick := ""
		if not f.is_empty():
			pick = _choose(f.fam, theme, used, seed_ + i * 7919)
		if pick == "":
			out.append({"boxes": true, "name": BOXES_NAME, "color": BOXES_COLOR})
			continue
		used[pick] = true
		out.append({"id": pick, "name": OBJECTS[pick][0], "color": OBJECTS[pick][3], "fit": f})
	return out


static func _choose(fam: String, theme: String, used: Dictionary, seed_: int) -> String:
	var pool := []
	for id in OBJECTS:
		if OBJECTS[id][2] == fam and (theme == "mixed" or OBJECTS[id][1] == theme):
			pool.append(id)
	var fresh: Array = pool.filter(func(id): return not used.has(id))
	# a themed lorry never borrows another theme's goods: the spare crate is boxed
	return fresh[seed_ % fresh.size()] if not fresh.is_empty() else ""
