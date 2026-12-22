"""Recompute every number in the 40-problem practice ladder on graphs.html.

Run:  python3 tools/legacy/maths_u9_u14/verify_graphs_ladder.py

Every answer is computed here with exact Fractions, compared with the value the page states, and the
stated string is then looked for inside that problem's own entry in the LAB array. Figures are checked
the same way: the gsvg() call on the page must match the parameters below, every value a student
reads off must fall on a grid line, and every read-off point must lie on the drawn line.
Structure is checked too: 40 entries, 10 per tier, every subtopic 11.1-11.4 in every tier, and a
display order that is a permutation grouped warm-up -> standard -> exam -> stretch, with the original
12 problems still at indices 0-11.
"""
from fractions import Fraction as F
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
HTML = (ROOT / 'graphs.html').read_text(encoding='utf-8')

fails = []
passes = 0


def ok(cond, msg):
    global passes
    if cond:
        passes += 1
    else:
        fails.append(msg)


def eq(got, want, msg):
    ok(F(got) == F(want), f'{msg}: computed {got}, page says {want}')


# ---------------------------------------------------------------- the LAB block and its entries
start = HTML.index('const LAB = [')
end = HTML.index('\n];', start)
LAB_SRC = HTML[start:end]
TITLES = re.findall(r'\{tier:\'[a-z-]+\', sub:\'11\.\d\', t:"([^"]+)"', LAB_SRC)
TIERS = re.findall(r"\{tier:'([a-z-]+)', sub:'(11\.\d)', t:", LAB_SRC)


def entry(title):
    """Source text of one LAB entry, from its title to the next entry."""
    i = LAB_SRC.index(f't:"{title}"')
    j = LAB_SRC.find('{tier:', i)
    return LAB_SRC[i:j if j != -1 else len(LAB_SRC)]


def says(title, *subs):
    e = entry(title)
    for s in subs:
        ok(s in e, f'{title}: expected text not found: {s!r}')


# ---------------------------------------------------------------- structure
ORIGINAL = ["Through a point, both axes", "Three in a row", "Triangle on the y-axis", "Run it backwards",
            "The temperature that agrees", "Fuel per hundred", "Parallel, rearranged first", "Spot the parallels",
            "Described in words", "The catch-up", "Find the machine", "Built from an area"]
ok(len(TITLES) == 40, f'expected 40 LAB entries, found {len(TITLES)}')
ok(TITLES[:12] == ORIGINAL, 'original 12 problems are not at indices 0-11 in their old order')
ok(len(TIERS) == 40, 'every entry needs tier and sub')
TIER_NAMES = ['warm-up', 'standard', 'exam', 'stretch']
for tn in TIER_NAMES:
    members = [s for t, s in TIERS if t == tn]
    ok(len(members) == 10, f'tier {tn} has {len(members)} problems, not 10')
    ok(set(members) == {'11.1', '11.2', '11.3', '11.4'}, f'tier {tn} does not cover 11.1-11.4: {sorted(set(members))}')
ok([TIERS[i][0] for i in range(12)].count('exam') == 2, 'exactly 2 of the original 12 should be exam')
ok([TIERS[i][0] for i in range(12)].count('stretch') == 10, 'exactly 10 of the original 12 should be stretch')
ok(all(t == 'warm-up' for t, _ in TIERS[12:22]), 'indices 12-21 should be warm-up')
ok(all(t == 'standard' for t, _ in TIERS[22:32]), 'indices 22-31 should be standard')
ok(all(t == 'exam' for t, _ in TIERS[32:40]), 'indices 32-39 should be exam')

m = re.search(r'const LADDER_ORDER = \[([\d,\s]+)\];', HTML)
ok(m is not None, 'LADDER_ORDER not found')
ORDER = [int(x) for x in m.group(1).split(',')] if m else []
ok(sorted(ORDER) == list(range(40)), 'LADDER_ORDER is not a permutation of 0-39')
ok([TIERS[i][0] for i in ORDER] == [t for t in TIER_NAMES for _ in range(10)],
   'LADDER_ORDER is not grouped warm-up, standard, exam, stretch')
for k, i in enumerate(ORDER):
    # hints 2-3, solutions present
    e = LAB_SRC[LAB_SRC.index(f't:"{TITLES[i]}"'):]
    e = e[:e.find('{tier:')] if '{tier:' in e else e
    nh = len(re.findall(r'^\s*hints:\[', e, re.M))
    ok(nh == 1, f'{TITLES[i]}: hints missing')
    hints = re.search(r'hints:\[(.*?)\],\n', e, re.S).group(1)
    nhint = len(re.findall(r'"(?:[^"\\]|\\.)*"', hints))
    ok(2 <= nhint <= 3, f'{TITLES[i]}: {nhint} hints (want 2-3)')
    ok('sol:[' in e, f'{TITLES[i]}: solution missing')

# display numbers used in cross-references elsewhere on the page
DISP = {i: k + 1 for k, i in enumerate(ORDER)}
ok(f'This is ladder problem L{DISP[2]}' in HTML, 'lesson cross-ref to Triangle on the y-axis is stale')
ok(f'now do ladder problem L{DISP[1]} without it' in HTML, 'Q9 cross-ref to Three in a row is stale')
ok(f'Ladder problems L{DISP[2]} and L{DISP[11]} are the same idea' in HTML, 'Q15 cross-ref is stale')
ok('lab problem' not in HTML.lower().replace('ladder problem', ''), 'a stale "lab problem" reference remains')


# ---------------------------------------------------------------- helpers
def grad(p, q):
    return F(q[1] - p[1]) / F(q[0] - p[0])


def line_through(p, q):
    mm = grad(p, q)
    return mm, F(p[1]) - mm * p[0]


def meet(m1, c1, m2, c2):
    x = (F(c2) - c1) / (F(m1) - m2)
    return x, m1 * x + c1


def on_grid(v, v0, step):
    return (F(v) - F(v0)) % F(step) == 0


def fig(fid, **params):
    """The gsvg call with this id must carry exactly these leading parameters."""
    m_ = re.search(r"gsvg\(\{id:'" + fid + r"',([^\n]*)", HTML)
    ok(m_ is not None, f'figure {fid} not found')
    if not m_:
        return
    head = m_.group(1)
    for k, v in params.items():
        ok(re.search(r'\b' + k + r':' + re.escape(str(v)) + r'\b', head) is not None,
           f'figure {fid}: expected {k}:{v} in {head[:90]}')


def read_off(fid, pts, poly, x0, xs, y0, ys):
    """Each read-off point is on a grid intersection and on the drawn polyline."""
    for (x, y) in pts:
        ok(on_grid(x, x0, xs) and on_grid(y, y0, ys), f'figure {fid}: ({x}, {y}) is not on a grid line')
        hit = False
        for a, b in zip(poly, poly[1:]):
            if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]:
                if F(a[1]) + grad(a, b) * (F(x) - a[0]) == y:
                    hit = True
        ok(hit, f'figure {fid}: ({x}, {y}) is not on the drawn line')


# ================================================================ WARM-UP (12-21)
T = "Forwards through a machine"
f = lambda x: x * 4 - 3
eq(f(5), 17, T); eq(f(-2), -11, T)
eq(5 * 4, 20, T); eq(-2 * 4, -8, T)
says(T, '<strong>17</strong>', '<strong>−11</strong>', 'y = 4x − 3')

T = "On the line or not"
g = lambda x: 2 * x - 1
ok(g(3) == 5 and g(-2) != -4 and g(0) == -1 and g(4) != 9, T + ': membership')
eq(g(-2), -5, T); eq(g(4), 7, T)
says(T, '2(−2) − 1 = −5', '2(4) − 1 = 7', '<strong>(3, 5) and (0, −1)</strong>')

T = "Fill the table"
ys_ = [3 * x - 2 for x in range(-2, 4)]
ok(ys_ == [-8, -5, -2, 1, 4, 7], f'{T}: {ys_}')
says(T, '<strong>−8, −5, −2, 1, 4, 7</strong>', 'x = 0 gives −2')

T = "Read it off"
fig('lw4', x0=0, x1=60, xs=10, y0=0, y1=100, ys=10)
poly = [(0, 20), (60, 80)]
read_off('lw4', [(0, 20), (30, 50)], poly, 0, 10, 0, 10)
says(T, '<strong>20%</strong>', '<strong>50%</strong>')
ok("lines:[{pts:[[0,20],[60,80]]}]" in HTML, 'lw4 line data changed')

T = "Backwards through a machine"
inv = lambda y: F(y - 7, 2)
eq(inv(19), 6, T); eq(inv(-3), -5, T)
eq(6 * 2 + 7, 19, T); eq(-5 * 2 + 7, -3, T)
eq(F(19, 2) - 7, F(5, 2), T + ' wrong-order')
says(T, '<strong>6</strong>', '<strong>−5</strong>', 'gives 2.5')

T = "m and c, read straight off"
says(T, 'Gradient <strong>−4</strong>, intercept <strong>5</strong>', 'Gradient <strong>½</strong>, intercept <strong>−3</strong>',
      'Gradient <strong>0</strong>, intercept <strong>7</strong>')

T = "Read it backwards"
fig('lw7', x0=0, x1=5, xs=1, y0=0, y1=400, ys=40)
poly = [(0, 0), (5, 400)]
read_off('lw7', [(2, 160), (3, 240)], poly, 0, 1, 0, 40)
eq(F(160, 2), 80, T); eq(grad(*poly), 80, T)
says(T, '<strong>₹160</strong>', '<strong>3 kg</strong>', '<strong>₹80 per kg</strong>')
ok("lines:[{pts:[[0,0],[5,400]]}]" in HTML, 'lw7 line data changed')

T = "Count the squares"
fig('lw8', x0=0, x1=5, xs=1, y0=0, y1=12, ys=1)
poly = [(0, 1), (5, 11)]
read_off('lw8', [(1, 3), (4, 9), (0, 1)], poly, 0, 1, 0, 1)
eq(grad((1, 3), (4, 9)), 2, T)
says(T, '6 ÷ 3 = <strong>2</strong>', '<strong>(0, 1)</strong>', 'y = 2x + 1')
ok("lines:[{pts:[[0,1],[5,11]]}], pts:[{x:1,y:3,lab:'A'},{x:4,y:9,lab:'B'}]" in HTML, 'lw8 line/points changed')

T = "Gradient from two points"
eq(grad((1, 2), (4, 14)), 4, T); eq(grad((-3, 5), (1, -3)), -2, T)
says(T, '12 ÷ 3 = <strong>4</strong>', '−8 ÷ 4 = <strong>−2</strong>')

T = "What the slope says"
fig('lw10', x0=0, x1=8, xs=1, y0=0, y1=24, ys=4)
poly = [(0, 24), (8, 0)]
read_off('lw10', [(0, 24), (8, 0)], poly, 0, 1, 0, 4)
eq(grad(*poly), -3, T)
says(T, '<strong>−3 cm per hour</strong>', '3 cm shorter every hour')
ok("lines:[{pts:[[0,24],[8,0]]}]" in HTML, 'lw10 line data changed')

# ================================================================ STANDARD (22-31)
T = "Order matters"
P = lambda x: 3 * x - 5
Q = lambda x: 3 * (x - 5)
eq(P(4), 7, T); eq(Q(4), -3, T)
ok(all(Q(x) == 3 * x - 15 for x in range(-5, 6)), T + ': 3(x − 5) = 3x − 15')
eq(P(0) - Q(0), 10, T + ' gap between intercepts')
says(T, '<strong>y = 3x − 5</strong>', '<strong>y = 3(x − 5) = 3x − 15</strong>', '<strong>7</strong>', '<strong>−3</strong>', '10 apart')

T = "Rearrange, then read"
# 2y - 6x = 10 -> y = 3x + 5 ; 4x + 2y = 6 -> y = -2x + 3
ok(all(2 * (3 * x + 5) - 6 * x == 10 for x in range(-5, 6)), T + ' (a)')
ok(all(4 * x + 2 * (-2 * x + 3) == 6 for x in range(-5, 6)), T + ' (b)')
says(T, 'y = 3x + 5: gradient <strong>3</strong>, intercept <strong>5</strong>',
      'y = −2x + 3: gradient <strong>−2</strong>, intercept <strong>3</strong>')

T = "Two points are enough"
eq(F(8, 2), 4, T); eq(F(8 - 2, 2), 3, T)
ok(0 + 2 * 4 == 8 and 8 + 2 * 0 == 8 and 2 + 2 * 3 == 8, T + ': all three points satisfy x + 2y = 8')
says(T, '<strong>(0, 4)</strong>', '<strong>(8, 0)</strong>', '<strong>(2, 3)</strong>')

T = "Build the inverse"
fwd = lambda x: 4 * x + 9
inv = lambda y: F(y - 9, 4)
eq(inv(1), -2, T); eq(inv(29), 5, T); eq(fwd(-2), 1, T); eq(fwd(5), 29, T)
says(T, '<strong>x = (y − 9) ÷ 4</strong>', '<strong>−2</strong>', '<strong>5</strong>')

T = "Equation off a graph"
fig('ls5', x0=-1, x1=4, xs=1, y0=-3, y1=8, ys=1)
poly = [(-1, 8), (4, -2)]
mm, cc = line_through(*poly)
eq(mm, -2, T); eq(cc, 6, T)
read_off('ls5', [(0, 6), (3, 0), (4, -2)], poly, -1, 1, -3, 1)
says(T, 'c = 6', '−6 ÷ 3 = −2', '<strong>y = −2x + 6</strong>', '−8 + 6 = −2')
ok("lines:[{pts:[[-1,8],[4,-2]]}]" in HTML, 'ls5 line data changed')

T = "Scooter hire"
C = lambda h: 40 * h + 150
eq(C(5), 350, T); eq(F(470 - 150, 40), 8, T)
says(T, '<strong>C = 40h + 150</strong>', '<strong>₹350</strong>', '<strong>8 hours</strong>')

T = "Through two points"
mm, cc = line_through((-1, 7), (3, -5))
eq(mm, -3, T); eq(cc, 4, T); eq(mm * 3 + cc, -5, T)
says(T, '−12 ÷ 4 = −3', 'c = 4', '<strong>y = −3x + 4</strong>')

T = "Which line is which"
fig('ls8', x0=-1, x1=4, xs=1, y0=-6, y1=10, ys=1)
for pts_, (mw, cw) in [("[[-1,5],[4,0]]", (-1, 4)), ("[[-1,-1],[4,9]]", (2, 1)), ("[[-1,-5],[4,5]]", (2, -3))]:
    ok(pts_ in HTML, f'{T}: line {pts_} missing')
    a, b = eval(pts_)
    mm, cc = line_through(a, b)
    eq(mm, mw, T); eq(cc, cw, T)
# labels sit next to the right line: A on y=-x+4, B on y=2x+1, C on y=2x-3, each within 1 unit at x=3.55
for lab, (mw, cw), ty in [('A', (-1, 4), F('0.9')), ('B', (2, 1), F('7.4')), ('C', (2, -3), F('3.4'))]:
    ok(f"t:'{lab}'" in entry(T) or f"t:'{lab}'" in HTML, f'{T}: label {lab} missing')
    yline = mw * F('3.55') + cw
    ok(abs(yline - ty) <= 1, f'{T}: label {lab} is {abs(yline - ty)} from its line')
    others = [(m2, c2) for (m2, c2) in [(-1, 4), (2, 1), (2, -3)] if (m2, c2) != (mw, cw)]
    ok(all(abs(m2 * F('3.55') + c2 - ty) > abs(yline - ty) for m2, c2 in others), f'{T}: label {lab} is nearer another line')
says(T, '<strong>A is y = −x + 4</strong>', '<strong>B is y = 2x + 1</strong>', '<strong>C is y = 2x − 3</strong>')

T = "Cross by drawing"
t1 = [x + 1 for x in range(7)]
t2 = [7 - x for x in range(7)]
ok(t1 == [1, 2, 3, 4, 5, 6, 7] and t2 == [7, 6, 5, 4, 3, 2, 1], T + ' tables')
x, y = meet(1, 1, -1, 7)
eq(x, 3, T); eq(y, 4, T)
says(T, '1, 2, 3, 4, 5, 6, 7', '7, 6, 5, 4, 3, 2, 1', '<strong>(3, 4)</strong>')

T = "Savings so far"
fig('ls10', x0=0, x1=14, xs=1, y0=0, y1=1600, ys=100)
poly = [(0, 200), (8, 1000)]
read_off('ls10', poly, poly, 0, 1, 0, 100)
eq(grad(*poly), 100, T); eq(F(1500 - 200, 100), 13, T)
ok(13 <= 14 and 1500 <= 1600, T + ': (13, 1500) fits on the grid if extended')
says(T, '<strong>₹100 per week</strong>', '<strong>S = 100w + 200</strong>', 'w = <strong>13</strong>')
ok("lines:[{pts:[[0,200],[8,1000]]}]" in HTML, 'ls10 line data changed')

# ================================================================ EXAM (10, 7 + 32-39)
T = "Find the machine"
mm, cc = line_through((2, 11), (5, 20))
eq(mm, 3, T); eq(cc, 5, T)
says(T, '<strong>a = 3</strong>', '<strong>b = 5</strong>')

T = "Spot the parallels"
# y = 3x - 1 ; 2y = 6x + 5 ; y - 3x = 4 ; 3y = x + 2
grads = [F(3), F(6, 2), F(3), F(1, 3)]
cs = [F(-1), F(5, 2), F(4), F(2, 3)]
ok(grads[:3] == [3, 3, 3] and grads[3] == F(1, 3), T)
ok(len(set(cs[:3])) == 3, T + ': three distinct lines')
says(T, '−1, 2.5 and 4')

T = "Plot it, then use it"
ys_ = [2 * x - 3 for x in range(-1, 5)]
ok(ys_ == [-5, -3, -1, 1, 3, 5], f'{T}: {ys_}')
eq(F(4 + 3, 2), F(7, 2), T); eq(F(3, 2), F('1.5'), T)
says(T, '<strong>−5, −3, −1, 1, 3, 5</strong>', '<strong>x = 3.5</strong>', '<strong>x = 1.5</strong>')

T = "Two machines, one answer"
A = lambda x: 3 * x - 4
B = lambda x: (x + 2) * 2
x = F(4 + 4, 3 - 2)
eq(x, 8, T); eq(A(x), 20, T); eq(B(x), 20, T)
says(T, '<strong>x = 8</strong>', '<strong>20</strong>', '(8, 20)')

T = "One value is wrong"
shown = [3, 7, 11, 16, 19, 23]
diffs = [b - a for a, b in zip(shown, shown[1:])]
ok(diffs == [4, 4, 5, 3, 4], f'{T}: diffs {diffs}')
true = [4 * x + 3 for x in range(6)]
wrong = [i for i in range(6) if true[i] != shown[i]]
ok(wrong == [3] and true[3] == 15, T)
eq(4 * 10 + 3, 43, T)
says(T, '<td>3</td><td>7</td><td>11</td><td>16</td><td>19</td><td>23</td>', '<strong>15</strong>',
      '<strong>y = 4x + 3</strong>', '<strong>43</strong>')

T = "Dollars to rupees"
fig('le6', x0=0, x1=50, xs=5, y0=0, y1=4000, ys=400)
poly = [(0, 0), (50, 4000)]
read_off('le6', [(50, 4000), (10, 800), (35, 2800)], poly, 0, 5, 0, 400)
eq(grad(*poly), 80, T); eq(35 * 80, 2800, T); eq(F(12000, 80), 150, T)
says(T, '4000 ÷ 50 = <strong>80 rupees per dollar</strong>', '<strong>₹2800</strong>', '<strong>$150</strong>')
ok("lines:[{pts:[[0,0],[50,4000]]}]" in HTML, 'le6 line data changed')

T = "Out to the axis"
mm, cc = line_through((-2, 9), (4, -3))
eq(mm, -2, T); eq(cc, 5, T)
eq(-cc / mm, F(5, 2), T)
eq(mm * 10 + cc, -15, T); eq(mm * 4 + cc, -3, T)
says(T, '−12 ÷ 6 = −2', '<strong>y = −2x + 5</strong>', '<strong>(2.5, 0)</strong>', '<strong>yes</strong>')

T = "A day of battery"
fig('le8', x0=0, x1=16, xs=1, y0=0, y1=100, ys=10)
poly = [(0, 100), (6, 40), (7, 100), (10, 70)]
read_off('le8', poly, poly, 0, 1, 0, 10)
eq(grad(poly[0], poly[1]), -10, T); eq(grad(poly[1], poly[2]), 60, T); eq(grad(poly[2], poly[3]), -10, T)
t20 = 7 + F(100 - 20, 10)
eq(t20, 15, T)
ok((8 + 15) % 24 == 23, T + ': time 15 from 8 am is 11 pm')
says(T, '<strong>−10% per hour</strong>', '<strong>60% per hour</strong>', '<strong>11 pm</strong>', '100 → 70')
ok("lines:[{pts:[[0,100],[6,40],[7,100],[10,70]]}]" in HTML, 'le8 line data changed')

T = "Meet, then go parallel"
x, y = meet(3, -5, -1, 7)
eq(x, 3, T); eq(y, 4, T)
c2 = y - 2 * x
eq(c2, -2, T); eq(-c2 / 2, 1, T)
says(T, '<strong>P = (3, 4)</strong>', '<strong>y = 2x − 2</strong>', '<strong>(1, 0)</strong>')

T = "Two tanks"
x, y = meet(-40, 600, 50, 150)
eq(x, 5, T); eq(y, 400, T)
eq(F(600, 40), 15, T); eq(600 - 40 * 5, 400, T); eq(150 + 50 * 5, 400, T)
says(T, '<strong>V = 600 − 40t</strong>', '<strong>V = 150 + 50t</strong>',
      '<strong>after 5 minutes, 400 litres each</strong>', '<strong>15 minutes</strong>')

# ================================================================ STRETCH (original 0-9, 11)
T = "Run it backwards"
x = F(7 * 5 + 3, 2)
eq(x, 19, T); eq(F(2 * 19 - 3, 5), 7, T)
says(T, '<strong>19</strong>', '<strong>x = (5y + 3) ÷ 2</strong>')

T = "Parallel, rearranged first"
mm = F(2, 3); cc = 1 - mm * 6
eq(cc, -3, T)
says(T, '<strong>y = ⅔x − 3</strong>')

T = "Three in a row"
mm = grad((-2, 3), (4, 6))
eq(mm, F(1, 2), T)
k = 4 + (9 - 6) / mm
eq(k, 10, T)
says(T, '<strong>k = 10</strong>')

T = "Through a point, both axes"
mm = F(-3, 2); cc = -1 - mm * 2
eq(cc, 2, T); eq(-cc / mm, F(4, 3), T)
says(T, '<strong>(0, 2)</strong>', '<strong>(4/3, 0)</strong>')

T = "Described in words"
mm = F(-10, 4); cc = 7 - mm * 2
eq(cc, 12, T); eq(-cc / mm, F('4.8'), T)
says(T, '<strong>y = 12 − 2.5x</strong>', '<strong>4.8</strong>')

T = "The temperature that agrees"
c_ = F(32) / (1 - F('1.8'))
eq(c_, -40, T)
says(T, '<strong>−40</strong>')

T = "Fuel per hundred"
r = F(15 - 45, 400)
eq(r, F('-0.075'), T); eq(-r * 100, F('7.5'), T); eq(45 / -r, 600, T)
says(T, '<strong>−0.075 litres per km</strong>', '<strong>7.5 litres per 100 km</strong>', '<strong>600 km</strong>')

T = "The catch-up"
t = F(30, 12 - 6)
eq(t, 5, T); eq(12 * t, 60, T)
says(T, '<strong>At 5 pm, 60 km from home</strong>')

T = "Triangle on the y-axis"
x, y = meet(2, -6, -1, 6)
eq(x, 4, T); eq(y, 2, T)
eq(F(1, 2) * (6 - (-6)) * x, 24, T)
says(T, '<strong>24 square units</strong>')

T = "Built from an area"
kx = F(2 * 12, 4)
eq(kx, 6, T); eq(grad((0, -4), (kx, 0)), F(2, 3), T)
says(T, '<strong>y = ⅔x − 4</strong>')

# ---------------------------------------------------------------- report
print(f'{passes} checks passed, {len(fails)} failed')
for f_ in fails:
    print('  FAIL', f_)
if not fails:
    print('display order (L1-L40):')
    for k, i in enumerate(ORDER):
        print(f'  L{k + 1:<3} idx {i:<3} {TIERS[i][0]:<8} {TIERS[i][1]}  {TITLES[i]}')
sys.exit(1 if fails else 0)
