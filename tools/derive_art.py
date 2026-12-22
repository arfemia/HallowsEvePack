#!/usr/bin/env python3
"""Derives the Hallow's Eve art, and Christmas's sleigh art, from two seed models and a few vendored vanilla files.

    python tools/derive_art.py              # regenerate every output into the pack
    python tools/derive_art.py --check      # validate and compare with the tree; writes nothing
    python tools/derive_art.py --out DIR    # write the outputs under DIR instead of the pack
    python tools/derive_art.py --seed DIR   # read the seed (and DIR/vanilla) from DIR
    python tools/derive_art.py --vendor ZIP # refresh tools/seed/vanilla/ from a game Assets.zip

The seeds are JackoLantern01.blockymodel and JackoLantern01_Texture.png, and the artist's Christmas
sleigh, sleigh/Sleigh.blockymodel, read from tools/seed/ (byte copies, kept beside the tool so the
pack rebuilds from its own repo) unless --seed names another folder. The vanilla inputs are byte
copies of files from the installed
game's Assets.zip, kept under tools/seed/vanilla/ at their Assets.zip paths (VANILLA_FILES);
--vendor rewrites them from the Assets.zip it is given. A rerun writes byte-identical
files: nothing here is random, and PNGs carry no metadata.

What it writes (pack-relative):
  Common/Items/Hallows_Eve/<Model>/<Model>.blockymodel  seven item models, each a vanilla
      rig around seed or scripted geometry; scaling goes through `shape.stretch`, so every
      `settings.size` stays an integer and the UVs stay locked to it.
  Common/Items/Hallows_Eve/Horseman_Breastplate/        the chest both Horseman's Breastplates wear
      on a player: his collar chest with its high collar and cape cut away (PLAYER_CHEST_CUT).
  Common/Items/Hallows_Eve/<Model>/*_Texture.png        Pillow/numpy textures: variants of
      the seed texture, recolours of the vanilla wand and essence textures, and the painted
      Cursed Geode.
  Common/Blocks/Hallows_Eve/Carving_Bench/              the Carving Bench: the vanilla
      Workbench rig with carving props on it, and its 128x128 atlas.
  Common/Blocks/Hallows_Eve/Steed_Trophy/               the Horseman's Steed Trophy: the vanilla
      horse rig wearing his black horse's barding and rotted tail, shrunk onto a small plinth,
      and its 512x256 atlas (the horse's coat, the barding's and the tail's textures side by
      side, the plinth painted below the tail's), since a block wears one texture.
  Common/Items/Hallows_Eve/Horsemans_Reins/             the Horseman's Reins' texture: the vanilla
      leather strap's, turned black with rotted-green highlights (the item wears the strap model).
  Common/NPC/Hallows_Eve/<Mob>/                         the Lost Soul (on the Spirit_Ember
      rig) and the Geode Wraith (on the Wraith rig): every vanilla node kept, so the vanilla
      animations still drive them, plus a recoloured texture.
  Common/NPC/Hallows_Eve/Headless_Horseman/             the Headless Horseman: the Skeleton rig
      with its skull hidden; the rider his mounted Model JSON hangs on his black horse, and the
      rider's armour; the lanterns he carries; and the Jack Helm as his flying Head wears it. They
      wear vanilla's burnt skeleton texture and this pack's lantern, helm and armour textures, so
      none has its own.
  Common/Icons/ItemsGenerated/Hallows_Eve_*.png         64x64 item icons from a small
      orthographic renderer at each family's vanilla IconProperties angle.
  Common/Icons/ModelsGenerated/Hallows_Eve_*.png        128x128 model icons for the mobs and the
      Horseman's Steed (drawn full size on the Steed Trophy's atlas).
  Common/Blocks/Harvest_Feast/Golden_Plate/Golden_Plate_Texture.png  Martha's Golden Plate, Harvest
      Feast's keepsake: the game's plate texture (PLATE_TEXTURE) recoloured gold by its own shading,
      worn on the game's plate model, so no model is derived.
  Common/Icons/ItemsGenerated/Harvest_Feast_Golden_Plate.png  its icon: the game's own plate icon
      (PLATE_ICON) recoloured the same gold and sized to fill a 64x64 item icon.
  Common/Icons/ItemsGenerated/Harvest_Feast_Turkey_Trophy.png  the Turkey Trophy's icon: the game's
      own turkey portrait (TURKEY_ICON) sized to a 64x64 item icon, nothing redrawn.
  Common/Blocks/Harvest_Feast/Golden_Turkey_Trophy/Golden_Turkey_Trophy_Texture.png  the Golden Turkey
      Trophy: the game's turkey texture (TURKEY_TEXTURE) recoloured gold the Golden Plate's way, worn on
      the game's turkey model; its icon Common/Icons/ItemsGenerated/Harvest_Feast_Golden_Turkey_Trophy.png
      is the turkey portrait in the same gold, sized to 64x64.
  Common/Items/Harvest_Feast/Great_Turkey_Mantle/Great_Turkey_Mantle_Texture.png  the Great Turkey
      Mantle: the game's raven leather chest texture (RAVEN_CHEST_TEXTURE) with its blue-black feathers
      turned a turkey's bronze (TURKEY_FEATHER_RAMP), worn on the game's raven chest model; its icon
      Common/Icons/ItemsGenerated/Harvest_Feast_Great_Turkey_Mantle.png is the game's raven chest icon
      (RAVEN_CHEST_ICON) recoloured the same way, at its own 64x64.
  Common/NPC/Christmas/Sleigh/Sleigh.blockymodel        Santa's sleigh as the parked sleigh wears it: a byte
      copy of the seed sleigh, as the artist made it; Sleigh_Flying.blockymodel is the same without its
      light strings and the present on the seat (SLEIGH_FLYING_CUT), so the flying sleigh and its rider
      stay under the node cap. Animations/Rest.blockyanim is an animation with no node tracks, which the
      flying sleigh's Model JSON names for the animations the game asks for by name (Alerted) that the
      artist's six do not cover, so it plays and nothing moves. Animations/Jammed.blockyanim holds the last
      frame of the artist's Open_Present, for the gun a snowball has jammed.
  Common/NPC/Christmas/Thief_Chief/                    the Thief Chief seated in the flying sleigh: the
      vanilla Trork rig posed in the seat (Thief_Chief_Rider.blockymodel), and the Chieftain's chest,
      tusks and eyes and the Santa hat worn on him (Thief_Chief_Rider_*.blockymodel), all scaled to the
      sleigh (K_CHIEF_RIDER); and Chest_Red_Texture.png, the Chieftain's chest texture in a Santa-coat
      red with its iron trim kept, which he wears seated and on foot.
  Common/Blocks/Christmas/Toy_Sleigh/                   the Toy Sleigh block: the sleigh shrunk to a block,
      wearing the sleigh's own texture.
  Common/Blocks/Christmas/Iron_Reindeer_Figure/         the Iron Reindeer Figure block: the artist's iron
      reindeer shrunk onto a plinth, on one 256x256 atlas (his texture and the plinth's paint).
  Common/Items/Christmas/Sleigh_Driver/                 the Sleigh Driver's gloves and boots textures: the
      game's wool hands and feet textures with the wool turned Santa red and the cuff band white fur;
      their icons are the game's wool icons recoloured the same way.
  Common/Icons/ItemsGenerated/Christmas_*.png           the Toy Sleigh's, the Iron Reindeer Figure's and the
      sleigh driver's gear's icons.
  Common/NPC/Seasons_Of_Orbis/Voidtaken_Horseman/       the Voidtaken Horseman's textures: a void purple copy
      (VOID_RAMP) of each texture the Horseman's mounted Model JSON names that holds any green; and, beside
      Common/, his own Model JSON (VOIDTAKEN_MOUNTED_MODEL), written from that one with those copies, the
      void flame and the violet light.
  Server/.../Seasons_Of_Orbis_Voidtaken_*                the fire he leaves on the ground: the shared boss fire
      patch, the game's Burn effect, its model sheen, screen overlay (Common/ScreenEffects/), buff bar icon
      (Common/Icons/StatusEffects/) and both their particle systems, each a void purple copy written from
      its source (voidtaken_fire), the overlay kept to the screen's edges and the filled discs thinned. The effect joins the CommonLib effect families that list Burn
      (families_of), so this output is read from CommonLib's checkout at ../../libs/ziggfreed-common.

What it reads from the pack and never writes: the artist's hand-made Headless Horseman art, copied
into Common/ as it came. Common/Items/Hallows_Eve/Horseman_Armor/ holds his armour (the collar
chest, hands, legs and helm, each with a plain and a gold texture), which the Horseman and the
chase set wear, and Horseman_Armor/Player/ the artist's exports of a piece made to fit a player
(the legs, with their own plain and gold textures), which the chase set wears in place of the
Horseman's own; the rider's armour, the
Breastplates' chest and the set's icons derive from them.
Common/NPC/Hallows_Eve/Headless_Horseman/Horse/ holds his black horse's texture, barding and
rotted tail, which his mounted Model JSON and the steed's name directly, and which the Steed
Trophy is baked from. Replace those files to change his look.
Common/NPC/Christmas/Sleigh/ holds the artist's sleigh texture and its six animations
(Animations/, beside the Rest.blockyanim and Jammed.blockyanim this tool writes), which the sleigh's Model JSONs name
directly, and Common/NPC/Christmas/Iron_Reindeer/
his iron reindeer, which the reindeer's Model JSON names and the Iron Reindeer Figure is baked from.
Replace those files (and tools/seed/sleigh/ for the sleigh's model) to change their look.

Format facts this relies on (reference/shared-source/release and the Hytale Blockbench plugin):
  - A node's shape is centred at position + orientation * offset, in its parent's frame,
    and its children hang from that same point (BlockyModelBoundsParser).
  - `stretch` scales the node's own size only, so a uniform scale of a subtree multiplies
    every stretch, offset and child position by k.
  - A textureLayout face covers `offset` plus the face's size; a mirrored axis runs from
    `offset` back towards zero (hytale_plugin.js, the textureLayout parse).
  - A vanilla animation drives nodes by name, so a derived model that keeps every vanilla
    node name (adding nodes, or hiding a shape with `visible: false`) animates as the vanilla
    model does.
"""
import argparse
import copy
import io
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))  # `python -I` leaves the script's folder out

import vanilla_files  # noqa: E402

PACK = TOOLS.parent
DEFAULT_SEED = TOOLS / "seed"
SEED_MODEL = "JackoLantern01.blockymodel"
SEED_TEXTURE = "JackoLantern01_Texture.png"

HE_ITEMS = "Items/Hallows_Eve"      # Common/-relative, the way an item or block JSON names a file
HE_BLOCKS = "Blocks/Hallows_Eve"
HE_NPCS = "NPC/Hallows_Eve"
HORSEMAN = f"{HE_NPCS}/Headless_Horseman"
ICONS = "Common/Icons/ItemsGenerated"
MODEL_ICONS = "Common/Icons/ModelsGenerated"

# --- scale -------------------------------------------------------------------------------

SEED_BODY = (30, 28, 30)        # the seed's Base box, in px
K_BOMB = 16 / 30                # the lantern shrinks to vanilla Weapon_Bomb's 16 px body
K_HELM = 1.15                   # 34.5 px: wide enough to swallow the player's 30 px head
K_PLATE = 1.4                   # the shield plate: a 42 x 39 px face, 5.6 px thick

# Lantern_Bomb_Center drops the body 10 px, as vanilla Fire_Center.blockymodel drops `Bomb`.
BOMB_CENTER_DROP = -10.0
# Jack_Helm centres the pumpkin 1 px above the head attachment's centre (vanilla
# Helmet_Base sits 2 px up; 1 px leaves a 1 px margin under the chin and 3 px over the crown).
HELM_CENTRE_Y = 1.0

# --- texture layout (64x64, x, y, w, h) -----------------------------------------------------

FRONT = (0, 0, 30, 28)          # the carved face; its transparent pixels are the cut-outs
SIDE = (0, 28, 30, 28)          # rind: back, right and (mirrored) left
TOP = (30, 0, 30, 30)           # rind: top and bottom (mirrored)
GLOW = (30, 30, 28, 20)         # the radial glow behind the cut-outs
STEM = (2, 56, 12, 8)
HANDLE = (14, 56, 24, 7)        # new: the shield grip, in pixels the seed leaves empty
FUSE_CORD = (40, 56, 3, 8)      # new: Fuse sides
FUSE_CORD_END = (43, 56, 3, 3)  # new: Fuse top and bottom
FUSE_BURN = (46, 56, 3, 5)      # new: Fuse2 sides
FUSE_BURN_END = (49, 56, 3, 3)  # new: Fuse2 top and bottom
FUSE_TIP = (52, 56, 3, 1)       # new: Fuse_Lit sides
FUSE_TIP_END = (52, 57, 3, 3)   # new: Fuse_Lit top

# Jack Helm's worn-gear mark, painted into the face and rind regions it already uses. Rows
# count down each 28-row face; the carved mouth ends on row 23, so the mark starts below it.
HELM_BAND_ROWS = (24, 25)       # a leather chin band right round the helm, under the mouth
HELM_RIM_ROWS = (26, 27)        # the hollowed neck rim on the bottom edge
HELM_STRAP = (12, 6, 6, 18)     # x, first row, width, rows: a cheek strap down the rind
HELM_BUCKLE = (11, 13, 8, 5)    # x, first row, width, rows: a brass buckle on that strap

# --- vanilla rigs (copied verbatim from reference/shared-source/release/HytaleAssets/Common/) ----------

def none_node(name, position, orientation, is_piece, offset=(0, 0, 0), shading="flat"):
    return {
        "name": name,
        "position": vec(position),
        "orientation": quat(orientation),
        "shape": {
            "type": "none",
            "offset": vec(offset),
            "stretch": vec((1, 1, 1)),
            "settings": {"isPiece": is_piece},
            "textureLayout": {},
            "unwrapMode": "custom",
            "visible": True,
            "doubleSided": False,
            "shadingMode": shading,
        },
        "children": [],
    }


# NPC/Intelligent/Goblin/Models/Weapons/Bomb/Fire.blockymodel (and Fire_Center.blockymodel)
def bomb_chain():
    r = none_node("R-Attachment", (0, 0, 0), (-0.035349, 0.175192, 0.050483, 0.982604), True)
    p = none_node("Origin_Projectile", (0, 13, 0), (0, 0, 0, 1), True)
    i = none_node("Origin_Item", (0, -5, 0), (0, 0, 0, 1), False)
    r["children"].append(p)
    p["children"].append(i)
    return r, i


# Items/Weapons/Shield/Iron.blockymodel
def shield_chain():
    l_att = none_node("L-Attachment", (0, 34, 0), (0, 0, 0, 1), True)
    p = none_node("Origin_Projectile", (3, 26, 14), (0.258819, 0, 0, 0.965926), True)
    i = none_node("Origin_Item", (1, -29.51666, 0.875644), (-0.258819, 0, 0, 0.965926), False)
    l_att["children"].append(p)
    p["children"].append(i)
    return l_att, i


# Iron.blockymodel's Handle, and Shield1's place under it: Shield1 undoes the Handle's
# orientation, so the plate lines up with Origin_Item, its outer face on +X ("right":
# vanilla paints every shield emblem into the right faces and plain planks into the left).
SHIELD_HANDLE_POSITION = (-4, 0, 0)
SHIELD_HANDLE_ORIENTATION = (-0.430459, -0.560986, 0.430459, 0.560986)
SHIELD_HANDLE_SIZE = (24, 6, 7)
SHIELD_HANDLE_STRETCH = (1.2, 1, 1)
SHIELD_PLATE_POSITION = (0, 0, -6.6)
SHIELD_PLATE_ORIENTATION = (0.430459, 0.560986, -0.430459, 0.560986)
SHIELD_PLATE_SIZE = (4, 28, 30)     # thickness, then the seed face's 28 x 30 on y and z


# Items/Armors/Iron/Head.blockymodel
def helm_root():
    return none_node("Head", (0, 0, -2), (0, 0, 0, 1), True, offset=(0, 15, 3))


# Items/Halloween_Props/Pumpkin_Carve_01.blockymodel
def prop_root():
    return none_node("R-Attachment", (0, 0, 0), (0, 0, 0, 1), True, shading="fullbright")


# Fire.blockymodel's fuse, which hangs from `Bomb_Top` (9 px up, turned 180 degrees about Y).
# The lantern has no cap, so the fuse hangs from the body with that turn folded in:
# orientation = Bomb_Top * Fuse, position = Bomb_Top's turn applied to Fuse's position.
FUSE_ORIENTATION = (-0.014919, 0.917418, 0.203387, 0.341695)
FUSE_XZ = (0.332731, -0.378676)
# The fuse's pivot sits 1 px above the body's top face; its box starts 2 px below the pivot,
# so it roots 1 px into the body (vanilla's roots into the 4 px Bomb_Top cap instead).
FUSE_RISE = 1.0
FUSE_SPECS = [
    # name, position, orientation, offset, stretch, size, shading
    ("Fuse", None, FUSE_ORIENTATION, (0, 2, 0), (0.953088, 1, 0.987346), (3, 8, 3), "flat"),
    ("Fuse2", (0, 3.12711, 0.065393), (-0.376923, 0, 0, 0.926245), (0, 2, 0),
     (0.974462, 1, 1.00301), (3, 5, 3), "fullbright"),
    ("Fuse_Lit", (0, 2.721891, 0), (0, 0, 0, 1), (0, 0, 0), (0.866498, 1, 0.927509), (3, 1, 3),
     "fullbright"),
]
FUSE_FACES = {
    "Fuse": ({f: FUSE_CORD for f in ("front", "back", "right", "left")}
             | {f: FUSE_CORD_END for f in ("top", "bottom")}),
    "Fuse2": ({f: FUSE_BURN for f in ("front", "back", "right", "left")}
              | {f: FUSE_BURN_END for f in ("top", "bottom")}),
    "Fuse_Lit": {f: FUSE_TIP for f in ("front", "back", "right", "left")} | {"top": FUSE_TIP_END},
}

# --- icon angles: each family's vanilla IconProperties.Rotation (Server/Item/Items/) --------

ANGLE_BOMB = (4.685, 6.935, 315)        # Weapon/Bomb/Weapon_Bomb.json
ANGLE_SHIELD = (315, 270, 0)            # Weapon/Shield/Template_Weapon_Shield.json
# The helm takes the lower armor-head tilt (Armor/Mithril/Armor_Mithril_Head.json) rather than
# Armor_Iron_Head's (22.5, 45, 22.5), which is also the block angle: less crown and more side,
# so the strap and neck rim show and the helm never renders as the lantern's twin.
ANGLE_HELM = (15, 45, 15)
ANGLE_BLOCK = (22.5, 45, 22.5)          # Deco/Deco_Halloween_Pumpkin_Scary.json
ANGLE_WAND = (45, 90, 0)                # Weapon/Wand/Weapon_Wand_Wood.json
ANGLE_ESSENCE = (0, 0, 0)               # Ingredient/Ingredient_Life_Essence.json
ANGLE_CRYSTAL = (34.315, 29.815, 22.5)  # Ingredient/Crystal/Ingredient_Crystal_Purple.json
ANGLE_ARMOR = (22.5, 45, 22.5)          # Armor/Iron/Armor_Iron_Chest.json, and its hands, legs and head
ANGLE_REINS = (60, 30, 0)               # from above, so the two flat straps show their faces, as the
                                        # game's own leather strap icon draws them

# --- quality colours: Server/Item/Qualities/<Quality>.json TextColor ------------------------

TIERS = {
    # quality: (TextColor, how far the rind moves toward it, brightness gain on that colour)
    "Common": ("#c9d2dd", 0.12, 1.15),
    "Uncommon": ("#3e9049", 0.72, 1.15),
    "Rare": ("#2770b7", 0.75, 1.15),
    "Epic": ("#8b339e", 0.82, 1.3),
}

# --- vanilla inputs: byte copies of the installed game's files, under tools/seed/vanilla/ ----
# Keys are Common/-relative, as a model or item JSON names them. They are vendored from Update 8's
# Assets.zip; the live 0.7.7 game's differ only in the Skeleton, Horse and Player models (Update 8's
# horse names its saddle node Mount-Attachment, where 0.7.7's named it Saddle-Attachment).

WORKBENCH = "Blocks/Benches/Workbench.blockymodel"
WORKBENCH_TEXTURE = "Blocks/Benches/Workbench_Texture.png"
WAND = "Items/Weapons/Wand/Wood.blockymodel"
WAND_TEXTURE = "Items/Weapons/Wand/Wood_Texture.png"
SPIRIT = "NPC/Elemental/Spirit_Ember/Models/Model.blockymodel"
SPIRIT_TEXTURE = "NPC/Elemental/Spirit_Ember/Models/Texture.png"
WRAITH = "NPC/Undead/Wraith/Models/Model.blockymodel"
WRAITH_TEXTURE = "NPC/Undead/Wraith/Models/Texture.png"
ESSENCE = "Resources/Ingredients/Essence.blockymodel"
ESSENCE_TEXTURE = "Resources/Ingredients/Essence_Textures/Life_Essence_Texture.png"
GHOUL = "NPC/Undead/Ghoul/Models/Model.blockymodel"
GHOUL_TEXTURE = "NPC/Undead/Ghoul/Models/Texture.png"
SKELETON = "NPC/Undead/Skeleton/Models/Model.blockymodel"
SKELETON_BURNT_TEXTURE = "NPC/Undead/Skeleton/Models/Model_Textures/Burnt.png"
PLAYER = "Characters/Player.blockymodel"
HORSE = "NPC/Livestock/Horse/Models/Model.blockymodel"
STRAP = "Resources/Materials/Strap_Leather.blockymodel"
STRAP_TEXTURE = "Resources/Materials/Strap_Leather_Texture.png"
# The game's plate (Deco_Plate): its 64x32 texture and its 64x64 item icon. Harvest Feast's Golden
# Plate wears the game's plate model with a gold recolour of the texture, and takes the same gold
# recolour of the icon, sized to fill the square: an item's Icon must sit under
# Icons/ItemsGenerated/ or Icons/Items/.
PLATE_TEXTURE = "Blocks/Miscellaneous/Plate_Texture.png"
PLATE_ICON = "Icons/ItemsGenerated/Deco_Plate.png"
GOLDEN_PLATE_TEXTURE = "Blocks/Harvest_Feast/Golden_Plate/Golden_Plate_Texture.png"
GOLDEN_PLATE_ICON = f"{ICONS}/Harvest_Feast_Golden_Plate.png"
# Dark to bright: the plate's own shading, lowest to highest, laid over these golds.
GOLD_RAMP = [(0.0, "#6b4510"), (0.35, "#a8741e"), (0.65, "#d9a63a"), (0.85, "#f2cf66"), (1.0, "#fff3c0")]
# The game's own 128x128 turkey portrait, which Harvest Feast's Turkey Trophy (a block wearing the
# game's turkey model, a rare drop from a Wild Turkey) takes as its item icon, sized to 64x64: an
# item's Icon must sit under Icons/ItemsGenerated/ or Icons/Items/, and the game ships no turkey there.
TURKEY_ICON = "Icons/ModelsGenerated/Turkey.png"
TURKEY_TROPHY_ICON = f"{ICONS}/Harvest_Feast_Turkey_Trophy.png"
# The Golden Turkey Trophy, the Great Turkey's rarest find: the Turkey Trophy's block (the game's turkey
# model) wearing the game's turkey texture recoloured gold by its own shading, and the game's turkey
# portrait recoloured the same gold for its item icon.
TURKEY_TEXTURE = "NPC/Livestock/Turkey/Models/Texture.png"
GOLDEN_TURKEY_TEXTURE = "Blocks/Harvest_Feast/Golden_Turkey_Trophy/Golden_Turkey_Trophy_Texture.png"
GOLDEN_TURKEY_ICON = f"{ICONS}/Harvest_Feast_Golden_Turkey_Trophy.png"
# The Great Turkey Mantle, the chest piece only the Great Turkey drops: the game's raven leather chest
# (its model, worn as it is) with the raven's blue-black feathers turned a turkey's bronze, the leather
# left alone; its icon is the game's raven chest icon recoloured the same way.
RAVEN_CHEST_TEXTURE = "Items/Armors/Leather_Raven/Chest_Texture.png"
RAVEN_CHEST_ICON = "Icons/ItemsGenerated/Armor_Leather_Raven_Chest.png"
GREAT_TURKEY_MANTLE_TEXTURE = "Items/Harvest_Feast/Great_Turkey_Mantle/Great_Turkey_Mantle_Texture.png"
GREAT_TURKEY_MANTLE_ICON = f"{ICONS}/Harvest_Feast_Great_Turkey_Mantle.png"
# Dark to bright: a turkey's tail feathers, from the brown at the quill to the pale band at the tip.
TURKEY_FEATHER_RAMP = [(0.0, "#2b170c"), (0.3, "#5a3218"), (0.6, "#8f5426"), (0.82, "#c08240"), (1.0, "#f0d08a")]
# Christmas's Thief Chief, seated in Santa's sleigh: the game's Trork rig in the Chieftain's texture,
# wearing the Chieftain's chest (in CHIEF_CHEST_RED), tusks and eyes, and the Santa hat the game's
# Christmas Trork wears (its greyscale texture, which the Model JSON tints with GradientSet
# Colored_Cotton, GradientId Red, as the game's Trork_Christmas does).
TRORK = "NPC/Intelligent/Trork/Models/Model.blockymodel"
TRORK_CHIEFTAIN_TEXTURE = "NPC/Intelligent/Trork/Models/Model_Textures/Chieftain.png"
TRORK_ATTACHMENTS = "NPC/Intelligent/Trork/Models/Attachments"
CHIEF_CHEST = f"{TRORK_ATTACHMENTS}/Chieftain/Chest.blockymodel"
CHIEF_CHEST_TEXTURE = f"{TRORK_ATTACHMENTS}/Chieftain/Chest_Texture.png"
CHIEF_TUSKS = f"{TRORK_ATTACHMENTS}/Chieftain/Tusks.blockymodel"
CHIEF_TUSKS_TEXTURE = f"{TRORK_ATTACHMENTS}/Chieftain/Tusks_Texture.png"
TRORK_EYES = f"{TRORK_ATTACHMENTS}/Eyes/Eyes.blockymodel"
TRORK_EYES_TEXTURE = f"{TRORK_ATTACHMENTS}/Eyes/Eyes_Textures/Orange.png"
SANTA_HAT = "Cosmetics/Head/SantaHat.blockymodel"
SANTA_HAT_TEXTURE = "Cosmetics/Head/SantaHat_Texture/SantaHat_Greyscale_Texture.png"
# The Sleigh Driver's gloves and boots wear the game's wool hands and feet models (the boots in the
# Legs slot, as the game's own Wool Legs do) on these textures recoloured, and its wool icons recoloured.
WOOL_HANDS_TEXTURE = "Items/Armors/Wool/Hands_Texture.png"
WOOL_FEET_TEXTURE = "Items/Armors/Wool/Feet_Texture.png"
WOOL_HANDS_ICON = "Icons/ItemsGenerated/Armor_Wool_Hands.png"
WOOL_LEGS_ICON = "Icons/ItemsGenerated/Armor_Wool_Legs.png"
VANILLA_FILES = tuple(f"Common/{rel}" for rel in (
    WORKBENCH, WORKBENCH_TEXTURE, WAND, WAND_TEXTURE, SPIRIT, SPIRIT_TEXTURE,
    WRAITH, WRAITH_TEXTURE, ESSENCE, ESSENCE_TEXTURE, GHOUL, GHOUL_TEXTURE,
    SKELETON, SKELETON_BURNT_TEXTURE, PLAYER, HORSE, STRAP, STRAP_TEXTURE, PLATE_TEXTURE, PLATE_ICON,
    TURKEY_ICON, TURKEY_TEXTURE, RAVEN_CHEST_TEXTURE, RAVEN_CHEST_ICON,
    TRORK, TRORK_CHIEFTAIN_TEXTURE, CHIEF_CHEST, CHIEF_CHEST_TEXTURE, CHIEF_TUSKS, CHIEF_TUSKS_TEXTURE,
    TRORK_EYES, TRORK_EYES_TEXTURE, SANTA_HAT, SANTA_HAT_TEXTURE,
    WOOL_HANDS_TEXTURE, WOOL_FEET_TEXTURE, WOOL_HANDS_ICON, WOOL_LEGS_ICON))

# --- the Cursed Geode: a scripted stone with a lit crack (64x64 texture, x, y, w, h) ---------

GEODE_SHELL = (14, 12, 14)      # the main stone, in px
GEODE_FRONT = (0, 0, 14, 12)    # stone with the crack cut through it (transparent pixels)
GEODE_SIDE = (14, 0, 14, 12)    # stone: back, right, left; the lumps take sub-rects of it
GEODE_TOP = (28, 0, 14, 14)     # stone: top and bottom
GEODE_GLOW = (42, 0, 12, 12)    # the cursed light behind the crack
GEODE_CRYSTAL_SIDE = (0, 16, 3, 7)
GEODE_CRYSTAL_TOP = (3, 16, 3, 3)
# The crack's column on each of the front face's 12 rows; rows 4-7 are two pixels wide.
GEODE_CRACK = (7, 7, 6, 6, 6, 7, 8, 8, 7, 6, 6, 7)
GEODE_WIDE_ROWS = (4, 5, 6, 7)
GEODE_LUMPS = [
    # name, centre (from the shell's centre), size, yaw in degrees: kept off the front face
    ("Shell2", (-3, 4, -2), (10, 8, 12), 20),
    ("Shell3", (3, -3, 0), (12, 6, 10), -15),
]
GEODE_CRYSTALS = [
    # name, root on the top face (from the shell's centre), size, (pitch, roll) in degrees
    ("Crystal", (0.5, 5, 1), (3, 7, 3), (8, -12)),
    ("Crystal2", (-2.5, 5, -1), (2, 5, 2), (0, 25)),
    ("Crystal3", (3, 5, -2), (3, 6, 3), (-10, -35)),
]

# --- the Carving Bench: the vanilla Workbench with carving props (128x128 atlas) -------------

BENCH_SIZE = (128, 128)         # the Workbench's 128x64 texture on top, the seed's 64x64 below
BENCH_SEED_AT = (0, 64)         # where the seed texture sits on the bench atlas
BLADE = (64, 64, 8, 8)          # the carving knife's steel, on the bench atlas
BENCH_BITS = (4, 96)            # 2x2 of rind on the atlas, for the carved-out pieces
K_BENCH_LANTERN = 0.6           # an 18 px jack-o'-lantern on the tabletop
K_BENCH_PUMPKIN = 0.3           # 9 px pumpkins stored on the lower shelf
TABLETOP_Y = 32                 # the Workbench's tabletop surface, in model px
SHELF_Y = 16.5                  # the Workbench's lower shelf (Base2) surface
# World positions (model px), placed clear of the Workbench's spool, papers, hammer, screws
# and vice, inside the Bench_Workbench hitbox (x -48..16, z -16..16).
BENCH_LANTERN_AT = (-36, -6)    # x, z on the tabletop, left end, carved face to the front (+Z)
BENCH_PUMPKINS_AT = ((-28, 0), (-14, 0))    # x, z on the shelf
BENCH_KNIFE_AT = (-4, 13)       # x, z of the handle: the knife lies along the front edge
BENCH_KNIFE_YAW = 100           # degrees about Y: the blade points to +X
BENCH_BITS_AT = ((-24, 11), (-21, 13))      # x, z: two carved-out pieces of rind

# --- the mobs (G7): vanilla rigs kept whole, with their own texture ---------------------------

# The Lost Soul is the Spirit_Ember rig without its horns: a pale soul with a mint glow.
LOST_SOUL_HIDDEN_PREFIXES = ("R-Horn", "L-Horn")
# The Geode Wraith is the Wraith rig with amethyst growing out of its back and shoulders.
WRAITH_TEXTURE_GROWTH = 32      # rows added under the Wraith's 352x192 texture for the crystals
WRAITH_CRYSTAL_SIDE = (0, 192, 6, 16)   # on the grown Geode Wraith texture
WRAITH_CRYSTAL_TOP = (6, 192, 6, 6)
WRAITH_CRYSTALS = [
    # name, parent node, root (from the parent's centre), size, (pitch, roll) in degrees
    ("Crystal_Back", "Chest", (-6, 6, -10.5), (6, 16, 6), (-40, 10)),
    ("Crystal_Back2", "Chest", (5, 9, -10.5), (5, 13, 5), (-55, -15)),
    ("Crystal_Back3", "Chest", (0, -3, -10.5), (4, 10, 4), (-70, 5)),
    ("Crystal_L_Shoulder", "L-Shoulder", (2, 4, 0), (4, 11, 4), (5, -30)),
    ("Crystal_R_Shoulder", "R-Shoulder", (-2, 4, 0), (4, 11, 4), (-5, 30)),
]
ANGLE_MODEL = (10, 25, 0)       # the mobs' model icons: nearly front-on, like vanilla's

# --- the Headless Horseman: the vanilla Skeleton rig, headless, on foot and in the saddle -----
# An attachment's piece node takes the place of the base node it is named after: its children
# hang from that base node's centre in the base node's turn, and the piece's own position,
# offset and turn are dropped (graft() below gives the vanilla evidence). The rider and the
# lanterns root on nodes whose offset is zero, where a node's centre and pivot are one point.
# HEAD_HELM_SHIFT below rides the helm's root offset, which that rule drops.

# The skull's three shapes, hidden: the nodes stay, so the Skeleton's animations still drive
# the body; the flame burns in his neck, on the Fire node of the collar chest he wears.
HORSEMAN_HIDDEN = ("Head", "Jaw", "Jaw-Top")
# The rider: the Skeleton's body from the Pelvis up, without the skull, every node renamed with
# this prefix so none binds to the horse's own Pelvis, Chest or arms, hung from the horse's
# Mount-Attachment (the node vanilla's Saddle hangs from; a piece binds by name only, so the root
# must spell it as the horse does) and seated on the saddle's top.
RIDER_PREFIX = "Rider-"
RIDER_ROOT = "Mount-Attachment"
RIDER_SEAT = (0, 12, -2)        # the rider's Pelvis from Mount-Attachment, px: on the saddle
RIDER_POSE = [
    # node, then turns (axis, degrees) applied in its own frame on top of its rest orientation
    ("L-Thigh", (("y", 28), ("x", -78))),   # astride: thighs forward and out round the barrel
    ("R-Thigh", (("y", -28), ("x", -78))),
    ("L-Calf", (("x", 78), ("z", 12))),     # the calves hang again, feet out in the stirrups
    ("R-Calf", (("x", 78), ("z", -12))),
    ("R-Arm", (("x", -55),)),               # the lantern arm held out in front
    ("R-Forearm", (("x", -25),)),
    ("L-Arm", (("x", -35),)),               # the rein hand low at the horse's neck
    ("L-Forearm", (("x", -40),)),
]
K_HORSEMAN_LANTERN = 0.5        # a 15 px jack-o'-lantern carried by its stem
HORSEMAN_LANTERN_HANG = 6       # px from the hand's centre down to the lantern's top
# The Horseman's Head: the Jack Helm worn on vanilla's floating Skeleton_Head, whose Head node
# carries its shape 3 px lower and 5 px further back than the Skeleton's Head does.
HEAD_HELM_SHIFT = (0, -3, -5)

# --- the Horseman's armour: hand-made art, read from the pack (see the module notes) ----------
HORSEMAN_ARMOR = f"{HE_ITEMS}/Horseman_Armor"
ARMOR_COLLAR_CHEST = f"{HORSEMAN_ARMOR}/Headless_Horseman_Collar_Chest.blockymodel"
ARMOR_HANDS = f"{HORSEMAN_ARMOR}/Headless_Horseman_Hands.blockymodel"
ARMOR_LEGS = f"{HORSEMAN_ARMOR}/Headless_Horseman_Legs.blockymodel"
ARMOR_HELM = f"{HORSEMAN_ARMOR}/Headless_Horseman_Head.blockymodel"
# The Greaves' legs: the artist's export made to fit a player (see the module notes).
PLAYER_LEGS = f"{HORSEMAN_ARMOR}/Player/Headless_Horseman_Legs.blockymodel"
CHEST_TEXTURES = (f"{HORSEMAN_ARMOR}/Chest_Texture.png", f"{HORSEMAN_ARMOR}/Chest_Texture_Gold.png")
# Each model's textures: the plain one first, then the gold one the Flaming pieces and the hard
# ride wear.
ARMOR_TEXTURES = {
    ARMOR_COLLAR_CHEST: CHEST_TEXTURES,
    ARMOR_HANDS: (f"{HORSEMAN_ARMOR}/Hands_Texture.png", f"{HORSEMAN_ARMOR}/Hands_Texture_Gold.png"),
    ARMOR_LEGS: (f"{HORSEMAN_ARMOR}/Legs_Texture.png", f"{HORSEMAN_ARMOR}/Legs_Texture_Gold.png"),
    PLAYER_LEGS: (f"{HORSEMAN_ARMOR}/Player/Legs_Texture.png", f"{HORSEMAN_ARMOR}/Player/Legs_Texture_Gold.png"),
    ARMOR_HELM: (f"{HORSEMAN_ARMOR}/Head_Texture.png", f"{HORSEMAN_ARMOR}/Head_Texture_Gold.png"),
}
PLAIN, GOLD = 0, 1
# The chest both Breastplates wear on a player, in their two textures: the collar chest with these
# subtrees cut whole. His high collar is built to fill a headless neck (its plates, the Fire node
# and the collar's back), so on a player it swallows the chin; the three cape panels hang to the
# heels. What is left is his plate, emblem, pauldrons and skirt.
PLAYER_CHEST = f"{HE_ITEMS}/Horseman_Breastplate/Horseman_Breastplate.blockymodel"
PLAYER_CHEST_CUT = ("Collar", "Cape2", "Cape5", "Cape6")
# Every model a chase-set piece wears, with its two textures.
WORN_TEXTURES = {**ARMOR_TEXTURES, PLAYER_CHEST: CHEST_TEXTURES}
# The rider wears what the Horseman wears on foot: the collar chest (its Fire node is where his
# Model JSONs light the flame in his neck), the legs and the hands, each worn on the seated rider.
RIDER_ARMOR = [
    # derived model, the armour it is worn from, the prefix of its holder nodes
    (f"{HORSEMAN}/Horseman_Rider_Chest.blockymodel", ARMOR_COLLAR_CHEST, "Rider-Chest-"),
    (f"{HORSEMAN}/Horseman_Rider_Legs.blockymodel", ARMOR_LEGS, "Rider-Legs-"),
    (f"{HORSEMAN}/Horseman_Rider_Hands.blockymodel", ARMOR_HANDS, "Rider-Hands-"),
]
# The chase set's icons: each piece worn on vanilla's player rig, drawn the way vanilla draws its
# own armour icons (the whole chest and helm, but one glove and one leg, the right ones).
ARMOR_ICONS = [
    # icon id, armour model, texture (PLAIN or GOLD)
    ("Hallows_Eve_Horseman_Breastplate", PLAYER_CHEST, PLAIN),
    ("Hallows_Eve_Horseman_Gauntlets", ARMOR_HANDS, PLAIN),
    ("Hallows_Eve_Horseman_Greaves", PLAYER_LEGS, PLAIN),
    ("Hallows_Eve_Horseman_Helm", ARMOR_HELM, PLAIN),
    ("Hallows_Eve_Flaming_Horseman_Breastplate", PLAYER_CHEST, GOLD),
    ("Hallows_Eve_Flaming_Horseman_Gauntlets", ARMOR_HANDS, GOLD),
    ("Hallows_Eve_Flaming_Horseman_Greaves", PLAYER_LEGS, GOLD),
    ("Hallows_Eve_Flaming_Horseman_Helm", ARMOR_HELM, GOLD),
]
ARMOR_ICON_PIECES = {ARMOR_HANDS: "R-", PLAYER_LEGS: "R-"}   # name prefix of the pieces drawn

# --- the Horseman's Steed Trophy: his black horse, tiny, on a plinth, as one placeable block ---
# A block wears one texture, so the horse's coat, its barding's texture and its tail's sit side by
# side on one atlas and the barding and tail are worn on the horse rig ahead of time (graft), their
# faces moved onto their part of the atlas. The hand-made horse art is read from the pack.
HORSE_ART = f"{HORSEMAN}/Horse"
HORSE_COAT = f"{HORSE_ART}/Texture_black_horse.png"
HORSE_BARDING = f"{HORSE_ART}/Armor.blockymodel"
HORSE_BARDING_TEXTURE = f"{HORSE_ART}/Armor_black.png"
HORSE_TAIL = f"{HORSE_ART}/Mane.blockymodel"
HORSE_TAIL_TEXTURE = f"{HORSE_ART}/Mane_rotted_green.png"
STEED_TROPHY = f"{HE_BLOCKS}/Steed_Trophy/Steed_Trophy.blockymodel"
STEED_TROPHY_TEXTURE = f"{HE_BLOCKS}/Steed_Trophy/Steed_Trophy_Texture.png"
STEED_PORTRAIT = f"{HORSE_ART}#steed"   # the `rigs` key of the full-size steed its model icon draws
TROPHY_ATLAS = (512, 256)               # width, height
TROPHY_COAT_AT = (0, 0)                 # the coat's 224x256 texture
TROPHY_BARDING_AT = (224, 0)            # the barding's 160x192
TROPHY_TAIL_AT = (384, 0)               # the tail's 128x96
TROPHY_PLINTH_TOP_AT = (384, 96)        # the plinth's top and bottom, painted to its size (<= 32x32)
TROPHY_PLINTH_SIDE_AT = (384, 128)      # its four sides: a 32x4 strip, gold along the top row
K_TROPHY = 0.125                        # the horse rig is about 177 px tall: 1/8 stands it ~0.7 block high
TROPHY_PLINTH_HEIGHT = 3                # px; block models are 32 px to the block
TROPHY_PLINTH_MARGIN = 4                # px of plinth left around the horse, in all

# --- the Voidtaken Horseman: the mounted Horseman with every green of his turned void purple -----
# His Model JSON is written from the Horseman's mounted one, so a new attachment or a repainted texture
# reaches him on the next run: each texture that model names which holds any green gets a void copy
# (voidtaken_recolour), and one without keeps the Horseman's file.
HORSEMAN_MOUNTED_MODEL = "Server/Models/Hallows_Eve/NPC/Hallows_Eve_Headless_Horseman_Mounted.json"
VOIDTAKEN_MOUNTED_MODEL = ("Server/Models/Seasons_Of_Orbis/NPC/"
                           "Seasons_Of_Orbis_Voidtaken_Horseman_Mounted.json")
VOIDTAKEN_ART = "NPC/Seasons_Of_Orbis/Voidtaken_Horseman"
# The pack's one void purple: #6633cc is the Light of the Voidtaken armour ("#63c"), #8843ff and #d3baff
# the two colours of the game's Dungeon_Goblin_Void_Glow that his ward already wears. A green pixel takes
# the ramp's colour at its own brightness, so dark cloth stays dark and the eyes and ember stay bright.
VOID_RAMP = [(0.0, "#0c0814"), (0.45, "#6633cc"), (0.7, "#8843ff"), (1.0, "#d3baff")]
# His model light colours everything near him, the player and the held weapon included, so it is a dim,
# pale violet (the Geode Wraith's): a saturated full-strength one paints them solid blue.
VOID_LIGHT = "#649"
# The flame in his neck: the game's own purple void flame (the Void Spectre's hands). A tint cannot
# purple Fire_Green, whose own texture is green.
VOID_FLAME = "Void_Spectre_Hands"
GREEN_FLAME = "Fire_Green"      # the one particle swapped for it; any other the Horseman wears passes through
GREEN_HUES = (50.0, 180.0)      # degrees: yellow-green through blue-green
GREEN_MIN_SATURATION = 0.1
GREEN_MIN_VALUE = 0.04

# What the Voidtaken Horseman leaves burning on the ground, and what standing in it does to a player,
# is the pack's shared fire patch (FIRE_PATCH) turned void purple for him alone: the patch, the burn
# effect it applies, that effect's model sheen and screen overlay, and both their particle systems are
# all written from their sources, so the timing, size and damage stay the sources'. Only warm colours
# turn (WARM_HUES), through the same VOID_RAMP; red and yellow carry little or much luminance for how
# bright they look, so a warm colour's place on the ramp is the mean of its luminance and its value.
FIRE_PATCH = "Server/TriggerVolumes/Effects/SeasonsOfOrbis/Orbis_Boss_Fire_Patch.json"
VOIDTAKEN_PREFIX = "Seasons_Of_Orbis_Voidtaken_"
VOIDTAKEN_FIRE_PATCH = f"Server/TriggerVolumes/Effects/SeasonsOfOrbis/{VOIDTAKEN_PREFIX}Fire_Patch.json"
VOIDTAKEN_EFFECTS = "Server/Entity/Effects/SeasonsOfOrbis"
VOIDTAKEN_MODEL_VFX = "Server/Entity/ModelVFX/SeasonsOfOrbis"
VOIDTAKEN_PARTICLES = "Server/Particles/SeasonsOfOrbis/Voidtaken"
WARM_HUES = (70.0, 330.0)       # degrees: warm is below the first or above the second
TINT_KEYS = ("Color", "EntityTopTint", "EntityBottomTint", "HighlightColor", "PostColor")
# These two colour a burning player's whole model, held item included, so their purple is never
# brighter (luminance) than the warm colour it replaces. The others light the fire itself.
MODEL_TINT_KEYS = ("EntityTopTint", "EntityBottomTint")
# An effect derived from a game effect is a new id, and CommonLib's effect families list the game's
# effects by id, so the child joins that effect's families through its own Tags. Read from CommonLib's
# family files (the file name is the family), so no list here can fall behind them.
EFFECT_FAMILIES = (PACK.parent.parent / "libs" / "ziggfreed-common" / "zc-entity" / "src" / "main"
                   / "resources" / "Server" / "ZiggfreedCommon" / "EffectFamilies")
EFFECT_FAMILY_TAG = "ZigEffectFamily"
VOIDTAKEN_LANG = "seasonsoforbis"  # the pack lang file that names his derived effects
# A player in his fire must still see the fight in first person, and a purple veil lifts a night scene
# more than the game's dark red does. So the screen overlay keeps to the edges (alpha, 0..1, becomes
# STRENGTH * alpha ** EDGE: a higher EDGE clears more of the middle), and the pool's filled translucent
# sprites (RenderMode BlendLinear, the wide floor discs and rings) are drawn at FILL of their opacity.
# Flames and sparks keep theirs.
VOID_OVERLAY_STRENGTH = 0.7
VOID_OVERLAY_EDGE = 1.5
VOID_FILL_OPACITY = 0.35
# The vanilla files the fire is derived from (Assets.zip paths, vendored with VANILLA_FILES).
_TRAP = "Server/Particles/Combat/Fire_Stick/Fire_Trap"
_STATUS = "Server/Particles/Status_Effect/Fire"
VANILLA_FIRE_FILES = (
    "Server/Entity/Effects/Status/Burn.json", "Server/Entity/ModelVFX/Burn.json", "Common/ScreenEffects/Fire.png",
    "Common/UI/StatusEffects/Burn.png",
    *(f"{_TRAP}/{n}.particlesystem" for n in ("Fire_AoE_Spawn", "Fire_AoE2")),
    *(f"{_TRAP}/{n}.particlespawner" for n in (
        "Fire_AoE_Spawn_Flash", "Fire_AoE_Spawn_Sparks", "Fire_AoE_Spawn_Spawn2", "Fire_AoE_Spawn_Spawn",
        "Fire_AoE_Spawn_Circle", "Fire_AoE_Sparks", "Fire_AoE_FireFloor", "Fire_AoE2_FireFloor2",
        "Fire_AoE2_Circle2", "Fire_AoE_Circle", "Fire_AoE_CirclesFloor")),
    f"{_STATUS}/Effect_Fire.particlesystem",
    *(f"{_STATUS}/Spawners/StatusFire_{n}.particlespawner" for n in ("Sparks_Up", "Sparks", "Fire", "Smoke")),
)
VANILLA_FILES += VANILLA_FIRE_FILES

# --- the Horseman's Reins: the vanilla leather strap model, on a black leather texture ---------
REINS_TEXTURE = f"{HE_ITEMS}/Horsemans_Reins/Horsemans_Reins_Texture.png"

# --- Christmas: Santa's stolen sleigh, its rider, and the two keepsake blocks ------------------
# The artist's sleigh is a seed (tools/seed/sleigh/, as it came); its texture and animations, and his
# iron reindeer, are hand-made art read from the pack (see the module notes). The sleigh faces +Z,
# its origin on the ground under its middle, drawn at the Model JSONs' Scale 2.
XMAS_NPCS = "NPC/Christmas"
XMAS_BLOCKS = "Blocks/Christmas"
SLEIGH_SEED = "sleigh/Sleigh.blockymodel"          # under the seed folder
SLEIGH_ART = f"{XMAS_NPCS}/Sleigh"
SLEIGH = f"{SLEIGH_ART}/Sleigh.blockymodel"
SLEIGH_FLYING = f"{SLEIGH_ART}/Sleigh_Flying.blockymodel"
SLEIGH_TEXTURE = f"{SLEIGH_ART}/Sleigh1_Texture.png"
# A rest animation that moves no node, for the animations the game's flying template asks the sleigh's
# model for by name (Alerted) that the artist's six do not cover: the shape of the game's own empty
# animation (NPC/Beast/Scarak_Broodmother/Animations/Roll.blockyanim).
SLEIGH_REST = f"{SLEIGH_ART}/Animations/Rest.blockyanim"
# The gun jammed by a snowball: the pose the artist's opening ends in, held, with nothing turning.
SLEIGH_OPENING = f"{SLEIGH_ART}/Animations/Open_Present.blockyanim"
SLEIGH_JAMMED = f"{SLEIGH_ART}/Animations/Jammed.blockyanim"
# The flying sleigh drops the two light strings, by name, and the small present on the seat's front
# edge, by id, where the rider's legs go.
SLEIGH_FLYING_CUT = ("Lights L", "Lights R")
SLEIGH_SEAT_PRESENT = "134"
NODE_CAP = 255                  # the most nodes the client draws in one model, attachments included
# The Thief Chief in the seat: the vanilla Trork rig under a root named Origin (a piece, so it binds to
# the sleigh's Origin, which stands at the sleigh's zero), every other node renamed with RIDER_PREFIX,
# the whole tree shrunk so that at the sleigh's Scale 2 he stands at the Chieftain's own 1.15.
THIEF_CHIEF = f"{XMAS_NPCS}/Thief_Chief"
CHIEF_RIDER = f"{THIEF_CHIEF}/Thief_Chief_Rider.blockymodel"
CHIEF_CHEST_RED = f"{THIEF_CHIEF}/Chest_Red_Texture.png"
CHIEF_RIDER_PIECES = [
    # derived model, the attachment it is worn from, the texture it wears, the prefix of its holders
    (f"{THIEF_CHIEF}/Thief_Chief_Rider_Chest.blockymodel", CHIEF_CHEST, CHIEF_CHEST_RED, "Rider-Chest-"),
    (f"{THIEF_CHIEF}/Thief_Chief_Rider_Tusks.blockymodel", CHIEF_TUSKS, CHIEF_TUSKS_TEXTURE, "Rider-Tusks-"),
    (f"{THIEF_CHIEF}/Thief_Chief_Rider_Eyes.blockymodel", TRORK_EYES, TRORK_EYES_TEXTURE, "Rider-Eyes-"),
    (f"{THIEF_CHIEF}/Thief_Chief_Rider_Hat.blockymodel", SANTA_HAT, SANTA_HAT_TEXTURE, "Rider-Hat-"),
]
CHIEF_RIDER_MAX_NODES = 100     # the rider and his pieces together
K_CHIEF_RIDER = 0.575           # the Chieftain's Scale 1.15 over the sleigh's Scale 2
# The seat's top, in sleigh px: in front of the backrest (which stands at z -3..4), on the bench at
# y 28.5. The Pelvis is placed so that his lowest point (his seat and thighs) rests on it.
CHIEF_SEAT = (0, 28.5, 10)
# A Trork's calves and feet are longer than the sleigh's footwell is deep: posed any way they come out
# through its floor or its front, so they are cut, and his legs end in the footwell, out of sight.
CHIEF_CUT = ("L-Calf", "R-Calf")
CHIEF_POSE = [
    # node, then turns (axis, degrees) applied in its own frame on top of its rest orientation
    ("L-Thigh", (("x", -90),)),             # thighs straight out along the seat
    ("R-Thigh", (("x", -90),)),
    ("L-Arm", (("x", -40), ("z", -25))),    # arms forward and in, clear of the sleigh's sides,
    ("R-Arm", (("x", -40), ("z", 25))),     # his fists on the front rail
    ("L-Forearm", (("x", -80),)),
    ("R-Forearm", (("x", -80),)),
]
# The Toy Sleigh: the full sleigh (gun stowed, lights on) shrunk to stand inside one block.
TOY_SLEIGH = f"{XMAS_BLOCKS}/Toy_Sleigh/Toy_Sleigh.blockymodel"
K_TOY_SLEIGH = 0.28             # its 113 px length to 32 px, a block's
# The Iron Reindeer Figure: the artist's reindeer rig shrunk onto a plinth, the Steed Trophy's way, on
# one atlas: his 224x224 texture with the plinth's paint beside it.
REINDEER_ART = f"{XMAS_NPCS}/Iron_Reindeer"
REINDEER = f"{REINDEER_ART}/Deer_Model.blockymodel"
REINDEER_TEXTURE = f"{REINDEER_ART}/Deer_Texture.png"
REINDEER_FIGURE = f"{XMAS_BLOCKS}/Iron_Reindeer_Figure/Iron_Reindeer_Figure.blockymodel"
REINDEER_FIGURE_TEXTURE = f"{XMAS_BLOCKS}/Iron_Reindeer_Figure/Iron_Reindeer_Figure_Texture.png"
FIGURE_ATLAS = (256, 256)                # width, height
FIGURE_PLINTH_TOP_AT = (224, 0)          # the plinth's top and bottom, painted to its size (<= 32x32)
FIGURE_PLINTH_SIDE_AT = (224, 32)        # its four sides: a 32x4 strip, red along the top row
K_FIGURE = 0.125                         # the reindeer is about 174 px to his antler tips: ~0.7 block
# The Sleigh Driver's gloves and boots: the game's wool, Santa red by its own shading, the cuff band
# (the orange band round the wrist and ankle) white fur; leather, soles and buckles keep their colour.
DRIVER = "Items/Christmas/Sleigh_Driver"
DRIVER_HANDS_TEXTURE = f"{DRIVER}/Hands_Texture.png"
DRIVER_FEET_TEXTURE = f"{DRIVER}/Feet_Texture.png"
DRIVER_GLOVES_ICON = f"{ICONS}/Christmas_Sleigh_Driver_Gloves.png"
DRIVER_BOOTS_ICON = f"{ICONS}/Christmas_Sleigh_Driver_Boots.png"
# Dark to bright: Santa's coat red, and the white fur of its trim.
SANTA_RED_RAMP = [(0.0, "#3a070a"), (0.35, "#7a1015"), (0.7, "#b71e23"), (1.0, "#e8473d")]
SANTA_FUR_RAMP = [(0.0, "#a8a29c"), (0.5, "#dad6d0"), (1.0, "#ffffff")]


def worn(model):
    """The `rigs` key of an armour model as an icon draws it, worn on the player rig."""
    return f"{model}#worn"

# --- the Costume Wand: the vanilla wood wand's texture, recoloured by the nodes it skins -----

WAND_PARTS = [
    # node names, the colour they turn, strength, brightness gain on that colour
    (("Handle", "Handle2", "Stick"), "#3b2448", 0.85, 1.25),   # blackened wood, a violet cast
    (("Leave_Staff", "Leave_Staff2"), "#f28a1e", 0.9, 1.35),   # the leaves turn pumpkin orange
    (("Rope3", "Rope4"), "#8fd14a", 0.85, 1.2),                # a green cord
]


# =========================================================================================
# JSON helpers
# =========================================================================================

def num(value):
    """Six decimals like vanilla; integral values as ints, and never -0."""
    r = round(float(value), 6)
    if r == 0:
        return 0
    return int(r) if r.is_integer() else r


def vec(v):
    return {"x": num(v[0]), "y": num(v[1]), "z": num(v[2])}


def quat(q):
    return {"x": num(q[0]), "y": num(q[1]), "z": num(q[2]), "w": num(q[3])}


def layout(rect, mirror=(False, False)):
    return {"offset": {"x": rect[0], "y": rect[1]},
            "mirror": {"x": mirror[0], "y": mirror[1]}, "angle": 0}


def box_node(name, position, orientation, size, stretch, faces, shading="flat", offset=(0, 0, 0)):
    return {
        "name": name,
        "position": vec(position),
        "orientation": quat(orientation),
        "shape": {
            "type": "box",
            "offset": vec(offset),
            "stretch": vec(stretch),
            "settings": {"isPiece": False, "size": {"x": size[0], "y": size[1], "z": size[2]}},
            "textureLayout": {face: layout(rect) for face, rect in faces.items()},
            "unwrapMode": "custom",
            "visible": True,
            "doubleSided": False,
            "shadingMode": shading,
        },
        "children": [],
    }


def finish_model(root):
    """Numbers the nodes depth first and drops empty `children` lists from leaves."""
    counter = [0]

    def visit(node):
        counter[0] += 1
        node["id"] = str(counter[0])
        ordered = {"id": node["id"]}
        ordered.update({k: v for k, v in node.items() if k != "id"})
        node.clear()
        node.update(ordered)
        for child in node.get("children", []):
            visit(child)
        if not node.get("children"):
            node.pop("children", None)

    visit(root)
    return {"nodes": [root], "lod": "auto"}


# =========================================================================================
# The seed
# =========================================================================================

SEED_NAMES = {"cube--C1": "Glow", "cube--C2": "Stem", "cube--C3": "Stem2"}


def load_seed(seed_dir):
    model = json.loads((seed_dir / SEED_MODEL).read_text(encoding="utf-8"))
    base = next(n for n in walk(model["nodes"]) if n["name"] == "Base")
    base = copy.deepcopy(base)
    for node in walk([base]):
        node["name"] = SEED_NAMES.get(node["name"], node["name"])
        node.pop("id", None)
    with Image.open(seed_dir / SEED_TEXTURE) as image:
        texture = np.array(image.convert("RGBA"))
    return base, texture


def walk(nodes):
    for node in nodes:
        yield node
        yield from walk(node.get("children", []))


def scaled_body(seed_base, k, placement):
    """The seed's Base subtree, uniformly scaled by k about its own pivot.

    `stretch`, `offset` and every child `position` are multiplied by k; `settings.size`
    never changes. The returned body's centre sits at `placement` in its parent's frame.
    """
    body = copy.deepcopy(seed_base)

    def visit(node, is_root):
        shape = node["shape"]
        if not is_root:
            node["position"] = vec([node["position"][a] * k for a in "xyz"])
        node["orientation"] = quat([node["orientation"][a] for a in "xyzw"])
        shape["offset"] = vec([shape["offset"][a] * k for a in "xyz"])
        if shape["type"] in ("box", "quad"):
            shape["stretch"] = vec([shape["stretch"][a] * k for a in "xyz"])
        for child in node.get("children", []):
            visit(child, False)

    visit(body, True)
    centre = seed_base["shape"]["offset"]["y"] * k
    body["position"] = vec((placement[0], placement[1] - centre, placement[2]))
    return body


def fuse_chain(body_half_height):
    nodes = []
    for name, position, orientation, offset, stretch, size, shading in FUSE_SPECS:
        if position is None:
            position = (FUSE_XZ[0], body_half_height + FUSE_RISE, FUSE_XZ[1])
        nodes.append(box_node(name, position, orientation, size, stretch, FUSE_FACES[name],
                              shading=shading, offset=offset))
    nodes[0]["children"].append(nodes[1])
    nodes[1]["children"].append(nodes[2])
    return nodes[0]


# =========================================================================================
# Vanilla inputs and node frames
# =========================================================================================

def load_vanilla(seed_dir):
    """The vendored vanilla inputs: {Common/-relative path: model dict, or RGBA uint8 array}."""
    out = {}
    for rel in VANILLA_FILES:
        path = vanilla_files.folder(seed_dir) / rel
        key = rel.removeprefix("Common/")
        if key.endswith((".blockymodel", ".json", ".particlesystem", ".particlespawner")):
            out[key] = json.loads(path.read_text(encoding="utf-8"))
        else:
            with Image.open(path) as image:
                out[key] = np.array(image.convert("RGBA"))
    return out


def vanilla_root(model):
    """A copy of a vanilla model's single root node, ids dropped (finish_model renumbers)."""
    if len(model["nodes"]) != 1:
        raise ValueError(f"expected one root node, found {len(model['nodes'])}")
    root = copy.deepcopy(model["nodes"][0])
    for node in walk([root]):
        node.pop("id", None)
    return root


def find_node(root, name):
    return next(n for n in walk([root]) if n["name"] == name)


def q_mul(a, b):
    """Quaternion product a * b, each (x, y, z, w)."""
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz)


def q_rot(q, v):
    """Turns vector v by the unit quaternion q (x, y, z, w)."""
    x, y, z, w = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return (v[0] + w * tx + (y * tz - z * ty),
            v[1] + w * ty + (z * tx - x * tz),
            v[2] + w * tz + (x * ty - y * tx))


def q_axis(axis, degrees):
    """A unit quaternion (x, y, z, w) turning `degrees` about the 'x', 'y' or 'z' axis."""
    half = math.radians(degrees) / 2
    s, c = math.sin(half), math.cos(half)
    return {"x": (s, 0.0, 0.0, c), "y": (0.0, s, 0.0, c), "z": (0.0, 0.0, s, c)}[axis]


def node_frames(root):
    """{id(node): (centre, orientation)} in model px for every node under `root`.

    The centre is where a node's shape sits and where its children hang: position plus
    orientation * offset, in the parent's frame (BlockyModelBoundsParser)."""
    frames = {}

    def visit(node, parent_centre, parent_ori):
        ori = tuple(float(node["orientation"][a]) for a in "xyzw")
        norm = math.sqrt(sum(c * c for c in ori))
        ori = tuple(c / norm for c in ori)
        pos = tuple(float(node["position"][a]) for a in "xyz")
        off = tuple(float((node.get("shape") or {}).get("offset", {}).get(a, 0)) for a in "xyz")
        local = tuple(p + o for p, o in zip(pos, q_rot(ori, off)))
        centre = tuple(c + l for c, l in zip(parent_centre, q_rot(parent_ori, local)))
        world_ori = q_mul(parent_ori, ori)
        frames[id(node)] = (centre, world_ori)
        for child in node.get("children", []):
            visit(child, centre, world_ori)

    visit(root, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0))
    return frames


def hang(child, parent, frames, world_centre):
    """Hangs `child` from `parent` so that the child's shape is centred at `world_centre`."""
    centre, ori = frames[id(parent)]
    inverse = (-ori[0], -ori[1], -ori[2], ori[3])
    local = q_rot(inverse, tuple(w - c for w, c in zip(world_centre, centre)))
    child_ori = tuple(child["orientation"][a] for a in "xyzw")
    off = tuple(child["shape"]["offset"][a] for a in "xyz")
    child["position"] = vec(tuple(l - o for l, o in zip(local, q_rot(child_ori, off))))
    parent.setdefault("children", []).append(child)


def rename_subtree(node, name):
    """Names a seed body `name` and each of its children `<name>_<child>` (Glow, Stem, Stem2)."""
    node["name"] = name
    for child in node.get("children", []):
        child["name"] = f"{name}_{child['name']}"


def shift_uv(node, dx, dy):
    """Moves every face of a subtree by (dx, dy) on its texture: the seed's place on an atlas."""
    for n in walk([node]):
        for entry in (n.get("shape") or {}).get("textureLayout", {}).values():
            entry["offset"] = {"x": entry["offset"]["x"] + dx, "y": entry["offset"]["y"] + dy}


def quad_node(name, position, orientation, size, rect, shading="fullbright"):
    """A two-sided quad facing +Z, its one face at `rect` (the seed's Glow shape)."""
    return {
        "name": name,
        "position": vec(position),
        "orientation": quat(orientation),
        "shape": {
            "type": "quad",
            "offset": vec((0, 0, 0)),
            "stretch": vec((1, 1, 1)),
            "settings": {"isPiece": False, "size": {"x": size[0], "y": size[1]}, "normal": "+Z"},
            "textureLayout": {"front": layout(rect)},
            "unwrapMode": "custom",
            "visible": True,
            "doubleSided": True,
            "shadingMode": shading,
        },
        "children": [],
    }


# =========================================================================================
# Models
# =========================================================================================

def bomb_model(seed_base, center):
    root, origin_item = bomb_chain()
    drop = BOMB_CENTER_DROP if center else 0.0
    body = scaled_body(seed_base, K_BOMB, (0, drop, 0))
    body["children"].append(fuse_chain(SEED_BODY[1] / 2 * K_BOMB))
    origin_item["children"].append(body)
    return finish_model(root)


def helm_model(seed_base):
    root = helm_root()
    body = scaled_body(seed_base, K_HELM, (0, HELM_CENTRE_Y, 0))
    # A worn helm has no stem: only the carved face's glow quad stays.
    body["children"] = [c for c in body["children"] if not c["name"].startswith("Stem")]
    root["children"].append(body)
    return finish_model(root)


def shield_model(seed_base):
    root, origin_item = shield_chain()
    handle = box_node("Handle", SHIELD_HANDLE_POSITION, SHIELD_HANDLE_ORIENTATION,
                      SHIELD_HANDLE_SIZE, SHIELD_HANDLE_STRETCH,
                      {f: HANDLE for f in ("front", "back", "left", "right", "top", "bottom")})
    k = K_PLATE
    thick, _, _ = SHIELD_PLATE_SIZE
    plate = box_node("Plate", SHIELD_PLATE_POSITION, SHIELD_PLATE_ORIENTATION, SHIELD_PLATE_SIZE,
                     (k, k, k), {
                         "right": FRONT[:2],             # outer: the carved face
                         "left": SIDE[:2],               # inner: plain rind
                         "front": SIDE[:2], "back": SIDE[:2],
                         "top": TOP[:2], "bottom": TOP[:2],
                     })
    # The seed's glow quad sits 0.2 px inside the carved face and 4 px below its centre;
    # turned to face +X it does the same behind the plate's outer face.
    seed_glow = next(n for n in walk([seed_base]) if n["name"] == "Glow")
    glow = copy.deepcopy(seed_glow)
    glow["position"] = vec(((thick / 2 - 0.2) * k, -4 * k, 0))
    glow["orientation"] = quat((0, 0, 0, 1))
    glow["shape"]["offset"] = vec((0, 0, 0))
    glow["shape"]["stretch"] = vec((k, k, k))
    glow["shape"]["settings"] = {"isPiece": False, "size": dict(seed_glow["shape"]["settings"]["size"]),
                                 "normal": "+X"}
    plate["children"].append(glow)
    handle["children"].append(plate)
    origin_item["children"].append(handle)
    return finish_model(root)


def lantern_model(seed_base):
    root = prop_root()
    root["children"].append(scaled_body(seed_base, 1.0, (0, SEED_BODY[1] / 2, 0)))
    return finish_model(root)


def uncarved_body(seed_base, k, placement):
    """The seed pumpkin uncarved: the carved front takes the plain rind, and the glow goes."""
    body = scaled_body(seed_base, k, placement)
    body["children"] = [c for c in body["children"] if c["name"] != "Glow"]
    body["shape"]["textureLayout"]["front"] = layout(SIDE)
    return body


def pumpkin_model(seed_base):
    """The Hallowed Pumpkin: the uncarved seed at full size on vanilla Pumpkin.blockymodel's
    root, standing on the ground (the item ships this model, since Update 7 redraws the
    vanilla pumpkin's UV layout)."""
    root = none_node("R-Attachment", (0, 0, 0), (0, 0, 0, 1), True)
    root["children"].append(uncarved_body(seed_base, 1.0, (0, SEED_BODY[1] / 2, 0)))
    return finish_model(root)


def crystal_faces(side, top):
    return {f: side for f in ("front", "back", "right", "left")} | {"top": top, "bottom": top}


def crystal_node(name, root_at, size, pitch_roll, side, top):
    """An amethyst shard, rooted at `root_at` and growing up its own Y, tilted by pitch
    (about X) then roll (about Z)."""
    pitch, roll = pitch_roll
    orientation = q_mul(q_axis("x", pitch), q_axis("z", roll))
    return box_node(name, root_at, orientation, size, (1, 1, 1), crystal_faces(side, top),
                    shading="fullbright", offset=(0, size[1] / 2, 0))


def geode_model():
    """The Cursed Geode: a stone with two lumps, a crack in its front face lit from inside by
    a glow quad 0.2 px behind it (the seed's carved-face trick), and amethyst on top."""
    root = none_node("R-Attachment", (0, 0, 0), (0, 0, 0, 1), True)
    w, h, d = GEODE_SHELL
    faces = {f: GEODE_SIDE for f in ("back", "right", "left")}
    faces |= {"front": GEODE_FRONT, "top": GEODE_TOP, "bottom": GEODE_TOP}
    shell = box_node("Shell", (0, 0, 0), (0, 0, 0, 1), GEODE_SHELL, (1, 1, 1), faces,
                     offset=(0, h / 2, 0))
    for name, centre, size, yaw in GEODE_LUMPS:
        lump = {f: GEODE_SIDE for f in ("front", "back", "right", "left")}
        lump |= {"top": GEODE_TOP, "bottom": GEODE_TOP}
        shell["children"].append(box_node(name, centre, q_axis("y", yaw), size, (1, 1, 1), lump))
    shell["children"].append(quad_node("Glow", (0, 0, d / 2 - 0.2), (0, 0, 0, 1),
                                       GEODE_GLOW[2:], GEODE_GLOW))
    for name, root_at, size, pitch_roll in GEODE_CRYSTALS:
        shell["children"].append(crystal_node(name, root_at, size, pitch_roll,
                                              GEODE_CRYSTAL_SIDE, GEODE_CRYSTAL_TOP))
    root["children"].append(shell)
    return finish_model(root)


def bench_model(workbench, seed_base):
    """The Carving Bench: the vanilla Workbench with every node kept, so its own crafting and
    placing animations still play on it, plus a lit jack-o'-lantern, a knife and two carved-out
    pieces on the tabletop and two pumpkins on the shelf. The props hang from the node they
    rest on, so they ride the tabletop's shake while it works."""
    root = vanilla_root(workbench)
    frames = node_frames(root)
    tabletop, shelf = find_node(root, "Tabletop"), find_node(root, "Base2")
    sx, sy = BENCH_SEED_AT
    lantern = scaled_body(seed_base, K_BENCH_LANTERN, (0, 0, 0))
    rename_subtree(lantern, "Carving_Lantern")
    shift_uv(lantern, sx, sy)
    x, z = BENCH_LANTERN_AT
    hang(lantern, tabletop, frames, (x, TABLETOP_Y + SEED_BODY[1] / 2 * K_BENCH_LANTERN, z))
    for i, (x, z) in enumerate(BENCH_PUMPKINS_AT, start=1):
        pumpkin = uncarved_body(seed_base, K_BENCH_PUMPKIN, (0, 0, 0))
        rename_subtree(pumpkin, f"Shelf_Pumpkin{i}")
        shift_uv(pumpkin, sx, sy)
        hang(pumpkin, shelf, frames, (x, SHELF_Y + SEED_BODY[1] / 2 * K_BENCH_PUMPKIN, z))
    every = ("front", "back", "left", "right", "top", "bottom")
    knife = box_node("Carving_Knife", (0, 0, 0), q_axis("y", BENCH_KNIFE_YAW), (2, 2, 5), (1, 1, 1),
                     {f: (HANDLE[0] + sx, HANDLE[1] + sy) for f in every})
    knife["children"].append(box_node("Carving_Knife_Blade", (0, -0.5, 6.5), (0, 0, 0, 1),
                                      (2, 1, 8), (1, 1, 1), {f: BLADE for f in every}))
    x, z = BENCH_KNIFE_AT
    hang(knife, tabletop, frames, (x, TABLETOP_Y + 1, z))
    for i, (x, z) in enumerate(BENCH_BITS_AT, start=1):
        bit = box_node(f"Carving_Bit{i}", (0, 0, 0), q_axis("y", 30 * i), (2, 2, 2), (1, 1, 1),
                       {f: BENCH_BITS for f in every})
        hang(bit, tabletop, frames, (x, TABLETOP_Y + 1, z))
    return finish_model(root)


def lost_soul_model(spirit):
    """The Lost Soul: the Spirit_Ember rig whole (its animations are Spirit_Root's set), with
    the horns' shapes hidden, so it reads as a round, pale soul rather than an ember demon."""
    root = vanilla_root(spirit)
    for node in walk([root]):
        if node["name"].startswith(LOST_SOUL_HIDDEN_PREFIXES):
            node["shape"]["visible"] = False
    return finish_model(root)


def geode_wraith_model(wraith):
    """The Geode Wraith: the Wraith rig whole (its animations are the Player set) with lit
    amethyst growing out of its back and shoulders."""
    root = vanilla_root(wraith)
    for name, parent_name, root_at, size, pitch_roll in WRAITH_CRYSTALS:
        crystal = crystal_node(name, root_at, size, pitch_roll,
                               WRAITH_CRYSTAL_SIDE, WRAITH_CRYSTAL_TOP)
        find_node(root, parent_name).setdefault("children", []).append(crystal)
    return finish_model(root)


def horseman_model(skeleton):
    """The Headless Horseman on foot: the Skeleton rig whole (its animations are the Player
    set) with the skull's shapes hidden."""
    root = vanilla_root(skeleton)
    for node in walk([root]):
        if node["name"] in HORSEMAN_HIDDEN:
            node["shape"]["visible"] = False
    return finish_model(root)


def horseman_rider(skeleton):
    """The rider's root (RIDER_ROOT) holding the Skeleton's body from the Pelvis up,
    skull removed, renamed and seated astride, before node ids are given."""
    pelvis = copy.deepcopy(find_node(vanilla_root(skeleton), "Pelvis"))
    neck = find_node(pelvis, "Neck")
    neck["children"] = [c for c in neck.get("children", []) if c["name"] != "Head"]
    for name, turns in RIDER_POSE:
        node = find_node(pelvis, name)
        ori = tuple(float(node["orientation"][a]) for a in "xyzw")
        for axis, degrees in turns:
            ori = q_mul(ori, q_axis(axis, degrees))
        node["orientation"] = quat(ori)
    for node in walk([pelvis]):
        node["name"] = RIDER_PREFIX + node["name"]
    pelvis["position"] = vec(RIDER_SEAT)
    root = none_node(RIDER_ROOT, (0, 0, 0), (0, 0, 0, 1), True)
    root["children"].append(pelvis)
    return root


def horseman_rider_model(skeleton):
    """The rider the mounted Horseman's Model JSON attaches to vanilla's skeletal horse: he
    rides with the horse's every move, his own limbs held in one seated pose."""
    return finish_model(horseman_rider(skeleton))


def lantern_body(seed_base):
    """The jack-o'-lantern a hand carries, hanging upright from its stem."""
    return scaled_body(seed_base, K_HORSEMAN_LANTERN, (0, 0, 0))


def horseman_rider_lantern_model(skeleton, seed_base):
    """The lantern the rider holds out, on its own root (RIDER_ROOT) because it wears the
    Jack Lantern's texture: placed under his posed right hand."""
    rider = horseman_rider(skeleton)
    frames = node_frames(rider)
    hand, _ = frames[id(find_node(rider, RIDER_PREFIX + "R-Hand"))]
    root = none_node(RIDER_ROOT, (0, 0, 0), (0, 0, 0, 1), True)
    drop = HORSEMAN_LANTERN_HANG + SEED_BODY[1] / 2 * K_HORSEMAN_LANTERN
    hang(lantern_body(seed_base), root, node_frames(root), (hand[0], hand[1] - drop, hand[2]))
    return finish_model(root)


def horseman_lantern_model(seed_base):
    """The lantern the Horseman carries on foot, from his left hand's L-Attachment, whose frame
    is turned 90 degrees about X from the hand's: the hand's down is its +Z, so the lantern
    turns -90 degrees about X to stand upright below the hand."""
    root = none_node("L-Attachment", (0, 0, 0), (0, 0, 0, 1), True)
    body = lantern_body(seed_base)
    drop = HORSEMAN_LANTERN_HANG + SEED_BODY[1] / 2 * K_HORSEMAN_LANTERN
    body["orientation"] = quat(q_axis("x", -90))
    hang(body, root, node_frames(root), (0, 0, drop))
    return finish_model(root)


def horseman_head_helm_model(seed_base):
    """The Jack Helm as the Horseman's Head wears it on vanilla's floating skull."""
    model = helm_model(seed_base)
    root = model["nodes"][0]
    offset = root["shape"]["offset"]
    root["shape"]["offset"] = vec(tuple(offset[a] + d for a, d in zip("xyz", HEAD_HELM_SHIFT)))
    return model


def is_piece(node):
    return bool(((node.get("shape") or {}).get("settings") or {}).get("isPiece"))


def graft(attachment, base_root, base_name, prefix, keep=None):
    """An attachment worn on a rig ahead of time, the way the client wears it: a model whose root
    stands for `base_root` (and shares its frame).

    The client binds each piece node (settings.isPiece), at any depth, to the base node of the same
    name and hangs the piece's children from that base node's centre (position plus turned offset)
    in the base node's turn; the piece's own position, offset and turn are dropped. Only that way
    does vanilla's iron helm hold its crest above the head, and the armour's pauldrons sit on the
    shoulders and its boots on the feet. A piece the base lacks stays an ordinary node where it is,
    as every held weapon's Origin_Projectile does. Here each bound piece becomes a plain holder node
    at its base node's centre and turn, straight under the root, named `prefix` plus the piece's
    name (numbered when a name repeats), holding copies of the piece's children; nothing copied stays
    a piece, so none of it binds to the model the result is worn on. `base_name` maps a piece's name
    to its base node's; `keep`, when given, keeps only the bound pieces whose name it accepts."""
    frames = node_frames(base_root)
    base = {n["name"]: n for n in walk([base_root])}
    root = none_node(base_root["name"], (0, 0, 0), (0, 0, 0, 1), True)
    seen = {}

    def visit(node, holder):
        target = base.get(base_name(node["name"])) if is_piece(node) else None
        if target is not None:
            holder = None
            if keep is None or keep(node["name"]):
                name = prefix + node["name"]
                seen[name] = seen.get(name, 0) + 1
                if seen[name] > 1:
                    name += str(seen[name])
                centre, ori = frames[id(target)]
                holder = none_node(name, centre, ori, False)
                root["children"].append(holder)
        elif holder is not None:
            kept = {k: copy.deepcopy(v) for k, v in node.items() if k not in ("id", "children")}
            settings = (kept.get("shape") or {}).get("settings")
            if settings is not None and "isPiece" in settings:
                settings["isPiece"] = False
            kept["children"] = []
            holder["children"].append(kept)
            holder = kept
        elif keep is None:
            raise ValueError(f"{node['name']}: not a piece the rig has, and under no piece that is")
        for child in node.get("children", []):
            visit(child, holder)

    for node in attachment["nodes"]:
        visit(node, None)
    return finish_model(root)


def rider_armor_model(skeleton, armor, prefix):
    """A piece of the Horseman's armour as the rider wears it: worn on the seated rider, whose
    nodes carry RIDER_PREFIX, under the same RIDER_ROOT as the rider himself."""
    return graft(armor, horseman_rider(skeleton), lambda name: RIDER_PREFIX + name, prefix)


def player_chest_model(collar_chest):
    """The Breastplates' chest: the collar chest with PLAYER_CHEST_CUT's subtrees cut whole. Every
    other node stays as the artist made it, renumbered depth first across its roots."""
    model = copy.deepcopy(collar_chest)
    cut = set()

    def keep(nodes):
        kept = []
        for node in nodes:
            if node["name"] in PLAYER_CHEST_CUT:
                cut.add(node["name"])
                continue
            if "children" in node:
                node["children"] = keep(node["children"])
            kept.append(node)
        return kept

    model["nodes"] = keep(model["nodes"])
    missing = sorted(set(PLAYER_CHEST_CUT) - cut)
    if missing:
        raise ValueError(f"the collar chest has no {', '.join(missing)} to cut")
    for number, node in enumerate(walk(model["nodes"]), 1):
        node["id"] = str(number)
    return model


def armor_icon_model(player, armor_name, armor):
    """A piece of the Horseman's armour worn on vanilla's player rig, for its icon: the pieces
    ARMOR_ICON_PIECES names for it (one glove, one leg), or all of it."""
    side = ARMOR_ICON_PIECES.get(armor_name)
    keep = (lambda name: name.startswith(side)) if side else None
    return graft(armor, vanilla_root(player), lambda name: name, "", keep)


def scale_tree(root, k):
    """Uniformly scales a subtree by k about its parent's origin: every position, offset and
    stretch is multiplied by k, so every `settings.size` stays the integer it was."""
    for node in walk([root]):
        node["position"] = vec([float(node["position"][a]) * k for a in "xyz"])
        shape = node.get("shape")
        if not shape:
            continue
        shape["offset"] = vec([float(shape.get("offset", {}).get(a, 0)) * k for a in "xyz"])
        if shape.get("type") in ("box", "quad"):
            shape["stretch"] = vec([float(shape.get("stretch", {}).get(a, 1)) * k for a in "xyz"])


def extent(nodes):
    """(min, max) corners in model px of every visible face under `nodes`."""
    corners = np.array([c for face in collect_faces({"nodes": nodes}) for c in face[0]])
    return corners.min(axis=0), corners.max(axis=0)


def steed_rig(horse, barding, tail):
    """The Horseman's black horse as one model on the trophy's atlas: the vanilla horse rig whole,
    his barding and rotted tail worn on it the way the client wears them (graft), their faces moved
    to their part of the atlas. Nothing in it stays a piece, since a block binds to no rig."""
    horse_root = vanilla_root(horse)
    if any(float(horse_root["position"][a]) for a in "xyz") or float(horse_root["orientation"]["w"]) != 1:
        raise ValueError("the horse rig's root is expected at the origin, unturned")
    holders = []
    for attachment, prefix, (dx, dy) in ((barding, "Barding-", TROPHY_BARDING_AT),
                                         (tail, "Tail-", TROPHY_TAIL_AT)):
        worn_root = graft(attachment, copy.deepcopy(horse_root), lambda name: name, prefix)["nodes"][0]
        for holder in worn_root.get("children", []):
            shift_uv(holder, dx, dy)
            holders.append(holder)
    horse_root.setdefault("children", []).extend(holders)
    for node in walk([horse_root]):
        node.pop("id", None)
        settings = (node.get("shape") or {}).get("settings")
        if settings is not None and settings.get("isPiece"):
            settings["isPiece"] = False
    return horse_root


def steed_trophy_model(horse, barding, tail):
    """The Horseman's Steed Trophy: his black horse (steed_rig) shrunk by K_TROPHY and stood on a
    plinth whose size follows the horse's, at the block's centre. Returns the model and the
    plinth's (width, height, depth) in px, which the atlas paints the plinth's top to."""
    horse_root = steed_rig(horse, barding, tail)
    scale_tree(horse_root, K_TROPHY)
    return on_plinth(horse_root, "Steed_Trophy", TROPHY_PLINTH_TOP_AT, TROPHY_PLINTH_SIDE_AT)


def on_plinth(rig_root, name, top, side):
    """A figure block: an already shrunk rig stood on a plinth whose size follows the rig's, at the
    block's centre, under a root named `name`; the plinth's top and bottom take the atlas at `top`, its
    sides the strip at `side`. Returns the model and the plinth's (width, height, depth) in px."""
    lo, hi = extent([rig_root])
    width = int(math.ceil(hi[0] - lo[0])) + TROPHY_PLINTH_MARGIN
    depth = int(math.ceil(hi[2] - lo[2])) + TROPHY_PLINTH_MARGIN
    width, depth = width + width % 2, depth + depth % 2
    plinth = (width, TROPHY_PLINTH_HEIGHT, depth)
    if width > 32 or depth > 32:
        raise ValueError(f"{name}: the plinth {plinth} outgrows its 32x32 paint; shrink the figure")
    rig_root["position"] = vec((-(lo[0] + hi[0]) / 2, TROPHY_PLINTH_HEIGHT - lo[1], -(lo[2] + hi[2]) / 2))
    faces = {"top": top, "bottom": top, "front": side, "back": side, "left": side, "right": side}
    root = none_node(name, (0, 0, 0), (0, 0, 0, 1), False)
    root["children"].append(box_node("Plinth", (0, TROPHY_PLINTH_HEIGHT / 2, 0), (0, 0, 0, 1),
                                     plinth, (1, 1, 1), faces))
    root["children"].append(rig_root)
    return finish_model(root), plinth


# --- Christmas: the sleigh, its rider, and the keepsake blocks -------------------------------

def sleigh_flying_model(sleigh):
    """The flying sleigh: the seed sleigh without SLEIGH_FLYING_CUT's subtrees and the seat's present,
    every other node as it came, renumbered depth first."""
    model = copy.deepcopy(sleigh)
    cut = set()

    def keep(nodes):
        kept = []
        for node in nodes:
            if node["name"] in SLEIGH_FLYING_CUT or node["id"] == SLEIGH_SEAT_PRESENT:
                cut.add(node["name"] if node["name"] in SLEIGH_FLYING_CUT else node["id"])
                continue
            if "children" in node:
                node["children"] = keep(node["children"])
            kept.append(node)
        return kept

    model["nodes"] = keep(model["nodes"])
    missing = sorted((set(SLEIGH_FLYING_CUT) | {SLEIGH_SEAT_PRESENT}) - cut)
    if missing:
        raise ValueError(f"the sleigh has no {', '.join(missing)} to cut")
    for number, node in enumerate(walk(model["nodes"]), 1):
        node["id"] = str(number)
    return model


def chief_rider(trork):
    """The Thief Chief seated, before he is scaled: the vanilla Trork rig under a piece root named
    Origin, CHIEF_CUT's subtrees cut, posed (CHIEF_POSE), every other node renamed with RIDER_PREFIX,
    and his Pelvis placed so that once shrunk by K_CHIEF_RIDER his lowest point rests on CHIEF_SEAT."""
    trork_root = vanilla_root(trork)
    if trork_root["name"] != "Origin" or any(float(trork_root["position"][a]) for a in "xyz"):
        raise ValueError("the Trork rig's root is expected to be Origin, at the origin")
    for name in CHIEF_CUT:
        parent = next(n for n in walk([trork_root]) if any(c["name"] == name for c in n.get("children", [])))
        parent["children"] = [c for c in parent["children"] if c["name"] != name]
    for name, turns in CHIEF_POSE:
        node = find_node(trork_root, name)
        ori = tuple(float(node["orientation"][a]) for a in "xyzw")
        for axis, degrees in turns:
            ori = q_mul(ori, q_axis(axis, degrees))
        node["orientation"] = quat(ori)
    root = none_node("Origin", (0, 0, 0), (0, 0, 0, 1), True)
    root["children"] = trork_root.get("children", [])
    for node in walk(root["children"]):
        node["name"] = RIDER_PREFIX + node["name"]
    pelvis = find_node(root, RIDER_PREFIX + "Pelvis")
    k = K_CHIEF_RIDER
    seat = tuple(c / k for c in CHIEF_SEAT)
    pelvis["position"] = vec(seat)
    lo, _ = extent([root])
    pelvis["position"] = vec((seat[0], 2 * seat[1] - lo[1], seat[2]))
    return root


def chief_rider_model(trork):
    """The Thief Chief as the flying sleigh's Model JSON wears him, shrunk to the sleigh's scale."""
    rider = chief_rider(trork)
    scale_tree(rider, K_CHIEF_RIDER)
    return finish_model(rider)


def chief_rider_piece_model(trork, piece, prefix):
    """A piece the seated Thief Chief wears (graft), shrunk with him."""
    model = graft(piece, chief_rider(trork), lambda name: RIDER_PREFIX + name, prefix)
    scale_tree(model["nodes"][0], K_CHIEF_RIDER)
    return model


def toy_sleigh_model(sleigh):
    """The Toy Sleigh: the whole sleigh, gun stowed and lights on, shrunk by K_TOY_SLEIGH and centred on
    the block (the sleigh's own origin sits nearer its front than its back)."""
    root = copy.deepcopy(sleigh["nodes"][0])
    for node in walk([root]):
        node.pop("id", None)
    scale_tree(root, K_TOY_SLEIGH)
    lo, hi = extent([root])
    root["position"] = vec((-(lo[0] + hi[0]) / 2, 0, -(lo[2] + hi[2]) / 2))
    return finish_model(root)


def reindeer_figure_model(deer):
    """The Iron Reindeer Figure: the artist's reindeer rig shrunk by K_FIGURE and stood on a plinth.
    Nothing in it stays a piece, since a block binds to no rig. Returns the model and the plinth."""
    rig = vanilla_root(deer)
    if any(float(rig["position"][a]) for a in "xyz") or float(rig["orientation"]["w"]) != 1:
        raise ValueError("the reindeer rig's root is expected at the origin, unturned")
    for node in walk([rig]):
        settings = (node.get("shape") or {}).get("settings")
        if settings is not None and settings.get("isPiece"):
            settings["isPiece"] = False
    scale_tree(rig, K_FIGURE)
    return on_plinth(rig, "Iron_Reindeer_Figure", FIGURE_PLINTH_TOP_AT, FIGURE_PLINTH_SIDE_AT)


# =========================================================================================
# Textures
# =========================================================================================

def hex_rgb(value):
    value = value.lstrip("#")
    return np.array([int(value[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64) / 255.0


def rect_mask(rect, shape=(64, 64)):
    mask = np.zeros(shape, dtype=bool)
    x, y, w, h = rect
    mask[y:y + h, x:x + w] = True
    return mask


def luminance(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def box_blur(values, radius):
    """Mean over a (2r+1)^2 window, edges clamped. Pure numpy, so it is bit-stable."""
    padded = np.pad(values, radius, mode="edge")
    size = 2 * radius + 1
    out = np.zeros_like(values)
    for dy in range(size):
        for dx in range(size):
            out += padded[dy:dy + values.shape[0], dx:dx + values.shape[1]]
    return out / (size * size)


def dilate(mask, radius):
    """Grows a boolean mask by `radius` pixels (square neighbourhood)."""
    padded = np.pad(mask, radius)
    out = np.zeros_like(mask)
    size = 2 * radius + 1
    for dy in range(size):
        for dx in range(size):
            out |= padded[dy:dy + mask.shape[0], dx:dx + mask.shape[1]]
    return out


def ramp(t, stops):
    """Piecewise-linear colour ramp; stops are (position, '#rrggbb')."""
    t = np.clip(t, 0.0, 1.0)
    out = np.zeros(t.shape + (3,))
    positions = [p for p, _ in stops]
    colours = [hex_rgb(c) for _, c in stops]
    for channel in range(3):
        out[..., channel] = np.interp(t, positions, [c[channel] for c in colours])
    return out


class Paint:
    """A float RGBA copy of the seed texture with its region masks."""

    def __init__(self, seed_texture):
        self.rgba = seed_texture.astype(np.float64) / 255.0
        opaque = self.rgba[..., 3] > 0
        self.rind = opaque & (rect_mask(FRONT) | rect_mask(SIDE) | rect_mask(TOP))
        self.glow = rect_mask(GLOW) & opaque
        self.stem = rect_mask(STEM) & opaque
        rgb = self.rgba[..., :3]
        self.lum = luminance(rgb)
        self.rind_ref = float(self.lum[self.rind].mean())
        # Grooves: rind pixels darker than their neighbourhood (the ribs and carve rims).
        filled = np.where(self.rind, self.lum, self.rind_ref)
        self.groove = np.clip((box_blur(filled, 2) - self.lum) / 0.10, 0.0, 1.0) * self.rind
        # The carved cut-outs, and the rind right around them.
        holes = rect_mask(FRONT) & ~opaque
        self.rim = dilate(holes, 1) & self.rind
        self.near_hole = dilate(holes, 2) & self.rind

    def set(self, mask, rgb):
        self.rgba[..., :3] = np.where(mask[..., None], np.clip(rgb, 0.0, 1.0), self.rgba[..., :3])

    def tint_rind(self, colour, strength, gain=1.0):
        rgb = self.rgba[..., :3]
        shaded = hex_rgb(colour)[None, None, :] * (self.lum / self.rind_ref * gain)[..., None]
        self.set(self.rind, rgb * (1 - strength) + shaded * strength)

    def glow_ramp(self, stops):
        lum = self.lum
        lo, hi = float(lum[self.glow].min()), float(lum[self.glow].max())
        self.set(self.glow, ramp((lum - lo) / max(hi - lo, 1e-6), stops))

    def fill(self, rect, rgb_rows):
        """Paints `rect` row by row: rgb_rows[y][x] are '#rrggbb' strings."""
        x, y, w, h = rect
        for dy in range(h):
            for dx in range(w):
                self.rgba[y + dy, x + dx, :3] = hex_rgb(rgb_rows[dy][dx])
                self.rgba[y + dy, x + dx, 3] = 1.0

    def png(self):
        data = np.clip(np.rint(self.rgba * 255.0), 0, 255).astype(np.uint8)
        return png_bytes(Image.fromarray(data))


def paint_fuse(p):
    cord = ["#4a3322", "#6b4a2e", "#33231a"]
    p.fill(FUSE_CORD, [[cord[(x + y) % 3] for x in range(3)] for y in range(8)])
    p.fill(FUSE_CORD_END, [["#3a281b"] * 3 for _ in range(3)])
    burn = ["#ffd36b", "#ff9a2e", "#d2581c", "#7a3a1e", "#4a3322"]
    p.fill(FUSE_BURN, [[burn[y]] * 3 for y in range(5)])
    p.fill(FUSE_BURN_END, [["#ff9a2e"] * 3 for _ in range(3)])
    p.fill(FUSE_TIP, [["#fff4b8"] * 3])
    p.fill(FUSE_TIP_END, [["#ffd36b", "#ffe98f", "#ffd36b"],
                          ["#ffe98f", "#fffbe6", "#ffe98f"],
                          ["#ffd36b", "#ffe98f", "#ffd36b"]])


def paint_handle(p):
    grain = ["#5e3d22", "#6e4828", "#7a5230", "#6e4828", "#5e3d22", "#4e321c", "#43291a"]
    rows = []
    for y in range(HANDLE[3]):
        row = [grain[y]] * HANDLE[2]
        for x in range(HANDLE[2]):
            if (x * 7 + y * 3) % 11 == 0:
                row[x] = "#4a2f1a"
        rows.append(row)
    p.fill(HANDLE, rows)


def wear_mark(p):
    """Marks the helm as worn gear: a hollowed neck rim, a leather chin band and cheek straps.

    The band and rim run along the bottom of the carved face and of the rind region; that
    region is the back, right and (mirrored) left face, so the band goes right round the helm.
    The strap is centred on the rind region, so it sits mid-cheek on both sides and down the
    nape at the back, and meets the band. The face's cut-outs and the glow are untouched.
    """
    leather_top, leather, leather_edge = hex_rgb("#7a4b2a"), hex_rgb("#55311a"), hex_rgb("#341c0e")
    for x, y, w, _ in (FRONT, SIDE):
        cols = slice(x, x + w)
        p.rgba[y + HELM_BAND_ROWS[0], cols, :3] = leather_top
        p.rgba[y + HELM_BAND_ROWS[1], cols, :3] = leather
        p.rgba[y + HELM_RIM_ROWS[0], cols, :3] = p.rgba[y + HELM_RIM_ROWS[0], cols, :3] * 0.4
        p.rgba[y + HELM_RIM_ROWS[1], cols, :3] = hex_rgb("#1a0d06")
    sx, sy, sw, sh = HELM_STRAP
    top = SIDE[1] + sy
    p.rgba[top:top + sh, sx:sx + sw, :3] = leather
    p.rgba[top:top + sh, sx + 1, :3] = leather_top
    p.rgba[top:top + sh, sx, :3] = leather_edge
    p.rgba[top:top + sh, sx + sw - 1, :3] = leather_edge
    bx, by, bw, bh = HELM_BUCKLE
    top = SIDE[1] + by
    p.rgba[top:top + bh, bx:bx + bw, :3] = hex_rgb("#b8862f")
    p.rgba[top, bx:bx + bw, :3] = hex_rgb("#e8c063")
    p.rgba[top + bh - 1, bx:bx + bw, :3] = hex_rgb("#7a5518")
    p.rgba[top + 1:top + bh - 1, bx + 2:bx + bw - 2, :3] = leather_edge


def char(p):
    """Charred rind: charcoal with ember cracks along the ribs, and a black rim round the cut-outs."""
    charcoal = hex_rgb("#2b1d17")[None, None, :] * (0.55 + 0.75 * p.lum / p.rind_ref)[..., None]
    crack = np.clip((p.groove - 0.35) / 0.65, 0, 1) * ~p.near_hole
    ember = ramp(crack, [(0.0, "#5a2412"), (0.5, "#c8400e"), (1.0, "#ff8a24")])
    t = np.clip(crack * 1.3, 0, 1)[..., None]
    p.set(p.rind, charcoal * (1 - t) + ember * t)
    p.set(p.rim, hex_rgb("#120b08")[None, None, :] * np.ones_like(p.lum)[..., None])
    p.set(p.stem, hex_rgb("#1b1411")[None, None, :] * (0.6 + 0.8 * p.lum[..., None]))
    p.glow_ramp([(0.0, "#c42a00"), (0.45, "#ff7a12"), (0.8, "#ffd23f"), (1.0, "#fff7d6")])


def hollow(p):
    """A pale ghost pumpkin with a cold glow."""
    pale = hex_rgb("#e4e8ef")[None, None, :] * (0.35 + 0.65 * p.lum / p.rind_ref)[..., None]
    rib = hex_rgb("#6f7f9c")[None, None, :] * (0.7 + 0.3 * p.lum / p.rind_ref)[..., None]
    t = np.clip(p.groove * 1.1, 0, 1)[..., None]
    p.set(p.rind, pale * (1 - t) + rib * t)
    grey = luminance(p.rgba[..., :3])[..., None] * hex_rgb("#c8c2b8")[None, None, :] * 1.1
    p.set(p.stem, grey)
    p.glow_ramp([(0.0, "#1d4fa8"), (0.45, "#3fb6ff"), (0.8, "#a8ecff"), (1.0, "#f2ffff")])


def ecto(p):
    """The Ecto Lantern: a sickly rind and an ectoplasm glow, green running from each cut-out."""
    p.tint_rind("#7f7a36", 0.6, 0.95)
    p.glow_ramp([(0.0, "#0e5a2a"), (0.45, "#2fe07a"), (0.8, "#a4ffc8"), (1.0, "#f0fff6")])
    x0, y0, w, h = FRONT
    alpha = p.rgba[..., 3]
    for x in range(x0, x0 + w):
        for row in range(h - 1):
            if alpha[y0 + row, x] == 0 and alpha[y0 + row + 1, x] > 0:   # a cut-out's bottom edge
                for d in range(1, 2 + (x * 7 + row * 3) % 4):
                    y = y0 + row + d
                    if y >= y0 + h or alpha[y, x] == 0:
                        break
                    p.rgba[y, x, :3] = hex_rgb("#a4ffc8" if d == 1 else "#3fd98a")


def hallowed(p):
    """The Hallowed Pumpkin: a midnight-violet rind with gold light along the ribs."""
    violet = hex_rgb("#3d2456")[None, None, :] * (0.55 + 0.75 * p.lum / p.rind_ref)[..., None]
    gold = ramp(np.clip(p.groove * 1.4, 0, 1), [(0.0, "#5a3a2a"), (0.5, "#c8902a"), (1.0, "#ffe08a")])
    t = np.clip(p.groove * 1.3, 0, 1)[..., None]
    p.set(p.rind, violet * (1 - t) + gold * t)
    p.set(p.stem, hex_rgb("#2a1f17")[None, None, :] * (0.7 + 0.6 * p.lum[..., None]))


def textures(seed_texture):
    out = {}
    for tier, (colour, strength, gain) in TIERS.items():
        p = Paint(seed_texture)
        p.tint_rind(colour, strength, gain)
        paint_fuse(p)
        out[f"Lantern_Bomb/Lantern_Bomb_{tier}_Texture.png"] = p
    helm = Paint(seed_texture)
    wear_mark(helm)
    out["Jack_Helm/Jack_Helm_Texture.png"] = helm
    burning = Paint(seed_texture)
    char(burning)
    wear_mark(burning)
    out["Jack_Helm/Burning_Jack_Helm_Texture.png"] = burning
    shield = Paint(seed_texture)
    paint_handle(shield)
    out["Jack_Shield/Jack_Shield_Texture.png"] = shield
    flaming = Paint(seed_texture)
    char(flaming)
    paint_handle(flaming)
    out["Jack_Shield/Flaming_Jack_Shield_Texture.png"] = flaming
    out["Jack_Lantern/Jack_Lantern_Texture.png"] = Paint(seed_texture)
    pale = Paint(seed_texture)
    hollow(pale)
    out["Jack_Lantern/Hollow_Lantern_Texture.png"] = pale
    ecto_lantern = Paint(seed_texture)
    ecto(ecto_lantern)
    out["Jack_Lantern/Ecto_Lantern_Texture.png"] = ecto_lantern
    pumpkin = Paint(seed_texture)
    hallowed(pumpkin)
    out["Hallowed_Pumpkin/Hallowed_Pumpkin_Texture.png"] = pumpkin
    return out


def float_png(rgba):
    """PNG bytes of a float RGBA image (0..1), rounded the way Paint.png rounds."""
    data = np.clip(np.rint(rgba * 255.0), 0, 255).astype(np.uint8)
    return png_bytes(Image.fromarray(data))


def rgb_to_hsv(rgb):
    """Vectorised RGB (0..1) to HSV, hue in [0, 1)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    d = mx - mn
    safe = np.where(d > 1e-12, d, 1.0)
    hue = np.select([d <= 1e-12, mx == r, mx == g],
                    [np.zeros_like(mx), ((g - b) / safe) % 6.0, (b - r) / safe + 2.0],
                    (r - g) / safe + 4.0) / 6.0
    sat = np.where(mx > 1e-12, d / np.where(mx > 1e-12, mx, 1.0), 0.0)
    return np.stack([hue, sat, mx], axis=-1)


def hsv_to_rgb(hsv):
    h, s, v = hsv[..., 0] % 1.0, hsv[..., 1], hsv[..., 2]
    i = np.floor(h * 6.0).astype(int) % 6
    f = h * 6.0 - np.floor(h * 6.0)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    return np.stack([np.choose(i, [v, q, p, p, t, v]),
                     np.choose(i, [t, v, v, q, p, p]),
                     np.choose(i, [p, p, t, v, v, q])], axis=-1)


def hash01(x, y, salt):
    """Integer-hash noise in [0, 1): the same pixel and salt always give the same value."""
    x = np.asarray(x, dtype=np.uint64)
    y = np.asarray(y, dtype=np.uint64)
    mask = np.uint64(0xFFFFFFFF)
    v = (x * np.uint64(374761393) + y * np.uint64(668265263) + np.uint64(salt * 2246822519)) & mask
    v = ((v ^ (v >> np.uint64(13))) * np.uint64(1274126177)) & mask
    return ((v ^ (v >> np.uint64(16))) & np.uint64(0xFFFF)).astype(np.float64) / 65536.0


def paint_stone(rgba, rect, salt):
    """Cool, cursed stone: two octaves of hash noise through a grey-violet ramp, edges darker."""
    x, y, w, h = rect
    ys, xs = np.mgrid[y:y + h, x:x + w]
    n = 0.55 * hash01(xs // 2, ys // 2, salt) + 0.45 * hash01(xs, ys, salt + 1)
    colour = ramp(n, [(0.0, "#2b2530"), (0.55, "#4d4552"), (1.0, "#7a7080")])
    edge = (xs == x) | (xs == x + w - 1) | (ys == y) | (ys == y + h - 1)
    rgba[y:y + h, x:x + w, :3] = np.where(edge[..., None], colour * 0.75, colour)
    rgba[y:y + h, x:x + w, 3] = 1.0


def paint_crystal(rgba, side, top):
    """Amethyst: each side face light at the tip and dark at the root, one edge lit."""
    x, y, w, h = side
    for row in range(h):
        colour = ramp(np.array(1 - row / max(h - 1, 1)), [(0.0, "#4a1f7a"), (0.6, "#a86bff"), (1.0, "#f1ddff")])
        for col in range(w):
            shade = 0.8 if col == 0 else (1.1 if col == w - 1 else 1.0)
            rgba[y + row, x + col, :3] = np.clip(colour * shade, 0, 1)
    rgba[y:y + h, x:x + w, 3] = 1.0
    x, y, w, h = top
    rgba[y:y + h, x:x + w, :3] = hex_rgb("#e9d4ff")
    rgba[y + h // 2, x + w // 2, :3] = hex_rgb("#ffffff")
    rgba[y:y + h, x:x + w, 3] = 1.0


def geode_texture():
    """The Cursed Geode's 64x64 texture: stone, the crack cut through the front, the glow."""
    rgba = np.zeros((64, 64, 4))
    for salt, rect in enumerate((GEODE_FRONT, GEODE_SIDE, GEODE_TOP), start=1):
        paint_stone(rgba, rect, 10 * salt)
    x0, y0 = GEODE_FRONT[:2]
    crack = np.zeros((64, 64), dtype=bool)
    for row, col in enumerate(GEODE_CRACK):
        crack[y0 + row, x0 + col] = True
        if row in GEODE_WIDE_ROWS:
            crack[y0 + row, x0 + col + 1] = True
    rim = dilate(crack, 1) & ~crack & rect_mask(GEODE_FRONT)
    rgba[..., :3] = np.where(rim[..., None], rgba[..., :3] * 0.5 + hex_rgb("#9a5cff") * 0.5, rgba[..., :3])
    rgba[crack] = 0.0
    gx, gy, gw, gh = GEODE_GLOW
    ys, xs = np.mgrid[0:gh, 0:gw]
    dist = np.hypot((xs + 0.5 - gw / 2) / (gw / 2), (ys + 0.5 - gh / 2) / (gh / 2))
    rgba[gy:gy + gh, gx:gx + gw, :3] = ramp(1 - np.clip(dist, 0, 1),
                                            [(0.0, "#3b1466"), (0.5, "#9a4dff"), (1.0, "#f3dcff")])
    rgba[gy:gy + gh, gx:gx + gw, 3] = 1.0
    paint_crystal(rgba, GEODE_CRYSTAL_SIDE, GEODE_CRYSTAL_TOP)
    return rgba


def face_mask(model, names, shape):
    """Every texel that a face of one of the named nodes covers."""
    mask = np.zeros(shape, dtype=bool)
    for node in walk(model["nodes"]):
        s = node.get("shape") or {}
        if node["name"] not in names or s.get("type") not in ("box", "quad"):
            continue
        for face, entry in s.get("textureLayout", {}).items():
            x0, y0, x1, y1 = face_rect(entry, *face_dims(s, face))
            mask[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)] = True
    return mask


def wand_texture(model, texture):
    """The Costume Wand: the vanilla wood wand's texture, each part tinted with its shading kept."""
    rgba = texture.astype(np.float64) / 255.0
    lum = luminance(rgba[..., :3])
    opaque = rgba[..., 3] > 0
    for names, colour, strength, gain in WAND_PARTS:
        mask = face_mask(model, names, opaque.shape) & opaque
        ref = float(lum[mask].mean())
        shaded = hex_rgb(colour)[None, None, :] * (lum / ref * gain)[..., None]
        mixed = np.clip(rgba[..., :3] * (1 - strength) + shaded * strength, 0, 1)
        rgba[..., :3] = np.where(mask[..., None], mixed, rgba[..., :3])
    return rgba


def ectoplasm_texture(texture):
    """Ectoplasm: the vanilla life essence's shading, mapped onto a ghost green."""
    rgba = texture.astype(np.float64) / 255.0
    opaque = rgba[..., 3] > 0
    lum = luminance(rgba[..., :3])
    lo, hi = float(lum[opaque].min()), float(lum[opaque].max())
    colour = ramp((lum - lo) / max(hi - lo, 1e-6),
                  [(0.0, "#0b3a2c"), (0.45, "#1fb37a"), (0.8, "#7dffc4"), (1.0, "#effff8")])
    rgba[..., :3] = np.where(opaque[..., None], colour, rgba[..., :3])
    return rgba


def bench_texture(workbench_texture, seed_texture):
    """The Carving Bench atlas: the Workbench's texture weathered on top, the seed's below
    (the knife handle's grain painted into it), and the knife's steel beside that."""
    rgba = np.zeros((BENCH_SIZE[1], BENCH_SIZE[0], 4))
    wood = workbench_texture.astype(np.float64) / 255.0
    grey = luminance(wood[..., :3])[..., None]
    wood[..., :3] = np.clip((wood[..., :3] * 0.7 + grey * 0.3) * 0.88, 0, 1)
    rgba[:wood.shape[0], :wood.shape[1]] = wood
    seed = Paint(seed_texture)
    paint_handle(seed)
    sx, sy = BENCH_SEED_AT
    rgba[sy:sy + 64, sx:sx + 64] = seed.rgba
    bx, by, bw, bh = BLADE
    steel = ["#e9eef2", "#cfd6dc", "#b3bcc4", "#98a2ab", "#7f8a94", "#69737d", "#555e67", "#434a52"]
    for row in range(bh):
        rgba[by + row, bx:bx + bw, :3] = hex_rgb(steel[row])
    rgba[by:by + bh, bx:bx + bw, 3] = 1.0
    return rgba


def soul_texture(texture):
    """The Lost Soul: the ember spirit's rock turns a pale blue and its fire a cold mint."""
    rgba = texture.astype(np.float64) / 255.0
    opaque = rgba[..., 3] > 0
    rgb = rgba[..., :3]
    lum = luminance(rgb)
    hsv = rgb_to_hsv(rgb)
    fire = opaque & (hsv[..., 2] > 0.7) & (hsv[..., 1] > 0.3)
    body = opaque & ~fire
    lo, hi = float(lum[body].min()), float(lum[body].max())
    pale = ramp((lum - lo) / max(hi - lo, 1e-6),
                [(0.0, "#26364e"), (0.35, "#6789a8"), (0.75, "#c4dfec"), (1.0, "#f4fbfd")])
    flo, fhi = float(lum[fire].min()), float(lum[fire].max())
    cold = ramp((lum - flo) / max(fhi - flo, 1e-6), [(0.0, "#1f8f6a"), (0.5, "#62f0b4"), (1.0, "#f0fff8")])
    rgba[..., :3] = np.where(fire[..., None], cold, np.where(body[..., None], pale, rgb))
    return rgba


def hollow_ghoul_texture(texture):
    """The Hollow Ghoul: the Ghoul's skin and hair turn ash grey and its cyan eyes a pumpkin glow."""
    rgba = texture.astype(np.float64) / 255.0
    hsv = rgb_to_hsv(rgba[..., :3])
    hue, sat, val = hsv[..., 0] * 360.0, hsv[..., 1], hsv[..., 2]
    cyan = (hue > 140) & (hue < 215)
    eyes = cyan & (sat > 0.45) & (val > 0.6)
    hair = cyan & ~eyes
    skin = (hue >= 35) & (hue <= 110)
    hsv[..., 0] = np.where(eyes, 28.0 / 360.0, np.where(skin, 30.0 / 360.0, hsv[..., 0]))
    hsv[..., 1] = np.where(eyes, np.clip(sat * 1.2, 0, 1), np.where(skin | hair, sat * 0.2, sat))
    hsv[..., 2] = np.where(skin, val * 0.8, val)
    rgba[..., :3] = hsv_to_rgb(hsv)
    return rgba


def geode_wraith_texture(texture):
    """The Geode Wraith: the Wraith's teal soul-fire turns amethyst, its red sash slate and its
    robe a dusty cave grey; the rows grown under it hold the crystals' faces."""
    src = texture.astype(np.float64) / 255.0
    h, w = src.shape[:2]
    rgba = np.zeros((h + WRAITH_TEXTURE_GROWTH, w, 4))
    rgba[:h] = src
    hsv = rgb_to_hsv(src[..., :3])
    hue, sat, val = hsv[..., 0] * 360.0, hsv[..., 1], hsv[..., 2]
    fire = (hue > 150) & (hue < 210) & (sat > 0.25)
    sash = ((hue < 25) | (hue > 340)) & (sat > 0.35)
    robe = (hue >= 210) & (hue <= 300) & ~fire
    hsv[..., 0] = np.where(fire, 285.0 / 360.0, hsv[..., 0])
    hsv[..., 1] = np.where(sash, sat * 0.15, np.where(robe, sat * 0.5, sat))
    hsv[..., 2] = np.where(sash, val * 0.8, np.where(robe, np.clip(val * 1.1, 0, 1), val))
    rgba[:h, :, :3] = hsv_to_rgb(hsv)
    if WRAITH_CRYSTALS:
        paint_crystal(rgba, WRAITH_CRYSTAL_SIDE, WRAITH_CRYSTAL_TOP)
    return rgba


def voidtaken_horseman(art_dir, vanilla):
    """The Voidtaken Horseman's mounted look, from the Horseman's own Model JSON beside `art_dir`:
    ({pack-relative model path: bytes}, {Common/-relative texture path: rgba})."""
    mounted = json.loads((art_dir.parent / HORSEMAN_MOUNTED_MODEL).read_text(encoding="utf-8-sig"))
    images, swaps = {}, {}

    def void_of(rel):
        if rel not in swaps:
            if (art_dir / rel).is_file():
                with Image.open(art_dir / rel) as image:
                    source = np.array(image.convert("RGBA"))
            else:
                source = vanilla[rel]       # a game texture: it must be one of VANILLA_FILES
            turned = voidtaken_recolour(source)
            swaps[rel] = rel
            if turned is not None:
                stem = rel.rsplit("/", 1)[-1][:-len(".png")].replace("_green", "")
                swaps[rel] = f"{VOIDTAKEN_ART}/{stem}_Void.png"
                if swaps[rel] in images:
                    raise ValueError(f"two green textures named {stem}: one void copy would overwrite the "
                                     f"other ({rel})")
                images[swaps[rel]] = turned
        return swaps[rel]

    model = {
        "$Comment": "Written by tools/derive_art.py from Hallows_Eve_Headless_Horseman_Mounted; do not edit "
                    "by hand. The Voidtaken Horseman in the saddle: that model with every green turned the "
                    "void's purple. Parent keeps his horse, size and animations; Texture and "
                    "DefaultAttachments name the void copies of the textures that held green (an attachment "
                    "list replaces its parent's whole, so all of it is written); the flame in his neck is the "
                    "game's void flame and Light the void's violet. Change a colour in the tool "
                    "and rerun it.",
        "Parent": HORSEMAN_MOUNTED_MODEL.rsplit("/", 1)[-1][:-len(".json")],
        "Texture": void_of(mounted["Texture"]),
        "DefaultAttachments": [{**part, "Texture": void_of(part["Texture"])}
                               for part in mounted["DefaultAttachments"]],
        "Particles": [{**{k: v for k, v in part.items() if k != "Color"}, "SystemId": VOID_FLAME}
                      if part["SystemId"] == GREEN_FLAME else part for part in mounted["Particles"]],
        "Light": {"Color": VOID_LIGHT},
    }
    return {VOIDTAKEN_MOUNTED_MODEL: (json.dumps(model, indent=2) + "\n").encode("utf-8")}, images


def void_turn(rgba, hues, brightness):
    """`rgba` (floats 0..1) with every saturated pixel `hues` picks turned to VOID_RAMP at its
    brightness(rgb, hsv), or None when it picks none."""
    hsv = rgb_to_hsv(rgba[..., :3])
    picked = ((rgba[..., 3] > 0) & hues(hsv[..., 0] * 360.0)
              & (hsv[..., 1] > GREEN_MIN_SATURATION) & (hsv[..., 2] > GREEN_MIN_VALUE))
    if not picked.any():
        return None
    out = rgba.copy()
    out[..., :3] = np.where(picked[..., None], ramp(brightness(rgba[..., :3], hsv), VOID_RAMP), rgba[..., :3])
    return out


def voidtaken_recolour(texture):
    """The texture with every green pixel turned the void's purple by its own brightness (VOID_RAMP),
    or None when it holds no green."""
    return void_turn(texture.astype(np.float64) / 255.0,
                     lambda hue: (hue >= GREEN_HUES[0]) & (hue <= GREEN_HUES[1]),
                     lambda rgb, hsv: luminance(rgb))


def void_fire(rgba):
    """The same turn for fire: every warm pixel of `rgba` (floats 0..1), or None when it holds none."""
    return void_turn(rgba, lambda hue: (hue < WARM_HUES[0]) | (hue > WARM_HUES[1]),
                     lambda rgb, hsv: (luminance(rgb) + hsv[..., 2]) / 2)


def void_tints(node):
    """A copy of a JSON value with every warm colour under a TINT_KEYS key turned (void_fire)."""
    if isinstance(node, list):
        return [void_tints(v) for v in node]
    if not isinstance(node, dict):
        return node
    out = {}
    for key, value in node.items():
        if key in TINT_KEYS and isinstance(value, str):
            if len(value) != 7 or value[0] != "#":
                raise ValueError(f"{key}: {value!r} is not a #rrggbb colour")
            warm = np.array([[[*hex_rgb(value), 1.0]]])
            turned = void_fire(warm)
            if turned is not None:
                rgb = turned[..., :3]
                if key in MODEL_TINT_KEYS:
                    rgb = rgb * min(1.0, float(luminance(warm[..., :3])[0, 0] / luminance(rgb)[0, 0]))
                # A capped tint rounds down, so rounding never lifts it over the game's.
                whole = np.floor if key in MODEL_TINT_KEYS else np.rint
                value = "#" + "".join(f"{int(whole(c * 255)):02x}" for c in rgb[0, 0])
        out[key] = void_tints(value)
    return out


def families_of(effect_id):
    """The CommonLib effect families whose file lists the game effect `effect_id`, sorted."""
    files = sorted(EFFECT_FAMILIES.glob("*.json"))
    if not files:
        raise ValueError(f"no effect family files in {EFFECT_FAMILIES}: CommonLib must sit beside the pack")
    wanted = effect_id.lower()
    return [f.stem for f in files
            if wanted in (e.lower() for e in json.loads(f.read_text(encoding="utf-8-sig")).get("Effects", []))]


def thinned(node, factor):
    """A copy of a JSON value with every number under an Opacity key multiplied by `factor`."""
    if isinstance(node, list):
        return [thinned(v, factor) for v in node]
    if not isinstance(node, dict):
        return node
    return {k: round(v * factor, 3) if k == "Opacity" and isinstance(v, (int, float)) else thinned(v, factor)
            for k, v in node.items()}


def voidtaken_fire(art_dir, vanilla):
    """The Voidtaken Horseman's ground fire, from the pack's shared patch beside `art_dir` and the
    vanilla files it names: ({pack-relative path: bytes}, {Common/-relative texture path: rgba})."""
    outputs, images = {}, {}
    note = "Written by tools/derive_art.py from {}; do not edit by hand. {}"

    def emit(path, comment, body):
        outputs[path] = (json.dumps({"$Comment": comment, **body} if comment else body, indent=2)
                         + "\n").encode("utf-8")

    def source(name):
        found = [v for k, v in vanilla.items() if k.rsplit("/", 1)[-1] == name]
        if len(found) != 1:
            raise ValueError(f"{name}: {len(found)} vendored files; list it once in VANILLA_FIRE_FILES")
        return found[0]

    def system(system_id):
        data = source(f"{system_id}.particlesystem")
        spawners = []
        for entry in data["Spawners"]:
            spawner = source(f"{entry['SpawnerId']}.particlespawner")
            turned = void_tints(spawner)
            if turned.get("RenderMode") == "BlendLinear":
                turned = thinned(turned, VOID_FILL_OPACITY)
            spawner_id = entry["SpawnerId"]
            if turned != spawner:
                spawner_id = VOIDTAKEN_PREFIX + spawner_id
                emit(f"{VOIDTAKEN_PARTICLES}/{spawner_id}.particlespawner", None, turned)
            spawners.append({**entry, "SpawnerId": spawner_id})
        new_id = VOIDTAKEN_PREFIX + system_id
        emit(f"{VOIDTAKEN_PARTICLES}/{new_id}.particlesystem", None, {**data, "Spawners": spawners})
        return new_id

    def model_vfx(vfx_id):
        data = vanilla[f"Server/Entity/ModelVFX/{vfx_id}.json"]
        turned = void_tints(data)
        new_id = f"{VOIDTAKEN_PREFIX}{vfx_id}_VFX"
        emit(f"{VOIDTAKEN_MODEL_VFX}/{new_id}.json",
             note.format(f"the game's {vfx_id} model effect", "Its warm colours turned the void's purple."),
             {"Parent": vfx_id, **{k: v for k, v in turned.items() if v != data[k]}})
        return new_id

    def picture(rel, folder, strength=1.0, edge=1.0):
        turned = void_fire(vanilla[rel].astype(np.float64) / 255.0)
        if turned is None:
            return rel
        turned[..., 3] = strength * turned[..., 3] ** edge
        new_rel = f"{folder}/{VOIDTAKEN_PREFIX}{rel.rsplit('/', 1)[-1]}"
        images[new_rel] = turned
        return new_rel

    def name_key(effect_id):
        """The full lang key a derived effect is named by (the client looks a Name up exactly as
        written). An effect with its own buff bar icon must name its tile (R67), so a key the en-US
        file does not carry stops the run."""
        key = f"effect.{effect_id.lower()}.name"
        lang = art_dir.parent / f"Server/Languages/en-US/{VOIDTAKEN_LANG}.lang"
        if not re.search(rf"(?m)^{re.escape(key)}[ \t]*=[ \t]*\S", lang.read_text(encoding="utf-8-sig")):
            raise ValueError(f"{effect_id} has its own StatusEffectIcon, so it needs a Name: add {key} to {lang}")
        return f"{VOIDTAKEN_LANG}.{key}"

    def effect(effect_id):
        data = vanilla[f"Server/Entity/Effects/Status/{effect_id}.json"]
        look = void_tints(data["ApplicationEffects"])
        look["ScreenEffect"] = picture(look["ScreenEffect"], "ScreenEffects",
                                       VOID_OVERLAY_STRENGTH, VOID_OVERLAY_EDGE)
        look["Particles"] = [{**p, "SystemId": system(p["SystemId"])} for p in look["Particles"]]
        look["ModelVFXId"] = model_vfx(look["ModelVFXId"])
        new_id = VOIDTAKEN_PREFIX + effect_id
        body = {"Parent": effect_id, "Name": name_key(new_id), "ApplicationEffects": look,
                "StatusEffectIcon": picture(data["StatusEffectIcon"], "Icons/StatusEffects")}
        families = families_of(effect_id)
        if families:
            body["Tags"] = {EFFECT_FAMILY_TAG: families}
        emit(f"{VOIDTAKEN_EFFECTS}/{new_id}.json",
             note.format(f"the game's {effect_id} effect",
                         f"What the Voidtaken Horseman's patch puts on a player: {effect_id} with its tints, screen "
                         "overlay, flames, sheen and buff bar icon in void purple. Parent keeps its damage, length and "
                         f"rules; Tags keeps it in {effect_id}'s effect families, so whatever clears or counts "
                         "those reaches it."),
             body)
        return new_id

    patch = json.loads((art_dir.parent / FIRE_PATCH).read_text(encoding="utf-8-sig"))
    steps = []
    for step in patch["Effects"]:
        step = dict(step)
        if "ParticleSystem" in step:
            step["ParticleSystem"] = system(step["ParticleSystem"])
        if "ParticleSystems" in step:
            step["ParticleSystems"] = [system(s) for s in step["ParticleSystems"]]
        if "Effect" in step:
            step["Effect"] = effect(step["Effect"])
        steps.append(step)
    body = {k: v for k, v in patch.items() if k != "$Comment"}
    emit(VOIDTAKEN_FIRE_PATCH,
         note.format("Orbis_Boss_Fire_Patch",
                     "The fire the Voidtaken Horseman's thrown bomb leaves: that patch, the same size, length and "
                     "burn, in void purple with its filled discs thinned. Seasons_Of_Orbis_Voidtaken_Fire_Patch_Spawn lays it."),
         {**body, "Effects": steps})
    return outputs, images


def reins_texture(texture):
    """The Horseman's Reins: the vanilla leather strap's shading on black leather, its brightest
    edges going the rotted green of his horse's tail."""
    rgba = texture.astype(np.float64) / 255.0
    opaque = rgba[..., 3] > 0
    lum = luminance(rgba[..., :3])
    lo, hi = float(lum[opaque].min()), float(lum[opaque].max())
    colour = ramp((lum - lo) / max(hi - lo, 1e-6),
                  [(0.0, "#141116"), (0.5, "#2d2831"), (0.8, "#4b4452"), (1.0, "#86a85e")])
    rgba[..., :3] = np.where(opaque[..., None], colour, rgba[..., :3])
    return rgba


def gold_recolour(texture, min_alpha=0.5):
    """Martha's Golden Plate: the game's plate shading laid over GOLD_RAMP, darkest to brightest. Only
    pixels at least `min_alpha` opaque are recoloured, so the soft shadow a vanilla icon carries
    under the plate stays as it is."""
    rgba = texture.astype(np.float64) / 255.0
    solid = rgba[..., 3] >= min_alpha
    lum = luminance(rgba[..., :3])
    lo, hi = float(lum[solid].min()), float(lum[solid].max())
    colour = ramp((lum - lo) / max(hi - lo, 1e-6), GOLD_RAMP)
    rgba[..., :3] = np.where(solid[..., None], colour, rgba[..., :3])
    return rgba


def turkey_feather_recolour(texture, min_alpha=0.5):
    """The Great Turkey Mantle: the raven chest's blue-black feathers (blue hue, some saturation) laid
    over TURKEY_FEATHER_RAMP by their own shading, darkest to brightest; the leather and its stitching
    keep their colour. Only pixels at least `min_alpha` opaque are read, so an icon's soft shadow stays."""
    rgba = texture.astype(np.float64) / 255.0
    hsv = rgb_to_hsv(rgba[..., :3])
    feather = (rgba[..., 3] >= min_alpha) & (hsv[..., 0] > 0.5) & (hsv[..., 0] < 0.8) & (hsv[..., 1] > 0.15)
    if not feather.any():
        raise ValueError("no feather pixels found to recolour")
    lum = luminance(rgba[..., :3])
    lo, hi = float(lum[feather].min()), float(lum[feather].max())
    colour = ramp((lum - lo) / max(hi - lo, 1e-6), TURKEY_FEATHER_RAMP)
    rgba[..., :3] = np.where(feather[..., None], colour, rgba[..., :3])
    return rgba


def paste(atlas, rgba, at):
    """Copies an RGBA uint8 texture onto a float atlas with its top-left corner at `at`."""
    x, y = at
    h, w = rgba.shape[:2]
    if y + h > atlas.shape[0] or x + w > atlas.shape[1]:
        raise ValueError(f"a {w}x{h} texture at {at} runs off the {atlas.shape[1]}x{atlas.shape[0]} atlas")
    atlas[y:y + h, x:x + w] = rgba.astype(np.float64) / 255.0


def steed_trophy_texture(coat, barding, tail, plinth):
    """The Steed Trophy's atlas: the horse's coat, its barding's and its tail's textures side by
    side, and below the tail's the plinth: a black stone top `plinth` sized, edged in gold, and a
    side strip with the gold edge along its top row."""
    rgba = np.zeros((TROPHY_ATLAS[1], TROPHY_ATLAS[0], 4))
    paste(rgba, coat, TROPHY_COAT_AT)
    paste(rgba, barding, TROPHY_BARDING_AT)
    paste(rgba, tail, TROPHY_TAIL_AT)
    width, _, depth = plinth
    x, y = TROPHY_PLINTH_TOP_AT
    ys, xs = np.mgrid[y:y + depth, x:x + width]
    stone = ramp(0.6 * hash01(xs // 2, ys // 2, 70) + 0.4 * hash01(xs, ys, 71),
                 [(0.0, "#121013"), (1.0, "#2b252a")])
    edge = (xs == x) | (xs == x + width - 1) | (ys == y) | (ys == y + depth - 1)
    rgba[y:y + depth, x:x + width, :3] = np.where(edge[..., None], hex_rgb("#c9973a"), stone)
    rgba[y:y + depth, x:x + width, 3] = 1.0
    x, y = TROPHY_PLINTH_SIDE_AT
    strip = ["#e2b457", "#1f1a1e", "#191518", "#0f0c0e"]
    for row, colour in enumerate(strip):
        rgba[y + row, x:x + 32, :3] = hex_rgb(colour)
    rgba[y:y + len(strip), x:x + 32, 3] = 1.0
    return rgba


def reindeer_figure_texture(deer, plinth):
    """The Iron Reindeer Figure's atlas: the artist's reindeer texture, and beside it the plinth: a
    snowy top `plinth` sized, edged in Christmas red, and a side strip with the red along its top row
    over dark iron."""
    rgba = np.zeros((FIGURE_ATLAS[1], FIGURE_ATLAS[0], 4))
    paste(rgba, deer, (0, 0))
    width, _, depth = plinth
    x, y = FIGURE_PLINTH_TOP_AT
    ys, xs = np.mgrid[y:y + depth, x:x + width]
    snow = ramp(0.6 * hash01(xs // 2, ys // 2, 80) + 0.4 * hash01(xs, ys, 81),
                [(0.0, "#c3d0dc"), (1.0, "#f4f8fb")])
    edge = (xs == x) | (xs == x + width - 1) | (ys == y) | (ys == y + depth - 1)
    rgba[y:y + depth, x:x + width, :3] = np.where(edge[..., None], hex_rgb("#a3171c"), snow)
    rgba[y:y + depth, x:x + width, 3] = 1.0
    x, y = FIGURE_PLINTH_SIDE_AT
    strip = ["#c42a2a", "#3a3f46", "#2e3238", "#22262b"]
    for row, colour in enumerate(strip):
        rgba[y + row, x:x + 32, :3] = hex_rgb(colour)
    rgba[y:y + len(strip), x:x + 32, 3] = 1.0
    return rgba


def shade_over(rgba, mask, stops):
    """Lays `mask`'s pixels over a colour ramp by their own shading, darkest to brightest."""
    if not mask.any():
        raise ValueError("no pixels found to recolour")
    lum = luminance(rgba[..., :3])
    lo, hi = float(lum[mask].min()), float(lum[mask].max())
    colour = ramp((lum - lo) / max(hi - lo, 1e-6), stops)
    rgba[..., :3] = np.where(mask[..., None], colour, rgba[..., :3])


def santa_coat_recolour(texture):
    """The Thief Chief's chest: the Chieftain's brown leather (orange-brown hues, dark) in Santa's coat
    red and its pale fur fringe (the same hues, light) in white fur, each by its own shading; the iron
    trim (grey), the bone and gold (yellow hues) and the red cloth keep their colour."""
    rgba = texture.astype(np.float64) / 255.0
    hsv = rgb_to_hsv(rgba[..., :3])
    hue, sat, val = hsv[..., 0] * 360.0, hsv[..., 1], hsv[..., 2]
    brown = (rgba[..., 3] >= 0.5) & (hue >= 12) & (hue < 42) & (sat > 0.2)
    fur = brown & (val >= 0.42)
    shade_over(rgba, brown & ~fur, SANTA_RED_RAMP)
    shade_over(rgba, fur, SANTA_FUR_RAMP)
    return rgba


def sleigh_driver_recolour(texture, min_alpha=0.5):
    """The Sleigh Driver's gloves and boots: the game's blue-grey wool in Santa's coat red and its
    orange cuff band in white fur, each by its own shading; the dark leather, soles and buckle keep their
    colour. Only pixels at least `min_alpha` opaque are read, so an icon's soft shadow stays."""
    rgba = texture.astype(np.float64) / 255.0
    hsv = rgb_to_hsv(rgba[..., :3])
    hue, sat, val = hsv[..., 0] * 360.0, hsv[..., 1], hsv[..., 2]
    solid = rgba[..., 3] >= min_alpha
    wool = solid & (hue >= 160) & (hue <= 260) & (sat > 0.08)
    cuff = solid & (hue >= 20) & (hue < 55) & (sat >= 0.4) & (val >= 0.24)
    shade_over(rgba, wool, SANTA_RED_RAMP)
    shade_over(rgba, cuff, SANTA_FUR_RAMP)
    return rgba


def png_bytes(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", compress_level=9)
    return buffer.getvalue()


# =========================================================================================
# Icon renderer: orthographic, painter-sorted, textured, then trimmed to 64x64
# =========================================================================================

def quat_matrix(q):
    x, y, z, w = (q[a] for a in "xyzw")
    n = math.sqrt(x * x + y * y + z * z + w * w)
    x, y, z, w = x / n, y / n, z / n, w / n
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def euler_view(angles):
    """IconProperties.Rotation (degrees): X first, then Y, then Z, about fixed axes."""
    a, b, c = (math.radians(v) for v in angles)
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return rz @ ry @ rx


# Unit-box face corners TL, TR, BR, BL as Blockbench maps a face's UV rect onto them, plus
# the outward normal. Hytale names: front +Z, back -Z, right +X, left -X, top +Y, bottom -Y.
FACES = {
    "front": ([(-.5, .5, .5), (.5, .5, .5), (.5, -.5, .5), (-.5, -.5, .5)], (0, 0, 1)),
    "back": ([(.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, -.5), (.5, -.5, -.5)], (0, 0, -1)),
    "right": ([(.5, .5, .5), (.5, .5, -.5), (.5, -.5, -.5), (.5, -.5, .5)], (1, 0, 0)),
    "left": ([(-.5, .5, -.5), (-.5, .5, .5), (-.5, -.5, .5), (-.5, -.5, -.5)], (-1, 0, 0)),
    "top": ([(-.5, .5, -.5), (.5, .5, -.5), (.5, .5, .5), (-.5, .5, .5)], (0, 1, 0)),
    "bottom": ([(-.5, -.5, .5), (.5, -.5, .5), (.5, -.5, -.5), (-.5, -.5, -.5)], (0, -1, 0)),
}
QUAD_FACE = {"+Z": "front", "-Z": "back", "+X": "right", "-X": "left", "+Y": "top", "-Y": "bottom"}


def face_dims(shape, face):
    size = shape["settings"]["size"]
    if shape["type"] == "quad":
        return size["x"], size["y"]
    if face in ("front", "back"):
        return size["x"], size["y"]
    if face in ("left", "right"):
        return size["z"], size["y"]
    return size["x"], size["z"]


def face_uv(entry, w, h):
    """The UV rect [u1, v1, u2, v2] and rotation, as hytale_plugin.js parses a face."""
    ox, oy = entry["offset"]["x"], entry["offset"]["y"]
    mirror = entry.get("mirror") or {}
    mx = -1 if mirror.get("x") else 1
    my = -1 if mirror.get("y") else 1
    angle = entry.get("angle", 0)
    if angle == 90:
        w, h, mx, my = h, w, -my, mx
        return (ox, oy + h * my, ox + w * mx, oy), angle
    if angle == 270:
        w, h, mx, my = h, w, my, -mx
        return (ox + w * mx, oy, ox, oy + h * my), angle
    if angle == 180:
        return (ox - w * mx, oy - h * my, ox, oy), angle
    return (ox, oy, ox + w * mx, oy + h * my), angle


def corner_uvs(rect, rotation):
    """UV per corner TL, TR, BR, BL, Blockbench-style (rotation turns the texture clockwise)."""
    u1, v1, u2, v2 = rect
    base = [(u1, v1), (u2, v1), (u2, v2), (u1, v2)]
    steps = (rotation // 90) % 4
    return [base[(i - steps) % 4] for i in range(4)]


def face_rect(entry, w, h):
    rect, _ = face_uv(entry, w, h)
    return min(rect[0], rect[2]), min(rect[1], rect[3]), max(rect[0], rect[2]), max(rect[1], rect[3])


def collect_faces(model):
    """Every textured face as (corners[4][3], normal[3], uv rect, rotation, fullbright, two-sided)."""
    faces = []

    def visit(node, parent_pos, parent_rot):
        shape = node.get("shape") or {}
        if shape.get("visible", True) is False:
            return
        rot = quat_matrix(node.get("orientation") or {"x": 0, "y": 0, "z": 0, "w": 1})
        pos = np.array([node["position"][a] for a in "xyz"], dtype=np.float64)
        off = np.array([shape.get("offset", {}).get(a, 0) for a in "xyz"], dtype=np.float64)
        world_pos = parent_pos + parent_rot @ (pos + rot @ off)
        world_rot = parent_rot @ rot
        kind = shape.get("type")
        if kind in ("box", "quad"):
            size = shape["settings"]["size"]
            stretch = np.array([shape.get("stretch", {}).get(a, 1) for a in "xyz"], dtype=np.float64)
            if kind == "box":
                extent = np.array([size["x"], size["y"], size["z"]], dtype=np.float64)
                names = list(shape.get("textureLayout", {}))
            else:
                normal = shape["settings"].get("normal", "+Z")
                w, h = size["x"], size["y"]
                extent = {"Z": (w, h, 0), "X": (0, h, w), "Y": (w, 0, h)}[normal[1]]
                extent = np.array(extent, dtype=np.float64)
                names = [QUAD_FACE[normal]] if "front" in shape.get("textureLayout", {}) else []
            extent = extent * stretch
            for name in names:
                entry = shape["textureLayout"]["front" if kind == "quad" else name]
                corners_unit, normal = FACES[name]
                corners = [world_pos + world_rot @ (np.array(c) * extent) for c in corners_unit]
                rect, rotation = face_uv(entry, *face_dims(shape, "front" if kind == "quad" else name))
                faces.append((corners, world_rot @ np.array(normal, dtype=np.float64), rect, rotation,
                              shape.get("shadingMode") == "fullbright",
                              kind == "quad" and shape.get("doubleSided", False)))
        for child in node.get("children", []):
            visit(child, world_pos, world_rot)

    for root in model["nodes"]:
        visit(root, np.zeros(3), np.eye(3))
    return faces


LIGHT = np.array([0.35, 0.8, 0.5]) / np.linalg.norm([0.35, 0.8, 0.5])


def render(model, texture_rgba, angles, size=512):
    """Draws the model's visible faces back to front; returns an RGBA float image (0..1).

    Faces are painter-sorted on their mean depth, and each pixel also keeps a depth: the glow
    quad sits 0.1 px behind the carved face, too close for any one sort key to order the two
    at every angle. The seed's alpha is 0 or 255, so a texel either covers a pixel or not.
    """
    view = euler_view(angles)
    tex = texture_rgba.astype(np.float64) / 255.0
    th, tw = tex.shape[:2]
    faces = []
    for corners, normal, rect, rotation, fullbright, two_sided in collect_faces(model):
        pts = np.array([view @ c for c in corners])
        n = view @ normal
        if n[2] <= 1e-6:
            if not two_sided:
                continue
            n = -n
        shade = 1.0 if fullbright else 0.58 + 0.42 * max(0.0, float(n @ LIGHT))
        faces.append((float(pts[:, 2].mean()), pts, rect, rotation, shade))
    faces.sort(key=lambda f: f[0])
    allpts = np.concatenate([f[1] for f in faces])
    lo, hi = allpts[:, :2].min(axis=0), allpts[:, :2].max(axis=0)
    scale = (size - 8) / max(hi - lo)
    canvas = np.zeros((size, size, 4))
    depth = np.full((size, size), -np.inf)
    centre = (lo + hi) / 2
    for _, pts, rect, rotation, shade in faces:
        screen = np.stack([(pts[:, 0] - centre[0]) * scale + size / 2,
                           -(pts[:, 1] - centre[1]) * scale + size / 2], axis=1)
        draw_face(canvas, depth, tex, (tw, th), screen, pts[:, 2], corner_uvs(rect, rotation), rect, shade)
    return canvas


def draw_face(canvas, depth, tex, tex_size, screen, z, uvs, rect, shade):
    p0, p1, p3 = screen[0], screen[1], screen[3]
    e1, e2 = p1 - p0, p3 - p0
    det = e1[0] * e2[1] - e1[1] * e2[0]
    if abs(det) < 1e-9:
        return
    h, w = canvas.shape[:2]
    x0 = max(int(math.floor(screen[:, 0].min())), 0)
    x1 = min(int(math.ceil(screen[:, 0].max())), w)
    y0 = max(int(math.floor(screen[:, 1].min())), 0)
    y1 = min(int(math.ceil(screen[:, 1].max())), h)
    if x0 >= x1 or y0 >= y1:
        return
    gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
    dx, dy = gx - p0[0], gy - p0[1]
    s = (dx * e2[1] - dy * e2[0]) / det
    t = (e1[0] * dy - e1[1] * dx) / det
    inside = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
    if not inside.any():
        return
    uv0, uv1, uv3 = (np.array(uvs[i], dtype=np.float64) for i in (0, 1, 3))
    u = uv0[0] + s * (uv1[0] - uv0[0]) + t * (uv3[0] - uv0[0])
    v = uv0[1] + s * (uv1[1] - uv0[1]) + t * (uv3[1] - uv0[1])
    umin, umax = min(rect[0], rect[2]), max(rect[0], rect[2])
    vmin, vmax = min(rect[1], rect[3]), max(rect[1], rect[3])
    tx = np.clip(np.floor(u), umin, max(umin, umax - 1)).astype(int)
    ty = np.clip(np.floor(v), vmin, max(vmin, vmax - 1)).astype(int)
    tx = np.clip(tx, 0, tex_size[0] - 1)
    ty = np.clip(ty, 0, tex_size[1] - 1)
    texel = tex[ty, tx]
    pixel_z = z[0] + s * (z[1] - z[0]) + t * (z[3] - z[0])
    zone = depth[y0:y1, x0:x1]
    covers = inside & (texel[..., 3] >= 0.5) & (pixel_z > zone)
    region = canvas[y0:y1, x0:x1]
    region[..., :3] = np.where(covers[..., None], texel[..., :3] * shade, region[..., :3])
    region[..., 3] = np.where(covers, 1.0, region[..., 3])
    zone[covers] = pixel_z[covers]


def icon_png(model, texture_rgba, angles, size=64):
    """Renders, trims the alpha bounding box, centres it on a square with a 4% margin, and
    resizes to size x size with LANCZOS (the blockbench-hytale skill's icon recipe)."""
    canvas = render(model, texture_rgba, angles)
    return square_icon_png(Image.fromarray(np.clip(np.rint(canvas * 255), 0, 255).astype(np.uint8)), size)


def square_icon_png(image, size=64):
    """Trims an RGBA picture's alpha bounding box, centres it on a square with a 4% margin, and
    resizes to size x size with LANCZOS: the icon recipe every icon here shares."""
    image = image.crop(image.getchannel("A").getbbox())
    side = max(image.size)
    side += 2 * round(side * 0.04)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(image, ((side - image.size[0]) // 2, (side - image.size[1]) // 2))
    return png_bytes(square.resize((size, size), Image.LANCZOS))


# =========================================================================================
# Outputs, validation, CLI
# =========================================================================================

ICON_PLAN = [
    # icon folder, icon id, model, texture (Common/-relative), angle, size in px
    *[(ICONS, f"Hallows_Eve_Lantern_Bomb_{t}", f"{HE_ITEMS}/Lantern_Bomb/Lantern_Bomb.blockymodel",
       f"{HE_ITEMS}/Lantern_Bomb/Lantern_Bomb_{t}_Texture.png", ANGLE_BOMB, 64) for t in TIERS],
    (ICONS, "Hallows_Eve_Jack_Helm", f"{HE_ITEMS}/Jack_Helm/Jack_Helm.blockymodel",
     f"{HE_ITEMS}/Jack_Helm/Jack_Helm_Texture.png", ANGLE_HELM, 64),
    (ICONS, "Hallows_Eve_Burning_Jack_Helm", f"{HE_ITEMS}/Jack_Helm/Jack_Helm.blockymodel",
     f"{HE_ITEMS}/Jack_Helm/Burning_Jack_Helm_Texture.png", ANGLE_HELM, 64),
    (ICONS, "Hallows_Eve_Jack_Shield", f"{HE_ITEMS}/Jack_Shield/Jack_Shield.blockymodel",
     f"{HE_ITEMS}/Jack_Shield/Jack_Shield_Texture.png", ANGLE_SHIELD, 64),
    (ICONS, "Hallows_Eve_Flaming_Jack_Shield", f"{HE_ITEMS}/Jack_Shield/Jack_Shield.blockymodel",
     f"{HE_ITEMS}/Jack_Shield/Flaming_Jack_Shield_Texture.png", ANGLE_SHIELD, 64),
    (ICONS, "Hallows_Eve_Jack_Lantern", f"{HE_ITEMS}/Jack_Lantern/Jack_Lantern.blockymodel",
     f"{HE_ITEMS}/Jack_Lantern/Jack_Lantern_Texture.png", ANGLE_BLOCK, 64),
    (ICONS, "Hallows_Eve_Hollow_Lantern", f"{HE_ITEMS}/Jack_Lantern/Jack_Lantern.blockymodel",
     f"{HE_ITEMS}/Jack_Lantern/Hollow_Lantern_Texture.png", ANGLE_BLOCK, 64),
    (ICONS, "Hallows_Eve_Ecto_Lantern", f"{HE_ITEMS}/Jack_Lantern/Jack_Lantern.blockymodel",
     f"{HE_ITEMS}/Jack_Lantern/Ecto_Lantern_Texture.png", ANGLE_BLOCK, 64),
    (ICONS, "Hallows_Eve_Hallowed_Pumpkin", f"{HE_ITEMS}/Hallowed_Pumpkin/Hallowed_Pumpkin.blockymodel",
     f"{HE_ITEMS}/Hallowed_Pumpkin/Hallowed_Pumpkin_Texture.png", ANGLE_BLOCK, 64),
    (ICONS, "Hallows_Eve_Cursed_Geode", f"{HE_ITEMS}/Cursed_Geode/Cursed_Geode.blockymodel",
     f"{HE_ITEMS}/Cursed_Geode/Cursed_Geode_Texture.png", ANGLE_CRYSTAL, 64),
    (ICONS, "Hallows_Eve_Costume_Wand", WAND,
     f"{HE_ITEMS}/Costume_Wand/Costume_Wand_Texture.png", ANGLE_WAND, 64),
    (ICONS, "Hallows_Eve_Ectoplasm", ESSENCE,
     f"{HE_ITEMS}/Ectoplasm/Ectoplasm_Texture.png", ANGLE_ESSENCE, 64),
    (ICONS, "Hallows_Eve_Carving_Bench", f"{HE_BLOCKS}/Carving_Bench/Carving_Bench.blockymodel",
     f"{HE_BLOCKS}/Carving_Bench/Carving_Bench_Texture.png", ANGLE_BLOCK, 64),
    (ICONS, "Hallows_Eve_Horsemans_Steed_Trophy", STEED_TROPHY, STEED_TROPHY_TEXTURE, ANGLE_BLOCK, 64),
    (ICONS, "Hallows_Eve_Horsemans_Reins", STRAP, REINS_TEXTURE, ANGLE_REINS, 64),
    (MODEL_ICONS, "Hallows_Eve_Lost_Soul", f"{HE_NPCS}/Lost_Soul/Lost_Soul.blockymodel",
     f"{HE_NPCS}/Lost_Soul/Lost_Soul_Texture.png", ANGLE_MODEL, 128),
    (MODEL_ICONS, "Hallows_Eve_Geode_Wraith", f"{HE_NPCS}/Geode_Wraith/Geode_Wraith.blockymodel",
     f"{HE_NPCS}/Geode_Wraith/Geode_Wraith_Texture.png", ANGLE_MODEL, 128),
    (MODEL_ICONS, "Hallows_Eve_Hollow_Ghoul", GHOUL,
     f"{HE_NPCS}/Hollow_Ghoul/Hollow_Ghoul_Texture.png", ANGLE_MODEL, 128),
    (MODEL_ICONS, "Hallows_Eve_Headless_Horseman", f"{HORSEMAN}/Headless_Horseman.blockymodel",
     SKELETON_BURNT_TEXTURE, ANGLE_MODEL, 128),
    (MODEL_ICONS, "Hallows_Eve_Horsemans_Steed", STEED_PORTRAIT, STEED_TROPHY_TEXTURE, ANGLE_MODEL, 128),
    *[(ICONS, icon, worn(model), WORN_TEXTURES[model][tier], ANGLE_ARMOR, 64)
      for icon, model, tier in ARMOR_ICONS],
    (ICONS, "Christmas_Toy_Sleigh", TOY_SLEIGH, SLEIGH_TEXTURE, ANGLE_BLOCK, 64),
    (ICONS, "Christmas_Iron_Reindeer_Figure", REINDEER_FIGURE, REINDEER_FIGURE_TEXTURE, ANGLE_BLOCK, 64),
]

# Models drawn on textures no icon renders them with: the Horseman's attachments, and the
# armour itself (hand-made, and the Breastplates' cut chest), checked against both its textures.
ATTACHMENT_TEXTURES = {
    f"{HORSEMAN}/Horseman_Rider.blockymodel": (SKELETON_BURNT_TEXTURE,),
    f"{HORSEMAN}/Horseman_Rider_Lantern.blockymodel": (f"{HE_ITEMS}/Jack_Lantern/Jack_Lantern_Texture.png",),
    f"{HORSEMAN}/Horseman_Lantern.blockymodel": (f"{HE_ITEMS}/Jack_Lantern/Jack_Lantern_Texture.png",),
    f"{HORSEMAN}/Horseman_Head_Helm.blockymodel": (f"{HE_ITEMS}/Jack_Helm/Jack_Helm_Texture.png",),
    **{rider: ARMOR_TEXTURES[armor] for rider, armor, _ in RIDER_ARMOR},
    **WORN_TEXTURES,
    SLEIGH: (SLEIGH_TEXTURE,),
    SLEIGH_FLYING: (SLEIGH_TEXTURE,),
    CHIEF_RIDER: (TRORK_CHIEFTAIN_TEXTURE,),
    **{piece: (texture,) for piece, _, texture, _ in CHIEF_RIDER_PIECES},
}


def load_armor(art_dir):
    """The hand-made armour from the pack: ({model path: model dict}, {texture path: rgba})."""
    models = {rel: json.loads((art_dir / rel).read_text(encoding="utf-8-sig")) for rel in ARMOR_TEXTURES}
    textures = {}
    for rel in sorted({t for pair in ARMOR_TEXTURES.values() for t in pair}):
        with Image.open(art_dir / rel) as image:
            textures[rel] = np.array(image.convert("RGBA"))
    return models, textures


def load_horse(art_dir):
    """The hand-made black horse art from the pack: ({model path: model dict}, {texture path: rgba})."""
    models = {rel: json.loads((art_dir / rel).read_text(encoding="utf-8-sig"))
              for rel in (HORSE_BARDING, HORSE_TAIL)}
    textures = {}
    for rel in (HORSE_COAT, HORSE_BARDING_TEXTURE, HORSE_TAIL_TEXTURE):
        with Image.open(art_dir / rel) as image:
            textures[rel] = np.array(image.convert("RGBA"))
    return models, textures


def load_christmas(seed_dir, art_dir):
    """The sleigh seed's bytes, and the hand-made Christmas art from the pack: (bytes, {model path: model
    dict}, {texture path: rgba})."""
    text = (seed_dir / SLEIGH_SEED).read_bytes()
    models = {REINDEER: json.loads((art_dir / REINDEER).read_text(encoding="utf-8-sig"))}
    textures = {}
    for rel in (SLEIGH_TEXTURE, REINDEER_TEXTURE):
        with Image.open(art_dir / rel) as image:
            textures[rel] = np.array(image.convert("RGBA"))
    return text, models, textures


def rest_animation():
    """The sleigh's rest animation (SLEIGH_REST): a one-second animation with no node tracks, so playing it
    changes nothing on the model; the game's own empty animation has this shape."""
    return {"formatVersion": 1, "duration": 60, "holdLastKeyframe": False, "nodeAnimations": {}}


def jammed_animation(opening):
    """The sleigh's gun stopped with its present open (SLEIGH_JAMMED): the last frame of the artist's opening
    (SLEIGH_OPENING), held. It moves no node the opening leaves alone, so the barrels stand still."""
    return {
        **opening, "holdLastKeyframe": True,
        "nodeAnimations": {node: {track: [{**keys[-1], "time": 0}] if keys else [] for track, keys in tracks.items()}
                           for node, tracks in opening["nodeAnimations"].items()},
    }


def build(seed_dir, art_dir=PACK / "Common"):
    """Returns ({pack-relative path: bytes}, {Common/-relative model path: model dict, the vanilla
    rigs an icon renders from, the hand-made armour and its worn icon models included},
    {Common/-relative texture path: rgba}). The hand-made armour is read from `art_dir`."""
    seed_base, seed_texture = load_seed(seed_dir)
    vanilla = load_vanilla(seed_dir)
    armor, armor_textures = load_armor(art_dir)
    horse_art, horse_textures = load_horse(art_dir)
    trophy, plinth = steed_trophy_model(vanilla[HORSE], horse_art[HORSE_BARDING], horse_art[HORSE_TAIL])
    sleigh_seed, xmas_art, xmas_textures = load_christmas(seed_dir, art_dir)
    sleigh = json.loads(sleigh_seed)
    figure, figure_plinth = reindeer_figure_model(xmas_art[REINDEER])
    models = {
        f"{HE_ITEMS}/Lantern_Bomb/Lantern_Bomb.blockymodel": bomb_model(seed_base, center=False),
        f"{HE_ITEMS}/Lantern_Bomb/Lantern_Bomb_Center.blockymodel": bomb_model(seed_base, center=True),
        f"{HE_ITEMS}/Jack_Helm/Jack_Helm.blockymodel": helm_model(seed_base),
        f"{HE_ITEMS}/Jack_Shield/Jack_Shield.blockymodel": shield_model(seed_base),
        f"{HE_ITEMS}/Jack_Lantern/Jack_Lantern.blockymodel": lantern_model(seed_base),
        f"{HE_ITEMS}/Hallowed_Pumpkin/Hallowed_Pumpkin.blockymodel": pumpkin_model(seed_base),
        f"{HE_ITEMS}/Cursed_Geode/Cursed_Geode.blockymodel": geode_model(),
        f"{HE_BLOCKS}/Carving_Bench/Carving_Bench.blockymodel": bench_model(vanilla[WORKBENCH], seed_base),
        f"{HE_NPCS}/Lost_Soul/Lost_Soul.blockymodel": lost_soul_model(vanilla[SPIRIT]),
        f"{HE_NPCS}/Geode_Wraith/Geode_Wraith.blockymodel": geode_wraith_model(vanilla[WRAITH]),
        f"{HORSEMAN}/Headless_Horseman.blockymodel": horseman_model(vanilla[SKELETON]),
        f"{HORSEMAN}/Horseman_Rider.blockymodel": horseman_rider_model(vanilla[SKELETON]),
        f"{HORSEMAN}/Horseman_Rider_Lantern.blockymodel": horseman_rider_lantern_model(
            vanilla[SKELETON], seed_base),
        f"{HORSEMAN}/Horseman_Lantern.blockymodel": horseman_lantern_model(seed_base),
        f"{HORSEMAN}/Horseman_Head_Helm.blockymodel": horseman_head_helm_model(seed_base),
        **{rider: rider_armor_model(vanilla[SKELETON], armor[source], prefix)
           for rider, source, prefix in RIDER_ARMOR},
        PLAYER_CHEST: player_chest_model(armor[ARMOR_COLLAR_CHEST]),
        STEED_TROPHY: trophy,
        SLEIGH_FLYING: sleigh_flying_model(sleigh),
        CHIEF_RIDER: chief_rider_model(vanilla[TRORK]),
        **{piece: chief_rider_piece_model(vanilla[TRORK], vanilla[source], prefix)
           for piece, source, _, prefix in CHIEF_RIDER_PIECES},
        TOY_SLEIGH: toy_sleigh_model(sleigh),
        REINDEER_FIGURE: figure,
    }
    images = {f"{HE_ITEMS}/{name}": paint.rgba for name, paint in textures(seed_texture).items()}
    images[f"{HE_ITEMS}/Cursed_Geode/Cursed_Geode_Texture.png"] = geode_texture()
    images[f"{HE_ITEMS}/Costume_Wand/Costume_Wand_Texture.png"] = wand_texture(vanilla[WAND], vanilla[WAND_TEXTURE])
    images[f"{HE_ITEMS}/Ectoplasm/Ectoplasm_Texture.png"] = ectoplasm_texture(vanilla[ESSENCE_TEXTURE])
    images[f"{HE_BLOCKS}/Carving_Bench/Carving_Bench_Texture.png"] = bench_texture(
        vanilla[WORKBENCH_TEXTURE], seed_texture)
    images[f"{HE_NPCS}/Lost_Soul/Lost_Soul_Texture.png"] = soul_texture(vanilla[SPIRIT_TEXTURE])
    images[f"{HE_NPCS}/Geode_Wraith/Geode_Wraith_Texture.png"] = geode_wraith_texture(vanilla[WRAITH_TEXTURE])
    images[f"{HE_NPCS}/Hollow_Ghoul/Hollow_Ghoul_Texture.png"] = hollow_ghoul_texture(vanilla[GHOUL_TEXTURE])
    images[STEED_TROPHY_TEXTURE] = steed_trophy_texture(
        horse_textures[HORSE_COAT], horse_textures[HORSE_BARDING_TEXTURE], horse_textures[HORSE_TAIL_TEXTURE],
        plinth)
    images[REINS_TEXTURE] = reins_texture(vanilla[STRAP_TEXTURE])
    images[GOLDEN_PLATE_TEXTURE] = gold_recolour(vanilla[PLATE_TEXTURE])
    images[GOLDEN_TURKEY_TEXTURE] = gold_recolour(vanilla[TURKEY_TEXTURE])
    images[GREAT_TURKEY_MANTLE_TEXTURE] = turkey_feather_recolour(vanilla[RAVEN_CHEST_TEXTURE])
    images[CHIEF_CHEST_RED] = santa_coat_recolour(vanilla[CHIEF_CHEST_TEXTURE])
    images[REINDEER_FIGURE_TEXTURE] = reindeer_figure_texture(xmas_textures[REINDEER_TEXTURE], figure_plinth)
    images[DRIVER_HANDS_TEXTURE] = sleigh_driver_recolour(vanilla[WOOL_HANDS_TEXTURE])
    images[DRIVER_FEET_TEXTURE] = sleigh_driver_recolour(vanilla[WOOL_FEET_TEXTURE])
    voidtaken_model, voidtaken_images = voidtaken_horseman(art_dir, vanilla)
    images.update(voidtaken_images)
    voidtaken_patch, voidtaken_overlays = voidtaken_fire(art_dir, vanilla)
    images.update(voidtaken_overlays)
    outputs = {f"Common/{SLEIGH}": sleigh_seed}     # the seed's own bytes, as the artist made it
    outputs.update(voidtaken_model)
    outputs.update(voidtaken_patch)
    outputs[f"Common/{SLEIGH_REST}"] = (json.dumps(rest_animation(), indent=2) + "\n").encode("utf-8")
    opening = json.loads((art_dir / SLEIGH_OPENING).read_text(encoding="utf-8-sig"))
    outputs[f"Common/{SLEIGH_JAMMED}"] = (json.dumps(jammed_animation(opening), indent=2) + "\n").encode("utf-8")
    for name, model in models.items():
        outputs[f"Common/{name}"] = (json.dumps(model, indent=2) + "\n").encode("utf-8")
    texture_rgba = {}
    for name, rgba in images.items():
        data = float_png(rgba)
        outputs[f"Common/{name}"] = data
        with Image.open(io.BytesIO(data)) as image:
            texture_rgba[name] = np.array(image.convert("RGBA"))
    texture_rgba[SKELETON_BURNT_TEXTURE] = vanilla[SKELETON_BURNT_TEXTURE]
    texture_rgba.update(armor_textures)
    texture_rgba.update(xmas_textures)
    for rel in (TRORK_CHIEFTAIN_TEXTURE, CHIEF_TUSKS_TEXTURE, TRORK_EYES_TEXTURE, SANTA_HAT_TEXTURE):
        texture_rgba[rel] = vanilla[rel]
    rigs = dict(models)
    rigs[SLEIGH] = sleigh
    rigs[WAND] = vanilla[WAND]
    rigs[ESSENCE] = vanilla[ESSENCE]
    rigs[GHOUL] = vanilla[GHOUL]
    rigs[STRAP] = vanilla[STRAP]
    rigs[STEED_PORTRAIT] = finish_model(steed_rig(vanilla[HORSE], horse_art[HORSE_BARDING], horse_art[HORSE_TAIL]))
    rigs.update(armor)
    for name in dict.fromkeys(model for _, model, _ in ARMOR_ICONS):   # the armour an icon draws
        rigs[worn(name)] = armor_icon_model(vanilla[PLAYER], name, rigs[name])
    for folder, icon, model_name, texture_name, angles, size in ICON_PLAN:
        outputs[f"{folder}/{icon}.png"] = icon_png(rigs[model_name], texture_rgba[texture_name], angles, size)
    gold_icon = np.clip(np.rint(gold_recolour(vanilla[PLATE_ICON]) * 255.0), 0, 255).astype(np.uint8)
    outputs[GOLDEN_PLATE_ICON] = square_icon_png(Image.fromarray(gold_icon))
    outputs[TURKEY_TROPHY_ICON] = square_icon_png(Image.fromarray(vanilla[TURKEY_ICON]))
    golden_turkey = np.clip(np.rint(gold_recolour(vanilla[TURKEY_ICON]) * 255.0), 0, 255).astype(np.uint8)
    outputs[GOLDEN_TURKEY_ICON] = square_icon_png(Image.fromarray(golden_turkey))
    mantle_icon = np.clip(np.rint(turkey_feather_recolour(vanilla[RAVEN_CHEST_ICON]) * 255.0), 0, 255)
    outputs[GREAT_TURKEY_MANTLE_ICON] = png_bytes(Image.fromarray(mantle_icon.astype(np.uint8)))
    for icon, source in ((DRIVER_GLOVES_ICON, WOOL_HANDS_ICON), (DRIVER_BOOTS_ICON, WOOL_LEGS_ICON)):
        recoloured = np.clip(np.rint(sleigh_driver_recolour(vanilla[source]) * 255.0), 0, 255)
        outputs[icon] = png_bytes(Image.fromarray(recoloured.astype(np.uint8)))
    return dict(sorted(outputs.items())), rigs, texture_rgba


def validate(models, texture_rgba):
    """The structural rules every derived model, and every vanilla rig worn with one of our
    textures, must keep; returns a list of problems."""
    problems = []
    pairs = {name: sorted({t for _, _, m, t, _, _ in ICON_PLAN if m == name}) for name in models}
    pairs[f"{HE_ITEMS}/Lantern_Bomb/Lantern_Bomb_Center.blockymodel"] = pairs[
        f"{HE_ITEMS}/Lantern_Bomb/Lantern_Bomb.blockymodel"]
    for name, textures in ATTACHMENT_TEXTURES.items():
        pairs[name] = list(textures)
    for name, model in models.items():
        nodes = list(walk(model["nodes"]))
        if len(nodes) > 255:
            problems.append(f"{name}: {len(nodes)} nodes (max 255)")
        if not pairs[name]:
            problems.append(f"{name}: no texture is checked against it")
        for node in nodes:
            shape = node.get("shape") or {}
            if shape.get("type") not in ("box", "quad"):
                continue
            size = shape["settings"]["size"]
            for axis in ("xy" if shape["type"] == "quad" else "xyz"):
                if type(size.get(axis)) is not int:
                    problems.append(f"{name} {node['name']}: size.{axis} = {size.get(axis)!r}")
            for texture in pairs[name]:
                th, tw = texture_rgba[texture].shape[:2]
                for face, entry in shape["textureLayout"].items():
                    x0, y0, x1, y1 = face_rect(entry, *face_dims(shape, face))
                    if x0 < 0 or y0 < 0 or x1 > tw or y1 > th:
                        problems.append(f"{name} {node['name']}.{face}: rect {(x0, y0, x1, y1)} "
                                        f"outside {texture} ({tw}x{th})")
    problems.extend(rider_budget(models))
    return problems


def node_count(model):
    return sum(1 for _ in walk(model["nodes"]))


def rider_budget(models):
    """The flying sleigh's two node budgets: the rider and his pieces at most CHIEF_RIDER_MAX_NODES, and
    the sleigh with all of them under the client's cap, in case the client counts attachments."""
    if SLEIGH_FLYING not in models:
        return []
    rider = node_count(models[CHIEF_RIDER]) + sum(node_count(models[p]) for p, _, _, _ in CHIEF_RIDER_PIECES)
    problems = []
    if rider > CHIEF_RIDER_MAX_NODES:
        problems.append(f"the Thief Chief rider and his pieces: {rider} nodes (max {CHIEF_RIDER_MAX_NODES})")
    if node_count(models[SLEIGH_FLYING]) + rider > NODE_CAP:
        problems.append(f"the flying sleigh and its rider: {node_count(models[SLEIGH_FLYING]) + rider} nodes "
                        f"(max {NODE_CAP})")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="validate and compare; write nothing")
    parser.add_argument("--out", type=Path, default=PACK, help="output root (default: the pack)")
    parser.add_argument("--seed", type=Path, default=DEFAULT_SEED, help="folder holding the seed")
    parser.add_argument("--vendor", type=Path, metavar="ZIP",
                        help="copy VANILLA_FILES out of this Assets.zip into SEED/vanilla, then stop")
    args = parser.parse_args(argv)

    if args.vendor:
        count = vanilla_files.vendor(args.vendor, args.seed, VANILLA_FILES)
        print(f"vendored {count} files from {args.vendor} into {vanilla_files.folder(args.seed)}")
        return 0
    if not (args.seed / SEED_MODEL).is_file() or not (args.seed / SEED_TEXTURE).is_file():
        print(f"seed not found in {args.seed}", file=sys.stderr)
        return 2
    missing = vanilla_files.missing(args.seed, VANILLA_FILES)
    if missing:
        print(f"vanilla inputs missing under {vanilla_files.folder(args.seed)}: {', '.join(missing)}; "
              "rerun with --vendor <Assets.zip>", file=sys.stderr)
        return 2
    outputs, models, texture_rgba = build(args.seed)
    problems = validate(models, texture_rgba)

    if args.check:
        for rel, data in outputs.items():
            path = args.out / rel
            if not path.is_file():
                problems.append(f"missing: {rel}")
            elif path.read_bytes() != data:
                problems.append(f"stale: {rel}")
        for problem in problems:
            print(problem)
        print(f"checked {len(outputs)} outputs: " + ("FAIL" if problems else "OK"))
        return 1 if problems else 0

    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    written = 0
    for rel, data in outputs.items():
        path = args.out / rel
        if path.is_file() and path.read_bytes() == data:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        written += 1
    print(f"{len(outputs)} outputs, {written} written, {len(outputs) - written} unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
