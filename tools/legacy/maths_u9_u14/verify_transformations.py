#!/usr/bin/env python3
"""Check every transformation stated on transformations.html by doing it in code.

Run from anywhere:  python3 tools/legacy/maths_u9_u14/verify_transformations.py
No third-party imports. Any failed check prints what it was checking.

What it does
  1. Reads the page's geo-data block (the single source of every figure and machine puzzle) and recomputes every
     drawn image, checks it fits its grid, and — for every figure where the student has to name the move — checks
     that exactly ONE transformation in the unit (translations, reflections in x = k, y = k on half-squares, y = ±x,
     rotations of 90/180/270 about half-integer centres) maps the object onto the image.
  2. Checks every image, vector, mirror line and centre written in the questions, lessons, ladder, drill, videos
     and puzzle texts: the transformation is applied to the stated object and every stated image coordinate must
     appear in that item's own text (not just somewhere on the page).
  3. Checks both machines' puzzles: solvable with the tool's own controls, never solved by the parked start state,
     and the "two reflections" puzzle texts really compose to the target.
  4. Checks the counts: 15 questions worth 30, six lessons, six videos, 40 ladder problems, 10 per tier in order.
"""
import json, os, re, sys
from fractions import Fraction as F
from itertools import product

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PAGE = open(os.path.join(ROOT, 'transformations.html'), encoding='utf-8').read()
GEO = json.loads(re.search(r'<script type="application/json" id="geo-data">(.*?)</script>', PAGE, re.S).group(1))

FAILS, CHECKS = [], [0]
def check(cond, what):
    CHECKS[0] += 1
    if not cond:
        FAILS.append(what)

# ---------------------------------------------------------------------------------------------------------------
# geometry: the same tiny language as the page
# ---------------------------------------------------------------------------------------------------------------
def parse(tf):
    tf = tf.replace(' ', '')
    if tf in ('D', 'E'): return (tf,)
    m = re.fullmatch(r'([TXYR])\((.*)\)', tf)
    k, a = m.group(1), m.group(2).split(',')
    if k == 'R': return ('R', F(a[0]), F(a[1]), int(a[2]), a[3])
    return (k,) + tuple(F(x) for x in a)

def ap(tf, p):
    t = parse(tf) if isinstance(tf, str) else tf
    x, y = F(p[0]), F(p[1])
    k = t[0]
    if k == 'T': return (x + t[1], y + t[2])
    if k == 'X': return (2 * t[1] - x, y)
    if k == 'Y': return (x, 2 * t[1] - y)
    if k == 'D': return (y, x)
    if k == 'E': return (-y, -x)
    cx, cy, ang, d = t[1:]
    u, v = x - cx, y - cy
    q = (ang // 90) % 4
    if d == 'cw': q = (4 - q) % 4
    for _ in range(q): u, v = -v, u
    return (u + cx, v + cy)

def img(tf, pts): return [ap(tf, p) for p in pts]
def comp(*tfs):
    def g(p):
        for t in tfs: p = ap(t, p)
        return p
    return g
def S(pts): return frozenset((F(a), F(b)) for a, b in pts)
def same(P, Q): return S(P) == S(Q)

def family():
    out = []
    for a, b in product(range(-14, 15), repeat=2):
        if a or b: out.append('T(%d,%d)' % (a, b))
    halves = [F(i, 2) for i in range(-20, 21)]
    for h in halves: out += ['X(%s)' % h, 'Y(%s)' % h]
    out += ['D', 'E']
    for cx, cy in product(halves, repeat=2):
        out += ['R(%s,%s,90,cw)' % (cx, cy), 'R(%s,%s,90,acw)' % (cx, cy), 'R(%s,%s,180,cw)' % (cx, cy)]
    return out
FAM = family()
def solutions(obj, im):
    return [t for t in FAM if same(img(t, obj), im)]
def canon(tf):
    """One name per transformation: 270 cw -> 90 acw, 180 always 'cw', halves as Fractions."""
    t = parse(tf)
    if t[0] == 'R':
        cx, cy, ang, d = t[1:]
        q = (ang // 90) % 4
        if d == 'cw': q = (4 - q) % 4          # quarter turns anticlockwise
        return ('R', cx, cy, q)
    return t

def n(v):
    v = F(v)
    s = str(v.numerator) if v.denominator == 1 else ('%g' % float(v))
    return s.replace('-', '−')
def fp(p): return '(%s, %s)' % (n(p[0]), n(p[1]))
def fcv(a, b): return 'cv(%s,%s)' % (a, b)
def signed_area(P):
    return sum(F(P[i][0]) * F(P[(i + 1) % len(P)][1]) - F(P[(i + 1) % len(P)][0]) * F(P[i][1]) for i in range(len(P)))

# ---------------------------------------------------------------------------------------------------------------
# page blocks: the text of one entry, from a unique marker to the start of the next entry
# ---------------------------------------------------------------------------------------------------------------
def block(marker):
    i = PAGE.find(marker)
    assert i >= 0 and PAGE.find(marker, i + 1) < 0, 'marker not unique or missing: ' + marker
    ends = [j for j in (PAGE.find('\n {', i + 1), PAGE.find('\n];', i + 1)) if j > 0]
    return PAGE[i:min(ends)]
def array(marker):
    i = PAGE.find(marker); assert i >= 0, marker
    return PAGE[i:PAGE.find('\n];', i)]
def compact(s): return s.replace(' ', '')
def says(marker, *snips):
    b = block(marker)
    for s in snips:
        check(s in b or (s.startswith('cv(') and compact(s) in compact(b)), '%s: text %r not found' % (marker, s))

def claim(marker, obj, tf, image, label=''):
    """Apply tf to obj, compare with the stated image, and require every stated image point in the item's text."""
    got = img(tf, obj)
    check(got == [(F(a), F(b)) for a, b in image], '%s %s: %s of %s is %s, page says %s' %
          (marker, label, tf, [fp(p) for p in obj], [fp(p) for p in got], [fp(p) for p in image]))
    says(marker, *[fp(p) for p in image])

def describe(marker, obj, im, tf, *snips):
    """A 'describe fully' answer: tf maps obj onto im, it is the ONLY move in the unit that does, and the text says it."""
    check(same(img(tf, obj), im), '%s: %s does not map the object onto the image' % (marker, tf))
    sols = solutions(obj, im)
    check({canon(s) for s in sols} == {canon(tf)}, '%s: answer not unique, moves that work: %s' % (marker, sols))
    says(marker, *snips)

# ---------------------------------------------------------------------------------------------------------------
# 1. figures
# ---------------------------------------------------------------------------------------------------------------
def shapes(fid):
    F_ = GEO['figs'][fid]; out = []
    for s in F_['s']:
        out.append(img(s['tf'], out[s['of']]) if 'of' in s else [(F(a), F(b)) for a, b in s['p']])
    return out
def fig_tf(fid, k=1):
    return GEO['figs'][fid]['s'][k]['tf']

for fid, F_ in GEO['figs'].items():
    x0, x1, y0, y1 = F_['g']
    for k, P in enumerate(shapes(fid)):
        check(all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in P), 'figure %s shape %d runs off its grid' % (fid, k))
    for c in F_.get('c', []):
        check(x0 <= c[0] <= x1 and y0 <= c[1] <= y1, 'figure %s centre off grid' % fid)
    for s in F_['s']:
        if 'v' in s: check(len(s['v']) == len(s['p']), 'figure %s: vertex labels do not match corners' % fid)
        if 'lp' in s: check(x0 <= s['lp'][0] <= x1 and y0 <= s['lp'][1] <= y1, 'figure %s label off grid' % fid)
    for m in F_.get('m', []):
        t = parse(m)
        if t[0] == 'X': check(x0 <= t[1] <= x1, 'figure %s mirror off grid' % fid)
        if t[0] == 'Y': check(y0 <= t[1] <= y1, 'figure %s mirror off grid' % fid)

# every two-shape figure where the student names the move has a unique answer
for fid in ('q5', 'q9', 'q14', 's9', 'e5', 'e6', 'x1', 'x8', 'x9', 'l6'):
    A, B = shapes(fid)[:2]
    sols = solutions(A, B)
    check({canon(s) for s in sols} == {canon(fig_tf(fid))}, 'figure %s: not a unique transformation: %s' % (fid, sols))
A, B, C, D = shapes('q11')
for X, tf in ((B, 'T(-6,2)'), (C, 'Y(-1)'), (D, 'R(0,0,180,cw)')):
    check({canon(s) for s in solutions(A, X)} == {canon(tf)}, 'q11 image not unique: ' + tf)

# ---------------------------------------------------------------------------------------------------------------
# 2. lessons
# ---------------------------------------------------------------------------------------------------------------
L1 = 't:"Where things are'
claim(L1, [(-3, 1), (-1, 1), (-1, 4)], 'R(0,0,180,cw)', [(3, -1), (1, -1), (1, -4)])
check(shapes('l1')[1] == img('R(0,0,180,cw)', [(-3, 1), (-1, 1), (-1, 4)]), 'l1 figure is not the worked example')
check(signed_area(shapes('l1')[0]) > 0 and signed_area(shapes('l1')[1]) > 0, 'l1: both triangles should run anticlockwise')
says(L1, 'A → B → C is anticlockwise', 'length 2', 'length 3')

L2 = 't:"Translation: the column vector"'
claim(L2, [(-4, 1), (-2, 1), (-4, 4)], 'T(5,-3)', [(1, -2), (3, -2), (1, 1)])
check(GEO['figs']['l2']['s'][1]['tf'] == 'T(5,-3)' and GEO['figs']['l2']['a'][0] == [[-4, 1], [1, -2]], 'l2 figure arrow')
check(ap('T(-5,5)', (2, -1)) == (-3, 4), 'L2 vector example')
check((2 + 3, 1 - 4) == (5, -3), 'L2 two translations add')
check(ap('T(-5,3)', (1, -2)) == (-4, 1), 'L2 way back')
says(L2, fcv(-5, 5), fcv(5, -5), fcv(5, -3), fcv(-5, 3), fcv(2, 1), fcv(3, -4))
for v in ((4, 1), (-4, -1), (3, 0), (0, 3), (3, 3)): says(L2, fcv(*v))
check((3 + 0, 0 + 3) == (3, 3), 'L2 demo')

L3 = 't:"Reflection in vertical and horizontal lines"'
claim(L3, [(1, 2), (4, 2), (1, 4)], 'X(-1)', [(-3, 2), (-6, 2), (-3, 4)], 'a')
claim(L3, [(1, 2), (4, 2), (1, 4)], 'Y(1)', [(1, 0), (4, 0), (1, -2)], 'b')
check(shapes('l3')[1] == img('X(-1)', [(1, 2), (4, 2), (1, 4)]), 'l3 figure')
check(2 * (-1) - 4 == -6, 'L3 formula check')

L4 = 't:"Diagonal mirrors'
check(ap('D', (5, 2)) == (2, 5) and ((5 + 2) / F(2), (2 + 5) / F(2)) == (F(7, 2), F(7, 2)), 'L4 y = x example')
check(ap('E', (5, 2)) == (-2, -5), 'L4 y = -x example')
says(L4, '(2, 5)', '(3.5, 3.5)', '(−2, −5)')
claim(L4, [(1, 3), (1, 5), (4, 5)], 'D', [(3, 1), (5, 1), (5, 4)])
describe(L4, [(-2, 3), (-1, 5), (-2, 5)], [(4, 3), (3, 5), (4, 5)], 'X(1)', '<strong>x = 1</strong>')
check(ap('X(1)', (-2, 3)) == (4, 3) and ap('X(1)', (-1, 5)) == (3, 5) and 2 * 1 - (-1) == 3, 'L4 worked 2')
check(ap('D', (4, 1)) == (1, 4), 'L4 demo fold')

L5 = 't:"Rotation: centre, angle, direction"'
claim(L5, [(2, 1), (4, 1), (2, 2)], 'R(1,-1,90,acw)', [(-1, 0), (-1, 2), (-2, 0)])
check(shapes('l5')[1] == img('R(1,-1,90,acw)', [(2, 1), (4, 1), (2, 2)]), 'l5 figure')
says(L5, '(1, 2)', '(−2, 1)', '(3, 2) → (−2, 3)', '(1, 3) → (−3, 1)')
check(ap('R(0,0,90,cw)', (1, 0)) == (0, -1) and ap('R(0,0,90,acw)', (1, 0)) == (0, 1), 'rule test point')

L6 = 't:"Describing fully'
o6, i6 = [(1, 1), (3, 1), (1, 2)], [(-2, 0), (-2, -2), (-1, 0)]
check(img('R(-1,2,90,cw)', o6) == [(F(a), F(b)) for a, b in i6], 'L6 corner pairing')
describe(L6, o6, i6, 'R(-1,2,90,cw)', 'Rotation, 90° clockwise, about (−1, 2)', fcv(2, -1), fcv(-1, -2), fcv(4, -1), fcv(-1, -4))
check(signed_area(o6) > 0 and signed_area(i6) > 0, 'L6: both should run anticlockwise')
P = [(2, 1), (3, 1), (2, 3), (0, 0), (-3, 5)]
check(all(comp('Y(1)', 'Y(3)')(p) == ap('T(0,4)', p) for p in P), 'L6 parallel mirrors y=1, y=3')
check(all(comp('X(2)', 'Y(0)')(p) == ap('R(2,0,180,cw)', p) for p in P), 'L6 perpendicular mirrors')
says(L6, fcv(0, 4), 'rotation of 180° about (2, 0)')

# ---------------------------------------------------------------------------------------------------------------
# 3. videos
# ---------------------------------------------------------------------------------------------------------------
V1 = '{t:"Translations"'
claim(V1, [(-2, 1), (0, 1), (0, 3)], 'T(4,-2)', [(2, -1), (4, -1), (4, 1)]); says(V1, fcv(4, -2), fcv(-4, 2))
V2 = '{t:"Reflections"'
check(ap('X(1)', (4, 3)) == (-2, 3) and ap('Y(-1)', (4, 3)) == (4, -5) and ap('D', (4, 3)) == (3, 4), 'video 2')
check(ap('Y(1)', (4, 3)) == (4, -1), 'video 2 named wrong answer is the y = 1 error')
says(V2, '(−2, 3)', '(4, −5)', '(3, 4)', '(4, −1)')
V3 = '{t:"Finding the mirror line'
check(ap('X(1)', (-3, 2)) == (5, 2) and ap('Y(0.5)', (2, 4)) == (2, -3), 'video 3'); says(V3, 'x = 1', 'y = 0.5')
claim('{t:"Rotations (Transformations', [(1, 1), (3, 1), (1, 2)], 'R(0,-1,90,cw)', [(2, -2), (2, -4), (3, -2)])
V6 = '{t:"Negative Enlargement'
t6 = [(2, 1), (3, 1), (2, 3)]
check([comp('X(-1)', 'Y(1)')(p) for p in t6] == [(-4, 1), (-5, 1), (-4, -1)], 'video 6 chain')
describe(V6, t6, [(-4, 1), (-5, 1), (-4, -1)], 'R(-1,1,180,cw)', 'Rotation 180° about (−1, 1)', '(−4, 1), (−5, 1), (−4, −1)')

# ---------------------------------------------------------------------------------------------------------------
# 4. drill
# ---------------------------------------------------------------------------------------------------------------
drill = re.findall(r'\{q:"(.*?)", a:(-?\d+)\}', array('const DRILL'))
expect = [(-3 + 5), (-1 - 4), (5 - 1), (-4 - (-7)), (-2 + 6) // 2, (2 - 6), 90, 360 - 90]
check(len(drill) == 8, 'drill should have 8 items')
check([int(a) for _, a in drill] == expect, 'drill answers %s vs %s' % ([a for _, a in drill], expect))

# ---------------------------------------------------------------------------------------------------------------
# 5. questions
# ---------------------------------------------------------------------------------------------------------------
def mcq(nq):
    b = block('{n:%d, lvl:' % nq)
    a = int(re.search(r'\], a:(\d)', b).group(1))
    o = re.search(r'o:\[(.*?)\], a:', b, re.S).group(1)
    return a, o
a1, o1 = mcq(1); check(a1 == 0 and compact(o1).startswith('cv(-3,2)'), 'Q1')
for nq, p, tf, ans, others in (
        (2, (5, -2), 'D', (-2, 5), [('E', (2, -5)), ('R(0,0,180,cw)', (-5, 2)), ('Y(0)', (5, 2))]),
        (3, (3, 1), 'R(0,0,90,cw)', (1, -3), [('R(0,0,90,acw)', (-1, 3)), ('R(0,0,180,cw)', (-3, -1)), ('Y(0)', (3, -1))]),
        (4, (4, 1), 'X(2)', (0, 1), [('Y(2)', (4, 3)), ('X(0)', (-4, 1))])):
    a, o = mcq(nq)
    opts = re.findall(r'"(\(.*?\))"', o)
    check(ap(tf, p) == ans and opts[a] == fp(ans), 'Q%d correct option' % nq)
    for t2, w in others:
        check(ap(t2, p) == w and fp(w) in opts, 'Q%d distractor %s' % (nq, t2))
check(((5 + -2) / F(2)) == F(3, 2), 'Q2 midpoint')
a5, o5 = mcq(5); A5, B5 = shapes('q5')
check(a5 == 1 and 'Reflection in the line y = x' in o5.split('","')[1] and fig_tf('q5') == 'D', 'Q5 answer is the drawn move')
check(ap('R(1,1,90,cw)', (4, 1)) == (1, -2) and (F(1), F(1)) in S(B5) and (F(1), F(1)) in S(A5), 'Q5 why')
for wrong in ('R(1,1,90,cw)', 'R(0,0,90,acw)', 'X(1)'):
    check(not same(img(wrong, A5), B5), 'Q5 distractor %s must be wrong' % wrong)
check(all(x <= 0 and y >= 0 for x, y in img('R(0,0,90,acw)', A5)), 'Q5 option C lands in the top-left quadrant')

claim('{n:6,', [(-5, 2), (-2, 2), (-2, 4)], 'T(6,-3)', [(1, -1), (4, -1), (4, 1)]); says('{n:6,', fcv(-6, 3))
claim('{n:7,', [(2, 3), (5, 3), (5, 1)], 'Y(-1)', [(2, -5), (5, -5), (5, -3)])
check(img('Y(0)', [(2, 3), (5, 3), (5, 1)]) == [(2, -3), (5, -3), (5, -1)], 'Q7 wrong-line partial'); says('{n:7,', '(2, −3), (5, −3), (5, −1)')
claim('{n:8,', [(2, 1), (4, 1), (4, 3)], 'R(1,0,180,cw)', [(0, -1), (-2, -1), (-2, -3)])
check(img('R(0,0,180,cw)', [(2, 1), (4, 1), (4, 3)]) == [(-2, -1), (-4, -1), (-4, -3)], 'Q8 wrong-centre partial'); says('{n:8,', '(−2, −1), (−4, −1), (−4, −3)')
A9, B9 = shapes('q9'); describe('{n:9,', A9, B9, 'X(1.5)', '<strong>x = 1.5</strong>'); check(ap('X(1.5)', (0, 1)) == (3, 1), 'Q9 pair')
check(ap('T(4,-3)', (-1, 2)) == (3, -1) and ap('T(-4,3)', (0, 4)) == (-4, 7) and ap('T(4,-3)', (0, 4)) == (4, 1), 'Q10')
says('{n:10,', fcv(4, -3), 'B(−4, 7)', '(4, 1)')

A11, B11, C11, D11 = shapes('q11')
check(A11 == [(1, 1), (4, 1), (1, 3)], 'Q11 object')
describe('{n:11,', A11, B11, 'T(-6,2)', fcv(-6, 2), '(1, 1) goes to (−5, 3)')
describe('{n:11,', A11, C11, 'Y(-1)', 'Reflection in the line y = −1', '(1, −3)')
describe('{n:11,', A11, D11, 'R(0,0,180,cw)', 'Rotation 180° about (0, 0)', '(1, 1) → (−1, −1)')
check(ap('Y(0)', (1, 1)) == (1, -1), 'Q11 x-axis trap')
T12 = [(1, 1), (4, 1), (4, 3)]
claim('{n:12,', T12, 'D', [(1, 1), (1, 4), (3, 4)], 'U'); claim('{n:12,', T12, 'E', [(-1, -1), (-1, -4), (-3, -4)], 'V')
describe('{n:12,', img('D', T12), img('E', T12), 'R(0,0,180,cw)', 'rotation 180° about (0, 0)')
O13 = [(3, 1), (5, 1), (5, 2)]
claim('{n:13,', O13, 'R(2,-1,270,acw)', [(4, -2), (4, -4), (5, -4)])
check(canon('R(2,-1,270,acw)') == canon('R(2,-1,90,cw)'), 'Q13 270 acw = 90 cw')
describe('{n:13,', img('R(2,-1,270,acw)', O13), O13, 'R(2,-1,90,acw)', 'Rotation 90° anticlockwise about (2, −1)', '270° clockwise about (2, −1)')
check(ap('R(0,0,90,cw)', (3, 1)) == (1, -3), 'Q13 Dev'); says('{n:13,', '<strong>(1, −3)</strong>')
check((3 - 2, 1 + 1) == (1, 2) and (4 - 2, -2 + 1) == (2, -1) and (1 - 2, -3 + 1) == (-1, -2), 'Q13 (c) directions from X')
A14, B14 = shapes('q14')
describe('{n:14,', A14, B14, 'R(-1,1,90,cw)', 'Rotation, 90° clockwise, about (−1, 1)', fcv(2, 1), fcv(1, -2), fcv(5, 1), fcv(1, -5))
check(ap('R(-1,1,90,cw)', (1, 2)) == (0, -1) and ap('R(-1,1,90,cw)', (4, 2)) == (0, -4) and ap('R(0,0,90,cw)', (1, 2)) == (2, -1), 'Q14 working')
F15 = [(2, 1), (3, 1), (2, 3)]
G15 = img('X(1)', F15); H15 = img('X(4)', G15)
claim('{n:15,', F15, 'X(1)', [(0, 1), (-1, 1), (0, 3)], 'G'); claim('{n:15,', G15, 'X(4)', [(8, 1), (9, 1), (8, 3)], 'H')
describe('{n:15,', F15, H15, 'T(6,0)', fcv(6, 0))
I15 = img('Y(2)', G15); check(I15 == [(0, 3), (-1, 3), (0, 1)], 'Q15 (c) image'); says('{n:15,', '(0, 3), (−1, 3), (0, 1)')
describe('{n:15,', F15, I15, 'R(1,2,180,cw)', 'rotation 180° about (1, 2)')
check(all(ap('R(1,2,180,cw)', p) == (2 - p[0], 4 - p[1]) for p in F15), 'Q15 (2 - x, 4 - y)')
check(shapes('q15')[0] == [(F(a), F(b)) for a, b in F15], 'Q15 figure')

# ---------------------------------------------------------------------------------------------------------------
# 6. the practice ladder
# ---------------------------------------------------------------------------------------------------------------
def L(title): return 't:"%s"' % title
check(ap('T(3,-4)', (-2, 5)) == (1, 1), 'W2'); says(L('Slide one point'), '<strong>(1, 1)</strong>')
check(ap('Y(0)', (3, -2)) == (3, 2), 'W3'); says(L('The x-axis as a mirror'), '<strong>(3, 2)</strong>')
check(ap('X(0)', (-4, 1)) == (4, 1), 'W4'); says(L('The y-axis as a mirror'), '<strong>(4, 1)</strong>')
check(ap('D', (5, 2)) == (2, 5), 'W6'); says(L('The diagonal mirror'), '<strong>(2, 5)</strong>', '(3.5, 3.5)')
check(ap('R(0,0,180,cw)', (2, 3)) == (-2, -3), 'W7'); says(L('Half a turn'), '<strong>(−2, −3)</strong>')
check(ap('R(0,0,90,acw)', (4, 1)) == (-1, 4), 'W8'); says(L('Quarter turn, anticlockwise'), '<strong>(−1, 4)</strong>')
check(canon('R(0,0,90,cw)') == canon('R(0,0,270,acw)'), 'W9'); says(L('Same turn, other way'), '270° anticlockwise')
check(ap('T(3,-4)', (1, 6)) == (4, 2), 'W10'); says(L('Find the vector'), fcv(3, -4), fcv(-3, 4))
says(L('Write it as a vector'), fcv(4, -1))

claim(L('A whole triangle'), [(1, 2), (3, 2), (1, 5)], 'T(-4,-3)', [(-3, -1), (-1, -1), (-3, 2)])
claim(L('A vertical mirror off the axis'), [(2, 1), (5, 1), (5, 3)], 'X(1)', [(0, 1), (-3, 1), (-3, 3)])
claim(L('A horizontal mirror off the axis'), [(-3, 4), (-1, 4), (-1, 1)], 'Y(2)', [(-3, 0), (-1, 0), (-1, 3)])
claim(L('The other diagonal'), [(1, 4), (3, 4), (3, 5)], 'E', [(-4, -1), (-4, -3), (-5, -3)])
check(((1 - 4) / F(2), (4 - 1) / F(2)) == (F(-3, 2), F(3, 2)), 'S4 midpoint'); says(L('The other diagonal'), '(−1.5, 1.5)')
claim(L('Quarter turn, clockwise'), [(1, 1), (4, 1), (4, 2)], 'R(0,0,90,cw)', [(1, -1), (1, -4), (2, -4)])
claim(L('Half turn about a point'), [(-3, 1), (-1, 1), (-1, 3)], 'R(0,2,180,cw)', [(3, 3), (1, 3), (1, 1)])
check((-2 + 5, 7 - 1) == (3, 6), 'S7'); says(L('Two slides'), fcv(3, 6), fcv(-3, -6))
check(ap('X(2)', (-1, 3)) == (5, 3) and ap('X(2)', (0, 1)) == (4, 1), 'S8'); says(L('Find the mirror'), '<strong>x = 2</strong>')
As9, Bs9 = shapes('s9'); describe(L('Name the turn'), As9, Bs9, 'R(0,0,90,acw)', 'Rotation, 90° anticlockwise, about (0, 0)', '(2, 1) → (−1, 2)', '(4, 1) → (−1, 4)')
check(ap('Y(1.5)', (3, 4)) == (3, -1), 'S10'); says(L('A mirror between the lines'), 'y = 1.5', '(0, 1.5)')

E1o = [(2, 1), (4, 1), (4, 2)]
claim(L('Slide, then flip'), E1o, 'T(-5,0)', [(-3, 1), (-1, 1), (-1, 2)], 'step 1')
claim(L('Slide, then flip'), img('T(-5,0)', E1o), 'Y(0)', [(-3, -1), (-1, -1), (-1, -2)], 'step 2')
claim(L("Turn about a point that isn't the origin"), [(2, 2), (4, 2), (4, 3)], 'R(1,2,90,cw)', [(1, 1), (1, -1), (2, -1)])
says(L("Turn about a point that isn't the origin"), '(1, 0), (3, 0), (3, 1)', '(0, −1), (0, −3), (1, −3)')
claim(L('Turn about a point below the axis'), [(0, 1), (2, 1), (0, 4)], 'R(-1,-1,90,acw)', [(-3, 0), (-3, 2), (-6, 0)])
says(L('Turn about a point below the axis'), '(1, 2), (3, 2), (1, 5)', '(−2, 1), (−2, 3), (−5, 1)')
claim(L('What stays put'), [(1, 1), (3, 1), (3, 2)], 'D', [(1, 1), (1, 3), (2, 3)])
Ae5, Be5 = shapes('e5'); describe(L('The mirror between the lines'), Ae5, Be5, 'Y(-1.5)', 'Reflection in the line y = −1.5', '(−4, −5)')
Ae6, Be6 = shapes('e6'); describe(L('Half turn: find the centre'), Ae6, Be6, 'R(2,1,180,cw)', 'Rotation 180° about (2, 1)', '(3, 0)', '(0, −1)')
check(ap('R(2,1,180,cw)', (1, 2)) == (3, 0) and ap('R(2,1,180,cw)', (4, 3)) == (0, -1), 'E6 pairs')
check(ap('R(0,0,90,acw)', (3, -5)) == (5, 3) and ap('R(0,0,90,cw)', (5, 3)) == (3, -5), 'E7'); says(L('Work backwards'), '<strong>(5, 3)</strong>')
check(ap('X(2)', (7, 4)) == (-3, 4) and ap('X(2)', (6, -1)) == (-2, -1), 'E8'); says(L('Find the mirror, then use it'), '<strong>(−2, −1)</strong>')
check(ap('T(-5,4)', ap('T(3,-2)', (4, -1))) == (2, 1) and (3 - 5, -2 + 4) == (-2, 2), 'E9')
says(L('Undo a double slide'), fcv(-2, 2), '<strong>(2, 1)</strong>', fcv(2, -2))
claim(L('270° the short way'), [(1, -1), (3, -1), (3, 0)], 'R(0,-2,270,cw)', [(-1, -1), (-1, 1), (-2, 1)])
says(L('270° the short way'), '(1, 1), (3, 1), (3, 2)', '(−1, 1), (−1, 3), (−2, 3)')

Ax1, Bx1 = shapes('x1')
check(Bx1 == [(-2, -2), (-2, 1), (-4, -2)], 'X1 figure image is the stated A′B′C′')
describe(L('Find the centre'), Ax1, Bx1, 'R(1,-2,90,acw)', 'Rotation, 90° anticlockwise, about (1, −2)', fcv(0, 3), fcv(-3, 0), fcv(3, 3), fcv(-3, 3))
says(L('Find the centre'), 'A′(−2, −2), B′(−2, 1), C′(−4, −2)')
check(comp('X(-2)', 'X(1)')((0, 3)) == (6, 3) and ap('X(-2)', (0, 3)) == (-4, 3), 'X2 forward')
check(comp('X(1)', 'X(-2)')((0, 3)) == (-6, 3) and ap('X(1)', (0, 3)) == (2, 3), 'X2 reverse')
P = [(2, 1), (3, 1), (2, 3)]
check(same([comp('X(-2)', 'X(1)')(p) for p in P], img('T(6,0)', P)) and same([comp('X(1)', 'X(-2)')(p) for p in P], img('T(-6,0)', P)), 'X2 general')
says(L('Two parallel mirrors'), fcv(6, 0), fcv(-6, 0), '(−4, 3) → (6, 3)', '(2, 3) → (−6, 3)')
check(comp('X(3)', 'Y(-1)')((5, 2)) == (1, -4) and ap('X(3)', (5, 2)) == (1, 2) and ap('R(3,-1,180,cw)', (5, 2)) == (1, -4), 'X3')
check(same([comp('X(3)', 'Y(-1)')(p) for p in P], img('R(3,-1,180,cw)', P)), 'X3 general'); says(L('Two perpendicular mirrors'), 'Rotation 180° about (3, −1)')
check(comp('D', 'R(0,0,90,cw)')((2, 5)) == (2, -5) and same([comp('D', 'R(0,0,90,cw)')(p) for p in P], img('Y(0)', P)), 'X4')
check(comp('R(0,0,90,cw)', 'R(2,0,90,cw)')((3, 1)) == (-1, 1) and ap('R(0,0,90,cw)', (3, 1)) == (1, -3), 'X5 point')
check(comp('R(0,0,90,cw)', 'R(2,0,90,cw)')((0, 0)) == (2, 2), 'X5 second point')
check(same([comp('R(0,0,90,cw)', 'R(2,0,90,cw)')(p) for p in P], img('R(1,1,180,cw)', P)), 'X5 general')
says(L('Two quarter turns, two centres'), '(−1, −3)', '(−3, 1)', '(−1, 1)', 'Rotation 180° about (1, 1)')
p0 = (1, 0)
check(comp('Y(3)', 'Y(3)')(p0) == p0 and comp('R(1,4,180,cw)', 'R(1,4,180,cw)')(p0) == p0, 'X6 self-inverse')
check(comp('T(2,0)', 'T(2,0)')(p0) != p0 and comp('R(0,0,90,cw)', 'R(0,0,90,cw)')(p0) == (-1, 0) and ap('R(0,0,90,cw)', p0) == (0, -1), 'X6 not')
says(L('Moves that undo themselves'), '(1, 0) → (0, −1) → (−1, 0)', fcv(-2, 0))
for a_, b_ in ((3, 7), (-2, 5), (0, 4)):
    check(comp('D', 'E')((a_, b_)) == (-a_, -b_), 'X7 at (%d, %d)' % (a_, b_))
Ax8, Bx8 = shapes('x8'); describe(L('Reflection or rotation?'), Ax8, Bx8, 'E', 'Reflection in the line y = −x', '(−2, 2)', '(−1.5, 1.5)')
check(ap('E', (-1, 1)) == (-1, 1) and ap('E', (-3, 1)) == (-1, 3) and ap('E', (-1, 2)) == (-2, 1), 'X8 pairs')
Ax9, Bx9 = shapes('x9'); describe(L('Half turn on half squares'), Ax9, Bx9, 'R(2.5,0.5,180,cw)', 'Rotation 180° about (2.5, 0.5)')
check(ap('R(2.5,0.5,180,cw)', (1, 1)) == (4, 0) and ap('R(2.5,0.5,180,cw)', (1, 3)) == (4, -2), 'X9 pairs')
for a_, b_ in ((3, 7), (-2, 5), (0, 0), (1, -4)):
    check(comp('R(0,0,90,cw)', 'R(2,0,90,acw)')((a_, b_)) == (a_ + 2, b_ - 2), 'X10 at (%d, %d)' % (a_, b_))
says(L('Turn, turn back, and slide'), fcv(2, -2), '(a + 2, b − 2)')

# ladder shape: 40, 10 per tier, in order
tiers = re.findall(r"\{tier:'([a-z-]+)'", array('const LAB = ['))
check(len(tiers) == 40, 'ladder has %d problems' % len(tiers))
check(tiers == ['warm-up'] * 10 + ['standard'] * 10 + ['exam'] * 10 + ['stretch'] * 10, 'ladder tiers out of order')
lab = PAGE[PAGE.find('const LAB = ['):PAGE.find('\n];', PAGE.find('const LAB = ['))]
for chunk in lab.split("\n {tier:")[1:]:
    nh = len(re.findall(r'"[^"]*"|`[^`]*`', re.search(r'hints:\[(.*?)\],\n', chunk, re.S).group(1)))
    check(2 <= nh <= 3, 'ladder item has %d hints: %s' % (nh, chunk[:60]))
for fid in re.findall(r"fig:'(\w+)'", lab):
    check(fid in GEO['figs'], 'ladder figure %s missing' % fid)

# ---------------------------------------------------------------------------------------------------------------
# 7. the two machines
# ---------------------------------------------------------------------------------------------------------------
FLAG = [(F(a), F(b)) for a, b in GEO['flag']]
check(all(not same(img(t, FLAG), FLAG) for t in FAM), 'the flag has a symmetry, so vertex-set matching would be ambiguous')
def tool_states():
    for a, b in product(range(-12, 13), repeat=2): yield 'T', 'T(%d,%d)' % (a, b)
    for k in [F(i, 2) for i in range(-12, 13)]: yield 'M', 'X(%s)' % k; yield 'M', 'Y(%s)' % k
    yield 'M', 'D'; yield 'M', 'E'
    for cx, cy in product(range(-6, 7), repeat=2):
        for ang, d in product((90, 180, 270), ('cw', 'acw')): yield 'R', 'R(%d,%d,%d,%s)' % (cx, cy, ang, d)
STATES = list(tool_states())
park = ['T(0,0)', 'Y(6)', 'R(6,6,90,acw)']
for i, P_ in enumerate(GEO['tg']):
    tgt = img(P_['tf'], FLAG)
    check(all(-6 <= x <= 6 and -6 <= y <= 6 for x, y in tgt), 'grid puzzle %d target off the grid' % i)
    check(not same(tgt, FLAG), 'grid puzzle %d target is the object' % i)
    hits = [(m, t) for m, t in STATES if same(img(t, FLAG), tgt)]
    check(any(m == P_['need'] for m, _ in hits), 'grid puzzle %d cannot be solved with a %s' % (i, P_['need']))
    check(len({canon(t) for _, t in hits}) == 1, 'grid puzzle %d has several different answers: %s' % (i, hits))
    for pk in park:
        check(not same(img(pk, FLAG), tgt), 'grid puzzle %d is solved by the parked state %s' % (i, pk))
check('TG_PARK = {mode:\'T\', a:0, b:0, line:\'y\', k:6, cx:6, cy:6, ang:90, dir:\'acw\'}' in PAGE, 'parked state in the page differs from this check')
tg6, tg10 = GEO['tg'][6], GEO['tg'][10]
check('x = −1' in tg6['txt'] and 'x = −4' in tg6['txt'] and same([comp('X(-1)', 'X(-4)')(p) for p in FLAG], img(tg6['tf'], FLAG)), 'grid puzzle 7 text')
check('x = 1' in tg10['txt'] and 'x-axis' in tg10['txt'] and same([comp('X(1)', 'Y(0)')(p) for p in FLAG], img(tg10['tf'], FLAG)), 'grid puzzle 11 text')
for i, P_ in enumerate(GEO['db']):
    obj = [(F(a), F(b)) for a, b in P_['p']]; tgt = img(P_['tf'], obj)
    check(all(-6 <= x <= 6 and -6 <= y <= 6 for x, y in obj + tgt), 'bench puzzle %d off the grid' % i)
    check({canon(s) for s in solutions(obj, tgt)} == {canon(P_['tf'])}, 'bench puzzle %d not unique' % i)
    check(not same(obj, tgt), 'bench puzzle %d image is the object' % i)

# ---------------------------------------------------------------------------------------------------------------
# 8. counts and marks
# ---------------------------------------------------------------------------------------------------------------
mcqs = re.findall(r'\{n:(\d+), lvl:"([a-z-]+)", q:', PAGE)
marks = [int(m) for m in re.findall(r'\{n:\d+, m:(\d), lvl:', PAGE)]
check([int(x) for x, _ in mcqs] == [1, 2, 3, 4, 5], 'MCQ numbering')
check(marks == [2] * 5 + [3] * 5 and 5 + sum(marks) == 30, 'marks: 5 x 1 + 5 x 2 + 5 x 3 = 30')
check(len(re.findall(r'\{n:\d+, m:3, lvl:"hard"', PAGE)) == 2 and '{n:14, m:3, lvl:"hard"' in PAGE and '{n:15, m:3, lvl:"hard"' in PAGE, 'Q14, Q15 are the hard pair')
check(PAGE.count('\n {t:"') == 6 + 6, 'six lessons and six videos')
check(len(re.findall(r'url:"https://www\.youtube\.com/watch\?v=[\w-]{11}"', PAGE)) == 6, 'six video URLs')

print('%d checks, %d failed' % (CHECKS[0], len(FAILS)))
for f in FAILS: print('  FAIL', f)
sys.exit(1 if FAILS else 0)
