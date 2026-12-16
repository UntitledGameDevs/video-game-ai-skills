"""The locked orthographic cameras shared by whole characters and every part sheet (character-from-drawings).
Runs INSIDE Blender (it imports mathutils); import it from your build or render script, or self-test it:

  blender --background --factory-startup --python-exit-code 1 --python sheet_cameras.py -- --self-test

Blender world coordinates: Z up, the character facing -Y, its left +X.
Views (yaw in degrees): front 0, left three-quarter 45 (a reference for the eye, never scored), left profile 90,
back 180, right profile 270. Pitch and roll are always 0.

  set_view(camera, target, span, yaw)   aim an orthographic camera at target, span studs tall in the picture
  measure(camera, target, yaw, span)    assert the camera is exactly that view; returns a record for sizes.json
"""
from math import sin, cos, radians, degrees, atan2, asin
from mathutils import Vector

VIEWS = (("Front", 0), ("Left three-quarter", 45), ("Left profile", 90), ("Back", 180), ("Right profile", 270))


def set_view(camera, target, span, yaw, distance=20):
    target = Vector(target); a = radians(yaw)
    offset = Vector((sin(a), -cos(a), 0))
    camera.data.type = 'ORTHO'; camera.data.ortho_scale = span
    camera.data.shift_x = camera.data.shift_y = 0
    camera.location = target + distance * offset
    camera.rotation_euler = (-offset).to_track_quat('-Z', 'Y').to_euler()


def measure(camera, target, yaw, span):
    q = camera.matrix_world.to_quaternion()
    back = (q @ Vector((0, 0, 1))).normalized(); up = (q @ Vector((0, 1, 0))).normalized()
    az = degrees(atan2(back.x, -back.y)) % 360; pitch = degrees(asin(max(-1, min(1, back.z))))
    roll = degrees(atan2((q @ Vector((1, 0, 0))).z, up.z))
    target = Vector(target); pos = camera.matrix_world.translation
    aim_error = (target - pos).normalized().angle(-back)
    assert abs((az - yaw + 180) % 360 - 180) < .01 and abs(pitch) < .01 and abs(roll) < .01
    assert camera.data.type == 'ORTHO' and abs(camera.data.ortho_scale - span) < 1e-5 and aim_error < .001
    assert abs(camera.data.shift_x) + abs(camera.data.shift_y) < 1e-7
    return dict(yaw_deg=round(az, 4) % 360, pitch_deg=round(pitch, 4), roll_deg=round(roll, 4), ortho_span=float(span),
                target=list(target), projection='orthographic', matrix_world=[list(row) for row in camera.matrix_world])


if __name__ == '__main__':
    import sys
    if '--self-test' in sys.argv:
        import bpy
        cam = bpy.data.objects.new('sheet_cam', bpy.data.cameras.new('sheet_cam'))
        bpy.context.scene.collection.objects.link(cam)
        for name, yaw in VIEWS:
            set_view(cam, (0, 0, 1.5), 3.0, yaw)
            bpy.context.view_layer.update()
            r = measure(cam, (0, 0, 1.5), yaw, 3.0)
            right = cam.matrix_world.to_quaternion() @ Vector((1, 0, 0))
            print(f'{name:20s} yaw {r["yaw_deg"]:6.1f}  image right = ({right.x:+.2f}, {right.y:+.2f}, {right.z:+.2f})')
        print('SELF-TEST PASS')
