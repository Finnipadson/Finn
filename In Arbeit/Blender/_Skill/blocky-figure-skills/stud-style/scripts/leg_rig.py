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

def solve_side(body, legs, frames):
    """Legs that stand out sideways (scorpion, crab, spider): two bones in 3D, the claw tip stays planted or follows its path.
    legs = [dict(hip=Part, knee=Part, tip=world point, path=[(frame, dx, dy, dz)] or None)]; everything below the knee turns as one piece."""
    sc = bpy.context.scene; frame_ = lambda a, n: Matrix((a.normalized(), n.normalized(), a.cross(n).normalized())).transposed(); worst = 0.0
    for g in legs:
        h, k, t = g["hip"].pivot, g["knee"].pivot, Vector(g["tip"]); g["v"], g["t"], g["off"] = (k - h, t - k, t - h), t, h - body.pivot; g["m"] = g["v"][2].cross(g["v"][0]).normalized()
        g["f"] = [smooth([(p[0], p[i]) for p in g["path"]]) for i in (1, 2, 3)] if g.get("path") else None
        for q in (g["hip"], g["knee"]): q.obj.rotation_mode = 'QUATERNION'
    for f in range(1, frames + 2):
        x = f if f <= frames else 1; sc.frame_set(x); bpy.context.view_layer.update(); B = body.obj.matrix_world; R = B.to_3x3().normalized()
        for g in legs:
            T = g["t"] + (Vector([q(x) for q in g["f"]]) if g["f"] else Vector()); d = R.transposed() @ (T - B @ g["off"]); v1, v2, d0 = g["v"]; l1, l2 = v1.length, v2.length
            D = min(d.length, (l1 + l2) * 0.999); worst = max(worst, d.length - D); d = d.normalized() * D; m = d0.rotation_difference(d) @ g["m"]; m = (m - d.normalized() * m.dot(d.normalized())).normalized()
            e = math.acos(max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D)))); w1 = Matrix.Rotation(e, 3, m) @ d.normalized() * l1; w2 = d - w1
            R1 = frame_(w1, m) @ frame_(v1, g["m"]).transposed(); R2 = frame_(w2, m) @ frame_(v2, g["m"]).transposed()
            for o, M in ((g["hip"].obj, R1), (g["knee"].obj, R1.transposed() @ R2)):
                q = M.to_quaternion(); q = q if q.w > 0 else -q; o.rotation_quaternion = q; o.keyframe_insert("rotation_quaternion", frame=f)
    return worst                                     # > 0: the body moves further than the legs can reach

def bake(part, path, ax, keys, frames, idle=None, scale=1.0):
    """Offset on one channel as plain keyframes: smooth() through any number of keys + optional idle (amp, cycles, phase). First and last offset equal = perfect loop."""
    o = part.obj; r = getattr(o, path)[ax]; f = smooth(keys) if keys else (lambda x: 0.0); assert not keys or abs(keys[0][1] - keys[-1][1]) < 1e-9
    for x in range(1, frames + 2):
        v = f(x if x <= frames else 1) + (idle[0] * math.sin(2 * math.pi * idle[1] * x / frames + idle[2]) if idle else 0.0); getattr(o, path)[ax] = r + v * scale; o.keyframe_insert(path, index=ax, frame=x)

def _basis(a, n): a = a.normalized(); n = (n - a * n.dot(a)).normalized(); return Matrix((a, n, a.cross(n))).transposed()

def solve_arms(body, arms, frames):
    """Arms that stand on their fists AND leave the floor: two bones in 3D + hand. Call it after the body has its motion.
    arms = [dict(up=Part, fore=Part, hand=Part, pad=Part or None, front=world direction that the front of the forearm faces in the rest pose,
                 path=[(frame, wrist, pole, front, plant, bend)])]: wrist = point in rest coordinates, carried by the body; pole = side the elbow points to;
    plant 1 = wrist and hand stay exactly at their rest place in the world, 0 = the hand follows the forearm, bend = turn of the hand around the pole-free axis (degrees, inwards +).
    A key with wrist None = the rest pose. The pad (shoulder armour) follows the upper arm by `ride` (0.7). Returns the biggest distance that could not be reached."""
    sc = bpy.context.scene; I = Matrix.Identity(3); worst = (0.0, 0); last = {}
    for g in arms:
        S, E, W = g["up"].pivot, g["fore"].pivot, g["hand"].pivot; d = (W - S).normalized(); g["v1"], g["v2"], g["S"], g["W"] = E - S, W - E, S, W; pole = (E - S) - d * (E - S).dot(d); pole.normalize(); fr = Vector(g["front"]).normalized()
        K = [(k[0], W, pole, fr, 1.0, 0.0) if k[1] is None else (k[0], Vector(k[1]), Vector(k[2]).normalized(), Vector(k[3]).normalized(), k[4], k[5]) for k in g["path"]]
        g["f"] = [[smooth([(k[0], k[i][j]) for k in K]) for j in range(3)] for i in (1, 2, 3)]; g["pl"], g["bd"] = smooth([(k[0], k[4]) for k in K]), smooth([(k[0], k[5]) for k in K]); g["B0"] = _basis(g["v2"], fr); g["side"] = 1 if S.x > 0 else -1
        for k in ("up", "fore", "hand", "pad"):
            if g.get(k): g[k].obj.rotation_mode = 'QUATERNION'
    for f in range(1, frames + 2):
        x = f if f <= frames else 1; sc.frame_set(x); bpy.context.view_layer.update(); B = body.obj.matrix_world; R = B.to_3x3().normalized()
        for g in arms:
            p, pole, fr = [Vector([q(x) for q in c]) for c in g["f"]]; u = min(1.0, max(0.0, g["pl"](x))); S = B @ (g["S"] - body.pivot); T = (B @ (p - body.pivot)).lerp(g["W"], u); d = T - S; l1, l2 = g["v1"].length, g["v2"].length
            D = max(abs(l1 - l2) * 1.1, min(d.length, (l1 + l2) * 0.998)); m_ = d.length - D; worst = max(worst, (m_, f)) if u > 0.99 else worst; d.normalize(); m = R @ pole; m = (m - d * m.dot(d)).normalized(); e = math.acos(max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D))))
            w1 = d * (l1 * math.cos(e)) + m * (l1 * math.sin(e)); w2 = d * D - w1; Ru = R @ g["v1"].rotation_difference(R.transposed() @ w1).to_matrix(); Rf = _basis(w2, R @ fr) @ g["B0"].transposed()
            free = Rf @ Matrix.Rotation(math.radians(g["bd"](x)) * g["side"], 3, Vector(g["front"])); Rh = free.to_quaternion().slerp(I.to_quaternion(), u).to_matrix(); out = [("up", R.transposed() @ Ru), ("fore", Ru.transposed() @ Rf), ("hand", Rf.transposed() @ Rh)]
            if g.get("pad"): out.append(("pad", Ru.transposed() @ R @ I.to_quaternion().slerp((R.transposed() @ Ru).to_quaternion(), g.get("ride", 0.7)).to_matrix()))
            for k, M_ in out:
                o = g[k].obj; q = M_.to_quaternion(); q = -q if o.name in last and q.dot(last[o.name]) < 0 else q; last[o.name] = q.copy(); o.rotation_quaternion = q; o.keyframe_insert("rotation_quaternion", frame=f)
    return worst

def plant_short(body, legs, frames):
    """Short legs without a knee: the foot stays exactly planted, the leg turns towards it and slides into the belly fur when the body ducks. legs = [(leg Part, foot Part)]."""
    sc = bpy.context.scene
    for f in range(1, frames + 2):
        sc.frame_set(f if f <= frames else 1); bpy.context.view_layer.update(); B = body.obj.matrix_world.copy(); R = B.to_3x3().normalized()
        for a, b in legs:
            r = b.pivot - a.pivot; L = R.transposed() @ r.rotation_difference(b.pivot - B @ (a.pivot - body.pivot)).to_matrix(); W = R @ L; a.obj.rotation_euler = L.to_euler('XYZ'); a.obj.location = B.inverted() @ (b.pivot - W @ r); b.obj.rotation_euler = W.transposed().to_euler('XYZ')
            for o, p in ((a.obj, "rotation_euler"), (a.obj, "location"), (b.obj, "rotation_euler")): o.keyframe_insert(p, frame=f)
