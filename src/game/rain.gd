extends RefCounted
## Rain levels: about one shipment in three after the first chapter. They are
## against the clock, scored on loading speed, attempts and hints.


static func is_rain_level(level) -> bool:
	return int(level.chapter) > 1 and (str(level.id) + "/rain").sha256_text().substr(0, 7).hex_to_int() % 3 == 0


## 1000, less 4 a second over par (par 15 s + 12 s a piece, at most 500 off),
## 150 for each extra inspection (at most 450) and 100 a hint; never below 50.
static func score(secs: float, goes: int, hints: int, pieces: int) -> Dictionary:
	var par := 15.0 + 12.0 * pieces
	var slow := mini(500, int(maxf(0.0, secs - par) * 4.0))
	var retries := mini(450, 150 * maxi(0, goes - 1))
	var helped := 100 * hints
	var total := maxi(50, 1000 - slow - retries - helped)
	var rating := "Bone dry" if total >= 900 else ("A bit damp" if total >= 700 else ("Drenched" if total >= 450 else "Soaked to the skin"))
	return {"score": total, "par": int(par), "slow": slow, "retries": retries, "helped": helped, "rating": rating}
