"""Natural legs for blocky figures: hip + knee + foot joints solved by IK on every frame.

Give the BODY its motion first (drivers: ducking, weight shift, roll), then call solve(): every foot without a path stays exactly planted while its knee
bends, a foot with a path lifts, reaches, scrapes or stamps. Result = plain keyframes on the three joint objects, so FBX / Roblox export sees them too.
Parts must be built like this: thigh (child of the body), shank (child of the thigh, pivot = knee), foot (child of the shank, pivot = ankle), same x for all pivots,
the knee pivot 2-5 px off the line hip-ankle towards the side it bends to (birds and hind legs: back, front legs of mammals: front)."""
import math, bisect
import bpy
from mathutils import Vector, Matrix

def smooth(keys):
    """Monotone cubic through [(frame, value)]: no overshoot, no stop at in-between keys (smoothstep between keys stutters)."""
    X, Y = [k[0] for k in keys], [k[1] for k in keys]; n = len(X); d = [(Y[i + 1] - Y[i]) / (X[i + 1] - X[i]) for i in range(n - 1)]
    m = [0.0] + [0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [0.0]
    def f(x):
        if x <= X[0]: return Y[0]
        if x >= X[-1]: return Y[-1]
        i = bisect.bisect_right(X, x) - 1; h = X[i + 1] - X[i]; t = (x - X[i]) / h
        return (2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (3 * t * t - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t * t) * h * m[i + 1]
    return f

def solve(body, legs, frames, floor, soft=0.05):
    """body = Part; legs = [dict(hip=Part, knee=Part, foot=Part, sole=[(y, z) points under the foot, world], path=[(frame, dy, dz, pitch deg)] or None)].
    dy < 0 = forward, dz = up, pitch > 0 = toes down. The sole never goes below `floor`: pitch at dz 0 rolls over the toes. soft = stretch that is taken by the hip."""
    sc = bpy.context.scene; rx = lambda a: Matrix.Rotation(a, 3, 'X'); ang = lambda y, z: math.atan2(z, y); last = {}
    for g in legs:
        h, k, a = g["hip"].pivot, g["knee"].pivot, g["foot"].pivot; u1, u2, t = k - h, a - k, a - h; g["l"] = (Vector((u1.y, u1.z)).length, Vector((u2.y, u2.z)).length); g["D"] = Vector((t.y, t.z)).length
        g["a1"], g["a2"] = ang(u1.y, u1.z), ang(u2.y, u2.z); c = t.y * u1.z - t.z * u1.y; g["s"] = 1 if c > 0 else -1; g["off"] = h - body.pivot
        g["f"] = [smooth([(p[0], p[i]) for p in g["path"]]) for i in (1, 2, 3)] if g.get("path") else None; g["so"] = [(y - a.y, z - a.z) for y, z in g["sole"]]
    for f in range(1, frames + 2):
        sc.frame_set(f if f <= frames else 1); bpy.context.view_layer.update(); B = body.obj.matrix_world; R = B.to_3x3().normalized()
        for g in legs:
            dy, dz, p = [q(f if f <= frames else 1) for q in g["f"]] if g["f"] else (0.0, 0.0, 0.0); p = math.radians(p); A = g["foot"].pivot + Vector((0, dy, dz))
            A.z += max(0.0, floor - min(A.z + y * math.sin(p) + z * math.cos(p) for y, z in g["so"]))
            H = B @ g["off"]; d = R.transposed() @ (A - H); b = math.atan2(-d.x, -d.z); z = -math.hypot(d.x, d.z); dist = math.hypot(d.y, z); c = g["D"] - dist; l1, l2 = g["l"]
            D = g["D"] if c <= 0 else g["D"] - c * c / (c + soft); D = max(D, abs(l1 - l2) * 1.05); shift = d.normalized() * (dist - D); aim = ang(d.y, z)
            e = math.acos(max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D)))); k1 = aim + g["s"] * e; ky, kz = l1 * math.cos(k1), l1 * math.sin(k1); k2 = ang(D * math.cos(aim) - ky, D * math.sin(aim) - kz)
            r1 = k1 - g["a1"]; r2 = (k2 - g["a2"]) - r1; T = Matrix.Rotation(b, 3, 'Y') @ rx(r1); F = (R @ T @ rx(r2)).transposed() @ rx(p); n = lambda v: (v + math.pi) % (2 * math.pi) - math.pi
            for q, e_, loc in ((g["hip"], (n(r1), b, 0.0), g["off"] + shift), (g["knee"], (n(r2), 0.0, 0.0), None), (g["foot"], tuple(F.to_euler('XYZ')), None)):
                o = q.obj; o.rotation_euler = e_; o.keyframe_insert("rotation_euler", frame=f)
                if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
