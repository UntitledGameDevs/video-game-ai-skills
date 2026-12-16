"""voxel_check.py: the checks for the voxel-from-drawings skill. Plain Python 3, standard library only.

Usage:
  python voxel_check.py --run <run folder>     the run folder holds what step 1 lists (PASS or FAIL)
  python voxel_check.py --mesh <file.glb>      triangles per mesh in an export, each under Roblox's 20,000
  python voxel_check.py --style <file.glb>     the chunky style: 60 to 160 named parts, flat colours only
                                               (no picture textures), 4 to 32 materials, every mesh under 20,000

Exit code 0 means PASS, 1 means FAIL, 2 means the command was not understood.

The bars (60 to 160 parts, 4 to 32 colours) are starting points that fit a boss and a pet we built. A very simple
creature may need fewer parts; change the numbers below if your style needs it, and say so in your report.
"""
import json
import re
import struct
import sys
from pathlib import Path

ROBLOX_MESH_LIMIT = 20000          # Roblox's triangle limit for one mesh
PARTS_MIN, PARTS_MAX = 60, 160      # the chunky style's part count
COLOURS_MIN, COLOURS_MAX = 4, 32    # flat colours, one material each

# What step 1 of SKILL.md puts in a run folder.
RUN_NEEDS = ['BRIEF.md', 'PROMPT.md', 'concept', 'show',
             'skill/voxel-from-drawings/SKILL.md',
             'skill/voxel-from-drawings/voxel_check.py',
             'skill/voxel-from-drawings/views_agree.py',
             'skill/voxel-from-drawings/studs/stud_mesh.png']
# BRIEF.md must name the builder's tools (the paths to your own installs).
BRIEF_TOOLS = ('blender', 'python', 'ffmpeg')
# Default names a modeller leaves on a part it forgot to name.
DEFAULT_NAME = re.compile(r'(Cube|Cylinder|Sphere|Plane|Mesh|Object|Circle|Cone|Torus|Icosphere)(\.\d+)?')


def say(good, text):
    print(('ok      ' if good else 'FAIL    ') + text)
    return good


def check_run(run):
    run = Path(run)
    if not run.is_dir():
        print(f'FAIL    {run} is not a folder')
        return False
    ok = True
    for n in RUN_NEEDS:
        ok &= say((run / n).exists(), n + ('' if (run / n).exists() else ' is missing'))
    skill = run / 'skill'
    for bad in ('retired', '__pycache__'):
        hits = list(skill.rglob(bad)) if skill.exists() else []
        if hits:
            ok = say(False, f'{hits[0]} must go (old or cached files would mix in)') and ok
    brief = (run / 'BRIEF.md').read_text(encoding='utf-8').lower() if (run / 'BRIEF.md').exists() else ''
    for word in BRIEF_TOOLS:
        ok &= say(word in brief, f'BRIEF.md names {word}')
    print('PASS' if ok else 'FAIL')
    return ok


def read_glb(path):
    """The JSON part of a .glb file, or None if it is not one."""
    raw = Path(path).read_bytes()
    if len(raw) < 20 or struct.unpack_from('<I', raw, 0)[0] != 0x46546C67:  # 'glTF'
        return None
    jlen, _ = struct.unpack_from('<II', raw, 12)
    return json.loads(raw[20:20 + jlen])


def check_mesh(path, doc=None):
    """Triangles per mesh in a .glb (read from the file's own index counts)."""
    doc = doc or read_glb(path)
    if doc is None:
        print('FAIL    not a .glb file')
        return False
    acc = doc.get('accessors', [])
    ok, total = True, 0
    for m in doc.get('meshes', []):
        tris = 0
        for p in m.get('primitives', []):
            if p.get('mode', 4) != 4:       # only triangle lists count as triangles
                continue
            src = p['indices'] if 'indices' in p else p['attributes']['POSITION']
            tris += acc[src]['count'] // 3
        total += tris
        ok &= say(tris <= ROBLOX_MESH_LIMIT, f'{m.get("name", "?")}: {tris} triangles')
    print(f'TOTAL   {len(doc.get("meshes", []))} meshes, {total} triangles; skins {len(doc.get("skins", []))}, '
          f'moves {len(doc.get("animations", []))}')
    print('PASS' if ok else 'FAIL')
    return ok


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
    modes = {'--run': check_run, '--mesh': check_mesh, '--style': check_style}
    if len(a) != 2 or a[0] not in modes:
        print(__doc__)
        sys.exit(2)
    sys.exit(0 if modes[a[0]](a[1]) else 1)
