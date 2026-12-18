# Simulation rules

The simulation lives in `src/sim/` and never touches rendering. Given a level
and a placement for every piece of cargo it is fully deterministic: the same
input always produces the same turn-by-turn history. Everything the game
shows during an inspection is a replay of that history.

All inspection rules here are fictional and abstract. They model a toy
clockwork puzzle, not any real customs or security procedure.

## The core idea

Cargo is solid. Inspectors walk a looping programme of instructions. When an
inspector tries to step into something solid, the step fails: this is a
**bump**, and the instruction is used up. The gaps you leave between cargo
are the only route the inspector can take.

## Coordinates

`x` grows to the east, `y` grows to the south. Directions are numbered
0 east, 1 south, 2 west, 3 north. Height is measured in layers: floor is
layer 0, a raised deck or one crate is one layer high.

## Instructions

| Code | Name | Effect |
|---|---|---|
| F | Forward | Step one tile in the facing direction. |
| B | Back | Step one tile backwards without turning. |
| L / R | Left / Right | Turn a quarter turn. |
| U | About turn | Turn half a turn. |
| W | Wait | Do nothing. |
| D | Dash | Step forward; if that step succeeded, step forward again. |
| S | Scan | Look along the facing direction (see Scanning). |
| C | Climb | Step forward allowing one layer up or down (onto cargo or a deck, or off it). |
| X | Repeat | Repeat the inspector's previous instruction (an `X` never repeats itself). |

A plain step (F, B, D) never changes height: walking into a one-high crate or
deck edge is a bump, and walking off an edge is refused (a "ledge" event; the
instruction is used up).

## Turn order

Every turn is resolved in this exact order:

1. **Turn counter** increases by one.
2. **Inspectors act in order** A, B, C… Each inspector whose rhythm says it
   acts this turn (`(turn − 1 − offset) mod period = 0`) reads the next
   instruction of its programme, which loops forever, and executes it
   completely before the next inspector acts. Inspectors are solid to each
   other.
3. **Mechanisms**, unless the clock is stopped:
   belts move wheeled crates (repeated passes, so a queue advances together),
   then belts carry inspectors standing on them one tile,
   then turntables rotate inspectors (and single-tile cargo) standing on them,
   then magnet plates pull magnetic crates (see Magnets).
4. **Linked objects**: every pressure plate is pressed if an inspector stands
   on it at floor level or solid cargo rests on it. A gate is open while any
   plate of its letter is pressed. A gate never closes on someone standing in it.
5. **Timed objects**: if the clock is stopped it counts down one turn,
   otherwise the board clock ticks. Phase crates read this clock.
   Inspectors whose footing has vanished drop to the surface below.
6. **Objectives**: if everybody has left, the goals are checked (see Winning).
   If the turn limit is reached first, the shift ends and the level fails.

## Cargo

| Kind | Behaviour when bumped or scanned |
|---|---|
| crate | Solid. |
| arrow | Solid. A bump turns the inspector to face the arrow. |
| phase | Solid only on even clock ticks (phase 0) or odd ticks (phase 1); otherwise it can be walked through and scanned through. |
| toggle | Starts solid. A bump flips every toggle crate of the same colour group between solid and ghostly. |
| wheel | Solid. Carried by belts. |
| parcel | Solid. Must be scanned at least once before the inspection ends. |
| crystal | Bumping or scanning it fails the level immediately. |
| clock | Solid. A bump stops the clock (and belts and turntables) for two turns. |
| tall | Solid and two layers high: it cannot be climbed. |
| magnet | Solid. Pulled towards magnet plates during the mechanisms step. |
| contraband | Solid. Fictional smuggled goods: if an inspector bumps or scans it, you are caught and the level fails. Hide it behind other cargo or out of every scan line. |

## Sniffer dogs

An inspector named `dog` is Biscuit, a clockwork sniffer dog. It walks its
programme like any inspector and must leave through a door too, but it cannot
use the scanner (S) and does not stamp seals. When it arrives and again every
turn, right after the inspectors act (step 2), it sniffs the 3×3 square
around itself, at every height and straight through other cargo. Contraband
anywhere in that square means you are caught. Crates cannot hide contraband
from a dog: only distance can.

## Magnets

Magnet plates (`%`) are fictional electromagnets set into the floor. During
step 3, each magnetic crate (in piece order) that is not already resting on a
plate looks along the four directions from each of its cells, as far as the
first wall, door or other cargo. The nearest plate seen wins and the crate
slides one tile towards it. If two directions see a plate at the same
distance, the pulls cancel and the crate stays put. A crate does not move if
the tile ahead is not floor, a plate, a pressure plate or a bay, if an
inspector or other cargo is in the way, or if something is stacked on top
of it. Ordinary crates ignore magnets. Cargo can never be *loaded* onto a
magnet plate: the only way onto one is to be pulled there.

## Shifts (sequential programmes)

A level may list further `shifts`. Each one is a fresh inspection of the
**same arrangement**: once every inspector of a shift has left, the trailer
is reset to the player's arrangement (moved crates go back, toggles, gates
and the clock reset, the turn counter restarts at 1) and the next crew starts
from its own tiles with its own programmes. Seals stamped and parcels scanned
stay done: paperwork carries over, so a seal needs stamping in any one shift.
Every shift must get everyone out within the turn limit, and `exact_turns`
or `sync_exit` apply to each shift. Seals, scans and bays are checked when
the last shift ends. A failure names the shift, e.g. *"Shift 2 of 3 — Turn 9:
the shift ended — nobody reached the door."* Par counts the turns of all
shifts together.

## Tiles

Floor, wall, door (leaving through it signs the inspector off), seal (must be
stepped on), belts (one direction each), clockwise and anticlockwise
turntables, deck (floor raised one layer), pressure plates `a`–`h` with gates
`A`–`H`, delivery bays `1`–`9`, and magnet plates `%`.

## Scanning

A scan looks along the facing direction at the inspector's own height and
stops at the first solid thing. A parcel is marked scanned; a crystal fails
the level. Ghostly phase and toggle crates do not stop the beam.

## Winning

The level is won the moment every inspector has left through a door, provided:

* every seal has been stamped;
* every parcel has been scanned;
* every delivery bay holds the parcel addressed to it;
* if the level sets `exact_turns`, the last inspector left on exactly that turn;
* if the level sets `sync_exit`, all inspectors left on the same turn.

Otherwise it fails, and the failure message always names the turn and the
condition that was not met, e.g. *"Turn 14: The Rookie jostled an unstable
crystal."* or *"Turn 31: everyone signed off with 1 seal left unstamped."*
The playback screen can jump straight to the failing turn.

## Placement rules

Cargo must lie inside the trailer, on floor, plates, delivery bays or decks.
Belts take only wheeled crates. Turntables take only single-tile cargo.
Nothing can be loaded onto a seal or a magnet plate.
Cargo may not cover an inspector's starting tile, and no two pieces may
overlap. Cargo may sit on top of other cargo (layer 1) only in levels that
allow stacking, and only if every cell below it is supported.
