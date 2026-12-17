"""voxel_check.py: the style check for the voxel-from-drawings skill. Plain Python 3, standard library only.

Usage:
  python voxel_check.py --style <file.glb>     the chunky style: 60 to 160 named parts, flat colours only
                                               (no picture textures), 4 to 32 materials, every mesh under Roblox's
                                               limit

Exit code 0 means PASS, 1 means FAIL, 2 means the command was not understood.

The triangle check is roblox-export's (its scripts/export_check.py, imported from the skill folder beside this one),
so install roblox-export next to this skill. The run folder is checked by builder-run's kit_check.py.

The bars (60 to 160 parts, 4 to 32 colours) are starting points that fit a boss and a pet we built. A very simple
creature may need fewer parts; change the numbers below if your style needs it, and say so in your report.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'roblox-export' / 'scripts'))
try:
    from export_check import check_mesh, read_glb, say  # noqa: E402
except ImportError:
    print('FAIL    roblox-export is not installed beside this skill (its scripts/export_check.py is needed)')
    sys.exit(1)

PARTS_MIN, PARTS_MAX = 60, 160      # the chunky style's part count
COLOURS_MIN, COLOURS_MAX = 4, 32    # flat colours, one material each
# Default names a modeller leaves on a part it forgot to name.
DEFAULT_NAME = re.compile(r'(Cube|Cylinder|Sphere|Plane|Mesh|Object|Circle|Cone|Torus|Icosphere)(\.\d+)?')


def check_style(path):
    """The chunky style, read from a .glb: named parts, flat colours, a small palette, Roblox's mesh limit."""
    doc = read_glb(path)
    if doc is None:
        print('FAIL    not a .glb file')
        return False
    ok = True
    parts = [n for n in doc.get('nodes', []) if 'mesh' in n]
    ok &= say(PARTS_MIN <= len(parts) <= PARTS_MAX, f'{len(parts)} parts (the style wants {PARTS_MIN} to {PARTS_MAX})')
    unnamed = [n.get('name', '') for n in parts if not n.get('name') or DEFAULT_NAME.fullmatch(n.get('name', ''))]
    ok &= say(not unnamed, 'every part named for what it is' + ('' if not unnamed else f' ({len(unnamed)} not: {unnamed[:5]})'))
    imgs = len(doc.get('images', [])) + len(doc.get('textures', []))
    ok &= say(imgs == 0, f'flat colours only ({imgs} pictures or textures found)')
    mats = doc.get('materials', [])
    ok &= say(COLOURS_MIN <= len(mats) <= COLOURS_MAX,
              f'{len(mats)} colours, one material each ({COLOURS_MIN} to {COLOURS_MAX})')
    glow = [m.get('name', '?') for m in mats if any(m.get('emissiveFactor', [0, 0, 0]))]
    print(f'info    glowing: {glow or "none"}')
    ok &= check_mesh(path, doc)
    print('STYLE PASS' if ok else 'STYLE FAIL')
    return ok


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) != 2 or a[0] != '--style':
        print(__doc__)
        sys.exit(2)
    sys.exit(0 if check_style(a[1]) else 1)
