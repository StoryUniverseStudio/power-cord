"""Builds the Power cord node group: a round cord with a three-pin North American plug. Imported by the other scripts."""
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
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b) if hasattr(a, "links") else self.put(a, b)   # plain numbers work too
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else bool(v) if s.type == 'BOOLEAN' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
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
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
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
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def path(q, s, v, parts, start=0., stop=0.):
    """Bends a flat strip. `parts` is a list of (length, turn before it). s runs along it and v across it. `start` and `stop` are the angles of the end cuts."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; cos, sin, tan = (lambda a: q.m('COSINE', a)), (lambda a: q.m('SINE', a)), (lambda a: q.m('TANGENT', a)); px = py = 0.; way = 0.; nodes = [(0., 0.)]; dirs = []; used = [1.]
    for i, (l, turn) in enumerate(parts): way = add(way, turn) if i else 0.; dirs.append((cos(way), sin(way)) if i else (1., 0.)); px, py = add(px, mul(l, dirs[-1][0])), add(py, mul(l, dirs[-1][1])); nodes.append((px, py))
    used = [1.] + [q.gt(l, 1e-6) for l, _ in parts[1:]] + [0.]; M = [(tan(start), 1.)]
    for i in range(1, len(parts) + 1):
        d0 = dirs[i - 1]; end = (add(mul(d0[1], -1.), mul(d0[0], tan(stop))), add(d0[0], mul(d0[1], tan(stop))))
        if i == len(parts): M.append(end); continue
        d1 = dirs[i]; k = div(1., add(1., mul(d0[0], d1[0]), mul(d0[1], d1[1]))); M.append(tuple(q.sw(used[i], end[a], mul(add(*n), k)) for a, n in enumerate((((mul(d0[1], -1.)), mul(d1[1], -1.)), (d0[0], d1[0])))))
    x, y = mul(v, M[0][0]), mul(v, M[0][1]); before = 0.
    for i, (l, _) in enumerate(parts):
        t = mul(q.cl(div(sub(s, before), q.mx(l, 1e-6)), 0., 1.), used[i]); before = add(before, l); x = add(x, mul(t, add(sub(nodes[i + 1][0], nodes[i][0]), mul(v, sub(M[i + 1][0], M[i][0]))))); y = add(y, mul(t, add(sub(nodes[i + 1][1], nodes[i][1]), mul(v, sub(M[i + 1][1], M[i][1])))))
    return x, y


def lathe(q, shape, r, cols):   # a small turned piece on the Z axis. `shape` is a list of (radius, height), from the middle of the top round to the middle of the bottom
    rows = len(shape) - 1; gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; gr.inputs[2].default_value = rows + 1; q.L(q.add(cols, 1.), gr.inputs[3]); a, b, _ = q.sep(q.here()); i, j = q.m('ROUND', q.mul(q.add(a, .5), rows)), q.m('ROUND', q.mul(q.add(b, .5), cols)); w = q.mul(q.div(q.m('MODULO', j, cols), cols), 2 * math.pi); rr, h = q.mul(q.pick(i, *[c[0] for c in shape]), r), q.pick(i, *[c[1] for c in shape])
    m = q.move(gr.outputs[0], q.xyz(q.mul(rr, q.m('COSINE', w)), q.mul(rr, q.m('SINE', w)), h)); X, Y, Z = q.sep(q.here()); m = q.store(m, 'UVMap', q.xyz(q.add(X, Z), Y, 0.), 'FLOAT2', 'CORNER'); md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-7; q.L(m, md.inputs[0]); return md.outputs[0]


def place(q, points, piece, turn=None):
    n = q.N('GeometryNodeInstanceOnPoints'); q.L(points, n.inputs['Points']); q.L(piece, n.inputs['Instance'])
    if turn is not None: e = q.N('FunctionNodeEulerToRotation'); q.L(turn, e.inputs[0]); q.L(e.outputs[0], n.inputs['Rotation'])
    r = q.N('GeometryNodeRealizeInstances'); q.L(n.outputs[0], r.inputs[0]); return r.outputs[0]


def levels(q, menu): q.lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); menu.default_value = 'Hero'; return (lambda *v: q.pick(q.lvl, *v)), q.pick(q.lvl, 1., 1., 0.)
DETAIL = 'Hero for close-ups, Standard for a few metres away, Background for filling a scene'


def tube(q, curve, r, sides, caps=True):   # a round wire along a curve
    c = q.N('GeometryNodeCurvePrimitiveCircle'); c.inputs['Radius'].default_value = 1.; q.L(sides, c.inputs['Resolution']); n = q.N('GeometryNodeSetCurveNormal'); n.inputs['Mode'].default_value = 'Minimum Twist'; q.L(curve, n.inputs[0]); far = q.N('GeometryNodeSplineParameter').outputs['Length']; path, A = q.keep(n.outputs[0], dict(s=far)); prof, P = q.keep(c.outputs[0], dict(v=q.N('GeometryNodeSplineParameter').outputs['Factor']))
    m = q.N('GeometryNodeCurveToMesh'); q.L(path, m.inputs['Curve']); q.L(prof, m.inputs['Profile Curve']); q.put(r, m.inputs['Scale']); m.inputs['Fill Caps'].default_value = caps; v = q.ab(q.sub(P['v'], .5)); return q.store(m.outputs[0], 'UVMap', q.xyz(A['s'], q.mul(v, r, 6.2832), 0.), 'FLOAT2', 'CORNER')


def points(q, count, x, y, z, make):   # a line through `count` places. `make` turns the number of each place into a position
    n = q.N('GeometryNodeMeshLine'); n.inputs['Offset'].default_value = (.001, 0., 0.); q.L(count, n.inputs['Count']) if hasattr(count, 'links') else n.inputs['Count'].__setattr__('default_value', int(count)); c = q.N('GeometryNodeMeshToCurve'); q.L(q.move(n.outputs[0], q.xyz(*make(q.index()))), c.inputs[0]); return c.outputs[0]


def rubbed(q, geo, amount):   # how worn each point is, for materials that show it
    X, Y, Z = q.sep(q.here()); return q.store(geo, 'wear', q.cl(q.mul(q.ease(q.noise((X, Y, Z), 45., 3.), .15, .9), amount)))


def smooth(q, pts, steps):   # a smooth curve through a short list of places
    c = points(q, len(pts), 0, 0, 0, lambda i: [q.pick(i, *[p[a] for p in pts]) for a in range(3)]); t = q.N('GeometryNodeCurveSplineType', spline_type='CATMULL_ROM'); q.L(c, t.inputs[0]); r = q.N('GeometryNodeSetSplineResolution'); q.L(t.outputs[0], r.inputs[0]); r.inputs['Resolution'].default_value = 16; s = q.N('GeometryNodeResampleCurve'); q.L(r.outputs[0], s.inputs[0]); q.L(steps, s.inputs['Count']); return s.outputs[0]


def build():
    g, I, S = group('Power cord'); route = S(None, 'Route', 'Menu', tip='Straight, down to the floor, down and up to a wall socket, or along this object\'s own curve'); plug = S(None, 'Plug', 'Menu', tip='At the far end. The flat kinds sit close to the wall'); first = S(None, 'Start', 'Menu', tip='What is on the near end'); S(None, 'Length', 'Float', 1.8, .1, 20., 'DISTANCE', 'For a straight cord'); S(None, 'Drop', 'Float', .15, .02, 3., 'DISTANCE', 'From the start of the cord down to the floor'); S(None, 'Reach', 'Float', .60, -5., 5., 'DISTANCE', 'Along X to the plug. Less than 0 goes the other way'); S(None, 'Wall', 'Float', .10, .06, 3., 'DISTANCE', 'Along Y to the wall'); S(None, 'Socket height', 'Float', .35, .15, 2., 'DISTANCE'); S(None, 'Thickness', 'Float', .0068, .004, .012, 'DISTANCE'); S(None, 'Slack', 'Float', .5, 0., 1., 'FACTOR', 'Bends in the part on the floor')
    S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); [S(None, n, 'Material') for n in ('Cover', 'Metal')]; menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); way = q.choose('Route', ('Straight', 'Floor', 'Socket', 'Curve')); route.default_value = 'Straight'; flat = q.choose('Plug', ('Straight', 'Flat', 'Two pin', 'None')); plug.default_value = 'Flat'; near_end = q.choose('Start', ('Plain', 'Round plug', 'Appliance')); first.default_value = 'Plain'; r = mul(gi['Thickness'], .5); d, X_, Y_, up = gi['Drop'], gi['Reach'], gi['Wall'], gi['Socket height']; loose = mul(gi['Slack'], q.mn(Y_, .30)); f = add(r, .0002); s = sub(mul(q.gt(X_, 0.), 2.), 1.); wob = lambda i: mul(q.rnd(i, -.35, .35), loose)
    straight = smooth(q, [(0., 0., 0.), (mul(gi['Length'], .33), 0., 0.), (mul(gi['Length'], .67), 0., 0.), (gi['Length'], 0., 0.)], 4.); n = fine(240., 70., 24.); mz = lambda k: sub(mul(d, k), d); near = mul(s, q.mn(q.ab(X_), .12))
    start = [(0., 0., 0.), (0., .022, -.004), (mul(near, .08), mul(q.mn(Y_, .10), .52), mz(.62)), (mul(near, .22), mul(q.mn(Y_, .10), .50), mz(.22)), (mul(near, .55), mul(q.mn(Y_, .10), .46), add(mz(0.), f)), (add(near, 0.), mul(q.mn(Y_, .10), .52), add(mz(0.), f))]; run = [(add(near, mul(sub(X_, near), t)), add(mul(Y_, .5), wob(k)), add(mz(0.), f)) for t, k in ((.35, 30), (.65, 31))]
    lie = add(mz(0.), .0142); floor = smooth(q, start + run + [(sub(X_, mul(s, .09)), mul(Y_, .5), add(mz(0.), f)), (X_, mul(Y_, .5), lie)], n); wall = sub(Y_, .0145); socket = smooth(q, start + run + [(sub(X_, mul(s, .05)), mul(Y_, .62), add(mz(0.), f)), (X_, sub(Y_, .035), add(mz(0.), .035)), (X_, sub(Y_, .020), add(mz(0.), mul(up, .45))), (X_, wall, add(mz(0.), sub(up, .075))), (X_, wall, add(mz(0.), sub(up, .040)))], n)
    X, Y, Z = q.sep(q.here()); floor, socket = [q.move(c, q.xyz(X, Y, q.mx(Z, add(mz(0.), f)))) for c in (floor, socket)]   # never through the floor
    dom = q.N('GeometryNodeAttributeDomainSize', component='CURVE'); q.L(gi['Geometry'], dom.inputs[0]); hold = q.gt(dom.outputs['Point Count'], 1.); own = q.N('GeometryNodeResampleCurve'); own.inputs['Mode'].default_value = 'Length'; q.L(gi['Geometry'], own.inputs[0]); q.L(fine(.004, .008, .03), own.inputs['Length']); curve = swap(q, q.gt(way, .5), straight, swap(q, q.gt(way, 1.5), floor, swap(q, mul(q.gt(way, 2.5), hold), socket, own.outputs[0])))
    cord = q.paint(tube(q, curve, r, fine(20., 9., 5.)), 'Cover')
    # the plug, with the cord coming in along Z from below. A flat one has its pins along Y, a straight one along Z
    def block(size, at, rr, squeeze=None):
        geo, C = slab(q, *size, rr, (.004, .004, .004)); x, y, z = C['pos']
        if squeeze: k = squeeze(div(z, size[2])); x, y = mul(x, k), mul(y, k)
        geo, K = q.keep(geo, dict(u=C['x'], v=add(C['y'], C['z']))); geo = q.move(geo, q.xyz(*(add(a, p) for a, p in zip(at, (x, y, z))))); return q.store(geo, 'UVMap', q.xyz(K['u'], K['v'], 0.), 'FLOAT2', 'CORNER')
    neck = lathe(q, [(0., .012), (1.55, .012), (1.55, .002)] + [v for k in range(5) for v in ((1.46 - .06 * k, .001 - .0052 * k), (1.18, .0004 - .0052 * k), (1.18, -.0018 - .0052 * k), (1.42 - .06 * k, -.0026 - .0052 * k))] + [(1.06, -.027), (0., -.027)], r, fine(28., 14., 6.)); shape = lambda t: add(.80, mul(q.ease(t, -.5, -.05), .20))
    grip = block((.0245, .0245, .034), (0., 0., .026), .005, shape); wide = block((.0265, .0205, .036), (0., .002, .026), .0055, shape); face = block((.0275, .0275, .004), (0., 0., .0425), .0015); face2 = block((.0275, .004, .032), (0., .0125, .0262), .0015)
    def pins(axis, earth=True):   # two blades and the longer round earth pin, in millimetres from the face
        at = lambda x, h, out: (mm(x), mm(h), add(.0445, mm(out))) if axis == 'z' else (mm(x), add(.0145, mm(out)), add(.0262, mm(h))); size = lambda a, b, c: (a, b, c) if axis == 'z' else (a, c, b); mm = lambda v: v * .001; low = 3.2; blades = [block(size(.00152, .0063, .0165), at(x, low, 8.0), .0004) for x in (-6.35, 6.35)]; rod = lathe(q, [(0., .0200), (.45, .0198), (.80, .0180), (1., .0150), (1., -.0005), (0., -.0005)], .0024, fine(28., 14., 6.)); X, Y, Z = q.sep(q.here()); u, v = X, Y; h = mm(low - 11.9)
        return join(q, *blades) if not earth else join(q, *blades, q.move(rod, q.xyz(X, add(Y, h), add(.0445, Z)) if axis == 'z' else q.xyz(X, add(.0145, Z), add(.0262, h, mul(Y, -1.)))))
    one = join(q, q.paint(join(q, neck, grip, face), 'Cover'), q.paint(pins('z'), 'Metal')); two = join(q, q.paint(join(q, neck, wide, face2), 'Cover'), q.paint(pins('y'), 'Metal')); end = swap(q, q.gt(flat, .5), one, two); slim = block((.0250, .0165, .025), (0., .0010, .0232), .0050, lambda t: add(.86, mul(q.ease(t, -.5, .1), .14))); face3 = block((.0262, .0040, .024), (0., .0110, .0240), .0015)
    three = join(q, q.paint(join(q, neck, slim, face3), 'Cover'), q.paint(q.move(pins('y', False), q.vm('ADD', q.here(), (0., -.0016, 0.))), 'Metal')); end = swap(q, q.gt(flat, 2.5), swap(q, q.gt(flat, 1.5), end, three), None)
    grip = lathe(q, [(0., .0160), (.95, .0160), (1., .0152), (1., -.0050), (.86, -.0058), (.58, -.0120), (0., -.0120)], .0048, fine(40., 20., 8.)); sleeve = lathe(q, [(0., .0160), (.40, .0160), (.40, .0255), (.92, .0260), (1., .0254), (1., .0140), (0., .0140)], .00275, fine(40., 20., 8.)); round_ = join(q, q.paint(grip, 'Cover'), q.paint(sleeve, 'Metal')); square = q.paint(join(q, neck, block((.0195, .0115, .030), (0., 0., .022), .0030, shape)), 'Cover'); begin = swap(q, q.gt(near_end, .5), None, swap(q, q.gt(near_end, 1.5), round_, square))
    sc = q.N('GeometryNodeSampleCurve', mode='FACTOR'); q.L(curve, sc.inputs['Curves']); sc.inputs['Factor'].default_value = 1.; ax = q.N('FunctionNodeAxesToRotation', primary_axis='Z', secondary_axis='Y'); q.L(sc.outputs['Tangent'], ax.inputs[0]); steep = q.gt(q.ab(q.sep(sc.outputs['Tangent'])[1]), .9); q.L(q.xyz(steep, sub(1., steep), 0.), ax.inputs[1]); tr = q.N('GeometryNodeTransform'); q.L(end, tr.inputs[0]); q.L(sc.outputs['Position'], tr.inputs['Translation']); q.L(ax.outputs[0], tr.inputs['Rotation'])
    s0 = q.N('GeometryNodeSampleCurve', mode='FACTOR'); q.L(curve, s0.inputs['Curves']); s0.inputs['Factor'].default_value = 0.; a0 = q.N('FunctionNodeAxesToRotation', primary_axis='Z', secondary_axis='Y'); back = q.vm('SCALE', s0.outputs['Tangent'], scale=-1.); q.L(back, a0.inputs[0]); a0.inputs[1].default_value = (0., 0., 1.); t0 = q.N('GeometryNodeTransform'); q.L(begin, t0.inputs[0]); q.L(s0.outputs['Position'], t0.inputs['Translation']); q.L(a0.outputs[0], t0.inputs['Rotation'])
    geo = rubbed(q, join(q, cord, tr.outputs[0], t0.outputs[0]), gi['Edge wear']); q.finish(geo, 1., .62); return g
