"""Grows a mountain bowl around a boss arena's source prefab, from data: the `Bowl` key of a spec under tools/arenas/.

arena_markers.py calls it (run that, never this file). Its rolls and curves are the noise of CommonLib's build kit,
which commonlib.py finds. The bowl is one height field. Everything in it is measured from the edge of the play floor,
so a wider floor pushes the cliffs, the ridges and their trees out with it, and one edit to `Floor.Circles` and a
rerun is the whole change.

Cells are [x, y, z] (or [x, z] on the ground) counted from the prefab's anchor, x east, y up, z south; y 0 is the
floor's own layer and y 1 where a player stands. A bearing is a compass angle seen from `Centre`: 0 north, 90 east,
180 south, 270 west. Lengths are blocks. The keys:

  Seed       the number every roll of the ground comes from: another number is another mountain of the same shape
  Centre     [x, z]: what bearings and distances count from (the middle of the fight)
  Reach      how far from Centre the ground is built, east, west, north and south
  Skyline    the least, in degrees over a player's level eye, the mountains may stand from any spot of the floor, any
             way he turns (looked for from every cell, a degree at a time): what keeps the flat world past them out
             of sight
  Arrival    [x, y, z]: where a party lands (kept clear, and where every walk below starts)
  Fight      what the fight needs of the place, held by every run:
             Level     the floor lies dead flat this far from Centre
             Open      nothing at all stands this near Centre: the wreck's spot, the safe ground under a flier
             Air       [radius, height]: nothing but Piles, PileTop high at most, stands lower than height within radius
             Over      [from, to]: nothing at all between these heights over any floor, nor within Edge blocks past it,
                       nor anywhere within Round of Centre: the air a flier has to itself. The lip may stand under it
             Within    no floor lies further than this from Centre, so no player stands past the fight's own reach
             Climb     {"Up", "Across", "Slope"}: how a player gets about, taken as more than he can do. From any footing
                       he reaches another at most Up blocks higher; over a gap of at most Across blocks to one level with
                       him, and Slope blocks less of it for each block up, more for each block down. No chain of such jumps
                       from Arrival, over everything that stands on the floor, may end past the floor's edge. The game's
                       own numbers (MovementConfig's JumpForce 11.8 and sprint of 7 blocks a second, falling at 32) make
                       2.2 blocks up and 5.8 across; the rest is for the ledge grab, whose reach only the client knows.
                       This keeps the cliffs looking like the end of the camp; what holds a player in whatever he does
                       (a sword's lunge, a slam, a pack's own leap) is Curtain
             Strafe    the row the flier fires at a player, in the numbers of the fight's own flight files: it flies
                       Height blocks over his feet, from Back blocks before him to Past blocks beyond the last ring, north,
                       east, south or west by the quarter of the floor the flier is over. It flies one only from within
                       Camp of Centre, at a player within Stray of it, so near a quarter's edge both ways count. Each of
                       Rings lies that many blocks before him, or past him below 0. For every spot a player can be flown
                       at, the air of each way is clear, Wide blocks to both sides, from 1 block under the row to Tall over
                       that, and each ring lies on the floor. The mountains are held down under these rows, and under
                       Round, as they are grown
             Dive      the flier's way down at a player, in the numbers of the fight's own flight file, which counts them from
                       his feet: from anywhere on Swing ([across, up, along] from Centre's floor, the oval it swings on)
                       it flies level, Height over him, until it is From blocks off, then straight at a point 2 over him
                       until it is Reach off. Its body takes Body [side, top] blocks to each side and over it. Over every
                       spot a player can stand on, the level flight meets no mountain and no tree, and of all the ways
                       down no more than the share Brush touch one: a cliff's corner beside a player who hugs it. The
                       camp's own things (the source, Piles, Stamps, Blocks) may stand in it: they are what a player hides
                       behind
             Rise      {"Jump", "Overshoot"}: how high the flier gets. It keeps the Height of Strafe or Dive, whichever
                       is more, over the feet of the player it is after, who may Jump, and may pass that by Overshoot
                       before it turns; its body stands over its own feet by Dive.Body. The highest spot a player can
                       reach by Climb plus all of that has to stay under Curtain.Top
  Floor      Circles   [{"At": [x, z], "Radius": r}]: the play floor is their blend, its edge roughened by up to Rough
             Snow, SnowHalf   the snow block and its half
             Bare      [{"Share": 0..1, "Grain": g, "Blocks": [...]}]: ground showing through the snow in patches
             Drift     how high the drifts on the floor roll; Bank how high the snow heaps against the cliff's foot;
                       both only past Fight.Level, and flat around everything the spec stands on the floor
             Paths     [{"Through": [[x, z], ...], "Width": w, "Blocks": [...]}]: trodden ground through the snow.
                       "Curve": true bends it smoothly through its points. "Runners" {"Apart", "Width", "Blocks"} makes
                       it a sleigh's track: two unbroken lines that far apart (at least 1.5 wide, so no cell of one
                       touches the next by a corner alone), Blocks the ground between and just past them
             Scatter   [{"Block": id, "One in": n, "Within": e}]: a dressing block on one floor cell in n, no more
                       than Within blocks in from the edge
  Curtain    {"Block", "Top"}: the wall no move gets through, whatever carries a player at it. Block is the game's own
             unseen one, solid to everything that moves. It stands along the outside of the air the fight has to itself
             (the floor, Edge past it, Round, every column a strafe may fly over), from the rock up to Top, and lies
             across all of that at Top; a cell the rock already closes gets none. Top must clear Fight.Rise over the
             highest spot a player can stand on. No block of a tree or a stamp may stand in it
  Lip        the unclimbable foot of the mountains: Height [low, high] of its top over the floor, Width of the ledge
             behind it, Shoulder how much higher the ledge heaves in places, Rock its blocks (the first most often), Solid
             how far past the floor's edge the ground is whole, seen or not, so nobody who gets over the lip by some
             other means falls through the shell
             Four more, each left out for a plain wall:
             Buttress  {"Out", "Grain"}: noses of rock and clefts, the floor's edge moved up to Out blocks either way
             Beds      {"Thick": [least, most], "Heave", "Grain", "Slots", "Drift", "Step"}: Rock lies in beds that run
                       along the wall, Thick rows deep, heaving by Heave rows about every Grain blocks. Slots is the share
                       of the beds' feet cut one row back, too low to stand in, and Drift the low block lying in each:
                       no cell of a wall is left empty, since a sight line that ends in one (a Blink's) would put a
                       player's head there and his body in the rock. The ledge heaves in treads of Step blocks
             Overhang  {"Share", "Grain", "Ice", "Ice one in"}: with Beds, broken ledges, one block out over the floor along Share of
                       the edge, each with a gap no player fits in, Ice in one gap cell of so many
             Fallen    {"Within", "One in", "Share", "Grain", "Size": [least, most], "Top", "Snowed", "Rock"}: rock lying on
                       the floor within Within of the edge, in Share of its length, lumps of Size blocks up to Top high,
                       the share Snowed under snow; none stands where a player could jump from it to the lip
             Buttress and Overhang keep off whatever stands high on the floor near the edge, a step up to the lip
  Ridges     rings of crag behind the lip, near to far: At (blocks out from the floor's edge to the crest), Width (from
             foot to crest), Height [low, high], Grain (how long one crag is), Rock
  Gaps       [{"Bearing": b, "Width": degrees, "Drop": 0..1, "Ridges": [n, ...]}]: where a ridge falls away (a pass, a
             notch that shows a far peak); Ridges counts from 0 and may be left out for all
  Peaks      [{"Bearing": b, "Distance": d, "Height": h, "Radius": r}]: the far mountains; PeakRock their blocks
  Falls      [{"Bearing": b, "Width": w}]: a frozen waterfall down the first ridge and the lip, of FallIce blocks
  Piles      Parcels {name: {"Size": [x, y, z], "Paper": id, "Ribbon": id}} or {name: {"Block": id}}; "Lies": true lays a
             trunk along the longer side of its Size;
             Shapes {name: [{"Parcel": name, "At": [x, y, z]}]}; Places [{"Shape": name, "At": [x, z], "Turn": 0..3}]:
             heaps of presents, a shape's cells counted from its place's middle on the floor
  Stamps     [{"Prefab": path, "At": [x, y, z], "Pad": r, "From": y, "Leave": [ids], "Swap": {id: id}}]: one of the game's
             own prefabs set down with its anchor row at y, its rows below From (1) and the Leave blocks left out; Pad
             levels the mountain to y within r of it. No spawner in it is set down. The path is the one under the game's Server/Prefabs/, without
             .prefab.json; arena_markers.py --vendor copies what Stamps and Groves name off this machine's game
  Groves     [{"Prefabs": [paths], "Out": [from, to], "Count": n, "Apart": d}]: trees strewn between two distances out
             from the floor's edge, on the ground as it lies

Only what can be seen from the fight is built: each column holds the cells that show over its neighbours, and what no eye
over the floor, up to EYE_Y high, could see past the ridges in front is left out, but for Lip.Solid. The mountains are a
shell, so the world the arena is pasted in must bring its own ground level with y 0 (the Christmas_Thieves_Camp instance
does).

A bowl that breaks a promise raises rather than writes, and --check builds it again: Fight's, Skyline's, Lip.Solid's,
Curtain's (air poured in where a player can stand gets neither past it nor under the mountains, by a face or a corner),
and everything the spec stands on the floor on level ground inside the edge, in walking reach of Arrival.

Any value may be {"Read": file, "Key": path} in place of a number: the value another of the pack's JSON files holds, so a
number the fight owns stays in the fight's file alone. The path names each key on the way down, parted by "/"; a "*" in
it stands for every key or row there, and makes a list of what is found.
"""
import json
import math

import commonlib  # noqa: F401  (puts CommonLib's build kit on the path)
import vanilla_files
from buildkit import cliffs
from buildkit.noise import between, crease, ease, noise, roll, rough, segment_distance

EYE_Y = 17.0
EYES = 1.62
FLOOR_TOP = 2
PERCH = 4  # a thing this high on the floor is a step up to the lip
SPARE = 2
NORTH, EAST, SOUTH, WEST = (0, -1), (1, 0), (0, 1), (-1, 0)
FACES = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
AROUND = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dy or dz]
RAYS = 1100
STANDS = 15  # the game's own mark (BlockPhysics.IS_DECO_VALUE) for a placed block that never falls for want of support
HANGS = 8  # the rotation of a block the game hangs from the one over it (VariantRotation UpDown)
LIES = (5, 4)  # the rotations of a trunk lying along x and along z


# ----------------------------------------------------------------------------------------------------------------
# The height field


class Bowl:
    def __init__(self, doc, level, tall=()):
        """`level` lists the (x, z, radius) spots whose ground lies flat, `tall` the (x, z) of what stands on the floor
        high enough to jump to the lip from: the rock leans no nearer to it."""
        self.doc = doc
        self.seed = doc["Seed"]
        self.cx, self.cz = doc["Centre"]
        self.reach = doc["Reach"]
        self.level = level
        lip = doc["Lip"]
        beds = lip.get("Beds")
        if beds and "Drift" not in beds:
            raise ValueError("Bowl: Lip.Beds has no Drift, the low block that lies in each slot")
        self.beds = beds and cliffs.Beds(lip["Rock"], beds["Thick"], beds["Heave"], beds["Grain"], self.seed + 500)
        self.cut = set()
        self.leans = {}
        climb = doc["Fight"]["Climb"]
        far = climb["Across"] + climb["Up"]
        self.by_tall = {(x + dx, z + dz) for x, z in tall for dx in range(-far, far + 1) for dz in range(-far, far + 1)
                        if math.hypot(dx, dz) <= far}
        self.tracks = [(path, curve(path["Through"]) if path.get("Curve") else path["Through"])
                       for path in doc["Floor"].get("Paths", [])]
        self.pads = [(s["At"][0], s["At"][2], s["Pad"], s["At"][1]) for s in doc.get("Stamps", []) if "Pad" in s]
        self.out = {}
        self.top = {}
        self.half = set()
        self.rock = {}
        r = self.reach
        for z in range(self.cz - r, self.cz + r + 1):
            for x in range(self.cx - r, self.cx + r + 1):
                self.out[(x, z)] = self.edge(x, z)
        self.flown = self._flown()
        self.lid = doc["Curtain"]["Top"]
        self.room = {cell for cell, s in self.out.items() if s <= doc["Fight"]["Edge"] or cell in self.flown}
        self.rim = {(x + dx, z + dz) for x, z in self.room for dx, _, dz in AROUND} - self.room
        for x, z in self.out:
            self._column(x, z)

    def edge(self, x, z):
        """How far (x, z) lies outside the play floor's edge: below 0 on the floor."""
        floor = self.doc["Floor"]
        s = None
        for circle in floor["Circles"]:
            d = math.hypot(x - circle["At"][0], z - circle["At"][1]) - circle["Radius"]
            if s is None:
                s = d
            else:
                h = max(6.0 - abs(s - d), 0.0) / 6.0
                s = min(s, d) - h * h * 1.5
        s += (rough(x, z, 9.0, self.seed + 1, 2) - 0.5) * 2.0 * floor["Rough"]
        nose = self.doc["Lip"].get("Buttress")
        if not nose:
            return s
        by = cliffs.buttress(x, z, nose["Out"], nose["Grain"], self.seed + 520)
        if (x, z) in self.by_tall if by < 0 else math.hypot(x - self.cx, z - self.cz) > self.doc["Fight"]["Within"] - 2:
            return s
        return s - by

    def bearing(self, x, z):
        return math.degrees(math.atan2(x - self.cx, self.cz - z)) % 360.0

    def ways(self, x, z):
        """The ways a strafe may be flown at a player who stands at (x, z)."""
        strafe = self.doc["Fight"]["Strafe"]
        dx, dz = x - self.cx, z - self.cz
        if math.hypot(dx, dz) > strafe["Camp"] + strafe["Stray"]:
            return
        north_east, north_west = (dx - dz) / math.sqrt(2), (-dx - dz) / math.sqrt(2)
        for way, east, west in ((NORTH, 1, 1), (EAST, 1, -1), (WEST, -1, 1), (SOUTH, -1, -1)):
            off = math.hypot(max(0.0, -east * north_east), max(0.0, -west * north_west))
            if off <= strafe["Stray"]:
                yield way

    def row(self, x, z, way):
        """The columns a strafe flown `way` at a player at (x, z) passes over."""
        strafe = self.doc["Fight"]["Strafe"]
        wide = strafe["Wide"]
        end = strafe["Past"] - min(strafe["Rings"])
        for along in range(-strafe["Back"] - wide, end + wide + 1):
            for side in range(-wide, wide + 1):
                yield (x + way[0] * along + way[1] * side, z + way[1] * along + way[0] * side)

    def near(self, x, z):
        """Whether (x, z) lies in the round of air the flier has to itself."""
        return math.hypot(x - self.cx, z - self.cz) <= self.doc["Fight"]["Round"]

    def _flown(self):
        """Every column a strafe may fly over."""
        flown = {cell for cell in self.out if self.near(*cell)}
        for (x, z), s in self.out.items():
            if s <= 0:
                for way in self.ways(x, z):
                    flown.update(self.row(x, z, way))
        return flown

    def inside(self, cell):
        """Whether a cell lies in the air Curtain closes off; the ground under y 1 is the world's own."""
        return 1 <= cell[1] < self.lid and (cell[0], cell[2]) in self.room

    def _floor(self, x, z, s):
        floor = self.doc["Floor"]
        drift = max(0.0, rough(x, z, 15.0, self.seed + 2, 2) - 0.42) / 0.4 * floor["Drift"]
        bank = ease((s + 6.0) / 6.0) * floor["Bank"] * (0.35 + 0.9 * noise(x, z, 8.0, self.seed + 3))
        level = self.doc["Fight"]["Level"]
        h = (drift + bank) * ease((math.hypot(x - self.cx, z - self.cz) - level) / 2.5)
        for lx, lz, r in self.level:
            h *= ease((math.hypot(x - lx, z - lz) - r) / 4.0)
        for path, through in self.tracks:
            h *= 0.25 + 0.75 * ease((path_distance(through, x, z) - path["Width"] * 0.4) / 3.0)
        return min(FLOOR_TOP, int(h * 2 + 0.5) / 2.0)

    def _column(self, x, z):
        doc, seed = self.doc, self.seed
        cell = (x, z)
        s = self.out[cell]
        if s <= 0:
            h = self._floor(x, z, s)
            self.top[cell] = int(h)
            if h != int(h):
                self.half.add(cell)
            return
        for px, pz, pr, py in self.pads:
            if math.hypot(x - px, z - pz) <= pr and s > 1.5:
                self.top[cell], self.rock[cell] = py, -1
                return
        lip = doc["Lip"]
        ledge = lip["Width"] + 5.0 * noise(x, z, 14.0, seed + 5)
        best, owner = 0.0, -1
        if s < ledge + 6:
            best = between(lip["Height"], rough(x, z, 7.0, seed + 4, 2))
            heave = lip["Shoulder"] * ease(noise(x, z, 12.0, seed + 6) * 2.4 - 0.9)
            if self.beds:
                best += cliffs.stepped(heave * ease((s - 2.0) / 5.0), lip["Beds"]["Step"], seed + 510, x, z)
            else:
                best += ease((s - 2.5) / 3.0) * heave
            best *= 1.0 - ease((s - ledge) / 6.0)
        angle = self.bearing(x, z)
        for i, ridge in enumerate(doc["Ridges"]):
            t = (s - ridge["At"] + (rough(x, z, 11.0, seed + 7 + i, 2) - 0.5) * 8.0) / ridge["Width"]
            if t <= -1.0 or t >= 1.6:
                continue
            swell = 1.0 - abs(t) ** 1.5 if t < 0 else 1.0 - (t / 1.6) ** 1.3
            h = between(ridge["Height"], ease(rough(x, z, ridge["Grain"], seed + 20 + i, 2) * 1.6 - 0.3))
            h *= swell * (0.55 + 0.6 * crease(x, z, ridge["Grain"] * 0.45, seed + 30 + i))
            for gap in doc.get("Gaps", []):
                if i in gap.get("Ridges", (i,)):
                    away = abs((angle - gap["Bearing"] + 180.0) % 360.0 - 180.0) / (gap["Width"] / 2.0)
                    h *= 1.0 - gap["Drop"] * ease(1.6 * (1.0 - away) + 0.3)
            step = 3.0 + i
            q = (h + 2.5 * noise(x, z, 17.0, seed + 40 + i)) / step
            h = step * (math.floor(q) + ease((q - math.floor(q) - 0.45) / 0.4))
            if h > best:
                best, owner = h, i
        for p, peak in enumerate(doc.get("Peaks", [])):
            a = math.radians(peak["Bearing"])
            dx = x - self.cx - math.sin(a) * peak["Distance"]
            dz = z - self.cz + math.cos(a) * peak["Distance"]
            d = math.hypot(dx, dz) / peak["Radius"]
            if d >= 1.0 or s < 12:
                continue
            grain = peak["Radius"]
            folds = crease(x + p * 977, z - p * 613, grain * 0.62, seed + 60, 4)
            h = peak["Height"] * (1.0 - d) ** 1.12 * (1.0 + (folds - 0.62) * 1.25 * min(1.0, d * 3.2))
            if h > best:
                best, owner = h, len(doc["Ridges"])
        if cell in self.flown or s <= doc["Fight"]["Edge"]:
            best = min(best, doc["Fight"]["Over"][0] - 1)
        self.top[cell] = max(0, int(best))
        self.rock[cell] = owner

    # ------------------------------------------------------------------------------------------------------------
    # What can be seen

    def eyes(self):
        """Spots spread over the floor, its rim most of all, each EYE_Y up: over a height field a higher eye sees all a
        lower one does, so these stand for every head and every sleigh's eye below them."""
        spots = [(self.cx, self.cz)]
        for circle in self.doc["Floor"]["Circles"]:
            x, z = circle["At"]
            spots.append((x, z))
            for k in range(8):
                a = math.pi * k / 4.0
                spot = (int(round(x + math.sin(a) * circle["Radius"] * 0.93)),
                        int(round(z + math.cos(a) * circle["Radius"] * 0.93)))
                if self.out.get(spot, 1) < -0.5:
                    spots.append(spot)
        chosen = []
        for spot in spots:
            if all(math.hypot(spot[0] - c[0], spot[1] - c[1]) >= 12 for c in chosen):
                chosen.append(spot)
        return chosen

    def seen(self):
        """{column: the lowest y an eye sees there}; a column no eye sees is not in it."""
        low = {}
        top = self.top
        for ex, ez in self.eyes():
            for k in range(RAYS):
                a = 2.0 * math.pi * k / RAYS
                dx, dz = math.sin(a), math.cos(a)
                horizon = -1e9
                t = 1.0
                while True:
                    cell = (int(math.floor(ex + 0.5 + dx * t)), int(math.floor(ez + 0.5 + dz * t)))
                    h = top.get(cell)
                    if h is None:
                        break
                    slope = (h + 1 - EYE_Y) / t
                    if slope >= horizon:
                        y = EYE_Y + horizon * t
                        if y < low.get(cell, 1e9):
                            low[cell] = y
                        horizon = slope
                    t += 0.9
        wide = {}
        for (x, z), y in low.items():
            for nx in (x - 1, x, x + 1):
                for nz in (z - 1, z, z + 1):
                    if y < wide.get((nx, nz), 1e9):
                        wide[(nx, nz)] = y
        return wide

    def skyline(self):
        """The lowest the mountains ever stand against the sky, in degrees over a player's level eye: (angle, the floor
        cell, the bearing), over the whole floor and all round."""
        worst, bar = (90.0, None, None), 1e9
        top, out, floor = self.top, self.out, math.floor
        rays = [(k, math.sin(math.radians(k)), -math.cos(math.radians(k))) for k in range(360)]
        last = [1.0] * 360  # how far off the ray of this bearing cleared the lowest, from the cell before: most often there again
        for (x, z), s in out.items():
            if s > 0:
                continue
            eye = top[(x, z)] + 1 + EYES
            for k, dx, dz in rays:
                t = last[k]
                h = top.get((floor(x + 0.5 + dx * t), floor(z + 0.5 + dz * t)))
                if h is not None and h + 1 - eye >= bar * t:
                    continue
                best, t = -1e9, 1.0
                while best < bar:  # a ray that clears the lowest found so far is done
                    cell = (floor(x + 0.5 + dx * t), floor(z + 0.5 + dz * t))
                    h = top.get(cell)
                    if h is None:
                        bar, worst = best, (math.degrees(math.atan(best)), (x, z), k)
                        break
                    inside = -out[cell] - 6.0  # nothing over the floor shuts out the sky, so cross it in one stride
                    if inside > 1.0:
                        t += inside
                        continue
                    slope = (h + 1 - eye) / t
                    if slope > best:
                        best = slope
                        last[k] = t
                    t += 1.0
        return worst

    # ------------------------------------------------------------------------------------------------------------
    # The blocks

    def _fall(self, x, z):
        """The frozen waterfall this column belongs to, or None."""
        dx, dz = x - self.cx, z - self.cz
        for fall in self.doc.get("Falls", []):
            a = math.radians(fall["Bearing"])
            along = dx * math.sin(a) - dz * math.cos(a)
            across = dx * math.cos(a) + dz * math.sin(a)
            if along > 0 and abs(across + (noise(x, z, 6.0, self.seed + 80) - 0.5) * 3) <= fall["Width"] / 2.0:
                return fall
        return None

    def _bare_rock(self, x, z, h, owner):
        """Whether the snow has slid off this column: the steeper the ground round it, the likelier, in patches."""
        top = self.top
        gx = top.get((x + 2, z), h) - top.get((x - 2, z), h)
        gz = top.get((x, z + 2), h) - top.get((x, z - 2), h)
        steep = math.hypot(gx, gz) / 4.0
        if owner == -1 and noise(x, z, 13.0, self.seed + 89) > 0.64:
            return False
        far = owner == len(self.doc["Ridges"])
        patch = rough(x, z, 9.0 if far else 6.0, self.seed + 90, 3) - 0.5
        return steep + patch * (5.0 if far else 3.0) > (2.0 if far else 1.6)

    def _face(self, x, y, z, depth, drop, rocks, bare):
        """The block `depth` under the top of a column that stands `drop` over its lowest neighbour."""
        snow = self.doc["Floor"]["Snow"]
        seed = self.seed
        if self.beds and self.rock[(x, z)] in (-1, 0):
            if depth == 0 or drop < self.rock[(x, z)] + 3 or depth <= 3.2 * (noise(x, z, 5.0, seed + 91) - 0.55):
                return snow
            return self.beds.at(x, y, z)[3]
        if depth <= (-0.5 if bare else 0.0) + 2.6 * (noise(x, z, 4.0, seed + 91) - 0.45) or (depth == 0 and not bare):
            return snow
        if not bare and (drop <= 2 or depth <= 5):
            return snow
        band = noise((x + z) * 0.35, y + 4.0 * noise(x, z, 7.0, seed + 92), 2.6, seed + 93)
        return rocks[min(len(rocks) - 1, int(band * band * len(rocks) * 1.3))]

    def ground(self, seen):
        """{cell: block id} of the floor and the mountains."""
        doc, floor = self.doc, self.doc["Floor"]
        snow, half = floor["Snow"], floor["SnowHalf"]
        rock_of = [r["Rock"] for r in doc["Ridges"]] + [doc.get("PeakRock"), doc["Lip"]["Rock"]]
        cells = {}
        for (x, z), h in self.top.items():
            s = self.out[(x, z)]
            around = [self.top.get(n, h) for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))]
            if s <= 0:
                for y in range(0, h + 1):
                    cells[(x, y, z)] = snow
                if (x, z) in self.half:
                    cells[(x, h + 1, z)] = half
                trod = self._trodden(x, z) or self._bare(x, z)
                if trod and h == 0:
                    cells[(x, 0, z)] = trod
                    cells.pop((x, 1, z), None)
                    self.half.discard((x, z))
                continue
            if s < 3:
                cells[(x, 0, z)] = snow
            shut = (x, z) in self.room or (x, z) in self.rim
            lowest = -SPARE if shut or s <= doc["Lip"]["Solid"] else seen.get((x, z))
            if h < 1 or lowest is None:
                continue
            if shut:  # the fight's air touches this column: closed against its corners too, not its sides alone
                bottom = max(1, min(self.top.get((x + dx, z + dz), h) for dx in (-1, 0, 1) for dz in (-1, 0, 1)))
            else:
                bottom = max(1, min(min(around) + 1, h), int(lowest) - SPARE)
            drop = h - min(around)
            rocks = rock_of[self.rock[(x, z)]]
            fall = self._fall(x, z) if self.rock[(x, z)] in (-1, 0) and s < doc["Ridges"][0]["At"] + 2 else None
            bare = self._bare_rock(x, z, h, self.rock[(x, z)])
            for y in range(bottom, h + 1):
                if fall and (h - y > 0 or drop > 3):
                    ice = doc["FallIce"]
                    cells[(x, y, z)] = ice[int(noise(x * 1.9 + z * 1.9, y * 0.35, 3.0, self.seed + 95) * len(ice) * 0.999)]
                else:
                    cells[(x, y, z)] = self._face(x, y, z, h - y, drop, rocks, bare)
            if self.beds and self.rock[(x, z)] in (-1, 0) and not fall:
                share = doc["Lip"]["Beds"]["Slots"]
                self.cut.update((x, y, z) for y in range(max(bottom, min(around) + 1, 2), h)
                                if self.beds.slot(x, y, z, share))
        self._cut_back(cells)
        return cells

    def _cut_back(self, cells):
        """Takes the slots out of the rock, snow on the ledge under each, and closes the rock behind and round them."""
        if not self.cut:
            return
        snow, drift = self.doc["Floor"]["Snow"], self.doc["Lip"]["Beds"]["Drift"]
        for cell in self.cut:
            cells[cell] = drift
        for x, y, z in self.cut:
            for dx, dy, dz in AROUND:
                cell = (x + dx, y + dy, z + dz)
                column = (cell[0], cell[2])
                if cell[1] > 0 and cell not in cells and cell not in self.cut and self.out.get(column, 0) > 0 \
                        and cell[1] <= self.top[column]:
                    cells[cell] = self.beds.at(*cell)[3]
            if (x, y - 1, z) in cells:
                cells[(x, y - 1, z)] = snow

    def overhang(self):
        """{cell: entry} of the broken ledges: rock that stands out over the floor's edge as high as the lip, on a foot of
        its own, cut right through by slots, ice in some. Nobody can stand under one, so none takes a player out of a
        flier's sight."""
        lean = self.doc["Lip"].get("Overhang")
        cells = {}
        if not lean:
            return cells
        snow, seed, share = self.doc["Floor"]["Snow"], self.seed, self.doc["Lip"]["Beds"]["Slots"]
        drift = self.doc["Lip"]["Beds"]["Drift"]
        for (x, z), s in self.out.items():
            if not -1.6 < s <= 0 or (x, z) in self.by_tall or not self.clear_of_level(x, z) or self._fall(x, z):
                continue
            tops = [self.top[n] for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if self.out.get(n, 0) > 0]
            if not tops or noise(x, z, lean["Grain"], seed + 530) > lean["Share"]:
                continue
            high, floor = min(tops), self.top[(x, z)]
            self.leans[(x, z)] = high
            gap = floor + 2 + int(noise(x, z, lean["Grain"], seed + 531) * (high - floor - 3))
            for y in range(floor + 1, high + 1):
                if y == gap:
                    iced = roll(x, z, seed + 532) * lean["Ice one in"] < 1.0
                    cells[(x, y, z)] = {"name": lean["Ice"], "rotation": HANGS} if iced else {"name": drift}
                elif y == high or y == gap - 1:
                    cells[(x, y, z)] = {"name": snow}
                elif y in (gap + 1, floor + 1) or not self.beds.slot(x, y, z, share):
                    cells[(x, y, z)] = {"name": self.beds.at(x, y, z)[3]}
                else:
                    cells[(x, y, z)] = {"name": drift}
        return cells

    def fallen(self, taken):
        """{cell: block id} of the rock that has come off the lip and lies on the floor at its foot, never so high that a
        player could jump from it past the edge."""
        row, cells = self.doc["Lip"].get("Fallen"), {}
        if not row:
            return cells
        air, seed, snow = self.doc["Fight"]["Air"][0], self.seed, self.doc["Floor"]["Snow"]
        for (x, z), s in self.out.items():
            if not -row["Within"] < s < -0.4 or noise(x, z, row["Grain"], seed + 540) > row["Share"] or \
                    roll(x, z, seed + 541) * row["One in"] >= 1.0:
                continue
            rock = row["Rock"][int(roll(x, z, seed + 542) * len(row["Rock"]))]
            for dx, dy, dz in cliffs.boulder(x, z, seed + 543, row["Size"]):
                column = (x + dx, z + dz)
                y = self.top[(x, z)] + 1 + dy
                if self.out.get(column, 1) > 0 or math.hypot(column[0] - self.cx, column[1] - self.cz) <= air or \
                        y > row["Top"] or not self.clear_of_level(*column) or not self._short_of_edge(*column, y + 1):
                    continue
                fill = {(column[0], up, column[1]): rock for up in range(self.top[column] + 1, y + 1)}
                if not any(cell in taken for cell in fill):
                    cells.update(fill)
        for x, y, z in list(cells):
            if y > 1 and (x, y + 1, z) not in cells and roll(x, z, seed + 544) < row["Snowed"]:
                cells[(x, y, z)] = snow
        return cells

    def _short_of_edge(self, x, z, feet):
        """Whether a player whose feet are at (x, feet, z) can jump to neither the lip nor what leans out from it, by
        Fight.Climb."""
        climb = self.doc["Fight"]["Climb"]
        reach = climb["Across"] + 1
        for dx in range(-reach, reach + 1):
            for dz in range(-reach, reach + 1):
                column = (x + dx, z + dz)
                high = self.top[column] if self.out.get(column, 0) > 0 else self.leans.get(column)
                if high is not None:
                    up = high + 1 - feet
                    if up <= climb["Up"] and math.hypot(dx, dz) <= reach - climb["Slope"] * up:
                        return False
        return True

    def _trodden(self, x, z):
        for i, (path, through) in enumerate(self.tracks):
            if "Runners" in path:
                block = self._dragged(path, path_distance(through, x, z), x, z, self.seed + 70 + i)
                if block:
                    return block
                continue
            wide = path["Width"] / 2.0 * (0.45 + 1.1 * noise(x, z, 5.0, self.seed + 70 + i))
            if path_distance(through, x, z) <= wide:
                blocks = path["Blocks"]
                pick = noise(x, z, 3.5, self.seed + 75) * 0.7 + roll(x, z, self.seed + 76) * 0.3
                return blocks[min(len(blocks) - 1, int(pick * len(blocks)))]
        return None

    @staticmethod
    def _dragged(path, off, x, z, seed):
        """The ground `off` blocks from the middle of a sleigh's track: two runners never broken, worn ground between."""
        runners = path["Runners"]
        if abs(off - runners["Apart"] / 2.0) <= runners["Width"] / 2.0:
            blocks = runners["Blocks"]
            return blocks[int(noise(x, z, 6.0, seed + 5) * len(blocks) * 0.999)]
        if off <= path["Width"] / 2.0 * (0.8 + 0.4 * noise(x, z, 4.0, seed)):
            blocks = path["Blocks"]
            return blocks[int(noise(x, z, 3.0, seed + 6) * len(blocks) * 0.999)]
        return None

    def _bare(self, x, z):
        for i, row in enumerate(self.doc["Floor"].get("Bare", [])):
            depth = rough(x, z, row["Grain"], self.seed + 110 + i, 2) + (roll(x, z, self.seed + 111 + i) - 0.5) * 0.06
            if depth > 1.0 - row["Share"]:
                return row["Blocks"][int(noise(x, z, 3.0, self.seed + 115 + i) * len(row["Blocks"]) * 0.999)]
        return None

    def scatter(self, taken):
        """{cell: block id} of the small dressing on the floor's rim."""
        cells = {}
        air = self.doc["Fight"]["Air"][0]
        for i, row in enumerate(self.doc["Floor"].get("Scatter", [])):
            for (x, z), s in self.out.items():
                if math.hypot(x - self.cx, z - self.cz) > air and -row["Within"] < s < -0.5 and self.top[(x, z)] <= 1 and (x, z) not in self.half and self.clear_of_level(x, z):
                    cell = (x, self.top[(x, z)] + 1, z)
                    if cell not in taken and cell not in cells and roll(x, z, self.seed + 300 + i) * row["One in"] < 1.0:
                        cells[cell] = row["Block"]
        return cells

    def clear_of_level(self, x, z):
        return all(math.hypot(x - lx, z - lz) > r for lx, lz, r in self.level)


# ----------------------------------------------------------------------------------------------------------------
# What stands in it


def curve(points, steps=8):
    """A line bent smoothly through every one of `points` (Catmull and Rom's), as many short straights."""
    ends = [points[0]] + list(points) + [points[-1]]
    line = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for k in range(steps):
            t = k / steps
            line.append([0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t
                                + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)])
    return line + [list(points[-1])]


def path_distance(through, x, z):
    return min(segment_distance(x, z, a, b) for a, b in zip(through, through[1:]))


def turn(x, z, turns):
    for _ in range(turns % 4):
        x, z = -z, x
    return x, z


def piles(doc):
    """{cell: entry} of every heap of presents."""
    cells = {}
    for place in doc.get("Places", []):
        for item in doc["Shapes"][place["Shape"]]:
            parcel = doc["Parcels"][item["Parcel"]]
            w, h, d = parcel.get("Size", (1, 1, 1))
            lies = {"rotation": LIES[((w < d) + place.get("Turn", 0)) % 2]} if parcel.get("Lies") else {}
            for y in range(h):
                for z in range(d):
                    for x in range(w):
                        name = parcel.get("Block") or parcel["Paper"]
                        if "Ribbon" in parcel and ((w % 2 and w > 1 and x == w // 2) or (d % 2 and d > 1 and z == d // 2)):
                            name = parcel["Ribbon"]
                        px, pz = turn(item["At"][0] + x, item["At"][2] + z, place.get("Turn", 0))
                        cells[(place["At"][0] + px, item["At"][1] + y, place["At"][1] + pz)] = {"name": name, **lies}
    return cells


def kit_files(doc):
    """The Assets.zip path of each of the game's prefabs that this bowl sets down, by the name its spec uses."""
    names = {stamp["Prefab"] for stamp in doc.get("Stamps", [])}
    names.update(name for grove in doc.get("Groves", []) for name in grove["Prefabs"])
    return {name: vanilla_files.prefab(name) for name in sorted(names)}


class Kit:
    """The game's prefabs that a bowl sets down, read from this machine's vendored copies."""

    def __init__(self, seed_dir, files):
        self.docs = {}
        for name, rel in files.items():
            doc = json.loads((vanilla_files.folder(seed_dir) / rel).read_text(encoding="utf-8-sig"))
            ax, ay, az = doc.get("anchorX", 0), doc.get("anchorY", 0), doc.get("anchorZ", 0)
            self.docs[name] = [
                ((b["x"] - ax, b["y"] - ay, b["z"] - az),
                 {k: b[k] for k in ("name", "rotation", "support", "filler") if k in b})
                for b in doc["blocks"] if b["name"] != "Empty" and "Spawner" not in b["name"]]

    def cells(self, name):
        return self.docs[name]


def stamps(doc, kit):
    cells = {}
    for stamp in doc.get("Stamps", []):
        x, y, z = stamp["At"]
        swap = stamp.get("Swap", {})
        for (bx, by, bz), entry in kit.cells(stamp["Prefab"]):
            if by < stamp.get("From", 1) or entry["name"] in stamp.get("Leave", ()):
                continue
            cells[(x + bx, y + by, z + bz)] = dict(entry, name=swap.get(entry["name"], entry["name"]))
    return cells


def groves(bowl, kit, seen, taken):
    """{cell: entry} of every tree that can be seen, none reaching the floor's air."""
    doc, cells, stood = bowl.doc, {}, []
    for g, grove in enumerate(doc.get("Groves", [])):
        lo, hi = grove["Out"]
        spots = sorted((roll(x, z, bowl.seed + 400 + g), x, z) for (x, z), s in bowl.out.items() if lo <= s <= hi)
        left = grove["Count"]
        for order, x, z in spots:
            if left == 0:
                break
            if any(math.hypot(x - tx, z - tz) < max(grove["Apart"], ta) for tx, tz, ta in stood):
                continue
            h = bowl.top[(x, z)]
            if h < 2:
                continue
            tree = kit.cells(grove["Prefabs"][int(roll(z, x, bowl.seed + 450 + g) * len(grove["Prefabs"]))])
            tall = max(c[1] for c, _ in tree)
            if seen.get((x, z), 1e9) > h + tall * 0.7:
                continue
            put = {}
            for (bx, by, bz), entry in tree:
                cell = (x + bx, h + by, z + bz)
                ground = bowl.top.get((cell[0], cell[2]))
                if ground is not None and cell[1] <= ground:
                    continue
                column = (cell[0], cell[2])
                if bowl.out.get(column, 99) <= doc["Fight"]["Edge"] or cell in taken or column in bowl.rim or \
                        (column in bowl.flown and cell[1] >= doc["Fight"]["Over"][0]):
                    put = None
                    break
                put[cell] = entry
            if not put:
                continue
            cells.update(put)
            stood.append((x, z, grove["Apart"]))
            left -= 1
    return cells


def curtain(bowl, walls):
    """{cell: block id} of the unseen wall and its lid: every cell the air of the bowl would spread to past its room,
    corners too, where none of `walls` (the full blocks of the ground) already stands."""
    start = (bowl.cx, bowl.lid - 1, bowl.cz)
    todo, held, cells = [start], {start}, {}
    while todo:
        x, y, z = todo.pop()
        for dx, dy, dz in AROUND:
            cell = (x + dx, y + dy, z + dz)
            if cell[1] < 1 or cell in walls or cell in held:
                continue
            if not bowl.inside(cell):
                cells[cell] = bowl.doc["Curtain"]["Block"]
            elif (dx, dy, dz) in FACES:
                held.add(cell)
                todo.append(cell)
    return cells


# ----------------------------------------------------------------------------------------------------------------
# The promises


def leak(bowl, walls, starts):
    """The way air poured in at `starts` gets past the curtain or under the mountains, as its last cells, or None. It
    spreads through every cell but `walls`, a plant or a plank among them, by corners as well as faces, so what holds it
    holds any move there is, one that tests its path only every so often among them."""
    came = {cell: None for cell in sorted(starts)}
    todo = list(came)
    for x, y, z in todo:
        for dx, dy, dz in AROUND:
            cell = (x + dx, y + dy, z + dz)
            if cell[1] < 1 or cell in walls or cell in came:
                continue
            came[cell] = (x, y, z)
            todo.append(cell)
            column = (cell[0], cell[2])
            if not bowl.inside(cell) or (bowl.out[column] > 0 and cell[1] <= bowl.top[column] and cell not in bowl.cut):
                path = [cell]
                while came[path[0]] and len(path) < 5:
                    path.insert(0, came[path[0]])
                return path
    return None


def footings(solid):
    """{column: [every height a player's feet can stand at there]}: on any block with two clear cells over it."""
    feet = {}
    for x, y, z in solid:
        if (x, y + 1, z) not in solid and (x, y + 2, z) not in solid:
            feet.setdefault((x, z), []).append(y + 1)
    return feet


def walk(feet, start, out, up, across=0, slope=0):
    """{footing: the footing it was reached from} from `start`, by steps and jumps no better than Fight.Climb's keys
    say, no further than the first past the floor's edge (`out`). What stands between two footings never stops a jump, so
    this finds more ways than a player has."""
    span = 14
    near = sorted((math.hypot(dx, dz), dx, dz) for dx in range(-span, span + 1) for dz in range(-span, span + 1))
    todo, came = [start], {start: None}
    while todo:
        x, y, z = here = todo.pop()
        for far, dx, dz in near:
            if far > across + 1 + slope * y:
                break
            for ny in feet.get((x + dx, z + dz), ()):
                there = (x + dx, ny, z + dz)
                if ny - y <= up and far <= across + 1 + slope * (y - ny) and there not in came:
                    came[there] = here
                    if out[(there[0], there[2])] <= 0:
                        todo.append(there)
    return came


def lid_over(fight, feet):
    """How high Curtain.Top has to be for a player whose feet may be at `feet`: he jumps, the flier rises its Height over
    him, for a strafe or a dive, overshoots that, and its body stands over its own feet."""
    rise = fight["Rise"]
    return feet + rise["Jump"] + max(fight["Strafe"]["Height"], fight["Dive"]["Height"]) + rise["Overshoot"] + fight["Dive"]["Body"][1]


def check(bowl, cells, source, stand, cover, added, walls):
    """Raise when the bowl breaks a promise. `cells` is every generated cell, `source` the source prefab's solid ones,
    `cover` {"heaps": the piles' cells, "camp": the stamps', "curtain": the unseen wall's}, `stand` the (label, cell) list
    of what must stand on level ground inside the edge, `added` the cells arena_markers.py fills after this, `walls` the
    cells a full block fills."""
    problems = []
    fight = bowl.doc["Fight"]
    air, height = fight["Air"]
    over, to = fight["Over"]
    heaps = cover["heaps"]

    def away(cell):
        return math.hypot(cell[0] - bowl.cx, cell[2] - bowl.cz)

    def broken(what, found):
        found = sorted(found)
        if found:
            problems.append(f"{len(found)} cells {what}, first {found[0]}")

    built = set(cells) | set(source)
    ground = [(x, 0, z) for (x, z) in bowl.out if away((x, 0, z)) <= fight["Level"]]
    broken("of the level floor lie outside its edge", [c for c in ground if bowl.out[(c[0], c[2])] > 0])
    broken(f"of the floor lie over {fight['Within']} from the centre",
           [(x, 0, z) for (x, z), s in bowl.out.items() if s <= 0 and away((x, 0, z)) > fight["Within"]])
    broken("of the level floor are missing", [c for c in ground if c not in built])
    broken("stand on the open ground at the centre", [c for c in built if 1 <= c[1] <= to and away(c) <= fight["Open"]])
    broken(f"other than presents stand in the air within {air} of the centre",
           [c for c in built if 1 <= c[1] <= height and away(c) <= air and c not in heaps])
    broken("of presents stand too high", [c for c in heaps if c[1] > fight["PileTop"]])
    broken(f"stand from {over} to {to} up over the floor or {fight['Edge']} past its edge",
           [c for c in built if over <= c[1] <= to and bowl.out.get((c[0], c[2]), 99) <= fight["Edge"]])
    broken(f"stand from {over} to {to} up within {fight['Round']} of the centre",
           [c for c in built if over <= c[1] <= to and bowl.near(c[0], c[2])])
    broken(f"of ground within {bowl.doc['Lip']['Solid']} past the floor's edge are open holes",
           [(x, bowl.top[(x, z)], z) for (x, z), s in bowl.out.items()
            if s <= bowl.doc["Lip"]["Solid"] and bowl.top[(x, z)] > 0 and (x, bowl.top[(x, z)], z) not in built])

    shell = {(x, y, z) for (x, z), s in bowl.out.items() if s > 0 for y in range(bowl.top[(x, z)])}
    stood = (built | shell) - cover["curtain"]  # the climb is judged as if there were no curtain
    feet, steps = footings(stood), footings(stood | set(added))
    ax, ay, az = bowl.doc["Arrival"]
    if ay not in feet.get((ax, az), ()):
        raise ValueError(f"Bowl: nobody can stand at the arrival {[ax, ay, az]}")
    climb = fight["Climb"]
    reached = walk(steps, (ax, ay, az), bowl.out, climb["Up"], climb["Across"], climb["Slope"])
    out = sorted(c for c in reached if bowl.out[(c[0], c[2])] > 0)
    if out:
        path = [min(out, key=lambda c: (reached[c][1], c))]
        while reached[path[0]] and len(path) < 9:
            path.insert(0, reached[path[0]])
        problems.append(f"a player can get out over the edge at {len(out)} spots, one way by {path}")
    on_floor = {(x, y, z) for (x, z), ys in steps.items() if bowl.out.get((x, z), 99) <= 0 for y in ys}
    way = leak(bowl, walls, on_floor)
    if way:
        problems.append(f"the camp is open at {way[-1]}: a player could be carried out by {way}")
    highest = max((c for c in reached if bowl.out[(c[0], c[2])] <= 0), key=lambda c: (c[1], c))
    need = lid_over(fight, highest[1])
    if need > bowl.lid:
        problems.append(f"the flier can rise to {need} over a player at {highest}, through Curtain.Top {bowl.lid}")
    strolled = walk(feet, (ax, ay, az), bowl.out, 1)
    for label, (x, y, z) in stand:
        if bowl.out.get((x, z), 99) > -1.5:
            problems.append(f"{label} at {[x, y, z]} is not inside the floor's edge")
        elif any((x, y + up, z) in cells for up in (0, 1)) or (x, y - 1, z) not in built:
            problems.append(f"{label} at {[x, y, z]} does not stand on clear, level ground")
        elif (x, y, z) not in strolled:
            problems.append(f"{label} at {[x, y, z]} cannot be walked to from the arrival")

    flights(bowl, built, [c for c in reached if bowl.out[(c[0], c[2])] <= 0], set(source) | heaps | cover["camp"], problems)
    angle, spot, bearing = bowl.skyline()
    if angle < bowl.doc["Skyline"]:
        problems.append(f"the mountains stand only {angle:.2f} degrees high from {spot} at bearing {bearing}")
    if problems:
        raise ValueError("Bowl: " + "; ".join(problems))


def dive_path(start, target, dive, skip=0.0):
    """The points, half a block apart, of a dive from `start` at a player whose feet are at `target`: (still on the
    level, x, y, z), leaving out those less than `skip` blocks along the ground from `start`."""
    def leg(here, rise, near, flat, gone):
        """From `here` straight at `rise` over the target until `near` blocks off it: its points, then where it ends."""
        goal = (target[0], target[1] + rise, target[2])
        long = math.dist(here, goal)
        if long <= 0.5:
            return None
        step = [(g - h) * 0.5 / long for h, g in zip(here, goal)]
        along = math.hypot(step[0], step[2])
        n = max(0, math.ceil((skip - gone) / along)) if along else 0
        # past this many steps the target is `near` off: the smaller root of |here + n * step - target| = near
        off = [h - t for h, t in zip(here, target)]
        b, c = sum(o * s for o, s in zip(off, step)) * 8.0, (sum(o * o for o in off) - near * near) * 4.0
        root = b * b / 4.0 - c
        ends = math.ceil((-b - 2.0 * math.sqrt(root)) / 2.0) if root > 0 else 1 << 30
        stop = min(max(ends, 0), math.ceil((long - 0.5) / 0.5) + 1)
        for k in range(n, stop):
            yield flat, here[0] + step[0] * k, here[1] + step[1] * k, here[2] + step[2] * k
        return tuple(h + s * stop for h, s in zip(here, step)), gone + along * stop

    ended = yield from leg(start, dive["Height"], dive["From"], True, 0.0)
    if ended and math.dist(ended[0], target) > dive["Reach"]:
        yield from leg(ended[0], 2, dive["Reach"], False, ended[1])


def way_out(start, target, cx, cz, round_):
    """How far along the ground from `start` to `target` one is still within `round_` of the centre: 0 when `start` is
    not, None when it is all the way."""
    ax, az, bx, bz = start[0] - cx, start[2] - cz, target[0] - cx, target[2] - cz
    if math.hypot(ax, az) >= round_:
        return 0.0
    if math.hypot(bx, bz) < round_:
        return None
    long = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / long, (bz - az) / long
    b = ax * ux + az * uz
    return -b + math.sqrt(b * b - ax * ax - az * az + round_ * round_)


def flights(bowl, built, spots, cover, problems):
    """Adds what stands in the way of a strafe or a dive at a player at any of `spots`."""
    strafe, dive = bowl.doc["Fight"]["Strafe"], bowl.doc["Fight"]["Dive"]
    high = {}
    for x, y, z in built:
        if y >= strafe["Height"] - 1:
            high.setdefault((x, z), []).append(y)
    met, off = {}, {}
    for x, y, z in spots:
        low = y + strafe["Height"] - 1
        for way in bowl.ways(x, z):
            for column in bowl.row(x, z, way):
                if any(low <= h <= low + strafe["Tall"] for h in high.get(column, ())):
                    met[(x, y, z)] = column
            for back in strafe["Rings"]:
                ring = (int(round(x - way[0] * back)), int(round(z - way[1] * back)))
                if bowl.out.get(ring, 99) > 0:
                    off[(x, y, z)] = ring
    for what, found in (("a strafe that meets a block over", met), ("a strafe's ring off the floor at", off)):
        if found:
            problems.append(f"{len(found)} spots of the floor draw {what} {found[min(found)]}, first {min(found)}")
    side, tall = dive["Body"]
    wide = math.ceil(side + 0.5)
    across, up, along = dive["Swing"]
    highest = max(1 + up, max(y for _, y, _ in spots) + dive["Height"]) + tall + 1
    far = bowl.doc["Fight"]["Within"] + wide + 2
    stop = {(x, y, z) for x, y, z in built if 0 < y <= highest and (x, y, z) not in cover
            and math.hypot(x - bowl.cx, z - bowl.cz) <= far}
    shut = {(x + dx, y - dy, z + dz) for x, y, z in stop for dx in range(-wide, wide + 1)
            for dz in range(-wide, wide + 1) for dy in range(math.ceil(tall) + 1)}
    # this near the centre nothing is in a dive's way, and a dive keeps to one straight line over the ground
    round_ = min((math.hypot(x - bowl.cx, z - bowl.cz) for x, _, z in shut), default=far) - 1.5
    starts = [(bowl.cx + across * math.sin(k * math.pi / 8), 1 + up, bowl.cz + along * math.cos(k * math.pi / 8))
              for k in range(16)]

    def touches(x, y, z):
        """The first mountain or tree cell a body at (x, y, z) stands in; a cell's middle is its whole x and z."""
        for cx in range(math.floor(x - side + 0.5), math.floor(x + side + 0.5) + 1):
            for cz in range(math.floor(z - side + 0.5), math.floor(z + side + 0.5) + 1):
                for cy in range(math.floor(y), math.floor(y + tall) + 1):
                    if (cx, cy, cz) in stop:
                        return cx, cy, cz
        return None

    level, brushed = {}, {}
    for spot in spots:
        for start in starts:
            skip = way_out(start, spot, bowl.cx, bowl.cz, round_)
            if skip is None:
                continue
            for flat, x, y, z in dive_path(start, spot, dive, skip):
                if (int(round(x)), int(math.floor(y)), int(round(z))) in shut:
                    met = touches(x, y, z)
                    if met:
                        (level if flat else brushed)[(spot, start)] = met
                        break
    if level:
        first = min(level)
        problems.append(f"{len(level)} dives meet a mountain or a tree on the level, first at {first[0]} by {level[first]}")
    share = len(brushed) / (len(spots) * len(starts))
    if share > dive["Brush"]:
        first = min(brushed)
        problems.append(f"{share:.1%} of the ways down touch a mountain or a tree, over the {dive['Brush']:.1%} of "
                        f"Dive.Brush, first at {first[0]} by {brushed[first]}")
    return share


def resolved(value, root):
    """`value` with every {"Read": file, "Key": path} in it replaced by what the pack's file holds there."""
    if isinstance(value, list):
        return [resolved(v, root) for v in value]
    if not isinstance(value, dict):
        return value
    if set(value) != {"Read", "Key"}:
        return {k: resolved(v, root) for k, v in value.items()}
    found = [json.loads((root / value["Read"]).read_text(encoding="utf-8-sig"))]
    for step in value["Key"].split("/"):
        if step == "*":
            found = [v for f in found if isinstance(f, (dict, list)) for v in (f.values() if isinstance(f, dict) else f)]
        else:
            found = [f[step] for f in found if isinstance(f, dict) and step in f]
    if not found:
        raise ValueError(f"Bowl: {value['Read']} holds nothing at {value['Key']}")
    return found if "*" in value["Key"].split("/") else found[0]


def grow(doc, seed_dir, source, stand, level, added):
    """{cell: entry} of the whole bowl, less the cells the source prefab fills. `seed_dir` holds the vendored game files,
    `source` the source's {cell: block id}, `stand`, `added` and `level` as `check` and `Bowl` read them. Cells count
    from the anchor."""
    kit = Kit(seed_dir, kit_files(doc))
    heaps = piles(doc.get("Piles", {}))
    level = level + [(p["At"][0], p["At"][1], 2.5) for p in doc.get("Piles", {}).get("Places", [])]
    level = level + [(s["At"][0], s["At"][2], 3.0) for s in doc.get("Stamps", [])]
    placed = stamps(doc, kit)
    camp = set(placed)
    pads = [(s["At"][0], s["At"][2], s["Pad"] + 6) for s in doc.get("Stamps", []) if "Pad" in s]
    tall = {(x, z) for x, y, z in [*source, *camp] if y >= PERCH and all(math.hypot(x - px, z - pz) > r for px, pz, r in pads)}
    bowl = Bowl(doc, level, tall)
    seen = bowl.seen()
    cells = {cell: {"name": name} for cell, name in bowl.ground(seen).items()}
    placed.update(heaps)
    cells.update(bowl.overhang())
    cells.update((cell, {"name": name}) for cell, name in bowl.fallen(set(placed) | set(source)).items())
    trees = groves(bowl, kit, seen, placed)
    cells.update((cell, dict(entry)) for cell, entry in trees.items())
    cells.update(placed)
    taken = set(cells) | set(source)
    cells.update((cell, {"name": name}) for cell, name in bowl.scatter(taken).items())
    for cell in source:
        cells.pop(cell, None)
    mountain = {doc["Floor"]["Snow"], doc["Floor"]["SnowHalf"], *doc.get("FallIce", []), *doc["Lip"]["Rock"],
                *(name for ridge in doc["Ridges"] for name in ridge["Rock"]), *doc.get("PeakRock", []),
                *doc["Lip"].get("Fallen", {}).get("Rock", [])}
    for entry in cells.values():
        if entry["name"] not in mountain:
            entry["support"] = STANDS
    walls = {cell for cell, entry in cells.items() if entry["name"] in mountain - {doc["Floor"]["SnowHalf"]}}
    unseen = {cell: name for cell, name in curtain(bowl, walls).items() if cell not in cells and cell not in source}
    cells.update((cell, {"name": name}) for cell, name in unseen.items())
    solid = {cell: name for cell, name in source.items() if name != "Empty"}
    check(bowl, cells, solid, stand, {"heaps": set(heaps), "camp": camp, "curtain": set(unseen)}, added,
          walls | set(unseen))
    return cells
