"""Checks that the stolen sleigh's guns hit where the fight shows they will, read from disk.

Run from the pack root:

    python -I tools/test_sleigh_guns.py -v

The strafing run lights rings on the ground and fires at them by where the sleigh is, a dive lights
one and fires a burst at it, and the gun sweep fires 24 shots beside an animation that turns the gun.
Neither the game nor the files tie the two halves of any of these together, so a change to one of
them (a ring's spacing, the flight's speed, a shot's pitch, the animation) can leave the other behind
with nothing said at load. A snowball's jam is spread the same way, over the snowball, the sweep, three
effects, the flight and the fight's clear, so it is held together here too. After the crash the wreck's
gun fires low over half the camp into rows of rings lit by the clock, and those are held to its shots.

So the run and the dive are flown here, tick by tick, by the rules of the game's flying creatures (Fly,
below) and the numbers in the pack's own files, from everywhere the fight lets them start. A flier
turns in a circle, brakes slowly and never stops, which is what carries shots wide of a ring. What
this cannot see is a sleigh that touches a block, or one that is shoved.

Places on a shot or the model are in the sleigh's own frame, in blocks: left, up from its floor, ahead.
Places in the camp are x east, y up from the floor, z south, from the camp's centre.
"""
import itertools
import json
import math
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

PACK = Path(__file__).resolve().parent.parent
SERVER = PACK / "Server"
COMMON = PACK / "Common"
SHOTS = SERVER / "ProjectileConfigs" / "Christmas"
STEPS = SERVER / "Item" / "Interactions" / "Christmas"
FLIGHT = SERVER / "NPC" / "Roles" / "Christmas"
CAMP = SERVER / "Prefabs" / "Christmas" / "Christmas_Thieves_Camp.prefab.json"

MODEL_UNITS = 64    # a model's units to one block, before its scale
FRAMES = 60         # an animation's frames to one second
TICK = 1 / 30       # a step fires on the game tick after its time comes

# The fight's marker, where the sleigh rises and what its flight measures by, from the camp's centre.
MARKER = (0, 0, -6)
CENTRE = (0, 23)    # the camp's centre in its prefab, x and z, and the layer a player's feet are in there
FEET = 8
# The room the camp keeps clear for the sleigh: its flight stays this near the centre, and at least
# this high wherever it is more than OPEN blocks out.
REACH, OPEN, HIGH = 30, 24, 9
WALL = 32           # and past this stands the wall round the camp
LID = 27            # the camp's unseen lid over the middle, for a camp built without one
PEAK = 18           # the highest its fight carries it, a player jumping on top of a heap of presents its target
# The seconds each ring's particle burns before it fades: the gun attacks may light any of these.
RING_BURNS = {"Stalactite_Ground_Indicator": 1.8, "Feastmaster_Slam_Warning": 1.25}
ARRIVAL = (0, 27.5)     # where players arrive, east and south of the centre
PLAYER = 2          # the height a shot has to be under to hit somebody standing
WARNING = 1         # the seconds every ring gives a player before the first shot lands in it

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def shot(name):
    """A shot's aim, start and speed, its own keys over its parent's."""
    config = read(SHOTS / (name + ".json"))
    parent = read(SHOTS / (config["Parent"] + ".json"))
    return {**parent, **config}


def step(entry):
    """A burst's step: a name, or a Parent with keys of its own over it."""
    if isinstance(entry, str):
        return step(read(STEPS / (entry + ".json")))
    return {**step(entry["Parent"]), **entry} if "Parent" in entry else entry


def quat(o):
    return (o["x"], o["y"], o["z"], o["w"])


def times(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def turned(q, v):
    return times(times(q, (*v, 0)), (-q[0], -q[1], -q[2], q[3]))[:3]


def plus(*vectors):
    return tuple(sum(parts) for parts in zip(*vectors))


def xyz(o):
    return (o.get("X", o.get("x", 0)), o.get("Y", o.get("y", 0)), o.get("Z", o.get("z", 0)))


def yaw_at(keys, time):
    """The turn about the upright at a frame, in degrees, between keys that turn only that way."""
    turns = [(k["time"], math.degrees(2 * math.atan2(k["delta"]["y"], k["delta"]["w"]))) for k in keys]
    for i in range(1, len(turns)):
        ahead = (turns[i][1] - turns[i - 1][1] + 180) % 360 - 180
        turns[i] = (turns[i][0], turns[i - 1][1] + ahead)
    for (t0, a0), (t1, a1) in zip(turns, turns[1:]):
        if t0 <= time <= t1:
            return a0 + (a1 - a0) * (time - t0) / (t1 - t0)
    raise AssertionError("frame %s is past the animation" % time)


def worked(value, numbers):
    """A value from a component, with a Compute worked out from its parameters."""
    if not isinstance(value, dict) or "Compute" not in value:
        return value
    return eval(value["Compute"], {"__builtins__": {}}, dict(numbers))


def parameters(component, **changed):
    return {**{name: entry["Value"] for name, entry in component["Parameters"].items()}, **changed}


def found(tree, wanted):
    """Every object in a file that wanted(object) picks."""
    if isinstance(tree, dict):
        if wanted(tree):
            yield tree
        tree = list(tree.values())
    if isinstance(tree, list):
        for part in tree:
            yield from found(part, wanted)


class Fly:
    """The game's flying creature (its Fly motion controller) under a Seek, on Template_Flying_Aggressive's
    numbers: it turns 180 degrees a second, gains 10 blocks a second each second and loses 4, never flies
    slower than 3, and sinks at 3 at most when it points straight down."""

    def __init__(self, place, heading, speed, top):
        self.place, self.heading, self.pitch, self.speed, self.top = place, heading, 0, speed, top

    def seek(self, goal, motion):
        relative, slow, stop, falloff = motion
        dx, dy, dz = (g - p for g, p in zip(goal, self.place))
        far = math.dist(goal, self.place)
        heading, pitch, push = self.heading, 0, 0
        if far > stop:
            push = relative * (1 if far >= slow else ((far - stop) / (slow - stop)) ** (1 / falloff))
            heading, pitch = math.atan2(dz, dx), math.atan2(dy, math.hypot(dx, dz))
        limit = math.hypot(math.cos(self.pitch) * self.top, math.sin(self.pitch) * (30 if self.pitch > 0 else 3))
        turn = math.pi * TICK
        swing = (heading - self.heading + math.pi) % (2 * math.pi) - math.pi
        self.heading += max(-turn, min(turn, swing))
        self.pitch += max(-turn, min(turn, pitch - self.pitch))
        self.speed = max(3, self.speed - 4 * TICK, min(self.speed + 10 * TICK, push * limit))
        level = math.cos(self.pitch) * self.speed * TICK
        x, y, z = self.place
        self.place = (x + level * math.cos(self.heading), y + math.sin(self.pitch) * self.speed * TICK,
                      z + level * math.sin(self.heading))


class SleighGuns(unittest.TestCase):
    def setUp(self):
        self.model = read(SERVER / "Models" / "Christmas" / "NPC" / "Christmas_Sleigh.json")
        self.unit = self.model["MinScale"] / MODEL_UNITS
        self.eye = self.model["EyeHeight"] * self.model["MinScale"]

    def node(self, name, pose):
        """A model node's pivot and turn, with pose's own moves and turns on the nodes it names."""
        still = {"x": 0, "y": 0, "z": 0, "w": 1}

        def walk(node, at, facing):
            moved, spun = pose.get(node["name"], ((0, 0, 0), quat(still)))
            pivot = plus(at, turned(facing, plus(xyz(node["position"]), moved)))
            facing = times(facing, times(quat(node["orientation"]), spun))
            if node["name"] == name:
                return pivot, facing
            middle = plus(pivot, turned(facing, xyz(node["shape"]["offset"])))
            for child in node.get("children", []):
                found = walk(child, middle, facing)
                if found:
                    return found
            return None

        for root in read(COMMON / self.model["Model"])["nodes"]:
            found = walk(root, (0, 0, 0), quat(still))
            if found:
                return found
        raise AssertionError("no node " + name)

    def flash(self, fire, pose):
        """Where a step's muzzle flash sits."""
        puff = fire["Effects"]["Particles"][0]
        pivot, facing = self.node(puff["TargetNodeName"], pose)
        return plus(tuple(p * self.unit for p in pivot), turned(facing, xyz(puff["PositionOffset"])))

    def start(self, config):
        """Where a shot starts: its SpawnOffset is read along its own heading, from the eyes."""
        self.assertFalse(config["RotateSpawnOffsetByPitch"])
        right, up, back = xyz(config["SpawnOffset"])
        yaw = math.radians(config["SpawnRotationOffset"]["Yaw"])
        return (-right * math.cos(yaw) - back * math.sin(yaw), self.eye + up,
                right * math.sin(yaw) - back * math.cos(yaw))

    def assertPlace(self, found, wanted, what):
        self.assertLess(math.dist(found, wanted), 0.05, "%s: starts at %s, the gun's mouth is at %s" % (what, found, wanted))

    def lands(self, sleigh, fire):
        """Where a step's shot meets the ground, fired from where the sleigh is, and the seconds it flies."""
        config = shot(fire["Config"])
        left, up, ahead = self.start(config)
        down = -math.radians(config["SpawnRotationOffset"]["Pitch"]) - (0 if fire["IgnorePitch"] else sleigh.pitch)
        self.assertGreater(down, 0, "%s never comes down" % fire["Config"])
        high = sleigh.place[1] + up
        yaw = math.radians(config["SpawnRotationOffset"]["Yaw"])
        left += high / math.tan(down) * math.sin(yaw)
        ahead += high / math.tan(down) * math.cos(yaw)
        cos, sin = math.cos(sleigh.heading), math.sin(sleigh.heading)
        return (sleigh.place[0] + ahead * cos + left * sin, sleigh.place[2] + ahead * sin - left * cos), high / math.sin(down) / config["LaunchForce"]

    def assertBurst(self, name, sleigh, goal, motion, spot, ring, lit, told):
        """The rule for every ring the guns fire into: each shot of the burst lands in it, the sleigh flying on
        between them, the first at least WARNING after it lit and the last before it fades. ring is the file or
        part of one that lights it; lit is how long it has burned as the burst starts."""
        particle = next(found(ring, lambda o: o.get("Type") == "SpawnParticles"))["ParticleSystem"]
        ticks, landed = 0, []
        for entry in read(STEPS / (name + ".json"))["Interactions"]:
            fire = step(entry)
            sleigh.seek(goal, motion)
            place, flies = self.lands(sleigh, fire)
            landed.append(lit + ticks * TICK + flies)
            miss = math.dist(place, spot)
            self.assertLess(miss, self.radius, "%s: %s lands %.2f from its ring" % (told, fire["Config"], miss))
            more = math.ceil(fire["RunTime"] / TICK - 0.01)
            for _ in range(more):
                sleigh.seek(goal, motion)
            ticks += 1 + more
        self.assertGreaterEqual(min(landed), WARNING, "%s: the ring is lit only %.2f s" % (told, min(landed)))
        self.assertLessEqual(max(landed), RING_BURNS[particle], "%s: the ring fades before its last shot, %.2f s" % (told, max(landed)))

    def test_every_gun_attack_is_flown_here(self):
        """A new attack needs its own flight below, ended by assertBurst. The sweep lights no ring: the present
        opening is its warning. The wreck's volleys have test_the_wrecks_shots_fly_over_their_rings."""
        self.setUpFlight()
        fires = {worked(o["Attack"], {**self.numbers, **parameters(self.ring)})
                 for name in ("Chase", "Gun_Run", "Strafe_Way", "Strafe_Ring")
                 for o in found(read(FLIGHT / "Components" / ("Christmas_Sleigh_%s.json" % name)), lambda o: o.get("Type") == "Attack")}
        for form in ("Reeling", "Falling", "Parked"):
            fires |= {o["Attack"] for o in found(read(FLIGHT / ("Christmas_Sleigh_%s.json" % form)), lambda o: o.get("Type") == "Attack")}
        self.assertEqual(fires, {"Root_Christmas_Sleigh_" + name for name in
                                 ("Nose_Fire", "Strafe_Fire", "Sweep_Left", "Sweep_Right", "Wreck_Left", "Wreck_Right")})

    def setUpFlight(self):
        self.chase = read(FLIGHT / "Components" / "Christmas_Sleigh_Chase.json")
        self.way = read(FLIGHT / "Components" / "Christmas_Sleigh_Strafe_Way.json")
        self.ring = read(FLIGHT / "Components" / "Christmas_Sleigh_Strafe_Ring.json")
        self.numbers = parameters(self.chase)
        self.motion_of_dive = self.motion(".Dive")
        self.top = read(FLIGHT / "Christmas_Sleigh.json")["Modify"]["MotionFlyMaxHorizontalSpeed"]
        self.radius = read(STEPS / "Christmas_Sleigh_Shot_Burst.json")["Selector"]["Range"]

    def state(self, name):
        """The flight's instruction for one state."""
        return next(found(self.chase, lambda o: isinstance(o.get("Sensor"), dict) and "Instructions" in o
                          and o["Sensor"] == {"Type": "State", "State": name}))

    def motion(self, name):
        """How a state's last move seeks: its speed, where it slows, where it stops, how evenly it brakes."""
        seek = list(found(self.state(name), lambda o: o.get("Type") == "Seek"))[-1]
        return [worked(seek[key], self.numbers) if key in seek else 3
                for key in ("RelativeSpeed", "SlowDownDistance", "StopDistance", "Falloff")]

    def offset(self, tree, slot, numbers):
        """The offset a slot is stored at."""
        store = next(found(tree, lambda o: {"Type": "StorePosition", "Slot": "Christmas_Sleigh_" + slot} in o.get("Actions", [])))
        return worked(store["Sensor"]["Offset"], numbers)

    def runs(self):
        """A strafing run from each place it may start: where the sleigh and its target are, and how it flies."""
        camp, near = self.numbers["LineCampRange"], self.numbers["LineRange"]
        low = 2
        side = math.sqrt(near ** 2 - low ** 2)      # the target is on the ground, the sleigh low over it
        for out in (0, camp / 3, camp * 2 / 3, camp):
            for around in range(0, 360, 45):
                x, z = out * math.cos(math.radians(around)), out * math.sin(math.radians(around))
                for off, toward in [(0, 0)] + [(side, turn) for turn in range(20, 360, 90)]:
                    target = (x + off * math.cos(math.radians(toward)), 0, z + off * math.sin(math.radians(toward)))
                    for heading in (45, 200):
                        yield Fly((x, low, z), math.radians(heading), self.top, self.top), target

    def dive(self, sleigh, target):
        """One tick of a dive: level from afar, then down."""
        far = math.dist(sleigh.place, target) > self.numbers["DiveFrom"]
        sleigh.seek(plus(target, (0, self.numbers["DiveHeight"] if far else 2, 0)), self.motion_of_dive)

    def lights(self, sleigh, target):
        """Flies a dive until its ring lights; whether it did before it was in reach or out of time."""
        need = self.numbers
        for _ in range(int(need["DiveTimeLimit"][0] / TICK)):
            far = math.dist(sleigh.place, target)
            bearing = math.atan2(target[2] - sleigh.place[2], target[0] - sleigh.place[0]) - sleigh.heading
            bearing = abs((math.degrees(bearing) + 180) % 360 - 180)
            if need["NoseNear"] < far <= need["NoseRange"] and sleigh.place[1] > need["NoseHeight"] and bearing <= need["NoseSector"] / 2:
                return True
            if far <= need["DiveReach"]:
                return False
            self.dive(sleigh, target)
        return False

    def edge(self):
        """Spots a player can stand at with his back to the cliffs, all the way round, from the camp's own blocks."""
        blocks = read(CAMP)["blocks"]
        wall = {(b["x"], b["z"]) for b in blocks if b["y"] == FEET + 2 and b["name"] != "Empty"}
        for around in range(0, 360, 15):
            x, z = math.cos(math.radians(around)), math.sin(math.radians(around))
            for out in range(25, 60):
                if (math.floor(CENTRE[0] + 0.5 + out * x), math.floor(CENTRE[1] + 0.5 + out * z)) in wall:
                    yield (out - 2.5) * x, 0, (out - 2.5) * z
                    break

    def swings(self, begin):
        """Where a swing begun there can leave the sleigh: toward one point of its oval, then another."""
        oval = [plus(MARKER, o["Sensor"]["Offset"]) for o in found(self.state(".Swing"), lambda o: "BodyMotion" in o)]
        motion, leg = self.motion(".Swing"), sum(self.numbers["SwingLegTime"]) / 2
        for i, goal in enumerate(oval):
            for time in self.numbers["SwingTime"]:
                sleigh = Fly(begin, math.radians(i * 45), 3, self.top)
                for tick in range(int(time / TICK)):
                    sleigh.seek(goal if tick * TICK < leg else oval[(i + 3) % len(oval)], motion)
                yield sleigh

    def test_a_player_by_the_cliffs_is_attacked_from_the_air(self):
        """No strafe starts out there and no shot of a sweep lands there, so the dive and the swoop have to."""
        self.setUpFlight()
        spots = list(self.edge())
        self.assertGreater(len(spots), 8, "the camp's cliffs are not where this looks for them")
        centre = plus(MARKER, self.offset(self.chase, "Sweep_Point", {}))
        swept = {o["State"] for side in ("Left", "Right")
                 for o in found(self.state(".Sweep_" + side)["Instructions"], lambda o: o.get("Type") == "State")}
        near = 0
        for spot in spots:
            fought = list(self.swings((spot[0] * 0.9, 2, spot[2] * 0.9)))
            near += sum(math.dist(s.place, spot) <= self.numbers["SwoopRange"] for s in fought) / len(fought)
            sweeps = self.swings(centre) if swept == {".Swing"} else (Fly(centre, math.radians(h), 3, self.top) for h in range(0, 360, 45))
            for after, sleighs in (("the swing after a low fight there", fought), ("a gun sweep", list(sweeps))):
                fired = sum(self.lights(s, spot) for s in sleighs)
                self.assertGreater(fired, len(sleighs) / 2, "the dive after %s seldom fires at a player at %s" % (after, tuple(round(p) for p in spot)))
        self.assertGreater(near, len(spots) / 2, "a swing seldom ends in reach of a swoop at a player by the cliffs")
        charge = next(found(self.state(".Swoop"), lambda o: o.get("Type") == "Charge"))
        self.assertLess(self.numbers["SwoopRange"], charge["ChargeDistanceRange"][0], "a swoop may start farther off than it can fly")

    def test_strafe_shots_land_in_their_rings(self):
        self.setUpFlight()
        ways = list(found(self.chase, lambda o: o.get("Reference") == "Christmas_Sleigh_Strafe_Way"))
        self.assertEqual(len(ways), 4)
        rings = [entry["Modify"] for entry in self.way["Content"]["Instructions"] if entry.get("Reference") == "Christmas_Sleigh_Strafe_Ring"]
        rows = [parameters(self.ring, **{k: v for k, v in ring.items() if k == "Distance"}) for ring in rings]
        self.assertEqual([r["Distance"] for r in rows], sorted((r["Distance"] for r in rows), reverse=True),
                         "the first ring flown over comes first")
        approach, aim, along = self.motion(".Line_Approach"), self.motion(".Line_Aim"), self.motion(".Line_Pass")
        ended = next(found(self.state(".Line_Pass"), lambda o: o.get("Slot") == "Christmas_Sleigh_Line_End"))["Range"]
        reach, limit = self.numbers["LineReach"], self.numbers["LineLegLimit"][0]
        rise = next(found(self.state(".Line_Approach"), lambda o: o.get("Type") == "Seek"))
        rise = [worked(rise["RelativeSpeed"], self.numbers), rise["SlowDownDistance"], rise["StopDistance"], 3]
        row = self.offset(self.chase, "Line_Mid", {})
        fars = {slot: plus(MARKER, self.offset(self.chase, "Line_Far_" + slot, {})) for slot in ("NE", "NW")}
        within = next(found(self.chase, lambda o: o.get("Slot") == "Christmas_Sleigh_Line_Far_NE" and "Range" in o))["Range"]

        for sleigh, target in self.runs():
            quarter = [math.dist(sleigh.place, fars[slot]) <= within for slot in ("NE", "NW")]
            way = next(w["Modify"] for w in ways if [w["Modify"]["NearNorthEast"], w["Modify"]["NearNorthWest"]] == quarter)
            numbers = parameters(self.way, **way)
            lift, start, gate, axis, end = (plus(target, row, self.offset(self.way, "Line_" + slot, numbers))
                                      for slot in ("Rise", "Start", "Gate", "Axis", "End"))
            told = "from %s at %s" % (tuple(round(p) for p in sleigh.place), tuple(round(p) for p in target))

            def fly(goal, motion):
                sleigh.seek(goal, motion)
                out = math.hypot(sleigh.place[0], sleigh.place[2])
                self.assertLess(out, REACH, "%s: the run leaves the camp's air at %s" % (told, sleigh.place))
                if out > OPEN:
                    self.assertGreater(sleigh.place[1], HIGH, "%s: the run is too low at %s" % (told, sleigh.place))

            for goal, motion in ((start, approach), (gate, aim)):
                ticks = 0
                while math.dist(sleigh.place, goal) > reach:
                    if goal is start and sleigh.place[1] < self.numbers["LineClimb"]:
                        fly(lift, rise)
                    else:
                        fly(goal, motion)
                    ticks += 1
                    self.assertLess(ticks * TICK, limit, "%s: the run is given up" % told)

            lit, clock, waiting = {}, 0, list(rows)
            while math.dist(sleigh.place, end) > ended:
                fly(end, along)
                clock += TICK
                left = math.dist(sleigh.place, axis)
                for ring in rows:
                    if left <= 200 + ring["Distance"] + ring["FireLead"] + ring["LightLead"]:
                        lit.setdefault(ring["Distance"], clock)
                if waiting and left <= 200 + waiting[0]["Distance"] + waiting[0]["FireLead"]:
                    ring = waiting.pop(0)
                    self.assertGreaterEqual(left, 200 + ring["Distance"] + ring["FireLead"] - ring["FireWindow"],
                                            "%s: ring %s is passed before it may fire" % (told, ring["Distance"]))
                    middle = plus(target, (way["BackX"] * ring["Distance"], 0, way["BackZ"] * ring["Distance"]))
                    shooter = Fly(sleigh.place, sleigh.heading, sleigh.speed, sleigh.top)
                    shooter.pitch = sleigh.pitch
                    self.assertBurst("Christmas_Sleigh_Strafe_Fire", shooter, end, along, (middle[0], middle[2]), self.ring,
                                     clock - lit[ring["Distance"]], "%s, ring %s" % (told, ring["Distance"]))
            self.assertFalse(waiting, "%s: rings left unfired" % told)
            # The dive that follows turns back from the row's end.
            while math.dist(sleigh.place, target) > self.numbers["DiveReach"]:
                self.dive(sleigh, target)
                self.assertLess(math.hypot(sleigh.place[0], sleigh.place[2]), REACH, "%s: the dive after the run leaves the camp's air" % told)

        gaps = [a["Distance"] - b["Distance"] for a, b in zip(rows, rows[1:])]
        steps = [step(entry) for entry in read(STEPS / "Christmas_Sleigh_Strafe_Fire.json")["Interactions"]]
        self.assertLess(sum(fire["RunTime"] + TICK for fire in steps) * self.top, min(gaps), "the burst is done before the next ring")
        self.assertEqual({fire["Config"] for fire in steps}, {"Christmas_Sleigh_Wing_Left_Down", "Christmas_Sleigh_Wing_Right_Down"})
        for fire in steps:
            self.assertPlace(self.start(shot(fire["Config"])), self.flash(fire, {}), fire["Config"])

    def test_dive_bursts_land_in_their_ring(self):
        self.setUpFlight()
        need, motion = self.numbers, self.motion_of_dive
        aim = (0, 2, 0)
        fired = {"high": 0, "low": 0}
        for height, kind in ((10, "high"), (9, "high"), (8, "high"), (3, "low"), (2, "low")):
            for away in range(6, 31, 2):
                for heading in range(0, 360, 30):
                    sleigh = Fly((-away, height, 0), math.radians(heading), self.top if kind == "high" else 3, self.top)
                    if not self.lights(sleigh, (0, 0, 0)):
                        continue
                    fired[kind] += 1
                    for _ in range(math.ceil(need["NoseWarn"][1] / TICK)):
                        sleigh.seek(aim, motion)
                    self.assertBurst("Christmas_Sleigh_Nose_Fire", sleigh, aim, motion, (0, 0), self.state(".Dive"), need["NoseWarn"][0],
                                     "a dive from %s up, %s off, heading %s" % (height, away, heading))
        self.assertTrue(fired["high"], "a dive from a swing's height never fires")
        took = sum(step(entry)["RunTime"] + TICK for entry in read(STEPS / "Christmas_Sleigh_Nose_Fire.json")["Interactions"])
        self.assertGreaterEqual(need["NoseHold"][0] + 0.001, need["NoseWarn"][1] + took - TICK, "the dive holds to its ring until the burst is out")

    def test_a_jam_begins_and_ends_whole(self):
        """One snowball jams an open gun, once until a whole sweep has run, and nothing is left on after it."""
        self.setUpFlight()
        effects = SERVER / "Entity" / "Effects" / "Christmas"
        ready, jammed, rest = ("Christmas_Sleigh_" + name for name in ("Gun_Ready", "Jammed", "Jam_Rest"))

        def does(tree, kind, key):
            return [o[key] for o in found(tree, lambda o: o.get("Type") == kind)]

        snowball = read(SHOTS / "Christmas_Snowball_Projectile.json")["Interactions"]
        self.assertIn("Christmas_Sleigh_Jam_Hit", snowball["ProjectileHit"]["Interactions"])
        hit = read(STEPS / "Christmas_Sleigh_Jam_Hit.json")
        self.assertEqual((hit["Type"], hit["Entity"], hit["Match"], hit["EntityEffectIds"]), ("EffectCondition", "Target", "All", [ready]))
        self.assertNotIn("Failed", hit, "a snowball on anyone else does nothing more")
        self.assertEqual({o["Entity"] for o in found(hit["Next"], lambda o: "Entity" in o)}, {"Target"})
        self.assertEqual((does(hit["Next"], "ClearEntityEffect", "EntityEffectId"), does(hit["Next"], "ApplyEffect", "EffectId")), ([ready], [jammed, rest]))
        kind, tag = next(iter(does(hit["Next"], "Interrupt", "RequiredTag"))).split("=")

        opening, closing = (read(STEPS / ("Christmas_Sleigh_Gun_%s.json" % half))["Interactions"] for half in ("Open", "Close"))
        window = next(o for o in opening if isinstance(o, dict) and o["Type"] == "EffectCondition")
        self.assertLess(opening.index("Christmas_Sleigh_Plating_Off"), opening.index(window), "a jam needs the plating off already")
        self.assertEqual((window["Entity"], window["Match"], window["EntityEffectIds"], window["Next"]["EffectId"]), ("User", "None", [rest], ready))
        self.assertEqual(set(does(closing, "ClearEntityEffect", "EntityEffectId")), {ready, rest})
        for attack in ("Sweep_Left", "Sweep_Right", "Wreck_Left", "Wreck_Right"):
            root = read(SERVER / "Item" / "RootInteractions" / "Christmas" / ("Root_Christmas_Sleigh_%s.json" % attack))
            self.assertIn(tag, root["Tags"][kind], "a snowball cannot stop this sweep")
            sweep = read(STEPS / ("Christmas_Sleigh_%s.json" % attack))["Interactions"]
            self.assertEqual((sweep[0], sweep[-1]), ("Christmas_Sleigh_Gun_Open", "Christmas_Sleigh_Gun_Close"))
            shots = [step(o) for o in found(sweep, lambda o: "Config" in o)]
            lasts = sum(o.get("RunTime", 0) for o in opening if isinstance(o, dict)) + sum(math.ceil(fire["RunTime"] / TICK - 0.01) + 1 for fire in shots) * TICK
            self.assertGreaterEqual(read(effects / (ready + ".json"))["Duration"], lasts, "the gun stops being jammable before its last shot")

        self.assertTrue(read(effects / (rest + ".json"))["Infinite"])
        self.assertGreater(read(effects / (jammed + ".json"))["Duration"], 0)
        for effect in (ready, jammed, rest):
            self.assertNotIn("StatusEffectIcon", read(effects / (effect + ".json")), "an icon would put a tile on the buff bar")
        cleared = set(does(read(STEPS / "Christmas_Sleigh_Plating_Clear.json"), "ClearEntityEffect", "EntityEffectId"))
        self.assertEqual(cleared, {"Christmas_Sleigh_Plating", ready, jammed, rest}, "the crash and the reset leave something on")

        owed = {"Type": "Flag", "Name": "Christmas_Sleigh_Jam_On"}
        ending = next(found(self.chase, lambda o: owed in o.get("Sensor", {}).get("Sensors", []) and "Actions" in o))["Actions"]
        self.assertIn("Christmas_Sleigh_Plating", does(ending, "ApplyEntityEffect", "EntityEffect"))
        self.assertIn("Close_Present", does(ending, "PlayAnimation", "Animation"))
        self.assertIn({**owed, "Type": "SetFlag", "SetTo": False}, ending)
        self.assertEqual(does(ending, "State", "State"), [".Swing"])

    def test_a_sweep_cut_short_gets_its_plating_back(self):
        """A stun bomb ends a sweep before Gun_Close, so the end of SweepTime has to leave the sleigh as a whole sweep does."""
        self.setUpFlight()
        effects = SERVER / "Entity" / "Effects" / "Christmas"
        plating = read(effects / "Christmas_Sleigh_Plating.json")
        self.assertTrue(plating["Infinite"], "a second plating must change nothing after a whole sweep")
        over = {"Type": "Timer", "Name": "Christmas_Sleigh_Sweep", "State": "Stopped"}
        for side in ("Left", "Right"):
            ending = next(o for o in self.state(".Sweep_" + side)["Instructions"] if o.get("Sensor") == over)["Actions"]
            self.assertIn({"Type": "ApplyEntityEffect", "UseTarget": False, "EntityEffect": "Christmas_Sleigh_Plating"}, ending)
        ends = self.numbers["SweepTime"][0]
        whole = sum(o.get("RunTime", 0) for half in ("Open", "Close") for o in read(STEPS / ("Christmas_Sleigh_Gun_%s.json" % half))["Interactions"] if isinstance(o, dict))
        whole += sum(step(o)["RunTime"] for o in found(read(STEPS / "Christmas_Sleigh_Sweep_Left.json"), lambda o: "Config" in o))
        self.assertGreater(ends, whole, "the plating goes on before a whole sweep is over")
        self.assertGreater(ends, read(effects / "Christmas_Sleigh_Gun_Ready.json")["Duration"], "a snowball still jams the gun once the present is shut")

    def test_a_jammed_sleigh_sags_to_a_sword_and_stays_in_the_air(self):
        self.setUpFlight()
        hover, goal = (plus(MARKER, self.offset(self.chase, slot, self.numbers)) for slot in ("Sweep_Point", "Jam_Point"))
        self.assertGreater(self.motion(".Jammed")[0], 0, "a flier told not to move falls and cannot fly again")
        lasts = read(SERVER / "Entity" / "Effects" / "Christmas" / "Christmas_Sleigh_Jammed.json")["Duration"]
        for heading in range(0, 360, 30):
            for swept in (0.1, 1, 2, 3, 4):
                sleigh = Fly(hover, math.radians(heading), 3, self.top)
                for _ in range(int(swept / TICK)):
                    sleigh.seek(hover, self.motion(".Sweep_Left"))
                for tick in range(int(lasts / TICK)):
                    sleigh.seek(goal, self.motion(".Jammed"))
                    self.assertGreater(sleigh.place[1], 0.5, "a jammed sleigh touches the ground")
                    self.assertLess(math.hypot(sleigh.place[0], sleigh.place[2]), 5, "a jammed sleigh drifts off")
                    if tick * TICK > 1:
                        self.assertLess(sleigh.place[1], 2, "a jammed sleigh is out of a sword's reach")

    def test_the_reindeer_bring_enough_snowballs(self):
        """A player alone may miss twice and still jam the gun."""
        fight = read(SERVER / "EncounterManager" / "Christmas" / "Christmas_Sleigh_Encounter.json")["Modify"]["_ForwardedModifiers"]
        wave = fight["GuardWave"]
        drops = read(SERVER / "Drops" / "Christmas" / (read(FLIGHT / (wave["Role"] + ".json"))["Modify"]["DropList"] + ".json"))
        self.assertEqual((drops["Container"]["Type"], drops["Container"]["Item"]["ItemId"]), ("Single", "Christmas_Snowball"))
        self.assertGreaterEqual((wave["NearCount"][0] + wave["FarCount"][0]) * drops["Container"]["Item"]["QuantityMin"], 3)

    def test_the_fall_ends_before_it_can_be_hurt(self):
        reel, fall = (parameters(read(FLIGHT / ("Christmas_Sleigh_%s.json" % form))) for form in ("Reeling", "Falling"))
        fight = read(SERVER / "EncounterManager" / "Christmas" / "Christmas_Sleigh_Encounter.json")
        landing = fight["Modify"]["_ForwardedModifiers"]["Phase3Behavior"]["LandingSeconds"]
        self.assertLess(reel["TimeLimit"][1] + fall["TimeLimit"][1] + fall["ClimbTime"][1], landing[0])

    def solid(self):
        """Every cell of the camp with a block in it, its unseen wall and lid too, from the camp's centre."""
        return {(b["x"] - CENTRE[0], b["y"] - FEET, b["z"] - CENTRE[1]) for b in read(CAMP)["blocks"] if b["name"] != "Empty"}

    def test_the_crash_comes_down_in_the_middle(self):
        """Hit anywhere, the sleigh stays under the camp's lid and comes down near enough to the centre for its wreck to
        be armed. Nothing in the game holds a flier that seeks a point under its controller's MaxHeightOverGround unless
        the Seek has a DesiredAltitudeWeight above 0, so how high it really gets is flown here."""
        role = read(FLIGHT / "Christmas_Sleigh_Reeling.json")
        need = parameters(role)
        top = role["MotionControllerList"][0]["MaxHorizontalSpeed"]
        seeks = list(found(role, lambda o: o.get("Type") == "Seek"))
        self.assertEqual({o["DesiredAltitudeWeight"] for o in seeks}, {0}, "Fly has no band of heights to hold")
        rise, across = ([o["RelativeSpeed"], o["SlowDownDistance"], o["StopDistance"], 3] for o in seeks)
        goal = (0, need["CrashHeight"], 0)
        deep = plus(MARKER, next(found(role, lambda o: {"Type": "StorePosition", "Slot": "Christmas_Sleigh_Reel_Deep"} in o.get("Actions", [])))["Sensor"]["Offset"])
        clear = worked(next(found(role, lambda o: o.get("Slot") == "Christmas_Sleigh_Reel_Deep" and "Range" in o))["Range"], need)
        armed = parameters(read(FLIGHT / "Christmas_Sleigh_Falling.json"))["ArmedRange"]
        solid, box = self.solid(), self.model["HitBox"]["Max"]
        half, tall = box["X"] * self.model["MinScale"], box["Y"] * self.model["MinScale"]
        lid = min((b["y"] - FEET for b in read(CAMP)["blocks"] if (b["name"], b["x"], b["z"]) == ("Barrier", *CENTRE)), default=LID)
        known = {}

        def blocked(place):
            """Whether the sleigh's box is in a block there: a flier stops dead on one and does not slide."""
            x, y, z = place[0] + 0.5, place[1], place[2] + 0.5
            cells = (math.floor(x - half), math.ceil(x + half), math.floor(y), math.ceil(y + tall), math.floor(z - half), math.ceil(z + half))
            if cells not in known:
                known[cells] = not solid.isdisjoint(itertools.product(range(*cells[:2]), range(*cells[2:4]), range(*cells[4:])))
            return known[cells]

        late = flown = 0
        quiet, highest, widest = [], 0, 0
        for out, around, height, turn in itertools.product(range(REACH), range(0, 360, 20), (1, 2, 3, 5, 7, 9, 11, 13, PEAK), range(8)):
            speed = (3, 9)[turn % 2]
            # A sleigh at speed needs 3 blocks to turn in, so nearer the edge than that it is never fast.
            if out > OPEN and height < HIGH or out > REACH - 3 and speed == 9:
                continue
            begin = (out * math.cos(math.radians(around)), height, out * math.sin(math.radians(around)))
            if blocked(begin):
                continue
            sleigh, clock, lift = Fly(begin, math.radians(turn * 45), speed, top), 0, plus(begin, (0, need["RiseHeight"], 0))
            told = "hit %s out, %s round, %s up" % (out, around, height)
            while clock < need["TimeLimit"][0]:
                if clock >= need["ReelTime"][0] and math.dist(sleigh.place, goal) <= need["CrashReach"]:
                    break
                up = math.dist(sleigh.place, deep) <= clear
                last = sleigh.place
                sleigh.seek(lift if up else goal, rise if up else across)
                highest = max(highest, sleigh.place[1] + tall)
                if blocked(sleigh.place):
                    sleigh.place, sleigh.speed = last, 0
                clock += TICK
                widest = max(widest, math.hypot(sleigh.place[0], sleigh.place[2]))
            flown += 1
            late += clock >= need["TimeLimit"][0]
            if math.hypot(sleigh.place[0], sleigh.place[2]) >= armed:
                quiet.append(told)
        self.assertLess(highest, lid, "it reels up into the camp's lid")
        self.assertLess(widest, WALL, "it reels out of the camp")
        self.assertLess(late, flown / 100, "the way to the centre takes longer than it is given")
        # The few that may be left were hit low under something that hangs over the floor, and stay held under it.
        self.assertLess(len(quiet), flown / 1000, "it drops too far out for its wreck to fire: %s" % quiet[:5])

    def test_the_wrecks_shots_fly_over_their_rings(self):
        """From the ground a shot is low enough to hit somebody long before it lands, so all of that way is ringed, a
        full second before the shot is there; and wherever the wreck may stand, its shots stay off the arrival spot."""
        self.setUpFlight()
        role, lane, rows = (read(FLIGHT / name) for name in ("Christmas_Sleigh_Parked.json", "Components/Christmas_Sleigh_Wreck_Lane.json",
                                                             "Components/Christmas_Sleigh_Wreck_Rings.json"))
        aim = next(found(role, lambda o: o.get("HeadMotion") == {"Type": "Watch"}))["Sensor"]["Offset"]
        self.assertEqual(aim[0], 0, "the rows are laid for a wreck that faces north")
        self.assertLess(aim[2], 0, "the rows are laid for a wreck that faces north")
        wreck = Fly((0, 0, 0), -math.pi / 2, 0, 0)
        wreck.pitch = math.atan2(aim[1] - self.eye, -aim[2])
        fall = read(FLIGHT / "Christmas_Sleigh_Falling.json")
        stands = parameters(fall)["ArmedRange"] + next(found(fall, lambda o: o.get("Type") == "Spawn"))["DistanceRange"][1]
        opens = sum(o.get("RunTime", 0) for o in read(STEPS / "Christmas_Sleigh_Gun_Open.json")["Interactions"] if isinstance(o, dict))
        volleys = [(next(found(o, lambda p: p.get("Type") == "Attack"))["Attack"], next(found(o, lambda p: p.get("Reference") == "Christmas_Sleigh_Wreck_Rings"))["Modify"])
                   for o in found(role, lambda o: o.get("Sensor") in ({"Type": "State", "State": "Left"}, {"Type": "State", "State": "Right"}))]
        self.assertEqual(len(volleys), 2)
        for root, half in volleys:
            name = read(SERVER / "Item" / "RootInteractions" / "Christmas" / (root + ".json"))["Interactions"][0]
            spin = next(part for part in read(STEPS / (name + ".json"))["Interactions"] if isinstance(part, dict))
            steps = [step(entry) for entry in spin["Interactions"][0]["Interactions"][0]["Interactions"]]
            lanes = [parameters(lane, **{k: worked(v, half) for k, v in o["Modify"].items()}) for o in rows["Content"]["Instructions"]]
            self.assertEqual(len([fire for fire in steps if "Config" in fire]), len(lanes), "%s: a row of rings for each shot" % name)
            for slack in (0, TICK):         # a step may start on the tick after its time
                clock, waiting = opens + slack, list(lanes)
                for fire in steps:
                    if "Config" in fire:
                        row = waiting.pop(0)
                        rings = [worked(o["Offset"], row)
                                 for o in found(lane, lambda o: o.get("Type") == "SpawnParticles")]
                        land, flies = self.lands(wreck, fire)
                        left, up, ahead = self.start(shot(fire["Config"]))
                        begin = (-left, -ahead)     # facing north: left is west, ahead is north
                        told = "%s, %s" % (name, fire["Config"])
                        for part in range(101):
                            way = part / 100
                            if up * (1 - way) > PLAYER:
                                continue
                            spot = tuple(b + (l - b) * way for b, l in zip(begin, land))
                            near = [i for i, ring in enumerate(rings) if math.dist(spot, (ring[0], ring[2])) < self.radius]
                            self.assertTrue(near, "%s passes %s with no ring there" % (told, tuple(round(p, 1) for p in spot)))
                            there = clock + flies * way
                            self.assertGreaterEqual(there - row["After"][1] - (near[0] + 2) * TICK, WARNING - 0.001, "%s: too short a warning at %s" % (told, spot))
                            self.assertLessEqual(there - row["After"][0], RING_BURNS["Stalactite_Ground_Indicator"], "%s: the ring fades first" % told)
                        self.assertGreater(land[0] * half["East"], 0, "%s: the wrong half of the camp" % told)
                        self.assertLess(math.hypot(*land) + stands + self.radius, REACH, "%s lands outside the camp" % told)
                        off = math.dist(land, ARRIVAL)
                        toward = min(math.dist((land[0] + stands * math.cos(a / 10), land[1] + stands * math.sin(a / 10)), ARRIVAL) for a in range(63))
                        self.assertGreater(min(off, toward), self.radius + 2, "%s can land on players arriving" % told)
                    clock += fire["RunTime"] + slack
        need, jam = parameters(role), read(SERVER / "Entity" / "Effects" / "Christmas" / "Christmas_Sleigh_Jammed.json")["Duration"]
        self.assertGreater(need["BetweenWait"][0], need["VolleyTime"][1] + jam, "a volley is due before the last one is over")

    def test_the_last_phase_leaves_nothing_behind(self):
        fight = read(SERVER / "EncounterManager" / "Christmas" / "Christmas_Sleigh_Encounter.json")["Modify"]
        slots = fight["_ForwardedModifiers"]
        groups = {name: read(SERVER / "NPC" / "Groups" / (name + ".json"))["IncludeRoles"] for name in fight["BossGroups"] + fight["SweepGroups"]}
        forms, role = [fight["FallbackRole"], slots["Phase2Transition"]["NextRole"]], slots["Phase3Transition"]["NextRole"]
        while role:
            forms.append(role)
            role = parameters(read(FLIGHT / (role + ".json"))).get("NextRole") if "Parameters" in read(FLIGHT / (role + ".json")) else None
        self.assertEqual({"*" + form for form in forms}, {role for name in fight["BossGroups"] for role in groups[name]}, "a form the fight loses hold of")
        wreck = parameters(read(FLIGHT / "Christmas_Sleigh_Falling.json"))["WreckRole"]
        for role in (wreck, slots["Phase3Behavior"]["AddRole"], slots["FightWaves"]["Role"], slots["FightWaves"]["FarRole"]):
            self.assertIn("*" + role, [role for name in fight["SweepGroups"] for role in groups[name]], "a lost fight leaves it standing")
        parked = read(FLIGHT / (wreck + ".json"))
        self.assertEqual(parameters(parked)["BossGroup"], fight["BossGroups"], "the wreck leaves while the boss lives, or never")
        self.assertTrue(list(found(parked, lambda o: o.get("Type") == "Remove")), "a won fight leaves the wreck, still firing")
        macros = SERVER / "EncounterManager" / "Christmas" / "Macros"
        cleared = {o["Name"] for o in found(read(macros / "Macro_Christmas_Sleigh_Reset.json"), lambda o: o.get("Type") == "SetFlag")}
        raised = {value for slot in slots.values() for key, value in slot.items() if key.endswith("Flag") and value}
        self.assertLessEqual(raised, cleared, "the next try never plays this again")
        opened = [parameters(read(macros / "Macro_Christmas_Sleigh_Phase.json"), **slots[phase])["OpenFlag"] for phase in ("Phase2Behavior", "Phase3Behavior")]
        self.assertEqual(len(set(opened)), 2, "the first phase's line would keep the wreck's from showing")

    def test_no_form_of_the_boss_heals(self):
        """The game heals any creature left alone a while, and starts it again at every change of form."""
        chief = read(FLIGHT / "Christmas_Thief_Chief.json")["Modify"]["AttackSequence"]
        for name in ("Components/Christmas_Sleigh_Chase", "Christmas_Sleigh_Reeling", "Christmas_Sleigh_Falling", "Components/" + chief):
            self.assertIn({"Type": "SetHealthRegen", "EnableRegen": False}, list(found(read(FLIGHT / (name + ".json")), lambda o: o.get("Type") == "SetHealthRegen")), name)

    def test_sweep_shots_leave_the_barrel_that_points_their_way(self):
        for side, count in (("Sweep_Left", 24), ("Sweep_Right", 24), ("Wreck_Left", 6), ("Wreck_Right", 6)):
            sweep = read(STEPS / ("Christmas_Sleigh_%s.json" % side))
            spin = next(part for part in sweep["Interactions"] if isinstance(part, dict) and part.get("Type") == "Parallel")
            entry = self.model["AnimationSets"][spin["Effects"]["ItemAnimationId"]]["Animations"][0]
            turning = read(COMMON / entry["Animation"])
            nodes = turning["nodeAnimations"]
            shots = [step(entry) for entry in spin["Interactions"][0]["Interactions"][0]["Interactions"]]
            self.assertEqual(len([fire for fire in shots if "Config" in fire]), count)
            time = 0
            for fire in shots:
                if "Config" not in fire:
                    time += fire["RunTime"]
                    continue
                config = shot(fire["Config"])
                gun = yaw_at(nodes["Gun Base"]["orientation"], time * FRAMES)
                aim = config["SpawnRotationOffset"]["Yaw"]
                off = (aim - gun + 180) % 360 - 180
                self.assertLess(abs(off), 1, "%s, %s at %.2f s: the gun points %.0f" % (side, fire["Config"], time, gun % 360))
                half = math.radians(gun) / 2
                pose = {
                    "Piston": (xyz(nodes["Piston"]["position"][0]["delta"]), (0, 0, 0, 1)),
                    "Gun": ((0, 0, 0), quat(nodes["Gun"]["orientation"][0]["delta"])),
                    "Gun Base": ((0, 0, 0), (0, math.sin(half), 0, math.cos(half))),
                }
                self.assertPlace(self.start(config), self.flash(fire, pose), "%s, %s" % (side, fire["Config"]))
                time += fire["RunTime"]


if __name__ == "__main__":
    unittest.main()
