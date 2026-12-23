#!/usr/bin/env python3
"""v4.1b Post-Registration PDF generator. Reads the registered outputs written by
run_v41b_prereg.py (seeds 700-799, calibration 800-849) and the published v4.0c pilot output.
No simulation is run here; the descriptive quantities in section 4 are computed from the
registered template file."""
import os, io, json, csv, hashlib, collections
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                HRFlowable, KeepTogether, Image as RLImage)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

_DIR = os.path.dirname(os.path.abspath(__file__))
DOI = '10.5281/zenodo.25548836'
PRE = '10.5281/zenodo.25436040'
V41_POST = '10.5281/zenodo.25388157'
V41_PRE = '10.5281/zenodo.25194501'
V40C = '10.5281/zenodo.25236454'
V40B_POST = '10.5281/zenodo.25177633'
DATE = '2026-12-23'
AUTHOR = 'Won Shik Paik'
PRE_PDF = ('ALP-ttbar_Toy-MC_v4.1b_Pre-Registration_Near-Far-Material-Categories-in-Joint-Dielectron-Mass-Fit-in-'
           'Simplified-LHCb-VELO-Geometry-Follow-up-of-v4.0c-Pilot_2026-12-20.pdf')

R = json.load(open(os.path.join(_DIR, 'v41b_prereg_results.json')))
A = R['analysis']; C = A['conditions']; VAR = A['variations']; FL = A['floors']; BT = A['bootstrap']
PRED = {p['id']: p for p in R['predictions']}
VERDICT = R['overall_verdict']
PILOT = json.load(open(os.path.join(_DIR, 'v40c_pilot_results.json')))
PC = PILOT['comparisons']
UL1, UL2 = PC['one_full_cut']['expected_ul'], PC['two_full_cut']['expected_ul']
RP = UL2 / UL1
MD5 = {f: hashlib.md5(open(os.path.join(_DIR, f), 'rb').read()).hexdigest()
       for f in ('v41b_prereg_results.json', 'v41b_prereg_templates.csv', 'v41b_prereg_prediction_scorecard.csv',
                 'v41b_registered_closure.json', 'run_v41b_prereg.py', PRE_PDF)}
CT = {k: collections.Counter(v[k] for v in A['calibration_t'].values()) for k in C}
ROWS = list(csv.DictReader(open(os.path.join(_DIR, 'v41b_prereg_templates.csv'))))


def avg_b(v, x):
    b = np.zeros((2, 7))
    for q in ROWS:
        if q['variant'] == v and q['x'] == str(x) and q['quantity'] == 'b_cut':
            b[0 if q['category'] == 'near' else 1] += np.array([float(q[f'bin{k}']) for k in range(7)])
    return b / 100


NFLOOR = {(v, x): int((avg_b(v, x) < 0.05).sum()) for v in ('L0', 'L1') for x in (0, 100)}
D0 = np.array(BT['L0,0']['draws']); D1 = np.array(BT['L0,100']['draws'])
R0, R0X, R10, R1X = (C[k]['R_cat'] for k in ('L0,0', 'L0,100', 'L1,0', 'L1,100'))
# ── styles (as v4.0) ──
for name, path in [('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
                   ('DejaVu-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                   ('DejaVu-Italic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'),
                   ('DejaVu-BoldItalic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name, path))
registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu-Italic', boldItalic='DejaVu-BoldItalic')
FONT, FONTB, FONTI = 'DejaVu', 'DejaVu-Bold', 'DejaVu-Italic'
BLUE = HexColor('#2c5f8a'); GREY = HexColor('#888888'); LTGREY = HexColor('#dddddd')
WHITE = HexColor('#ffffff'); LTYELLOW = HexColor('#fff8e1'); LTGREEN = HexColor('#e8f5e9')
sTitle = ParagraphStyle('T', fontName=FONTB, fontSize=16, leading=20, textColor=BLUE, alignment=TA_CENTER, spaceAfter=4*mm)
sSub = ParagraphStyle('S', fontName=FONT, fontSize=10, leading=13, textColor=GREY, alignment=TA_CENTER, spaceAfter=6*mm)
sSubMain = ParagraphStyle('SM', parent=sSub, fontSize=11, textColor=BLUE)
sH1 = ParagraphStyle('H1', fontName=FONTB, fontSize=13, leading=16, textColor=BLUE, spaceBefore=7*mm, spaceAfter=3*mm, keepWithNext=1)
sH2 = ParagraphStyle('H2', fontName=FONTB, fontSize=11, leading=14, textColor=BLUE, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=1)
sBody = ParagraphStyle('B', fontName=FONT, fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=2*mm)
sBullet = ParagraphStyle('Bu', parent=sBody, leftIndent=6*mm, firstLineIndent=-3*mm, spaceAfter=1.5*mm)
sCap = ParagraphStyle('C', fontName=FONTI, fontSize=8, leading=10, textColor=GREY, spaceAfter=3*mm, alignment=TA_JUSTIFY)
sFoot = ParagraphStyle('F', fontName=FONTI, fontSize=7.5, leading=10, textColor=GREY, alignment=TA_CENTER, spaceBefore=3*mm)
sBox = ParagraphStyle('Bx', parent=sBody, backColor=LTYELLOW, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sGreen = ParagraphStyle('G', parent=sBody, backColor=LTGREEN, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sTH = ParagraphStyle('TH', fontName=FONTB, fontSize=8, leading=10, textColor=WHITE)
sTD = ParagraphStyle('TD', fontName=FONT, fontSize=8, leading=10, alignment=TA_CENTER)
sTDL = ParagraphStyle('TDL', fontName=FONT, fontSize=8, leading=10, alignment=TA_LEFT)
sTDB = ParagraphStyle('TDB', fontName=FONTB, fontSize=8, leading=10, alignment=TA_CENTER)
lp, ffit, epss = "λ<sub>pos</sub>", "f<sub>fit</sub>", "ε*"
ULf, UL2, ell = "UL<sub>full</sub>", "UL<sub>2s</sub>", "ℓ"
t1ho, rhoho, ffho, e1ho = "t<sub>1</sub><super>ho</super>", "ρ<super>ho</super>", "f<sub>fit</sub><super>ho</super>", "ε<sub>1</sub><super>ho</super>"
X0 = "X/X<sub>0</sub>"
nb, nf = "N<sub>conv</sub>", "N<sub>fit</sub>"


def P(t, s=sBody):
    return Paragraph(t, s)


def H(c):
    return [P(x, sTH) for x in c]


def table(h, rows, w):
    t = Table([h] + rows, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BLUE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('GRID', (0, 0), (-1, -1), 0.4, LTGREY),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, HexColor('#f7f9fc')]),
                           ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t


def pc(v, d=2):
    return f"{(v - 1) * 100:+.{d}f}%"



Rc = "R<sub>cat</sub>"
ULs, ULj = "UL<sub>single</sub>", "UL<sub>joint</sub>"
sz = "σ<sub>z</sub>"
C1c, C2c, C3c, CG = '#257de0', '#f47230', '#00b894', '#666666'


def fig():
    fig, ax = plt.subplots(1, 2, figsize=(7.4, 2.9), dpi=200, gridspec_kw=dict(width_ratios=[1.35, 1]))
    a = ax[0]
    labs, vals, cols = [], [], []
    for k, l in (('L0,0', 'L0, x=0'), ('L0,100', 'L0, x=100'), ('L1,0', 'L1, x=0'), ('L1,100', 'L1, x=100')):
        labs.append(l); vals.append(C[k]['R_cat']); cols.append(C1c)
    for k, l in (('norm_up', 'norm +20%'), ('norm_down', 'norm −20%'), ('slope_up', 'slope +'), ('slope_down', 'slope −'),
                 ('near_to_far', 'near→far'), ('far_to_near', 'far→near')):
        labs.append(l); vals.append(VAR[k]['R_cat']); cols.append(C2c)
    for k, l in (('0.02', 'floor 0.02'), ('0.1', 'floor 0.10')):
        labs.append(l); vals.append(FL[k]['R_cat']); cols.append(C3c)
    y = np.arange(len(labs))[::-1]
    a.scatter(vals, y, c=cols, s=18, zorder=3)
    for yy, k in ((y[0], 'L0,0'), (y[1], 'L0,100')):
        a.hlines(yy, BT[k]['lo95'], BT[k]['hi95'], color=C1c, lw=1.2)
        a.vlines([BT[k]['lo95'], BT[k]['hi95']], yy - 0.2, yy + 0.2, color=C1c, lw=1)
    a.axvline(1, color=CG, lw=0.8, ls=':'); a.axvline(RP, color=CG, lw=0.8, ls='--')
    a.text(RP - 0.004, len(labs) - 0.3, 'pilot', fontsize=5.5, ha='right', color='#191919')
    a.set_yticks(y); a.set_yticklabels(labs, fontsize=6)
    a.set_xlabel(r'$R_{cat}=UL_{joint}/UL_{single}$ (below 1: categories help)', fontsize=7)
    a.set_title('(a) registered cells (blue), L0 x=0 scenarios (orange), floors (green)', fontsize=6.5, loc='left')
    a.tick_params(labelsize=6)
    a = ax[1]
    bins = np.linspace(0.75, 1.05, 31)
    a.hist(D0, bins=bins, color=C1c, alpha=0.75, label='L0, x = 0')
    a.hist(D1, bins=bins, color=C2c, alpha=0.65, label='L0, x = 100')
    a.axvline(R0, color=C1c, lw=1.2); a.axvline(R0X, color=C2c, lw=1.2); a.axvline(1, color=CG, lw=0.8, ls=':')
    a.set_xlabel(r'bootstrap $R_{cat}$ (200 replicates)', fontsize=7); a.set_ylabel('replicates', fontsize=7)
    a.set_title('(b) paired bootstrap; lines: point values', fontsize=6.5, loc='left')
    a.legend(fontsize=5.5, frameon=False, loc='upper left'); a.tick_params(labelsize=6)
    for b_ in ax:
        for s in ('top', 'right'):
            b_.spines[s].set_visible(False)
    fig.tight_layout()
    bb = io.BytesIO(); fig.savefig(bb, format='png'); plt.close(fig); bb.seek(0)
    return bb


OUT = os.path.join(_DIR, 'ALP-ttbar_Toy-MC_v4.1b_Post-Registration_Near-Far-Material-Categories-in-Joint-Dielectron-'
                   f'Mass-Fit-in-Simplified-LHCb-VELO-Geometry-Follow-up-of-v4.0c-Pilot-Results_{DATE}.pdf')
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                        title='ALP-ttbar Toy MC v4.1b Post-Registration', author=AUTHOR)
S = []
S.append(P("ALP → e<super>+</super>e<super>−</super> Toy MC v4.1b — Post-Registration", sTitle))
S.append(P("Near/Far Material Categories in a Joint Dielectron Mass Fit in a Simplified LHCb VELO Geometry "
           "(Follow-up of the v4.0c Pilot) — Results", sSubMain))
S.append(P(f"{AUTHOR} (Independent Researcher, Auckland, New Zealand)&nbsp;&nbsp;|&nbsp;&nbsp;DOI: {DOI}"
           f"&nbsp;&nbsp;|&nbsp;&nbsp;{DATE}<br/>Pre-registration: DOI {PRE}", sSub))
S.append(HRFlowable(width="100%", thickness=0.5, color=GREY)); S.append(Spacer(1, 4*mm))

S.append(P("1. Abstract", sH1))
S.append(P(
    f"The exploratory v4.0c pilot (DOI {V40C}) found that fitting the dielectron mass separately for candidates near and "
    f"far from material, after the full material-tag cut, gave an expected-limit indicator {(1 - RP) * 100:.1f}% lower "
    f"than a single spectrum on eight seeds. The v4.1b pre-registration (DOI {PRE}) tested this on 100 new seeds "
    f"(700–799) with the cut fixed on 50 calibration seeds (800–849), a paired bootstrap, six shared background "
    f"scenarios, a pile-up overlay and two fit-term variants. All gates passed; the pilot was reproduced exactly before "
    f"any new seed was run. The joint fit gives {Rc} = {R0:.4f} (bootstrap 95% interval "
    f"[{BT['L0,0']['lo95']:.4f}, {BT['L0,0']['hi95']:.4f}]): a {(1 - R0) * 100:.1f}% lower indicator, half the pilot's "
    f"gain but within the registered margin. All six background scenarios keep {Rc} below 1 "
    f"({min(v['R_cat'] for v in VAR.values()):.3f}–{max(v['R_cat'] for v in VAR.values()):.3f}), and at overlay x = 100 "
    f"the gain is larger ({Rc} = {R0X:.4f}, bootstrap interval [{BT['L0,100']['lo95']:.4f}, {BT['L0,100']['hi95']:.4f}], "
    f"which lies entirely below 1)."))
S.append(P(
    f"<b>Verdict: {VERDICT}</b> — C1 (primary), C2, C3 and C4 confirmed; S2 and D1 confirmed; S1 refuted. "
    f"<b>Main caveat:</b> after the cut the toy keeps only {C['L0,0']['B_raw_total']:.2f} background events in 14 bins, "
    f"and {NFLOOR[('L0', 0)]} of the 14 bins lie below the registered floor of 0.05. With a floor of 0.02 the gain "
    f"vanishes ({Rc} = {FL['0.02']['R_cat']:.4f}); with 0.10 it is {FL['0.1']['R_cat']:.4f}. The x = 0 result is "
    f"therefore a statement about the toy's floored model, not about the category split alone. The x = 100 result, "
    f"where only {NFLOOR[('L0', 100)]} bin is floored, depends much less on this choice.", sGreen))

S.append(P("Notation", sH2))
nt = [["near, far", f"near if the reconstructed z lies within the band half-width + 2{sz} of any band centre"],
      ["single, joint", "one summed mass spectrum (7 bins); near and far fitted together (2 × 7 bins)"],
      ["UL", "the pilot's expected-limit indicator, a multiplier on the toy signal normalisation (lower is better); "
             "not an analysis limit"],
      [Rc, f"{ULj}/{ULs} for the same candidates; below 1 the categories help"],
      ["R<sub>pilot</sub>", f"{RP:.10f} (v4.0c)"],
      ["L0, L1", "fit term as published; longitudinal term removed (v4.1)"],
      ["x", "pile-up overlay strength of the toy (0 or 100)"],
      ["floor", "minimum expected background per bin, 0.05 as registered; 0.02 and 0.10 reported without prediction"],
      ["B<sub>raw</sub>", "seed-averaged background after the cut, before the floor"]]
S.append(table(H(["Symbol", "Meaning"]), [[P(a, sTDB), P(b, sTDL)] for a, b in nt], [30*mm, 140*mm]))

S.append(P("2. Registration and Execution", sH1))
g = R['gates']
rows = [["Pre-registration", f"DOI {PRE}, published 2026-12-22; PDF md5 {MD5[PRE_PDF]}; archive md5 "
                             "bd43517f37eb1f568cbf47fc3f706699"],
        ["Registered runner", f"run_v41b_prereg.py md5 {MD5['run_v41b_prereg.py']} (as archived)"],
        ["Run", f"started 2026-12-21 12:06 UTC (2026-12-22 01:06 NZDT, after publication); runtime "
                f"{R['runtime_s']:.0f} s on 2 cores; Python {R['environment']['python']}, NumPy "
                f"{R['environment']['numpy']}, SciPy {R['environment']['scipy']}"],
        ["Seeds", "G0: 450–457, 460 (pilot); G0b: 500–509; calibration 800–849; evaluation 700–799"],
        ["Outputs (md5)", f"results.json {MD5['v41b_prereg_results.json']}; templates.csv "
                          f"{MD5['v41b_prereg_templates.csv']}; scorecard.csv {MD5['v41b_prereg_prediction_scorecard.csv']}; "
                          f"registered_closure.json {MD5['v41b_registered_closure.json']}"],
        ["Deviations", "none: no code, margin, seed or prediction was changed after publication; the pre-registration "
                       "package in this record is byte-identical to its archive"]]
S.append(table(H(["Item", "Value"]), [[P(a, sTDL), P(b, sTDL)] for a, b in rows], [34*mm, 136*mm]))
S.append(P(
    f"<b>Gates.</b> G0 PASS: the three pilot values reproduced with relative deviation {g['g0']['max_rel_deviation']:g}. "
    f"G0b PASS: {g['g0b']['n_values']} published v4.1 values, {g['g0b']['n_mismatches']} mismatches. G1 PASS: seeds "
    f"disjoint, thresholds defined, worker state and L0 identity, subset and finiteness, completeness. No root search "
    f"failed (bootstrap failures {BT['L0,0']['n_failed']} and {BT['L0,100']['n_failed']} of 200). "
    f"<b>Calibrated cuts</b> (lower median of 50): L0 λ ≥ {C['L0,0']['threshold']:g} at x = 0 (49 of 50 seeds chose 9) and "
    f"λ ≥ {C['L0,100']['threshold']:g} at x = 100 (43 of 50 chose 8); L1 λ ≥ 3 at both (50 of 50)."))

S.append(P("3. Results", sH1))
rows = []
for k, l in (('L0,0', 'L0, x = 0'), ('L0,100', 'L0, x = 100'), ('L1,0', 'L1, x = 0'), ('L1,100', 'L1, x = 100')):
    c = C[k]
    rows.append([P(l, sTDB), P(f"{c['threshold']:g}", sTD), P(f"{c['S_near']:.1f}", sTD), P(f"{c['S_far']:.1f}", sTD),
                 P(f"{c['B_near_raw']:.3f}", sTD), P(f"{c['B_far_raw']:.3f}", sTD), P(f"{c['B_floored_total']:.3f}", sTD),
                 P(f"{c['UL_single'] * 1e3:.3f}", sTD), P(f"{c['UL_joint'] * 1e3:.3f}", sTD), P(f"{c['R_cat']:.4f}", sTDB),
                 P(f"{c['R_released']:.2f}", sTD)])
S.append(table(H(["Cell", "t", "S near", "S far", "B<sub>raw</sub> near", "B<sub>raw</sub> far", "B floored",
                  f"{ULs} ×10<super>3</super>", f"{ULj} ×10<super>3</super>", Rc, "released/cut"]), rows,
               [21*mm, 7*mm, 13*mm, 13*mm, 15*mm, 14*mm, 15*mm, 17*mm, 17*mm, 20*mm, 18*mm]))
S.append(P("Table 1. Seed-averaged templates over 700–799. B floored is the total expected background after the 0.05 "
           "floor, the same for the single and the joint fit by construction. The last column is "
           "UL<sub>joint</sub>(no full-tag cut)/UL<sub>joint</sub>(cut).", sCap))
S.append(RLImage(fig(), width=170*mm, height=170*mm * 2.9 / 7.4))
S.append(P("Figure 1. (a) R<sub>cat</sub> in the four registered cells with the paired-bootstrap 95% intervals for the "
           "two L0 cells, the six shared background scenarios (L0, x = 0) and the two floor values; dotted line 1, "
           "dashed line the pilot value. (b) Bootstrap distributions of R<sub>cat</sub> with the point values.", sCap))

S.append(P("3.1 Prediction Scorecard", sH2))


def fmt(v):
    if isinstance(v, list):
        return ", ".join(f"{t:.4f}" for t in v)
    return "–" if v is None else f"{v:.4f}"


rows = [[P(p['id'], sTDB), P(p['tier'], ParagraphStyle('ti', parent=sTD, fontSize=7)),
         P(p['criterion'].replace('<', '&lt;').replace('>', '&gt;'), sTDL),
         P(fmt(p['value']), sTDL), P(p['status'], ParagraphStyle('st', parent=sTDB, fontSize=7))] for p in R['predictions']]
S.append(table(H(["ID", "Tier", "Criterion", "Value(s)", "Status"]), rows, [9*mm, 21*mm, 58*mm, 55*mm, 27*mm]))
S.append(P("Table 2. The registered scorecard (v41b_prereg_prediction_scorecard.csv), values as written by the runner. "
           "C1 lists R<sub>cat</sub> and the bootstrap upper bound; C2 lists R<sub>cat</sub>, R<sub>pilot</sub> and their "
           "difference; C3 lists the scenarios norm +, norm −, slope +, slope −, near→far, far→near; S1 lists L1 and L0.",
           sCap))

S.append(P("4. Interpretation", sH1))
for t in [
    f"<b>C1, C2 — the gain replicates, at half the size.</b> {Rc} = {R0:.4f} against the pilot's {RP:.4f}; the "
    f"difference {abs(R0 - RP):.4f} is inside the 0.05 margin. The mix of signal and background in the two categories "
    f"is close to the pilot's (signal {C['L0,0']['S_near']:.1f} near, {C['L0,0']['S_far']:.1f} far; raw background "
    f"{C['L0,0']['B_near_raw']:.2f} near, {C['L0,0']['B_far_raw']:.2f} far, against 48.6, 485.5, 0.49 and 0.19 in the "
    f"pilot). Eight seeds gave a gain that 100 seeds halve; a smaller gain on a larger sample is the usual pattern when "
    f"an exploratory value is followed up.",
    f"<b>The floor dominates at x = 0.</b> After the cut the averaged background is {C['L0,0']['B_raw_total']:.2f} "
    f"events, and {NFLOOR[('L0', 0)]} of the 14 near/far bins are below 0.05. The floor raises the total from "
    f"{C['L0,0']['B_raw_total']:.3f} to {C['L0,0']['B_floored_total']:.3f} and, in the joint fit, adds the same amount "
    f"to every sparse far bin. How much the split helps then depends on the floor: {Rc} = {FL['0.02']['R_cat']:.4f} "
    f"at 0.02, {R0:.4f} at 0.05 and {FL['0.1']['R_cat']:.4f} at 0.10. The registered result stands, but it is a "
    f"property of the floored model; a background model fitted to a much larger conversion sample, not a floor, is "
    f"needed before the x = 0 gain can be read as information carried by the categories.",
    f"<b>C4, S2 — the overlay result is the stronger one.</b> At x = 100 the background after the cut is "
    f"{C['L0,100']['B_raw_total']:.2f}, only {NFLOOR[('L0', 100)]} bin is floored, and the joint fit lowers the "
    f"indicator by {(1 - R0X) * 100:.1f}% at the point value; the bootstrap range corresponds to about 8–18%, a seed-resampling range of the toy indicator, not a confidence interval on detector sensitivity. Here the near "
    f"category carries {C['L0,100']['B_near_raw'] / C['L0,100']['B_raw_total'] * 100:.0f}% of the background and "
    f"{C['L0,100']['S_near'] / (C['L0,100']['S_near'] + C['L0,100']['S_far']) * 100:.0f}% of the signal, so the split "
    f"separates real background from signal rather than the floor.",
    f"<b>C3 — shared variations.</b> All six scenarios keep {Rc} below 1. Raising the background by 20% helps the "
    f"split ({VAR['norm_up']['R_cat']:.4f}), while lowering it leaves the ratio about unchanged "
    f"({VAR['norm_down']['R_cat']:.4f}, because the floor then takes over more bins); together with the floor study "
    f"this suggests that, in the toy, the category gain is larger when more background survives. The migrations stay below 1 "
    f"in both directions.",
    f"<b>S1 refuted — L1 is set by the floor.</b> With L1 the cut leaves no background in any seed "
    f"(B<sub>raw</sub> = {C['L1,0']['B_raw_total']:.2f}), so every bin is the floor and the two fits differ only through "
    f"the signal shape: {Rc}(L1) = {R10:.4f}, below L0. The pre-registration expected less to separate; with an "
    f"all-floor background the joint fit still gains from the signal's near/far shape. This is a statement about the "
    f"floor rule, not about the material information.",
    f"<b>D1 — the cut stays essential.</b> Releasing the full-tag cut makes the joint limit {C['L0,0']['R_released']:.2f} "
    f"times worse at x = 0 ({C['L0,100']['R_released']:.2f} at x = 100), as in the pilot (2.06): the categories add to "
    f"the tag, they do not replace it.",
    f"<b>Bootstrap.</b> The draws are not centred on the point value, and the offset has opposite signs in the two "
    f"overlay settings. At x = 0 the draws lie mostly <i>below</i> the point value: median {np.median(D0):.4f}, "
    f"{(D0 < R0).mean() * 100:.0f}% of the draws below {R0:.4f}. At x = 100 they lie mostly <i>above</i> it: median "
    f"{np.median(D1):.4f}, {(D1 > R0X).mean() * 100:.0f}% of the draws above {R0X:.4f}, so the point value falls just "
    f"below its own interval [{BT['L0,100']['lo95']:.4f}, {BT['L0,100']['hi95']:.4f}]. Resampling seeds with repetition "
    f"makes the averaged background lumpier, and the ratio responds non-linearly to it; the sign of the effect depends "
    f"on how many bins are floored. C1 and S2 use the upper bound and C4 the point value, all below 1, so no verdict "
    f"depends on this. The interval is read as a stability check, not as a calibrated confidence interval, and the "
    f"x = 100 gain is quoted as the point value ({(1 - R0X) * 100:.1f}%) together with the bootstrap range (about 8–18%), "
    f"kept separate.",
]:
    S.append(P(t, sBody))

S.append(P("5. Possible Implications", sH1))
for t in [
    "• <b>Categories after a material tag.</b> In this toy, candidates that survive the tag still carry information in "
    "where they are, and a joint near/far fit uses it: robustly at a non-zero overlay, and at the floor's mercy when "
    "almost no background is left. This is the toy's version of the rare-decay practice of keeping regions of different "
    "background level in separate categories [L2, S1] instead of tightening the cut further [V3, L1].",
    "• <b>Background modelling matters more than the split.</b> When the selected background is a fraction of an event "
    "per bin, the result depends on how empty bins are modelled. A real analysis would take the shape from a large "
    "control sample and float its normalisation; in the toy the next step is to generate enough conversions to fill "
    "the bins, rather than to choose a floor.",
    "• <b>Pile-up.</b> In the present toy the category gain is larger at x = 100 than at x = 0; the overlay "
    "leaves more background after the cut. Only two overlay settings were run, so this is not a measured trend with "
    "pile-up; whether the gain keeps growing in busier environments would need a scan in x.",
    "• <b>Resolution.</b> The near window is ± (half-width + 2σ<sub>z</sub>). With VELO-like σ<sub>z</sub> (v4.2) the "
    "window narrows by construction; the categories may become purer, but this has not been tested. Whether the gain "
    "then rises or falls is an open question for v4.2.",
    "• <b>Pre-registration practice.</b> Fixing a floor without registering its sensitivity would have hidden the "
    "main caveat; reporting floors 0.02 and 0.10 without prediction is what exposed it. For the next study, the "
    "background model itself, not only a sensitivity, should be fixed in advance.",
    "• <b>Scope.</b> All of these are statements about a toy model; they motivate questions for full simulation but "
    "are not sensitivity predictions for LHCb or FCC-ee.",
]:
    S.append(P(t, sBullet))

S.append(P("6. Interpretive Limits", sH1))
for t in [
    "• One-dimensional line of flight at η = 2; conversions as the only background; the earlier toy's σ<sub>z</sub> "
    "(~1 mm) and field.",
    "• The UL is the pilot's indicator with fixed, seed-averaged templates and a 0.05 floor; it is not an analysis "
    "limit. The x = 0 result depends on the floor (§4).",
    "• The background scenarios are fixed alternatives of one size, not profiled nuisance parameters.",
    "• The bootstrap reflects the finite seed sample only and is not centred on the point value; at x = 100 the point value lies just outside its interval (§4).",
    "• The floor study and the bin counts in §4 are descriptive and were not registered predictions.",
    "• Whether these toy-level trends hold in a full chain (Geant4-based simulation [G1] with the experiment's own "
    "reconstruction; for FCC-ee, Key4hep [G2]) is not tested here.",
]:
    S.append(P(t, sBullet))

S.append(P("7. Future Directions", sH1))
S.append(P("Plan only: criteria, margins and validation of later studies are fixed in their own pre-registrations. "
           "Order: v4.2 → background-model follow-up → resolution-aware longitudinal term → later candidates.", sBox))
S.append(P("7.1 Planned studies", sH2))
for t in [
    "• <b>v4.2 — VELO-like response.</b> A σ<sub>z</sub> scan from the toy's ~1 mm towards VELO-like values (fixed from "
    "published VELO performance before freezing), then the nearly field-free region, one change at a time, with L0 and "
    "L1 on the same events. Proposed predictions for its pre-registration: R<sub>UL</sub>(L0, arm M) rises towards "
    "the arm-T value as σ<sub>z</sub> falls (v4.1); the category ratio R<sub>cat</sub> is reported at each "
    "σ<sub>z</sub>, at x = 0 and x = 100, so that the fit-term and the category questions are read under the same "
    "resolution.",
    "• <b>Background-model follow-up of v4.1b.</b> Generate a conversion sample large enough that the selected "
    "templates have no empty bins (or take the template shape from the released, uncut sample, scaled by the cut "
    "efficiency), fix that model in the pre-registration instead of a floor, and test whether R<sub>cat</sub>(L0, x = 0) "
    "stays below 1. This settles the main caveat of v4.1b; it may be folded into v4.2 if the cost is small.",
    "• <b>Resolution-aware longitudinal term.</b> Δχ²<sub>L</sub> with the band profile convolved with σ<sub>z</sub>, "
    "compared with L0 and L1, after v4.2; the category boundary can be treated the same way.",
    "• <b>Later candidates (not scheduled).</b> (i) π<super>0</super> Dalitz pairs (π<super>0</super> → "
    "γe<super>+</super>e<super>−</super>) as a second background class, entering a displaced selection through finite "
    "vertex resolution or displaced parent decays; (ii) a two-dimensional geometry with transverse flight distance "
    "beyond the fixed-η line of flight, where L<sub>xy</sub> = |Δz|/sinh η carries no independent information; (iii) a "
    "stage-1 score with a kinematic term and non-uniform material changes (from v4.0b). Each would be a separate "
    "pre-registered study.",
    "• <b>Outside the scope of this series.</b> Full tracking covariance and detector-level reconstruction; a "
    "fast-simulation check (e.g. the IDEA detector in Key4hep [G2, F7]) is a possible intermediate step for FCC-ee.",
]:
    S.append(P(t, sBullet))
S.append(P("7.2 Relevance to LHCb and FCC-ee", sH2))
for t in [
    "• <b>LHCb.</b> Displaced-vertex searches at LHCb veto vertices in material using a VELO material map [V3, L1]. "
    "v4.1b suggests, in a toy, that what survives such a veto can still be split by distance to material with some "
    "gain, provided the background in each category is modelled from data rather than from a sparse simulation. "
    "Upgrade II [V6] will raise the pile-up; the x = 100 result suggests, for one overlay setting of the toy only, that the split may be more useful "
    "there.",
    "• <b>FCC-ee.</b> Much thinner vertex detectors [F3, F4, F7] mean fewer conversions; in this toy, fewer surviving "
    "conversions meant a smaller and more floor-dependent category gain. Whether the split still helps at FCC-ee "
    "material budgets would need the background-model follow-up first.",
]:
    S.append(P(t, sBullet))

S.append(P("8. Archived Files", sH1))
S.append(P(
    "This record contains the registered outputs (v41b_prereg_results.json, v41b_prereg_templates.csv, "
    "v41b_prereg_prediction_scorecard.csv, v41b_registered_closure.json, registered_run.log), generate_v41b_postreg.py, "
    "and the complete pre-registration package, byte-identical to its archive (pre-registration PDF, README_prereg.md, "
    "run_v41b_prereg.py, logic tests and output, v41b_prefreeze_closure.json, closure and smoke logs, "
    "v40c_pilot_results.json, v4.1–v3.2 modules and reference data, frozen/). The registered run did not overwrite the "
    "pre-freeze closure file. A rerun should be made in a separate unzipped copy, because the runner overwrites the "
    "registered outputs; it should reproduce every value, but the results JSON records the run time, so its MD5 can "
    "differ."))

S.append(P("9. DOI Chain", sH1))
chain = [("<b>v4.1b post-reg</b>", DOI, f"Near/far material categories — results ({VERDICT}) (this document)"),
         ("v4.1b prereg", PRE, "Near/far material categories in a joint mass fit — follow-up of v4.0c"),
         ("v4.1 post-reg", V41_POST, "Fit-term variants L0, L1, L2 — results (PARTIAL)"),
         ("v4.1 prereg", V41_PRE, "Position-only, full and two-stage tags with three fit-term variants"),
         ("v4.0c pilot", V40C, "Material categories in a joint dielectron mass fit — exploratory pilot"),
         ("v4.0b post-reg", V40B_POST, "FCC-ee-motivated material-budget scan — results (PARTIAL)")]
S.append(table(H(["Version", "DOI", "Description"]), [[P(a, sTDB if a.startswith('<b>') else sTD), P(b, sTD), P(c, sTDL)]
                                                       for a, b, c in chain], [28*mm, 50*mm, 92*mm]))

REFS = ["[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
        "[L1] LHCb Collaboration, Search for A′ → μ<super>+</super>μ<super>−</super> decays, Phys. Rev. Lett. 124 (2020) "
        "041801, arXiv:1910.06926.",
        "[L2] LHCb Collaboration, Evidence for the decay B<super>0</super> → μ<super>+</super>μ<super>−</super> and improved "
        "measurements of the decay B<sub>s</sub><super>0</super> → μ<super>+</super>μ<super>−</super>, arXiv:2611.00230 (2026).",
        "[S1] E. Smith, What monsters are lurking inside quantum loops?, Beyond Standard (beyondstandard.org), 1 December 2026.",
        "[V3] M. Alexander et al., Mapping the material in the LHCb vertex locator using secondary hadronic interactions, "
        "JINST 13 (2018) P06008, arXiv:1803.07466.",
        "[V6] LHCb Collaboration, LHCb Upgrade II Scoping Document, CERN-LHCC-2024-010, LHCb-TDR-026 (2025).",
        "[F3] A. Ilg, F. Palla, Design, performance and future prospects of vertex detectors at the FCC-ee, arXiv:2506.02675 (2025).",
        "[F4] A. Ilg, A. Macchiolo, F. Palla, The vertexing challenge at FCC-ee, arXiv:2502.04071 (2025).",
        "[F7] The IDEA detector concept for FCC-ee, arXiv:2502.21223 (2025).",
        "[G1] S. Agostinelli et al. (GEANT4 Collaboration), GEANT4 — a simulation toolkit, Nucl. Instrum. Meth. A 506 (2003) 250.",
        "[G2] Key4hep: a common software stack for future collider experiments, https://key4hep.github.io.",
        "[N1] B. A. Nosek, C. R. Ebersole, A. C. DeHaven, D. T. Mellor, The preregistration revolution, Proc. Natl. "
        "Acad. Sci. USA 115 (2018) 2600.",
        f"[I1] {AUTHOR}, v4.0c exploratory pilot, DOI: {V40C}. [I2] {AUTHOR}, v4.1 post-registration, DOI: {V41_POST}. "
        f"[I3] {AUTHOR}, v4.1b pre-registration, DOI: {PRE}."]
S.append(KeepTogether([P("10. References", sH1), P(REFS[0])]))
for r in REFS[1:-1]:
    S.append(P(r))
S.append(KeepTogether([P(REFS[-1]), Spacer(1, 3*mm), HRFlowable(width="100%", thickness=0.5, color=GREY),
                       P(f"Frozen simulation modules unchanged since v3.0 (MD5-verified). Post-registration DOI {DOI}; "
                         f"pre-registration DOI {PRE}.", sFoot)]))
doc.build(S)
print(OUT)
