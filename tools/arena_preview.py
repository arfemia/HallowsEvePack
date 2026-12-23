#!/usr/bin/env python3
"""Draws a boss arena as a player standing in it would see it, for review (the pictures are never shipped).

    python -I tools/arena_preview.py Christmas_Thieves_Camp --out <folder>
    python -I tools/arena_preview.py Christmas_Thieves_Camp --out <folder> --prefab <file> --void --only entry-north
    python -I tools/arena_preview.py Christmas_Thieves_Camp --out <folder> --eye 0,2.6,23 --look 45,10

The arena is a spec under tools/arenas/; the views are its Previews list: {"Name": n, "At": [x, y, z], "Looks": [[label,
yaw, pitch], ...]}, the eye in blocks counted from the prefab's anchor, yaw 0 north, 90 west, 180 south, 270 east.
Without --prefab the shipped prefab is drawn, in the world its dungeon opens: the instance's flat ground, its sky and
fog read from the environment's weather. --void draws it over nothing under the default clear sky instead.

The drawing is CommonLib's tools/buildkit/persp.py, which commonlib.py finds, and its limits are that file's: every
block in the one colour the game computes for it, no texture, cloud, sun, cast shadow or falling snow, and fog growing
in a straight line over the weather's FogDistance. Shapes, heights and what stands before what are the game's own.
"""
import argparse
import os
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PACK = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import commonlib  # noqa: E402,F401  (puts CommonLib's build kit on the path)
from buildkit import blockinfo, persp, views  # noqa: E402
from buildkit import prefabio as pio  # noqa: E402

HOUR = 8


def world_of(spec, vanilla):
    """(sky, ground block) of the world the arena's dungeon opens in, from its instance's template."""
    for path in sorted((PACK / "Server" / "ZiggfreedCommon" / "Dungeons").rglob("*.json")):
        doc = pio.load_json(path)
        if "Server/Prefabs/" + doc.get("Area", {}).get("Prefab", "") == spec["Output"] and "Instance" in doc:
            gen = pio.load_json(PACK / "Server" / "Instances" / doc["Instance"] / "instance.bson")["WorldGen"]
            ground = [layer for layer in gen["Layers"] if "BlockType" in layer][-1]
            env = pio.load_json(views.find(PACK / "Server", "Environments", ground["Environment"])[0])
            name = env["WeatherForecasts"][str(HOUR)][0]["WeatherId"]
            return views.sky(name, [PACK / "Server", vanilla], HOUR), ground["BlockType"]
    return views.CLEAR_SKY, None


def scene(spec, prefab_path, void):
    """(faces, sky) of the arena, as views.draw_all takes a scene."""
    vanilla = blockinfo.vanilla_server(str(TOOLS))

    class Look(blockinfo.BlockInfo):
        """A cube the game sinks a little to the foot (snow) is still drawn as a cube."""

        def get(self, name):
            blk = super().get(name)
            if not blk.model and len(blk.boxes) == 1 and not blk.full:
                (x0, y0, z0), (x1, y1, z1) = blk.boxes[0]
                if (x0, y0, z0, x1, z1) == (0, 0, 0, 1, 1) and y1 > 0.8:
                    blk.full = blk.opaque = True
            return blk

    info = Look([vanilla, str(PACK / "Server")])
    prefab = pio.load_prefab(str(prefab_path))
    cells = {c: (b["name"], b.get("rotation", 0)) for c, b in prefab.blocks.items() if b["name"] not in ("Empty", "Barrier")}
    faces = persp.Faces(info, cells)
    sky, ground = (views.CLEAR_SKY, None) if void else world_of(spec, vanilla)
    if ground:
        plain(faces, cells, info.get(ground).rgb, sky["fog_far"])
    return faces, sky


def plain(faces, cells, colour, far):
    """The world's own flat ground, level with y 0, out to where the fog takes it."""
    held = {(x, z) for x, y, z in cells if y == 0}
    xs, zs = [c[0] for c in cells], [c[2] for c in cells]
    x0, x1, z0, z1 = min(xs) // 8 * 8, max(xs) // 8 * 8 + 8, min(zs) // 8 * 8, max(zs) // 8 * 8 + 8
    for z in range(z0, z1):
        for x in range(x0, x1):
            if (x, z) not in held:
                faces.faces.append((2, x, 0, z, x + 1, 1, z + 1) + colour)
    far = int(far) // 8 * 8 + 8
    for z in range(z0 - far, z1 + far, 8):
        for x in range(x0 - far, x1 + far, 8):
            if not (x0 <= x < x1 and z0 <= z < z1):
                faces.faces.append((2, x, 0, z, x + 8, 1, z + 8) + colour)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("arena")
    parser.add_argument("--out", required=True)
    parser.add_argument("--prefab", help="draw this prefab in place of the shipped one")
    parser.add_argument("--void", action="store_true", help="over nothing, under a clear sky")
    parser.add_argument("--only", help="views whose name holds this text")
    parser.add_argument("--prefix", default="")
    parser.add_argument("--eye", help="x,y,z: one view from here in place of the spec's")
    parser.add_argument("--look", default="0,0", help="yaw,pitch for --eye")
    parser.add_argument("--size", default="1280x720")
    parser.add_argument("--fov", type=float, default=85.0)
    args = parser.parse_args(argv)
    spec = pio.load_json(TOOLS / "arenas" / (args.arena + ".json"))
    os.makedirs(args.out, exist_ok=True)
    if args.eye:
        yaw, pitch = map(float, args.look.split(","))
        shots = [("view", tuple(map(float, args.eye.split(","))), yaw, pitch)]
    else:
        shots = [(f"{p['Name']}-{label}", tuple(p["At"]), yaw, pitch)
                 for p in spec.get("Previews", []) for label, yaw, pitch in p["Looks"]]
    jobs = [(os.path.join(args.out, f"{args.prefix}{name}.png"), eye, yaw, pitch) for name, eye, yaw, pitch in shots
            if not args.only or args.only in name]
    setup = (spec, args.prefab or PACK / spec["Output"], args.void)
    for path in views.draw_all(jobs, scene, setup, tuple(map(int, args.size.split("x"))), args.fov):
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
