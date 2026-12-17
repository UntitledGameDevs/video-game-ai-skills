"""export_check.py: is this .glb light enough for Roblox? Plain Python 3, standard library only.

Usage:
  python export_check.py <file.glb>     triangles per mesh, each under Roblox's limit for one mesh

Exit code 0 means PASS, 1 means FAIL, 2 means the command was not understood.

Other skills' checks import read_glb, check_mesh and ROBLOX_MESH_LIMIT from this file, so the limit has one home.
Roblox can change the limit: look it up in Roblox's current documentation and change the number below if it moved.
"""
import json
import struct
import sys
from pathlib import Path

ROBLOX_MESH_LIMIT = 20000          # Roblox's triangle limit for one mesh


def say(good, text):
    print(('ok      ' if good else 'FAIL    ') + text)
    return good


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


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) != 1 or a[0].startswith('-'):
        print(__doc__)
        sys.exit(2)
    sys.exit(0 if check_mesh(a[0]) else 1)
