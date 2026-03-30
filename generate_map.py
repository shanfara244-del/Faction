#!/usr/bin/env python3
"""
FrozenMap Generator — ut4_frozenmap.map for Urban Terror 4.3
Symmetric 3-lane CTF map with team spawns, flags, sentries, cover, and lighting.
"""
import os
import struct

# ===================== CONFIG =====================
MAP_NAME = "ut4_frozenmap"
MAP_DIR = "/home/user/Faction/src/maps"
TEX_DIR = "/home/user/Faction/src/textures/ut4_frozenmap"

W = 16  # wall thickness

# Textures (no "textures/" prefix — .map convention)
CAULK     = "common/caulk"
SKY_TEX   = f"{MAP_NAME}/sky"
FLOOR_TEX = f"{MAP_NAME}/floor01"
WALL_TEX  = f"{MAP_NAME}/wall01"
CEIL_TEX  = f"{MAP_NAME}/ceil01"
RED_TEX   = f"{MAP_NAME}/wall_red"
BLUE_TEX  = f"{MAP_NAME}/wall_blue"
PILLAR_TEX = f"{MAP_NAME}/pillar01"
CRATE_TEX  = f"{MAP_NAME}/crate01"
NODROP_TEX = "common/nodrop"

# ===================== MAP BUILDER =====================
lines = []


def fs(tex):
    """Format a face string."""
    return f"{tex} 0 0 0 0.5 0.5 0 0 0"


def brush(x1, y1, z1, x2, y2, z2,
          top=None, bot=None, north=None, south=None, east=None, west=None,
          tex=None):
    """Add an axis-aligned box brush (worldspawn context)."""
    mx, Mx = min(x1, x2), max(x1, x2)
    my, My = min(y1, y2), max(y1, y2)
    mz, Mz = min(z1, z2), max(z1, z2)
    if tex:
        top = bot = north = south = east = west = tex
    else:
        top    = top    or CAULK
        bot    = bot    or CAULK
        north  = north  or CAULK
        south  = south  or CAULK
        east   = east   or CAULK
        west   = west   or CAULK
    lines.append("{")
    lines.append(f"( {mx} {my} {Mz} ) ( {Mx} {my} {Mz} ) ( {Mx} {My} {Mz} ) {fs(top)}")
    lines.append(f"( {mx} {My} {mz} ) ( {Mx} {My} {mz} ) ( {Mx} {my} {mz} ) {fs(bot)}")
    lines.append(f"( {mx} {my} {mz} ) ( {Mx} {my} {mz} ) ( {Mx} {my} {Mz} ) {fs(south)}")
    lines.append(f"( {Mx} {My} {mz} ) ( {mx} {My} {mz} ) ( {mx} {My} {Mz} ) {fs(north)}")
    lines.append(f"( {Mx} {my} {mz} ) ( {Mx} {My} {mz} ) ( {Mx} {My} {Mz} ) {fs(east)}")
    lines.append(f"( {mx} {My} {mz} ) ( {mx} {my} {mz} ) ( {mx} {my} {Mz} ) {fs(west)}")
    lines.append("}")


def ent(classname, props=None):
    """Add a point entity."""
    lines.append("{")
    lines.append(f'"classname" "{classname}"')
    if props:
        for k, v in props.items():
            lines.append(f'"{k}" "{v}"')
    lines.append("}")


def pillar(cx, cy, sz=64, z0=0, z1=192):
    hs = sz // 2
    brush(cx - hs, cy - hs, z0, cx + hs, cy + hs, z1, tex=PILLAR_TEX)


def crate(cx, cy, sz=48, h=48, z=0):
    hs = sz // 2
    brush(cx - hs, cy - hs, z, cx + hs, cy + hs, z + h, tex=CRATE_TEX)


def write_tga(path, w, h, r, g, b):
    """Write a solid-color uncompressed 24-bit TGA."""
    header = struct.pack('<BBBHHBHHHHBB',
                         0, 0, 2,    # id_len, cmap_type, img_type
                         0, 0,       # cmap_first, cmap_len
                         0,          # cmap_bpp
                         0, 0,       # x_origin, y_origin
                         w, h,       # width, height
                         24, 0)      # bpp, descriptor
    pixel = struct.pack('BBB', b, g, r)  # TGA is BGR
    with open(path, 'wb') as f:
        f.write(header + pixel * (w * h))


# =====================================================================
#                         WORLDSPAWN
# =====================================================================
lines.append("{")
lines.append('"classname" "worldspawn"')
lines.append('"message" "FrozenMap"')
lines.append('"_floodlight" "0.9 0.85 0.8 512 64"')
lines.append('"lightdensity" "1.3"')

# ---- OUTER SHELL (6 structural brushes seal the map) ----

# Floor slab
brush(-896, -1408, -16, 896, 1408, 0, top=FLOOR_TEX)

# Sky ceiling
brush(-896, -1408, 192, 896, 1408, 208, bot=SKY_TEX)

# South wall
brush(-896, -1408, -16, 896, -1392, 208, north=WALL_TEX)

# North wall
brush(-896, 1392, -16, 896, 1408, 208, south=WALL_TEX)

# West wall
brush(-896, -1408, -16, -880, 1408, 208, east=WALL_TEX)

# East wall
brush(880, -1408, -16, 896, 1408, 208, west=WALL_TEX)

# ---- RED SPAWN WALL (Y = -1056) ----
# Two 128-unit-wide doorways: X[-160,-32] and X[32,160]
# Full-height wall segments
brush(-880, -1056, 0, -160, -1040, 192, tex=WALL_TEX)
brush(-32,  -1056, 0,  32,  -1040, 192, tex=WALL_TEX)
brush( 160, -1056, 0,  880, -1040, 192, tex=WALL_TEX)
# Lintels above doorways (Z 128-192)
brush(-160, -1056, 128, -32, -1040, 192, tex=WALL_TEX)
brush(  32, -1056, 128, 160, -1040, 192, tex=WALL_TEX)

# ---- BLUE SPAWN WALL (Y = 1056, mirror) ----
brush(-880, 1040, 0, -160, 1056, 192, tex=WALL_TEX)
brush(-32,  1040, 0,  32,  1056, 192, tex=WALL_TEX)
brush( 160, 1040, 0,  880, 1056, 192, tex=WALL_TEX)
brush(-160, 1040, 128, -32, 1056, 192, tex=WALL_TEX)
brush(  32, 1040, 128, 160, 1056, 192, tex=WALL_TEX)

# ---- LANE DIVIDER WALLS ----
# Left divider (X = -296 to -280), central opening Y[-96, 96]
brush(-296, -640, 0, -280, -96,  192, tex=WALL_TEX)
brush(-296,   96, 0, -280, 640,  192, tex=WALL_TEX)
# Extend into base areas
brush(-296, -896, 0, -280, -640, 192, tex=WALL_TEX)
brush(-296,  640, 0, -280,  896, 192, tex=WALL_TEX)

# Right divider (X = 280 to 296), mirror
brush(280, -640, 0, 296, -96,  192, tex=WALL_TEX)
brush(280,   96, 0, 296, 640,  192, tex=WALL_TEX)
brush(280, -896, 0, 296, -640, 192, tex=WALL_TEX)
brush(280,  640, 0, 296,  896, 192, tex=WALL_TEX)

# ---- COVER: PILLARS ----
# Red base
pillar(-500, -800)
pillar( 500, -800)
pillar(-200, -600)
pillar( 200, -600)

# Blue base
pillar(-500,  800)
pillar( 500,  800)
pillar(-200,  600)
pillar( 200,  600)

# Mid area (side corridors)
pillar(-550, -200)
pillar( 550, -200)
pillar(-550,  200)
pillar( 550,  200)

# Center flanking (smaller)
pillar(-120, 0, sz=48)
pillar( 120, 0, sz=48)

# ---- COVER: CRATES ----
# Red flag area
crate(-80, -768, sz=64, h=48)
crate( 80, -768, sz=64, h=48)
crate( 80, -768, sz=48, h=48, z=48)  # stacked

# Blue flag area
crate(-80, 768, sz=64, h=48)
crate( 80, 768, sz=64, h=48)
crate( 80, 768, sz=48, h=48, z=48)

# Side corridors
crate(-580, 0, sz=48, h=48)
crate( 580, 0, sz=48, h=48)

# ---- CENTER PLATFORM (32u raised, with steps) ----
brush(-128, -128, 0, 128, 128, 32, tex=WALL_TEX)
brush(-160, -160, 0, -128, 160, 16, tex=WALL_TEX)   # west step
brush( 128, -160, 0,  160, 160, 16, tex=WALL_TEX)   # east step
brush(-128, -160, 0,  128, -128, 16, tex=WALL_TEX)  # south step
brush(-128,  128, 0,  128,  160, 16, tex=WALL_TEX)  # north step

# ---- HALF-WALLS (waist-high cover in bases) ----
brush(-600, -700, 0, -440, -684, 48, tex=WALL_TEX)
brush( 440, -700, 0,  600, -684, 48, tex=WALL_TEX)
brush(-600,  684, 0, -440,  700, 48, tex=WALL_TEX)
brush( 440,  684, 0,  600,  700, 48, tex=WALL_TEX)

# ---- NODROP VOLUMES (spawn rooms, prevent flag drop) ----
brush(-880, -1392, 0, 880, -1056, 192, tex=NODROP_TEX)
brush(-880,  1056, 0, 880,  1392, 192, tex=NODROP_TEX)

# ---- Worldspawn end ----
lines.append("}")

# =====================================================================
#                          ENTITIES
# =====================================================================

# ---- FFA SPAWNS (info_player_deathmatch) ----
ffa = [
    (   0,    0, 48,   0),
    (-500,    0, 16,  90),
    ( 500,    0, 16, 270),
    (   0, -300, 16,   0),
    (   0,  300, 16, 180),
    (-400, -300, 16,  45),
    ( 400, -300, 16, 315),
    ( 400,  300, 16, 225),
]
for x, y, z, a in ffa:
    ent("info_player_deathmatch", {"origin": f"{x} {y} {z}", "angle": str(a)})

# Required: at least one info_player_start
ent("info_player_start", {"origin": "0 0 48", "angle": "0"})

# ---- RED TEAM SPAWNS (16, 4x4 grid in spawn room) ----
for row in range(4):
    for col in range(4):
        x = -192 + col * 128
        y = -1340 + row * 72
        ent("info_ut_spawn", {
            "origin": f"{x} {y} 16",
            "team": "red",
            "g_gametype": "3,4,5,7",
            "angle": "0",
        })

# ---- BLUE TEAM SPAWNS (16, 4x4 grid) ----
for row in range(4):
    for col in range(4):
        x = -192 + col * 128
        y = 1124 + row * 72
        ent("info_ut_spawn", {
            "origin": f"{x} {y} 16",
            "team": "blue",
            "g_gametype": "3,4,5,7",
            "angle": "180",
        })

# ---- CTF FLAGS ----
ent("team_CTF_redflag",  {"origin": "0 -768 16", "angle": "0"})
ent("team_CTF_blueflag", {"origin": "0 768 16",  "angle": "180"})

# ---- SENTRIES (protect spawn rooms in CTF) ----
ent("ut_mrsentry", {"origin": "-96 -1100 16", "team": "red",  "gametype": "7", "angle": "0"})
ent("ut_mrsentry", {"origin":  "96 -1100 16", "team": "red",  "gametype": "7", "angle": "0"})
ent("ut_mrsentry", {"origin": "-96 1100 16",  "team": "blue", "gametype": "7", "angle": "180"})
ent("ut_mrsentry", {"origin":  "96 1100 16",  "team": "blue", "gametype": "7", "angle": "180"})

# ---- LIGHTS ----
light_data = [
    # Spawn rooms
    (   0, -1200, 160, 500),
    (   0,  1200, 160, 500),
    # Flag areas
    (   0,  -768, 160, 400),
    (   0,   768, 160, 400),
    # Mid center
    (   0,     0, 160, 400),
    # Side corridors
    (-550,     0, 160, 300),
    ( 550,     0, 160, 300),
    # Transitions (base-to-mid)
    (-400,  -500, 160, 300),
    ( 400,  -500, 160, 300),
    (-400,   500, 160, 300),
    ( 400,   500, 160, 300),
    # Extra corridor lights
    (-550,  -400, 160, 250),
    ( 550,  -400, 160, 250),
    (-550,   400, 160, 250),
    ( 550,   400, 160, 250),
]
for x, y, z, val in light_data:
    ent("light", {
        "origin": f"{x} {y} {z}",
        "light": str(val),
        "_color": "1 0.95 0.9",
    })

# ---- CUBEMAP PROBES ----
for x, y in [(0, 0), (0, -768), (0, 768), (-550, 0), (550, 0)]:
    ent("cubemap_probe", {"origin": f"{x} {y} 64"})

# =====================================================================
#                       WRITE MAP FILE
# =====================================================================
os.makedirs(MAP_DIR, exist_ok=True)
map_path = os.path.join(MAP_DIR, f"{MAP_NAME}.map")
with open(map_path, 'w') as f:
    f.write("\n".join(lines) + "\n")
print(f"[OK] {map_path}  ({len(lines)} lines)")

# =====================================================================
#                    GENERATE PLACEHOLDER TEXTURES
# =====================================================================
os.makedirs(TEX_DIR, exist_ok=True)
textures = {
    "floor01":   (128, 128, 128),   # neutral grey concrete
    "wall01":    (180, 175, 170),   # warm light grey
    "ceil01":    (100, 100, 105),   # darker grey
    "wall_red":  (180,  80,  80),   # red team accent
    "wall_blue": ( 80,  80, 180),   # blue team accent
    "pillar01":  (140, 140, 135),   # medium grey
    "crate01":   (140, 100,  60),   # warm brown wood
    "sky":       (100, 150, 220),   # sky blue (shader overrides)
}
for name, (r, g, b) in textures.items():
    tga_path = os.path.join(TEX_DIR, f"{name}.tga")
    write_tga(tga_path, 64, 64, r, g, b)
    print(f"[OK] {tga_path}")

print("\nDone! Map and textures generated.")
