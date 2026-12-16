"""Roblox's own part sizes and joint points, in Blender's axes, scaled by the body scales
(character-from-drawings, steps 4, 8 and 10). Reads references/standard-rigs.json (Roblox's default R15 and R6 rigs,
measured in Roblox Studio).

Blender axes as on the locked cameras: Z up, the character facing -Y, its left +X. Roblox's own axes are Y up, the
character facing -Z, its right +X, so Blender (x, y, z) = Roblox (-x, z, y). Sizes are written in Blender's order:
width (X), depth (Y), height (Z), in studs. Heights start at 0 under the feet.

Usage: python rig_points.py R15|R6 [--scale height,width,depth,head] [--out sizes-rig.json]
  --scale  R15 only: Roblox's BodyHeightScale, BodyWidthScale, BodyDepthScale and HeadScale (default 1,1,1,1).
           The body is scaled about the root: X by width, Y by depth, Z by height; the head by its own scale about
           the neck. This is an estimate: Roblox's BodyTypeScale and BodyProportionScale also change the part
           meshes, and this tool does not model them. For those, read the sizes from Studio and write them in
           sizes.json by hand.
Prints one line per part (size and centre) and per joint (the joint's pivot on its parent, Roblox's C0); with --out
writes them. R6 notes: its Head part is the classic 2 x 1 x 1 brick (the default head you see is a smaller mesh,
about 1.25 wide, inside it), and its hip pivots sit at the torso's outer edges, as Roblox places them.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RIGS = os.path.join(HERE, '..', 'references', 'standard-rigs.json')


def to_blender(v):
    x, y, z = v
    return [-x, z, y]


def main(argv):
    if not argv or argv[0] in ('-h', '--help') or argv[0] not in ('R15', 'R6'):
        print(__doc__); return 2
    rig = argv[0]
    sc = [1.0, 1.0, 1.0, 1.0]; out = None
    i = 1
    while i < len(argv):
        if argv[i] == '--scale':
            sc = [float(v) for v in argv[i + 1].split(',')]
            if len(sc) != 4:
                print('--scale needs four numbers: height,width,depth,head'); return 2
            i += 2
        elif argv[i] == '--out':
            out = argv[i + 1]; i += 2
        else:
            print(f"don't understand '{argv[i]}'"); return 2
    if rig == 'R6' and sc != [1.0, 1.0, 1.0, 1.0]:
        print('R6 has no body scales: its classic blocks keep their sizes'); return 2
    data = json.load(open(RIGS, encoding='utf-8'))[rig]
    H, W, D, HEAD = sc
    head_name = 'Head'
    parts, joints = {}, {}

    def body(p):                            # Roblox position, scaled about the root
        return [p[0] * W, p[1] * H, p[2] * D]

    neck = None
    for name, j in data['joints'].items():
        parent = data['parts'][j['parent']]['rest']
        r = parent[3:12]
        c0 = j['c0'][:3]
        world = [parent[0] + r[0] * c0[0] + r[1] * c0[1] + r[2] * c0[2],
                 parent[1] + r[3] * c0[0] + r[4] * c0[1] + r[5] * c0[2],
                 parent[2] + r[6] * c0[0] + r[7] * c0[1] + r[8] * c0[2]]
        joints[name] = dict(parent=j['parent'], point=body(world))
        if name == head_name:
            neck = joints[name]['point']
    for name, p in data['parts'].items():
        if name == 'HumanoidRootPart':
            continue
        sx, sy, sz = p['size']
        if name == head_name and neck is not None:
            c = body(p['rest'][:3])
            c = [neck[k] + (c[k] - neck[k]) * HEAD for k in range(3)]
            size = [sx * HEAD, sy * HEAD, sz * HEAD]
        else:
            c = body(p['rest'][:3])
            size = [sx * W, sy * H, sz * D]
        parts[name] = dict(centre=c, size=size)
    floor = min(p['centre'][1] - p['size'][1] / 2 for p in parts.values())
    res = dict(rig=rig, scales=dict(height=H, width=W, depth=D, head=HEAD), axes='Blender: X left, Y back, Z up; studs',
               parts={}, joints={})
    print(f'{rig}  scales height {H} width {W} depth {D} head {HEAD}  (Blender axes: +X its left, -Y its front, +Z up)')
    print(f'{"part":16s} {"width":>6s} {"depth":>6s} {"height":>6s}   centre x, y, z')
    for name in sorted(parts, key=lambda n: -parts[n]['centre'][1]):
        p = parts[name]
        c = to_blender([p['centre'][0], p['centre'][1] - floor, p['centre'][2]])
        w, h, d = p['size']
        res['parts'][name] = dict(size=[round(w, 4), round(d, 4), round(h, 4)], centre=[round(v, 4) for v in c])
        print(f'{name:16s} {w:6.3f} {d:6.3f} {h:6.3f}   {c[0]:+.3f}, {c[1]:+.3f}, {c[2]:+.3f}')
    print(f'{"joint (child)":16s} {"parent":16s} point x, y, z')
    for name in sorted(joints, key=lambda n: -joints[n]['point'][1]):
        j = joints[name]
        c = to_blender([j['point'][0], j['point'][1] - floor, j['point'][2]])
        res['joints'][name] = dict(parent=j['parent'], point=[round(v, 4) for v in c])
        print(f'{name:16s} {j["parent"]:16s} {c[0]:+.3f}, {c[1]:+.3f}, {c[2]:+.3f}')
    top = max(p['centre'][1] + p['size'][1] / 2 for p in parts.values()) - floor
    res['height'] = round(top, 4)
    print(f'height {top:.3f} studs')
    if out:
        json.dump(res, open(out, 'w', encoding='utf-8'), indent=1)
        print('wrote', out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
