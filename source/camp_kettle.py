"""Builds the Camp kettle node group: a sheet metal kettle with a rolled rim, riveted ears and a wire handle. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v




TAU = 6.283185307


def lathe(q, secs, cols):
    """A profile spun round Z. secs is a list of (rows, radius, height), where radius and height are functions of p, from 0 to 1 along that piece."""
    m, add, sub, mul, div = q.m, q.add, q.sub, q.mul, q.div; starts = [0.]
    for n, *_ in secs: starts.append(add(starts[-1], n))
    rows = starts[-1]; gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(add(rows, 1.), gr.inputs[2]); q.L(add(cols, 1.), gr.inputs[3])
    x, y, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i = m('ROUND', mul(add(x, .5), rows)); a = mul(div(m('ROUND', mul(add(y, .5), cols)), cols), TAU)
    k = add(*[q.gt(i, add(s, .5)) for s in starts[1:-1]]); p = q.cl(div(sub(i, q.pick(k, *starts[:-1])), q.pick(k, *[n for n, *_ in secs])))
    fl = q.N('GeometryNodeFlipFaces'); q.L(gr.outputs[0], fl.inputs[0])   # so that they face outwards
    return q.keep(fl.outputs[0], dict(r=q.pick(k, *[f(p) for _, f, _ in secs]), z=q.pick(k, *[f(p) for _, _, f in secs]), a=a, k=k, p=p))


def weld(q, geo, d=2e-6): n = q.N('GeometryNodeMergeByDistance'); q.L(geo, n.inputs[0]); n.inputs['Distance'].default_value = d; return n.outputs[0]


def join(q, *geo): j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def tube(q, count, pos, rad, sides, squash=None, corner=0.):
    """A solid bar along a path. pos and rad are functions of f, from 0 to 1 along it. Returns the mesh, the distance along and the turn around."""
    ln = q.N('GeometryNodeCurvePrimitiveLine'); rs = q.N('GeometryNodeResampleCurve'); q.L(ln.outputs[0], rs.inputs[0]); q.L(count, rs.inputs['Count']); f = q.N('GeometryNodeSplineParameter').outputs['Factor']
    geo = q.move(rs.outputs[0], q.xyz(*pos(f))); nm = q.N('GeometryNodeSetCurveNormal'); nm.inputs['Mode'].default_value = 'Minimum Twist'; q.L(geo, nm.inputs[0]); sp = q.N('GeometryNodeSplineParameter'); ax = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    geo, C = q.keep(nm.outputs[0], dict(f=sp.outputs['Factor'], s=sp.outputs['Length'], r=rad(sp.outputs['Factor']), ax=ax[0], ay=ax[1], az=ax[2]))
    ci = q.N('GeometryNodeCurvePrimitiveCircle'); ci.inputs['Radius'].default_value = 1.; q.L(sides, ci.inputs['Resolution']); prof = ci.outputs[0]
    if squash is not None: here = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); b = q.mx(q.ab(here[0]), q.ab(here[1])); g = q.sw(corner, 1., q.mn(q.div(1., b), 1.24)); prof = q.move(prof, q.xyz(q.mul(here[0], g), q.mul(here[1], g, squash), 0.))
    pr, P = q.keep(prof, dict(v=q.N('GeometryNodeSplineParameter').outputs['Factor'])); cm = q.N('GeometryNodeCurveToMesh'); q.L(geo, cm.inputs['Curve']); q.L(pr, cm.inputs['Profile Curve']); cm.inputs['Fill Caps'].default_value = True; q.L(C['r'], cm.inputs['Scale']); return cm.outputs[0], C, P['v']


def turn_x(q, geo, angle, z):   # turns a piece about a line along X at this height
    x, y, h = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); h = q.sub(h, z); c, s = q.m('COSINE', angle), q.m('SINE', angle); return q.move(geo, q.xyz(x, q.sub(q.mul(y, c), q.mul(h, s)), q.add(z, q.mul(y, s), q.mul(h, c))))


def bail(q, lvl, A, top, z, wire, g, across, tail, plane):
    """A wire handle: an arch, then a hook at each end that turns in through a hole. plane is 'X' if the hole faces sideways, 'Y' if it faces forwards."""
    m, add, sub, mul, div = q.m, q.add, q.sub, q.mul, q.div; H = 1.5707963; arch = mul(add(A, top), 1.5707963 * .5 * 1.05); L = (arch, mul(g, H), across, mul(g, H), tail); half = add(*L)
    def pos(f):
        c = sub(mul(f, 2.), 1.); side = q.sw(q.lt(c, 0.), 1., -1.); d = mul(q.ab(c), half); at = 0.; t = []
        for l in L: t.append(q.cl(div(sub(d, at), q.mx(l, 1e-6)))); at = add(at, l)
        ph = mul(t[0], H); a1, a2 = mul(t[1], H), mul(t[2 + 1], H); inn = add(mul(g, sub(1., m('COSINE', a1))), mul(across, t[2]), mul(g, m('SINE', a2))); h = add(mul(top, m('COSINE', ph)), mul(g, sub(1., m('SINE', a1))), mul(g, sub(1., m('COSINE', a2))), mul(tail, t[4])); r = mul(A, m('SINE', ph))
        off = mul(add(g, mul(across, .5)), 1.); return (mul(side, sub(r, inn)), 0., add(z, h)) if plane == 'X' else (mul(side, r), sub(off, inn), add(z, h))
    ends = lambda f: q.ease(q.mn(f, sub(1., f)), -.006, .012)
    geo, C, v = tube(q, q.pick(lvl, 420., 72., 29.), pos, lambda f: mul(wire, .5, add(.45, mul(.55, ends(f)))), q.pick(lvl, 24., 8., 4.)); return geo, C, v


def shape_id(q, geo, C, v, wire): return q.store(geo, 'UVMap', q.xyz(C['s'], q.mul(v, wire, 3.14159), 0.), 'FLOAT2', 'CORNER')


def knob(q, lvl, at, size, high):   # a rivet head or foot of a loop
    s = q.N('GeometryNodeMeshUVSphere'); q.L(q.pick(lvl, 28., 10., 5.), s.inputs[0]); q.L(q.pick(lvl, 14., 6., 3.), s.inputs[1]); s.inputs[2].default_value = 1.; p = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); return q.move(s.outputs[0], q.xyz(q.add(at[0], q.mul(p[0], high)), q.add(at[1], q.mul(p[1], size)), q.add(at[2], q.mul(p[2], size))))


def flat_uv(q, geo): p = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); return q.store(geo, 'UVMap', q.xyz(p[1], q.add(p[2], p[0]), 0.), 'FLOAT2', 'CORNER')

def build():
    g, I, S = group('Camp kettle')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .18, .04, 1, 'DISTANCE', 'Across the top, outside'); S(p, 'Height', 'Float', .20, .04, 1, 'DISTANCE', 'To the rim, without the handle'); S(p, 'Taper', 'Float', .06, 0, .5, 'FACTOR', 'How much narrower the bottom is'); S(p, 'Sheet thickness', 'Float', .0009, .0003, .01, 'DISTANCE'); S(p, 'Rim', 'Float', .0042, .001, .03, 'DISTANCE', 'The edge, rolled over a wire')
    p = I.new_panel('Handle'); S(p, 'Handle angle', 'Float', 0., -1.75, 1.75, 'ANGLE', '0 is upright, for hanging. About 95 degrees rests on the rim'); S(p, 'Handle height', 'Float', .11, .02, 1, 'DISTANCE', 'Above the ears'); S(p, 'Wire', 'Float', .0042, .001, .03, 'DISTANCE', 'Thickness of the handle')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different kettle for each number'); S(p, 'Dents', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Soot', 'Float', .6, 0, 1, 'FACTOR', 'Smoke black, from the bottom up'); S(p, 'Wear', 'Float', .5, 0, 1, 'FACTOR', 'Tin rubbed away on edges and dents'); S(p, 'Dirt', 'Float', .4, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material'); S(p, 'Handle metal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise, gauss = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise, q.gauss; cos, sin = lambda a: m('COSINE', a), lambda a: m('SINE', a)
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); H, T = gi['Height'], gi['Sheet thickness']; b = mul(gi['Rim'], .5); Rt = sub(mul(gi['Width'], .5), b); Rb = mul(Rt, sub(1., gi['Taper'])); f = mx(mul(T, 2.5), .003); top = sub(H, b); half = m('ARCSINE', div(mul(T, .5), b)); q90 = 1.5707963
    wall = lambda t, off: add(Rb, mul(sub(Rt, Rb), t), off); up = lambda t: add(f, mul(sub(sub(top, mul(b, cos(half))), f), t)); roll = lambda t: add(half, mul(sub(TAU, mul(half, 2.)), t)); fi = sub(f, T)
    secs = [(pick(lvl, 50., 5., 1.), lambda t: mul(sub(Rb, f), t), lambda t: 0.), (pick(lvl, 6., 2., 1.), lambda t: add(sub(Rb, f), mul(f, sin(mul(t, q90)))), lambda t: mul(f, sub(1., cos(mul(t, q90))))), (pick(lvl, 230., 14., 1.), lambda t: wall(t, 0.), up),
        (pick(lvl, 18., 6., 2.), lambda t: add(sub(Rt, mul(T, .5)), mul(b, sin(roll(t)))), lambda t: sub(top, mul(b, cos(roll(t))))), (pick(lvl, 230., 14., 1.), lambda t: wall(sub(1., t), mul(T, -1.)), lambda t: up(sub(1., t))), (pick(lvl, 6., 2., 1.), lambda t: add(sub(Rb, f), mul(fi, cos(mul(t, q90)))), lambda t: sub(f, mul(fi, sin(mul(t, q90))))), (pick(lvl, 50., 5., 1.), lambda t: mul(sub(Rb, f), sub(1., t)), lambda t: T)]
    geo, C = lathe(q, secs, pick(lvl, 512., 48., 12.)); a, z, r, k = C['a'], C['z'], C['r'], C['k']; ca, sa = cos(a), sin(a); flat = q.gt(add(q.lt(k, .5), q.gt(k, 5.5)), .5); outer = q.lt(k, 2.5)
    # dents move both faces of the sheet together, so it keeps its thickness
    R = mul(gi['Width'], .5); here = (mul(ca, R), mul(sa, R), z); size = div(gi['Width'], .18); near = tuple(div(c, size) for c in here); rise = cl(div(z, H)); D = gi['Dents']; calm = mul(sub(1., gauss(div(sub(rise, 1.), .10))), .85); broad = noise(near, 11., 2., 3.); cell = q.cells(near, .072, .35); hit = mul(ease(sub(.42, cell), 0., .34), ease(noise(near, 9., 0., 9.), -.05, .45)); knock = mul(D, mid, add(mul(broad, .0022), mul(hit, -.0062), mul(noise(near, 46., 2., 5.), .0004, hero)), size, add(.15, calm))
    oval = mul(R, D, .014, cos(add(mul(a, 2.), q.rnd(12, 0., 6.)))); lap = mul(outer, mid, ease(sub(.028, q.ab(sub(a, 1.2))), 0., .006)); lap = mul(lap, T, 1.1); foot = mul(q.gt(k, .5), outer, mid, ease(sub(.0075, z), 0., .0012), .0011)
    pr = q.sw(flat, add(r, knock, oval, lap, foot), mul(r, add(1., div(add(mul(knock, .6), oval), R)))); sag = mul(D, mid, add(.0012, mul(noise((mul(ca, r), mul(sa, r), 0.), 26., 2., 15.), .0011)), sub(1., ease(div(r, Rb), .3, .95))); base = q.gt(add(flat, q.gt(mul(k, 1.), 4.5), q.lt(k, 1.5)), .5); geo = q.move(geo, q.xyz(mul(pr, ca), mul(pr, sa), add(z, mul(flat, sag, -1.), mul(D, mid, .0012, sin(add(mul(a, 3.), q.rnd(13, 0., 6.))), ease(rise, .6, 1.)))))
    fk = q.on_face(k); isbase = q.gt(add(q.lt(fk, .02), q.gt(fk, 5.4)), .5); turn = sub(a, 0.); geo = q.store(geo, 'UVMap', q.xyz(q.sw(isbase, mul(turn, R), mul(r, ca)), q.sw(isbase, add(z, mul(q.gt(k, 3.5), .23)), mul(r, sa)), 0.), 'FLOAT2', 'CORNER')
    patch = add(.5, mul(noise(near, 14., 5., 21.), .5)); full = cl(mul(gi['Soot'], 2.5)); smoke = mul(full, outer, cl(mul(1.5, sub(mul(gi['Soot'], 1.75), add(mul(rise, 1.25), mul(sub(patch, .5), .9)))))); smoke = mx(smoke, mul(full, q.lt(k, 1.5))); rubbed = cl(add(mul(q.gt(k, 2.5), q.lt(k, 3.5), .55), mul(hit, .5), mul(ease(patch, .72, .95), .5), mul(lap, 250.))); inside = q.gt(k, 3.5)
    geo = weld(q, geo)
    for n, v in dict(soot=smoke, wear=mul(gi['Wear'], rubbed), grime=cl(mul(gi['Dirt'], add(mul(outer, ease(sub(.02, z), 0., .02), .5), mul(ease(patch, .45, .8), .45), mul(inside, sub(1., rise), .5)))), cavity=mul(mid, outer, gauss(div(sub(z, .0088), .0011)), .8)).items(): geo = q.store(geo, n, v)
    body = q.paint(geo, 'Metal')
    # ears: a tab with a hole, bent to the side of the kettle and held by two rivets
    hole = mul(gi['Wire'], .95); w = add(hole, .0052); zh = add(H, hole, .0035); drop = .034; th = .0018; Xe = add(Rt, b, th, .0002); ears = []
    for side in (1., -1.):
        ns = 20; na = pick(lvl, 120., 32., 12.); gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(add(na, 1.), gr.inputs[2]); gr.inputs[3].default_value = ns + 1; x, y, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); an = mul(div(m('ROUND', mul(add(x, .5), na)), na), TAU); j = m('MODULO', m('ROUND', mul(add(y, .5), float(ns))), float(ns)); c, s = cos(an), sin(an)
        far = q.sw(q.lt(s, 0.), w, mn(div(w, mx(q.ab(c), 1e-4)), div(drop, mx(mul(s, -1.), 1e-4)))); far = q.sw(q.lt(s, 0.), far, mn(far, add(mul(w, .55), mul(drop, .87)))); bv = .0004
        fl = lambda u: add(add(hole, bv), mul(sub(sub(far, bv), add(hole, bv)), u)); us = [0., .1, .25, .42, .6, .78, .92, 1.]; rr = pick(j, hole, *[fl(u) for u in us], far, far, *[fl(u) for u in us[::-1]], hole); t = pick(j, th * .5 - bv, *[th * .5] * 8, th * .5 - bv, bv - th * .5, *[-th * .5] * 8, bv - th * .5); yy, zz = mul(rr, c), add(zh, mul(rr, s)); xx = sub(m('SQRT', mx(sub(mul(Xe, Xe), mul(yy, yy)), 1e-6)), mul(sub(b, mul(T, .2)), ease(sub(sub(H, mul(b, 2.5)), zz), 0., .006))); lean = mul(sub(Rt, Rb), div(sub(zz, H), H), q.lt(zz, H))
        ff = q.N('GeometryNodeFlipFaces'); q.L(gr.outputs[0], ff.inputs[0]); e = q.move(ff.outputs[0], q.xyz(mul(add(xx, t, lean), side), mul(yy, side), zz)); ears.append(weld(q, flat_uv(q, e)))
        for zr, yr in ((-.013, 0.), (-.024, 0.)): ears.append(flat_uv(q, knob(q, lvl, (mul(add(Rt, th * 1.45, mul(sub(Rt, Rb), div(zr, H))), side), yr, add(H, zr)), .0034, .0014)))
    geo = join(q, *ears); hz = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); e = noise(hz, 60., 4., 27.)
    for n, v in dict(soot=mul(gi['Soot'], ease(e, .0, .8), .7), wear=mul(gi['Wear'], .45), grime=mul(gi['Dirt'], ease(e, -.2, .6), .6)).items(): geo = q.store(geo, n, v)
    ears = q.paint(geo, 'Metal')
    geo, B, v = bail(q, lvl, add(Xe, .0068), gi['Handle height'], add(zh, sub(hole, mul(gi['Wire'], .5))), gi['Wire'], .0048, .004, .009, 'X'); geo = shape_id(q, geo, B, v, gi['Wire']); hz = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); wob = mul(D, mid, noise((hz[0], 0., 0.), 14., 1., 33.), .0022, ease(sub(hz[2], zh), .005, .04)); geo = q.move(geo, q.xyz(hz[0], add(hz[1], wob), hz[2])); hz = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    for n, v in dict(soot=mul(gi['Soot'], ease(noise(hz, 40., 3., 37.), -.1, .6), .6), wear=mul(gi['Wear'], ease(sub(hz[2], add(zh, mul(gi['Handle height'], .75))), 0., .02), .8), grime=mul(gi['Dirt'], .3)).items(): geo = q.store(geo, n, v)
    hand = q.paint(turn_x(q, geo, gi['Handle angle'], zh), 'Handle metal'); q.finish(join(q, body, ears, hand), q.gt(H, 0.), .9); menu.default_value = 'Hero'; return g
