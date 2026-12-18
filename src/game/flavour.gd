extends RefCounted
## Humour and presentation text. Kept short: it decorates the puzzles and
## must never get in their way.

const INSPECTOR_BIOS := {
	"rookie": "First week on the job. Owns three lanyards. Walks exactly where the clipboard says.",
	"jobsworth": "Has read every regulation twice, including the ones about reading regulations.",
	"perfectionist": "Measures twice, stamps once. Considers a 91-degree turn a personal insult.",
	"veteran": "Thirty-one years on the dock. Has seen a conveyor belt do things you wouldn't believe.",
	"manager": "Manages departments. Mostly by walking through them in a loop.",
	"chief": "Answers only to the Ministry of Containers, and occasionally to her mum.",
	"algorithm": "Department of Automated Scrutiny, model 7. Polite. Relentless. Runs on tea.",
}

const COMPANIES := ["Brisket & Sons Haulage", "Kettering Kettle Co.", "Gloucester Glue Works", "Nether Wallop Novelties",
	"Ploughman Pickles Ltd", "Dunroamin Removals", "The Crumpet Consortium", "Grimsby Grommet Supplies",
	"Upper Snoring Umbrellas", "Bletchley Biscuit Board", "Penge Parcels Plc", "Royal Doily Warehouse"]

const DESTINATIONS := ["Little Snoring", "Much Wenlock", "Westward Ho!", "Great Snoring", "Booze (North Yorks)",
	"Ugley", "Matching Tye", "Christmas Common", "Pity Me", "Nempnett Thrubwell", "Wetwang", "Clench Common"]

const FAIL_QUIPS := {
	"Caught": ["Well, well, well. What have we here?", "I'll be needing a word with your haulage firm.", "Nothing to declare, he says."],
	"crystal": ["That noise was the crystal. And my pension.", "Wobblium is not meant to wobble that much."],
	"shift ended": ["Shift's over. I'm going home. Through the window if I have to.", "I've done this lap eleven times now."],
	"signed off": ["I left without finishing the paperwork. I feel dirty.", "Back to the depot! Wait... the seals."],
	"exactly": ["Early is late, late is unacceptable, exactly is the only time.", "The timetable is sacred."],
	"together": ["We were supposed to leave as a team. Like a conga line.", "Synchronised exits. It's in the handbook."],
}


static func intro_for(L) -> String:
	return ""


static func fail_quip(L, fail: String) -> String:
	var f := fail.to_lower()
	for key in FAIL_QUIPS:
		if f.find(key) >= 0:
			var arr: Array = FAIL_QUIPS[key]
			return arr[hash(str(L.id) + fail) % arr.size()]
	return "Back to the loading bay with you."


static func manifest(L) -> String:
	var h: int = absi(hash(str(L.id)))
	return "%s → %s" % [COMPANIES[h % COMPANIES.size()], DESTINATIONS[(h / 7) % DESTINATIONS.size()]]
