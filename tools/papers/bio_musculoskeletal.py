"""Grade 7 biology 2.1. Each answer clause earns one mark."""
from pathlib import Path
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from paper_lib import build_paper, build_scheme

# Each row has a prompt, three marking points and a diagnostic note.
PAPERS = {
'A': """
Name the bones or groups of bones protecting the brain, heart and spinal cord, in that order.|Skull or cranium.|Ribs or rib cage.|Vertebral column.|The spinal cord is the structure protected.
Name the bone between shoulder and elbow. Name both forearm bones.|Humerus.|Radius.|Ulna.|Accept either order for the last two.
Give three different functions of the skeleton other than protecting organs.|Supports the body.|Provides levers or attachment sites for movement.|Produces blood cells in red marrow.|Accept mineral storage. Count each function once.
Describe the connections and job of a tendon.|Attached to a muscle.|Attached to a bone.|Transmits the pull of the muscle to the bone.|Require both ends.
A pupil bends an elbow from 150° to 90° in 3 seconds. Name the movement, calculate the change and find the mean rate of change.|Flexion.|150° − 90° = 60°.|60 ÷ 3 = 20° per second.|A rate needs a time unit.
Explain why a joint needs both smooth cartilage and synovial fluid.|Cartilage covers the bone ends.|It cushions or distributes the load.|Fluid lubricates the surfaces to reduce friction.|Fluid is separate from the covering.
Compare movement at the elbow and shoulder. Name the joint type at each.|Elbow is a hinge.|Shoulder is a ball and socket.|Elbow mainly bends and straightens in one plane while shoulder moves in several planes.|Require a comparison for the last mark.
A pupil curls a cup towards the shoulder. Describe the actions of the biceps and triceps and identify the bone pulled by the biceps.|Biceps contracts and shortens.|Triceps relaxes and lengthens in the simple model.|The biceps pulls on the radius.|The forearm is a region.
Explain why the biceps cannot actively straighten the arm by itself and name the muscle that can do so.|A muscle can pull but cannot push.|The biceps pull bends the elbow so an opposite pull is needed.|Triceps.|Relaxation alone cannot provide an active push.
A model elbow turns smoothly but can slide sideways out of place. Name the missing tissue, describe its attachments and explain how it helps.|Ligament.|Joins bone to bone.|Limits excessive sideways movement and stabilises the joint.|A free-moving joint can still need support.
""",
'B': """
Name the thigh bone, kneecap and main weight-bearing shin bone, in order.|Femur.|Patella.|Tibia.|The fibula is the thinner lower leg bone.
Explain how the rib cage protects two named organs.|Heart.|Lungs.|The surrounding bones form a barrier that helps shield them from impacts.|The chest is a region.
Give an example of a mostly fixed joint and explain why movement differs from that at a hip.|Between skull bones.|Firm connections allow little movement.|The rounded head of the femur can move in several directions in a socket.|Accept a skull suture.
A knee model has a metal pivot, two wooden rods and a cord attached to a motor. Match each of the first three features to the body.|Pivot represents the knee joint.|Rods represent the femur and tibia.|Cord represents a tendon.|The motor represents muscle.
The knee angle is measured as 116°, 120° and 118° on repeated trials. Calculate the mean and range and give one reason for repeating.|354° ÷ 3 = 118°.|120° − 116° = 4°.|Repeats show variation or reduce the effect of random error in the mean.|Range is a difference.
A band goes from one rod to the other. What tissue does it represent, what does it limit and why would a very loose band be a poor model?|Ligament.|Limits unwanted movement.|A loose band would allow excessive movement before becoming taut.|Both ends attach to the model bones.
A pupil coats a joint model with oil. Name the material represented, state the effect and identify one job of cartilage the oil does not model well.|Synovial fluid.|Reduces friction.|Cartilage cushions the ends or distributes the load.|Do not award cartilage as the fluid.
A pupil straightens a bent knee to kick a ball. Name the movement and explain the action of the two main thigh muscle groups in the simple model.|Extension.|Quadriceps contract and shorten.|Hamstrings relax and lengthen.|Opposite groups act across the same joint.
Explain how the knee bends actively after the kick. Include a tendon in your explanation.|Hamstrings contract and shorten.|Their tendons pull on lower leg bones.|The lower leg turns about the knee as its angle decreases.|Credit the path of the force.
Why can a person swing a leg out sideways from the hip but not make the same large sideways movement at the knee?|Hip is a ball and socket.|Its rounded head can move in several planes.|The knee is mainly a hinge with sideways movement restricted.|Do not claim the knee has absolutely no rotation.
""",
'C': """
Explain how the backbone can be both protective and flexible. Name the structure protected.|It consists of separate vertebrae with small movements between them.|Openings form a bony canal.|This encloses the spinal cord.|Avoid referring to the spine as one rigid bone.
A bone sample contains red marrow. Link this to oxygen reaching a leg muscle.|Marrow produces red blood cells.|They carry oxygen in the blood.|Blood delivers oxygen to muscle for aerobic respiration.|Red cells carry oxygen rather than making it.
Two bands cross a joint. X joins two bones. Y joins a muscle to a bone. Identify both and predict what fails if only Y detaches.|X is a ligament.|Y is a tendon.|The muscle cannot transmit its normal pull through Y to that bone.|A detached tendon need not prevent the muscle activating.
Elbow angles at 0 s, 2 s and 5 s are 160°, 80° and 140°. Name the first movement and find the mean angular speed in each interval.|Flexion.|80 ÷ 2 = 40° per second.|60 ÷ 3 = 20° per second.|The second interval lasts three seconds.
For the same data, assume no other changes of direction. Calculate total angle travelled and net change. Explain the difference.|80° + 60° = 140°.|20° towards flexion.|The return cancels part of the first change only in the net result.|Accept a signed net change of −20°.
Two pupils film the same curl from above and from the side. They report different angles. Give a reason and two improvements.|Perspective changes the apparent angle.|Use the same camera position perpendicular to the plane of motion.|Use identical shoulder, elbow and wrist landmarks.|Accept synchronised frames.
A model uses two pulling cords on the same side of a hinge. Explain why it fails and how to fix it.|Both cords produce the same direction of turn.|Neither can actively push the lever back.|Route one cord on the other side of the pivot.|Do not just add another cord on the same side.
A forearm holds a bag still horizontally. Explain how the biceps can be active even when the elbow angle stays fixed.|Weight tends to extend the elbow.|The biceps maintains tension without shortening.|The opposing turning effects balance.|Stillness does not imply no force.
The bag is lowered slowly. Name the elbow movement and explain how the biceps can control its speed.|Extension.|Gravity helps lower the bag.|The biceps lengthens under tension to limit the speed.|Allow a clear description without specialist terms.
The same extension now pushes a stiff door. Explain why the muscle action may differ from lowering the bag.|The door resists extension.|Triceps can shorten and pull the ulna to drive extension.|Lowering can instead use gravity with active flexors acting as a brake.|Compare the loads as well as the movement.
""",
'D': """
A drawing shows a rounded bone head in a cup, a smooth cap on the head and a band joining the bones. Identify all three features by type or tissue.|Ball-and-socket joint.|Articular cartilage.|Ligament.|A tendon would have a muscle attachment.
A pupil can turn the palm up while keeping the elbow angle steady. Why does this not disprove the hinge description? Name both forearm bones.|Radius.|Ulna.|Rotation occurs between the forearm bones while the hinge angle can stay fixed.|Accept an explanation of the radius moving round the ulna.
A hinge is lubricated but its hard surfaces still take concentrated loads. Name the tissue missing from the model and explain two roles.|Cartilage.|Provides a smooth sliding surface.|Spreads load or cushions the ends.|The lubricant already represents fluid.
A robot arm starts at 90°. Cord P reduces the angle by 15° per pull. Cord Q increases it by 15°. Find the angle after two P pulls followed by three Q pulls. Show both stages and name the final movement.|90° − 30° = 60°.|60° + 45° = 105°.|Extension.|Use the intermediate angle.
Map P and Q to upper arm muscles. Predict the effect of disconnecting the Q cord when the Q motor alone runs with gravity excluded.|P represents biceps.|Q represents triceps.|No active extension because the pull cannot reach the lever.|The motor can still turn.
A cord runs exactly through the hinge axis under tension. It fails to turn the lever. Explain and give one modification.|The line of pull passes through the pivot.|The turning effect is zero because the perpendicular distance is zero.|Move the attachment or guide so the line of pull misses the axis.|More tension alone cannot fix the geometry.
A sensor detects activity in both elbow muscles while the angle stays steady. Explain why both readings could be real.|Both muscles can develop tension at once.|Their pulls turn the arm in opposite directions.|Balanced turning effects can stabilise the joint.|Allow for an external load.
A film shows a knee bending. Give two possible muscle actions and explain what extra evidence would help distinguish them.|Hamstrings may shorten to bend it actively.|Quadriceps may lengthen under tension during a slow descent.|Check the external load or record which muscle group is active.|A film of angle alone is insufficient.
Dev writes “A ligament shortens and pulls the radius to bend the elbow.” Correct the force source, connection and ligament function.|Biceps contracts and shortens.|A tendon transmits its pull to the radius.|Ligaments connect bones and stabilise joints.|Credit the whole path.
Mira writes “A motionless hand proves both muscles are relaxed because contracting always means getting shorter.” Identify both errors and give a counterexample.|Stillness can result from balanced turning effects.|Active muscle can develop tension at constant length.|Biceps can hold a book still with the forearm horizontal.|Require a specific load or example.
"""
}

def _verify():
    assert list(PAPERS) == list('ABCD')
    for rows in PAPERS.values():
        lines = rows.strip().splitlines()
        assert len(lines)*3 == 30
        for line in lines:
            parts = line.split('|')
            assert len(parts)==5 and all(parts)
    a = 150-90
    trials = [116,120,118]
    c1,c2 = 160-80,140-80
    d1 = 90-2*15
    expected = {
        'A':[f'{a}°',f'{a//3}° per second'],
        'B':[f'{sum(trials)}° ÷ 3 = {mean(trials)}°',f'{max(trials)-min(trials)}°'],
        'C':[f'{c1//2}° per second',f'{c2//(5-2)}° per second',f'{c1+c2}°',f'{c1-c2}° towards flexion'],
        'D':[f'90° − {2*15}° = {d1}°', f'{d1}° + {3*15}° = {d1+3*15}°']
    }
    for code,results in expected.items():
        for result in results:
            assert result in PAPERS[code],(code,result)

def generate():
    _verify()
    header = 'Base Camp · Biology · Grade 7 · Unit 2.1'
    prefix = ROOT/'sheets'/'biology-musculoskeletal'
    schemes = []
    for code, text in PAPERS.items():
        hard = code in 'CD'
        title = 'Paper '+code+' — '+('Hard' if hard else 'Medium')
        questions, answers = [], []
        for i,line in enumerate(text.strip().splitlines(),1):
            prompt,a,b,c,note = line.split('|')
            q = dict(text=prompt,marks=3,space=66)
            if i in (1,4,8):
                q['section'] = {1:'1 · Structures',4:'2 · Movement and evidence',8:'3 · Apply your ideas'}[i]
            questions.append(q)
            points = [v+' <b>[1]</b>' for v in (a,b,c)]
            # Group short labels on one line to keep each scheme on a single page.
            if sum(map(len,(a,b,c))) < 50:
                points = ['   '.join(points)]
            answers.append(dict(n=str(i),marks=3,lines=points,note=note))
        instructions = ['Answer all questions. Show working and give units for measurements. A calculator is allowed.']
        if not hard:
            instructions.append('Mean = sum of readings ÷ number of readings.')
        spec = dict(eyebrow=header,title='Bones, joints and muscles — Paper '+code,marks=30,
                    meta=title+' · '+('50' if hard else '40')+' minutes · 30 marks',
                    instructions=instructions,questions=questions,footer=title+' · Bones, joints and muscles',
                    endnote='Check each explanation links cause to effect.')
        assert sum(q['marks'] for q in questions)==sum(' '.join(q['lines']).count('[1]') for q in answers)==30
        build_paper(spec,str(prefix)+'-paper-'+code.lower()+'.pdf')
        schemes.append(dict(title=title,meta='30 marks',questions=answers))
    build_scheme(schemes,str(prefix)+'-answers.pdf',dict(separate_papers=True,eyebrow=header,title='Bones, joints and muscles — Mark schemes',
        meta='Papers A to D · Tutor copy',intro='Award one mark per point. Accept equivalent wording and correctly labelled diagrams.',
        footer='Bones, joints and muscles · Mark schemes'))

if __name__ == '__main__':
    generate()
