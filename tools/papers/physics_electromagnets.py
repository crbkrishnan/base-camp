"""Grade 7 physics 11.2–11.3. Each answer clause earns one mark."""
from pathlib import Path
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from paper_lib import build_paper, build_scheme

# Each row has a prompt, three marking points and a diagnostic note.
PAPERS = {
'A': """
Describe how to make a switchable magnet. Include a power source.|Wind insulated wire into a coil.|Insert a soft iron core.|Connect through a switch to a cell and close the switch.|A magnet drawn beside a disconnected coil earns no circuit mark.
Explain why the coil works even before the core goes in.|Current creates a field around a wire.|Turns carry current around the axis in the same sense.|Their fields add inside the coil.|Look for a reason the turns reinforce each other.
List three changes that strengthen an air coil of fixed length.|Add turns.|Increase current.|Insert soft iron.|Reversing a current of equal size earns no mark.
A coil has north on the left. Reverse the same current. Give each new pole and compare strengths.|Left south.|Right north.|Same strength.|Both poles change.
Plan a test of the effect of turn count on lifting ability. Name two controls and a measurement.|Fix the current with an ammeter.|Keep the same core and winding length.|Count identical clips lifted at each turn count.|Accept another relevant control.
At 20 turns the counts are 4, 6, 5. At 40 turns they are 7, 9, 8. Calculate both means and the increase.|15 ÷ 3 = 5 clips.|24 ÷ 3 = 8 clips.|8 − 5 = 3 clips.|The increase needs a unit.
Does doubling the turns double the mean above? Predict the doubled result, compare and limit your conclusion.|Twice 5 = 10 clips.|8 is below 10.|These trials show a rise, with no fixed doubling rule established.|A trend alone cannot prove proportionality.
A crane passes over iron, copper and glass. Predict what rises, what stays and why.|Iron rises.|Copper and glass stay.|The field magnetises the iron and attracts it.|Reject all metals.
Trace the steps from opening the crane switch to the scrap falling.|Current stops.|Soft iron loses most of its magnetism.|Weight exceeds the remaining magnetic pull.|Require the change in magnetic force.
Why prefer soft iron to permanently magnetised steel for this crane? Give a property of each and a consequence.|Soft iron readily loses magnetism.|Steel retains magnetism.|Retained attraction can prevent unloading.|Strong alone misses release.
""",
'B': """
Sketch a solenoid with north at the right. Show the coil and two external field lines with arrows.|Several turns on a common axis.|Curved paths joining the ends outside.|Arrows from right to left outside.|Reject crossing lines.
From the left, current looks clockwise. Give both poles and a way to swap them.|Left south.|Right north.|Reverse the cell connections.|Keep the viewing end fixed.
Describe a compass test for the field of a coil. Include a comparison and a prediction on reversal.|Place a compass near one end away from other magnets.|Compare its direction with current off and on.|Reversal reverses the coil field and deflection for a transverse field.|Accept a labelled sketch with a suitable orientation.
Explain the jobs of the copper wire, its coating and the iron inside.|Copper conducts current.|Insulation prevents shortcuts.|Iron magnetises and strengthens the field.|Separate coating from conductor.
Test air against soft iron. Name two settings to keep fixed and a suitable observation.|Same coil and turns.|Same measured current.|Compare counts of identical clips lifted.|A change of cell does not guarantee equal current.
Air lifts 1, 3, 2 clips. Iron lifts 8, 10, 9. Find both means and their difference.|6 ÷ 3 = 2 clips.|27 ÷ 3 = 9 clips.|9 − 2 = 7 clips.|Use means from all trials.
A steel core still holds clips after switch-off. Explain why, suggest a replacement and justify it.|Steel retains magnetism.|Use soft iron.|It loses most magnetism when current stops.|Accept residual magnetism.
A normally open relay lights a lamp. Trace how coil current closes the switch.|Coil produces a magnetic field.|It attracts the iron armature.|Movement closes lamp contacts.|Look for the moving part.
Explain why a small control current can operate a motor needing a larger current.|Small current energises the relay.|Motion closes contacts in a separate circuit.|The motor supply provides the larger current.|The coil does not amplify charge.
The relay clicks shut but the lamp stays dark. Suggest two electrical faults and a test to distinguish them.|Flat lamp cell.|Broken filament.|Substitute a working lamp. Light indicates a faulty original lamp, darkness suggests the supply for these two alternatives.|Accept any distinguishing test for the stated pair.
""",
'C': """
A coil has north facing you. State the current sense, then predict the pole after reversing both winding sense and current. Explain.|Anticlockwise.|Still north.|The two reversals cancel.|Require both changes.
A pupil removes the core but keeps the current. Predict what happens to strength and polarity and explain.|Field weakens.|Poles stay the same.|Current still makes a field but core magnetisation is lost.|Air coils still work.
Two identical coils sit end to end. Facing ends both have clockwise current as viewed from the gap. Label them and predict motion.|First end south.|Second end south.|They repel.|Use the viewpoint in the gap for each.
P has 25 turns at 2 A. Q has 50 turns at 1 A. Each lifts 6 clips. Why does this fail to isolate turns? Redesign it.|Current also changes.|A lower current could hide the effect of extra turns.|Compare at the same measured current with the same core and coil length.|Equal counts do not establish equal effects.
At fixed current P lifts 5, 6, 7 clips and Q lifts 8, 10, 9. Find the means and percentage gain relative to P.|18 ÷ 3 = 6 clips.|27 ÷ 3 = 9 clips.|3 ÷ 6 × 100 = 50%.|Use P as the denominator.
A fourth Q trial gives 1 clip. Find the new mean and describe a defensible response to this result.|28 ÷ 4 = 7 clips.|Check for a changed condition such as poor contact.|Repeat and record all readings before deciding on exclusion.|Do not discard a reading just for being low.
A student counts mixed pins and clips. Explain the problem, improve the method and name one limitation of counting.|Mass or shape varies.|Use identical clips in the same arrangement.|Counts cannot show a change too small to lift another clip.|Accept measuring lifted mass instead.
A bell has a closed contact at rest. Describe the first strike after you press the button.|Current magnetises the core.|It attracts the armature.|The attached hammer hits the gong.|A list of components earns no sequence mark.
How does the hammer return while you hold the button?|Armature movement breaks the contact.|Current stops and field weakens.|Spring returns the armature and remakes contact.|The button remains pressed.
A bell strikes once and stays pulled in. Predict the current, identify a likely fault and explain why a stronger coil alone cannot fix it.|Current continues.|Contact fails to open.|A stronger pull cannot restore the required break in current if the contacts are welded.|Accept a short across the contact.
""",
'D': """
A coil attracts either end of a loose unmagnetised iron rod. Can you identify its north pole this way? Explain and propose a decisive test.|No.|Induction produces an opposite near pole either way.|Repulsion of a known north pole identifies north.|Attraction alone is ambiguous.
A compass beside a coil barely moves. Give two possible causes and a test for one.|Small current.|Compass too far away.|Move closer at fixed current and check for increased deflection in a transverse field.|Accept an orientation explanation with a matching test.
A crane holds a load when powered but drops it after a power cut. Trace the force change.|Current stops.|Core field weakens.|Weight now exceeds magnetic attraction.|Gravity did not increase.
At 10, 20 and 30 turns the mean counts are 3, 6 and 8 clips. Compare the two increases and test a constant gain claim.|First gain 3 clips.|Second gain 2 clips.|Unequal gains for equal extra turns contradict a constant gain in these data.|Compare differences at equal spacing.
Predict the count at 30 turns if count were proportional to turns using the first point. Compare with observation and suggest a measurement limitation.|3 × 3 = 9 clips.|Observed 8 is 1 clip below prediction.|A whole clip count cannot resolve small strength differences.|Accept arrangement or contact variations.
Extra turns require longer wire. Explain why the same cell may give a misleading comparison and propose a check.|Longer wire adds resistance.|Current may fall and weaken the field.|Measure and adjust current to match.|Holding voltage alone is insufficient.
A relay lamp stays lit after its control current stops. The arm returns. What fault is ruled out, what fault fits and how?|Arm stuck in the pulled position is ruled out.|A wire bridges the switch.|It completes the lamp circuit even with open contacts.|Use the observed return.
A relay is changed so its contacts are closed at rest and pulled apart when powered. Describe the lamp before, during and after a control pulse. Its supply stays on.|Initially on.|Off during pulse.|On again when the spring returns the arm.|Apply the changed contact arrangement.
Riya writes “Reverse the crane current and the iron will be repelled.” Identify the true change, correct the prediction and give a release method.|Poles swap.|Iron is still attracted because its induced poles swap too.|Switch current off.|A permanent magnet would be a different load.
Kabir writes “The relay sends coil current through the fan.” Explain the error, the actual link and where fan energy comes from.|The circuits are electrically separate.|Armature movement closes fan contacts.|The fan has its own supply.|Require the separate source.
"""
}

def _verify():
    assert list(PAPERS) == list('ABCD')
    for rows in PAPERS.values():
        assert len(rows.strip().splitlines()) * 3 == 30
        for line in rows.strip().splitlines():
            fields = line.split('|')
            assert len(fields) == 5 and all(fields)
    for code, x, y, a, b in [('A',[4,6,5],[7,9,8],5,8),
                             ('B',[1,3,2],[8,10,9],2,9),
                             ('C',[5,6,7],[8,10,9],6,9)]:
        assert (mean(x), mean(y)) == (a,b)
        for values, result in [(x,a),(y,b)]:
            assert f'{sum(values)} ÷ 3 = {result} clips' in PAPERS[code]
        if code != 'C':
            assert f'{b} − {a} = {b-a} clips' in PAPERS[code]
    assert 2*5 == 10 and (b-a)*100/a == 50 and mean(y+[1]) == 7
    assert (6-3,8-6,3*30/10-8) == (3,2,1)

def generate():
    _verify()
    header = 'Base Camp · Physics · Grade 7 · 11.2–11.3'
    prefix = ROOT/'sheets'/'physics-electromagnets'
    schemes = []
    for code, text in PAPERS.items():
        hard = code in 'CD'
        title = 'Paper '+code+' — '+('Hard' if hard else 'Medium')
        questions, answers = [], []
        for i,line in enumerate(text.strip().splitlines(),1):
            prompt,a,b,c,note = line.split('|')
            q = dict(text=prompt,marks=3,space=66)
            if i in (1,4,8):
                q['section'] = {1:'1 · Fields and forces',4:'2 · Evidence and experiments',8:'3 · Devices'}[i]
            questions.append(q)
            answers.append(dict(n=str(i),marks=3,lines=[v+' <b>[1]</b>' for v in (a,b,c)],note=note))
        instructions = ['Answer all questions. Show working and give units for measurements. A calculator is allowed.']
        if not hard:
            instructions.append('Mean = sum of readings ÷ number of readings.')
        spec = dict(eyebrow=header,title='Electromagnets — Paper '+code,marks=30,
                    meta=title+' · '+('50' if hard else '40')+' minutes · 30 marks',
                    instructions=instructions,questions=questions,footer=title+' · Electromagnets',
                    endnote='Check each explanation links cause to effect.')
        assert sum(q['marks'] for q in questions)==sum(len(q['lines']) for q in answers)==30
        build_paper(spec,str(prefix)+'-paper-'+code.lower()+'.pdf')
        schemes.append(dict(title=title,meta='30 marks',questions=answers))
    build_scheme(schemes,str(prefix)+'-answers.pdf',dict(separate_papers=True,eyebrow=header,title='Electromagnets — Mark schemes',
        meta='Papers A to D · Tutor copy',intro='Award one mark per point. Accept equivalent wording and correctly labelled diagrams.',
        footer='Electromagnets · Mark schemes'))

if __name__ == '__main__':
    generate()
