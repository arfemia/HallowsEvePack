"""Digs a boss's cave from data: the `Cavern` key of a spec under tools/arenas/.

arena_markers.py calls it (run that, never this file). The shapes are CommonLib's tools/buildkit/caves.py, which
commonlib.py finds: each method there says what its numbers do. This file turns the spec's keys into those calls, in the
order a cave is made in, and test_arena_cave.py proves the finished prefab keeps what `Fight` promises.

Cells are [x, y, z] (or [x, z] on the floor) counted from the prefab's anchor, x east, y up, z south; lengths are blocks.
A `Rough` is {"Grain": blocks between its swells, "By": how far they move an edge}. The keys:

  Seed       the number every roll comes from: another number is another cave of the same shape
  Stand      the row a player's feet are in; the floor is the row under it
  Arrival    [x, y, z]: where a party lands, and where every walk of the proof starts
  Fight      what the fight needs of the place, each number read from the fight's own files where they hold it:
             Range     no room's floor lies further than this from the encounter's cell
             Drop      how far over a player a falling thing starts; Spare the blocks of air wanted over that
             Body      [across, up] of the boss at scale 1, Scale his scale, Steps the most he climbs at a step, Reach how
                       far off he hits: he can get at a player wherever one can stand
             Jump      {"Up", "Across", "Slope"}: more than a player's jump can do, so no ledge is one he can get onto
             Burns     the only blocks that may hurt whoever touches them: ones that look as if they would
  Clear      how far round each thing the spec stands in the cave nothing else lies: Arrival, Encounter, Markers, Points,
             Containers, Blocks; Rooted the columns round it that no standing ice may take
  Rooms      Ovals [{"At", "Size"}], Melt, Rough, Roof {"Edge", "Rise", "Over", "Rough"}, Ledges {"From", "Rise", "Deep",
             "Rough"} (caves.Cave.dig_rooms)
  Way        Through [[x, z], ...], Width, Rough, Roof {"Edge", "Rough"}: the way in (dig_way)
  Pieces     [{"At", "Radius", "Foot", "Swell", "Crown", "CrownFrom", "Lean", "Ribs"}]: ice from floor to roof, columns and
             frozen falls alike (stand_ice)
  Claws      Slashes [{"From": [x, height], "To": [x, height]}], Block, Piece: claw marks across one of Pieces, counted
             from 0 (score)
  Skin       Thick, Ground, Rock, Ice, Snow: the blocks of floor, wall and ledge (skin)
  Banks      Full, Half, Stone {"Full", "Half", "Bits"}: snow and fallen stone at the foot of the walls (bank_snow)
  Hung       Prefabs [paths], Count, Apart, Inside: the game's own hanging ice, whole pieces, each named by its path under
             the game's Server/Prefabs/ (hang); arena_markers.py --vendor copies them off this machine's game
  Drips      Block, Share, Low: icicles (drip)
  Crystals   Blocks, Share, Lit, Low: the cave's cold light (grow_crystals)
  Nest       At, Size, Gap, Bed, Rim, Tusk, Tusks, Litter (nest)
  Tents      [{"At", "Way", "Ridge", "Hide", "Sheet", "Snow", "Drift", "Torn"}] (fallen_tent)
  Things     [{"Block", "At": [x, z], "Up": n, "Turn": n}]: single blocks set on the floor, or Up blocks over it
  Dirt       Block, Paths [{"Through", "Width"}]: ground trodden bare round a camp

Any value may be {"Read": file, "Key": path} in place of a number, as in a Bowl (arena_bowl.py).
"""
import math
import re

import commonlib  # noqa: F401  (puts CommonLib's build kit on the path)
import vanilla_files
from arena_bowl import Kit, resolved
from buildkit import caves
from buildkit import prefabio as pio


def kit_files(doc):
    """The Assets.zip path of each of the game's prefabs that this cave hangs, by the name its spec uses."""
    return {name: vanilla_files.prefab(name) for name in doc.get("Hung", {}).get("Prefabs", [])}


def words(doc, *without):
    """A spec's keys as the kit's argument names: CrownFrom is crown_from."""
    return {re.sub(r"(?<!^)(?=[A-Z])", "_", k).lower(): v for k, v in doc.items() if k not in without}


def spots(spec, doc):
    """[(what stands there, its cell)] of everything the spec stands in the cave."""
    out = [("Arrival", doc["Arrival"]), ("Encounter", spec["Encounter"]["At"])]
    for kind in ("Markers", "Points", "Containers", "Blocks"):
        out += [(kind, row["At"]) for row in spec.get(kind, [])]
    return [(kind, tuple(at)) for kind, at in out]


def lay(cave, thing):
    x, z = thing["At"]
    cell = (x, cave.stand + thing.get("Up", 0), z)
    if cell not in cave.air:
        raise ValueError(f"Cavern: {thing['Block']} at {thing['At']} has no room: rock or ice stands there")
    cave.cells[cell] = (thing["Block"], thing.get("Turn", 0))


def dig(spec, pack, seed_dir):
    """The caves.Cave of a spec, finished."""
    doc = resolved(spec["Cavern"], pack)
    fight, clear = doc["Fight"], doc["Clear"]
    cave = caves.Cave(doc["Seed"], doc["Stand"])
    stood = spots(spec, doc)
    keep = {(at[0] + dx, at[2] + dz) for _, at in stood for dx in range(-3, 4) for dz in range(-3, 4)
            if math.hypot(dx, dz) <= clear["Rooted"]}

    def free(x, z):
        return all(math.hypot(x - at[0], z - at[2]) > clear[kind] for kind, at in stood)

    ex, _, ez = spec["Encounter"]["At"]
    tall = math.ceil(fight["Drop"] + fight["Spare"])
    sheer = tall + 1 + max(thing.get("Up", 0) for thing in doc["Things"])  # the same air over a thing set up on a foot
    cave.dig_rooms(within=(ex, ez, fight["Range"] - 0.75), **words(doc["Rooms"]))  # a player stands anywhere in a cell
    cave.dig_way(**words(doc["Way"]))
    cave.stand_ice(doc["Pieces"], keep)
    cave.ground_ice(sheer, keep)
    girth = 2 * math.ceil(fight["Body"][0] * fight["Scale"] / 2 - 0.5) + 1  # the cells his body takes, its middle on one
    cave.fill_niches(sheer, girth, fight["Reach"] - 1, keep)
    cave.score(**words(doc["Claws"]))
    cave.skin(**words(doc["Skin"]))
    for path in doc["Dirt"]["Paths"]:
        for x, z in cave.floor():
            if caves.path_distance(x, z, path["Through"]) < path["Width"] * (0.4 + caves.noise3(x, 0, z, 2, cave.seed + 80)):
                cave.cells[(x, cave.stand - 1, z)] = (doc["Dirt"]["Block"], 0)
    cave.bank_snow(free=free, **words(doc["Banks"]))
    kit = Kit(seed_dir, kit_files(doc))
    pieces = [[(cell, (entry["name"], entry.get("rotation", 0))) for cell, entry in kit.cells(name)]
              for name in doc["Hung"]["Prefabs"]]
    cave.hang(pieces, clear=tall + 1, **words(doc["Hung"], "Prefabs"))
    cave.nest(free=free, **words(doc["Nest"]))
    for tent in doc["Tents"]:
        cave.fallen_tent(free=free, **words(tent))
    for thing in doc["Things"]:
        lay(cave, thing)
    cave.drip(clear=tall + 2, **words(doc["Drips"]))
    cave.grow_crystals(clear=tall + 2, free=free, **words(doc["Crystals"]))
    for kind, at in stood:
        if at not in cave.air:
            raise ValueError(f"Cavern: {kind} at {list(at)} stands in rock or ice")
        if at in cave.cells:
            raise ValueError(f"Cavern: {kind} at {list(at)} stands where {cave.cells[at][0]} does")
    return cave


def build(spec, pack, seed_dir):
    """The cave as a prefab of its own, its anchor the cell every `At` counts from."""
    cave = dig(spec, pack, seed_dir)
    skin = spec["Cavern"]["Skin"]
    ground = {skin["Snow"], skin["Ground"]["Snow"], skin["Ground"]["Under"], *skin["Ground"]["Bare"],
              skin["Ground"]["Trail"]["Block"], *skin["Rock"].values(), skin["Ice"]["Light"], skin["Ice"]["Dark"],
              spec["Cavern"]["Claws"]["Block"], spec["Cavern"]["Banks"]["Half"],
              spec["Cavern"]["Banks"]["Stone"]["Half"], spec["Cavern"]["Dirt"]["Block"],
              *spec["Cavern"]["Nest"]["Bed"]}
    return pio.prefab_doc((0, 0, 0), cave.entries(ground).items())
