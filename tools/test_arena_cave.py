"""Does every cave arena (a spec under tools/arenas/ with a `Cavern`) keep what its `Fight` promises?

    python -I tools/test_arena_cave.py -v

Run it after changing a cave's spec, the encounter's range, the snowball or the boss's size: it reads the prefab the pack
ships, through each block's own box (the game's item files, found as arena_preview.py finds them; skipped where they are
not on this machine). Only which cells are floor, and which of them the way in, comes from digging the spec again. It
holds structure alone: no look, no count of blocks.
"""
import json
import math
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PACK = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import arena_bowl  # noqa: E402
import arena_cave  # noqa: E402
from buildkit import blockinfo, caves, probe  # noqa: E402
from buildkit import prefabio as pio  # noqa: E402

VANILLA = blockinfo.vanilla_server(str(TOOLS))
STEP = 1.125  # a block, from a floor of snow, which lies an eighth low
SLIPPERY = 0.1  # the game's ice has a Friction of 0.025, its snow 0.25


class Place:
    """One cave as the pack ships it, measured once."""

    def __init__(self, path):
        self.spec = json.loads(path.read_text(encoding="utf-8"))
        self.doc = arena_bowl.resolved(self.spec["Cavern"], PACK)
        self.fight = self.doc["Fight"]
        self.info = blockinfo.BlockInfo([VANILLA, str(PACK / "Server")])
        prefab = pio.load_prefab(str(PACK / self.spec["Output"]))
        self.entities = prefab.entities
        self.blocks = {c: (b["name"], b.get("rotation", 0)) for c, b in prefab.blocks.items() if b["name"] != "Empty"}
        self.probe = probe.Probe(self.info, self.blocks)
        cave = arena_cave.dig(self.spec, PACK, TOOLS / "seed")
        self.rooms = {c for c in cave.rooms if (c[0], cave.stand, c[1]) in cave.air}
        self.floor = set(cave.floor())
        self.under, self.way = set(cave.rooms) | set(cave.way), set(cave.way) - set(cave.rooms)
        self.stood = arena_cave.spots(self.spec, self.doc)
        self.centre = self.spec["Encounter"]["At"]

        self.feet = self.probe.footings()
        x, y, z = self.doc["Arrival"]
        self.arrival = (x, y, z)
        self.walked = self.probe.walk(self.feet, self.arrival, STEP)
        jump = self.fight["Jump"]
        self.jumped = self.probe.climb(self.feet, self.arrival, jump["Up"], jump["Across"], jump["Slope"])
        wide, tall = (v * self.fight["Scale"] for v in self.fight["Body"])
        self.lairs = self.probe.body_footings(wide, tall)
        marker = tuple(self.spec["Markers"][0]["At"])
        risen = next(((x, h, z) for x, y, z in [marker] for h in self.lairs.get((x, z), ()) if abs(h - y) < 1), None)
        self.stalked = self.probe.walk(self.lairs, risen, self.fight["Steps"]) if risen else set()


def caverns():
    return [p for p in sorted((TOOLS / "arenas").glob("*.json")) if "Cavern" in json.loads(p.read_text(encoding="utf-8"))]


@unittest.skipUnless(VANILLA, "the game's own item files are not on this machine")
class CaveArenas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.places = {path.stem: Place(path) for path in caverns()}

    def each(self):
        return self.places.values()

    def none(self, found, what):
        if found:
            self.fail(f"{len(found)} {what}: {sorted(found)[:12]}")

    def test_every_block_is_one_the_game_has(self):
        for p in self.each():
            self.none({n for n, _ in p.blocks.values() if not p.info.exists(n)}, "blocks no item file ships")

    def test_the_cave_is_sealed(self):
        for p in self.each():
            xs, ys, zs = zip(*p.blocks)
            x, y, z = p.arrival
            self.assertIsNone(p.probe.leak((x, y + 1, z), ((min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)))))

    def test_all_that_stands_in_it_has_room(self):
        for p in self.each():
            added = {tuple(b["At"]) for kind in ("Blocks", "Containers") for b in p.spec.get(kind, [])}
            for kind, (x, y, z) in p.stood:
                here = [n for h in (0, 1) for n in [p.blocks.get((x, y + h, z))] if n and (h or (x, y, z) not in added)]
                self.assertFalse(here, f"{kind} at {(x, y, z)} holds {here}")
                self.assertIn((x, y - 1, z), p.probe.shut, f"{kind} at {(x, y, z)} has no ground")

    def test_the_whole_floor_is_walked_to_from_the_arrival(self):
        for p in self.each():
            reached = {(x, z) for x, _, z in p.walked}
            self.none(p.floor - reached, "floor cells are cut off")
            beside = {(x + dx, z + dz) for x, z in reached for dx, dz in caves.SIDES + ((0, 0),)}
            self.none({at for _, at in p.stood if (at[0], at[2]) not in beside}, "of what stands in it are cut off")

    def test_no_player_gets_onto_a_ledge(self):
        for p in self.each():
            self.none({f for f in p.jumped if (f[0], f[2]) not in p.under}, "spots off the floor can be jumped to")
            self.none(p.jumped - p.walked, "spots can be jumped to and not walked to, so the boss cannot follow")

    def test_a_falling_thing_starts_in_clear_air(self):
        for p in self.each():
            need = p.fight["Drop"] + p.fight["Spare"]
            self.none({f for f in p.jumped if (f[0], f[2]) in p.under - p.way and not p.probe.clear_over(*f, need)},
                      f"spots have under {need} blocks of air over them")

    def test_the_boss_gets_at_every_spot(self):
        for p in self.each():
            self.assertTrue(p.stalked, "the boss has no room at his own marker")
            reach = p.fight["Reach"]
            near = [(dx, dz) for dx in range(-4, 5) for dz in range(-4, 5) if math.hypot(dx, dz) <= reach - 0.5]
            stood = {}
            for x, y, z in p.stalked:
                stood.setdefault((x, z), []).append(y)
            self.none({(x, y, z) for x, y, z in p.jumped if not any(
                abs(y - h) <= 2 for dx, dz in near for h in stood.get((x + dx, z + dz), ()))}, "spots are out of his reach")

    def test_the_rooms_lie_within_the_fights_range(self):
        for p in self.each():
            far = p.fight["Range"]
            corner = {(x, z): max(math.hypot(x + a - p.centre[0] - 0.5, z + b - p.centre[2] - 0.5)
                                  for a in (0, 1) for b in (0, 1)) for x, z in p.rooms}
            self.none({c for c, d in corner.items() if d > far}, f"floor cells lie past {far}")
            x, _, z = p.arrival
            self.assertGreater(math.hypot(x - p.centre[0], z - p.centre[2]), far, "the arrival is inside the fight")

    def test_no_ground_is_slippery(self):
        for p in self.each():
            def friction(name):
                return ((p.info._doc(name).get("BlockType") or {}).get("MovementSettings") or {}).get("Friction", 1)
            under = {(x, y, z): p.probe.names[(x, math.ceil(y) - 1, z)] for x, y, z in p.jumped}
            self.none({f for f, name in under.items() if friction(name) < SLIPPERY}, "spots are ice underfoot")

    def test_nothing_hurts_but_what_looks_hot(self):
        for p in self.each():
            def touch(name):
                return ((p.info._doc(name).get("BlockType") or {}).get("Interactions") or {}).get("Collision")
            self.none({n for n, _ in p.blocks.values() if touch(n)} - set(p.fight["Burns"]), "blocks hurt at a touch")

    def test_what_a_big_block_fills_is_written(self):
        for p in self.each():
            held = {c for c, _ in p.stood} | {tuple(b["At"]) for b in p.spec.get("Blocks", [])}
            self.none({c for c, (name, turn) in p.blocks.items() if c not in held and p.info.get(name).fillers(turn)},
                      "blocks reach past their own cell and write no filler")


if __name__ == "__main__":
    unittest.main()
