#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Maths, Sequences and functions (Unit 9): generating sequences, finding rules, using the nth term,
representing simple functions. Papers A to D and the mark-scheme booklet.

Every number that reaches a PDF is computed here first (section 1, `N`), terms by stepping rather than by
the formula under test. Every matchstick pattern is drawn FROM the same edge list the stick counts are
computed from (`sticks()`), and every printed graph from the same points its scheme names. `_verify()`
re-derives the answers by brute force, checks the figures, and asserts the marks.

paper_lib.py is not edited. It cannot embed a drawing, so build_paper2 / build_scheme2 below follow its
layout code and add `fig` to questions and parts — the same approach as maths_graphs.py.
"""
import os, sys, re
from fractions import Fraction as Fr
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, Flowable, KeepTogether)
from paper_lib import (AVAIL, INK, SOFT, LINE, PAPERBG, S_Q, S_NOTE, S_SEC, S_ANS, S_ANSN, S_MARKS,
                       S_META, S_EYEBROW, S_TITLE, Ruled, Rule, NumberedCanvas, _header, _qrow, _grid,
                       MARGIN_L, MARGIN_R, MARGIN_T, MARGIN_B)

OUT = os.path.join(ROOT, 'sheets')
os.makedirs(OUT, exist_ok=True)
EYEBROW = 'Base Camp · IGCSE Mathematics · Grade 7 · Sequences'
TOPIC = 'Sequences and Functions'
GRIDC = colors.HexColor('#D9D5CC')
STICK = colors.HexColor('#B4471F')
DOTC = colors.HexColor('#2B5797')

# =====================================================================================================
# 1. Arithmetic. Terms by stepping; positions by search.
# =====================================================================================================
def arith(a, d, k):
    out = [a]
    while len(out) < k: out.append(out[-1] + d)
    return out
def lin(d, c): return lambda n: d * n + c
def nth_from(seq):
    d = seq[1] - seq[0]
    assert all(seq[i + 1] - seq[i] == d for i in range(len(seq) - 1)), seq
    return d, seq[0] - d
def position(fn, x, upto=5000):
    for n in range(1, upto + 1):
        if fn(n) == x: return n
    return None
def first(fn, pred, upto=5000):
    for n in range(1, upto + 1):
        if pred(fn(n)): return n, fn(n)
def fib(a, b, k):
    s = [a, b]
    while len(s) < k: s.append(s[-1] + s[-2])
    return s
def diffs(s): return [s[i + 1] - s[i] for i in range(len(s) - 1)]
def fx(v):
    v = Fr(v)
    s = str(v.numerator) if v.denominator == 1 else ('%.2f' % float(v)).rstrip('0').rstrip('.')
    return s.replace('-', '&minus;')
def nth(d, c, v='n'):
    """dn + c as text, with a falling sequence written c − dn."""
    if d == 0: return fx(c)
    t = ('' if abs(d) == 1 else fx(abs(d))) + v
    if d < 0 and c > 0: return '%s &minus; %s' % (fx(c), t)
    s = ('&minus;' if d < 0 else '') + t
    if c > 0: s += ' + ' + fx(c)
    if c < 0: s += ' &minus; ' + fx(-c)
    return s

# ---- stick patterns: one edge list, used for both the drawing and the count
def edges(kind, n):
    E = {}
    def add(p, q):
        k = tuple(sorted((p, q)))
        E.setdefault(k, (p, q))
    if kind == 'squares':
        for i in range(n):
            add((i, 0), (i + 1, 0)); add((i, 1), (i + 1, 1)); add((i, 0), (i, 1)); add((i + 1, 0), (i + 1, 1))
    if kind == 'grid2':
        for i in range(n):
            for r in range(2):
                add((i, r), (i + 1, r)); add((i, r + 1), (i + 1, r + 1)); add((i, r), (i, r + 1)); add((i + 1, r), (i + 1, r + 1))
    if kind == 'triangles':
        for k in range(n):
            j = k // 2
            t = [(j, 1), (j + 1, 1), (j + 0.5, 0)] if k % 2 == 0 else [(j + 0.5, 0), (j + 1.5, 0), (j + 1, 1)]
            add(t[0], t[1]); add(t[1], t[2]); add(t[0], t[2])
    return list(E.values())
def sticks(kind, n): return len(edges(kind, n))
def tiles(n):          # a row of n grey tiles with a one-tile white border: (grey, white)
    grey = [(i + 1, 1) for i in range(n)]
    white = [(x, y) for x in range(n + 2) for y in range(3) if (x, y) not in grey]
    return grey, white

N = {}
# ---- Paper A
N['A1'] = dict(a=arith(5, 7, 6)[4:], c=[3 * 2 ** k for k in range(5)][4], d=fib(2, 3, 6)[4:])
N['A2'] = dict(first3=[lin(4, -3)(n) for n in (1, 2, 3)], t20=lin(4, -3)(20))
N['A3'] = (nth_from([6, 10, 14, 18]), nth_from([25, 22, 19, 16]))
N['A4'] = dict(seq=[sticks('squares', n) for n in (1, 2, 3, 4)])
N['A4'].update(nth=nth_from(N['A4']['seq']), p50=sticks('squares', 50), p64=position(lambda n: sticks('squares', n), 64))
N['A5'] = dict(n100=Fr(100 - 5, 3), in100=position(lin(3, 5), 100), n101=position(lin(3, 5), 101))
mA = lambda x: x * 5 - 3
N['A6'] = (mA(4), mA(-1), position(mA, 47))
N['A7'] = dict(rule=nth_from([7, 9, 11, 13]))
N['A7']['at10'] = lin(*N['A7']['rule'])(10)
N['A8'] = dict(rule=nth_from(arith(16, 2, 4)))
f8 = lin(*N['A8']['rule'])
N['A8'].update(r25=f8(25), r50=position(f8, 50), has45=position(f8, 45))
# ---- Paper B
N['B1'] = dict(a=arith(41, -6, 6)[4:], sq=25, tri=[1, 3, 6, 10, 15])
N['B2'] = dict(a=arith(4, 7, 4), b=arith(Fr(31 - 13, 3) * -1 + 13, Fr(31 - 13, 3), 5))
N['B3'] = (nth_from([3, 8, 13, 18]), nth_from([40, 33, 26, 19]))
N['B4'] = dict(seq=[sticks('triangles', n) for n in (1, 2, 3, 4, 5)])
N['B4'].update(nth=nth_from(N['B4']['seq']), p40=sticks('triangles', 40), has50=position(lambda n: sticks('triangles', n), 50))
f5 = lin(9, -4)
N['B5'] = dict(t140=position(f5, 140), in200=position(f5, 200), n200=Fr(204, 9), over300=first(f5, lambda t: t > 300))
mB = lambda x: 3 * x - 4
N['B6'] = (mB(5), mB(-1), position(lambda x: mB(x), 26), [x for x in range(-20, 20) if mB(x) == -10][0])
N['B7'] = dict(pts=[lin(3, -1)(n) for n in range(1, 6)])
N['B7']['nth'] = nth_from(N['B7']['pts'])
N['B8'] = dict(rule=nth_from(arith(120, 45, 3)))
f8b = lin(*N['B8']['rule'])
N['B8'].update(w20=f8b(20), over=first(f8b, lambda t: t > 1000))
# ---- Paper C
dC1 = Fr(58 - 23, 9 - 4); cC1 = 23 - 4 * dC1
N['C1'] = dict(d=dC1, c=cC1, t50=lin(dC1, cC1)(50), in400=position(lin(dC1, cC1), 400), n400=Fr(400 - cC1, dC1))
rC = lambda t: 3 * t - 4
fw = [3]; [fw.append(rC(fw[-1])) for _ in range(3)]
starts = [t for t in range(-50, 50) if rC(rC(rC(t))) == 56]
N['C2'] = dict(fw=fw[1:], start=starts)
fC3 = lin(*nth_from([200, 193, 186]))
N['C3'] = dict(nth=nth_from([200, 193, 186]), neg=first(fC3, lambda t: t < 0))
N['C4'] = dict(white=[len(tiles(n)[1]) for n in (1, 2, 3, 4)], total=[len(tiles(n)[0]) + len(tiles(n)[1]) for n in (1, 2, 3)])
N['C4'].update(wnth=nth_from(N['C4']['white']), tnth=nth_from(N['C4']['total']),
               w60=position(lambda n: len(tiles(n)[1]), 60), t100=position(lambda n: (n + 2) * 3, 100))
N['C5'] = dict(odd=all(lin(4, 3)(n) % 2 for n in range(1, 2000)), even=all(lin(6, 2)(n) % 2 == 0 for n in range(1, 2000)),
               common=sorted({lin(4, 3)(n) for n in range(1, 2000)} & {lin(6, 2)(n) for n in range(1, 2000)}))
mC = lambda x: (x - 2) * 4 + 1
N['C6'] = (mC(5), position(lambda x: mC(x), 33), nth_from([mC(x) for x in range(1, 5)]))
N['C7'] = dict(pts=[lin(-2, 11)(n) for n in range(1, 6)])
N['C7'].update(nth=nth_from(N['C7']['pts']), m29=position(lin(-2, 11), -29))
fC8 = lin(-45, 905)
N['C8'] = dict(nth=nth_from(arith(860, -45, 3)), d10=fC8(10), below=first(fC8, lambda t: t < 200))
# ---- Paper D
secs = [x for x in range(-50, 50) if fib(2, x, 4)[3] == 20]
N['D1'] = dict(x=secs, s6=fib(2, secs[0], 6)[5])
s = [None] * 6; s[4], s[5] = 40, 65
for i in (3, 2, 1, 0): s[i] = s[i + 2] - s[i + 1]
N['D1']['back'] = s
N['D2'] = dict(meet=[n for n in range(1, 200) if lin(5, 4)(n) == lin(-3, 100)(n)],
               bigger=[n for n in range(1, 30) if lin(5, 4)(n) > lin(-3, 100)(n)][:3])
N['D2']['val'] = lin(5, 4)(N['D2']['meet'][0])
cm = sorted(x for x in {lin(3, 1)(n) for n in range(1, 400)} & {lin(4, 2)(n) for n in range(1, 400)} if x < 1000)
N['D3'] = dict(common=cm, nth=nth_from(cm[:4]), below500=len([x for x in cm if x < 500]))
N['D4'] = dict(seq=[sticks('grid2', n) for n in (1, 2, 3)])
N['D4'].update(nth=nth_from(N['D4']['seq']), has100=position(lambda n: sticks('grid2', n), 100),
               pair=[(k, k + 5) for k in range(1, 40) if sticks('grid2', k) + sticks('grid2', k + 5) == 99])
ab = [(a, b) for a in range(-20, 21) for b in range(-30, 31) if 2 * a + b == 1 and 6 * a + b == 21]
N['D5'] = dict(ab=ab, in66=position(lambda x: 5 * x - 9, 66), fixed=Fr(9, 4))
N['D6'] = dict(t=[n * n + 4 for n in range(1, 5)], d=diffs([n * n + 4 for n in range(1, 5)]))
N['D7'] = dict(k=nth_from([5, 8, 11, 14]), kwrong=[n + 3 for n in (1, 2, 3)],
               a_d=Fr(29 - 14, 6 - 3), a_wrong6=15 * 6 - 31)
N['D7']['a_c'] = 14 - 3 * N['D7']['a_d']

# =====================================================================================================
# 2. Figures
# =====================================================================================================
class Sticks(Flowable):
    """Patterns 1..k of a matchstick (or tile) sequence, drawn from the same data the counts use."""
    def __init__(self, kind, ns=(1, 2, 3), unit_mm=8.0):
        Flowable.__init__(self)
        self.kind, self.ns, self.u = kind, ns, unit_mm * mm
        self.gap = 12 * mm
        def w(n):
            if kind == 'triangles': return (n + 1) / 2
            if kind == 'tiles': return n + 2
            return n
        self.ws = [w(n) * self.u for n in ns]
        self.h = {'grid2': 2, 'tiles': 3, 'triangles': 0.87}.get(kind, 1) * self.u
        self.width = sum(self.ws) + self.gap * (len(ns) - 1)
        self.height = self.h + 10 * mm

    def draw(self):
        c, u = self.canv, self.u
        x0, base = 0, 8 * mm
        for n, w in zip(self.ns, self.ws):
            top = base + self.h
            if self.kind == 'tiles':
                grey, white = tiles(n)
                c.setLineWidth(0.7); c.setStrokeColor(INK)
                for (x, y) in white:
                    c.setFillColor(colors.white); c.rect(x0 + x * u, base + (2 - y) * u, u, u, stroke=1, fill=1)
                for (x, y) in grey:
                    c.setFillColor(colors.HexColor('#9A9AA2')); c.rect(x0 + x * u, base + (2 - y) * u, u, u, stroke=1, fill=1)
            else:
                yk = 0.87 if self.kind == 'triangles' else 1
                c.setStrokeColor(STICK); c.setLineWidth(2.2); c.setLineCap(1)
                for (p, q) in edges(self.kind, n):
                    c.line(x0 + p[0] * u, top - p[1] * u * yk, x0 + q[0] * u, top - q[1] * u * yk)
            c.setFont('UI', 7.6); c.setFillColor(SOFT)
            c.drawCentredString(x0 + w / 2, base - 5 * mm, 'Pattern %d' % n)
            x0 += w + self.gap

class Graph(Flowable):
    """A grid drawn to scale with plotted points (same construction as maths_graphs.py)."""
    def __init__(self, x0, x1, xs, y0, y1, ys, sq_mm=5, xl=1, yl=1, pts=(), xt='x', yt='y'):
        Flowable.__init__(self)
        self.x0, self.x1, self.xs, self.y0, self.y1, self.ys = x0, x1, xs, y0, y1, ys
        self.nx, self.ny = round((x1 - x0) / xs), round((y1 - y0) / ys)
        self.gw, self.gh = self.nx * sq_mm * mm, self.ny * sq_mm * mm
        self.L, self.B = 13 * mm, 12 * mm
        self.width, self.height = self.gw + self.L + 8 * mm, self.gh + self.B + 6 * mm
        self.xl, self.yl, self.pts, self.xt, self.yt = xl, yl, pts, xt, yt
    def X(self, x): return self.L + (x - self.x0) / (self.x1 - self.x0) * self.gw
    def Y(self, y): return self.B + (y - self.y0) / (self.y1 - self.y0) * self.gh
    def draw(self):
        c = self.canv
        c.setLineWidth(0.35); c.setStrokeColor(GRIDC)
        for i in range(self.nx + 1):
            x = self.X(self.x0 + i * self.xs); c.line(x, self.B, x, self.B + self.gh)
        for j in range(self.ny + 1):
            y = self.Y(self.y0 + j * self.ys); c.line(self.L, y, self.L + self.gw, y)
        ax = self.X(0) if self.x0 <= 0 <= self.x1 else self.L
        ay = self.Y(0) if self.y0 <= 0 <= self.y1 else self.B
        c.setStrokeColor(INK); c.setLineWidth(0.9)
        c.line(self.L, ay, self.L + self.gw, ay); c.line(ax, self.B, ax, self.B + self.gh)
        c.setFont('Mono', 6.6); c.setFillColor(SOFT)
        for i in range(0, self.nx + 1, self.xl):
            v = self.x0 + i * self.xs
            if v == 0: continue
            c.drawCentredString(self.X(v), ay - 7.5, fx(v).replace('&minus;', '−'))
        for j in range(0, self.ny + 1, self.yl):
            v = self.y0 + j * self.ys
            if v == 0: continue
            c.drawRightString(ax - 2.5, self.Y(v) - 2.2, fx(v).replace('&minus;', '−'))
        c.drawRightString(ax - 2.5, ay - 7.5, '0')
        c.setFont('UI-Bold', 7.8); c.setFillColor(INK)
        c.drawRightString(self.L + self.gw, ay + 3 if ay > self.B else self.B - 17, self.xt)
        c.drawString(ax + 3, self.B + self.gh + 2.5, self.yt)
        c.setFillColor(DOTC)
        for (u, v) in self.pts:
            c.circle(self.X(u), self.Y(v), 1.7, stroke=0, fill=1)

G = {
 'A4': Sticks('squares'), 'B4': Sticks('triangles', unit_mm=9), 'C4': Sticks('tiles', unit_mm=6.5), 'D4': Sticks('grid2', unit_mm=7.5),
 'B7': Graph(0, 6, 1, 0, 16, 1, sq_mm=5, yl=2, pts=[(n, N['B7']['pts'][n - 1]) for n in range(1, 6)], xt='position n', yt='term'),
 'C7': Graph(0, 6, 1, 0, 12, 1, sq_mm=5.5, yl=2, pts=[(n, N['C7']['pts'][n - 1]) for n in range(1, 6)], xt='position n', yt='term'),
}

# =====================================================================================================
# 3. Layout (as maths_graphs.py)
# =====================================================================================================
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
        head.append(_qrow('%d.' % i, q['text'], q.get('marks', 0) if not q.get('parts') else 0))
        head += _extras(q)
        if q.get('tip') and not q.get('parts'):
            head += [Spacer(1, 2), Paragraph(q['tip'], S_NOTE)]
        blocks = []
        for p in q.get('parts', []):
            sub = [Spacer(1, 3), _qrow(p['label'], p['text'], p.get('marks', 0), indent=16, numw=26)]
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
        story += [head, Spacer(1, 7)]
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
            story.append(KeepTogether(block))
    _doc(path, header['title'], story, header['footer'])
    return path

# =====================================================================================================
# 4. The papers
# =====================================================================================================
INSTR_MED = [
    'Answer <b>every</b> question in the space provided. Show your working — method marks are given even when the final answer is wrong.',
    'No calculator.',
    'For a linear sequence: <b>nth term = difference &times; n + zero term</b>, where the zero term is the first term minus the difference.',
    'To decide whether a number is a term, set the nth term equal to it and solve. It is a term only if n is a <b>whole number</b>.',
    'The inverse of a function machine: reverse the order of the operations and do the opposite of each.',
    'The mark for each question is shown in square brackets on the right.',
]
INSTR_HARD = [
    'Answer <b>every</b> question in the space provided. Show your working — method marks are given even when the final answer is wrong.',
    'No calculator.',
    'No rules or formulas are printed on this paper. You are expected to know them.',
    'Several questions describe patterns and situations you may not have seen before — apply the ideas you already have.',
    'Where a question asks you to explain or show, a number on its own is not enough: give the reason.',
    'The mark for each question is shown in square brackets on the right.',
    'If a question stops you, leave it and come back — do not spend more than five minutes stuck.',
]
END = 'End of paper. Check every nth term by putting n = 1 back in, and check that every “is it a term?” answer gives a reason.'
def P(label, text, marks, space=None, **kw):
    d = {'label': label, 'text': text, 'marks': marks}
    if space: d['space'] = space
    d.update(kw); return d

A = {
 'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper A', 'meta': 'Medium · Non-calculator · 40 minutes · 30 marks',
 'marks': 30, 'instructions': INSTR_MED, 'footer': 'Paper A · Medium · ' + TOPIC, 'endnote': END,
 'questions': [
  {'section': 'Section 1 — generating sequences',
   'text': 'Each part shows the start of a sequence.', 'marks': 4,
   'parts': [P('(a)', '5, 12, 19, 26, &hellip; &nbsp; Write down the next two terms.', 1, 12),
             P('(b)', 'Write down the term-to-term rule for the sequence in (a).', 1, 12),
             P('(c)', '3, 6, 12, 24, &hellip; &nbsp; Write down the next term and the term-to-term rule.', 1, 12),
             P('(d)', 'In this sequence each term is the sum of the two terms before it: 2, 3, 5, 8, &hellip; Write down the next two terms.', 1, 12)]},
  {'text': 'A sequence has nth term 4n &minus; 3.', 'marks': 3,
   'parts': [P('(a)', 'Write down the first three terms.', 2, 14), P('(b)', 'Find the 20th term.', 1, 14)]},
  {'section': 'Section 2 — finding and using the nth term',
   'text': 'Find the nth term of each sequence.', 'marks': 4,
   'parts': [P('(a)', '6, 10, 14, 18, &hellip;', 2, 20), P('(b)', '25, 22, 19, 16, &hellip;', 2, 20)]},
  {'text': 'Here are the first three patterns in a sequence made of matchsticks.', 'marks': 5, 'fig': G['A4'],
   'parts': [P('(a)', 'How many matchsticks are in pattern 4?', 1, 10),
             P('(b)', 'Find the nth term for the number of matchsticks in pattern n.', 2, 20),
             P('(c)', 'How many matchsticks are in pattern 50?', 1, 12),
             P('(d)', 'Which pattern uses 64 matchsticks?', 1, 14)]},
  {'text': 'A sequence has nth term 3n + 5.', 'marks': 3,
   'parts': [P('(a)', 'Is 100 a term of this sequence? Show how you decide.', 2, 22),
             P('(b)', 'Is 101 a term? If it is, say which term.', 1, 14)]},
  {'section': 'Section 3 — functions',
   'text': 'Here is a function machine: &nbsp; <b>input &rarr; [ &times; 5 ] &rarr; [ &minus; 3 ] &rarr; output</b>', 'marks': 4,
   'parts': [P('(a)', 'Find the output when the input is 4.', 1, 10), P('(b)', 'Find the output when the input is &minus;1.', 1, 10),
             P('(c)', 'Find the input when the output is 47.', 1, 14), P('(d)', 'Write the function in the form x &rarr; &hellip;', 1, 10)]},
  {'text': 'A function gives these outputs.', 'marks': 3,
   'grid': [['Input x', '1', '2', '3', '4'], ['Output', '7', '9', '11', '13']],
   'parts': [P('(a)', 'Find the function. Write it in the form x &rarr; &hellip;', 2, 18), P('(b)', 'Find the output when the input is 10.', 1, 10)]},
  {'text': 'A cinema has 16 seats in row 1. Each row has 2 more seats than the row in front of it.', 'marks': 4,
   'parts': [P('(a)', 'Write an expression for the number of seats in row n.', 1, 12),
             P('(b)', 'How many seats are in row 25?', 1, 12),
             P('(c)', 'Which row has 50 seats?', 1, 14),
             P('(d)', 'Is there a row with exactly 45 seats? Explain your answer.', 1, 14)]},
 ]}

B = {
 'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper B', 'meta': 'Medium · Non-calculator · 40 minutes · 30 marks',
 'marks': 30, 'instructions': INSTR_MED, 'footer': 'Paper B · Medium · ' + TOPIC, 'endnote': END,
 'questions': [
  {'section': 'Section 1 — generating sequences',
   'text': 'Each part shows the start of a sequence.', 'marks': 4,
   'parts': [P('(a)', '41, 35, 29, 23, &hellip; &nbsp; Write down the next two terms.', 1, 12),
             P('(b)', 'Write down the term-to-term rule for the sequence in (a).', 1, 10),
             P('(c)', '1, 4, 9, 16, &hellip; &nbsp; What are these numbers called? Write down the next one.', 1, 12),
             P('(d)', '1, 3, 6, 10, &hellip; &nbsp; Write down the next term and describe the rule.', 1, 12)]},
  {'text': 'Each sequence is linear. Fill in the missing terms.', 'marks': 3,
   'parts': [P('(a)', '4, ____, 18, ____', 1, 12), P('(b)', '____, 13, ____, ____, 31', 2, 18)]},
  {'section': 'Section 2 — finding and using the nth term',
   'text': 'Find the nth term of each sequence.', 'marks': 4,
   'parts': [P('(a)', '3, 8, 13, 18, &hellip;', 2, 20), P('(b)', '40, 33, 26, 19, &hellip;', 2, 20)]},
  {'text': 'Here are the first three patterns in a sequence of triangles made of matchsticks.', 'marks': 5, 'fig': G['B4'],
   'parts': [P('(a)', 'How many matchsticks are in pattern 5?', 1, 10),
             P('(b)', 'Find the nth term for the number of matchsticks.', 2, 20),
             P('(c)', 'How many matchsticks are in pattern 40?', 1, 12),
             P('(d)', 'Explain why no pattern uses exactly 50 matchsticks.', 1, 14)]},
  {'text': 'A sequence has nth term 9n &minus; 4.', 'marks': 4,
   'parts': [P('(a)', 'Which term is equal to 140?', 1, 14), P('(b)', 'Is 200 a term? Show how you decide.', 1, 16),
             P('(c)', 'Find the first term of the sequence that is greater than 300.', 2, 20)]},
  {'section': 'Section 3 — functions and graphs',
   'text': 'The function x &rarr; 3x &minus; 4 is written as mappings. Complete each one. Each box is worth one mark.', 'marks': 4,
   'grid': [['Mapping', 'Your answer'], ['5 &rarr; ?', ''], ['&minus;1 &rarr; ?', ''], ['? &rarr; 26', ''], ['? &rarr; &minus;10', '']],
   'grid_widths': [AVAIL * 0.35, AVAIL * 0.65],
   'tip': 'For the last two you are running the function backwards. Undo the last operation first.'},
  {'text': 'The first five terms of a sequence are plotted as points (position, term).', 'marks': 3, 'fig': G['B7'],
   'parts': [P('(a)', 'Find the nth term of the sequence.', 2, 18),
             P('(b)', 'Explain why the points should not be joined with a solid line.', 1, 14)]},
  {'text': 'Rohan has ₹120 saved at the end of week 1. He saves ₹45 more every week.', 'marks': 3,
   'parts': [P('(a)', 'Write an expression for the amount he has at the end of week n.', 1, 12),
             P('(b)', 'How much will he have at the end of week 20?', 1, 12),
             P('(c)', 'In which week will he first have more than ₹1000?', 1, 16)]},
 ]}

C = {
 'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper C', 'meta': 'Hard · Non-calculator · 50 minutes · 30 marks',
 'marks': 30, 'instructions': INSTR_HARD, 'footer': 'Paper C · Hard · ' + TOPIC, 'endnote': END,
 'questions': [
  {'section': 'Section 1 — rules from partial information',
   'text': 'A linear sequence has 4th term 23 and 9th term 58.', 'marks': 4,
   'parts': [P('(a)', 'Find the nth term.', 2, 24), P('(b)', 'Find the 50th term.', 1, 10),
             P('(c)', 'Is 400 a term of the sequence? Show how you decide.', 1, 14)]},
  {'text': 'A sequence uses the term-to-term rule <b>multiply by 3, then subtract 4</b>.', 'marks': 3,
   'parts': [P('(a)', 'The first term is 3. Write down the next three terms.', 1, 12),
             P('(b)', 'A different sequence uses the same rule. Its 4th term is 56. Find its first term.', 2, 22)]},
  {'text': 'Here is a sequence: 200, 193, 186, 179, &hellip;', 'marks': 3,
   'parts': [P('(a)', 'Find the nth term.', 1, 14), P('(b)', 'Find the first term of the sequence that is negative.', 2, 22)]},
  {'section': 'Section 2 — patterns and proof',
   'text': 'Each pattern is a row of grey tiles with a border of white tiles all round.', 'marks': 5, 'fig': G['C4'],
   'parts': [P('(a)', 'Find the nth term for the number of <b>white</b> tiles in pattern n.', 2, 20),
             P('(b)', 'Find the nth term for the <b>total</b> number of tiles in pattern n.', 1, 14),
             P('(c)', 'A pattern has 60 white tiles. How many grey tiles does it have?', 1, 14),
             P('(d)', 'Can a pattern have exactly 100 tiles altogether? Explain.', 1, 14)]},
  {'text': 'Sequence P has nth term 4n + 3. Sequence Q has nth term 6n + 2.', 'marks': 4,
   'parts': [P('(a)', 'Explain why every term of P is odd.', 1, 14), P('(b)', 'Hence explain why 250 is not a term of P.', 1, 12),
             P('(c)', 'Show that no number is in both P and Q.', 2, 20)]},
  {'section': 'Section 3 — functions and graphs',
   'text': 'A three-stage function machine: &nbsp; <b>x &rarr; [ &minus; 2 ] &rarr; [ &times; 4 ] &rarr; [ + 1 ] &rarr; y</b>', 'marks': 4,
   'parts': [P('(a)', 'Find y when x = 5.', 1, 10), P('(b)', 'Find x when y = 33.', 1, 14),
             P('(c)', 'Write y in terms of x. Simplify your answer.', 1, 14),
             P('(d)', 'Write the inverse function as a formula for x in terms of y.', 1, 16)]},
  {'text': 'The first five terms of a sequence are plotted as points (position, term).', 'marks': 3, 'fig': G['C7'],
   'parts': [P('(a)', 'Find the nth term of the sequence.', 2, 18), P('(b)', 'Which term of the sequence is &minus;29?', 1, 14)]},
  {'text': 'At the end of day 1 a water tank holds 860 litres. At the end of each day after that it holds 45 litres less than the day before.', 'marks': 4,
   'parts': [P('(a)', 'Write an expression for the litres in the tank at the end of day n.', 1, 12),
             P('(b)', 'How many litres are in the tank at the end of day 10?', 1, 12),
             P('(c)', 'At the end of which day does the tank first hold less than 200 litres? How much is in it then?', 2, 24)]},
 ]}

D = {
 'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Paper D', 'meta': 'Hard · Non-calculator · 50 minutes · 30 marks',
 'marks': 30, 'instructions': INSTR_HARD, 'footer': 'Paper D · Hard · ' + TOPIC, 'endnote': END,
 'questions': [
  {'section': 'Section 1 — sequences with unknowns',
   'text': 'In these sequences each term is the sum of the two terms before it.', 'marks': 4,
   'parts': [P('(a)', 'A sequence has first term 2 and fourth term 20. Find the second term.', 2, 22),
             P('(b)', 'Find the sixth term of the sequence in (a).', 1, 12),
             P('(c)', 'A different sequence of this type has 5th term 40 and 6th term 65. Find its first term.', 1, 18)]},
  {'text': 'Sequence A has nth term 5n + 4. Sequence B has nth term 100 &minus; 3n.', 'marks': 3,
   'parts': [P('(a)', 'Find the position at which the two sequences have the same term, and that term.', 2, 22),
             P('(b)', 'For which positions is the term of A bigger than the term of B?', 1, 12)]},
  {'section': 'Section 2 — patterns working backwards',
   'text': 'Sequence S has nth term 3n + 1. Sequence T has nth term 4n + 2.', 'marks': 5,
   'parts': [P('(a)', 'Find the two smallest numbers that are in both S and T.', 1, 14),
             P('(b)', 'Find an expression for the nth number that is in both sequences.', 2, 20),
             P('(c)', 'How many numbers less than 500 are in both sequences?', 2, 20)]},
  {'text': 'Here are the first three patterns of a sequence made of matchsticks.', 'marks': 5, 'fig': G['D4'],
   'parts': [P('(a)', 'Find the nth term for the number of matchsticks.', 2, 18),
             P('(b)', 'Show that no pattern in this sequence uses exactly 100 matchsticks.', 1, 14),
             P('(c)', 'Arjun and Meera each make one pattern. Meera&rsquo;s pattern number is 5 more than Arjun&rsquo;s. '
                      'Together they use 99 matchsticks. Find both pattern numbers.', 2, 24)]},
  {'section': 'Section 3 — functions, and beyond linear',
   'text': 'A function machine does <b>&times; a</b> then <b>+ b</b>. It maps 2 &rarr; 1 and 6 &rarr; 21.', 'marks': 4,
   'parts': [P('(a)', 'Find a.', 1, 12), P('(b)', 'Find b.', 1, 10), P('(c)', 'Which input gives an output of 66?', 1, 12),
             P('(d)', 'Which input gives an output equal to itself?', 1, 14)]},
  {'text': 'Not every sequence is linear.', 'marks': 4,
   'parts': [P('(a)', 'Write down the first four terms of the sequence with nth term n&sup2; + 4.', 1, 10),
             P('(b)', 'Show that the sequence in (a) is not linear.', 1, 12),
             P('(c)', 'Find the nth term of 2, 8, 18, 32, 50, &hellip;', 1, 12),
             P('(d)', 'Find the nth term of 0, 3, 8, 15, 24, &hellip;', 1, 12)],
   'tip': 'Compare each sequence with the square numbers 1, 4, 9, 16, 25.'},
  {'text': 'Two students have made mistakes. For each one, say what is wrong and give the correct answer.', 'marks': 5,
   'parts': [P('(a)', '<b>Kabir</b> writes: <i>&ldquo;The nth term of 5, 8, 11, 14, &hellip; is n + 3, because the terms go up by 3.&rdquo;</i>', 2, 22),
             P('(b)', '<b>Anaya</b> writes: <i>&ldquo;The 3rd term is 14 and the 6th term is 29, so the difference is 29 &minus; 14 = 15 and the nth term is 15n &minus; 31.&rdquo;</i>', 2, 22),
             P('(c)', 'Describe a quick check Anaya could have used to find her own mistake.', 1, 14)]},
 ]}
SPECS = [('a', A), ('b', B), ('c', C), ('d', D)]

# =====================================================================================================
# 5. Mark schemes. Every number is formatted from N.
# =====================================================================================================
def T(n): return '<b>[%d]</b>' % n
def b(x): return '<b>%s</b>' % x
def L(xs): return ', '.join(fx(x) for x in xs)
n = N

SA = [
 {'n': '1', 'marks': 4, 'lines': ['(a) ' + b(L(n['A1']['a'])) + ' ' + T(1), '(b) ' + b('add 7') + ' ' + T(1),
                                  '(c) ' + b(fx(n['A1']['c'])) + '; multiply by 2 ' + T(1), '(d) ' + b(L(n['A1']['d'])) + ' ' + T(1)],
  'note': '(c) needs both the term and the rule. &ldquo;Add 3, add 6, add 12&rdquo; is a description of the differences, not a rule; accept &ldquo;double&rdquo;.'},
 {'n': '2', 'marks': 3, 'lines': ['(a) ' + b(L(n['A2']['first3'])) + ': all three ' + T(2) + ', two correct [1]',
                                  '(b) 4 &times; 20 &minus; 3 = ' + b(fx(n['A2']['t20'])) + ' ' + T(1)],
  'note': 'A first term of 38 (41 &minus; 3) means 4n was read as the two-digit number 41, not 4 &times; 1. Rare, but worth spotting: it is the same misreading as 5n = 520 on the web page.'},
 {'n': '3', 'marks': 4, 'lines': ['(a) difference 4 ' + T(1) + '; ' + b(nth(*n['A3'][0])) + ' ' + T(1),
                                  '(b) difference &minus;3 ' + T(1) + '; ' + b(nth(*n['A3'][1])) + ' (or &minus;3n + 28) ' + T(1)],
  'note': '(a) 4n + 6 uses the first term instead of the zero term. (b) 3n + 28 drops the minus: it gives 31, 34, &hellip; a rising sequence. Award the difference mark only.'},
 {'n': '4', 'marks': 5, 'lines': ['(a) ' + b(fx(n['A4']['seq'][3])) + ' ' + T(1),
                                  '(b) difference 3 ' + T(1) + '; ' + b(nth(*n['A4']['nth'])) + ' ' + T(1),
                                  '(c) 3 &times; 50 + 1 = ' + b(fx(n['A4']['p50'])) + ' ' + T(1),
                                  '(d) 3n + 1 = 64, ' + b('pattern ' + fx(n['A4']['p64'])) + ' ' + T(1)],
  'note': '(c) 4 &times; 50 = 200 counts four sticks per square and ignores the shared sides; (c) 4 + 50 &times; 3 = 154 is the off-by-one (pattern 50 is 49 steps from pattern 1).'},
 {'n': '5', 'marks': 3, 'lines': ['(a) 3n + 5 = 100, 3n = 95, n = 31.66&hellip; ' + T(1) + '; ' + b('no') + ', n is not a whole number ' + T(1),
                                  '(b) 3n + 5 = 101, n = 32: ' + b('yes, the 32nd term') + ' ' + T(1)],
  'note': '&ldquo;No&rdquo; without working scores 0 in (a). &ldquo;About the 32nd term&rdquo; for 100 is the misconception this question exists to catch.'},
 {'n': '6', 'marks': 4, 'lines': ['(a) ' + b(fx(n['A6'][0])) + ' ' + T(1), '(b) &minus;5 &minus; 3 = ' + b(fx(n['A6'][1])) + ' ' + T(1),
                                  '(c) (47 + 3) &divide; 5 = ' + b(fx(n['A6'][2])) + ' ' + T(1), '(d) ' + b('x &rarr; 5x &minus; 3') + ' ' + T(1)],
  'note': '(b) &minus;2 comes from &minus;5 + 3. (c) 47 &divide; 5 + 3 = 12.4 undoes the operations in the wrong order.'},
 {'n': '7', 'marks': 3, 'lines': ['(a) outputs rise by 2: &times; 2 ' + T(1) + '; ' + b('x &rarr; ' + nth(*n['A7']['rule'], v='x')) + ' ' + T(1),
                                  '(b) ' + b(fx(n['A7']['at10'])) + ' ' + T(1)],
  'note': 'x &rarr; x + 6 fits the first pair only. Students who check with a second pair never write it.'},
 {'n': '8', 'marks': 4, 'lines': ['(a) ' + b(nth(*n['A8']['rule'])) + ' ' + T(1), '(b) ' + b(fx(n['A8']['r25'])) + ' ' + T(1),
                                  '(c) 2n + 14 = 50, ' + b('row ' + fx(n['A8']['r50'])) + ' ' + T(1),
                                  '(d) ' + b('No') + ': every row has an even number of seats (2n + 14 is even), and 45 is odd ' + T(1)],
  'note': '(b) 16 + 25 &times; 2 = 66 is the off-by-one. (d) also accept solving 2n + 14 = 45 to get n = 15.5 with the conclusion.'},
]
assert n['A8']['has45'] is None

SB = [
 {'n': '1', 'marks': 4, 'lines': ['(a) ' + b(L(n['B1']['a'])) + ' ' + T(1), '(b) ' + b('subtract 6') + ' ' + T(1),
                                  '(c) ' + b('square numbers; 25') + ' ' + T(1), '(d) ' + b('15') + '; add 2, then 3, then 4, &hellip; (one more each time) ' + T(1)],
  'note': '(b) &ldquo;add &minus;6&rdquo; is fine; &ldquo;minus 6n&rdquo; confuses the rule with an nth term. (d) &ldquo;add 5&rdquo; alone, without saying the addition grows, scores 0.'},
 {'n': '2', 'marks': 3, 'lines': ['(a) ' + b(fx(n['B2']['a'][1]) + ', ' + fx(n['B2']['a'][3])) + ' ' + T(1),
                                  '(b) 31 &minus; 13 = 18 over 3 steps: difference 6 ' + T(1) + '; ' + b(fx(n['B2']['b'][0]) + ', ' + fx(n['B2']['b'][2]) + ', ' + fx(n['B2']['b'][3])) + ' ' + T(1)],
  'note': '(b) difference 9 (18 &divide; 2) miscounts the steps from the 2nd to the 5th term: there are three.'},
 {'n': '3', 'marks': 4, 'lines': ['(a) difference 5 ' + T(1) + '; ' + b(nth(*n['B3'][0])) + ' ' + T(1),
                                  '(b) difference &minus;7 ' + T(1) + '; ' + b(nth(*n['B3'][1])) + ' ' + T(1)],
  'note': '(a) 5n + 3 uses the first term. (b) 7n + 33 or 33 &minus; 7n both get the zero term wrong (40 &minus; (&minus;7) = 47).'},
 {'n': '4', 'marks': 5, 'lines': ['(a) ' + b(fx(n['B4']['seq'][4])) + ' ' + T(1), '(b) difference 2 ' + T(1) + '; ' + b(nth(*n['B4']['nth'])) + ' ' + T(1),
                                  '(c) ' + b(fx(n['B4']['p40'])) + ' ' + T(1),
                                  '(d) 2n is even, so 2n + 1 is ' + b('always odd') + '; 50 is even ' + T(1)],
  'note': '(c) 3 &times; 40 = 120 counts every triangle separately. (d) also accept 2n + 1 = 50 gives n = 24.5, not whole.'},
 {'n': '5', 'marks': 4, 'lines': ['(a) 9n &minus; 4 = 140, ' + b('n = ' + fx(n['B5']['t140'])) + ' ' + T(1),
                                  '(b) 9n = 204, n = 22.6&hellip; so ' + b('no') + ' ' + T(1),
                                  '(c) 9n &minus; 4 = 300 gives n = 33.7&hellip; ' + T(1) + '; n = 34, term ' + b(fx(n['B5']['over300'][1])) + ' ' + T(1)],
  'note': '(c) answered &ldquo;34&rdquo; gives the position, not the term: first mark only. Rounding down to 33 gives 293, which is not over 300.'},
 {'n': '6', 'marks': 4, 'lines': ['5 &rarr; ' + b(fx(n['B6'][0])) + ' ' + T(1) + ' &nbsp; &minus;1 &rarr; ' + b(fx(n['B6'][1])) + ' ' + T(1),
                                  b(fx(n['B6'][2])) + ' &rarr; 26 ' + T(1) + ' &nbsp; ' + b(fx(n['B6'][3])) + ' &rarr; &minus;10 ' + T(1)],
  'note': '&minus;1 &rarr; &minus;1 (from 3 &times; &minus;1 = 3) is a sign slip. 26 &divide; 3 + 4 undoes in the wrong order.'},
 {'n': '7', 'marks': 3, 'lines': ['(a) terms ' + L(n['B7']['pts']) + ': difference 3 ' + T(1) + '; ' + b(nth(*n['B7']['nth'])) + ' ' + T(1),
                                  '(b) ' + b('positions are whole numbers') + ': there is no term between, e.g., the 2nd and 3rd ' + T(1)],
  'note': 'Students who read the points as (term, position) get a gradient of &frac13;. Award (b) for any clear statement that n can only be 1, 2, 3, &hellip;'},
 {'n': '8', 'marks': 3, 'lines': ['(a) ' + b(nth(*n['B8']['rule'])) + ' ' + T(1), '(b) ' + b('₹' + fx(n['B8']['w20'])) + ' ' + T(1),
                                  '(c) 45n + 75 = 1000 gives n = 20.5&hellip;: ' + b('week ' + fx(n['B8']['over'][0])) + ' (₹' + fx(n['B8']['over'][1]) + ') ' + T(1)],
  'note': '(a) 45n + 120 uses the week-1 amount as the zero term; it gives ₹165 for week 1. (b) 120 + 20 &times; 45 = ₹1020 is the off-by-one.'},
]

SC = [
 {'n': '1', 'marks': 4, 'lines': ['(a) 35 &divide; 5 = ' + fx(n['C1']['d']) + ' ' + T(1) + '; zero term 23 &minus; 4 &times; 7 = &minus;5: ' + b(nth(n['C1']['d'], n['C1']['c'])) + ' ' + T(1),
                                  '(b) ' + b(fx(n['C1']['t50'])) + ' ' + T(1),
                                  '(c) 7n &minus; 5 = 400, n = 57.8&hellip;: ' + b('no') + ' ' + T(1)],
  'note': 'Difference 35 (treating the 4th and 9th terms as neighbours) is the error this question was built for. A student who checks the 9th term finds it at once.'},
 {'n': '2', 'marks': 3, 'lines': ['(a) ' + b(L(n['C2']['fw'])) + ' ' + T(1),
                                  '(b) undo: + 4 then &divide; 3, three times: 56 &rarr; 20 &rarr; 8 &rarr; ' + b(fx(n['C2']['start'][0])) + ' ' + T(1) + T(1)],
  'note': 'Undoing in the wrong order (&divide; 3 then + 4) gives 56 &divide; 3, which is not whole — the clue. Award 1 for two correct backward steps.'},
 {'n': '3', 'marks': 3, 'lines': ['(a) ' + b(nth(*n['C3']['nth'])) + ' ' + T(1),
                                  '(b) 207 &minus; 7n = 0 gives n = 29.57&hellip; ' + T(1) + '; n = 30, term ' + b(fx(n['C3']['neg'][1])) + ' ' + T(1)],
  'note': 'Answering n = 30 without the term loses the last mark. Rounding down gives the 29th term, 4, which is still positive.'},
 {'n': '4', 'marks': 5, 'lines': ['(a) white tiles ' + L(n['C4']['white'][:3]) + ': difference 2 ' + T(1) + '; ' + b(nth(*n['C4']['wnth'])) + ' ' + T(1),
                                  '(b) ' + b(nth(*n['C4']['tnth'])) + ' (the pattern is 3 rows of n + 2) ' + T(1),
                                  '(c) 2n + 6 = 60, n = 27: ' + b('27 grey tiles') + ' ' + T(1),
                                  '(d) 3n + 6 = 100 gives n = 31.3&hellip;; ' + b('no') + ' (the total is always a multiple of 3; 100 is not) ' + T(1)],
  'note': '(a) 2n + 8 uses the first term (8) where the zero term (6) belongs. (b) 2n + 6 + n is fine if simplified. (c) answered 60 &minus; 6 = 54 forgets to divide by 2.'},
 {'n': '5', 'marks': 4, 'lines': ['(a) 4n is even, so ' + b('4n + 3 is even + odd = odd') + ' ' + T(1),
                                  '(b) 250 is even, ' + b('and every term of P is odd') + ' ' + T(1),
                                  '(c) 6n + 2 = 2(3n + 1) is ' + b('always even') + ' ' + T(1) + '; P is always odd, so ' + b('no number can be in both') + ' ' + T(1)],
  'note': 'Listing a few terms of each and finding no match is evidence, not a proof: award at most 1 in (c). The proof is the odd/even argument.'},
 {'n': '6', 'marks': 4, 'lines': ['(a) (5 &minus; 2) &times; 4 + 1 = ' + b(fx(n['C6'][0])) + ' ' + T(1),
                                  '(b) (33 &minus; 1) &divide; 4 + 2 = ' + b(fx(n['C6'][1])) + ' ' + T(1),
                                  '(c) y = 4(x &minus; 2) + 1 = ' + b('4x &minus; 7') + ' ' + T(1),
                                  '(d) ' + b('x = (y + 7) &divide; 4') + ' (or (y &minus; 1) &divide; 4 + 2) ' + T(1)],
  'note': '(c) y = 4x &minus; 2 + 1 forgets the bracket: it multiplies only the x. This is the most common error on the paper.'},
 {'n': '7', 'marks': 3, 'lines': ['(a) terms ' + L(n['C7']['pts']) + ': difference &minus;2 ' + T(1) + '; ' + b(nth(*n['C7']['nth'])) + ' ' + T(1),
                                  '(b) 11 &minus; 2n = &minus;29, 2n = 40, ' + b('the ' + fx(n['C7']['m29']) + 'th term') + ' ' + T(1)],
  'note': '2n + 11 and 2n + 7 are both sign errors on a falling sequence; a check at n = 1 catches either.'},
 {'n': '8', 'marks': 4, 'lines': ['(a) ' + b(nth(*n['C8']['nth'])) + ' ' + T(1), '(b) ' + b(fx(n['C8']['d10']) + ' litres') + ' ' + T(1),
                                  '(c) 905 &minus; 45n &lt; 200 gives n &gt; 15.6&hellip; ' + T(1) + '; ' + b('day ' + fx(n['C8']['below'][0]) + ', ' + fx(n['C8']['below'][1]) + ' litres') + ' ' + T(1)],
  'note': '(a) 860 &minus; 45n is the off-by-one (it gives 815 for day 1). Follow through in (b) and (c) from their (a).'},
]

SD = [
 {'n': '1', 'marks': 4, 'lines': ['(a) terms 2, x, 2 + x, 2 + 2x ' + T(1) + '; 2 + 2x = 20, ' + b('x = ' + fx(n['D1']['x'][0])) + ' ' + T(1),
                                  '(b) 2, 9, 11, 20, 31, ' + b(fx(n['D1']['s6'])) + ' ' + T(1),
                                  '(c) work back: ' + L(n['D1']['back'][::-1]) + ': first term ' + b(fx(n['D1']['back'][0])) + ' ' + T(1)],
  'note': 'Trial and improvement in (a) earns full marks if correct, but students who set up 2 + 2x = 20 are the ones who can do (c).'},
 {'n': '2', 'marks': 3, 'lines': ['(a) 5n + 4 = 100 &minus; 3n, 8n = 96 ' + T(1) + '; ' + b('n = %s, term %s' % (fx(n['D2']['meet'][0]), fx(n['D2']['val']))) + ' ' + T(1),
                                  '(b) ' + b('n &ge; 13') + ' (from the 13th term on) ' + T(1)],
  'note': '(b) &ldquo;n &gt; 12&rdquo; is equivalent and correct. &ldquo;After 64&rdquo; mixes up the term with the position.'},
 {'n': '3', 'marks': 5, 'lines': ['(a) ' + b(L(n['D3']['common'][:2])) + ' ' + T(1),
                                  '(b) the common numbers go up by 12 (lcm of 3 and 4) ' + T(1) + '; ' + b(nth(*n['D3']['nth'])) + ' ' + T(1),
                                  '(c) 12n &minus; 2 &lt; 500 gives n &le; 41 (490; the 42nd is 502) ' + T(1) + '; ' + b(fx(n['D3']['below500'])) + ' ' + T(1)],
  'note': 'In (a), 4 and 6 (the first terms) or 7 and 10 (terms in the same position) are the two misreadings. Difference 7 (3 + 4) in (b) is the common wrong guess.'},
 {'n': '4', 'marks': 5, 'lines': ['(a) ' + L(n['D4']['seq']) + ': difference 5 ' + T(1) + '; ' + b(nth(*n['D4']['nth'])) + ' ' + T(1),
                                  '(b) 5n + 2 = 100 gives n = 19.6, not whole; ' + b('or every term ends in 2 or 7') + ' ' + T(1),
                                  '(c) (5k + 2) + (5(k + 5) + 2) = 10k + 29 = 99 ' + T(1) + '; ' + b('Arjun %s, Meera %s' % n['D4']['pair'][0]) + ' ' + T(1)],
  'note': '(c) is the working-backwards question. Students who try pairs by hand often find it, but award the method mark only for an equation or a clear systematic search.'},
 {'n': '5', 'marks': 4, 'lines': ['(a) inputs up 4, outputs up 20: ' + b('a = ' + fx(n['D5']['ab'][0][0])) + ' ' + T(1),
                                  '(b) 2 &times; 5 + b = 1: ' + b('b = ' + fx(n['D5']['ab'][0][1])) + ' ' + T(1),
                                  '(c) (66 + 9) &divide; 5 = ' + b(fx(n['D5']['in66'])) + ' ' + T(1),
                                  '(d) 5x &minus; 9 = x, 4x = 9, ' + b('x = 2.25') + ' ' + T(1)],
  'note': 'a = 21 &divide; 6 = 3.5 divides an output by an input. (d) is the fixed point: the input the machine leaves unchanged.'},
 {'n': '6', 'marks': 4, 'lines': ['(a) ' + b(L(n['D6']['t'])) + ' ' + T(1),
                                  '(b) differences ' + L(n['D6']['d']) + ' are ' + b('not equal') + ' ' + T(1),
                                  '(c) ' + b('2n&sup2;') + ' ' + T(1), '(d) ' + b('n&sup2; &minus; 1') + ' ' + T(1)],
  'note': 'This question looks ahead to the next unit. (c) answered 6n &minus; 4 has forced a linear rule onto the first two terms: check it at n = 3 (14, not 18).'},
 {'n': '7', 'marks': 5, 'lines': ['(a) n + 3 gives 4, 5, 6 &mdash; it goes up by 1, not 3; the difference must multiply n ' + T(1) + '; ' + b(nth(*n['D7']['k'])) + ' ' + T(1),
                                  '(b) from the 3rd to the 6th term is 3 steps, so d = 15 &divide; 3 = 5 ' + T(1) + '; ' + b(nth(n['D7']['a_d'], n['D7']['a_c'])) + ' ' + T(1),
                                  '(c) ' + b('substitute n = 6 into her formula') + ': 15 &times; 6 &minus; 31 = 59, not 29 ' + T(1)],
  'note': 'Students who can explain someone else&rsquo;s error rarely repeat it. If (c) is blank, they do not yet have the habit of checking a formula with a term they were given.'},
]
SCHEMES = [('Paper A &mdash; Medium', SA), ('Paper B &mdash; Medium', SB), ('Paper C &mdash; Hard', SC), ('Paper D &mdash; Hard', SD)]

# =====================================================================================================
# 6. Verification — runs on every build
# =====================================================================================================
def _verify():
    # -- 1. answers against hand-expected values (the hand values were derived independently, then compared)
    assert n['A1'] == dict(a=[33, 40], c=48, d=[13, 21])
    assert n['A2'] == dict(first3=[1, 5, 9], t20=77)
    assert n['A3'] == ((4, 2), (-3, 28))
    assert n['A4'] == dict(seq=[4, 7, 10, 13], nth=(3, 1), p50=151, p64=21)
    assert n['A5'] == dict(n100=Fr(95, 3), in100=None, n101=32) and n['A5']['n100'].denominator != 1
    assert n['A6'] == (17, -8, 10)
    assert n['A7'] == dict(rule=(2, 5), at10=25) and 1 + 6 == 7 and 2 + 6 != 9
    assert n['A8'] == dict(rule=(2, 14), r25=64, r50=18, has45=None) and 16 + 25 * 2 == 66
    assert n['B1'] == dict(a=[17, 11], sq=25, tri=[1, 3, 6, 10, 15]) and diffs([1, 3, 6, 10, 15]) == [2, 3, 4, 5]
    assert n['B2']['a'] == [4, 11, 18, 25] and n['B2']['b'] == [7, 13, 19, 25, 31]
    assert n['B3'] == ((5, -2), (-7, 47))
    assert n['B4'] == dict(seq=[3, 5, 7, 9, 11], nth=(2, 1), p40=81, has50=None)
    assert n['B5'] == dict(t140=16, in200=None, n200=Fr(68, 3), over300=(34, 302)) and lin(9, -4)(33) == 293
    assert n['B6'] == (11, -7, 10, -2)
    assert n['B7'] == dict(pts=[2, 5, 8, 11, 14], nth=(3, -1))
    assert n['B8'] == dict(rule=(45, 75), w20=975, over=(21, 1020)) and Fr(925, 45) > 20 and 120 + 20 * 45 == 1020
    assert n['C1'] == dict(d=7, c=-5, t50=345, in400=None, n400=Fr(405, 7))
    assert n['C2'] == dict(fw=[5, 11, 29], start=[4]) and [4, 8, 20, 56] == [4, rC(4), rC(rC(4)), rC(rC(rC(4)))]
    assert Fr(56, 3).denominator != 1                                    # the wrong-order undo is visibly not whole
    assert n['C3'] == dict(nth=(-7, 207), neg=(30, -3)) and lin(-7, 207)(29) == 4
    assert n['C4'] == dict(white=[8, 10, 12, 14], total=[9, 12, 15], wnth=(2, 6), tnth=(3, 6), w60=27, t100=None)
    assert n['C5'] == dict(odd=True, even=True, common=[])
    assert n['C6'] == (13, 10, (4, -7)) and all(Fr(mC(x) + 7, 4) == x for x in range(-9, 10))
    assert n['C7'] == dict(pts=[9, 7, 5, 3, 1], nth=(-2, 11), m29=20)
    assert n['C8'] == dict(nth=(-45, 905), d10=455, below=(16, 185)) and fC8(15) == 230
    assert n['D1'] == dict(x=[9], s6=51, back=[5, 10, 15, 25, 40, 65]) and fib(5, 10, 6) == [5, 10, 15, 25, 40, 65]
    assert n['D2'] == dict(meet=[12], bigger=[13, 14, 15], val=64) and lin(5, 4)(12) == lin(-3, 100)(12)
    assert n['D3']['common'][:3] == [10, 22, 34] and n['D3']['nth'] == (12, -2) and n['D3']['below500'] == 41
    assert all(n['D3']['common'][i] == 12 * (i + 1) - 2 for i in range(len(n['D3']['common'])))
    assert n['D4'] == dict(seq=[7, 12, 17], nth=(5, 2), has100=None, pair=[(7, 12)]) and 37 + 62 == 99
    assert n['D5'] == dict(ab=[(5, -9)], in66=15, fixed=Fr(9, 4)) and 5 * Fr(9, 4) - 9 == Fr(9, 4)
    assert n['D6'] == dict(t=[5, 8, 13, 20], d=[3, 5, 7])
    assert [2 * k * k for k in range(1, 6)] == [2, 8, 18, 32, 50] and [k * k - 1 for k in range(1, 6)] == [0, 3, 8, 15, 24]
    assert 6 * 3 - 4 != 18                                                    # the forced-linear wrong answer to D6(c)
    assert n['D7'] == dict(k=(3, 2), kwrong=[4, 5, 6], a_d=5, a_wrong6=59, a_c=-1)
    assert 15 * 3 - 31 == 14 and lin(5, -1)(3) == 14 and lin(5, -1)(6) == 29   # Anaya's formula fits one term, fails the other
    # scheme-text arithmetic
    assert 41 - 3 == 38 and 5 * 20 + 3 != 517 and 4 * 50 == 200 and 4 + 50 * 3 == 154 and 2 * 1 + 8 == 10 != 8 and 3 * 40 == 120 and Fr(21, 6) == Fr(7, 2)
    assert 23 - 4 * 7 == -5 and Fr(1000 - 75, 45) < 21 and Fr(300 + 4, 9) > 33
    # -- 2. figures: drawn sticks/tiles are the counts the schemes use
    assert [sticks('squares', k) for k in (1, 2, 3)] == [4, 7, 10] and G['A4'].kind == 'squares'
    assert [sticks('triangles', k) for k in (1, 2, 3)] == [3, 5, 7] and G['B4'].kind == 'triangles'
    assert [sticks('grid2', k) for k in (1, 2, 3)] == [7, 12, 17] and G['D4'].kind == 'grid2'
    assert [len(tiles(k)[0]) for k in (1, 2, 3)] == [1, 2, 3] and G['C4'].kind == 'tiles'
    for g, key in ((G['B7'], 'B7'), (G['C7'], 'C7')):
        assert [p[1] for p in g.pts] == N[key]['pts']
        assert all(g.y0 <= y <= g.y1 and Fr(y - g.y0) / g.ys == int(Fr(y - g.y0) / g.ys) for _, y in g.pts)   # on grid lines
    for fig in (G['A4'], G['B4'], G['C4'], G['D4']):
        assert fig.width < AVAIL - 30, fig.kind
    # -- 3. marks
    for code, spec in SPECS:
        qs = spec['questions']
        assert sum(q['marks'] for q in qs) == spec['marks'] == 30, (code, sum(q['marks'] for q in qs))
        assert sum(1 for q in qs if q.get('section')) == 3, code
        for i, q in enumerate(qs, 1):
            if q.get('parts'):
                assert sum(p['marks'] for p in q['parts']) == q['marks'], (code, i)
    for (title, sc), (code, spec) in zip(SCHEMES, SPECS):
        assert len(sc) == len(spec['questions']), code
        for s_, q in zip(sc, spec['questions']):
            assert s_['marks'] == q['marks'], (code, s_['n'])
            tags = sum(int(t) for line in s_['lines'] for t in re.findall(r'<b>\[(\d)\]</b>', line))
            assert tags == s_['marks'], (code, s_['n'], tags)
            assert s_.get('note'), (code, s_['n'])
    # -- 4. house conventions
    assert 'nth term = difference' in ' '.join(INSTR_MED) and 'nth term = difference' not in ' '.join(INSTR_HARD)
    assert any('may not have seen before' in i for i in INSTR_HARD)
    last = D['questions'][-1]
    assert 'Two students' in last['text'] and 'Kabir' in last['parts'][0]['text'] and 'Anaya' in last['parts'][1]['text']

def main():
    _verify()
    files = []
    for code, spec in SPECS:
        p = os.path.join(OUT, 'maths-sequences-paper-%s.pdf' % code)
        build_paper2(spec, p); files.append(p)
    p = os.path.join(OUT, 'maths-sequences-answers.pdf')
    build_scheme2([{'title': t, 'meta': '30 marks', 'questions': sc} for t, sc in SCHEMES], p, {
        'eyebrow': EYEBROW, 'title': TOPIC + ' &mdash; Mark schemes', 'meta': 'Papers A to D · 30 marks each · tutor copy',
        'intro': 'Marks in square brackets show how each total is split. Marks on this topic go to a short list of habits: writing '
                 'n + d instead of dn, using the first term instead of the zero term, dropping the minus on a falling sequence, '
                 'treating two far-apart terms as neighbours, saying &ldquo;about the 32nd term&rdquo; when n is not whole, rounding '
                 'the wrong way for &ldquo;first term over&rdquo;, and undoing a function machine in the wrong order. Each note names '
                 'the error that question was built to catch. Every number here was computed by tools/papers/maths_sequences.py, and '
                 'every drawn pattern was counted from the same edge list the scheme uses.',
        'footer': 'Mark schemes · ' + TOPIC})
    files.append(p)
    print('verify ok'); print('\n'.join(files))

if __name__ == '__main__':
    main()
