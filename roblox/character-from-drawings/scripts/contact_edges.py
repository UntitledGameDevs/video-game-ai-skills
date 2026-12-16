"""Which edge of each locked view is a part's flat contact side? (character-from-drawings, steps 4 and 6)

A part sheet is drawn alone, so the picture tool cannot see which side of an arm touches the torso; in an earlier run
it guessed wrong in the three-quarter view and padded the side that meets the body. This names it per view.

The locked cameras (sheet_cameras.py): +Z up, the subject facing -Y, its left +X. Image right in each view:
front +X, three-quarter (X+Y)/sqrt2, left profile +Y, back -X, right profile -Y. A contact face with outward
direction n shows as the image-right edge where n . right >= 0.5, the image-left edge where n . right <= -0.5, and
otherwise faces the camera or away from it (no edge; it is still flat, the drawing shows it face on or hides it).

Only the AREA where blocks connect is flat: the joint ends where limb meets limb (shoulder, elbow, hip, knee, ankle,
neck), and on a side face only the patch the neighbour touches, given as a span of the part's height (0 = top). For
an upper arm that is just the shoulder and underarm. The rest of every face is free and keeps its pads.

Usage: python contact_edges.py <face>[:<from>-<to>] [...]   faces: +X -X +Y -Y
  e.g. LeftUpperArm, the shoulder and underarm on its inner face:  python contact_edges.py -X:0-0.35
Prints, per view, what must stay straight and the exact --contact spec for `body_style.py <view> --contact <spec>`;
the sheet's prompt names it ("the top third of the image-left edge, the shoulder and underarm where it meets the
torso, stays straight and flat; the joint ends top and bottom stay flat; pads everywhere else").
"""
import sys, math

R = 1 / math.sqrt(2)
RIGHT = {'front': (1, 0), 'quarter': (R, R), 'side': (0, 1), 'back': (-1, 0), 'right': (0, -1)}
FACES = {'+X': (1, 0), '-X': (-1, 0), '+Y': (0, 1), '-Y': (0, -1)}

if __name__ == '__main__':
    faces = sys.argv[1:] or ['-X:0-0.35']
    for view, r in RIGHT.items():
        specs, words = ['ends'], ['joint ends top and bottom']
        for f in faces:
            face, _, span = f.partition(':')
            n = FACES[face]
            d = n[0] * r[0] + n[1] * r[1]
            side = 'right' if d >= 0.5 else 'left' if d <= -0.5 else None
            if side:
                specs.append(side + (':' + span if span else ''))
                words.append(f'{face} {"from " + span.replace("-", " to ") + " of the height on " if span else ""}the image-{side} edge')
            else:
                words.append(f'{face} faces the camera or away (no edge; still flat)')
        print(f'{view}: flat: {"; ".join(words)}   --contact {",".join(specs)}')
