#!/usr/bin/env python3
"""The unseen lid of a bowl arena stays above the sleigh, whatever a player climbs, and its walls hold no empty slot.

    python -I tools/test_arena_bowl.py

Read off the shipped prefab, so it needs none of the game's files.
"""
import collections
import json
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import arena_bowl  # noqa: E402


class LidTest(unittest.TestCase):
    def test_the_sleigh_stays_under_the_lid_over_the_highest_spot_a_player_can_reach(self):
        seen = 0
        for path in sorted((TOOLS / "arenas").glob("*.json")):
            spec = json.loads(path.read_text(encoding="utf-8"))
            if "Bowl" not in spec:
                continue
            seen += 1
            doc = arena_bowl.resolved(spec["Bowl"], TOOLS.parent)
            fight, wall = doc["Fight"], doc["Curtain"]["Block"]
            prefab = json.loads((TOOLS.parent / spec["Output"]).read_text(encoding="utf-8"))
            anchor = [prefab["anchor" + axis] for axis in "XYZ"]
            blocks = {tuple(b[k] - a for k, a in zip("xyz", anchor)): b["name"] for b in prefab["blocks"] if b["name"] != "Empty"}
            lid = min(y for (x, y, z), name in blocks.items() if name == wall and (x, z) == tuple(doc["Centre"]))
            stood = {cell for cell, name in blocks.items() if name != wall}
            # the mountains are a shell, whose hollow no player gets into
            stood |= {(x, up, z) for (x, y, z), name in blocks.items() if name.startswith(("Rock_", "Soil_")) for up in range(y)}
            feet = arena_bowl.footings(stood)
            climb = fight["Climb"]
            reached = arena_bowl.walk(feet, tuple(doc["Arrival"]), collections.defaultdict(int), climb["Up"], climb["Across"], climb["Slope"])
            highest = max(reached, key=lambda c: (c[1], c))
            self.assertGreater(len(reached), 1000, "the camp's floor is not where this looks for it")
            self.assertLessEqual(arena_bowl.lid_over(fight, highest[1]), lid, f"{path.stem}: a player can stand at {highest}")
        self.assertTrue(seen, "no arena has a Bowl")

    def test_no_wall_holds_an_empty_cell_a_sight_line_could_end_in(self):
        # A Blink puts a player where its ray stops (BlockRaystep: the first Solid block): in a slot one block high that
        # is his head, with his body in the rock under it.
        for path in sorted((TOOLS / "arenas").glob("*.json")):
            spec = json.loads(path.read_text(encoding="utf-8"))
            if "Bowl" not in spec:
                continue
            doc = arena_bowl.resolved(spec["Bowl"], TOOLS.parent)
            prefab = json.loads((TOOLS.parent / spec["Output"]).read_text(encoding="utf-8"))
            anchor = [prefab["anchor" + axis] for axis in "XYZ"]
            blocks = {tuple(b[k] - a for k, a in zip("xyz", anchor)): b["name"] for b in prefab["blocks"] if b["name"] != "Empty"}
            rock = {doc["Floor"]["Snow"], *doc.get("PeakRock", []), *doc["Lip"]["Rock"], *doc["Lip"].get("Fallen", {}).get("Rock", [])}
            rock |= {name for ridge in doc["Ridges"] for name in ridge["Rock"]}
            lo, hi = [min(c[i] for c in blocks) for i in range(3)], [max(c[i] for c in blocks) for i in range(3)]
            x, y, z = doc["Arrival"]
            seen, todo = {(x, y + 1, z)}, [(x, y + 1, z)]
            while todo:
                x, y, z = todo.pop()
                for cell in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                    if cell not in seen and cell not in blocks and all(lo[i] <= cell[i] <= hi[i] for i in range(3)):
                        seen.add(cell)
                        todo.append(cell)
            slots = sorted(c for c in seen if blocks.get((c[0], c[1] + 1, c[2])) in rock and blocks.get((c[0], c[1] - 1, c[2])) in rock)
            if slots:
                self.fail(f"{path.stem}: {len(slots)} empty cells one block high in the rock, the first {slots[:8]}")


if __name__ == "__main__":
    unittest.main()
