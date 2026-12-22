"""Unit 7. Each row has a prompt, five one-mark points and a marking note."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from paper_lib import build_paper, build_scheme

OUT = ROOT / 'sheets'


def generate(slug, topic, rule, content):
    eyebrow = 'Base Camp · Grade 7 IGCSE Chemistry · Unit 7 · ' + topic
    schemes = []
    blocks = content.strip().split('\n\n')
    assert len(blocks) == 4
    for letter, block in zip('ABCD', blocks):
        hard = letter in 'CD'
        level = 'Hard · 45 minutes' if hard else 'Medium · 35 minutes'
        title = f'{topic} · Paper {letter}'
        instructions = [
            'No calculator. Show working and include units.',
            'Explain in terms of particles where relevant. Never write “the particles get bigger”.',
            'Apply familiar ideas to unfamiliar experiments. Justify your conclusions.' if hard else rule,
        ]
        questions, answers = [], []
        sections = {1: '1 · Recall and describe', 3: '2 · Apply the evidence', 5: '3 · Evaluate and explain'}
        for number, row in enumerate(block.splitlines(), 1):
            prompt, *points, note = row.split('|')
            assert len(points) == 5 and all(points) and note, row
            question = dict(text=prompt, marks=len(points), space=39 if number < 4 else 52)
            if number in sections:
                question['section'] = sections[number]
            questions.append(question)
            answers.append(dict(n=str(number), marks=len(points), note=note,
                                lines=[p + ' <b>[1]</b>' for p in points]))
        assert sum(q['marks'] for q in questions) == sum(a['marks'] for a in answers) == 30
        spec = dict(eyebrow=eyebrow, title=title, meta=level + ' · 30 marks', marks=30,
                    instructions=instructions, footer=title, questions=questions)
        build_paper(spec, str(OUT / f'chemistry-{slug}-paper-{letter.lower()}.pdf'))
        schemes.append(dict(title='Paper ' + letter, meta=level, questions=answers))
    build_scheme(schemes, str(OUT / f'chemistry-{slug}-answers.pdf'), dict(
        eyebrow=eyebrow, title=topic + ' · Mark schemes', meta='Papers A–D · Tutor copy',
        intro='Allow equivalent wording. Award each point independently. Use the notes to identify recurring errors.',
        footer=topic + ' · Tutor copy', separate_papers=True))


RULE = 'Temperature change = final reading − starting reading. Use the relevant extreme reading.'
generate('exothermic', 'Exothermic Changes', RULE, """
Define exothermic. Draw a labelled energy arrow for a warmer inside a glove and predict the effect on the glove.|Energy released|To surroundings|Warmer as source|Arrow points to glove|Glove warms|An unlabelled arrow earns direction only if both objects are clear.
Classify freezing water and burning wax as physical or chemical. Justify each and name the energy direction both share.|Freezing physical|Still water|Burning chemical|New substances form|Both release energy|Do not credit melting wax as the chemical example.
A cup reads 20, 23, 25, 24 °C. Give the peak, working and rise. Classify the change and explain the final drop in a cooler room.|25 °C|25 − 20|+5 °C|Exothermic|Energy escapes to the room|Using 24 misses the peak. Allow a correct classification independently.
Draw water particles before and after warming below boiling. Show number, spacing and motion. Explain the difference using kinetic energy.|Same number|Same size|Close and irregular in both|Longer motion arrows after warming|Greater average kinetic energy|Do not require large gaps. Those suggest boiling.
An iron warmer starts when opened. Name both reactants and the product. Explain the warmth and why the pack eventually stops working.|Iron|Oxygen|Iron oxide|Oxidation releases energy to the hand|Iron runs out|Air alone is too vague for the reactant mark.
Compare two brands of equal-mass iron warmers. State two controls, two readings and how you would choose the greater warming effect.|Same mass of water warmed|Same insulated container and exposure to air|Starting water temperature|Highest water temperature|Compare rises over the same period|Accept other valid controls. Final temperature alone is insufficient.

Name the reaction between hydrochloric acid and sodium hydroxide. Write its word equation and predict the temperature direction for initially equal temperatures.|Neutralisation|Hydrochloric acid + sodium hydroxide|Sodium chloride|Water|Temperature rises|Salt alone misses the specific product.
Describe a cup experiment for measuring a rapid rise after mixing two solutions. Include preparation, readings and one way to reduce energy loss.|Bring both to same temperature|Measure start|Mix and stir gently|Read frequently to find peak|Insulated cup or lid|Timing earns credit only if it helps catch the peak.
Acid and alkali start at 26 °C and reach 30 °C. Find the rise with working. Explain the direction of transfer and the effect on particle speed and kinetic energy.|30 − 26|4 °C|Reaction to solution|Average speed increases|Average kinetic energy rises|Do not award particle growth.
A goes from 18 to 27 °C and B from 30 to 33 °C. Compare rises. For equal water masses in identical cups with negligible losses, which water gains more energy and why?|A rises 9 °C|B rises 3 °C|A|Same amount of the same liquid|Larger rise means more energy gained|The higher final temperature in B is a distraction.
One group stirs and reads every ten seconds. Another reads once after five minutes without stirring. Explain two risks for the second group and give a correction for each. Predict the effect of cooling on the measured rise.|Uneven temperature|Stir gently|Missed peak|Take frequent readings|Rise underestimated|Pair each change with its reason. Stirring does not create the heat.
Three repeats give rises of 6, 6 and 10 °C. Identify the suspect result, suggest a cause, describe a check and explain which result you would report if a new trial gives 6 °C.|10 °C|Less water used, for example|Repeat under matching conditions|6 °C|Three consistent readings support it|Do not accept automatic deletion without investigation.

Sketch an exothermic reaction profile. Label both axes, the reactants, the products and the activation energy.|Energy vertically|Reaction progress horizontally|Reactants at start|Products lower at end|Arrow from reactant level to peak|The activation arrow must begin at the reactant level.
A profile starts at 5 units, peaks at 9 and ends at 2. Calculate the activation energy and net release with working. Classify the reaction.|9 − 5|4 units|5 − 2|3 units released|Exothermic|The fall from peak to finish is not the net release.
A second route has the same ends but a lower peak. Compare starting energy and overall release. Explain both and predict the warming of identical cups for equal amounts reacting fully without losses.|Smaller activation energy|Shorter climb|Same net release|Same endpoint difference|Same final rise|A faster route need not release more energy.
A bare cup rises 3 °C and a jacketed cup rises 9 °C for identical reactions. Explain how insulation affects each reading and why the energy released need not differ.|Both reactions release energy|Bare cup loses more|Jacket slows transfer|More energy stays in the jacketed liquid|Equal reactions can give unequal measured rises|Do not credit insulation as an energy source.
A probe touching a hot vessel wall reads higher than one in the centre. Explain the discrepancy and propose three changes for comparable readings.|Wall and liquid differ in temperature|Contact biases the reading upwards|Suspend away from sides|Stir gently|Match probe depth|Repeating a biased method does not remove this bias.
A powder heats a small cup by 10 °C and a larger mass of water by 4 °C. Evaluate the claim that more powder reacted in the small cup. Give two controls and a measurement to test it.|Claim unproven|Less water warms more for the same transfer|Match water mass|Match insulation|Measure powder used and any residue|A large rise cannot identify the amount reacting by itself.

A disc starts crystallisation inside a sealed warmer. Describe the particle change, classify it, justify the classification and explain why the hand warms.|Particles become ordered|Fixed positions in crystals|Physical|Same substance|Energy released to hand|A trigger does not establish a chemical reaction.
A cold object freezes while surrounded by even colder air. Explain the energy direction, the type of change, why it can stay at constant temperature and what happens to particle motion.|Energy goes to colder air|Exothermic|Energy changes particle arrangement|Average kinetic energy steady during plateau|Particles vibrate in fixed positions after freezing|Cold and endothermic are not synonyms.
Breaking bonds costs 5 units. Forming bonds releases 9. Give the net amount and direction. Classify the reaction and explain why it may need ignition.|9 − 5|4 units|To surroundings|Exothermic|Initial activation barrier|Adding both amounts double counts opposing transfers.
A reusable pack warms on crystallising and needs heating to restore the liquid. Explain both transfers, name each change by energy direction and assess a claim of unlimited free heating.|Crystallisation releases energy|Exothermic|Restoring liquid absorbs energy|Endothermic|External energy needed each cycle|Only credit the conclusion if linked to resetting.
Pack A peaks quickly then cools. B stays warm longer at a lower temperature. Propose a comparison for a long journey. Include two controls, a measurement plan and a decision rule with a reason.|Same room temperature|Same surrounds or insulation|Record temperatures regularly|Compare time above chosen useful temperature|Duration matters more than peak for this purpose|Accept another justified measure of sustained warmth.
Correct both claims and give a counterexample to one. “Breaking bonds releases energy.” “Any change that releases energy makes new substances.”|Breaking requires energy|Making bonds releases it|Energy release can be physical|Identity can stay the same|Freezing water, for example|Do not award a bare denial. Require the corrected science.
""")

generate('endothermic', 'Endothermic Changes', RULE, """
Define endothermic. Draw a labelled energy arrow between wrist and instant cold pack. Explain the effect on the wrist.|Energy absorbed|From surroundings|Arrow from wrist|Into pack|Wrist loses energy and cools|Reject cold flowing out. Credit a clear correct arrow independently.
Describe a urea cold pack before and after activation. Explain the role of the barrier and the change in particle arrangement.|Water|Solid urea|Barrier separates them until use|Urea dissolves when mixed|Particles disperse through water|Do not credit the solid melting without a solvent.
Readings are 22, 17, 14, 15 °C. Identify the minimum, show the signed change, give the size of the fall and classify the process.|14 °C|14 − 22|−8 °C|Fall of 8 °C|Endothermic|A positive magnitude is correct for size only.
Sketch the contents of a sealed pack before and after dissolving. Distinguish both particle types, show their distribution and predict the total mass with a reason.|Key for both types|Solid initially clustered|Dispersed afterwards|Mass unchanged|No particles enter or leave|Do not accept fewer particles because the solid is invisible.
A pack falls to 14 °C and later returns to room temperature. Explain both stages and why the final reading alone is misleading.|Dissolving absorbs energy|Water loses energy and cools|Warmer room transfers energy in|Temperature rises again|Final value hides minimum|The later warming does not reverse the original classification.
Compare the cooling effect of equal masses of two powders. Give two controls, two readings and a decision rule.|Equal water mass|Same insulated cup type|Initial temperature|Lowest temperature|Greater fall indicates more cooling under these conditions|Accept equal starting temperature as a control. Do not compare minima alone if starts differ.

Classify melting and evaporation by energy direction. Give starting and final states for each and explain why both are physical.|Both endothermic|Solid to liquid|Liquid to gas|Same particles remain|No new substance|Accept the correct state pairs even if the energy direction is reversed.
Explain melting in terms of particle positions, movement, attractions and energy. State what happens to particle size.|Initially fixed positions|Energy absorbed|Attractions partly overcome|Particles slide past each other|Size unchanged|Do not credit particles expanding.
A wet cloth cools from 25 to 19 °C. Show the signed change. Explain the cooling using evaporation, the energy source and escaping particles.|19 − 25|−6 °C|Evaporation takes energy|Energy comes from cloth and water|Faster particles tend to leave|Evaporation occurs below boiling. Reject claims that the cloth must boil.
A cup reads 28, 25, 22, 24, 26 °C at equal intervals. Sketch a labelled graph. Mark the minimum and explain the rising section in a warmer room.|Time or interval horizontally|Temperature in °C vertically|Plot all five in order|Mark 22 °C|Room transfers energy to cup|A straight line joining just the ends loses the plotting point.
Ice and water coexist at 0 °C while heat enters. Explain why temperature stays steady, what changes and what happens once the last ice melts under continued gentle heating.|Energy absorbed|Overcomes attractions|More particles can move freely past others|Average kinetic energy steady during melting|Liquid then warms|A flat section can represent a large transfer.
Dev compares a wet cloth in a breeze with dry paper in still air. Identify two problems. Redesign the test to isolate airflow and state what to measure.|Different materials|Different wetness|Identical cloths with equal water|Only airflow differs, with matched starts|Compare temperature falls over equal times|Changing both airflow and water prevents a causal conclusion.

Write the word equation for thermal decomposition of calcium carbonate. Explain both parts of the term and name the gas.|Calcium carbonate →|Calcium oxide + carbon dioxide|Thermal means driven by heating|Decomposition splits a compound into simpler substances|Gas is carbon dioxide|The gas mark needs identification as the gas, not only a list of products.
Draw an endothermic reaction profile. Label the axes, reactants, products and the activation energy.|Energy vertically|Reaction progress horizontally|Reactants at start|Products above start|Start to peak marked|Do not confuse a high peak with a high product level.
Heating 50 g of pure limestone leaves 28 g of calcium oxide after full decomposition. Calculate the escaping mass with working. Name it and explain conservation in a closed system.|50 − 28|22 g|Carbon dioxide|Count gas with solid|Total remains 50 g because no atoms leave|Accept correct subtraction even if the gas is misnamed.
A profile begins at 2 units, reaches 9 and ends at 5. Calculate the activation energy and overall change with working. Classify it.|9 − 2|7 units|5 − 2|3 units absorbed|Endothermic|Peak minus finish measures a different gap.
A kiln burns fuel to decompose limestone. Explain the two energy directions, classify each process and explain why the kiln temperature cannot classify either by itself.|Burning releases energy|Exothermic|Decomposition takes energy in|Endothermic|A hot kiln contains both processes|Require the direction for each process separately.
A solid gets lighter on heating. Suggest two explanations, one chemical and one physical. Describe how limewater could distinguish carbon dioxide from water vapour and give a limitation.|Carbonate decomposes|Water evaporates|Pass collected gas through limewater|Milky result suggests carbon dioxide|Negative result alone cannot prove water|Accept another suitable limitation such as carbon dioxide already in air.

Contrast dissolving and melting a solid. Include the need for a solvent, what the particles do in each case and whether dissolving always cools water.|Solvent needed to dissolve|Particles disperse among solvent particles|Melting needs no solvent|Particles leave fixed positions in the liquid|Dissolving can warm or cool|Do not mark every physical change as endothermic.
A pack cools from 32 to 30 °C while another cools from 28 to 22 °C. Give both signed changes, rank the falls and give two controls needed to compare powders.|−2 °C|−6 °C|Second fall larger|Match starting temperature|Equal masses of water and powder|Accept identical containers as another control.
At 0, 10, 20, 30 and 40 seconds a probe reads 24, 20, 17, 19 and 21 °C. Compare falls recorded every ten seconds and every thirty seconds from zero. Explain the difference and quantify the missed fall.|Frequent minimum 17 °C|Fall 7 °C|Sparse fall 5 °C|Missed dip at 20 seconds|Underestimate by 2 °C|The sparse series contains only 0 and 30 seconds.
Two groups get different minimum readings for the same mixture. One uses a bare metal cup, the other an insulated cup. Predict the lower reading in a warm room, explain and give two further controls.|Insulated cup|Room supplies energy|Insulation slows inward transfer|Match masses|Match probe and reading times|Heat transfer is into the cold cup. Reject loss to a warmer room.
A powder gives falls of 8, 8 and 2 °C. Identify the odd result, suggest a timing error, describe a check and explain what to report if two further runs give 8 °C.|2 °C|Minimum missed|Repeat with frequent readings|Report 8 °C as typical|Four matching trials support it|The smallest fall is not automatically wrong. Check before excluding it.
Correct both claims and give one example supporting your corrections. “A colder cup means energy left the reaction.” “A constant temperature proves no energy entered.”|Energy left the surrounding liquid|The change absorbed it|A steady temperature can accompany energy input|Energy changes arrangement instead of average kinetic energy|Melting pure ice at its melting point|Require a clear distinction between the change and the liquid.
""")

generate('combustion', 'Combustion Reactions',
         'For mass calculations, total mass of reactants = total mass of products.', """
Define ordinary combustion in air. Give all three fire triangle conditions and state the direction of energy transfer.|Chemical reaction|Fuel|Oxygen|Enough heat for ignition|Energy released to surroundings|Accept heat for the third condition. Air alone lacks the gas name.
Describe the journey from solid candle wax to a flame. Name two changes of state, the role of the wick, the substance that burns and the gas it needs.|Melting|Wick carries liquid wax|Vaporisation|Wax vapour burns|Oxygen|A burning wick alone does not explain continued wax consumption.
A jar covers a burning candle. Describe what happens, explain the change in gas supply and state why wax and some oxygen can remain.|Flame goes out|Fresh air supply restricted|Oxygen used in burning|Level falls below that needed|Burning stops before all fuel or oxygen is used|Reject the claim that the jar instantly removes all oxygen.
Write the word equation for complete combustion of methane. State the oxygen condition, name the product that condenses and describe the energy change.|Methane + oxygen|Carbon dioxide + water|Ample oxygen|Water condenses|Energy released|Check that oxygen is a reactant.
A teacher tests gases from a flame. Give the reagent and positive observation for carbon dioxide and for water. Explain why bubbles alone prove neither.|Limewater|Turns milky|White anhydrous copper sulfate|Turns blue|Many gases bubble through liquids|Require anhydrous or an explicit dry white starting material.
A cold plate above a candle becomes wet. Give a possible source, a different source, a control and a chemical test with its result to identify the liquid.|Combustion water|Moisture in air|Identical cold plate without burning candle|Anhydrous copper sulfate|White to blue for water|The test identifies water but cannot tell where it came from.

Define hydrocarbon. Give an example, list the complete combustion products and state the oxygen condition.|Contains only carbon and hydrogen|Methane|Carbon dioxide|Water|Sufficient oxygen|Do not accept a fuel containing oxygen as a hydrocarbon.
Compare complete and incomplete combustion of the same hydrocarbon. Include oxygen supply, carbon products, a shared product and relative energy release.|Plentiful versus limited oxygen|Complete gives carbon dioxide|Incomplete can give CO or soot|Both can produce water|Complete releases more per gram|Do not demand that incomplete burning gives only CO.
One methane molecule has one carbon and four hydrogen atoms. Find the numbers of carbon dioxide and water molecules formed on complete combustion. Count the oxygen atoms and oxygen molecules required and explain why these counts differ.|One carbon dioxide|Two water|Four oxygen atoms|Two oxygen molecules|Each oxygen molecule contains two atoms|Distinguish molecules from individual atoms.
Propane contains three carbon and eight hydrogen atoms per molecule. For complete combustion of one molecule find the carbon dioxide and water counts. Show how many oxygen atoms each product group needs and give the total oxygen molecule count.|Three carbon dioxide|Four water|Six O atoms in carbon dioxide|Four O atoms in water|Five oxygen molecules|Check hydrogen pairs before counting oxygen.
A pan has a black deposit above a gas flame. Identify it, suggest a cause, name a possible poisonous gas and give two reasons the senses may miss that gas.|Carbon or soot|Limited oxygen or poor mixing|Carbon monoxide|Colourless|Odourless|Soot is visible. Carbon monoxide is a different product.
A pupil says clear exhaust proves complete combustion. Evaluate this using soot, an invisible carbon product, water and a better source of evidence.|Claim unsupported|No visible soot only|Carbon monoxide can be invisible|Water forms in either case|Use gas analysis for CO and other incomplete products|Limewater alone does not establish complete combustion.

Write the word equation for magnesium burning in oxygen. Explain why neither carbon dioxide nor water forms using atom conservation.|Magnesium + oxygen|Magnesium oxide|No carbon available|No hydrogen available|Atoms cannot be created by burning|Do not accept hydrocarbon products for a metal.
Explain why burning and melting magnesium differ. Include the role of oxygen, products, energy direction for each and particle identity during melting.|Burning uses oxygen|New oxide forms|Burning releases energy|Melting takes energy in|Same magnesium particles on melting|Changing state does not form oxide.
A metal sample of 12 g gives 20 g of oxide with none lost. Find the mass added with working. Name its source and explain why total mass stays constant in a sealed vessel.|20 − 12|8 g|Oxygen from the gas|Gas mass falls by 8 g|No atoms enter or leave|The added mass is not the mass of all the surrounding air.
A sealed vessel contains 40 g of metal and 16 g of oxygen with no other contents. All react to form one oxide. Find its mass with working. Predict the change in sealed vessel mass and explain at particle level.|40 + 16|56 g|Zero change|Atoms rearrange|No atoms cross vessel boundary|Distinguish the oxide mass from the change in vessel mass.
An open crucible gains less mass than expected. Suggest two distinct causes and one check for each. Explain why a balance reading alone cannot decide between them.|Some metal unreacted|Check for residual metal|Oxide escaped|Check for residue outside crucible|Both reduce the measured gain|Credit other plausible paired causes and checks.
A candle loses mass while a metal gains mass in separate open experiments. Account for both results, the role of oxygen in both and the result for each entire closed system.|Both use oxygen|Metal retains oxygen in solid|Wax forms gases|Gases escape candle balance|Both closed totals unchanged|Do not say wax turns into energy. Its atoms remain.

A teacher compares a smoky flame with a clean-looking one. Give a likely oxygen difference, name the smoke deposit, identify a possible toxic product and explain two limits of visual evidence.|Smoky flame may have less oxygen|Soot|Carbon monoxide|CO is invisible|Appearance cannot measure gas concentration|A clean appearance cannot guarantee complete combustion.
Explain why a candle needs ignition yet releases energy overall. Include activation energy, continuing fuel supply, the two physical changes in wax and the chemical step.|Ignition supplies activation energy|Wax melts|Wick supplies liquid|Liquid vaporises|Vapour burns and releases energy to sustain the cycle|The first energy input does not determine the net direction.
Equal masses of fuel heat identical water samples. A raises water from 21 to 31 °C and B from 26 to 30 °C. Compare rises, name the better heater in this trial and give two reasons the results alone cannot establish complete combustion.|A rises 10 °C|B rises 4 °C|A heats more|Heat losses may differ|Products were not tested|Accept differing starting temperatures affecting losses. Do not infer gas identity from heating.
Air and exhaust both turn limewater milky. Explain why, suggest two controls for comparing them, name a useful measurement and state one limit of the result.|Both contain carbon dioxide|Same limewater volume and concentration|Equal gas flow|Time to first cloudiness|Cannot rule out CO in exhaust|Accept another fair comparison. Carbon dioxide alone does not prove completeness.
A dry fuel contains only carbon and hydrogen. A teacher finds water and soot but no visible gas. Explain the source of both products, infer the type of combustion and explain why a gas test still matters.|Hydrogen joins oxygen|Forms water|Some carbon remains as soot|Incomplete combustion|Invisible gases such as CO may also form|Absence of visible gas is not evidence of absence.
Correct both claims and give an equation supporting one correction. “Every burning fuel makes carbon dioxide.” “Water droplets prove combustion was complete.”|Carbon must be present|Metals can form only an oxide in oxygen|Water can form in incomplete combustion|Check for CO or soot too|Magnesium + oxygen → magnesium oxide|Award the equation independently. A water test alone cannot identify the carbon products.
""")
