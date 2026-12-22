#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Grade 7 maths mock exam 2 — Units 9, 11 and 14. Four cross-topic papers, 80 marks each, 75 minutes.

Unit 9  sequences and functions (9.1 generating, 9.2 finding rules, 9.3 using the nth term, 9.4 simple functions)
Unit 11 graphs (11.1 functions, 11.2 plotting, 11.3 gradient and intercept, 11.4 interpreting)
Unit 14 transformations (14.3 translating, 14.4 reflecting, 14.5 rotating)

Built to the same pattern as maths_mock.py, and carrying the same three recorded departures (docs/STATE.md):
80 marks rather than 30, balanced 10 / 16 / 24 / 30 across four sections; no formula or method reminder on any
paper, medium or hard; and the hub links them from a hand-written <section id="mock">, not through TOPICS.
A and B are medium, C and D hard. Paper D ends with two students' wrong working to diagnose.

paper_lib.py cannot embed a drawing or a column vector, so this file reuses — by import, without editing them —
the layout and drawing code already written for the topic papers:
  maths_transformations.py  build_paper2 / build_scheme2 (figures + inline column vectors), TGrid, the exact
                            transformation engine (ap, img), and the family search behind "describe fully"
  maths_graphs.py           Graph, a grid drawn to scale with lines, points and labels

Every number that reaches a PDF is computed in section 1 (`N`) from the same parameters the question text is
built from, and every printed figure is drawn from that data. _verify() then checks the lot against values
typed in by hand and recomputed independently — sequences by brute force, lines with Fractions, shapes by
applying the transformation to every vertex — and checks the figures: drawn lines pass through every point the
scheme names, read-off values sit on grid lines, blank grids hold the line or image the student must draw.
coverage_check() fails the build if any paper ever stops examining one of the 11 subtopics.
"""
import os, re, sys
from fractions import Fraction as Fr
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'papers'))

from reportlab.lib.units import mm
from paper_lib import AVAIL
import maths_transformations as tg          # imported for its layout + geometry; its main() is not run
import maths_graphs as gr                    # imported for Graph; its main() is not run

TGrid, shape, ap, img, same = tg.TGrid, tg.shape, tg.ap, tg.img, tg.same
Graph = gr.Graph
build_paper2, build_scheme2 = tg.build_paper2, tg.build_scheme2

OUT = os.path.join(ROOT, 'sheets')
os.makedirs(OUT, exist_ok=True)

EYEBROW = 'Base Camp · IGCSE Mathematics · Grade 7 · Mock exam 2'
TOPIC   = 'Sequences, Graphs and Transformations &mdash; Mock Exam'
UNITS   = 'Units 9, 11, 14'
RS      = '&#8377;'

# =====================================================================================================
# 0. Small helpers: exact arithmetic and text
# =====================================================================================================
def arith(a, d, k):
    """First k terms by stepping — never by the nth-term formula under test."""
    out = [a]
    while len(out) < k: out.append(out[-1] + d)
    return out

def nth_from(seq):
    d = seq[1] - seq[0]
    assert all(seq[i + 1] - seq[i] == d for i in range(len(seq) - 1)), seq
    return d, seq[0] - d

def lin(d, c): return lambda n: d * n + c

def position(fn, x, upto=5000):
    for n in range(1, upto + 1):
        if fn(n) == x: return n
    return None

def first(fn, pred, upto=5000):
    for n in range(1, upto + 1):
        if pred(fn(n)): return n, fn(n)

def grad(p, q): return Fr(q[1] - p[1], q[0] - p[0])
def through(p, q):
    m = grad(p, q); return m, Fr(p[1]) - m * p[0]

def fr(n, d): return '<super>%s</super>&frasl;<sub>%s</sub>' % (n, d)

def q(v):
    """A number for print: integers plain, other fractions as a built fraction, minus as &minus;."""
    v = Fr(v)
    if v.denominator == 1:
        s = str(v.numerator)
    else:
        s = ('-' if v < 0 else '') + fr(abs(v.numerator), v.denominator)
    return s.replace('-', '&minus;')

def L(xs): return ', '.join(q(x) for x in xs)
def pt(p): return '(%s, %s)' % (q(p[0]), q(p[1]))
def pts(P): return ', '.join(pt(p) for p in P)

def nth(d, c, v='n'):
    """dn + c as text, with a falling sequence written c − dn."""
    t = ('' if abs(d) == 1 else q(abs(d))) + v
    if d < 0 and c > 0: return '%s &minus; %s' % (q(c), t)
    s = ('&minus;' if d < 0 else '') + t
    if c > 0: s += ' + ' + q(c)
    if c < 0: s += ' &minus; ' + q(-c)
    return s

def eq(m, c, lhs='y'): return '%s = %s' % (lhs, nth(Fr(m), Fr(c), 'x'))

def vec(a, b): return '[[v:%s,%s]]' % (a, b)                    # a drawn column vector in question text
def svec(a, b): return '(%s / %s)' % (q(a), q(b))               # a column vector in the tutor's booklet

def T(k): return ' <b>[%d]</b>' % k
def b(x): return '<b>%s</b>' % x

def P(label, text, marks, space=None, **kw):
    d = {'label': label, 'text': text, 'marks': marks}
    if space: d['space'] = space
    d.update(kw); return d

def machine(*ops, a='input', z='output'):
    return '<b>%s &rarr; %s &rarr; %s</b>' % (a, ' &rarr; '.join('[ %s ]' % o for o in ops), z)

P_ = tg.P_

# =====================================================================================================
# 1. Every answer, computed. Keys are paper letter + question number.
# =====================================================================================================
N = {}

# ---------------------------------------------------------------- Paper A
N['A1'] = dict(a=arith(62, -7, 6)[4:], b=lin(6, -1)(10), c=(6 * 3) + 4, d=7, e=ap('Y(0)', (3, -5)))
N['A2'] = dict(a=ap('T(5,-3)', (-2, 4)), b=ap('R(0,0,180,cw)', (4, 1)), c=4 * -3 + 9, d=arith(7, -4, 4)[3])
N['A3'] = nth_from([7, 12, 17, 22])
N['A4'] = dict(a=position(lin(6, -5), 91), b=position(lin(6, -5), 150), b_n=Fr(150 + 5, 6))
N['A5'] = dict(a=(5 - 3) * 4, b=36 // 4 + 3)
N['A6'] = dict(a=grad((2, 1), (5, 13)), b=grad((0, 6), (4, -2)))
N['A7'] = dict(a=(1 - -3, -4 - 2))
N['A7']['b'] = (-N['A7']['a'][0], -N['A7']['a'][1])
N['A8'] = dict(a=ap('X(3)', (7, -1)), b=ap('E', (-4, 3)))
N['A9'] = dict(a=ap('R(0,0,90,cw)', (3, 4)), b=ap('R(0,0,90,acw)', (3, 4)))
N['A11'] = dict(xs=[-1, 0, 1, 2, 3])
N['A11']['ys'] = [3 * x - 1 for x in N['A11']['xs']]
N['A12'] = dict(m=-3, c=2, pts=[(-1, 5), (0, 2), (1, -1), (2, -4)])
cA13 = [82, 88, 94]
N['A13'] = dict(nth=nth_from(cA13))
N['A13']['most'] = max(n for n in range(1, 100) if lin(*N['A13']['nth'])(n) <= 150)
fA14 = lambda x: 2 * (x + 3)
N['A14'] = dict(a=fA14(-5), b=[x for x in range(-100, 100) if fA14(x) == 30][0])
N['A15'] = dict(A=P_((1, 1), (4, 1), (1, 3)))
N['A15'].update(B=img('Y(-1)', N['A15']['A']), fixed=[p for p in N['A15']['A'] if ap('D', p) == p])
N['A16'] = dict(R=P_((-4, 1), (-1, 1), (-1, 3)))
N['A16']['S'] = img('R(0,0,90,cw)', N['A16']['R'])
N['A17'] = dict(A=P_((2, -1), (5, -1), (2, -3)))
N['A17']['B'] = img('R(0,0,90,acw)', N['A17']['A'])
N['A18'] = dict(line=[(0, 24), (8, 0)])
N['A18'].update(m=grad(*N['A18']['line']), at4=24 + grad(*N['A18']['line']) * 4)
sA19 = arith(8, 3, 4)
N['A19'] = dict(seq=sA19, nth=nth_from(sA19), on=lin(*nth_from(sA19))(40) == 125)
fA20 = lambda x: x * 2 - 1
N['A20'] = dict(p=[(0, fA20(0)), (3, fA20(3))])
N['A20'].update(im=img('X(0)', N['A20']['p']))
N['A20'].update(line=through(*N['A20']['im']))
N['A21'] = dict(A=(1, 3), B=(3, 7))
N['A21'].update(A_=ap('T(4,0)', N['A21']['A']), B_=ap('T(4,0)', N['A21']['B']))
N['A21'].update(line=through(N['A21']['A_'], N['A21']['B_']))
sA22 = [1700, 2200, 2700]
N['A22'] = dict(nth=nth_from(sA22))
N['A22']['over'] = first(lin(*N['A22']['nth']), lambda t: t > 8000)
N['A23'] = dict(P=(Fr(-2), Fr(0)), Q=(Fr(0), Fr(2)))                     # y = x + 2 meets the axes
N['A23'].update(P_=ap('R(0,0,180,cw)', N['A23']['P']), Q_=ap('R(0,0,180,cw)', N['A23']['Q']))
N['A23']['line'] = through(N['A23']['P_'], N['A23']['Q_'])
aman, bela = arith(40, 15, 60), arith(160, 5, 60)
N['A24'] = dict(a=nth_from(aman[:3]), b=nth_from(bela[:3]))
N['A24']['meet'] = [(n + 1, aman[n]) for n in range(60) if aman[n] == bela[n]]

# ---------------------------------------------------------------- Paper B
N['B1'] = dict(a=arith(7, 9, 6)[4:], b=lin(8, -3)(12), c=(-1 + 5) * 2, d=(0, -6), e=ap('X(0)', (-2, 7)))
N['B2'] = dict(a=ap('T(-6,2)', (4, -1)), b=ap('R(0,0,90,cw)', (-3, 2)), c=10 - 3 * 4, d=arith(50, -7, 5)[4])
N['B3'] = nth_from([11, 8, 5, 2])
N['B4'] = dict(a=position(lin(4, 9), 85), b=position(lin(4, 9), 120), b_n=Fr(120 - 9, 4))
N['B5'] = dict(a=Fr(10, 2) + 6, b=(1 - 6) * 2)
N['B6'] = dict(a=grad((1, -2), (4, 10)), b=grad((-4, 3), (2, -9)))
N['B7'] = dict(a=(-3 - 2, 1 - -3))
N['B7']['b'] = (-N['B7']['a'][0], -N['B7']['a'][1])
N['B8'] = dict(a=ap('Y(1)', (6, 3)), b=ap('D', (-5, 2)))
N['B9'] = dict(a=ap('R(0,0,90,acw)', (5, -1)), b=ap('R(0,0,180,cw)', (5, -1)))
N['B11'] = dict(xs=[-1, 0, 1, 2, 3])
N['B11']['ys'] = [5 - 3 * x for x in N['B11']['xs']]
N['B12'] = dict(m=Fr(1, 2), c=1, pts=[(-4, -1), (0, 1), (4, 3)])
cB13 = [11, 14, 17]
N['B13'] = dict(nth=nth_from(cB13))
N['B13']['most'] = max(n for n in range(1, 100) if lin(*N['B13']['nth'])(n) <= 60)
fB14 = lambda x: 3 * (x - 2)
N['B14'] = dict(a=fB14(-4), b=[x for x in range(-100, 100) if fB14(x) == 21][0])
N['B15'] = dict(A=P_((-3, 3), (-1, 3), (-3, 6)))
N['B15'].update(B=img('X(2)', N['B15']['A']), fixed=[p for p in N['B15']['A'] if ap('E', p) == p])
N['B16'] = dict(R=P_((1, -4), (4, -4), (4, -2)))
N['B16']['S'] = img('R(0,0,90,acw)', N['B16']['R'])
N['B17'] = dict(A=P_((-4, 1), (-2, 1), (-2, 4)))
N['B17']['B'] = img('R(0,0,90,cw)', N['B17']['A'])
N['B18'] = dict(line=[(0, 20), (40, 100)])
N['B18'].update(m=grad(*N['B18']['line']), at15=20 + grad(*N['B18']['line']) * 15)
sB19 = arith(1, 5, 4)
N['B19'] = dict(seq=sB19, nth=nth_from(sB19), on=lin(*nth_from(sB19))(30) == 146)
fB20 = lambda x: x * 3 + 1
N['B20'] = dict(p=[(0, fB20(0)), (2, fB20(2))])
N['B20'].update(im=img('Y(0)', N['B20']['p']))
N['B20'].update(line=through(*N['B20']['im']))
N['B21'] = dict(A=(1, 1), B=(3, 7))
N['B21'].update(A_=ap('T(0,5)', N['B21']['A']), B_=ap('T(0,5)', N['B21']['B']))
N['B21'].update(line=through(N['B21']['A_'], N['B21']['B_']))
sB22 = [350, 470, 590]
N['B22'] = dict(nth=nth_from(sB22))
N['B22']['most'] = max(n for n in range(1, 100) if lin(*N['B22']['nth'])(n) <= 2000)
N['B23'] = dict(P=(Fr(3), Fr(0)), Q=(Fr(0), Fr(6)))                      # y = 6 - 2x meets the axes
N['B23'].update(P_=ap('X(0)', N['B23']['P']), Q_=ap('X(0)', N['B23']['Q']))
N['B23']['line'] = through(N['B23']['P_'], N['B23']['Q_'])
kiran, lata = arith(20, 35, 60), arith(230, 5, 60)
N['B24'] = dict(a=nth_from(kiran[:3]), b=nth_from(lata[:3]))
N['B24']['meet'] = [(n + 1, kiran[n]) for n in range(60) if kiran[n] == lata[n]]

# ---------------------------------------------------------------- Paper C
N['C1'] = dict(a=31 - 4 * 6, b=first(lin(-4, 50), lambda t: t < 0), c=(-1 + 5) * 3, d=Fr(-5, 2),
               e=ap('Y(2)', (4, -1)))
dC2 = (-1 - 3, 4 - -2)
N['C2'] = dict(a=ap('T(%d,%d)' % dC2, (0, 0)), b=ap('R(1,1,90,acw)', (5, 2)),
               c=[x for x in range(-50, 50) if 3 * (x + 2) == -6][0], e=(4, 3 - 4 * 2))
sC2d = [3, 4, 7, 12, 19]
dd = [sC2d[i + 1] - sC2d[i] for i in range(4)]
N['C2']['d'] = sC2d[-1] + dd[-1] + 2
dC3 = Fr(-9 - 11, 9 - 4)
N['C3'] = (dC3, 11 - 4 * dC3)
N['C4'] = first(lin(13, -4), lambda t: t % 10 == 0)
aC5 = Fr(17 + 3, 5)
N['C5'] = dict(a=aC5, fixed=Fr(3, aC5 - 1))
N['C6'] = through((-3, 10), (3, -2))
dC7 = (-2 - 1, 9 - 4)
N['C7'] = dict(a=dC7, b=ap('T(%d,%d)' % dC7, ap('T(%d,%d)' % dC7, ap('T(%d,%d)' % dC7, (5, -8)))))
N['C8'] = dict(a=[a for a in range(-20, 21) if ap('D', (a, 3)) == (3, -2)][0],
               b=[Fr(k, 2) for k in range(-40, 41) if ap('Y(%s)' % Fr(k, 2), (2, 7)) == (2, -1)][0])
N['C9'] = dict(a=ap('R(0,0,90,cw)', (-3, 7)), b=ap('R(2,1,180,cw)', (5, -2)))
N['C10'] = dict(m=grad((0, 90), (6, 0)))
N['C10']['t30'] = Fr(30 - 90) / N['C10']['m']
N['C11'] = dict(xs=[-3, 0, 3, 6])
N['C11']['ys'] = [Fr(6 - 2 * x, 3) for x in N['C11']['xs']]
N['C12'] = dict(m=Fr(-2, 3), c=1, pts=[(-3, 3), (0, 1), (3, -1)])
def border_grey(n): return (n + 2) ** 2 - n * n
N['C13'] = dict(seq=[border_grey(n) for n in (1, 2, 3)])
N['C13']['nth'] = nth_from(N['C13']['seq'])
N['C13']['n60'] = position(border_grey, 60)
N['C13']['white60'] = N['C13']['n60'] ** 2
fC14 = lambda x: (Fr(x, 2) + 3) * 4
N['C14'] = dict(a=fC14(6), b=[x for x in range(-50, 50) if fC14(x) == 0][0], lin=(fC14(1) - fC14(0), fC14(0)))
N['C15'] = dict(A=P_((-2, 1), (0, 1), (0, 4)))
N['C15'].update(B=img('X(1.5)', N['C15']['A']))
N['C16'] = dict(T=P_((0, 3), (3, 3), (0, 5)))
N['C16']['U'] = img('R(-1,2,90,cw)', N['C16']['T'])
N['C17'] = dict(A=P_((2, 1), (5, 1), (2, 3)))
N['C17']['B'] = img('R(1,-1,90,acw)', N['C17']['A'])
N['C18'] = dict(line=[(0, 0), (2, 30), (3, 30), (Fr(9, 2), 0), (5, 0)])
N['C18'].update(out=grad((0, 0), (2, 30)), back=-grad((3, 30), (Fr(9, 2), 0)))
fC19 = lambda n: 4 * n + 3
N['C19'] = dict(p20=fC19(20), line=(4, 3), on=fC19(45) == 183)
N['C19']['refl'] = through(ap('X(0)', (1, fC19(1))), ap('X(0)', (2, fC19(2))))
fC20 = lambda x: (x - 1) * 2
N['C20'] = dict(line=(fC20(1) - fC20(0), fC20(0)), xi=(1, 0), yi=(0, fC20(0)))
N['C20'].update(xi_=ap('R(0,0,180,cw)', N['C20']['xi']), yi_=ap('R(0,0,180,cw)', N['C20']['yi']))
N['C20']['im'] = through(N['C20']['xi_'], N['C20']['yi_'])
N['C21'] = dict(T=P_((0, 0), (6, 0), (3, 3)))
N['C21']['im'] = img('R(3,3,90,acw)', N['C21']['T'])
N['C22'] = dict(line=through((2, 5), (6, 25)))
N['C22']['t300'] = position(lin(*N['C22']['line']), 300)
N['C23'] = dict(X=(150, 600), Y=(250, 0))
N['C23'].update(x4=600 + 150 * 4, meet=[(m, 600 + 150 * m) for m in range(0, 11) if 600 + 150 * m == 250 * m],
                x9=600 + 150 * 9, y9=250 * 9)
N['C24'] = dict(T=P_((1, 2), (4, 2), (1, 4)))
N['C24']['half'] = img('R(0,0,180,cw)', N['C24']['T'])
N['C24']['fin'] = img('Y(0)', N['C24']['half'])

# ---------------------------------------------------------------- Paper D
sD1a = [2]
for _ in range(3): sD1a.append(3 * sD1a[-1] - 1)
N['D1'] = dict(a=sD1a[3], b=first(lin(7, -31), lambda t: t > 0), c=Fr(-1 + 9, 4), d=grad((-1, -4), (3, 2)),
               e=ap('R(1,0,90,cw)', (3, -2)))
fib4 = [(a_, b_) for a_ in range(-30, 31) for b_ in range(-30, 31) if a_ + b_ == 9 and a_ + 2 * b_ == 14]
N['D2'] = dict(a=ap('E', (-4, 1)), b=ap('Y(0)', ap('T(-2,7)', (5, 3))),
               c=[x for x in range(-50, 50) if 2 * (5 - x) == 16][0], d=fib4, e=(3, -4))
dD3 = Fr(102 - 52, 20 - 10)
N['D3'] = (dD3, 52 - 10 * dD3)
N['D4'] = len([n for n in range(1, 500) if 100 < 6 * n + 5 < 200])
aD5 = Fr(21, 3) - 2
N['D5'] = dict(a=aD5, zero=-aD5)
N['D6'] = dict(line=through((2, 7), (6, -5)))
N['D6']['xint'] = -N['D6']['line'][1] / N['D6']['line'][0]
N['D7'] = dict(a=(4 * 3 - 5, 4 * -2 + 1))
N['D7']['b'] = (-N['D7']['a'][0], -N['D7']['a'][1])
N['D8'] = dict(k=[k for k in range(-20, 21) if ap('D', (k, 2 * k)) == (6, 3)][0])
N['D9'] = ap('R(2,-1,90,cw)', (4, 3))                                     # undo the anticlockwise turn
N['D10'] = dict(m=grad((0, 120), (15, 30)))
N['D10']['empty'] = Fr(-120) / N['D10']['m']
N['D11'] = dict(xs=[-2, 0, 2, 4, 6])
N['D11']['ys'] = [3 - Fr(x, 2) for x in N['D11']['xs']]
N['D12'] = dict(line=through((2, -1), (6, 5)), pts=[(2, -1), (4, 2), (6, 5)])
N['D13'] = dict(nth=nth_from(arith(6, 4, 3)))
N['D13']['need'] = first(lin(*N['D13']['nth']), lambda t: t >= 95)
fD14 = lambda x: 3 * x - 5
gD14 = lambda y: Fr(y + 5, 3)
N['D14'] = dict(same=[Fr(k, 2) for k in range(-40, 41) if fD14(Fr(k, 2)) == gD14(Fr(k, 2))])
N['D15'] = dict(A=P_((1, 2), (4, 2), (1, 4)))
N['D15']['B'] = img('Y(0.5)', N['D15']['A'])
N['D16'] = dict(P=P_((-4, 2), (-4, 5), (-2, 2)))
N['D16']['Q'] = img('R(-1,2,90,cw)', N['D16']['P'])
N['D17'] = dict(a=ap('T(3,-2)', ap('X(0)', (4, 1))), b=ap('T(3,-2)', ap('X(0)', (0, 5))))
N['D18'] = dict(line=[(0, 20), (12, 200), (32, 200), (60, 60)])
N['D18'].update(up=grad((0, 20), (12, 200)), down=grad((32, 200), (60, 60)))
N['D18']['t140'] = [Fr(140 - 20) / N['D18']['up'], 32 + Fr(140 - 200) / N['D18']['down']]
fD19 = lambda n: 3 * n + 4
sD19q = [31, 28, 25, 22]
N['D19'] = dict(p=[fD19(n) for n in (1, 2, 3)], qn=nth_from(sD19q))
N['D19']['meet'] = [(n, fD19(n)) for n in range(1, 100) if fD19(n) == lin(*N['D19']['qn'])(n)]
fD20 = lambda x: x * 2 + 6
N['D20'] = dict(p=[(0, fD20(0)), (-3, fD20(-3))])
N['D20']['im'] = img('D', N['D20']['p'])
N['D20']['line'] = through(*N['D20']['im'])
N['D20']['meet'] = [(Fr(x), fD20(x)) for x in range(-50, 50) if fD20(x) == Fr(x, 2) - 3]
N['D21'] = dict(T=P_((0, 0), (3, 6), (0, 6)))
N['D21']['im'] = img('T(2,-3)', N['D21']['T'])
N['D21']['line'] = through(N['D21']['im'][0], N['D21']['im'][1])
N['D22'] = dict(A=(-2, 30), B=(-1, 20))
N['D22'].update(meet=[(t, 30 - 2 * t) for t in range(0, 16) if 30 - 2 * t == 20 - t],
                outA=first(lambda t: 30 - 2 * t, lambda h: h == 0)[0])
N['D23'] = dict(A=P_((-5, 1), (-2, 1), (-2, 3)))
N['D23']['B'] = img('R(0,0,90,cw)', N['D23']['A'])
N['D23']['C'] = img('Y(0)', N['D23']['B'])
N['D24'] = dict(zara=nth_from([20, 17, 14, 11]), zwrong=lin(3, 17)(1), dev=(-3, 2))
n = N

# =====================================================================================================
# 2. Figures — each drawn from the same data as its answers
# =====================================================================================================
def gridline(v, lo, step):
    return Fr(Fr(v) - Fr(lo)) / Fr(step) == int(Fr(Fr(v) - Fr(lo)) / Fr(step))

def line_pts(m, c, x0, x1): return [[(x0, m * x0 + c), (x1, m * x1 + c)]]

G = {
 # blank grids for plotting (11.2): sized from the table each must hold
 'A11': Graph(-2, 4, 1, -5, 9, 1, w_mm=66, h_mm=84),
 'B11': Graph(-2, 4, 1, -5, 9, 1, w_mm=66, h_mm=84),
 'C11': Graph(-4, 7, 1, -3, 5, 1, sq_mm=7.0),
 'D11': Graph(-3, 7, 1, -2, 5, 1, sq_mm=7.0),
 # drawn lines to read (11.3)
 'A12': Graph(-2, 3, 1, -5, 8, 1, w_mm=60, h_mm=84, lines=line_pts(-3, 2, -2, 3)),
 'B12': Graph(-5, 5, 1, -3, 5, 1, sq_mm=6.5, lines=line_pts(Fr(1, 2), 1, -5, 5)),
 'C12': Graph(-4, 5, 1, -3, 5, 1, sq_mm=6.5, lines=line_pts(Fr(-2, 3), 1, -4, 5)),
 'D12': Graph(-1, 7, 1, -2, 6, 1, sq_mm=6.5, lines=line_pts(Fr(3, 2), -4, -1, 7)),
 # graphs in context (11.4)
 'A18': Graph(0, 8, 1, 0, 24, 2, w_mm=88, h_mm=66, lines=[N['A18']['line']], xt='time (hours)', yt='height (cm)'),
 'B18': Graph(0, 40, 5, 0, 100, 10, w_mm=96, h_mm=66, lines=[N['B18']['line']], xt='time (minutes)', yt='charge (%)'),
 'C18': Graph(0, 5, Fr(1, 2), 0, 35, 5, w_mm=100, h_mm=60, xl=2, lines=[N['C18']['line']],
              xt='time (hours)', yt='distance from home (km)'),
 'C23': Graph(0, 10, 1, 0, 2500, 100, w_mm=100, h_mm=88, yl=5,
              lines=[[(0, 600), (10, 2100)], [(0, 0), (10, 2500)]],
              labels=[(Fr(86, 10), 1680, 'Club X'), (Fr(74, 10), 2260, 'Club Y')],
              xt='months', yt='total paid (₹)'),
 'D18': Graph(0, 60, 2, 0, 220, 20, w_mm=120, h_mm=70, xl=5, lines=[N['D18']['line']],
              xt='time (minutes)', yt='temperature (°C)'),
 'D22': Graph(0, 16, 1, 0, 32, 2, w_mm=96, h_mm=72, lines=[[(0, 30), (15, 0)], [(0, 20), (16, 4)]],
              labels=[(Fr(3, 2), 28, 'candle A'), (Fr(12, 10), Fr(205, 10), 'candle B')],
              xt='time (hours)', yt='height (cm)'),
 # transformation grids (14.3-14.5)
 'A15': TGrid((-2, 6, -6, 5), 4.6, shapes=[shape(n['A15']['A'], 'A')], mirrors=['Y(-1)'], blank_for=[n['A15']['B']]),
 'A16': TGrid((-5, 5, -2, 5), 4.8, shapes=[shape(n['A16']['R'], 'R')], blank_for=[n['A16']['S']]),
 'A17': TGrid((-2, 6, -4, 6), 4.6, shapes=[shape(n['A17']['A'], 'A'), shape(n['A17']['B'], 'B', 'img')]),
 'B15': TGrid((-4, 8, -1, 7), 4.6, shapes=[shape(n['B15']['A'], 'A')], mirrors=['X(2)'], blank_for=[n['B15']['B']]),
 'B16': TGrid((-5, 5, -5, 5), 4.6, shapes=[shape(n['B16']['R'], 'R')], blank_for=[n['B16']['S']]),
 'B17': TGrid((-5, 5, -1, 5), 4.8, shapes=[shape(n['B17']['A'], 'A'), shape(n['B17']['B'], 'B', 'img')]),
 'C15': TGrid((-3, 6, -1, 5), 5.0, shapes=[shape(n['C15']['A'], 'A')], mirrors=['X(1.5)'], blank_for=[n['C15']['B']]),
 'C16': TGrid((-3, 4, -3, 6), 5.0, shapes=[shape(n['C16']['T'], 'T')], centres=[(-1, 2)], blank_for=[n['C16']['U']]),
 'C17': TGrid((-4, 6, -2, 4), 5.0, shapes=[shape(n['C17']['A'], 'A'), shape(n['C17']['B'], 'B', 'img')]),
 'D15': TGrid((-1, 5, -4, 5), 5.0, shapes=[shape(n['D15']['A'], 'A'), shape(n['D15']['B'], 'B', 'img')]),
 'D16': TGrid((-5, 3, -1, 6), 5.0, shapes=[shape(n['D16']['P'], 'P'), shape(n['D16']['Q'], 'Q', 'img')]),
 'D23': TGrid((-6, 6, -6, 6), 4.4, shapes=[shape(n['D23']['A'], 'A')], blank_for=[n['D23']['B'], n['D23']['C']]),
}

# =====================================================================================================
# 3. The papers
# =====================================================================================================
SEC1 = 'Section 1 — quick fire'
SEC2 = 'Section 2 — short answers'
SEC3 = 'Section 3 — multi-step'
SEC4 = 'Section 4 — problems'

INSTR = [
 'Answer <b>every</b> question in the space provided. Show your working — method marks are '
 'awarded even when the final answer is wrong.',
 'No calculator. You need a sharp pencil, a <b>ruler</b> and, if you have it, a small square of <b>tracing paper</b>.',
 '<b>75 minutes for 80 marks</b> — about a minute a mark. If a 3-mark question has taken you '
 'five minutes, leave it and come back to it.',
 'No formulas and no methods are given anywhere on this paper — not one. Remembering the right '
 'one is part of what is being tested.',
 'Draw every line with a ruler. When you draw an image on a grid, label it with the letter the question gives.',
 'The mark for each question is shown in square brackets on the right.',
]
INSTR_HARD = INSTR + [
 'Nothing tells you which unit a question belongs to, and several need two units at once. '
 'Work out what you are being asked before you start writing.',
]
END_MED  = ('End of paper. Before you hand it in, check one answer from each unit by running it backwards: a term '
            'back into its rule, a point back into its equation, an image back through its move.')
END_HARD = ('End of paper. Go back to the two questions you were least sure of. On a mock, the '
            'marks you find in the last five minutes are the cheapest ones on the paper.')

TABLE = lambda xs, shown: [['x'] + [q(x) for x in xs], ['y'] + [shown.get(x, '') for x in xs]]

# ================================================================= PAPER A
A_Q = [
 {'section': SEC1, 'text': 'Write down the answer to each of these.', 'marks': 5,
  'parts': [P('(a)', 'Write down the next two terms of the sequence &nbsp;62, 55, 48, 41, &hellip;', 1, 16),
            P('(b)', 'A sequence has nth term ' + nth(6, -1) + '. Write down its 10th term.', 1, 16),
            P('(c)', machine('&times; 3', '+ 4') + ' &nbsp; Find the output when the input is 6.', 1, 16),
            P('(d)', 'Write down the gradient of the line y = 7x &minus; 2.', 1, 16),
            P('(e)', 'The point (3, &minus;5) is reflected in the x-axis. Write down its image.', 1, 16)]},
 {'text': 'Write down the answer to each of these.', 'marks': 5,
  'parts': [P('(a)', 'The point (&minus;2, 4) is translated by ' + vec(5, -3) + '. Write down its image.', 1, 16),
            P('(b)', 'The point (4, 1) is rotated through 180&deg; about the origin. Write down its image.', 1, 16),
            P('(c)', 'y = 4x + 9. Find y when x = &minus;3.', 1, 16),
            P('(d)', 'A sequence has first term 7 and term-to-term rule <i>subtract 4</i>. Write down its 4th term.', 1, 16),
            P('(e)', 'Which of these lines is parallel to y = 2x + 1?<br/><b>y = x + 2</b> &nbsp;&nbsp; '
                     '<b>y = 2x &minus; 7</b> &nbsp;&nbsp; <b>y = &minus;2x + 1</b>', 1, 14)]},

 {'section': SEC2, 'text': 'Find the nth term of the sequence &nbsp;7, 12, 17, 22, &hellip;', 'marks': 2, 'space': 26},
 {'text': 'A sequence has nth term ' + nth(6, -5) + '.', 'marks': 2,
  'parts': [P('(a)', 'Which term of the sequence is 91?', 1, 20),
            P('(b)', 'Is 150 a term of the sequence? Show how you decide.', 1, 22)]},
 {'text': 'Here is a function machine: &nbsp; ' + machine('&minus; 3', '&times; 4'), 'marks': 2,
  'parts': [P('(a)', 'Find the output when the input is 5.', 1, 16),
            P('(b)', 'Find the input when the output is 36.', 1, 20)]},
 {'text': 'Work out the gradient of the straight line through each pair of points.', 'marks': 2,
  'parts': [P('(a)', '(2, 1) and (5, 13)', 1, 20), P('(b)', '(0, 6) and (4, &minus;2)', 1, 20)]},
 {'text': 'A translation maps the point A(&minus;3, 2) onto A&prime;(1, &minus;4).', 'marks': 2,
  'parts': [P('(a)', 'Write down the column vector of the translation.', 1, 18),
            P('(b)', 'Write down the column vector that maps A&prime; back onto A.', 1, 18)]},
 {'text': 'Answer these without drawing.', 'marks': 2,
  'parts': [P('(a)', 'Reflect the point (7, &minus;1) in the line x = 3.', 1, 16),
            P('(b)', 'Reflect the point (&minus;4, 3) in the line y = &minus;x.', 1, 16)]},
 {'text': 'The point (3, 4) is rotated about the origin.', 'marks': 2,
  'parts': [P('(a)', 'Write down its image after a rotation of 90&deg; clockwise.', 1, 16),
            P('(b)', 'Write down its image after a rotation of 90&deg; anticlockwise.', 1, 16)]},
 {'text': 'A hall charges ' + RS + 'C to hire it for h hours, where C = 60h + 200. A graph of C against h is a straight line.',
  'marks': 2,
  'parts': [P('(a)', 'What does the 200 represent?', 1, 16), P('(b)', 'What does the 60 represent?', 1, 16)]},

 {'section': SEC3, 'text': 'This question is about the line y = 3x &minus; 1.', 'marks': 3,
  'parts': [P('(a)', 'Complete the table of values.', 1, grid=TABLE(N['A11']['xs'], {1: '2'})),
            P('(b)', 'On the grid, draw the line y = 3x &minus; 1 for values of x from &minus;1 to 3.', 2, fig=G['A11'])]},
 {'text': 'A straight line is drawn on the grid.', 'marks': 3, 'fig': G['A12'],
  'parts': [P('(a)', 'Work out the gradient of the line.', 1, 20),
            P('(b)', 'Write down the coordinates of the point where it crosses the y-axis.', 1, 12),
            P('(c)', 'Write down the equation of the line.', 1, 12)]},
 {'text': 'Chairs are stacked on top of each other. A stack of 1 chair is 82 cm tall, a stack of 2 chairs is '
          '88 cm tall and a stack of 3 chairs is 94 cm tall.', 'marks': 3,
  'parts': [P('(a)', 'Find an expression for the height of a stack of n chairs.', 2, 22),
            P('(b)', 'A doorway is 150 cm high. What is the largest stack of chairs that will fit through it standing up?', 1, 20)]},
 {'text': 'A function is &nbsp;x &rarr; 2(x + 3).', 'marks': 3,
  'parts': [P('(a)', 'Find the output when the input is &minus;5.', 1, 14),
            P('(b)', 'Find the input that gives an output of 30.', 1, 18),
            P('(c)', 'Write the inverse function in the form x &rarr; &hellip;', 1, 16)]},
 {'text': 'Triangle A is drawn on the grid, with the line y = &minus;1.', 'marks': 3, 'fig': G['A15'],
  'parts': [P('(a)', 'Reflect triangle A in the line y = &minus;1. Label the image B.', 2),
            P('(b)', 'Triangle A is reflected in the line y = x instead. Which corner of A does not move? Explain how you know.', 1, 16)]},
 {'text': 'Triangle R is drawn on the grid.', 'marks': 3, 'fig': G['A16'],
  'parts': [P('(a)', 'Rotate triangle R through 90&deg; clockwise about the origin. Label the image S.', 2),
            P('(b)', 'Write down the coordinates of the three corners of S.', 1, 12)]},
 {'text': 'Triangle A and its image B are drawn on the grid. Describe fully the single transformation that maps A onto B.',
  'marks': 3, 'fig': G['A17'], 'space': 18},
 {'text': 'A candle is lit and burns down at a steady rate. The graph shows its height.', 'marks': 3, 'fig': G['A18'],
  'parts': [P('(a)', 'Use the graph to find the height of the candle after 4 hours.', 1, 12),
            P('(b)', 'Work out the gradient of the line, with its units.', 1, 18),
            P('(c)', 'What does the point where the line meets the height axis represent?', 1, 14)]},

 {'section': SEC4, 'text': 'The first four terms of the sequence 8, 11, 14, 17, &hellip; are plotted as the points '
          '(position, term): (1, 8), (2, 11), (3, 14) and (4, 17). They lie on a straight line.', 'marks': 5,
  'parts': [P('(a)', 'Find the nth term of the sequence.', 2, 22),
            P('(b)', 'Write down the gradient of the straight line and the coordinates of the point where it crosses the y-axis.', 2, 22),
            P('(c)', 'Is the point (40, 125) on the line? Say what your answer tells you about the sequence.', 1, 18)]},
 {'text': 'A function machine is &nbsp; ' + machine('&times; 2', '&minus; 1', a='x', z='y'), 'marks': 5,
  'parts': [P('(a)', 'Write the function as an equation, y = &hellip;', 1, 12),
            P('(b)', 'Find y when x = 0, and y when x = 3. Write your answers as two points (x, y).', 1, 16),
            P('(c)', 'The graph of the function is reflected in the y-axis. Write down the images of your two points.', 1, 16),
            P('(d)', 'Find the gradient and the equation of the reflected line.', 2, 24)]},
 {'text': 'The points A(1, 3) and B(3, 7) lie on the line y = 2x + 1.', 'marks': 5,
  'parts': [P('(a)', 'Both points are translated by ' + vec(4, 0) + '. Write down their images, A&prime; and B&prime;.', 1, 14),
            P('(b)', 'Work out the gradient of the line through A&prime; and B&prime;.', 1, 18),
            P('(c)', 'Find the equation of the line through A&prime; and B&prime;.', 2, 24),
            P('(d)', 'Without calculating, explain why the gradient did not change.', 1, 16)]},
 {'text': 'A gym charges a joining fee and then the same amount every month. Neha has paid ' + RS + '1700 in total '
          'by the end of month 1, ' + RS + '2200 by the end of month 2 and ' + RS + '2700 by the end of month 3.', 'marks': 5,
  'parts': [P('(a)', 'Find an expression for the total she has paid by the end of month n.', 2, 22),
            P('(b)', 'A graph of total paid against months is a straight line. What do its gradient and its intercept represent?', 1, 18),
            P('(c)', 'In which month does her total first go above ' + RS + '8000?', 2, 24)]},
 {'text': 'The line y = x + 2 crosses the x-axis at P and the y-axis at Q. O is the origin.', 'marks': 5,
  'parts': [P('(a)', 'Find the coordinates of P and of Q.', 2, 20),
            P('(b)', 'Triangle OPQ is rotated through 180&deg; about O. Write down the images of P and Q.', 1, 14),
            P('(c)', 'Find the equation of the line through the two images.', 2, 24)]},
 {'text': 'Aman has ' + RS + '40 at the end of week 1 and saves ' + RS + '15 more every week. Bela has ' + RS + '160 at '
          'the end of week 1 and saves ' + RS + '5 more every week.', 'marks': 5,
  'parts': [P('(a)', 'Write an expression for the amount each of them has at the end of week n.', 2, 22),
            P('(b)', 'In which week do they have the same amount, and how much is it?', 2, 26),
            P('(c)', 'Graphs of amount against week are drawn for both. Which line is steeper? How can you tell without drawing them?', 1, 16)]},
]
A = {'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper A', 'meta': 'Medium · Non-calculator · 75 minutes · 80 marks',
     'marks': 80, 'instructions': INSTR, 'footer': 'Paper A · Medium · ' + UNITS, 'endnote': END_MED, 'questions': A_Q}

# ================================================================= PAPER B
B_Q = [
 {'section': SEC1, 'text': 'Write down the answer to each of these.', 'marks': 5,
  'parts': [P('(a)', 'Write down the next two terms of the sequence &nbsp;7, 16, 25, 34, &hellip;', 1, 16),
            P('(b)', 'A sequence has nth term ' + nth(8, -3) + '. Write down its 12th term.', 1, 16),
            P('(c)', machine('+ 5', '&times; 2') + ' &nbsp; Find the output when the input is &minus;1.', 1, 16),
            P('(d)', 'Write down the coordinates of the point where y = 4x &minus; 6 crosses the y-axis.', 1, 16),
            P('(e)', 'The point (&minus;2, 7) is reflected in the y-axis. Write down its image.', 1, 16)]},
 {'text': 'Write down the answer to each of these.', 'marks': 5,
  'parts': [P('(a)', 'The point (4, &minus;1) is translated by ' + vec(-6, 2) + '. Write down its image.', 1, 16),
            P('(b)', 'The point (&minus;3, 2) is rotated 90&deg; clockwise about the origin. Write down its image.', 1, 16),
            P('(c)', 'y = 10 &minus; 3x. Find y when x = 4.', 1, 16),
            P('(d)', 'A sequence has first term 50 and term-to-term rule <i>subtract 7</i>. Write down its 5th term.', 1, 16),
            P('(e)', 'Which of these lines is the steepest?<br/><b>y = 3x + 8</b> &nbsp;&nbsp; <b>y = 5x &minus; 1</b> '
                     '&nbsp;&nbsp; <b>y = 4x + 10</b>', 1, 14)]},

 {'section': SEC2, 'text': 'Find the nth term of the sequence &nbsp;11, 8, 5, 2, &hellip;', 'marks': 2, 'space': 26},
 {'text': 'A sequence has nth term ' + nth(4, 9) + '.', 'marks': 2,
  'parts': [P('(a)', 'Which term of the sequence is 85?', 1, 20),
            P('(b)', 'Is 120 a term of the sequence? Show how you decide.', 1, 22)]},
 {'text': 'Here is a function machine: &nbsp; ' + machine('&divide; 2', '+ 6'), 'marks': 2,
  'parts': [P('(a)', 'Find the output when the input is 10.', 1, 16),
            P('(b)', 'Find the input when the output is 1.', 1, 20)]},
 {'text': 'Work out the gradient of the straight line through each pair of points.', 'marks': 2,
  'parts': [P('(a)', '(1, &minus;2) and (4, 10)', 1, 20), P('(b)', '(&minus;4, 3) and (2, &minus;9)', 1, 20)]},
 {'text': 'A translation maps the point P(2, &minus;3) onto P&prime;(&minus;3, 1).', 'marks': 2,
  'parts': [P('(a)', 'Write down the column vector of the translation.', 1, 18),
            P('(b)', 'Write down the column vector that maps P&prime; back onto P.', 1, 18)]},
 {'text': 'Answer these without drawing.', 'marks': 2,
  'parts': [P('(a)', 'Reflect the point (6, 3) in the line y = 1.', 1, 16),
            P('(b)', 'Reflect the point (&minus;5, 2) in the line y = x.', 1, 16)]},
 {'text': 'The point (5, &minus;1) is rotated about the origin.', 'marks': 2,
  'parts': [P('(a)', 'Write down its image after a rotation of 90&deg; anticlockwise.', 1, 16),
            P('(b)', 'Write down its image after a rotation of 180&deg;.', 1, 16)]},
 {'text': 'A tank holds V litres of water t minutes after a tap is opened, where V&nbsp;=&nbsp;500&nbsp;&minus;&nbsp;20t. '
          'A graph of V against t is a straight line.', 'marks': 2,
  'parts': [P('(a)', 'What does the 500 represent?', 1, 16), P('(b)', 'What does the &minus;20 represent?', 1, 16)]},

 {'section': SEC3, 'text': 'This question is about the line y = 5 &minus; 3x.', 'marks': 3,
  'parts': [P('(a)', 'Complete the table of values.', 1, grid=TABLE(N['B11']['xs'], {1: '2'})),
            P('(b)', 'On the grid, draw the line y = 5 &minus; 3x for values of x from &minus;1 to 3.', 2, fig=G['B11'])]},
 {'text': 'A straight line is drawn on the grid.', 'marks': 3, 'fig': G['B12'],
  'parts': [P('(a)', 'Work out the gradient of the line.', 1, 20),
            P('(b)', 'Write down the coordinates of the point where it crosses the y-axis.', 1, 12),
            P('(c)', 'Write down the equation of the line.', 1, 12)]},
 {'text': 'Paper cups are stacked inside each other. A stack of 1 cup is 11 cm tall, a stack of 2 cups is 14 cm tall '
          'and a stack of 3 cups is 17 cm tall.', 'marks': 3,
  'parts': [P('(a)', 'Find an expression for the height of a stack of n cups.', 2, 22),
            P('(b)', 'A shelf has 60 cm of space above it. What is the largest stack of cups that fits?', 1, 20)]},
 {'text': 'A function is &nbsp;x &rarr; 3(x &minus; 2).', 'marks': 3,
  'parts': [P('(a)', 'Find the output when the input is &minus;4.', 1, 14),
            P('(b)', 'Find the input that gives an output of 21.', 1, 18),
            P('(c)', 'Write the inverse function in the form x &rarr; &hellip;', 1, 16)]},
 {'text': 'Triangle A is drawn on the grid, with the line x = 2.', 'marks': 3, 'fig': G['B15'],
  'parts': [P('(a)', 'Reflect triangle A in the line x = 2. Label the image B.', 2),
            P('(b)', 'Triangle A is reflected in the line y = &minus;x instead. Which corner of A does not move? Explain how you know.', 1, 16)]},
 {'text': 'Triangle R is drawn on the grid.', 'marks': 3, 'fig': G['B16'],
  'parts': [P('(a)', 'Rotate triangle R through 90&deg; anticlockwise about the origin. Label the image S.', 2),
            P('(b)', 'Write down the coordinates of the three corners of S.', 1, 12)]},
 {'text': 'Triangle A and its image B are drawn on the grid. Describe fully the single transformation that maps A onto B.',
  'marks': 3, 'fig': G['B17'], 'space': 18},
 {'text': 'A phone is put on charge. The graph shows its battery charge.', 'marks': 3, 'fig': G['B18'],
  'parts': [P('(a)', 'Use the graph to find the charge after 15 minutes.', 1, 12),
            P('(b)', 'Work out the gradient of the line, with its units.', 1, 18),
            P('(c)', 'What does the point where the line meets the charge axis represent?', 1, 14)]},

 {'section': SEC4, 'text': 'The first four terms of the sequence 1, 6, 11, 16, &hellip; are plotted as the points '
          '(position, term): (1, 1), (2, 6), (3, 11) and (4, 16). They lie on a straight line.', 'marks': 5,
  'parts': [P('(a)', 'Find the nth term of the sequence.', 2, 22),
            P('(b)', 'Write down the gradient of the straight line and the coordinates of the point where it crosses the y-axis.', 2, 22),
            P('(c)', 'Is the point (30, 146) on the line? Say what your answer tells you about the sequence.', 1, 18)]},
 {'text': 'A function machine is &nbsp; ' + machine('&times; 3', '+ 1', a='x', z='y'), 'marks': 5,
  'parts': [P('(a)', 'Write the function as an equation, y = &hellip;', 1, 12),
            P('(b)', 'Find y when x = 0, and y when x = 2. Write your answers as two points (x, y).', 1, 16),
            P('(c)', 'The graph of the function is reflected in the x-axis. Write down the images of your two points.', 1, 16),
            P('(d)', 'Find the gradient and the equation of the reflected line.', 2, 24)]},
 {'text': 'The points A(1, 1) and B(3, 7) lie on the line y = 3x &minus; 2.', 'marks': 5,
  'parts': [P('(a)', 'Both points are translated by ' + vec(0, 5) + '. Write down their images, A&prime; and B&prime;.', 1, 14),
            P('(b)', 'Work out the gradient of the line through A&prime; and B&prime;.', 1, 18),
            P('(c)', 'Find the equation of the line through A&prime; and B&prime;.', 2, 24),
            P('(d)', 'Explain why the new line crosses the y-axis exactly 5 units higher than the old one.', 1, 16)]},
 {'text': 'A shop hires out bikes. Hiring a bike costs ' + RS + '350 for 1 day, ' + RS + '470 for 2 days and '
          + RS + '590 for 3 days.', 'marks': 5,
  'parts': [P('(a)', 'Find an expression for the cost of hiring a bike for n days.', 2, 22),
            P('(b)', 'A graph of cost against days is a straight line. What do its gradient and its intercept represent?', 1, 18),
            P('(c)', 'Dev has ' + RS + '2000. What is the largest number of days he can hire a bike for?', 2, 24)]},
 {'text': 'The line y = 6 &minus; 2x crosses the x-axis at P and the y-axis at Q. O is the origin.', 'marks': 5,
  'parts': [P('(a)', 'Find the coordinates of P and of Q.', 2, 20),
            P('(b)', 'Triangle OPQ is reflected in the y-axis. Write down the images of P and Q.', 1, 14),
            P('(c)', 'Find the equation of the line through the two images.', 2, 24)]},
 {'text': 'Kiran has ' + RS + '20 at the end of week 1 and saves ' + RS + '35 more every week. Lata has ' + RS + '230 '
          'at the end of week 1 and saves ' + RS + '5 more every week.', 'marks': 5,
  'parts': [P('(a)', 'Write an expression for the amount each of them has at the end of week n.', 2, 22),
            P('(b)', 'In which week do they have the same amount, and how much is it?', 2, 26),
            P('(c)', 'Graphs of amount against week are drawn for both. Which line is steeper? How can you tell without drawing them?', 1, 16)]},
]
BP = {'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper B', 'meta': 'Medium · Non-calculator · 75 minutes · 80 marks',
      'marks': 80, 'instructions': INSTR, 'footer': 'Paper B · Medium · ' + UNITS, 'endnote': END_MED, 'questions': B_Q}

# ================================================================= PAPER C
C_Q = [
 {'section': SEC1, 'text': 'Write down the answer to each of these.', 'marks': 5,
  'parts': [P('(a)', 'A linear sequence has common difference 6 and 5th term 31. Write down its first term.', 1, 16),
            P('(b)', 'A sequence has nth term ' + nth(-4, 50) + '. Write down its first negative term.', 1, 16),
            P('(c)', machine('&divide; 3', '&minus; 5') + ' &nbsp; Which input gives an output of &minus;1?', 1, 16),
            P('(d)', 'Write down the gradient of the line 5x + 2y = 8.', 1, 18),
            P('(e)', 'The point (4, &minus;1) is reflected in the line y = 2. Write down its image.', 1, 16)]},
 {'text': 'Write down the answer to each of these.', 'marks': 5,
  'parts': [P('(a)', 'A translation maps (3, &minus;2) onto (&minus;1, 4). Where does it map the origin?', 1, 16),
            P('(b)', 'The point (5, 2) is rotated 90&deg; anticlockwise about (1, 1). Write down its image.', 1, 18),
            P('(c)', 'y = 3(x + 2). Find x when y = &minus;6.', 1, 16),
            P('(d)', 'Write down the next term of the sequence &nbsp;3, 4, 7, 12, 19, &hellip;', 1, 16),
            P('(e)', 'Write down the equation of the line parallel to y = 4x &minus; 1 that passes through (2, 3).', 1, 18)]},

 {'section': SEC2, 'text': 'A linear sequence has 4th term 11 and 9th term &minus;9. Find its nth term.', 'marks': 2, 'space': 30},
 {'text': 'Find the first term of the sequence with nth term ' + nth(13, -4) + ' that is a multiple of 10.', 'marks': 2, 'space': 30},
 {'text': 'A function machine does ' + machine('&times; a', '&minus; 3') + '. It maps 5 &rarr; 17.', 'marks': 2,
  'parts': [P('(a)', 'Find a.', 1, 14), P('(b)', 'Which input does the machine leave unchanged?', 1, 20)]},
 {'text': 'Find the equation of the straight line through (&minus;3, 10) and (3, &minus;2). Give it in the form y = mx + c.',
  'marks': 2, 'space': 30},
 {'text': 'A translation maps (1, 4) onto (&minus;2, 9).', 'marks': 2,
  'parts': [P('(a)', 'Write down its column vector.', 1, 18),
            P('(b)', 'The same translation is applied three times to the point (5, &minus;8). Where does the point end up?', 1, 18)]},
 {'text': 'Find the unknown in each reflection.', 'marks': 2,
  'parts': [P('(a)', 'The point (a, 3) is reflected in the line y = x and lands on (3, &minus;2). Find a.', 1, 16),
            P('(b)', 'The point (2, 7) is reflected in the line y = k and lands on (2, &minus;1). Find k.', 1, 16)]},
 {'text': 'Each of these is an image. Find the point it came from.', 'marks': 2,
  'parts': [P('(a)', 'After a rotation of 90&deg; anticlockwise about the origin, Q lands on (&minus;3, 7). Find Q.', 1, 18),
            P('(b)', 'After a rotation of 180&deg; about (2, 1), R lands on (5, &minus;2). Find R.', 1, 18)]},
 {'text': 'A phone&rsquo;s battery drains at a steady rate. On a graph of charge (%) against time (hours), the line '
          'goes from (0, 90) to (6, 0).', 'marks': 2,
  'parts': [P('(a)', 'Work out the gradient of the line, and say what it means.', 1, 18),
            P('(b)', 'After how long is the charge 30%?', 1, 16)]},

 {'section': SEC3, 'text': 'This question is about the line 2x + 3y = 6.', 'marks': 3,
  'parts': [P('(a)', 'Complete the table of values.', 1, grid=TABLE(N['C11']['xs'], {0: '2'})),
            P('(b)', 'On the grid, draw the line 2x + 3y = 6 for values of x from &minus;3 to 6.', 2, fig=G['C11'])]},
 {'text': 'A straight line is drawn on the grid.', 'marks': 3, 'fig': G['C12'],
  'parts': [P('(a)', 'Work out the gradient of the line.', 2, 24),
            P('(b)', 'Write down the equation of the line.', 1, 14)]},
 {'text': 'Each pattern in a sequence is a square of n &times; n white tiles with a border, one tile wide, of grey tiles '
          'all the way round it.', 'marks': 3,
  'parts': [P('(a)', 'Find the number of grey tiles in patterns 1, 2 and 3, and hence an nth term for the number of grey tiles.', 2, 30),
            P('(b)', 'A pattern has 60 grey tiles. How many white tiles does it have?', 1, 18)],
  'tip': 'A quick sketch of pattern 2 is worth the ten seconds it takes.'},
 {'text': 'A three-stage function machine: &nbsp; ' + machine('&divide; 2', '+ 3', '&times; 4', a='x', z='y'), 'marks': 3,
  'parts': [P('(a)', 'Find y when x = 6.', 1, 12), P('(b)', 'Find x when y = 0.', 1, 16),
            P('(c)', 'Write y in terms of x. Simplify your answer.', 1, 18)]},
 {'text': 'Triangle A is drawn on the grid, with the line x = 1.5.', 'marks': 3, 'fig': G['C15'],
  'parts': [P('(a)', 'Reflect triangle A in the line x = 1.5. Label the image B.', 2),
            P('(b)', 'The point (k, 2) does not move under this reflection. Find k.', 1, 12)]},
 {'text': 'Triangle T and the point (&minus;1, 2) are marked on the grid.', 'marks': 3, 'fig': G['C16'],
  'parts': [P('(a)', 'Rotate T through 90&deg; clockwise about (&minus;1, 2). Label the image U.', 2),
            P('(b)', 'Write down the coordinates of the three corners of U.', 1, 12)]},
 {'text': 'Triangle A has been rotated onto triangle B. Describe fully the single transformation that maps A onto B.',
  'marks': 3, 'fig': G['C17'], 'space': 26},
 {'text': 'Asha cycles from home to a lake, rests, and cycles home. The graph shows her journey.', 'marks': 3, 'fig': G['C18'],
  'parts': [P('(a)', 'Work out her speed on the way to the lake.', 1, 14),
            P('(b)', 'What is she doing between 2 and 3 hours?', 1, 10),
            P('(c)', 'Work out her speed on the way home.', 1, 16)]},

 {'section': SEC4, 'text': 'The points (1, 7), (2, 11), (3, 15), (4, 19), &hellip; continue in the same way, so the nth point '
          'has x-coordinate n. They all lie on one straight line.', 'marks': 5,
  'parts': [P('(a)', 'Find the y-coordinate of the 20th point.', 1, 16),
            P('(b)', 'Find the equation of the line.', 1, 14),
            P('(c)', 'Is (45, 183) one of the points? Show how you decide.', 1, 16),
            P('(d)', 'Every point is reflected in the y-axis. Find the equation of the line the images lie on.', 2, 24)]},
 {'text': 'A function machine is &nbsp; ' + machine('&minus; 1', '&times; 2', a='x', z='y'), 'marks': 5,
  'parts': [P('(a)', 'Write the function as an equation, y = &hellip; Simplify it.', 1, 14),
            P('(b)', 'Find where its graph crosses the x-axis and where it crosses the y-axis.', 1, 16),
            P('(c)', 'The graph is rotated through 180&deg; about the origin. Write down the images of your two points.', 1, 14),
            P('(d)', 'Find the equation of the rotated line. What has changed, and what has not?', 2, 24)]},
 {'text': 'Triangle T is enclosed by the lines y = x, y = 6 &minus; x and the x-axis.', 'marks': 5,
  'parts': [P('(a)', 'Find the coordinates of the three corners of T.', 2, 26),
            P('(b)', 'T is rotated through 90&deg; anticlockwise about (3, 3). Find the corners of the image.', 2, 26),
            P('(c)', 'T is rotated twice more about (3, 3), by 180&deg; and by 270&deg;. The four triangles together '
                     'make one shape. Name it and find its area.', 1, 16)]},
 {'text': 'The terms of a linear sequence are plotted as points (position, term). They lie on the straight line through '
          '(2, 5) and (6, 25).', 'marks': 5,
  'parts': [P('(a)', 'Work out the gradient of the line.', 1, 14),
            P('(b)', 'Find the nth term of the sequence.', 2, 22),
            P('(c)', 'Which term of the sequence is 300?', 1, 14),
            P('(d)', 'The line crosses the y-axis at (0, &minus;5). What does the &minus;5 mean for the sequence?', 1, 14)]},
 {'text': 'The graph shows the total paid to two sports clubs over the first ten months of membership.', 'marks': 5, 'fig': G['C23'],
  'parts': [P('(a)', 'How much has a member of Club X paid in total after 4 months?', 1, 10),
            P('(b)', 'Work out the gradient of the Club Y line, and say what it represents.', 1, 16),
            P('(c)', 'After how many months have members of both clubs paid the same? How much is it?', 1, 12),
            P('(d)', 'Priya will be a member for 9 months. Which club is cheaper for her, and by how much? Show your working.', 2, 24)]},
 {'text': 'Triangle PQR has corners P(1, 2), Q(4, 2) and R(1, 4). It is rotated through 180&deg; about the origin, and the '
          'image is then reflected in the x-axis.', 'marks': 5,
  'parts': [P('(a)', 'Write down the corners of the image after the rotation.', 1, 14),
            P('(b)', 'Write down the corners of the final image.', 1, 14),
            P('(c)', 'Describe fully the single transformation that maps PQR onto the final image.', 2, 18),
            P('(d)', 'Explain why no translation could map the final image back onto PQR.', 1, 16)]},
]
C = {'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper C', 'meta': 'Hard · Non-calculator · 75 minutes · 80 marks',
     'marks': 80, 'instructions': INSTR_HARD, 'footer': 'Paper C · Hard · ' + UNITS, 'endnote': END_HARD, 'questions': C_Q}

# ================================================================= PAPER D
D_Q = [
 {'section': SEC1, 'text': 'Write down the answer to each of these.', 'marks': 5,
  'parts': [P('(a)', 'A sequence starts at 2 and its term-to-term rule is <i>multiply by 3, then subtract 1</i>. '
                     'Write down its 4th term.', 1, 16),
            P('(b)', 'A sequence has nth term ' + nth(7, -31) + '. Write down its first positive term.', 1, 16),
            P('(c)', machine('&times; 4', '&minus; 9') + ' &nbsp; Which input gives an output of &minus;1?', 1, 16),
            P('(d)', 'Write down the gradient of the line through (&minus;1, &minus;4) and (3, 2).', 1, 18),
            P('(e)', 'The point (3, &minus;2) is rotated 90&deg; clockwise about (1, 0). Write down its image.', 1, 18)]},
 {'text': 'Write down the answer to each of these.', 'marks': 5,
  'parts': [P('(a)', 'The point (&minus;4, 1) is reflected in the line y = &minus;x. Write down its image.', 1, 16),
            P('(b)', 'The point (5, 3) is translated by ' + vec(-2, 7) + ', then reflected in the x-axis. Write down where it ends.', 1, 18),
            P('(c)', 'y = 2(5 &minus; x). Find x when y = 16.', 1, 16),
            P('(d)', 'In a sequence each term is the sum of the two before it. The 3rd term is 9 and the 4th term is 14. '
                     'Write down the 1st term.', 1, 18),
            P('(e)', 'Write down the equation of the line parallel to 2y = 6x &minus; 5 that passes through (0, &minus;4).', 1, 18)]},

 {'section': SEC2, 'text': 'A linear sequence has 10th term 52 and 20th term 102. Find its nth term.', 'marks': 2, 'space': 30},
 {'text': 'How many terms of the sequence with nth term ' + nth(6, 5) + ' lie between 100 and 200?', 'marks': 2, 'space': 30},
 {'text': 'A function machine does ' + machine('+ a', '&times; 3') + '. It maps 2 &rarr; 21.', 'marks': 2,
  'parts': [P('(a)', 'Find a.', 1, 14), P('(b)', 'Which input gives an output of 0?', 1, 16)]},
 {'text': 'A straight line passes through (2, 7) and (6, &minus;5).', 'marks': 2,
  'parts': [P('(a)', 'Find its equation in the form y = mx + c.', 1, 22),
            P('(b)', 'Find the coordinates of the point where it crosses the x-axis.', 1, 18)]},
 {'text': 'The translation ' + vec(3, -2) + ' is done four times, then the translation ' + vec(-5, 1) + ' once.', 'marks': 2,
  'parts': [P('(a)', 'Write down the single column vector that has the same effect.', 1, 18),
            P('(b)', 'Write down the column vector that undoes all five moves.', 1, 18)]},
 {'text': 'A reflection maps the point (&minus;1, 4) onto (4, &minus;1).', 'marks': 2,
  'parts': [P('(a)', 'Write down the equation of the mirror line.', 1, 14),
            P('(b)', 'The same reflection maps the point (k, 2k) onto (6, 3). Find k.', 1, 16)]},
 {'text': 'A point P is rotated 90&deg; anticlockwise about (2, &minus;1) and lands on (4, 3). Find the coordinates of P.',
  'marks': 2, 'space': 30},
 {'text': 'Water is let out of a tank at a steady rate. On a graph of depth (cm) against time (minutes), the line goes '
          'from (0, 120) to (15, 30).', 'marks': 2,
  'parts': [P('(a)', 'Work out the gradient of the line, with its units.', 1, 16),
            P('(b)', 'If the water keeps going down at the same rate, when will the tank be empty?', 1, 16)]},

 {'section': SEC3, 'text': 'This question is about the line y = 3 &minus; &frac12;x.', 'marks': 3,
  'parts': [P('(a)', 'Complete the table of values.', 1, grid=TABLE(N['D11']['xs'], {0: '3'})),
            P('(b)', 'On the grid, draw the line y = 3 &minus; &frac12;x for values of x from &minus;2 to 6.', 2, fig=G['D11'])]},
 {'text': 'A straight line is drawn on the grid. It does not reach the y-axis on this grid.', 'marks': 3, 'fig': G['D12'],
  'parts': [P('(a)', 'Work out the gradient of the line.', 1, 18),
            P('(b)', 'Find the equation of the line.', 2, 24)]},
 {'text': 'Hexagonal tables are pushed together in a row. One table seats 6 people, two tables seat 10 and three tables seat 14.',
  'marks': 3,
  'parts': [P('(a)', 'Find an expression for the number of people n tables seat.', 1, 16),
            P('(b)', '95 people are coming to a dinner. What is the smallest number of tables needed in one row?', 2, 24)]},
 {'text': 'A function is &nbsp;x &rarr; 3x &minus; 5.', 'marks': 3,
  'parts': [P('(a)', 'Write down the inverse function, in the form x &rarr; &hellip;', 1, 16),
            P('(b)', 'Find the input for which the function and its inverse give the same output.', 2, 26)]},
 {'text': 'Triangle A and its image B are drawn on the grid.', 'marks': 3, 'fig': G['D15'],
  'parts': [P('(a)', 'Describe fully the single transformation that maps A onto B.', 2, 16),
            P('(b)', 'The point (4, k) does not move under this transformation. Find k.', 1, 12)]},
 {'text': 'Triangle P has been rotated onto triangle Q. Describe fully the single transformation that maps P onto Q. '
          'Show how you checked your centre.', 'marks': 3, 'fig': G['D16'], 'space': 30},
 {'text': 'Shape A is translated by ' + vec(-3, 2) + ' to give shape B.',
  'marks': 3,
  'parts': [P('(a)', 'Shape B is then reflected in the y-axis to give shape C. One corner of C is (4, 1). '
                     'Find the corner of A that it came from.', 2, 24),
            P('(b)', 'Another corner of C is (0, 5). Find the corner of A that it came from.', 1, 16)]},
 {'text': 'An oven is switched on, heats up, stays at one temperature, and is then switched off. The graph shows its temperature.',
  'marks': 3, 'fig': G['D18'],
  'parts': [P('(a)', 'Work out the rate at which the oven heats up.', 1, 14),
            P('(b)', 'The oven is at 140&deg;C at two different times. Find both.', 2, 22)]},

 {'section': SEC4, 'text': 'Sequence P is plotted as points (position, term), and the points lie on the line y = 3x + 4. '
          'Sequence Q is 31, 28, 25, 22, &hellip;', 'marks': 5,
  'parts': [P('(a)', 'Write down the first three terms of sequence P.', 1, 14),
            P('(b)', 'Find the nth term of sequence Q.', 1, 14),
            P('(c)', 'Find the position at which P and Q have the same term, and that term.', 2, 24),
            P('(d)', 'Two lines like these always cross somewhere, but the crossing point is not always a shared term. '
                     'What must be true of the crossing point for it to be one?', 1, 14)]},
 {'text': 'A function machine is &nbsp; ' + machine('&times; 2', '+ 6', a='x', z='y'), 'marks': 5,
  'parts': [P('(a)', 'Write the function as an equation, y = &hellip;', 1, 12),
            P('(b)', 'Its graph is reflected in the line y = x. Use the points where the graph crosses the axes to find the '
                     'equation of the reflected line.', 2, 28),
            P('(c)', 'Show that the reflected line is the graph of the inverse machine.', 1, 16),
            P('(d)', 'Where do the line and its reflection meet?', 1, 14)]},
 {'text': 'Triangle T is enclosed by the lines y = 2x, y = 6 and the y-axis.', 'marks': 5,
  'parts': [P('(a)', 'Find the coordinates of the three corners of T.', 2, 24),
            P('(b)', 'T is translated by ' + vec(2, -3) + '. Write down the corners of the image.', 1, 14),
            P('(c)', 'Find the equation of the image of the line y = 2x.', 2, 24)]},
 {'text': 'Two candles, A and B, are lit at the same time. The graph shows their heights as they burn.', 'marks': 5, 'fig': G['D22'],
  'parts': [P('(a)', 'Which candle burns faster? How can you tell from the graph?', 1, 14),
            P('(b)', 'When are the two candles the same height, and what is that height?', 2, 16),
            P('(c)', 'Write an equation for the height h cm of candle A after t hours.', 1, 12),
            P('(d)', 'When does candle A burn out?', 1, 10)]},
 {'text': 'Triangle A is drawn on the grid.', 'marks': 5, 'fig': G['D23'],
  'parts': [P('(a)', 'Rotate triangle A through 90&deg; clockwise about the origin. Label the image B.', 2),
            P('(b)', 'Reflect triangle B in the x-axis. Label the image C.', 1),
            P('(c)', 'Describe fully the single transformation that maps A onto C.', 2, 16)]},
 {'text': 'Two students have made mistakes. For each one, say what is wrong and give the correct answer.', 'marks': 5,
  'parts': [P('(a)', '<b>Zara</b> writes: <i>&ldquo;The nth term of 20, 17, 14, 11, &hellip; is 3n + 17, because the terms '
                     'go down by 3 and the term before 20 is 17.&rdquo;</i>', 2, 20),
            P('(b)', '<b>Dev</b> writes: <i>&ldquo;The line y = 3x &minus; 2 is reflected in the x-axis. Its new equation is '
                     'y = 3x + 2.&rdquo;</i>', 2, 20),
            P('(c)', 'Use one point on the line to show that Dev&rsquo;s equation cannot be right.', 1, 14)]},
]
DP = {'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper D', 'meta': 'Hard · Non-calculator · 75 minutes · 80 marks',
      'marks': 80, 'instructions': INSTR_HARD, 'footer': 'Paper D · Hard · ' + UNITS, 'endnote': END_HARD, 'questions': D_Q}

SPECS = [('a', A), ('b', BP), ('c', C), ('d', DP)]

# =====================================================================================================
# 4. Mark schemes. Every number is formatted from N.
# =====================================================================================================
SA = [
 {'n': '1', 'marks': 5, 'lines': [
   '(a) ' + b(L(n['A1']['a'])) + T(1) + ' &nbsp;·&nbsp; (b) ' + b(q(n['A1']['b'])) + T(1) + ' &nbsp;·&nbsp; (c) ' + b(q(n['A1']['c'])) + T(1),
   '(d) ' + b(q(n['A1']['d'])) + T(1) + ' &nbsp;·&nbsp; (e) ' + b(pt(n['A1']['e'])) + T(1)],
  'note': '(b) 6 &times; 10 &minus; 1 is 59; an answer of 54 means he worked out 6 &times; (10 &minus; 1) — n is replaced, not '
          'bracketed. (e) (&minus;3, &minus;5) means he reflected in the y-axis: the x-axis is the line y = 0, so only the y sign flips.'},
 {'n': '2', 'marks': 5, 'lines': [
   '(a) ' + b(pt(n['A2']['a'])) + T(1) + ' &nbsp;·&nbsp; (b) ' + b(pt(n['A2']['b'])) + T(1) + ' &nbsp;·&nbsp; (c) ' + b(q(n['A2']['c'])) + T(1),
   '(d) ' + b(q(n['A2']['d'])) + T(1) + ' &nbsp;·&nbsp; (e) ' + b('y = 2x &minus; 7') + T(1)],
  'note': '(c) 4 &times; &minus;3 = &minus;12, and &minus;12 + 9 = &minus;3. (d) 7, 3, &minus;1, &minus;5: stopping at 3 or giving &minus;9 '
          '(the 5th term) are both counting errors. (e) y = &minus;2x + 1 shares the intercept, not the gradient — parallel means same m.'},
 {'n': '3', 'marks': 2, 'lines': ['difference 5, so ' + nth(5, 0) + T(1), 'zero term 7 &minus; 5 = 2: ' + b(nth(*n['A3'])) + T(1)],
  'note': 'n + 5 is the classic Unit 9 error — the term-to-term rule written as if it were the nth term. Check with n = 1: 5 + 2 = 7.'},
 {'n': '4', 'marks': 2, 'lines': ['(a) 6n &minus; 5 = 91, 6n = 96, n = ' + b(q(n['A4']['a'])) + ': the ' + b('16th term') + T(1),
                                  '(b) 6n = 155, n = ' + q(n['A4']['b_n']) + ', not a whole number, so ' + b('No') + T(1)],
  'note': '(b) needs the reason. &ldquo;No&rdquo; on its own scores 0; so does trying terms one by one and stopping before 150.'},
 {'n': '5', 'marks': 2, 'lines': ['(a) (5 &minus; 3) &times; 4 = ' + b(q(n['A5']['a'])) + T(1),
                                  '(b) 36 &divide; 4 + 3 = ' + b(q(n['A5']['b'])) + T(1)],
  'note': '(b) 36 &divide; 4 &minus; 3 = 6 means he undid the operations without reversing their order — the same error as '
          'running the inverse in the forward order. Check: (12 &minus; 3) &times; 4 = 36.'},
 {'n': '6', 'marks': 2, 'lines': ['(a) 12 &divide; 3 = ' + b(q(n['A6']['a'])) + T(1),
                                  '(b) &minus;8 &divide; 4 = ' + b(q(n['A6']['b'])) + T(1)],
  'note': '(b) +2 means the sign was lost: y falls as x rises, so the gradient must be negative. ' + fr(1, 4) + ' or &minus;' + fr(1, 2) +
          ' means the division is upside down (change in x over change in y).'},
 {'n': '7', 'marks': 2, 'lines': ['(a) ' + b(svec(*n['A7']['a'])) + T(1), '(b) ' + b(svec(*n['A7']['b'])) + T(1)],
  'note': 'Image minus object, top number across. (&minus;4 / 6) in (a) is object minus image; written as a coordinate pair it '
          'still earns the mark only if the numbers are in the right order.'},
 {'n': '8', 'marks': 2, 'lines': ['(a) ' + b(pt(n['A8']['a'])) + T(1), '(b) ' + b(pt(n['A8']['b'])) + T(1)],
  'note': '(a) (7, 7) means he reflected in y = 3 — x = 3 is the vertical line. (b) (3, &minus;4) is reflection in y = x; '
          'y = &minus;x swaps <i>and</i> changes both signs.'},
 {'n': '9', 'marks': 2, 'lines': ['(a) ' + b(pt(n['A9']['a'])) + T(1), '(b) ' + b(pt(n['A9']['b'])) + T(1)],
  'note': 'The two answers swapped is the whole error, and it tells you which rule he has backwards. Test on (1, 0): clockwise '
          'sends it to (0, &minus;1).'},
 {'n': '10', 'marks': 2, 'lines': ['(a) the ' + b('fixed charge') + ' ' + RS + '200, paid even for 0 hours (the intercept)' + T(1),
                                   '(b) the ' + b('cost per hour') + ', ' + RS + '60 (the gradient)' + T(1)],
  'note': 'A bare &ldquo;the intercept&rdquo; or &ldquo;the gradient&rdquo; scores 0 — the question asks what it represents in the '
          'hall&rsquo;s terms. This is the 11.4 habit: say what the number means, with its unit.'},
 {'n': '11', 'marks': 3, 'lines': ['(a) y = ' + b(L(n['A11']['ys'])) + T(1),
                                   '(b) all five points plotted ' + T(1) + '; one straight ruled line through them from x = &minus;1 to 3 ' + T(1)],
  'note': 'At x = &minus;1, y = &minus;3 &minus; 1 = &minus;4; an answer of &minus;2 means he took &minus;3 &minus; 1 as &minus;3 + 1. A wrong point shows as a kink — if he has '
          'drawn a kinked &ldquo;line&rdquo; rather than recheck the table, award the plotting mark only.'},
 {'n': '12', 'marks': 3, 'lines': ['(a) e.g. from (0, 2) to (1, &minus;1): &minus;3 &divide; 1 = ' + b(q(n['A12']['m'])) + T(1),
                                   '(b) ' + b('(0, 2)') + T(1), '(c) ' + b(eq(n['A12']['m'], n['A12']['c'])) + T(1)],
  'note': 'Gradient 3 (sign lost) is the error to look for: the line goes down to the right. Follow through (c) from his (a) and (b).'},
 {'n': '13', 'marks': 3, 'lines': ['(a) difference 6 ' + T(1) + '; ' + b(nth(*n['A13']['nth']) + ' cm') + T(1),
                                   '(b) 6n + 76 &le; 150, n &le; 12.3..., so ' + b(q(n['A13']['most']) + ' chairs') + T(1)],
  'note': 'Answering 13 is rounding a limit up; 13 chairs are 154 cm and hit the door. In (a), 82n is the error of treating the first '
          'chair as the step.'},
 {'n': '14', 'marks': 3, 'lines': ['(a) 2 &times; (&minus;2) = ' + b(q(n['A14']['a'])) + T(1),
                                   '(b) 30 &divide; 2 &minus; 3 = ' + b(q(n['A14']['b'])) + T(1),
                                   '(c) ' + b('x &rarr; x/2 &minus; 3') + ' (or x &rarr; &frac12;x &minus; 3)' + T(1)],
  'note': 'The bracket means add 3 first, then double. (c) x &rarr; (x &minus; 3)/2 undoes in the forward order and is the common error; '
          'test it on 30, which should give 12.'},
 {'n': '15', 'marks': 3, 'lines': ['(a) B at ' + b(pts(n['A15']['B'])) + T(2) + '; correct size, reflected in a horizontal line other than y = &minus;1 [1]',
                                   '(b) ' + b(pt(n['A15']['fixed'][0])) + ', because it lies on the line y = x' + T(1)],
  'note': 'Drawing y = &minus;1 as a vertical line and reflecting across it is the error to look for. (b) needs the reason: a point on the '
          'mirror line is its own image.'},
 {'n': '16', 'marks': 3, 'lines': ['(a) S drawn at ' + pts(n['A16']['S']) + T(2) + '; rotated anticlockwise instead, or about a wrong centre [1]',
                                   '(b) ' + b(pts(n['A16']['S'])) + T(1)],
  'note': 'Anticlockwise puts S in the bottom-left quadrant, at (&minus;1, &minus;4), (&minus;1, &minus;1), (&minus;3, &minus;1). '
          'Tracing paper pinned at the origin is the method.'},
 {'n': '17', 'marks': 3, 'lines': [b('rotation') + T(1) + ', ' + b('90&deg; anticlockwise') + T(1) + ', about ' + b('(0, 0)') + T(1)],
  'note': 'Each missing fact costs a mark: &ldquo;rotation 90&deg;&rdquo; with no direction or centre scores 1. Naming two transformations '
          'scores 0. 270&deg; clockwise is accepted for the angle and direction.'},
 {'n': '18', 'marks': 3, 'lines': ['(a) ' + b(q(n['A18']['at4']) + ' cm') + T(1),
                                   '(b) ' + b(q(n['A18']['m']) + ' cm per hour') + T(1),
                                   '(c) the ' + b('height when it was lit') + ', 24 cm' + T(1)],
  'note': '(b) needs the sign and the unit. +3, or &minus;3 with no unit, scores 0: the candle gets shorter by 3 cm every hour, and '
          'that sentence is what the gradient means.'},
 {'n': '19', 'marks': 5, 'lines': ['(a) difference 3 ' + T(1) + '; ' + b(nth(*n['A19']['nth'])) + T(1),
                                   '(b) gradient ' + b('3') + T(1) + '; crosses at ' + b('(0, 5)') + T(1),
                                   '(c) 3 &times; 40 + 5 = 125, so ' + b('yes') + ': the 40th term is 125' + T(1)],
  'note': 'The point of the question: the difference is the gradient and the zero term is the intercept, so the nth term and '
          'y = 3x + 5 are the same rule. If (a) is right and (b) wrong, he has not seen the link yet.'},
 {'n': '20', 'marks': 5, 'lines': ['(a) ' + b('y = 2x &minus; 1') + T(1),
                                   '(b) ' + b(pts(n['A20']['p'])) + T(1),
                                   '(c) ' + b(pts(n['A20']['im'])) + T(1),
                                   '(d) gradient ' + b(q(n['A20']['line'][0])) + T(1) + ', ' + b(eq(*n['A20']['line'])) + T(1)],
  'note': '(0, &minus;1) is on the mirror line, so it does not move — the intercept survives and only the gradient changes sign. '
          'y = &minus;2x + 1 means he reflected in the x-axis instead, which changes the sign of c as well.'},
 {'n': '21', 'marks': 5, 'lines': ['(a) A&prime; ' + b(pt(n['A21']['A_'])) + ', B&prime; ' + b(pt(n['A21']['B_'])) + T(1),
                                   '(b) 4 &divide; 2 = ' + b(q(n['A21']['line'][0])) + T(1),
                                   '(c) 3 = 2(5) + c ' + T(1) + ', ' + b(eq(*n['A21']['line'])) + T(1),
                                   '(d) a translation moves every point the same way, so the line is moved without turning: '
                                   'same slope, same gradient' + T(1)],
  'note': 'y = 2x + 5 (adding the 4 to c) is the error: moving right lowers the line. Check with A&prime;: 2(5) &minus; 7 = 3.'},
 {'n': '22', 'marks': 5, 'lines': ['(a) difference 500 ' + T(1) + '; ' + b(nth(*n['A22']['nth'])) + T(1),
                                   '(b) gradient = ' + RS + '500 a month, intercept = ' + RS + '1200 joining fee' + T(1),
                                   '(c) 500n + 1200 &gt; 8000, n &gt; 13.6 ' + T(1) + '; ' + b('month ' + q(n['A22']['over'][0])) + T(1)],
  'note': 'The joining fee is 1200, not 1700: 1700 is the fee plus the first month. Month 13 is 7700, not above 8000.'},
 {'n': '23', 'marks': 5, 'lines': ['(a) y = 0 gives x = &minus;2: P ' + b(pt(n['A23']['P'])) + T(1) + '; Q ' + b(pt(n['A23']['Q'])) + T(1),
                                   '(b) ' + b(pt(n['A23']['P_']) + ' and ' + pt(n['A23']['Q_'])) + T(1),
                                   '(c) gradient 2 &divide; 2 = 1 ' + T(1) + ', ' + b(eq(*n['A23']['line'])) + T(1)],
  'note': 'A half turn sends (x, y) to (&minus;x, &minus;y). The new line is parallel to the old one — a half turn never changes a '
          'gradient — which is a check worth showing him.'},
 {'n': '24', 'marks': 5, 'lines': ['(a) Aman ' + b(nth(*n['A24']['a'])) + T(1) + ', Bela ' + b(nth(*n['A24']['b'])) + T(1),
                                   '(b) 15n + 25 = 5n + 155, n = 13 ' + T(1) + '; ' + b('week %d, %s%d' % (n['A24']['meet'][0][0], RS, n['A24']['meet'][0][1])) + T(1),
                                   '(c) ' + b('Aman&rsquo;s') + ': it rises by 15 a week, so its gradient is bigger' + T(1)],
  'note': '15n + 40 is the commonest (a) error — the week-1 amount used as the constant. It throws (b) off too; follow through.'},
]

SB = [
 {'n': '1', 'marks': 5, 'lines': [
   '(a) ' + b(L(n['B1']['a'])) + T(1) + ' &nbsp;·&nbsp; (b) ' + b(q(n['B1']['b'])) + T(1) + ' &nbsp;·&nbsp; (c) ' + b(q(n['B1']['c'])) + T(1),
   '(d) ' + b(pt(n['B1']['d'])) + T(1) + ' &nbsp;·&nbsp; (e) ' + b(pt(n['B1']['e'])) + T(1)],
  'note': '(c) the order matters: (&minus;1 + 5) &times; 2 = 8; doubling first gives 3. (d) needs coordinates — &minus;6 alone is '
          'accepted only if written as y = &minus;6.'},
 {'n': '2', 'marks': 5, 'lines': [
   '(a) ' + b(pt(n['B2']['a'])) + T(1) + ' &nbsp;·&nbsp; (b) ' + b(pt(n['B2']['b'])) + T(1) + ' &nbsp;·&nbsp; (c) ' + b(q(n['B2']['c'])) + T(1),
   '(d) ' + b(q(n['B2']['d'])) + T(1) + ' &nbsp;·&nbsp; (e) ' + b('y = 5x &minus; 1') + T(1)],
  'note': '(b) (&minus;2, &minus;3) is the anticlockwise rule. (e) y = 4x + 10 chosen because 10 is biggest is the error — '
          'steepness is the gradient, not the intercept.'},
 {'n': '3', 'marks': 2, 'lines': ['difference &minus;3 ' + T(1), 'zero term 11 + 3 = 14: ' + b(nth(*n['B3'])) + T(1)],
  'note': '3n + 14 (sign lost) and &minus;3n + 8 (zero term found by subtracting 3 instead of adding) are the two errors. n = 1 checks both.'},
 {'n': '4', 'marks': 2, 'lines': ['(a) 4n = 76, n = ' + b(q(n['B4']['a'])) + T(1),
                                  '(b) 4n = 111, n = ' + q(n['B4']['b_n']) + ', not whole, so ' + b('No') + T(1)],
  'note': 'As Paper A Q4: the reason is the mark.'},
 {'n': '5', 'marks': 2, 'lines': ['(a) 10 &divide; 2 + 6 = ' + b(q(n['B5']['a'])) + T(1),
                                  '(b) (1 &minus; 6) &times; 2 = ' + b(q(n['B5']['b'])) + T(1)],
  'note': '(b) 1 &times; 2 &minus; 6 = &minus;4 undoes in the wrong order. Check: &minus;10 &divide; 2 + 6 = 1.'},
 {'n': '6', 'marks': 2, 'lines': ['(a) 12 &divide; 3 = ' + b(q(n['B6']['a'])) + T(1), '(b) &minus;12 &divide; 6 = ' + b(q(n['B6']['b'])) + T(1)],
  'note': 'In (b), subtracting the x-values the other way round (&minus;4 &minus; 2) but not the y-values gives +2 — the order must match top and bottom.'},
 {'n': '7', 'marks': 2, 'lines': ['(a) ' + b(svec(*n['B7']['a'])) + T(1), '(b) ' + b(svec(*n['B7']['b'])) + T(1)],
  'note': 'As Paper A Q7. (&minus;1 / &minus;2), from adding the coordinates, means he has no picture of a vector as a move.'},
 {'n': '8', 'marks': 2, 'lines': ['(a) ' + b(pt(n['B8']['a'])) + T(1), '(b) ' + b(pt(n['B8']['b'])) + T(1)],
  'note': '(a) (&minus;4, 3) means he reflected in x = 1. y = 1 is horizontal: 3 is 2 above it, so the image is 2 below.'},
 {'n': '9', 'marks': 2, 'lines': ['(a) ' + b(pt(n['B9']['a'])) + T(1), '(b) ' + b(pt(n['B9']['b'])) + T(1)],
  'note': '(a) (&minus;1, &minus;5) is the clockwise rule. A half turn has no direction, so (b) is the safer mark.'},
 {'n': '10', 'marks': 2, 'lines': ['(a) the ' + b('water in the tank at the start') + ', 500 litres' + T(1),
                                   '(b) the ' + b('rate it empties') + ': 20 litres ' + b('less') + ' each minute' + T(1)],
  'note': '(b) needs the direction. &ldquo;20 litres a minute&rdquo; without saying it is going out scores 0; the minus sign is the meaning.'},
 {'n': '11', 'marks': 3, 'lines': ['(a) y = ' + b(L(n['B11']['ys'])) + T(1),
                                   '(b) all five points plotted ' + T(1) + '; one straight ruled line from x = &minus;1 to 3 ' + T(1)],
  'note': 'At x = &minus;1, 5 &minus; 3(&minus;1) = 8; 2 means the double negative was missed. The line slopes down to the right.'},
 {'n': '12', 'marks': 3, 'lines': ['(a) e.g. from (0, 1) to (4, 3): 2 &divide; 4 = ' + b(q(n['B12']['m'])) + T(1),
                                   '(b) ' + b('(0, 1)') + T(1), '(c) ' + b(eq(n['B12']['m'], n['B12']['c'])) + T(1)],
  'note': 'A gradient of 2 is the upside-down division (across over up). He should pick two points where the line crosses grid corners.'},
 {'n': '13', 'marks': 3, 'lines': ['(a) difference 3 ' + T(1) + '; ' + b(nth(*n['B13']['nth']) + ' cm') + T(1),
                                   '(b) 3n + 8 &le; 60, n &le; 17.3..., so ' + b(q(n['B13']['most']) + ' cups') + T(1)],
  'note': '18 cups are 62 cm. Rounding a limit up is the same error as Paper A Q13.'},
 {'n': '14', 'marks': 3, 'lines': ['(a) 3 &times; (&minus;6) = ' + b(q(n['B14']['a'])) + T(1),
                                   '(b) 21 &divide; 3 + 2 = ' + b(q(n['B14']['b'])) + T(1),
                                   '(c) ' + b('x &rarr; x/3 + 2') + ' (or (x + 6)/3)' + T(1)],
  'note': '(a) &minus;14 means he did 3 &times; &minus;4 &minus; 2, ignoring the bracket.'},
 {'n': '15', 'marks': 3, 'lines': ['(a) B at ' + b(pts(n['B15']['B'])) + T(2) + '; reflected in a vertical line other than x = 2 [1]',
                                   '(b) ' + b(pt(n['B15']['fixed'][0])) + ', because it lies on y = &minus;x' + T(1)],
  'note': 'A horizontal mirror is the error. In (b), (&minus;3, 3) is on y = &minus;x because y is minus x there.'},
 {'n': '16', 'marks': 3, 'lines': ['(a) S drawn at ' + pts(n['B16']['S']) + T(2) + '; rotated clockwise instead [1]',
                                   '(b) ' + b(pts(n['B16']['S'])) + T(1)],
  'note': 'Clockwise lands S at (&minus;4, &minus;1), (&minus;4, &minus;4), (&minus;2, &minus;4) — the wrong quadrant.'},
 {'n': '17', 'marks': 3, 'lines': [b('rotation') + T(1) + ', ' + b('90&deg; clockwise') + T(1) + ', about ' + b('(0, 0)') + T(1)],
  'note': 'As Paper A Q17. If both papers lose the centre mark, &ldquo;describe fully&rdquo; is the gap, not rotation.'},
 {'n': '18', 'marks': 3, 'lines': ['(a) ' + b(q(n['B18']['at15']) + '%') + T(1),
                                   '(b) ' + b(q(n['B18']['m']) + '% per minute') + T(1),
                                   '(c) the ' + b('charge when it was plugged in') + ', 20%' + T(1)],
  'note': '(b) Counting squares gives 1, not 2 — the scales differ: 80% in 40 minutes.'},
 {'n': '19', 'marks': 5, 'lines': ['(a) difference 5 ' + T(1) + '; ' + b(nth(*n['B19']['nth'])) + T(1),
                                   '(b) gradient ' + b('5') + T(1) + '; crosses at ' + b('(0, &minus;4)') + T(1),
                                   '(c) 5 &times; 30 &minus; 4 = 146, so ' + b('yes') + ': the 30th term is 146' + T(1)],
  'note': 'As Paper A Q19. The zero term is &minus;4 here, so the line crosses below the origin; 5n + 1 (first term as the constant) is the usual error.'},
 {'n': '20', 'marks': 5, 'lines': ['(a) ' + b('y = 3x + 1') + T(1),
                                   '(b) ' + b(pts(n['B20']['p'])) + T(1),
                                   '(c) ' + b(pts(n['B20']['im'])) + T(1),
                                   '(d) gradient ' + b(q(n['B20']['line'][0])) + T(1) + ', ' + b(eq(*n['B20']['line'])) + T(1)],
  'note': 'Reflecting in the x-axis changes the sign of every y, so both m and c change sign. y = &minus;3x + 1 means only the '
          'gradient was changed — that is the y-axis reflection of Paper A Q20.'},
 {'n': '21', 'marks': 5, 'lines': ['(a) A&prime; ' + b(pt(n['B21']['A_'])) + ', B&prime; ' + b(pt(n['B21']['B_'])) + T(1),
                                   '(b) 6 &divide; 2 = ' + b(q(n['B21']['line'][0])) + T(1),
                                   '(c) 6 = 3(1) + c ' + T(1) + ', ' + b(eq(*n['B21']['line'])) + T(1),
                                   '(d) every point, including the y-intercept, moves 5 straight up' + T(1)],
  'note': 'Paper A moved the line sideways; this one moves it up, so here c does go up by exactly 5. Worth marking the two side by side.'},
 {'n': '22', 'marks': 5, 'lines': ['(a) difference 120 ' + T(1) + '; ' + b(nth(*n['B22']['nth'])) + T(1),
                                   '(b) gradient = ' + RS + '120 per day, intercept = ' + RS + '230 fixed charge' + T(1),
                                   '(c) 120n + 230 &le; 2000, n &le; 14.75 ' + T(1) + '; ' + b(q(n['B22']['most']) + ' days') + T(1)],
  'note': '15 days cost 2030. Rounding 14.75 up is the error; the limit is what he can afford.'},
 {'n': '23', 'marks': 5, 'lines': ['(a) P ' + b(pt(n['B23']['P'])) + T(1) + '; Q ' + b(pt(n['B23']['Q'])) + T(1),
                                   '(b) ' + b(pt(n['B23']['P_']) + ' and ' + pt(n['B23']['Q_'])) + ' (Q does not move)' + T(1),
                                   '(c) gradient 6 &divide; 3 = 2 ' + T(1) + ', ' + b(eq(*n['B23']['line'])) + T(1)],
  'note': 'Q is on the mirror line, so the intercept is shared and only the gradient changes sign — the same idea as Paper A Q20.'},
 {'n': '24', 'marks': 5, 'lines': ['(a) Kiran ' + b(nth(*n['B24']['a'])) + T(1) + ', Lata ' + b(nth(*n['B24']['b'])) + T(1),
                                   '(b) 35n &minus; 15 = 5n + 225, n = 8 ' + T(1) + '; ' + b('week %d, %s%d' % (n['B24']['meet'][0][0], RS, n['B24']['meet'][0][1])) + T(1),
                                   '(c) ' + b('Kiran&rsquo;s') + ': gradient 35 against 5' + T(1)],
  'note': 'Kiran&rsquo;s zero term is negative (&minus;15), which he will distrust. It is right: 35 &minus; 15 = 20.'},
]

SC = [
 {'n': '1', 'marks': 5, 'lines': [
   '(a) ' + b(q(n['C1']['a'])) + T(1) + ' &nbsp;·&nbsp; (b) ' + b(q(n['C1']['b'][1])) + ' (the ' + q(n['C1']['b'][0]) + 'th term)' + T(1) +
   ' &nbsp;·&nbsp; (c) ' + b(q(n['C1']['c'])) + T(1),
   '(d) ' + b(q(n['C1']['d'])) + T(1) + ' &nbsp;·&nbsp; (e) ' + b(pt(n['C1']['e'])) + T(1)],
  'note': '(a) 31 &minus; 5 &times; 6 = 1 is the off-by-one: four steps separate term 1 from term 5. (d) &minus;5 or 5 means he read m '
          'before rearranging; 2y = 8 &minus; 5x, so y = 4 &minus; ' + fr(5, 2) + 'x.'},
 {'n': '2', 'marks': 5, 'lines': [
   '(a) ' + b(pt(n['C2']['a'])) + T(1) + ' &nbsp;·&nbsp; (b) ' + b(pt(n['C2']['b'])) + T(1) + ' &nbsp;·&nbsp; (c) ' + b(q(n['C2']['c'])) + T(1),
   '(d) ' + b(q(n['C2']['d'])) + ' (differences 1, 3, 5, 7, 9)' + T(1) + ' &nbsp;·&nbsp; (e) ' + b(eq(*n['C2']['e'])) + T(1)],
  'note': '(b) Rotating about the origin instead gives (&minus;2, 5). The arrow from (1, 1) is (4 / 1); a quarter turn anticlockwise '
          'makes it (&minus;1 / 4). (e) y = 4x + 3 uses the point&rsquo;s y as the intercept.'},
 {'n': '3', 'marks': 2, 'lines': ['5 steps fall by 20: difference ' + q(n['C3'][0]) + T(1), b(nth(*n['C3'])) + T(1)],
  'note': 'Dividing 20 by 9 &minus; 4 = 5 is the step; dividing by 9 or by 4 is the usual error. Check: 27 &minus; 16 = 11.'},
 {'n': '4', 'marks': 2, 'lines': ['13n &minus; 4 = 9, 22, 35, 48, 61, 74, 87, 100 ' + T(1), b(q(n['C4'][1])) + ' (the 8th term)' + T(1)],
  'note': 'Listing is a perfectly good method; so is &ldquo;13n must end in 4&rdquo;. Answering 8 (the position) scores 1.'},
 {'n': '5', 'marks': 2, 'lines': ['(a) 5a &minus; 3 = 17, a = ' + b(q(n['C5']['a'])) + T(1),
                                  '(b) 4x &minus; 3 = x, x = ' + b(q(n['C5']['fixed'])) + T(1)],
  'note': '(b) is the input whose output equals itself. Students who try 0 and stop have not set up the equation.'},
 {'n': '6', 'marks': 2, 'lines': ['gradient &minus;12 &divide; 6 = ' + q(n['C6'][0]) + T(1), b(eq(*n['C6'])) + T(1)],
  'note': 'Using (&minus;3, 10) to find c: 10 = &minus;2(&minus;3) + c, c = 4. c = 16 comes from taking &minus;2 &times; &minus;3 as &minus;6.'},
 {'n': '7', 'marks': 2, 'lines': ['(a) ' + b(svec(*n['C7']['a'])) + T(1), '(b) three times is ' + svec(-9, 15) + ': ' + b(pt(n['C7']['b'])) + T(1)],
  'note': '(b) adds the vector three times. Applying it once gives (2, &minus;3) and earns nothing.'},
 {'n': '8', 'marks': 2, 'lines': ['(a) (a, 3) &rarr; (3, a), so a = ' + b(q(n['C8']['a'])) + T(1),
                                  '(b) midpoint of 7 and &minus;1: k = ' + b(q(n['C8']['b'])) + T(1)],
  'note': '(b) 4 (half of 7 + 1) is the error: the mirror is halfway between y = 7 and y = &minus;1.'},
 {'n': '9', 'marks': 2, 'lines': ['(a) undo by turning 90&deg; clockwise: Q = ' + b(pt(n['C9']['a'])) + T(1),
                                  '(b) (2, 1) is the midpoint of R and (5, &minus;2): R = ' + b(pt(n['C9']['b'])) + T(1)],
  'note': '(a) (&minus;7, &minus;3) means he turned anticlockwise again instead of undoing. Always check the answer forwards.'},
 {'n': '10', 'marks': 2, 'lines': ['(a) ' + b(q(n['C10']['m'])) + ': the charge ' + b('falls 15% every hour') + T(1),
                                   '(b) ' + b(q(n['C10']['t30']) + ' hours') + T(1)],
  'note': '(b) 2 hours is the time for the charge to <i>fall by</i> 30%, not to reach 30%.'},
 {'n': '11', 'marks': 3, 'lines': ['(a) y = ' + b(L(n['C11']['ys'])) + T(1),
                                   '(b) four points plotted ' + T(1) + '; one ruled line from x = &minus;3 to 6 ' + T(1)],
  'note': 'Each value needs 2x + 3y = 6 solved for y: at x = &minus;3, 3y = 12. A table built from y = 6 &minus; 2x is the error.'},
 {'n': '12', 'marks': 3, 'lines': ['(a) from (&minus;3, 3) to (3, &minus;1): &minus;4 &divide; 6 ' + T(1) + ' = ' + b(q(n['C12']['m'])) + T(1),
                                   '(b) ' + b(eq(n['C12']['m'], n['C12']['c'])) + T(1)],
  'note': 'He must pick points where the line crosses grid corners; (1, 0.33…) read by eye is not one. &minus;' + fr(3, 2) + ' is the upside-down division.'},
 {'n': '13', 'marks': 3, 'lines': ['(a) ' + L(n['C13']['seq']) + T(1) + '; ' + b(nth(*n['C13']['nth'])) + T(1),
                                   '(b) 4n + 4 = 60, n = 14: ' + b(q(n['C13']['white60']) + ' white tiles') + T(1)],
  'note': 'Pattern 1 has 8 grey tiles, not 4: the corners count. (b) answering 14 gives n, not the white tiles, which are n &times; n.'},
 {'n': '14', 'marks': 3, 'lines': ['(a) (3 + 3) &times; 4 = ' + b(q(n['C14']['a'])) + T(1),
                                   '(b) 0 &divide; 4 &minus; 3 = &minus;3, &times; 2: ' + b(q(n['C14']['b'])) + T(1),
                                   '(c) y = 4(x/2 + 3) = ' + b(eq(*n['C14']['lin'])) + T(1)],
  'note': '(c) y = 2x + 3 forgets to multiply the 3 by 4. Check with x = 6: 2(6) + 12 = 24.'},
 {'n': '15', 'marks': 3, 'lines': ['(a) B at ' + b(pts(n['C15']['B'])) + T(2) + '; mirror taken as x = 1 or x = 2 [1]',
                                   '(b) k = ' + b('1.5') + T(1)],
  'note': 'Half-square mirrors are where counting squares breaks. (0, 1) is 1.5 from the line, so its image is at x = 3.'},
 {'n': '16', 'marks': 3, 'lines': ['(a) U at ' + pts(n['C16']['U']) + T(2) + '; correct turn about the origin instead [1]',
                                   '(b) ' + b(pts(n['C16']['U'])) + T(1)],
  'note': 'Tracing paper pinned at (&minus;1, 2) is the method. Any corner checks it: (0, 3) is 1 right and 1 up from the centre; '
          'a quarter turn clockwise makes it 1 right and 1 down.'},
 {'n': '17', 'marks': 3, 'lines': [b('rotation') + T(1) + ', ' + b('90&deg; anticlockwise') + T(1) + ', about ' + b('(1, &minus;1)') + T(1)],
  'note': 'Centre (0, 0) is the guess to look for. Test it: (2, 1) about the origin goes to (&minus;1, 2), not (&minus;1, 0).'},
 {'n': '18', 'marks': 3, 'lines': ['(a) 30 km in 2 hours = ' + b(q(n['C18']['out']) + ' km/h') + T(1),
                                   '(b) ' + b('resting') + ' (at the lake, 30 km from home)' + T(1),
                                   '(c) 30 km in 1.5 hours = ' + b(q(n['C18']['back']) + ' km/h') + T(1)],
  'note': '(c) The line ends at 4.5 hours, so the journey home takes 1.5 hours. Reading it as 2 hours gives 15 km/h.'},
 {'n': '19', 'marks': 5, 'lines': ['(a) ' + b(q(n['C19']['p20'])) + T(1),
                                   '(b) ' + b(eq(*n['C19']['line'])) + T(1),
                                   '(c) 4 &times; 45 + 3 = 183, so ' + b('yes') + T(1),
                                   '(d) (x, y) &rarr; (&minus;x, y) ' + T(1) + ': ' + b(eq(*n['C19']['refl'])) + T(1)],
  'note': 'The y-intercept (0, 3) is on the mirror, so it stays: only the gradient changes sign. y = &minus;4x &minus; 3 is the x-axis reflection, the usual mix-up.'},
 {'n': '20', 'marks': 5, 'lines': ['(a) ' + b(eq(*n['C20']['line'])) + T(1),
                                   '(b) ' + b(pt(n['C20']['xi']) + ' and ' + pt(n['C20']['yi'])) + T(1),
                                   '(c) ' + b(pt(n['C20']['xi_']) + ' and ' + pt(n['C20']['yi_'])) + T(1),
                                   '(d) ' + b(eq(*n['C20']['im'])) + T(1) + '; the gradient is unchanged, the intercept changes sign' + T(1)],
  'note': '(a) y = 2x &minus; 1 (multiplying before subtracting) is the 9.4 error that breaks everything after it. A half turn keeps every '
          'gradient — which is why the two lines are parallel.'},
 {'n': '21', 'marks': 5, 'lines': ['(a) x = 6 &minus; x gives (3, 3) ' + T(1) + '; with ' + b('(0, 0), (6, 0)') + T(1),
                                   '(b) ' + b(pts(n['C21']['im'])) + T(2) + '; two corners right [1]',
                                   '(c) a ' + b('square') + ' of side 6, area ' + b('36') + T(1)],
  'note': '(3, 3) is the centre, so it does not move. The four quarter turns fill the 6 by 6 square exactly — each triangle has area 9.'},
 {'n': '22', 'marks': 5, 'lines': ['(a) 20 &divide; 4 = ' + b(q(n['C22']['line'][0])) + T(1),
                                   '(b) 5 = 5(2) + c ' + T(1) + ', ' + b(nth(*n['C22']['line'])) + T(1),
                                   '(c) 5n &minus; 5 = 300, ' + b('the %sst term' % q(n['C22']['t300'])) + T(1),
                                   '(d) it is the ' + b('zero term') + ': the term before the first, first term minus the difference' + T(1)],
  'note': 'The first term is 0, which he may doubt; 5(1) &minus; 5 = 0 is right.'},
 {'n': '23', 'marks': 5, 'lines': ['(a) ' + b(RS + q(n['C23']['x4'])) + T(1),
                                   '(b) ' + b('250') + ': ' + RS + '250 a month (no joining fee)' + T(1),
                                   '(c) ' + b('%d months, %s%d' % (n['C23']['meet'][0][0], RS, n['C23']['meet'][0][1])) + T(1),
                                   '(d) X: 600 + 9 &times; 150 = %d; Y: 9 &times; 250 = %d ' % (n['C23']['x9'], n['C23']['y9']) + T(1) +
                                   '; ' + b('Club X, by %s%d' % (RS, n['C23']['y9'] - n['C23']['x9'])) + T(1)],
  'note': 'The y-axis goes up in 100s with labels every 500 — counting squares as 500s is the error. (d) needs both totals.'},
 {'n': '24', 'marks': 5, 'lines': ['(a) ' + b(pts(n['C24']['half'])) + T(1),
                                   '(b) ' + b(pts(n['C24']['fin'])) + T(1),
                                   '(c) ' + b('reflection') + T(1) + ' in ' + b('the y-axis (x = 0)') + T(1),
                                   '(d) the final image is ' + b('flipped') + ' (a mirror image); a translation only slides, so it cannot flip it back' + T(1)],
  'note': '&ldquo;Rotation then reflection&rdquo; is two transformations and scores 0 in (c). A half turn plus a flip is always a flip.'},
]

SD = [
 {'n': '1', 'marks': 5, 'lines': [
   '(a) 2, 5, 14, ' + b(q(n['D1']['a'])) + T(1) + ' &nbsp;·&nbsp; (b) ' + b(q(n['D1']['b'][1])) + T(1) + ' &nbsp;·&nbsp; (c) ' + b(q(n['D1']['c'])) + T(1),
   '(d) ' + b(q(n['D1']['d'])) + T(1) + ' &nbsp;·&nbsp; (e) ' + b(pt(n['D1']['e'])) + T(1)],
  'note': '(b) 5 is the position, not the term. (e) about the origin the answer would be (&minus;2, &minus;3); the arrow from (1, 0) '
          'is (2 / &minus;2), turned clockwise (&minus;2 / &minus;2).'},
 {'n': '2', 'marks': 5, 'lines': [
   '(a) ' + b(pt(n['D2']['a'])) + T(1) + ' &nbsp;·&nbsp; (b) (3, 10) then ' + b(pt(n['D2']['b'])) + T(1) + ' &nbsp;·&nbsp; (c) ' + b(q(n['D2']['c'])) + T(1),
   '(d) 4, 5, 9, 14: ' + b(q(n['D2']['d'][0][0])) + T(1) + ' &nbsp;·&nbsp; (e) ' + b(eq(*n['D2']['e'])) + T(1)],
  'note': '(d) The 2nd term is 14 &minus; 9 = 5 and the 1st is 9 &minus; 5 = 4. (e) gradient 6 means 2y was not divided by 2.'},
 {'n': '3', 'marks': 2, 'lines': ['10 steps rise by 50: difference ' + q(n['D3'][0]) + T(1), b(nth(*n['D3'])) + T(1)],
  'note': 'Check: 5(10) + 2 = 52. Dividing 102 &minus; 52 by 20 instead of by the 10 steps between the terms gives a difference of 2.5 — the usual error.'},
 {'n': '4', 'marks': 2, 'lines': ['first above 100 is 101 (n = 16); last below 200 is 197 (n = 32)' + T(1), b('%d terms' % n['D4']) + T(1)],
  'note': '16 is the fence-post error (32 &minus; 16). Both ends count.'},
 {'n': '5', 'marks': 2, 'lines': ['(a) 3(2 + a) = 21, a = ' + b(q(n['D5']['a'])) + T(1), '(b) 3(x + 5) = 0, x = ' + b(q(n['D5']['zero'])) + T(1)],
  'note': '(a) a = 15 means he ignored the order (2 &times; 3 + a = 21).'},
 {'n': '6', 'marks': 2, 'lines': ['(a) gradient &minus;3, ' + b(eq(*n['D6']['line'])) + T(1),
                                  '(b) &minus;3x + 13 = 0: ' + b('(' + q(n['D6']['xint']) + ', 0)') + ' or (4' + fr(1, 3) + ', 0)' + T(1)],
  'note': 'An x-crossing that is not a whole number is correct here; rounding it to (4, 0) loses the mark.'},
 {'n': '7', 'marks': 2, 'lines': ['(a) 4 &times; ' + svec(3, -2) + ' + ' + svec(-5, 1) + ' = ' + b(svec(*n['D7']['a'])) + T(1),
                                  '(b) ' + b(svec(*n['D7']['b'])) + T(1)],
  'note': 'Forgetting to multiply by 4 gives (&minus;2 / &minus;1). (b) is (a) with both signs changed.'},
 {'n': '8', 'marks': 2, 'lines': ['(a) the coordinates swap: ' + b('y = x') + T(1), '(b) (k, 2k) &rarr; (2k, k) = (6, 3): k = ' + b(q(n['D8']['k'])) + T(1)],
  'note': '(a) y = &minus;x is the error: (&minus;1, 4) in y = &minus;x goes to (&minus;4, 1).'},
 {'n': '9', 'marks': 2, 'lines': ['undo with 90&deg; clockwise about (2, &minus;1) ' + T(1), 'P = ' + b(pt(n['D9'])) + T(1)],
  'note': 'Check forwards: the arrow from the centre to P is (4 / &minus;2); anticlockwise it becomes (2 / 4), landing on (4, 3).'},
 {'n': '10', 'marks': 2, 'lines': ['(a) ' + b(q(n['D10']['m']) + ' cm per minute') + T(1), '(b) ' + b(q(n['D10']['empty']) + ' minutes') + T(1)],
  'note': '(b) 15 minutes is where the given line stops, not where the depth reaches 0.'},
 {'n': '11', 'marks': 3, 'lines': ['(a) y = ' + b(L(n['D11']['ys'])) + T(1),
                                   '(b) five points plotted ' + T(1) + '; one ruled line from x = &minus;2 to 6 ' + T(1)],
  'note': 'Halving a negative: at x = &minus;2, 3 &minus; (&minus;1) = 4. A gradient of &minus;2 drawn by habit lands on the wrong points at once.'},
 {'n': '12', 'marks': 3, 'lines': ['(a) from (2, &minus;1) to (4, 2): 3 &divide; 2 = ' + b(q(n['D12']['line'][0])) + T(1),
                                   '(b) &minus;1 = ' + fr(3, 2) + '(2) + c ' + T(1) + ', ' + b(eq(*n['D12']['line'])) + T(1)],
  'note': 'The intercept is off the grid, so it must be calculated. A c read by extending the line by eye is not accepted unless shown to fit a point.'},
 {'n': '13', 'marks': 3, 'lines': ['(a) ' + b(nth(*n['D13']['nth'])) + T(1),
                                   '(b) 4n + 2 &ge; 95, n &ge; 23.25 ' + T(1) + '; ' + b(q(n['D13']['need'][0]) + ' tables') + T(1)],
  'note': 'Here the answer rounds <i>up</i> — 23 tables seat only 94. Compare Paper A Q13, where it rounds down.'},
 {'n': '14', 'marks': 3, 'lines': ['(a) ' + b('x &rarr; (x + 5)/3') + T(1),
                                   '(b) 3x &minus; 5 = (x + 5)/3, 9x &minus; 15 = x + 5 ' + T(1) + ', x = ' + b(q(n['D14']['same'][0])) + T(1)],
  'note': 'It is the point where the line meets y = x. Answers of 2 or 3 from trial and error score 0 without the equation.'},
 {'n': '15', 'marks': 3, 'lines': ['(a) ' + b('reflection') + T(1) + ' in ' + b('y = 0.5') + T(1), '(b) k = ' + b('0.5') + T(1)],
  'note': 'y = 0 or y = 1 from counting squares is the error: (1, 2) and (1, &minus;1) are 3 apart, so the mirror is 1.5 from each.'},
 {'n': '16', 'marks': 3, 'lines': [b('rotation') + T(1) + ', ' + b('90&deg; clockwise') + T(1) + ', about ' + b('(&minus;1, 2)') + T(1)],
  'note': 'Check: (&minus;4, 2) is 3 left of the centre; a quarter turn clockwise puts it 3 up, at (&minus;1, 5). Award the centre mark only with a check shown.'},
 {'n': '17', 'marks': 3, 'lines': ['(a) undo the reflection: (&minus;4, 1); undo the translation with ' + svec(3, -2) + T(1) + ': ' + b(pt(n['D17']['a'])) + T(1),
                                   '(b) ' + b(pt(n['D17']['b'])) + T(1)],
  'note': 'Undo the last move first. (b) (0, 5) is on the mirror, so it only needs the translation undone.'},
 {'n': '18', 'marks': 3, 'lines': ['(a) 180&deg;C in 12 minutes = ' + b(q(n['D18']['up']) + '&deg;C per minute') + T(1),
                                   '(b) ' + b(q(n['D18']['t140'][0]) + ' minutes') + T(1) + ' and ' + b(q(n['D18']['t140'][1]) + ' minutes') + T(1)],
  'note': '(a) 200 &divide; 12 forgets that it started at 20&deg;C. (b) needs both times; the second is on the cooling line.'},
 {'n': '19', 'marks': 5, 'lines': ['(a) ' + b(L(n['D19']['p'])) + T(1),
                                   '(b) ' + b(nth(*n['D19']['qn'])) + T(1),
                                   '(c) 3n + 4 = 34 &minus; 3n, n = 5 ' + T(1) + '; ' + b('the 5th term, %d' % n['D19']['meet'][0][1]) + T(1),
                                   '(d) its x-coordinate must be a ' + b('positive whole number') + ' (a position)' + T(1)],
  'note': 'The 9 &rarr; 11 link at its plainest: the line through the plotted points <i>is</i> the nth term.'},
 {'n': '20', 'marks': 5, 'lines': ['(a) ' + b('y = 2x + 6') + T(1),
                                   '(b) (0, 6), (&minus;3, 0) &rarr; ' + pts(n['D20']['im']) + T(1) + ': ' + b(eq(*n['D20']['line'])) + T(1),
                                   '(c) inverse: &minus; 6 then &divide; 2, i.e. y = (x &minus; 6)/2 = ' + fr(1, 2) + 'x &minus; 3' + T(1),
                                   '(d) ' + b(pt(n['D20']['meet'][0])) + ', on the line y = x' + T(1)],
  'note': 'Reflecting in y = x swaps x and y, which is exactly what an inverse does. The best answer of the set if he sees it.'},
 {'n': '21', 'marks': 5, 'lines': ['(a) y = 6 meets y = 2x at (3, 6) ' + T(1) + '; with ' + b('(0, 0), (0, 6)') + T(1),
                                   '(b) ' + b(pts(n['D21']['im'])) + T(1),
                                   '(c) gradient 2 ' + T(1) + ', ' + b(eq(*n['D21']['line'])) + T(1)],
  'note': 'y = 2x &minus; 3 (only the vertical part of the vector used) is the error. Check with (5, 3): 2(5) &minus; 7 = 3.'},
 {'n': '22', 'marks': 5, 'lines': ['(a) ' + b('A') + ': its line is steeper (falls 2 cm an hour against 1)' + T(1),
                                   '(b) ' + b('after %d hours, %d cm' % n['D22']['meet'][0]) + T(2) + '; one value right [1]',
                                   '(c) ' + b('h = 30 &minus; 2t') + T(1),
                                   '(d) ' + b('%d hours' % n['D22']['outA']) + T(1)],
  'note': 'Read (b) off the grid or solve 30 &minus; 2t = 20 &minus; t; either earns both marks.'},
 {'n': '23', 'marks': 5, 'lines': ['(a) B at ' + b(pts(n['D23']['B'])) + T(2) + '; anticlockwise [1]',
                                   '(b) C at ' + b(pts(n['D23']['C'])) + T(1),
                                   '(c) ' + b('reflection') + T(1) + ' in ' + b('y = x') + T(1)],
  'note': 'Follow through (b) and (c) from his B. Answering &ldquo;rotation&rdquo; in (c) misses that a turn and a flip make a flip.'},
 {'n': '24', 'marks': 5, 'lines': ['(a) the terms go ' + b('down') + ', so the difference is &minus;3 and the zero term is 23 ' + T(1) + ': ' + b(nth(*n['D24']['zara'])) + T(1),
                                   '(b) reflecting in the x-axis changes the sign of every y-value, so the gradient changes sign too' + T(1) + ': ' + b('y = &minus;3x + 2') + T(1),
                                   '(c) e.g. (1, 1) is on y = 3x &minus; 2; its image (1, &minus;1) is not on y = 3x + 2 (that gives 5)' + T(1)],
  'note': 'One error from each unit, chosen because both survive a quick glance. Zara&rsquo;s formula gives 20 for n = 1 and '
          '23 for n = 2 — it climbs while the sequence falls. Naming the rule matters more than the right answer.'},
]
SCHEMES = [('Paper A &mdash; Medium', SA), ('Paper B &mdash; Medium', SB), ('Paper C &mdash; Hard', SC), ('Paper D &mdash; Hard', SD)]


# =====================================================================================================
# 5. Verification — runs on every build
# =====================================================================================================
def _nth_brute(seq):
    """Every (d, c) with d*n + c matching the given terms, searched — not derived."""
    return [(d, seq[0] - d) for d in range(-1000, 1001)
            if all(d * (i + 1) + seq[0] - d == t for i, t in enumerate(seq))]

def _on(m, c, P_):
    return all(Fr(y) == Fr(m) * Fr(x) + Fr(c) for x, y in P_)

def _on_poly(poly, p):
    x, y = Fr(p[0]), Fr(p[1])
    for (u, v), (s, t) in zip(poly[:-1], poly[1:]):
        u, v, s, t = Fr(u), Fr(v), Fr(s), Fr(t)
        if min(u, s) <= x <= max(u, s) and min(v, t) <= y <= max(v, t) and (x - u) * (t - v) == (y - v) * (s - u):
            return True
    return False

def _in_graph(g, p): return g.x0 <= p[0] <= g.x1 and g.y0 <= p[1] <= g.y1
def _readable(g, p): return _in_graph(g, p) and gridline(p[0], g.x0, g.xs) and gridline(p[1], g.y0, g.ys)

def _verify():
    FAM = tg._family()
    def only(obj, im, tf):
        return {tg._canon(s) for s in FAM if same(img(s, obj), im)} == {tg._canon(tf)}
    F = Fr
    # -- 1. answers, against values worked out by hand (see the hub/paper text) ------------------
    exp = {
     ('A1', 'a'): [34, 27], ('A1', 'b'): 59, ('A1', 'c'): 22, ('A1', 'e'): (3, 5),
     ('A2', 'a'): (3, 1), ('A2', 'b'): (-4, -1), ('A2', 'c'): -3, ('A2', 'd'): -5,
     ('A4', 'a'): 16, ('A4', 'b'): None, ('A5', 'a'): 8, ('A5', 'b'): 12, ('A6', 'a'): 4, ('A6', 'b'): -2,
     ('A7', 'a'): (4, -6), ('A7', 'b'): (-4, 6), ('A8', 'a'): (-1, -1), ('A8', 'b'): (-3, 4),
     ('A9', 'a'): (4, -3), ('A9', 'b'): (-4, 3), ('A11', 'ys'): [-4, -1, 2, 5, 8], ('A13', 'nth'): (6, 76), ('A13', 'most'): 12,
     ('A14', 'a'): -4, ('A14', 'b'): 12, ('A15', 'B'): [(1, -3), (4, -3), (1, -5)], ('A15', 'fixed'): [(1, 1)],
     ('A16', 'S'): [(1, 4), (1, 1), (3, 1)], ('A17', 'B'): [(1, 2), (1, 5), (3, 2)], ('A18', 'm'): -3, ('A18', 'at4'): 12,
     ('A19', 'nth'): (3, 5), ('A19', 'on'): True, ('A20', 'p'): [(0, -1), (3, 5)], ('A20', 'im'): [(0, -1), (-3, 5)],
     ('A20', 'line'): (-2, -1), ('A21', 'A_'): (5, 3), ('A21', 'B_'): (7, 7), ('A21', 'line'): (2, -7),
     ('A22', 'nth'): (500, 1200), ('A22', 'over'): (14, 8200), ('A23', 'P_'): (2, 0), ('A23', 'Q_'): (0, -2),
     ('A23', 'line'): (1, -2), ('A24', 'a'): (15, 25), ('A24', 'b'): (5, 155), ('A24', 'meet'): [(13, 220)],

     ('B1', 'a'): [43, 52], ('B1', 'b'): 93, ('B1', 'c'): 8, ('B1', 'e'): (2, 7),
     ('B2', 'a'): (-2, 1), ('B2', 'b'): (2, 3), ('B2', 'c'): -2, ('B2', 'd'): 22,
     ('B4', 'a'): 19, ('B4', 'b'): None, ('B5', 'a'): 11, ('B5', 'b'): -10, ('B6', 'a'): 4, ('B6', 'b'): -2,
     ('B7', 'a'): (-5, 4), ('B7', 'b'): (5, -4), ('B8', 'a'): (6, -1), ('B8', 'b'): (2, -5),
     ('B9', 'a'): (1, 5), ('B9', 'b'): (-5, 1), ('B11', 'ys'): [8, 5, 2, -1, -4], ('B13', 'nth'): (3, 8), ('B13', 'most'): 17,
     ('B14', 'a'): -18, ('B14', 'b'): 9, ('B15', 'B'): [(7, 3), (5, 3), (7, 6)], ('B15', 'fixed'): [(-3, 3)],
     ('B16', 'S'): [(4, 1), (4, 4), (2, 4)], ('B17', 'B'): [(1, 4), (1, 2), (4, 2)], ('B18', 'm'): 2, ('B18', 'at15'): 50,
     ('B19', 'nth'): (5, -4), ('B19', 'on'): True, ('B20', 'p'): [(0, 1), (2, 7)], ('B20', 'im'): [(0, -1), (2, -7)],
     ('B20', 'line'): (-3, -1), ('B21', 'A_'): (1, 6), ('B21', 'B_'): (3, 12), ('B21', 'line'): (3, 3),
     ('B22', 'nth'): (120, 230), ('B22', 'most'): 14, ('B23', 'P_'): (-3, 0), ('B23', 'Q_'): (0, 6),
     ('B23', 'line'): (2, 6), ('B24', 'a'): (35, -15), ('B24', 'b'): (5, 225), ('B24', 'meet'): [(8, 265)],

     ('C1', 'a'): 7, ('C1', 'b'): (13, -2), ('C1', 'c'): 12, ('C1', 'e'): (4, 5),
     ('C2', 'a'): (-4, 6), ('C2', 'b'): (0, 5), ('C2', 'c'): -4, ('C2', 'd'): 28, ('C2', 'e'): (4, -5),
     ('C5', 'a'): 4, ('C5', 'fixed'): 1, ('C7', 'a'): (-3, 5), ('C7', 'b'): (-4, 7), ('C8', 'a'): -2, ('C8', 'b'): 3,
     ('C9', 'a'): (7, 3), ('C9', 'b'): (-1, 4), ('C10', 'm'): -15, ('C10', 't30'): 4,
     ('C11', 'ys'): [4, 2, 0, -2], ('C13', 'seq'): [8, 12, 16], ('C13', 'nth'): (4, 4), ('C13', 'n60'): 14, ('C13', 'white60'): 196,
     ('C14', 'a'): 24, ('C14', 'b'): -6, ('C14', 'lin'): (2, 12), ('C15', 'B'): [(5, 1), (3, 1), (3, 4)],
     ('C16', 'U'): [(0, 1), (0, -2), (2, 1)], ('C17', 'B'): [(-1, 0), (-1, 3), (-3, 0)], ('C18', 'out'): 15, ('C18', 'back'): 20,
     ('C19', 'p20'): 83, ('C19', 'on'): True, ('C19', 'refl'): (-4, 3), ('C20', 'line'): (2, -2),
     ('C20', 'xi_'): (-1, 0), ('C20', 'yi_'): (0, 2), ('C20', 'im'): (2, 2), ('C21', 'im'): [(6, 0), (6, 6), (3, 3)],
     ('C22', 'line'): (5, -5), ('C22', 't300'): 61, ('C23', 'x4'): 1200, ('C23', 'meet'): [(6, 1500)],
     ('C23', 'x9'): 1950, ('C23', 'y9'): 2250, ('C24', 'half'): [(-1, -2), (-4, -2), (-1, -4)],
     ('C24', 'fin'): [(-1, 2), (-4, 2), (-1, 4)],

     ('D1', 'a'): 41, ('D1', 'b'): (5, 4), ('D1', 'c'): 2, ('D1', 'd'): F(3, 2), ('D1', 'e'): (-1, -2),
     ('D2', 'a'): (-1, 4), ('D2', 'b'): (3, -10), ('D2', 'c'): -3, ('D2', 'd'): [(4, 5)], ('D2', 'e'): (3, -4),
     ('D5', 'a'): 5, ('D5', 'zero'): -5, ('D6', 'line'): (-3, 13), ('D6', 'xint'): F(13, 3),
     ('D7', 'a'): (7, -7), ('D7', 'b'): (-7, 7), ('D8', 'k'): 3, ('D10', 'm'): -6, ('D10', 'empty'): 20,
     ('D11', 'ys'): [4, 3, 2, 1, 0], ('D12', 'line'): (F(3, 2), -4), ('D13', 'nth'): (4, 2), ('D13', 'need'): (24, 98),
     ('D14', 'same'): [F(5, 2)], ('D15', 'B'): [(1, -1), (4, -1), (1, -3)], ('D16', 'Q'): [(-1, 5), (2, 5), (-1, 3)],
     ('D17', 'a'): (-1, -1), ('D17', 'b'): (3, 3), ('D18', 'up'): 15, ('D18', 'down'): -5, ('D18', 't140'): [8, 44],
     ('D19', 'p'): [7, 10, 13], ('D19', 'qn'): (-3, 34), ('D19', 'meet'): [(5, 19)],
     ('D20', 'im'): [(6, 0), (0, -3)], ('D20', 'line'): (F(1, 2), -3), ('D20', 'meet'): [(-6, -6)],
     ('D21', 'im'): [(2, -3), (5, 3), (2, 3)], ('D21', 'line'): (2, -7), ('D22', 'meet'): [(10, 10)], ('D22', 'outA'): 15,
     ('D23', 'B'): [(1, 5), (1, 2), (3, 2)], ('D23', 'C'): [(1, -5), (1, -2), (3, -2)], ('D24', 'zara'): (-3, 23),
    }
    for (k, key), want in exp.items():
        got = N[k][key]
        norm = lambda v: [norm(x) for x in v] if isinstance(v, list) else (tuple(F(x) for x in v) if isinstance(v, tuple) else v)
        assert norm(got) == norm(want), (k, key, got, want)
    for k, want in {'A3': (5, 2), 'B3': (-3, 14), 'C3': (-4, 27), 'C4': (8, 100), 'C6': (-2, 4), 'D3': (5, 2),
                    'D4': 17, 'D9': (6, -3)}.items():
        got = N[k]
        assert (tuple(F(x) for x in got) if isinstance(got, tuple) else got) == (tuple(F(x) for x in want) if isinstance(want, tuple) else want), (k, got, want)
    # -- 2. sequences by brute force -----------------------------------------------------------
    for seq, dc in [([7, 12, 17, 22], (5, 2)), ([11, 8, 5, 2], (-3, 14)), ([82, 88, 94], (6, 76)), ([11, 14, 17], (3, 8)),
                    ([8, 11, 14, 17], (3, 5)), ([1, 6, 11, 16], (5, -4)), ([1700, 2200, 2700], (500, 1200)),
                    ([350, 470, 590], (120, 230)), ([40, 55, 70], (15, 25)), ([160, 165, 170], (5, 155)),
                    ([20, 55, 90], (35, -15)), ([230, 235, 240], (5, 225)), ([8, 12, 16], (4, 4)), ([6, 10, 14], (4, 2)),
                    ([31, 28, 25, 22], (-3, 34)), ([20, 17, 14, 11], (-3, 23)), ([7, 11, 15, 19], (4, 3))]:
        assert _nth_brute(seq) == [dc], (seq, _nth_brute(seq))
    assert [t for t in [6 * k - 5 for k in range(1, 200)] if t == 150] == []                  # A4(b): 150 is not a term
    assert [t for t in [4 * k + 9 for k in range(1, 200)] if t == 120] == []                  # B4(b)
    assert [d * 4 + c for d, c in [(-4, 27)]] == [11] and -4 * 9 + 27 == -9                    # C3: 4th 11, 9th -9
    assert 5 * 10 + 2 == 52 and 5 * 20 + 2 == 102                                              # D3
    assert [13 * k - 4 for k in range(1, 9)][-1] == 100 and all((13 * k - 4) % 10 for k in range(1, 8))
    assert [6 * k + 5 for k in (15, 16, 32, 33)] == [95, 101, 197, 203] and 32 - 16 + 1 == 17
    assert [50 - 4 * k for k in range(1, 14)][-2:] == [2, -2]                                   # C1(b)
    assert [7 * k - 31 for k in range(1, 6)][-2:] == [-3, 4]                                    # D1(b)
    assert 6 * 13 + 76 == 154 > 150 >= 6 * 12 + 76 and 3 * 18 + 8 > 60 >= 3 * 17 + 8           # rounding down
    assert 120 * 15 + 230 > 2000 >= 120 * 14 + 230 and 4 * 23 + 2 < 95 <= 4 * 24 + 2            # ...and up
    assert 500 * 13 + 1200 <= 8000 < 500 * 14 + 1200
    assert all(border_grey(k) == 4 * k + 4 for k in range(1, 40))                               # C13: built from the tiles
    assert len([(x, y) for x in range(16) for y in range(16) if not (0 < x < 15 and 0 < y < 15)]) == 60
    assert [3, 4, 7, 12, 19, 28][-1] == 28 and [4, 5, 9, 14][2:] == [9, 14] and 4 + 5 == 9 and 5 + 9 == 14
    # -- 3. functions, lines and graphs ---------------------------------------------------------
    assert (5 - 3) * 4 == 8 and (12 - 3) * 4 == 36 and 10 / 2 + 6 == 11 and -10 / 2 + 6 == 1
    assert 2 * (12 + 3) == 30 and F(30, 2) - 3 == 12 and 3 * (9 - 2) == 21 and F(21, 3) + 2 == 9
    assert (F(12, 3) - 5) == -1 and 4 * 2 - 9 == -1 and 3 * (2 + 5) == 21 and 3 * (-5 + 5) == 0
    assert 4 * 5 - 3 == 17 and 4 * 1 - 3 == 1                                                    # C5
    assert all(N['C14']['lin'][0] * x + N['C14']['lin'][1] == (F(x, 2) + 3) * 4 for x in range(-10, 11))
    assert 3 * F(5, 2) - 5 == F(5, 2) == F(F(5, 2) + 5, 3)                                       # D14: on y = x
    for (m, c), P2 in [((-3, 2), N['A12']['pts']), ((F(1, 2), 1), N['B12']['pts']), ((F(-2, 3), 1), N['C12']['pts']),
                       (N['D12']['line'], N['D12']['pts']), ((2, -7), [N['A21']['A_'], N['A21']['B_']]),
                       ((3, 3), [N['B21']['A_'], N['B21']['B_']]), ((-4, 3), [(-1, 7), (-2, 11), (-45, 183)]),
                       ((2, 2), [N['C20']['xi_'], N['C20']['yi_']]), ((5, -5), [(2, 5), (6, 25)]),
                       (N['D20']['line'], N['D20']['im']), ((2, -7), [N['D21']['im'][0], N['D21']['im'][1]]),
                       ((-3, 2), [(1, -1), (0, 2)]), ((F(-2, 3), 2), [(x, y) for x, y in zip(N['C11']['xs'], N['C11']['ys'])])]:
        assert _on(m, c, P2), (m, c, P2)
    assert _on(1, 2, [N['A23']['P'], N['A23']['Q']]) and _on(-2, 6, [N['B23']['P'], N['B23']['Q']])
    assert _on(3, -1, zip(N['A11']['xs'], N['A11']['ys'])) and _on(-3, 5, zip(N['B11']['xs'], N['B11']['ys']))
    assert _on(F(-1, 2), 3, zip(N['D11']['xs'], N['D11']['ys']))
    assert N['D12']['line'][1] < G['D12'].y0                                                    # intercept really is off the grid
    assert N['C20']['line'][0] == N['C20']['im'][0] and N['A23']['line'][0] == 1                 # half turns keep gradients
    assert 2 * (5 - -3) == 16 and 3 * (-4 + 2) == -6 and 4 * -3 + 9 == -3 and 10 - 3 * 4 == -2
    # Q24 of paper D: Dev's equation is wrong, the corrected one is right, Zara's starts wrong
    assert ap('Y(0)', (1, 1)) == (1, -1) and 3 * 1 + 2 != -1 and -3 * 1 + 2 == -1 and N['D24']['zwrong'] == 20
    # -- 4. drawn figures: lines pass through every point the scheme names, read-offs on grid lines,
    #       blank grids hold the whole table
    figline = {'A12': N['A12']['pts'], 'B12': N['B12']['pts'], 'C12': N['C12']['pts'], 'D12': N['D12']['pts']}
    for k, P2 in figline.items():
        g = G[k]
        for p in P2:
            assert any(_on_poly(ln, p) for ln in g.lines) and _readable(g, p), (k, p)
    for k in ('A11', 'B11', 'C11', 'D11'):
        g = G[k]
        for p in zip(N[k]['xs'], N[k]['ys']):
            assert _readable(g, p), ('blank grid cannot hold', k, p)
        assert g.x0 < min(N[k]['xs']) and max(N[k]['xs']) < g.x1, ('no margin either side', k)
    reads = {'A18': [(4, 12), (0, 24), (8, 0)], 'B18': [(15, 50), (0, 20), (40, 100)],
             'C18': [(2, 30), (3, 30), (F(9, 2), 0)], 'C23': [(4, 1200), (6, 1500), (0, 600), (0, 0), (10, 2500)],
             'D18': [(8, 140), (44, 140), (12, 200), (32, 200), (0, 20)], 'D22': [(10, 10), (15, 0), (0, 30), (0, 20)]}
    for k, P2 in reads.items():
        g = G[k]
        for p in P2:
            assert any(_on_poly(ln, p) for ln in g.lines) and _readable(g, p), (k, p)
    assert _on_poly(G['C23'].lines[0], (4, 1200)) and _on_poly(G['C23'].lines[1], (6, 1500)) and _on_poly(G['C23'].lines[0], (6, 1500))
    assert _on_poly(G['D22'].lines[0], (10, 10)) and _on_poly(G['D22'].lines[1], (10, 10))
    assert grad(*G['C23'].lines[1]) == 250 and grad(*G['C23'].lines[0]) == 150
    assert grad((0, 30), (15, 0)) == -2 and grad((0, 20), (16, 4)) == -1
    assert G['A18'].lines[0] == N['A18']['line'] and G['B18'].lines[0] == N['B18']['line']
    # -- 5. transformations: shapes printed are shapes computed; describe-fully answers are unique;
    #       blank grids hold every image; nothing overlaps
    assert [s['pts'] for s in G['A17'].shapes] == [N['A17']['A'], N['A17']['B']]
    assert [s['pts'] for s in G['B17'].shapes] == [N['B17']['A'], N['B17']['B']]
    assert [s['pts'] for s in G['C17'].shapes] == [N['C17']['A'], N['C17']['B']]
    assert [s['pts'] for s in G['D15'].shapes] == [N['D15']['A'], N['D15']['B']]
    assert [s['pts'] for s in G['D16'].shapes] == [N['D16']['P'], N['D16']['Q']]
    assert only(N['A17']['A'], N['A17']['B'], 'R(0,0,90,acw)') and only(N['B17']['A'], N['B17']['B'], 'R(0,0,90,cw)')
    assert only(N['C17']['A'], N['C17']['B'], 'R(1,-1,90,acw)')
    assert only(N['D15']['A'], N['D15']['B'], 'Y(0.5)') and only(N['D16']['P'], N['D16']['Q'], 'R(-1,2,90,cw)')
    assert only(N['D23']['A'], N['D23']['C'], 'D') and only(N['C24']['T'], N['C24']['fin'], 'X(0)')
    assert ap('R(0,0,90,cw)', (2, 1)) != (-1, 0)                                                 # C17 note: (0,0) fails
    assert ap('R(-1,2,90,cw)', (-4, 2)) == (-1, 5) and ap('R(1,1,90,acw)', (5, 2)) == (0, 5)
    assert ap('R(0,0,90,acw)', (5, 2)) == (-2, 5) and ap('R(0,0,90,cw)', (3, -2)) == (-2, -3)   # C2, D1 notes
    assert ap('R(2,-1,90,acw)', N['D9']) == (4, 3) and ap('R(0,0,90,acw)', N['C9']['a']) == (-3, 7)
    assert ap('R(2,1,180,cw)', N['C9']['b']) == (5, -2)
    assert ap('X(0)', ap('T(-3,2)', N['D17']['a'])) == (4, 1) and ap('X(0)', ap('T(-3,2)', N['D17']['b'])) == (0, 5)
    assert ap('X(1.5)', (F(3, 2), 2)) == (F(3, 2), 2) and ap('Y(0.5)', (4, F(1, 2))) == (4, F(1, 2))
    assert ap('E', (-1, 4)) == (-4, 1) and ap('D', (-1, 4)) == (4, -1)                         # D8 and its note
    assert ap('Y(3)', (7, -1)) == (7, 7) and ap('X(1)', (6, 3)) == (-4, 3)                      # A8, B8 notes
    assert img('R(0,0,90,acw)', N['A16']['R']) == P_((-1, -4), (-1, -1), (-3, -1))              # A16 note
    assert img('R(0,0,90,cw)', N['B16']['R']) == P_((-4, -1), (-4, -4), (-2, -4))               # B16 note
    assert sorted(N['C21']['T']) == P_((0, 0), (3, 3), (6, 0))
    quarter = [img('R(3,3,%d,acw)' % a, N['C21']['T']) for a in (0, 90, 180, 270)]
    corners = {p for t in quarter for p in t} - {(F(3), F(3))}
    assert corners == set(P_((0, 0), (6, 0), (6, 6), (0, 6)))                                    # four triangles tile the square
    assert 4 * F(1, 2) * 6 * 3 == 36
    assert N['A20']['im'][0] == N['A20']['p'][0] and N['B23']['Q_'] == N['B23']['Q']            # points on the mirror stay
    for k, g in G.items():
        if not isinstance(g, TGrid): continue
        allp = [s['pts'] for s in g.shapes] + g.blank_for
        for P2 in allp: assert tg.on_grid(g, P2), ('off grid', k, P2)
        for i in range(len(allp)):
            for j in range(i + 1, len(allp)):
                assert not tg.overlap(allp[i], allp[j]), ('shapes overlap on grid', k, i, j)
        for (u, v) in g.centres: assert g.x0 <= u <= g.x1 and g.y0 <= v <= g.y1
        for m in g.mirrors:
            t = tg.parse(m)
            if t[0] == 'X': assert g.x0 < t[1] < g.x1
            if t[0] == 'Y': assert g.y0 < t[1] < g.y1
    assert G['A15'].blank_for == [N['A15']['B']] and G['B15'].blank_for == [N['B15']['B']]
    assert G['C15'].blank_for == [N['C15']['B']] and G['C16'].blank_for == [N['C16']['U']]
    assert G['A16'].blank_for == [N['A16']['S']] and G['B16'].blank_for == [N['B16']['S']]
    assert G['D23'].blank_for == [N['D23']['B'], N['D23']['C']]
    # -- 6. marks: every scheme entry's [k] tags add up to its marks, and every entry has a note
    for (title, sc), (code, spec) in zip(SCHEMES, SPECS):
        assert len(sc) == len(spec['questions']), code
        for i, (s, qq) in enumerate(zip(sc, spec['questions']), 1):
            assert s['n'] == str(i) and s['marks'] == qq['marks'], (code, i)
            tags = sum(int(t) for line in s['lines'] for t in re.findall(r'<b>\[(\d)\]</b>', line))
            assert tags == s['marks'], (code, s['n'], tags)
            assert s.get('note'), (code, s['n'])
    # -- 7. house conventions
    for code, spec in SPECS:
        txt = ' '.join(spec['instructions'])
        assert 'nth term =' not in txt and 'y = mx + c' not in txt and 'describe fully' not in txt.lower(), code
    last = DP['questions'][-1]
    assert 'Two students' in last['text'] and 'Zara' in last['parts'][0]['text'] and 'Dev' in last['parts'][1]['text']
    # -- 8. every number quoted in a scheme note (the wrong answers the notes name)
    assert 6 * (10 - 1) == 54 and 3 * -1 + 1 == -2 and 3 * 2 + 17 == 23                         # A1, A11, D24
    assert through((0, -(2 * 0 - 1)), (3, -(2 * 3 - 1))) == (-2, 1)                            # A20: x-axis version
    assert through((0, -3), (1, -(4 * 1 + 3))) == (-4, -3)                                     # C19: x-axis version
    assert 10 - (-6) == 16 and F(102 - 52, 20) == F(5, 2)                                       # C6, D3
    assert 6 * 13 + 76 == 154 and 3 * 18 + 8 == 62 and 120 * 15 + 230 == 2030 and 4 * 23 + 2 == 94
    assert 500 * 13 + 1200 == 7700 and 36 // 4 - 3 == 6 and 1 * 2 - 6 == -4 and -1 * 2 + 5 == 3
    assert ap('R(0,0,90,acw)', (-3, 2)) == (-2, -3) and ap('R(0,0,90,cw)', (5, -1)) == (-1, -5)  # B2, B9 notes
    assert ap('R(0,0,90,acw)', (-3, 7)) == (-7, -3) and ap('X(1)', (6, 3)) == (-4, 3)          # C9, B8 notes
    assert 31 - 5 * 6 == 1 and 32 - 16 == 16 and 2 * 3 + 15 == 21 and (3 - 5, -2 + 1) == (-2, -1)
    assert ap('T(-3,5)', (5, -8)) == (2, -3) and ap('T(-9,15)', (5, -8)) == (-4, 7)
    assert F(-12, -6) == 2 and (2 + -3, -3 + 1) == (-1, -2)                                     # B6, B7 notes
    print('verified: every answer on all four papers recomputed, every figure checked')


# =====================================================================================================
# 6. Coverage — every subtopic, on every paper
# =====================================================================================================
SYLLABUS = ['9.1', '9.2', '9.3', '9.4', '11.1', '11.2', '11.3', '11.4', '14.3', '14.4', '14.5']
COVERAGE = {
 'a': [['9.1', '9.3', '9.4', '11.3', '14.4'], ['14.3', '14.5', '11.1', '9.1', '11.3'],
       ['9.2'], ['9.3'], ['9.4'], ['11.3'], ['14.3'], ['14.4'], ['14.5'], ['11.4'],
       ['11.1', '11.2'], ['11.3'], ['9.2', '9.3'], ['9.4'], ['14.4'], ['14.5'], ['14.5'], ['11.4', '11.3'],
       ['9.2', '11.3'], ['9.4', '11.1', '14.4', '11.3'], ['14.3', '11.3'], ['9.2', '9.3', '11.4'],
       ['11.1', '14.5', '11.3'], ['9.2', '9.3', '11.4']],
 'b': [['9.1', '9.3', '9.4', '11.3', '14.4'], ['14.3', '14.5', '11.1', '9.1', '11.3'],
       ['9.2'], ['9.3'], ['9.4'], ['11.3'], ['14.3'], ['14.4'], ['14.5'], ['11.4'],
       ['11.1', '11.2'], ['11.3'], ['9.2', '9.3'], ['9.4'], ['14.4'], ['14.5'], ['14.5'], ['11.4', '11.3'],
       ['9.2', '11.3'], ['9.4', '11.1', '14.4', '11.3'], ['14.3', '11.3'], ['9.2', '9.3', '11.4'],
       ['11.1', '14.4', '11.3'], ['9.2', '9.3', '11.4']],
 'c': [['9.1', '9.3', '9.4', '11.3', '14.4'], ['14.3', '14.5', '11.1', '9.1', '11.3'],
       ['9.2'], ['9.3'], ['9.4'], ['11.3'], ['14.3'], ['14.4'], ['14.5'], ['11.4'],
       ['11.1', '11.2'], ['11.3'], ['9.2', '9.3'], ['9.4', '11.1'], ['14.4'], ['14.5'], ['14.5'], ['11.4'],
       ['9.3', '11.3', '14.4'], ['9.4', '11.1', '14.5', '11.3'], ['11.1', '14.5'], ['9.2', '9.3', '11.3'],
       ['11.4'], ['14.5', '14.4']],
 'd': [['9.1', '9.3', '9.4', '11.3', '14.5'], ['14.4', '14.3', '11.1', '9.1', '11.3'],
       ['9.2'], ['9.3'], ['9.4'], ['11.3'], ['14.3'], ['14.4'], ['14.5'], ['11.4'],
       ['11.1', '11.2'], ['11.3'], ['9.2', '9.3'], ['9.4'], ['14.4'], ['14.5'], ['14.3', '14.4'], ['11.4'],
       ['9.2', '9.3', '11.3'], ['9.4', '11.1', '14.4', '11.3'], ['11.1', '14.3', '11.3'], ['11.4'],
       ['14.5', '14.4'], ['9.2', '11.3', '14.4']],
}

def coverage_check(code, spec):
    cov = COVERAGE[code]
    assert len(cov) == len(spec['questions']), (spec['title'], 'coverage length', len(cov))
    seen = sorted({s for qq in cov for s in qq}, key=SYLLABUS.index)
    missing = [s for s in SYLLABUS if s not in seen]
    assert not missing, (spec['title'], 'subtopics never examined: %s' % ', '.join(missing))
    return seen


# =====================================================================================================
# 7. Build
# =====================================================================================================
SECTIONS = (SEC1, SEC2, SEC3, SEC4)
SECTION_MARKS = {SEC1: 10, SEC2: 16, SEC3: 24, SEC4: 30}

def parts_total(spec):
    for i, qq in enumerate(spec['questions'], 1):
        if qq.get('parts'):
            got = sum(p.get('marks', 0) for p in qq['parts'])
            assert got == qq['marks'], (spec['title'], 'Q%d' % i, got, qq['marks'])

def section_totals(spec):
    """A later edit must not be able to unbalance the paper while still summing to 80."""
    tally, cur = {}, None
    for qq in spec['questions']:
        if qq.get('section'):
            cur = qq['section']
        assert cur is not None, (spec['title'], 'question before the first section heading')
        tally[cur] = tally.get(cur, 0) + qq['marks']
    assert tally == SECTION_MARKS, (spec['title'], tally, SECTION_MARKS)
    return tally

def main():
    _verify()
    files = []
    for code, spec in SPECS:
        t = sum(qq['marks'] for qq in spec['questions'])
        assert t == 80 == spec['marks'], (spec['title'], t)
        parts_total(spec)
        tally = section_totals(spec)
        seen = coverage_check(code, spec)
        print('paper %s: %d marks (%s), %d questions, all %d subtopics examined'
              % (code, t, ' / '.join(str(tally[s]) for s in SECTIONS), len(spec['questions']), len(seen)))
        p = os.path.join(OUT, 'maths-mock-u9-11-14-paper-%s.pdf' % code)
        build_paper2(spec, p)
        files.append(p)
    for title, sc in SCHEMES:
        assert sum(s['marks'] for s in sc) == 80, title
    p = os.path.join(OUT, 'maths-mock-u9-11-14-answers.pdf')
    build_scheme2([{'title': t, 'meta': '80 marks · 75 minutes', 'questions': sc} for t, sc in SCHEMES], p, {
        'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Mark schemes', 'meta': 'Papers A to D · 80 marks each · tutor copy',
        'intro': 'Marks in square brackets show how each total is split. Award method marks even when the final answer is '
                 'wrong. Column vectors are written (top / bottom) in this booklet. These are cross-unit papers, and the '
                 'Section 4 questions each join two units — nth term and gradient, a function and its reflected graph, a '
                 'shape whose corners come from lines. Four habits recur and are worth tracking across all four scripts: '
                 'writing the term-to-term rule as the nth term (n + 5 for 7, 12, 17, &hellip;), losing the sign of a '
                 'gradient, swapping clockwise and anticlockwise, and leaving the centre out of a rotation. He rarely makes '
                 'all four; find which two are his. Every number here was computed by '
                 'tools/papers/maths_mock_u9_11_14.py, and every printed line and shape was drawn from the same data.',
        'footer': 'Mark schemes · Grade 7 maths mock exam 2 · ' + UNITS})
    files.append(p)
    print('\n'.join(files))

if __name__ == '__main__':
    main()
