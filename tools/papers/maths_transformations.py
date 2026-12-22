#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Maths, Position and transformation (Unit 14.3–14.5): translation, reflection, rotation.
Papers A to D and the mark-scheme booklet.

Every coordinate that reaches a PDF is computed here first (section 1, `N`), and every printed shape is drawn
FROM the same object-plus-transformation data the answers are computed from (`G`), so a drawn image and its
mark-scheme coordinates cannot disagree. `_verify()` re-applies every transformation, checks that every
"describe fully" answer is the ONLY move in the unit that maps the object onto the image, checks that every
image a student must draw fits on the blank grid printed for it without overlapping the other shapes, and
asserts 30 marks, three sections, one note per scheme entry, and that Paper D ends with the two-students question.

paper_lib.py is not edited. It cannot embed a drawing or a column vector, so build_paper2 / build_scheme2 below
follow its layout code and add `fig` (a grid with shapes) to questions and parts, and `_qrow2`, which typesets a
column vector inline wherever the text contains [[v:a,b]].
"""
import os, re, sys
from fractions import Fraction as Fr
from itertools import product
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, Flowable, KeepTogether)
from paper_lib import (AVAIL, INK, SOFT, LINE, PAPERBG, S_Q, S_NOTE, S_SEC, S_ANS, S_ANSN, S_MARKS, S_NUM,
                       S_META, S_EYEBROW, S_TITLE, Ruled, Rule, NumberedCanvas, _header, _grid,
                       MARGIN_L, MARGIN_R, MARGIN_T, MARGIN_B)

OUT = os.path.join(ROOT, 'sheets')
os.makedirs(OUT, exist_ok=True)
EYEBROW = 'Base Camp · IGCSE Mathematics · Grade 7 · Position and transformation'
TOPIC = 'Translation, Reflection and Rotation'
GRIDC = colors.HexColor('#D9D5CC')
OBJF = colors.HexColor('#DDDDDD')
IMGF = colors.HexColor('#F1F1F1')
MIRC = colors.HexColor('#444444')

# =====================================================================================================
# 1. Geometry. Exact, with Fractions. The same tiny language as transformations.html:
#    T(a,b) · X(k) reflect in x = k · Y(k) reflect in y = k · D reflect in y = x · E reflect in y = −x ·
#    R(cx,cy,angle,cw|acw)
# =====================================================================================================
def parse(tf):
    tf = tf.replace(' ', '')
    if tf in ('D', 'E'): return (tf,)
    m = re.fullmatch(r'([TXYR])\((.*)\)', tf)
    k, a = m.group(1), m.group(2).split(',')
    if k == 'R': return ('R', Fr(a[0]), Fr(a[1]), int(a[2]), a[3])
    return (k,) + tuple(Fr(x) for x in a)

def ap(tf, p):
    t = parse(tf) if isinstance(tf, str) else tf
    x, y = Fr(p[0]), Fr(p[1])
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
def chain(pts, *tfs):
    for t in tfs: pts = img(t, pts)
    return pts
def S(pts): return frozenset((Fr(a), Fr(b)) for a, b in pts)
def same(P, Q): return S(P) == S(Q)
def P_(*pts): return [(Fr(a), Fr(b)) for a, b in pts]

def f(v):
    v = Fr(v)
    s = str(v.numerator) if v.denominator == 1 else ('%g' % float(v))
    return s.replace('-', '&minus;')
def pt(p): return '(%s, %s)' % (f(p[0]), f(p[1]))
def pts(P): return ', '.join(pt(p) for p in P)
def vec(a, b): return '[[v:%s,%s]]' % (a, b)                     # a column vector in question text
def svec(a, b): return '(%s / %s)' % (f(a), f(b))                # a column vector in the tutor's booklet

N = {}
# ---- Paper A
N['A1'] = dict(A=(-4, 3), B=(2, -5), C=(-3, -2))
N['A1']['mid'] = (Fr(-4 + 2, 2), Fr(3 - 5, 2))
N['A2'] = dict(T=P_((-5, 1), (-3, 1), (-5, 4)))
N['A2'].update(U=img('T(6,-4)', N['A2']['T']), back=(-6, 4), d=ap('T(-4,1)', (2, 3)))
N['A3'] = dict(A=P_((3, 1), (5, 1), (5, 2)))
N['A3'].update(B=img('X(1)', N['A3']['A']), C=img('D', N['A3']['A']))
N['A4'] = dict(a=ap('D', (6, -2)), b=ap('X(2)', (-3, 4)), c=2 * 2 - (-1))
N['A5'] = dict(R=P_((2, 1), (5, 1), (2, 3)))
N['A5'].update(S=img('R(0,0,90,acw)', N['A5']['R']), half=img('R(0,0,180,cw)', N['A5']['R']), e=ap('R(0,0,90,cw)', (3, 2)))
N['A6'] = dict(A=P_((1, 1), (3, 1), (1, 4)))
N['A6'].update(B=img('T(-4,-6)', N['A6']['A']), C=img('X(-1)', N['A6']['A']), D=img('R(0,0,90,cw)', N['A6']['A']))
# ---- Paper B
N['B1'] = dict(F=P_((-5, 2), (-3, 2), (-3, 5)))
N['B1'].update(G=img('T(7,-5)', N['B1']['F']), c=ap('T(4,-7)', (-3, 5)), d=ap('T(-5,4)', (0, 0)))
N['B2'] = dict(single=(3 - 5, -1 + 4), P=ap('T(2,-3)', (1, 1)))
N['B3'] = dict(K=P_((2, 3), (5, 3), (5, 5)))
N['B3'].update(L=img('Y(1)', N['B3']['K']), M=img('E', N['B3']['K']))
N['B4'] = dict(a=Fr(-3 + 5, 2), b=Fr(5 + -1, 2), P=P_((-4, 1), (-2, 1), (-2, 4)))
N['B4'].update(Q=img('X(-0.5)', N['B4']['P']))
N['B5'] = dict(N_=P_((1, 2), (4, 2), (4, 4)))
N['B5'].update(cw=img('R(0,0,90,cw)', N['B5']['N_']), half=img('R(0,0,180,cw)', N['B5']['N_']), d=ap('R(0,0,90,acw)', (-2, 5)))
N['B6'] = dict(A=P_((1, 1), (4, 1), (4, 3)))
N['B6'].update(B=img('T(-6,-6)', N['B6']['A']), C=img('X(-1)', N['B6']['A']), D=img('R(0,0,90,acw)', N['B6']['A']))
N['B7'] = dict(P=ap('R(0,0,180,cw)', (3, -4)), next=ap('R(0,0,90,acw)', (3, -4)))
# ---- Paper C
N['C1'] = dict(T=P_((1, 1), (3, 1), (3, 2)))
N['C1'].update(im=img('R(1,-1,90,cw)', N['C1']['T']), b=ap('R(-1,2,180,cw)', (2, 0)))
N['C2'] = dict(a=ap('R(2,1,90,cw)', (0, 4)), b=ap('Y(-1.5)', (3, 2)), c=ap('T(3,-5)', ap('Y(0)', (1, -2))))
N['C3'] = dict(A=P_((-3, 1), (-1, 1), (-1, 4)))
N['C3'].update(B=img('X(0.5)', N['C3']['A']), C=img('Y(-0.5)', N['C3']['A']))
N['C4'] = dict(P=P_((1, 1), (4, 1), (1, 3)))
N['C4'].update(Q=img('R(-2,-1,90,acw)', N['C4']['P']), mid=(Fr(-3 + 5, 2), Fr(4 + 0, 2)))
N['C5'] = dict(F=P_((1, -3), (2, -3), (1, -1)))
N['C5'].update(G=img('Y(-1)', N['C5']['F']))
N['C5'].update(H=img('Y(2)', N['C5']['G']), rev=chain(N['C5']['F'], 'Y(2)', 'Y(-1)'))
N['C6'] = dict(p=chain([(4, 3)], 'X(1)', 'Y(-2)')[0], mid=ap('X(1)', (4, 3)))
N['C7'] = dict(a=chain([(3, 1)], 'R(0,0,90,cw)', 'D')[0], a1=ap('R(0,0,90,cw)', (3, 1)))
# ---- Paper D
N['D1'] = dict(T=P_((1, 2), (3, 2), (3, 5)))
N['D1'].update(im=img('E', N['D1']['T']), k=-4)
N['D2'] = dict(T=P_((2, 1), (5, 1), (2, 3)))
N['D2'].update(im=img('R(0,1,90,cw)', N['D2']['T']))
N['D3'] = dict(single=(4 - 7, -1 + 3), inv=(3, -2), Z=ap('T(3,-2)', (0, 0)))
N['D4'] = dict(a=chain([(2, 5)], 'R(0,0,90,acw)', 'Y(0)')[0], a1=ap('R(0,0,90,acw)', (2, 5)),
               c=chain([(2, 5)], 'Y(0)', 'R(0,0,90,acw)')[0])
N['D5'] = dict(orig=ap('R(-1,2,90,cw)', (-1, 5)))
N['D6'] = dict()
N['D7'] = dict(a=ap('X(3)', (5, 1)), a_wrong=ap('Y(3)', (5, 1)),
               T=P_((1, 2), (4, 2), (1, 3)))
N['D7'].update(im=img('R(0,-1,90,cw)', N['D7']['T']), origin=ap('R(0,0,90,cw)', (1, 2)))

# =====================================================================================================
# 2. The grid flowable: squares drawn to scale, with shapes, mirror lines, centres and points.
# =====================================================================================================
class TGrid(Flowable):
    def __init__(self, g, sq=5.0, shapes=(), mirrors=(), centres=(), dots=(), blank_for=()):
        Flowable.__init__(self)
        self.x0, self.x1, self.y0, self.y1 = g
        self.sq = sq * mm
        self.gw, self.gh = (self.x1 - self.x0) * self.sq, (self.y1 - self.y0) * self.sq
        self.L, self.B = 9 * mm, 7 * mm
        self.width, self.height = self.gw + self.L + 8 * mm, self.gh + self.B + 6 * mm
        self.shapes = [dict(s) for s in shapes]
        self.mirrors, self.centres, self.dots = list(mirrors), list(centres), list(dots)
        self.blank_for = list(blank_for)       # images the student must draw here — used only by _verify

    def X(self, x): return self.L + float(x - self.x0) * self.sq
    def Y(self, y): return self.B + float(y - self.y0) * self.sq

    def draw(self):
        c = self.canv
        c.setLineWidth(0.35); c.setStrokeColor(GRIDC)
        for i in range(self.x1 - self.x0 + 1):
            x = self.X(self.x0 + i); c.line(x, self.B, x, self.B + self.gh)
        for j in range(self.y1 - self.y0 + 1):
            y = self.Y(self.y0 + j); c.line(self.L, y, self.L + self.gw, y)
        ax = self.X(0) if self.x0 <= 0 <= self.x1 else self.L
        ay = self.Y(0) if self.y0 <= 0 <= self.y1 else self.B
        c.setStrokeColor(INK); c.setLineWidth(0.9)
        c.line(self.L, ay, self.L + self.gw, ay); c.line(ax, self.B, ax, self.B + self.gh)
        c.setFont('Mono', 6.0); c.setFillColor(SOFT)
        for v in range(self.x0, self.x1 + 1):
            if v == 0: continue
            c.drawCentredString(self.X(v), ay - 7, f(v).replace('&minus;', '−'))
        for v in range(self.y0, self.y1 + 1):
            if v == 0: continue
            c.drawRightString(ax - 2, self.Y(v) - 2, f(v).replace('&minus;', '−'))
        c.drawRightString(ax - 2, ay - 7, '0')
        c.setFont('UI-Bold', 7.8); c.setFillColor(INK)
        c.drawString(self.L + self.gw + 2.5, ay - 2.5, 'x')
        c.drawString(ax + 3, self.B + self.gh + 2.5, 'y')
        for s in self.shapes:
            p = c.beginPath(); P = s['pts']
            p.moveTo(self.X(P[0][0]), self.Y(P[0][1]))
            for q in P[1:]: p.lineTo(self.X(q[0]), self.Y(q[1]))
            p.close()
            c.setFillColor(OBJF if s.get('style', 'obj') == 'obj' else IMGF)
            c.setStrokeColor(INK); c.setLineWidth(1.1)
            c.drawPath(p, stroke=1, fill=1)
        for m in self.mirrors:
            t = parse(m); c.setStrokeColor(MIRC); c.setLineWidth(1.2); c.setDash(4, 2.5)
            if t[0] == 'X':
                c.line(self.X(t[1]), self.B, self.X(t[1]), self.B + self.gh); lab, lx, ly = 'x = ' + f(t[1]), self.X(t[1]) + 2, self.B + self.gh - 8
            elif t[0] == 'Y':
                c.line(self.L, self.Y(t[1]), self.L + self.gw, self.Y(t[1])); lab, lx, ly = 'y = ' + f(t[1]), self.L + self.gw + 3, self.Y(t[1]) - 2.5
            elif t[0] == 'D':
                lo, hi = max(self.x0, self.y0), min(self.x1, self.y1)
                c.line(self.X(lo), self.Y(lo), self.X(hi), self.Y(hi)); lab, lx, ly = 'y = x', self.X(hi) + 3, self.Y(hi) - 6
            else:
                lo, hi = max(self.x0, -self.y1), min(self.x1, -self.y0)
                c.line(self.X(lo), self.Y(-lo), self.X(hi), self.Y(-hi)); lab, lx, ly = 'y = −x', self.X(hi) + 3, self.Y(-hi) + 1
            c.setDash()
            c.setFont('UI-Bold', 7.4); c.setFillColor(INK); c.drawString(lx, ly, lab.replace('&minus;', '−'))
        for (u, v) in self.centres:
            c.setFillColor(INK); c.circle(self.X(u), self.Y(v), 1.7, stroke=0, fill=1)
            c.setStrokeColor(INK); c.setLineWidth(0.8); c.circle(self.X(u), self.Y(v), 3.6, stroke=1, fill=0)
        for (u, v, lab) in self.dots:
            c.setFillColor(INK); c.circle(self.X(u), self.Y(v), 1.6, stroke=0, fill=1)
            c.setFont('UI-Bold', 8); c.drawString(self.X(u) + 2.5, self.Y(v) + 2.5, lab)
        for s in self.shapes:
            if not s.get('lab'): continue
            P = s['pts']; lp = s.get('lp') or (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
            c.setFont('UI-Bold', 9); c.setFillColor(INK)
            c.drawCentredString(self.X(lp[0]), self.Y(lp[1]) - 3, s['lab'])
            for i, v in enumerate(s.get('vl') or []):
                cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
                dx, dy = float(P[i][0] - cx), float(P[i][1] - cy); d = (dx * dx + dy * dy) ** 0.5 or 1
                c.setFont('UI-Bold', 7.4); c.drawCentredString(self.X(P[i][0]) + dx / d * 8, self.Y(P[i][1]) + dy / d * 8 - 2.5, v)

def shape(P, lab=None, style='obj', lp=None, vl=None):
    return dict(pts=P, lab=lab, style=style, lp=lp, vl=vl)

n = N
G = {
 'A1': TGrid((-6, 6, -6, 6), 4.6, dots=[(*n['A1']['A'], 'A'), (*n['A1']['B'], 'B'), (*n['A1']['C'], 'C')]),
 'A2': TGrid((-6, 6, -5, 5), 5.0, shapes=[shape(n['A2']['T'], 'T', lp=(-4.4, 1.9))], blank_for=[n['A2']['U']]),
 'A3': TGrid((-6, 6, -1, 6), 5.0, shapes=[shape(n['A3']['A'], 'A', lp=(4.4, 1.35))], mirrors=['X(1)', 'D'],
             blank_for=[n['A3']['B'], n['A3']['C']]),
 'A5': TGrid((-6, 6, -6, 6), 4.6, shapes=[shape(n['A5']['R'], 'R', lp=(2.9, 1.6))], blank_for=[n['A5']['S']]),
 'A6': TGrid((-6, 6, -6, 6), 4.8, shapes=[shape(n['A6']['A'], 'A', lp=(1.6, 1.8)), shape(n['A6']['B'], 'B', 'img', lp=(-2.4, -4.2)),
                                          shape(n['A6']['C'], 'C', 'img', lp=(-3.6, 1.8)), shape(n['A6']['D'], 'D', 'img', lp=(1.9, -1.6))]),
 'B1': TGrid((-6, 6, -4, 6), 4.8, shapes=[shape(n['B1']['F'], 'F', lp=(-3.6, 3)), shape(n['B1']['G'], 'G', 'img', lp=(3.4, -2))]),
 'B3': TGrid((-6, 6, -6, 6), 4.6, shapes=[shape(n['B3']['K'], 'K', lp=(4.1, 3.6))], mirrors=['Y(1)', 'E'],
             blank_for=[n['B3']['L'], n['B3']['M']]),
 'B4': TGrid((-5, 4, -1, 5), 5.0, shapes=[shape(n['B4']['P'], 'P', lp=(-2.6, 1.8)), shape(n['B4']['Q'], 'Q', 'img', lp=(1.6, 1.8))]),
 'B5': TGrid((-6, 6, -6, 6), 4.6, shapes=[shape(n['B5']['N_'], 'N', lp=(3.1, 2.6))], blank_for=[n['B5']['cw'], n['B5']['half']]),
 'B6': TGrid((-6, 6, -6, 6), 4.8, shapes=[shape(n['B6']['A'], 'A', lp=(3.0, 1.6)), shape(n['B6']['B'], 'B', 'img', lp=(-3.0, -4.4)),
                                          shape(n['B6']['C'], 'C', 'img', lp=(-5.0, 1.6)), shape(n['B6']['D'], 'D', 'img', lp=(-1.6, 3.0))]),
 'C1': TGrid((-4, 5, -5, 3), 5.0, shapes=[shape(n['C1']['T'], 'T', lp=(2.4, 1.35))], centres=[(1, -1)], blank_for=[n['C1']['im']]),
 'C3': TGrid((-4, 5, -6, 5), 5.0, shapes=[shape(n['C3']['A'], 'A', lp=(-1.6, 1.9)), shape(n['C3']['B'], 'B', 'img', lp=(2.6, 1.9)),
                                          shape(n['C3']['C'], 'C', 'img', lp=(-1.6, -2.9))]),
 'C4': TGrid((-7, 5, -3, 6), 5.0, shapes=[shape(n['C4']['P'], 'P', lp=(1.9, 1.6)), shape(n['C4']['Q'], 'Q', 'img')]),
 'C5': TGrid((-2, 5, -4, 8), 4.4, shapes=[shape(n['C5']['F'], 'F', lp=(1.35, -2.4))], mirrors=['Y(-1)', 'Y(2)'],
             blank_for=[n['C5']['G'], n['C5']['H']]),
}

def on_grid(g, P): return all(g.x0 <= x <= g.x1 and g.y0 <= y <= g.y1 for x, y in P)

def _inside(p, P):
    """Point strictly inside polygon P (ray casting; p is never on an edge because it is sampled off-grid)."""
    x, y = p; ins = False
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): ins = not ins
    return ins
def overlap(P, Q):
    xs = [Fr(i, 8) + Fr(1, 16) for i in range(-80, 80)]
    return any(_inside((x, y), P) and _inside((x, y), Q) for x in xs for y in xs)

# =====================================================================================================
# 3. Layout (same as paper_lib, plus figures and inline column vectors)
# =====================================================================================================
class Vec(Flowable):
    """A column vector, drawn: two numbers stacked inside tall brackets."""
    def __init__(self, a, b, size=10.2):
        Flowable.__init__(self)
        self.a, self.b, self.size = f(a).replace('&minus;', '−'), f(b).replace('&minus;', '−'), size
        w = max(stringWidth(self.a, 'Body', size), stringWidth(self.b, 'Body', size))
        self.width, self.height = w + 10, size * 2.25
    def draw(self):
        c, s, h = self.canv, self.size, self.height
        c.setFont('Body', s); c.setFillColor(INK)
        c.drawCentredString(self.width / 2, h - s * 0.98, self.a)
        c.drawCentredString(self.width / 2, s * 0.22, self.b)
        c.setStrokeColor(INK); c.setLineWidth(0.7)
        for x0, sgn in ((2.4, 1), (self.width - 2.4, -1)):
            p = c.beginPath(); p.moveTo(x0 + sgn * 2.2, h - 0.5); p.curveTo(x0 - sgn * 0.6, h * 0.7, x0 - sgn * 0.6, h * 0.3, x0 + sgn * 2.2, 0.5)
            c.drawPath(p, stroke=1, fill=0)

def _text_cell(text, width):
    """Paragraph text, or — if it holds [[v:a,b]] — a one-line row of text and drawn vectors."""
    text = text.replace(' = ', '&nbsp;=&nbsp;')            # never break an equation such as y = -2 across lines
    text = re.sub(r'\(([^(),]+), ([^(),]+)\)', r'(\1,&nbsp;\2)', text)   # ...or a coordinate pair
    if '[[v:' not in text:
        return Paragraph(text, S_Q)
    bits = re.split(r'\[\[v:([^,\]]+),([^\]]+)\]\]', text)
    cells, widths = [], []
    for i in range(0, len(bits), 3):
        seg = bits[i]
        if seg:
            plain = re.sub(r'<[^>]+>', '', seg).replace('&minus;', '−').replace('&nbsp;', ' ').replace('&rarr;', '→')
            plain = re.sub(r'&\w+;', 'x', plain)
            w = stringWidth(plain, 'Body', 10.6) + 3
            seg = re.sub(r'\(([^(),]+), ([^(),]+)\)', r'(\1,&nbsp;\2)', seg)
            cells.append(Paragraph(seg, S_Q)); widths.append(w)
        if i + 2 < len(bits):
            v = Vec(Fr(bits[i + 1]), Fr(bits[i + 2])); cells.append(v); widths.append(v.width + 2)
    # everything up to the last vector must sit on one line; text after it may wrap inside its own column,
    # but only if that column is at least 40% of the line (otherwise it would be a narrow ragged strip)
    tail = isinstance(cells[-1], Paragraph)
    fixed = sum(widths[:-1]) if tail else sum(widths)
    assert fixed <= width, 'vector line too long to set: ' + text
    if tail and sum(widths) > width:
        assert width - fixed >= 0.4 * width, 'text after the vector would be squeezed: ' + text
    widths[-1] = width - sum(widths[:-1])
    t = Table([cells], colWidths=widths, hAlign='LEFT')
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                           ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 0),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
    return t

def _qrow2(num, text, marks, indent=0, numw=24):
    mkw = 24
    cells = [Paragraph(num, S_NUM) if num else '', _text_cell(text, AVAIL - numw - mkw - indent),
             Paragraph('[%d]' % marks if marks else '', S_MARKS)]
    t = Table([cells], colWidths=[numw, AVAIL - numw - mkw - indent, mkw])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE' if '[[v:' in text else 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                           ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (0, 0), 5),
                           ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    if indent:
        outer = Table([[t]], colWidths=[AVAIL])
        outer.setStyle(TableStyle([('LEFTPADDING', (0, 0), (-1, -1), indent), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                                   ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
        return outer
    return t

def _ind(fl, indent):
    if not indent: return fl
    t = Table([[fl]], colWidths=[AVAIL], hAlign='LEFT')
    t.setStyle(TableStyle([('LEFTPADDING', (0, 0), (-1, -1), indent), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                           ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
    return t

def _extras(o, indent=0):
    out = []
    if o.get('fig') is not None:
        out += [Spacer(1, 4), _ind(o['fig'], indent + 14), Spacer(1, 3)]
    if o.get('grid'):
        out += [Spacer(1, 4), _ind(_grid(o['grid'], o.get('grid_widths')), indent), Spacer(1, 3)]
    if o.get('space'):
        out.append(Ruled(o['space'], width=AVAIL, indent=indent))
    return out

def _doc(path, title, story, footer):
    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=MARGIN_L, rightMargin=MARGIN_R,
                          topMargin=MARGIN_T, bottomMargin=MARGIN_B, title=title, author='Base Camp')
    frame = Frame(MARGIN_L, MARGIN_B, AVAIL, A4[1] - MARGIN_T - MARGIN_B, id='f',
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id='p', frames=[frame])])
    class C(NumberedCanvas):
        def __init__(self, *a, **k):
            k['footer'] = footer
            NumberedCanvas.__init__(self, *a, **k)
    doc.build(story, canvasmaker=C)

def build_paper2(spec, path):
    story = _header(spec)
    for i, q in enumerate(spec['questions'], 1):
        head = []
        if q.get('section'):
            head.append(Paragraph(q['section'].upper(), S_SEC))
        head.append(_qrow2('%d.' % i, q['text'], q.get('marks', 0) if not q.get('parts') else 0))
        head += _extras(q)
        if q.get('tip') and not q.get('parts'):
            head += [Spacer(1, 2), Paragraph(q['tip'], S_NOTE)]
        blocks = []
        for p in q.get('parts', []):
            sub = [Spacer(1, 3), _qrow2(p['label'], p['text'], p.get('marks', 0), indent=16, numw=26)]
            sub += _extras(p, indent=16)
            blocks.append(sub)
        if blocks:
            head += blocks[0]; blocks = blocks[1:]
        story.append(KeepTogether(head))
        for blk in blocks:
            story.append(KeepTogether(blk))
        if q.get('tip') and q.get('parts'):
            story += [Spacer(1, 2), Paragraph(q['tip'], S_NOTE)]
        story.append(Spacer(1, 10))
    story += [Spacer(1, 4), Rule(thickness=0.6, colour=LINE), Spacer(1, 4), Paragraph(spec['endnote'], S_NOTE)]
    _doc(path, spec['title'], story, spec['footer'])
    return path

def build_scheme2(schemes, path, header):
    story = [Paragraph(header['eyebrow'].upper(), S_EYEBROW), Paragraph(header['title'], S_TITLE),
             Paragraph(header['meta'].upper(), S_META), Spacer(1, 5), Rule(), Spacer(1, 8),
             Paragraph(header['intro'], S_NOTE), Spacer(1, 12)]
    for si, sc in enumerate(schemes):
        if si: story.append(Spacer(1, 6))
        head = Table([[Paragraph('<font name="UI-Bold" size="12">%s</font>' % sc['title'], S_ANS),
                       Paragraph('<font name="Mono" size="8" color="#5A5A66">%s</font>' % sc['meta'].upper(), S_MARKS)]],
                     colWidths=[AVAIL * 0.62, AVAIL * 0.38])
        head.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), PAPERBG), ('BOX', (0, 0), (-1, -1), 0.6, LINE),
                                  ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 9),
                                  ('RIGHTPADDING', (0, 0), (-1, -1), 9), ('TOPPADDING', (0, 0), (-1, -1), 6),
                                  ('BOTTOMPADDING', (0, 0), (-1, -1), 6)]))
        pending = [head, Spacer(1, 7)]                # kept with the first answer so a heading never ends a page
        for q in sc['questions']:
            row = Table([[Paragraph(q['n'], S_ANSN), Paragraph('<br/>'.join(q['lines']), S_ANS),
                          Paragraph('[%d]' % q['marks'], S_MARKS)]], colWidths=[32, AVAIL - 32 - 26, 26])
            row.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                                     ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 0),
                                     ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
            block = [row]
            if q.get('note'):
                block.append(Table([[Paragraph(q['note'], S_NOTE)]], colWidths=[AVAIL - 32],
                                   style=TableStyle([('LEFTPADDING', (0, 0), (-1, -1), 32), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                                                     ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)])))
            block.append(Spacer(1, 8))
            story.append(KeepTogether(pending + block)); pending = []
    _doc(path, header['title'], story, header['footer'])
    return path

# =====================================================================================================
# 4. The papers
# =====================================================================================================
INSTR_MED = [
    'Answer <b>every</b> question in the space provided. Show your working — method marks are given even when the final answer is wrong.',
    'No calculator. You need a sharp pencil, a <b>ruler</b> and, if you have it, a small square of <b>tracing paper</b>.',
    'A column vector gives the move <b>across</b> (top number, right is positive) and then <b>up</b> (bottom number, up is positive).',
    'To <b>describe fully</b>: a translation needs its <b>vector</b>; a reflection needs the <b>equation of the mirror line</b>; '
    'a rotation needs the <b>angle</b>, the <b>direction</b> and the <b>centre</b>.',
    'When you draw an image on a grid, label it with the letter the question gives.',
    'The mark for each question is shown in square brackets on the right.',
]
INSTR_HARD = [
    'Answer <b>every</b> question in the space provided. Show your working — method marks are given even when the final answer is wrong.',
    'No calculator. You need a sharp pencil, a <b>ruler</b> and a small square of <b>tracing paper</b>.',
    'Nothing is printed on this paper about what a full description needs. You are expected to know.',
    'Several questions ask you to work backwards or to combine two moves — apply the ideas you already have.',
    '&ldquo;Single transformation&rdquo; means one move. Naming two moves scores nothing.',
    'The mark for each question is shown in square brackets on the right.',
    'If a question stops you, leave it and come back — do not spend more than five minutes stuck.',
]
END = 'End of paper. Check that every rotation has a centre, an angle and a direction, every mirror line is an equation, and every vector is a column.'
def P(label, text, marks, space=None, **kw):
    d = {'label': label, 'text': text, 'marks': marks}
    if space: d['space'] = space
    d.update(kw); return d

A = {
 'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper A', 'meta': 'Medium · Non-calculator · 40 minutes · 30 marks',
 'marks': 30, 'instructions': INSTR_MED, 'footer': 'Paper A · Medium · ' + TOPIC, 'endnote': END,
 'questions': [
  {'section': 'Section 1 — coordinates and translation',
   'text': 'The points A, B and C are plotted on the grid.', 'marks': 4, 'fig': G['A1'],
   'parts': [P('(a)', 'Write down the coordinates of A.', 1, 10), P('(b)', 'Write down the coordinates of B.', 1, 10),
             P('(c)', 'Write down the coordinates of C.', 1, 10),
             P('(d)', 'Work out the coordinates of the point exactly halfway between A and B.', 1, 16)]},
  {'text': 'Triangle T is drawn on the grid.', 'marks': 5, 'fig': G['A2'],
   'parts': [P('(a)', 'On the grid, translate triangle T by the vector ' + vec(6, -4) + '. Label the image U.', 2),
             P('(b)', 'Write down the coordinates of the three corners of U.', 1, 12),
             P('(c)', 'Write down the column vector that maps U back onto T.', 1, 16),
             P('(d)', 'Write down the image of the point (2, 3) after a translation by ' + vec(-4, 1) + '.', 1, 12)]},
  {'section': 'Section 2 — reflection',
   'text': 'Shape A is drawn on the grid, with the lines x = 1 and y = x.', 'marks': 4, 'fig': G['A3'],
   'parts': [P('(a)', 'Reflect shape A in the line x = 1. Label the image B.', 2),
             P('(b)', 'Reflect shape A in the line y = x. Label the image C.', 2)]},
  {'text': 'Answer these without drawing.', 'marks': 4,
   'parts': [P('(a)', 'Reflect the point (6, &minus;2) in the line y = x.', 1, 10),
             P('(b)', 'Reflect the point (&minus;3, 4) in the line x = 2.', 1, 14),
             P('(c)', 'The point (k, 5) is reflected in the line x = 2 and lands on (&minus;1, 5). Find k.', 1, 14),
             P('(d)', 'Which of these points lies on the line y = x? &nbsp; (4, &minus;4) &nbsp; (&minus;3, &minus;3) &nbsp; (0, 3)', 1, 10)]},
  {'section': 'Section 3 — rotation and describing fully',
   'text': 'Triangle R is drawn on the grid.', 'marks': 6, 'fig': G['A5'],
   'parts': [P('(a)', 'Rotate triangle R through 90&deg; anticlockwise about the origin. Label the image S.', 2),
             P('(b)', 'Write down the coordinates of the three corners of S.', 1, 12),
             P('(c)', 'Without drawing, write down the corners of the image of R after a rotation of 180&deg; about the origin.', 1, 14),
             P('(d)', 'Which point on the grid never moves in any rotation about the origin?', 1, 10),
             P('(e)', 'The point (3, 2) is rotated 90&deg; clockwise about the origin. Write down its image.', 1, 12)]},
  {'text': 'Triangle A and three of its images, B, C and D, are drawn on the grid.', 'marks': 7, 'fig': G['A6'],
   'parts': [P('(a)', 'Describe fully the single transformation that maps A onto B.', 2, 16),
             P('(b)', 'Describe fully the single transformation that maps A onto C.', 2, 16),
             P('(c)', 'Describe fully the single transformation that maps A onto D.', 3, 20)]},
 ]}

B = {
 'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper B', 'meta': 'Medium · Non-calculator · 40 minutes · 30 marks',
 'marks': 30, 'instructions': INSTR_MED, 'footer': 'Paper B · Medium · ' + TOPIC, 'endnote': END,
 'questions': [
  {'section': 'Section 1 — translation',
   'text': 'Shape F has been translated to shape G.', 'marks': 4, 'fig': G['B1'],
   'parts': [P('(a)', 'Write down the column vector that maps F onto G.', 1, 16),
             P('(b)', 'Write down the column vector that maps G onto F.', 1, 16),
             P('(c)', 'The point (&minus;3, 5) is translated by ' + vec(4, -7) + '. Write down its image.', 1, 12),
             P('(d)', 'A translation maps (2, &minus;1) onto (&minus;3, 3). Where does the same translation map the origin?', 1, 16)]},
  {'text': 'A point P is translated by ' + vec(3, -1) + ' and then by ' + vec(-5, 4) + '.', 'marks': 3,
   'parts': [P('(a)', 'Write down the single column vector that does both moves.', 1, 16),
             P('(b)', 'After both moves P is at (1, 1). Find the coordinates of P.', 2, 20)]},
  {'section': 'Section 2 — reflection',
   'text': 'Shape K is drawn on the grid, with the lines y = 1 and y = &minus;x.', 'marks': 4, 'fig': G['B3'],
   'parts': [P('(a)', 'Reflect shape K in the line y = 1. Label the image L.', 2),
             P('(b)', 'Reflect shape K in the line y = &minus;x. Label the image M.', 2)]},
  {'text': 'Finding mirror lines.', 'marks': 4,
   'parts': [P('(a)', 'A(&minus;3, 4) is reflected onto A&prime;(5, 4). Write down the equation of the mirror line.', 1, 12),
             P('(b)', 'B(2, 5) is reflected onto B&prime;(2, &minus;1). Write down the equation of the mirror line.', 1, 12),
             P('(c)', 'Describe fully the single transformation that maps shape P onto shape Q.', 2, 16, fig=G['B4'])]},
  {'section': 'Section 3 — rotation and describing fully',
   'text': 'Triangle N is drawn on the grid.', 'marks': 6, 'fig': G['B5'],
   'parts': [P('(a)', 'Rotate triangle N through 90&deg; clockwise about the origin. Label the image V.', 2),
             P('(b)', 'Rotate triangle N through 180&deg; about the origin. Label the image W.', 2),
             P('(c)', 'Describe fully the single transformation that maps V onto W.', 1, 14),
             P('(d)', 'The point (&minus;2, 5) is rotated 90&deg; anticlockwise about the origin. Write down its image.', 1, 12)]},
  {'text': 'Triangle A and three of its images, B, C and D, are drawn on the grid.', 'marks': 7, 'fig': G['B6'],
   'parts': [P('(a)', 'Describe fully the single transformation that maps A onto B.', 2, 16),
             P('(b)', 'Describe fully the single transformation that maps A onto C.', 2, 16),
             P('(c)', 'Describe fully the single transformation that maps A onto D.', 3, 20)]},
  {'text': 'A point P is rotated through 180&deg; about the origin and lands on P&prime;(3, &minus;4).', 'marks': 2,
   'parts': [P('(a)', 'Write down the coordinates of P.', 1, 10),
             P('(b)', 'P&prime; is then rotated 90&deg; anticlockwise about the origin. Where does it land?', 1, 12)]},
 ]}

C = {
 'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper C', 'meta': 'Hard · Non-calculator · 50 minutes · 30 marks',
 'marks': 30, 'instructions': INSTR_HARD, 'footer': 'Paper C · Hard · ' + TOPIC, 'endnote': END,
 'questions': [
  {'section': 'Section 1 — turning about other centres, and working backwards',
   'text': 'Triangle T and the point (1, &minus;1) are marked on the grid.', 'marks': 4, 'fig': G['C1'],
   'parts': [P('(a)', 'Rotate T through 90&deg; clockwise about (1, &minus;1). Label the image U.', 2),
             P('(b)', 'Write down the coordinates of the three corners of U.', 1, 12),
             P('(c)', 'Without drawing, find the image of (2, 0) after a rotation of 180&deg; about (&minus;1, 2).', 1, 16)]},
  {'text': 'Each of these is the image. Find the point it came from.', 'marks': 4,
   'parts': [P('(a)', 'After a rotation of 90&deg; anticlockwise about (2, 1), the point P lands on (0, 4). Find P.', 2, 24),
             P('(b)', 'After a reflection in the line y = &minus;1.5, the point Q lands on (3, 2). Find Q.', 1, 14),
             P('(c)', 'R is translated by ' + vec(-3, 5) + ' and the result is reflected in the x-axis. It lands on (1, &minus;2). Find R.', 1, 20)]},
  {'section': 'Section 2 — mirror lines and centres you have to find',
   'text': 'Triangle A and two of its images, B and C, are drawn on the grid.', 'marks': 4, 'fig': G['C3'],
   'parts': [P('(a)', 'Describe fully the single transformation that maps A onto B.', 2, 16),
             P('(b)', 'Describe fully the single transformation that maps A onto C.', 2, 16)]},
  {'text': 'Triangle P has been rotated onto triangle Q.', 'marks': 5, 'fig': G['C4'],
   'parts': [P('(a)', 'Describe fully the single transformation that maps P onto Q. Use tracing paper, and show how you checked your centre.', 3, 28),
             P('(b)', 'A rotation of 180&deg; maps (&minus;3, 4) onto (5, 0). Find its centre.', 1, 14),
             P('(c)', 'Explain why the centre of a 180&deg; rotation is always the midpoint of a point and its image.', 1, 18)]},
  {'section': 'Section 3 — two moves as one',
   'text': 'Flag F is drawn on the grid, with the lines y = &minus;1 and y = 2.', 'marks': 5, 'fig': G['C5'],
   'parts': [P('(a)', 'Reflect F in the line y = &minus;1. Label the image G. Then reflect G in the line y = 2. Label the result H.', 2),
             P('(b)', 'Describe fully the single transformation that maps F onto H.', 2, 16),
             P('(c)', 'If F is reflected in y = 2 first and then in y = &minus;1, what single transformation is the result?', 1, 14)]},
  {'text': 'A shape is reflected in the line x = 1, and the image is then reflected in the line y = &minus;2.', 'marks': 4,
   'parts': [P('(a)', 'Find the final image of the point (4, 3).', 1, 14),
             P('(b)', 'Describe fully the single transformation that has the same effect.', 2, 16),
             P('(c)', 'Show that your answer to (b) sends (4, 3) to the same place as in (a).', 1, 16)]},
  {'text': 'A shape is rotated 90&deg; clockwise about the origin, and the image is then reflected in the line y = x.', 'marks': 4,
   'parts': [P('(a)', 'Find the final image of the point (3, 1).', 1, 14),
             P('(b)', 'Describe fully the single transformation that has the same effect. Test it on a second point.', 2, 20),
             P('(c)', 'Does the order of the two moves matter? Show how you decide.', 1, 18)]},
 ]}

D = {
 'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper D', 'meta': 'Hard · Non-calculator · 50 minutes · 30 marks',
 'marks': 30, 'instructions': INSTR_HARD, 'footer': 'Paper D · Hard · ' + TOPIC, 'endnote': END,
 'questions': [
  {'section': 'Section 1 — from coordinates alone (no grid)',
   'text': 'Triangle ABC has A(1, 2), B(3, 2), C(3, 5). A single transformation maps it onto A&prime;(&minus;2, &minus;1), B&prime;(&minus;2, &minus;3), C&prime;(&minus;5, &minus;3).', 'marks': 4,
   'parts': [P('(a)', 'Describe fully the single transformation.', 2, 16),
             P('(b)', 'Write down the coordinates of two points that do not move under this reflection.', 1, 12),
             P('(c)', 'The point (k, 4) does not move under this reflection. Find k.', 1, 12)]},
  {'text': 'Triangle PQR has P(2, 1), Q(5, 1), R(2, 3). A rotation maps it onto P&prime;(0, &minus;1), Q&prime;(0, &minus;4), R&prime;(2, &minus;1).', 'marks': 5,
   'parts': [P('(a)', 'Write down the angle and the direction of the rotation. Give a reason.', 1, 16),
             P('(b)', 'Find the centre of the rotation. Show that it works for two corners.', 2, 30),
             P('(c)', 'Describe fully the rotation that maps P&prime;Q&prime;R&prime; back onto PQR.', 1, 12),
             P('(d)', 'Which point of the plane is invariant under this rotation?', 1, 10)]},
  {'section': 'Section 2 — combining and undoing',
   'text': 'Translation S is ' + vec(4, -1) + ' and translation T is ' + vec(-7, 3) + '.', 'marks': 4,
   'parts': [P('(a)', 'Write down the single vector for S followed by T.', 1, 14),
             P('(b)', 'Write down the vector that undoes S followed by T.', 1, 14),
             P('(c)', 'A point Z is moved by S and then by T, and ends at the origin. Find Z.', 1, 12),
             P('(d)', 'Does it matter whether S or T is done first? Explain.', 1, 14)]},
  {'text': 'A shape is rotated 90&deg; anticlockwise about the origin, and the image is reflected in the x-axis.', 'marks': 5,
   'parts': [P('(a)', 'Find the final image of the point (2, 5).', 1, 14),
             P('(b)', 'Describe fully the single transformation that has the same effect.', 2, 18),
             P('(c)', 'Now do the two moves the other way round: reflect in the x-axis first. Describe fully the single transformation.', 2, 22)]},
  {'text': 'A shape is rotated through 270&deg; clockwise about (&minus;1, 2).', 'marks': 4,
   'parts': [P('(a)', 'Describe, in two different ways, the single rotation that undoes this.', 2, 18),
             P('(b)', 'After the 270&deg; rotation, a point lands on (&minus;1, 5). Find the point it started from.', 2, 22)]},
  {'section': 'Section 3 — invariant points and other people’s errors',
   'text': 'The point (2, 2) is transformed by each of the four moves in the table.', 'marks': 3,
   'grid': [['Move', 'What it does'], ['P', 'reflection in the line y = x'], ['Q', 'rotation 90&deg; clockwise about (2, 2)'],
            ['R', 'translation 1 square to the right'], ['S', 'reflection in the line x = 2']],
   'grid_widths': [22 * mm, 100 * mm],
   'parts': [P('(a)', 'Under which of P, Q, R and S is (2, 2) invariant?', 2, 12),
             P('(b)', 'Explain why a translation has no invariant points, unless its vector is ' + vec(0, 0) + '.', 1, 16)]},
  {'text': 'Two students have made mistakes. For each one, say what is wrong and give the correct answer.', 'marks': 5,
   'parts': [P('(a)', '<b>Meera</b> writes: <i>&ldquo;Reflecting (5, 1) in the line x = 3 gives (5, 5).&rdquo;</i>', 2, 20),
             P('(b)', '<b>Rohan</b> is asked to describe fully the transformation that maps the triangle (1, 2), (4, 2), (1, 3) onto '
                      '(3, &minus;2), (3, &minus;5), (4, &minus;2). He writes: <i>&ldquo;Rotation 90&deg; clockwise.&rdquo;</i>', 2, 24),
             P('(c)', 'Rohan&rsquo;s friend says the centre is the origin. Use one corner to show that she is wrong.', 1, 16)]},
 ]}
SPECS = [('a', A), ('b', B), ('c', C), ('d', D)]

# =====================================================================================================
# 5. Mark schemes. Every coordinate is formatted from N.
# =====================================================================================================
def T(k): return '<b>[%d]</b>' % k
def b(x): return '<b>%s</b>' % x

SA = [
 {'n': '1', 'marks': 4, 'lines': ['(a) ' + b(pt(n['A1']['A'])) + ' ' + T(1), '(b) ' + b(pt(n['A1']['B'])) + ' ' + T(1),
                                  '(c) ' + b(pt(n['A1']['C'])) + ' ' + T(1), '(d) ((&minus;4 + 2) &divide; 2, (3 + (&minus;5)) &divide; 2) = ' + b(pt(n['A1']['mid'])) + ' ' + T(1)],
  'note': 'Coordinates written (y, x) — (3, &minus;4) for A — is the error to look for, and it usually appears on every point at once. Mark (a) to (c) strictly; the habit is the point.'},
 {'n': '2', 'marks': 5, 'lines': ['(a) U drawn at ' + pts(n['A2']['U']) + ': correct ' + T(2) + '; correct shape moved 6 right <i>or</i> 4 down only [1]',
                                  '(b) ' + b(pts(n['A2']['U'])) + ' ' + T(1),
                                  '(c) column vector ' + b(svec(*n['A2']['back'])) + ' ' + T(1),
                                  '(d) ' + b(pt(n['A2']['d'])) + ' ' + T(1)],
  'note': 'In (a), a triangle 4 right and 6 down means the vector was read bottom-first. In (c), (6 / &minus;4) again scores 0: it describes T to U, not U to T.'},
 {'n': '3', 'marks': 4, 'lines': ['(a) B at ' + b(pts(n['A3']['B'])) + ' ' + T(2) + '; reflected in a vertical line other than x = 1 [1]',
                                  '(b) C at ' + b(pts(n['A3']['C'])) + ' ' + T(2) + '; correct shape and orientation, one corner wrong [1]'],
  'note': 'In (a) the classic error is a horizontal mirror (reflecting in y = 1). In (b), C drawn as a 90&deg; turn of A instead of a flip is the error — C should be tall and thin, with its right angle at (1, 5).'},
 {'n': '4', 'marks': 4, 'lines': ['(a) ' + b(pt(n['A4']['a'])) + ' ' + T(1), '(b) ' + b(pt(n['A4']['b'])) + ' ' + T(1),
                                  '(c) k = 2 &times; 2 &minus; (&minus;1) = ' + b(f(n['A4']['c'])) + ' ' + T(1), '(d) ' + b('(&minus;3, &minus;3)') + ' ' + T(1)],
  'note': '(b) answered (&minus;3, 0) means the student reflected in y = 2. (d) answered (4, &minus;4) confuses y = x with y = &minus;x.'},
 {'n': '5', 'marks': 6, 'lines': ['(a) S at ' + pts(n['A5']['S']) + ' ' + T(2) + '; rotated 90&deg; clockwise instead, or about a wrong centre [1]',
                                  '(b) ' + b(pts(n['A5']['S'])) + ' ' + T(1), '(c) ' + b(pts(n['A5']['half'])) + ' ' + T(1),
                                  '(d) ' + b('the origin, (0, 0)') + ' ' + T(1), '(e) ' + b(pt(n['A5']['e'])) + ' ' + T(1)],
  'note': 'Clockwise and anticlockwise swapped is the most common error in (a): the image lands in the bottom-right quadrant instead of the top-left. (e) answered (&minus;2, 3) is the same swap.'},
 {'n': '6', 'marks': 7, 'lines': ['(a) ' + b('translation') + ' ' + T(1) + ' by ' + b(svec(-4, -6)) + ' ' + T(1),
                                  '(b) ' + b('reflection') + ' ' + T(1) + ' in ' + b('x = &minus;1') + ' ' + T(1),
                                  '(c) ' + b('rotation') + ' ' + T(1) + ', ' + b('90&deg; clockwise') + ' ' + T(1) + ', about ' + b('(0, 0)') + ' ' + T(1)],
  'note': 'Any answer naming two transformations scores 0 for that part. &ldquo;Rotation 90&deg; clockwise&rdquo; with no centre scores 2 out of 3; &ldquo;turned right&rdquo; scores only the first mark. In (b), &ldquo;reflection in the y-axis&rdquo; is the commonest wrong line.'},
]

SB = [
 {'n': '1', 'marks': 4, 'lines': ['(a) ' + b(svec(7, -5)) + ' ' + T(1), '(b) ' + b(svec(-7, 5)) + ' ' + T(1),
                                  '(c) ' + b(pt(n['B1']['c'])) + ' ' + T(1), '(d) vector (&minus;5 / 4), so ' + b(pt(n['B1']['d'])) + ' ' + T(1)],
  'note': '(a) and (b) the wrong way round is the error to look for — object minus image. (d) tests whether they know a translation moves every point by the same vector.'},
 {'n': '2', 'marks': 3, 'lines': ['(a) ' + b(svec(*n['B2']['single'])) + ' ' + T(1),
                                  '(b) undo with (2 / &minus;3) ' + T(1) + ': P = ' + b(pt(n['B2']['P'])) + ' ' + T(1)],
  'note': '(b) answered (&minus;1, 4) adds the vector instead of subtracting it — the student found the image of (1, 1), not the object.'},
 {'n': '3', 'marks': 4, 'lines': ['(a) L at ' + b(pts(n['B3']['L'])) + ' ' + T(2) + '; reflected in the x-axis instead, or one corner wrong [1]',
                                  '(b) M at ' + b(pts(n['B3']['M'])) + ' ' + T(2) + '; reflected in y = x instead, or one corner wrong [1]'],
  'note': 'Reflecting in y = &minus;x is swap-and-change-both-signs. Students who only swap reflect in y = x, which on this grid puts M overlapping K &mdash; a strong hint they should have noticed.'},
 {'n': '4', 'marks': 4, 'lines': ['(a) ' + b('x = ' + f(n['B4']['a'])) + ' ' + T(1), '(b) ' + b('y = ' + f(n['B4']['b'])) + ' ' + T(1),
                                  '(c) ' + b('reflection') + ' ' + T(1) + ' in ' + b('x = &minus;0.5') + ' ' + T(1)],
  'note': '(c) is the half-square line. x = 0 or x = &minus;1 from rounding scores 0 for the second mark. Accept x = &minus;&frac12;.'},
 {'n': '5', 'marks': 6, 'lines': ['(a) V at ' + b(pts(n['B5']['cw'])) + ' ' + T(2) + '; anticlockwise instead [1]',
                                  '(b) W at ' + b(pts(n['B5']['half'])) + ' ' + T(2) + '; one corner wrong [1]',
                                  '(c) ' + b('rotation 90&deg; clockwise about (0, 0)') + ' — all three facts ' + T(1),
                                  '(d) ' + b(pt(n['B5']['d'])) + ' ' + T(1)],
  'note': '(c) is the link: a quarter turn followed by another quarter turn is a half turn, so V to W is one more quarter turn. &ldquo;Rotation 90&deg;&rdquo; alone scores 0 here.'},
 {'n': '6', 'marks': 7, 'lines': ['(a) ' + b('translation') + ' ' + T(1) + ' by ' + b(svec(-6, -6)) + ' ' + T(1),
                                  '(b) ' + b('reflection') + ' ' + T(1) + ' in ' + b('x = &minus;1') + ' ' + T(1),
                                  '(c) ' + b('rotation') + ' ' + T(1) + ', ' + b('90&deg; anticlockwise') + ' ' + T(1) + ', about ' + b('(0, 0)') + ' ' + T(1)],
  'note': 'D sits in the top-left quadrant, so clockwise is impossible — a student who writes it has not checked the picture. Two transformations named for one part scores 0.'},
 {'n': '7', 'marks': 2, 'lines': ['(a) ' + b(pt(n['B7']['P'])) + ' ' + T(1), '(b) ' + b(pt(n['B7']['next'])) + ' ' + T(1)],
  'note': '(b) answered (&minus;4, &minus;3) is the clockwise rule. Test any rule on (1, 0): anticlockwise sends it to (0, 1).'},
]

SC = [
 {'n': '1', 'marks': 4, 'lines': ['(a) U at ' + pts(n['C1']['im']) + ' ' + T(2) + '; right angle and direction but wrong centre, e.g. about (0, 0) [1]',
                                  '(b) ' + b(pts(n['C1']['im'])) + ' ' + T(1),
                                  '(c) ' + b(pt(n['C1']['b'])) + ' ' + T(1)],
  'note': 'Rotating about the origin instead of (1, &minus;1) gives (1, &minus;1), (1, &minus;3), (2, &minus;3) — the correct shape in the wrong place. In (c), the centre is the midpoint: 2(&minus;1) &minus; 2 = &minus;4 and 2(2) &minus; 0 = 4.'},
 {'n': '2', 'marks': 4, 'lines': ['(a) undo with 90&deg; clockwise about (2, 1) ' + T(1) + ': P = ' + b(pt(n['C2']['a'])) + ' ' + T(1),
                                  '(b) ' + b(pt(n['C2']['b'])) + ' ' + T(1),
                                  '(c) undo the reflection, then the translation: ' + b(pt(n['C2']['c'])) + ' ' + T(1)],
  'note': 'The error in (a) is rotating (0, 4) anticlockwise again, giving (&minus;1, &minus;1). In (c), undoing in the wrong order gives a different point; the last move done is the first undone.'},
 {'n': '3', 'marks': 4, 'lines': ['(a) ' + b('reflection') + ' ' + T(1) + ' in ' + b('x = 0.5') + ' ' + T(1),
                                  '(b) ' + b('reflection') + ' ' + T(1) + ' in ' + b('y = &minus;0.5') + ' ' + T(1)],
  'note': 'Both mirrors are between grid lines. Answers of x = 0 or x = 1 lose the second mark: find the midpoint of a corner and its image, e.g. (&minus;1, 1) and (2, 1). Accept x = &frac12;.'},
 {'n': '4', 'marks': 5, 'lines': ['(a) ' + b('rotation') + ' ' + T(1) + ', ' + b('90&deg; anticlockwise') + ' ' + T(1) + ', about ' + b('(&minus;2, &minus;1)') + ' ' + T(1),
                                  '(b) midpoint ' + b(pt(n['C4']['mid'])) + ' ' + T(1),
                                  '(c) a half turn sends each point to the opposite side of the centre at the ' + b('same distance') + ', so the centre is halfway between them ' + T(1)],
  'note': 'Check (a) with the arrow test: from (&minus;2, &minus;1) to (1, 1) is (3 / 2); turned anticlockwise it is (&minus;2 / 3), which lands on (&minus;4, 2) = the image of (1, 1). A centre given as a guess with no check is still worth the mark if correct.'},
 {'n': '5', 'marks': 5, 'lines': ['(a) G at ' + pts(n['C5']['G']) + ', H at ' + pts(n['C5']['H']) + ': both ' + T(2) + '; G only [1]',
                                  '(b) ' + b('translation') + ' ' + T(1) + ' by ' + b(svec(0, 6)) + ' ' + T(1),
                                  '(c) ' + b('translation by ' + svec(0, -6)) + ' ' + T(1)],
  'note': 'Two parallel mirrors 3 apart give a translation of 6 — twice the gap, from the first mirror towards the second. (0 / 3) is the commonest wrong answer. (c) checks they understand the order sets the direction.'},
 {'n': '6', 'marks': 4, 'lines': ['(a) (4, 3) &rarr; ' + pt(n['C6']['mid']) + ' &rarr; ' + b(pt(n['C6']['p'])) + ' ' + T(1),
                                  '(b) ' + b('rotation 180&deg;') + ' ' + T(1) + ' about ' + b('(1, &minus;2)') + ' ' + T(1),
                                  '(c) half turn about (1, &minus;2): (2 &minus; 4, &minus;4 &minus; 3) = ' + pt(n['C6']['p']) + ' ' + T(1)],
  'note': 'Perpendicular mirrors give a half turn about the point where they cross. A student who says &ldquo;reflection&rdquo; has not noticed that two flips cancel each other&rsquo;s reversal.'},
 {'n': '7', 'marks': 4, 'lines': ['(a) (3, 1) &rarr; ' + pt(n['C7']['a1']) + ' &rarr; ' + b(pt(n['C7']['a'])) + ' ' + T(1),
                                  '(b) ' + b('reflection') + ' ' + T(1) + ' in ' + b('the y-axis (x = 0)') + ', with a second point checked ' + T(1),
                                  '(c) ' + b('Yes') + ': the other order sends (3, 1) to (1, &minus;3), a reflection in the x-axis ' + T(1)],
  'note': '(x, y) &rarr; (y, &minus;x) &rarr; (&minus;x, y). Students who answer &ldquo;rotation&rdquo; have assumed a turn plus a flip is a turn; it is always a flip.'},
]

SD = [
 {'n': '1', 'marks': 4, 'lines': ['(a) ' + b('reflection') + ' ' + T(1) + ' in ' + b('y = &minus;x') + ' ' + T(1),
                                  '(b) any two points on y = &minus;x, e.g. ' + b('(0, 0) and (2, &minus;2)') + ' ' + T(1),
                                  '(c) ' + b('k = %s' % f(n['D1']['k'])) + ' ' + T(1)],
  'note': 'Each corner (x, y) went to (&minus;y, &minus;x): the swap-and-negate rule. &ldquo;Rotation 180&deg;&rdquo; is the error — that would send A to (&minus;1, &minus;2), not (&minus;2, &minus;1).'},
 {'n': '2', 'marks': 5, 'lines': ['(a) PQ points right, P&prime;Q&prime; points down: ' + b('90&deg; clockwise') + ' ' + T(1),
                                  '(b) centre ' + b('(0, 1)') + ' ' + T(1) + '; check, e.g. arrow to P is (2 / 0) &rarr; (0 / &minus;2) &rarr; (0, &minus;1) = P&prime;, and to Q (5 / 0) &rarr; (0 / &minus;5) &rarr; (0, &minus;4) ' + T(1),
                                  '(c) ' + b('rotation 90&deg; anticlockwise about (0, 1)') + ' (or 270&deg; clockwise) ' + T(1),
                                  '(d) ' + b('(0, 1)') + ', the centre ' + T(1)],
  'note': 'The centre must be found from coordinates alone. The perpendicular-bisector idea, or a systematic guess-and-check, both earn (b); (0, 0) fails the check on the first corner.'},
 {'n': '3', 'marks': 4, 'lines': ['(a) ' + b(svec(*n['D3']['single'])) + ' ' + T(1), '(b) ' + b(svec(*n['D3']['inv'])) + ' ' + T(1),
                                  '(c) ' + b(pt(n['D3']['Z'])) + ' ' + T(1), '(d) ' + b('No') + ': the vectors are added, and adding can be done in either order ' + T(1)],
  'note': '(c) is (b) applied to the origin. A student who gets (b) but not (c) does not yet see an inverse as a move in its own right.'},
 {'n': '4', 'marks': 5, 'lines': ['(a) (2, 5) &rarr; ' + pt(n['D4']['a1']) + ' &rarr; ' + b(pt(n['D4']['a'])) + ' ' + T(1),
                                  '(b) ' + b('reflection') + ' ' + T(1) + ' in ' + b('y = &minus;x') + ' ' + T(1),
                                  '(c) (2, 5) &rarr; (2, &minus;5) &rarr; ' + pt(n['D4']['c']) + ': ' + b('reflection') + ' ' + T(1) + ' in ' + b('y = x') + ' ' + T(1)],
  'note': 'The point of (c) is that order matters for rotations and reflections, unlike translations in Q3. Accept a general-point argument (a, b) &rarr; (&minus;b, a) &rarr; (&minus;b, &minus;a) in place of a numerical one.'},
 {'n': '5', 'marks': 4, 'lines': ['(a) ' + b('90&deg; clockwise about (&minus;1, 2)') + ' ' + T(1) + '; ' + b('270&deg; anticlockwise about (&minus;1, 2)') + ' ' + T(1),
                                  '(b) undo with 90&deg; clockwise about (&minus;1, 2) ' + T(1) + ': ' + b(pt(n['D5']['orig'])) + ' ' + T(1)],
  'note': '270&deg; clockwise is 90&deg; anticlockwise, so the undo is 90&deg; clockwise. Students who undo with 270&deg; anticlockwise are right; those who repeat 270&deg; clockwise get (&minus;4, 2) and lose both marks in (b).'},
 {'n': '6', 'marks': 3, 'lines': ['(a) ' + b('P, Q and S') + ': all three ' + T(2) + '; two of them and no wrong one [1]',
                                  '(b) every point moves by the same ' + b('non-zero vector') + ', so every point moves ' + T(1)],
  'note': 'S is the one most often missed: (2, 2) lies on x = 2. Including R means the student thinks &ldquo;invariant&rdquo; means &ldquo;stays the same shape&rdquo;.'},
 {'n': '7', 'marks': 5, 'lines': ['(a) Meera reflected in y = 3, the horizontal line ' + T(1) + '; x = 3 is vertical, so ' + b(pt(n['D7']['a'])) + ' ' + T(1),
                                  '(b) no centre given ' + T(1) + '; ' + b('rotation 90&deg; clockwise about (0, &minus;1)') + ' ' + T(1),
                                  '(c) about the origin, (1, 2) would go to ' + b(pt(n['D7']['origin'])) + ', but its image is (3, &minus;2) ' + T(1)],
  'note': 'Students who can explain someone else&rsquo;s error rarely repeat it. If (b) gets the centre but not the reason Rohan lost marks, spend two minutes on what &ldquo;describe fully&rdquo; means: three facts for a rotation.'},
]
SCHEMES = [('Paper A &mdash; Medium', SA), ('Paper B &mdash; Medium', SB), ('Paper C &mdash; Hard', SC), ('Paper D &mdash; Hard', SD)]

# =====================================================================================================
# 6. Verification — runs on every build
# =====================================================================================================
def _family():
    out = ['T(%d,%d)' % (a, b_) for a, b_ in product(range(-14, 15), repeat=2) if a or b_]
    halves = [Fr(i, 2) for i in range(-20, 21)]
    for h in halves: out += ['X(%s)' % h, 'Y(%s)' % h]
    out += ['D', 'E']
    for cx, cy in product(halves, repeat=2):
        out += ['R(%s,%s,90,cw)' % (cx, cy), 'R(%s,%s,90,acw)' % (cx, cy), 'R(%s,%s,180,cw)' % (cx, cy)]
    return out
def _canon(tf):
    t = parse(tf)
    if t[0] == 'R':
        q = (t[3] // 90) % 4
        if t[4] == 'cw': q = (4 - q) % 4
        return ('R', t[1], t[2], q)
    return t

def _verify():
    FAM = _family()
    def only(obj, im, tf):
        return {_canon(s) for s in FAM if same(img(s, obj), im)} == {_canon(tf)}
    def map_all(fn, pts_):
        return [fn(p) for p in pts_]
    # -- 1. answers recomputed against hand-expected values
    exp = {
     ('A1', 'mid'): (-1, -1), ('A2', 'U'): [(1, -3), (3, -3), (1, 0)], ('A2', 'd'): (-2, 4),
     ('A3', 'B'): [(-1, 1), (-3, 1), (-3, 2)], ('A3', 'C'): [(1, 3), (1, 5), (2, 5)],
     ('A4', 'a'): (-2, 6), ('A4', 'b'): (7, 4), ('A4', 'c'): 5,
     ('A5', 'S'): [(-1, 2), (-1, 5), (-3, 2)], ('A5', 'half'): [(-2, -1), (-5, -1), (-2, -3)], ('A5', 'e'): (2, -3),
     ('B1', 'G'): [(2, -3), (4, -3), (4, 0)], ('B1', 'c'): (1, -2), ('B1', 'd'): (-5, 4), ('B2', 'single'): (-2, 3), ('B2', 'P'): (3, -2),
     ('B3', 'L'): [(2, -1), (5, -1), (5, -3)], ('B3', 'M'): [(-3, -2), (-3, -5), (-5, -5)],
     ('B4', 'a'): 1, ('B4', 'b'): 2, ('B5', 'cw'): [(2, -1), (2, -4), (4, -4)], ('B5', 'half'): [(-1, -2), (-4, -2), (-4, -4)],
     ('B5', 'd'): (-5, -2), ('B7', 'P'): (-3, 4), ('B7', 'next'): (4, 3),
     ('C1', 'im'): [(3, -1), (3, -3), (4, -3)], ('C1', 'b'): (-4, 4), ('C2', 'a'): (5, 3), ('C2', 'b'): (3, -5), ('C2', 'c'): (4, -3),
     ('C4', 'mid'): (1, 2), ('C5', 'G'): [(1, 1), (2, 1), (1, -1)], ('C5', 'H'): [(1, 3), (2, 3), (1, 5)],
     ('C5', 'rev'): [(1, -9), (2, -9), (1, -7)], ('C6', 'p'): (-2, -7), ('C6', 'mid'): (-2, 3), ('C7', 'a'): (-3, 1), ('C7', 'a1'): (1, -3),
     ('D1', 'im'): [(-2, -1), (-2, -3), (-5, -3)], ('D2', 'im'): [(0, -1), (0, -4), (2, -1)], ('D3', 'single'): (-3, 2), ('D3', 'Z'): (3, -2),
     ('D4', 'a'): (-5, -2), ('D4', 'a1'): (-5, 2), ('D4', 'c'): (5, 2), ('D5', 'orig'): (2, 2),
     ('D7', 'a'): (1, 1), ('D7', 'a_wrong'): (5, 5), ('D7', 'im'): [(3, -2), (3, -5), (4, -2)], ('D7', 'origin'): (2, -1),
    }
    for (q, k), v in exp.items():
        got = N[q][k]
        want = [(Fr(a), Fr(b_)) for a, b_ in v] if isinstance(v, list) else (tuple(Fr(x) for x in v) if isinstance(v, tuple) else Fr(v))
        got = tuple(got) if isinstance(got, tuple) else got
        assert got == want, (q, k, got, want)
    assert N['A2']['U'] == img('T(6,-4)', N['A2']['T']) and img('T(-6,4)', N['A2']['U']) == N['A2']['T']   # (c) really undoes it
    assert ap('X(2)', (N['A4']['c'], 5)) == (-1, 5)
    assert ap('T(-5,4)', (2, -1)) == (-3, 3)
    assert chain([N['B2']['P']], 'T(3,-1)', 'T(-5,4)')[0] == (1, 1)
    assert img('R(0,0,90,cw)', N['B5']['cw']) == N['B5']['half']                   # V to W is one more quarter turn
    assert ap('R(2,1,90,acw)', N['C2']['a']) == (0, 4) and ap('Y(-1.5)', N['C2']['b']) == (3, 2)
    assert chain([N['C2']['c']], 'T(-3,5)', 'Y(0)')[0] == (1, -2)
    assert ap('R(-2,-1,90,acw)', (1, 1)) == (-4, 2)                                 # scheme note's arrow test
    assert ap('R(-1,2,180,cw)', (2, 0)) == N['C1']['b'] and ap('R(1,-1,90,cw)', (1, 1)) == (3, -1)
    assert img('R(0,0,90,cw)', N['C1']['T']) == P_((1, -1), (1, -3), (2, -3))       # C1 note: wrong-centre image
    assert ap('R(2,1,90,acw)', (0, 4)) == (-1, -1)                                  # C2 note: rotating the wrong way
    assert ap('R(1,-2,180,cw)', (4, 3)) == N['C6']['p']
    assert ap('R(0,0,180,cw)', (1, 2)) == (-1, -2)                                  # D1 note
    assert all(ap('E', p) == p for p in [(0, 0), (2, -2), (-4, 4)])                 # D1 (b), (c)
    assert all(ap('R(0,1,90,cw)', p) == q for p, q in zip(N['D2']['T'], N['D2']['im'])) and ap('R(0,1,90,cw)', (0, 1)) == (0, 1)
    assert ap('R(0,0,90,cw)', (2, 1)) != (0, -1)                                    # (0, 0) fails the check
    assert img('R(0,1,90,acw)', N['D2']['im']) == N['D2']['T']
    assert N['D3']['Z'] == ap('T(3,-2)', (0, 0)) and chain([N['D3']['Z']], 'T(4,-1)', 'T(-7,3)')[0] == (0, 0)
    assert ap('R(-1,2,270,cw)', N['D5']['orig']) == (-1, 5) and ap('R(-1,2,270,cw)', (-1, 5)) == (-4, 2)
    inv = {'P': ap('D', (2, 2)) == (2, 2), 'Q': ap('R(2,2,90,cw)', (2, 2)) == (2, 2), 'R': ap('T(1,0)', (2, 2)) == (2, 2), 'S': ap('X(2)', (2, 2)) == (2, 2)}
    assert ap('D', (5, 1)) == (1, 5) and overlap(img('D', N['B3']['K']), N['B3']['K'])          # A3, B3 notes
    assert inv == {'P': True, 'Q': True, 'R': False, 'S': True}
    # -- 2. every "describe fully" answer is the only move in the unit that does it
    assert only(N['A6']['A'], N['A6']['B'], 'T(-4,-6)') and only(N['A6']['A'], N['A6']['C'], 'X(-1)') and only(N['A6']['A'], N['A6']['D'], 'R(0,0,90,cw)')
    assert only(N['B1']['F'], N['B1']['G'], 'T(7,-5)') and only(N['B4']['P'], N['B4']['Q'], 'X(-0.5)')
    assert only(N['B5']['cw'], N['B5']['half'], 'R(0,0,90,cw)')
    assert only(N['B6']['A'], N['B6']['B'], 'T(-6,-6)') and only(N['B6']['A'], N['B6']['C'], 'X(-1)') and only(N['B6']['A'], N['B6']['D'], 'R(0,0,90,acw)')
    assert only(N['C3']['A'], N['C3']['B'], 'X(0.5)') and only(N['C3']['A'], N['C3']['C'], 'Y(-0.5)')
    assert only(N['C4']['P'], N['C4']['Q'], 'R(-2,-1,90,acw)')
    assert only(N['C5']['F'], N['C5']['H'], 'T(0,6)') and only(N['C5']['F'], N['C5']['rev'], 'T(0,-6)')
    sq = P_((2, 1), (3, 1), (2, 3), (0, 0), (-3, 4))                                # general-point checks of the combined moves
    assert map_all(lambda p: chain([p], 'X(1)', 'Y(-2)')[0], sq) == img('R(1,-2,180,cw)', sq)
    assert map_all(lambda p: chain([p], 'R(0,0,90,cw)', 'D')[0], sq) == img('X(0)', sq)
    assert map_all(lambda p: chain([p], 'D', 'R(0,0,90,cw)')[0], sq) == img('Y(0)', sq) and chain([(3, 1)], 'D', 'R(0,0,90,cw)')[0] == (3, -1)
    assert map_all(lambda p: chain([p], 'R(0,0,90,acw)', 'Y(0)')[0], sq) == img('E', sq)
    assert map_all(lambda p: chain([p], 'Y(0)', 'R(0,0,90,acw)')[0], sq) == img('D', sq)
    assert only(N['D1']['T'], N['D1']['im'], 'E') and only(N['D2']['T'], N['D2']['im'], 'R(0,1,90,cw)')
    assert only(N['D7']['T'], N['D7']['im'], 'R(0,-1,90,cw)')
    assert N['D7']['im'][0] == (3, -2) and N['D7']['origin'] != N['D7']['im'][0]
    # -- 3. figures: the shapes printed are the shapes computed, they fit, they don't collide, and blank grids hold the answer
    printed = {'A6': [N['A6'][k] for k in 'ABCD'], 'B1': [N['B1']['F'], N['B1']['G']], 'B4': [N['B4']['P'], N['B4']['Q']],
               'B6': [N['B6'][k] for k in 'ABCD'], 'C3': [N['C3'][k] for k in 'ABC'], 'C4': [N['C4']['P'], N['C4']['Q']]}
    for k, want in printed.items():
        assert [s['pts'] for s in G[k].shapes] == want, k
    for k, g in G.items():
        allp = [s['pts'] for s in g.shapes] + g.blank_for
        for P2 in allp: assert on_grid(g, P2), ('off grid', k, P2)
        for i in range(len(allp)):
            for j in range(i + 1, len(allp)):
                assert not overlap(allp[i], allp[j]), ('shapes overlap on grid', k, i, j)
        for (u, v, _) in g.dots: assert g.x0 <= u <= g.x1 and g.y0 <= v <= g.y1
        for (u, v) in g.centres: assert g.x0 <= u <= g.x1 and g.y0 <= v <= g.y1
    assert G['A3'].blank_for == [img('X(1)', N['A3']['A']), img('D', N['A3']['A'])] and G['A2'].blank_for == [N['A2']['U']]
    assert G['B3'].blank_for == [img('Y(1)', N['B3']['K']), img('E', N['B3']['K'])]
    assert G['C5'].blank_for == [N['C5']['G'], N['C5']['H']] and G['C1'].blank_for == [N['C1']['im']]
    # -- 4. marks
    for code, spec in SPECS:
        qs = spec['questions']
        assert sum(q['marks'] for q in qs) == spec['marks'] == 30, (code, sum(q['marks'] for q in qs))
        assert sum(1 for q in qs if q.get('section')) == 3, code
        for i, q in enumerate(qs, 1):
            if q.get('parts'):
                assert sum(p['marks'] for p in q['parts']) == q['marks'], (code, i)
    for (title, sc), (code, spec) in zip(SCHEMES, SPECS):
        assert len(sc) == len(spec['questions']), code
        for s, q in zip(sc, spec['questions']):
            assert s['marks'] == q['marks'], (code, s['n'])
            tags = sum(int(t) for line in s['lines'] for t in re.findall(r'<b>\[(\d)\]</b>', line))
            assert tags == s['marks'], (code, s['n'], tags)
            assert s.get('note'), (code, s['n'])
    # -- 5. house conventions
    assert any('describe fully' in i for i in INSTR_MED) and not any('describe fully' in i.lower() for i in INSTR_HARD)
    assert any('Several questions' in i for i in INSTR_HARD)
    last = D['questions'][-1]
    assert 'Two students' in last['text'] and 'Meera' in last['parts'][0]['text'] and 'Rohan' in last['parts'][1]['text']

def main():
    _verify()
    files = []
    for code, spec in SPECS:
        p = os.path.join(OUT, 'maths-transformations-paper-%s.pdf' % code)
        build_paper2(spec, p); files.append(p)
    p = os.path.join(OUT, 'maths-transformations-answers.pdf')
    build_scheme2([{'title': t, 'meta': '30 marks', 'questions': sc} for t, sc in SCHEMES], p, {
        'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Mark schemes', 'meta': 'Papers A to D · 30 marks each · tutor copy',
        'intro': 'Marks in square brackets show how each total is split. Column vectors are written (top / bottom) in this booklet. '
                 'Marks on this topic go to a short list of habits: drawing x = k as a horizontal line, swapping clockwise and '
                 'anticlockwise, writing a vector upside down or the wrong way round (object minus image), describing a rotation '
                 'without its centre, naming two transformations when one was asked for, and calling a reflection a rotation. '
                 'Each note names the error that question was built to catch. Every coordinate here was computed by '
                 'tools/papers/maths_transformations.py, every printed shape was drawn from the same data, and every '
                 '&ldquo;describe fully&rdquo; answer was checked to be the only transformation that works.',
        'footer': 'Mark schemes · ' + TOPIC})
    files.append(p)
    print('verify ok'); print('\n'.join(files))

if __name__ == '__main__':
    main()
