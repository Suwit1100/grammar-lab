import json,random,re,collections,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
P=ROOT/'src/data/question-bank.json'
b=json.loads(P.read_text())
if b['meta'].get('protected_topic_ids'):
    raise SystemExit('The V1.2 question bank is protected; do not regenerate it with expand_bank.py.')
b['questions']=[q for q in b['questions'] if not q['id'].startswith('GL2-')]
rng=random.Random(6712)
# Each rule: sentence frame, expected answer, three distractors, Thai rationale.
# Context slots vary independently across naturally compatible nouns and names.
contexts=[('Maya','the report','the office','the meeting','a new laptop'),('Daniel','the form','the library','the lesson','a blue notebook'),('Nina','the letter','the station','the interview','a new phone'),('Alex','the document','the school','the workshop','a black bag'),('Emma','the invoice','the hotel','the conference','a small camera'),('Leo','the email','the bank','the appointment','a red pen'),('Sara','the application','the clinic','the training session','a new watch'),('Ben','the file','the shop','the presentation','a green folder'),('Lina','the message','the airport','the event','a travel guide'),('Owen','the schedule','the museum','the discussion','a large umbrella'),('Grace','the contract','the factory','the inspection','a silver key'),('Sam','the plan','the campus','the briefing','a new bicycle'),('Anna','the receipt','the cafe','the class','a white shirt'),('Paul','the notice','the hospital','the examination','a brown wallet'),('Jane','the list','the park','the festival','a pair of shoes'),('Mark','the proposal','the college','the ceremony','a small suitcase'),('Lucy','the record','the gallery','the tour','a yellow coat'),('Tom','the invitation','the theater','the show','a digital clock'),('Eva','the summary','the laboratory','the review','a new textbook'),('Jack','the checklist','the community center','the seminar','a black jacket')]
R={}
def add(k, explanation, lines):
    for line in lines.strip().splitlines():
        if not line.strip():continue
        q,a,d1,d2,d3=line.strip().split('|')
        R.setdefault(k,[]).append((q,a,[d1,d2,d3],explanation))
# POS
add('parts_of_speech_adj','Adjective ขยายคำนามหรือเป็นส่วนเติมเต็มหลัง linking verb เช่น seem, look, feel.', '''
{x} gave a ____ answer during {e}.|clear|clearly|clarity|clearance
The instructions for {o} seem ____.|simple|simply|simplify|simplicity
{x} felt ____ after {e}.|relaxed|relaxation|relaxingly|relax
We need a ____ explanation of {o}.|brief|briefly|briefness|briefing
''')
add('parts_of_speech_adv','Adverb ขยายกริยาหรือ adjective; พิจารณาหน้าที่ในประโยค ไม่ใช่แค่คำลงท้าย -ly.', '''
{x} explained {o} ____.|clearly|clear|clarity|clearness
{x} checked {o} ____ before sending it.|carefully|careful|care|carefulness
The staff reacted ____ to the announcement at {p}.|calmly|calmness|calm|calming
The instructions were ____ difficult for beginners.|extremely|extreme|extremity|extremes
''')
add('parts_of_speech_part','-ed มักบอกความรู้สึกของผู้ได้รับผล; -ing มักบอกสิ่งที่ทำให้เกิดความรู้สึก.', '''
{x} was ____ by the unexpected news at {e}.|surprised|surprising|surprise|surprisingly
The long presentation left {x} feeling ____.|bored|boring|bore|boredom
{x} thought the documentary shown at {p} was ____.|fascinating|fascinated|fascination|fascinate
The instructions were so ____ that {x} asked for help.|confusing|confused|confusion|confuse
''')
add('parts_of_speech_compound','คำคุณศัพท์ประสมหน้าคำนามที่บอกจำนวนและหน่วย ใช้หน่วยรูปเอกพจน์และเชื่อมด้วย hyphen.', '''
{x} attended a ____ session at {p}.|two-hour|two-hours|two hour’s|two-hours-long
{x} took a ____ break before {e}.|ten-minute|ten-minutes|ten-minutes’|tens-minute
{x} submitted a ____ summary of {o}.|three-page|three-pages|three-pages’|threes-page
{x} bought a ____ ticket for the trip to {p}.|five-day|five-days|five-days’|fives-day
''')
add('parts_of_speech_noun','ตำแหน่งหลัง determiner หรือ adjective มักต้องการคำนาม ไม่ใช่กริยาหรือ adverb.', '''
{x} asked for an ____ of {o}.|explanation|explain|explanatory|explained
The ____ of {o} took {x} an hour.|preparation|prepare|prepared|preparatory
{x} thanked the staff for their ____ during {e}.|assistance|assist|assisted|assistive
We were impressed by the ____ of {o}.|accuracy|accurate|accurately|accurates
''')
# sentence structure
add('sentence_structure_noun','Noun phrase: determiner + adjective + noun; ส่วนขยายต้องอยู่ในตำแหน่งที่เหมาะสม.', '''
{x} purchased ____ before {e}.|a useful reference book|a reference useful book|useful a reference book|a book useful reference
{x} described {o} as ____.|an important document|important an document|an document important|document an important
At {p}, {x} found ____.|three empty rooms|empty three rooms|three rooms empty of|rooms three empty
{x} needs ____ for {e}.|a reliable internet connection|a connection internet reliable|reliable a internet connection|an internet reliable connection
''')
add('sentence_structure_adv','Adverb of frequency อยู่ก่อนกริยาหลักทั่วไปหรือหลัง be; adverb of manner มักอยู่ท้ายกรรม.', '''
Choose the correct word order: {x} / usually / checks / {o}.|{x} usually checks {o}.|Usually checks {x} {o}.|{x} checks usually {o}.|{o} usually {x} checks.
Choose the standard word order for a neutral statement about {x}.|{x} is often early for {e}.|{x} often early is for {e}.|{x} early often is for {e}.|Is {x} early often for {e}.
Choose the correct word order: {x} / carefully / read / {o}.|{x} read {o} carefully.|{x} read carefully it {o}.|Carefully read {x} {o}.|{x} carefully {o} read.
''')
add('sentence_structure_clause','ประโยคหลักต้องมีประธานและกริยาแท้; dependent clause เพียงลำพังไม่เป็นประโยคสมบูรณ์ในบริบทนี้.', '''
Which option is a complete sentence about {x} and {o}?|{x} submitted {o}.|Because {x} submitted {o}.|{x} submitting {o}.|After the submission of {o}.
Choose the complete independent clause about {x} at {p}.|{x} arrived at {p}.|When {x} arrived at {p}.|Having arrived at {p}.|The arrival of {x} at {p}.
Choose the correctly structured sentence about {x} and {o}.|{x} sent {o} to the manager.|{x} sending {o} to the manager.|Because {x} sent {o} to the manager.|{x} {o} to the manager.
''')
# nouns special standalone lexical bank
for singular,plural,d1,d2 in [('child','children','childs','childes'),('woman','women','womans','womanes'),('man','men','mans','manes'),('tooth','teeth','tooths','toothes'),('foot','feet','foots','feets'),('mouse','mice','mices','mousees'),('goose','geese','gooses','goosees'),('sheep','sheep','sheeps','sheepes'),('deer','deer','deers','deeres'),('city','cities','citys','cityes'),('baby','babies','babys','babyes'),('country','countries','countrys','countryes'),('box','boxes','boxs','boxies'),('bus','buses','bus','busies'),('leaf','leaves','leafs are','leafes'),('knife','knives','knifes are','knifees'),('wife','wives','wifes','wifees'),('thief','thieves','thiefs','thiefes'),('analysis','analyses','analysises','analysis are'),('criterion','criteria','criterions are','criteriones'),('phenomenon','phenomena','phenomenons are','phenomenas'),('potato','potatoes','potatos are','potatoies'),('tomato','tomatoes','tomatos are','tomatoies')]:
    # avoid forms that could be legitimate alternatives in a different context; explicit grammatical framing
    ds=[d for d in [d1,d2,singular+'ing',singular+'ly',singular+'ed'] if d!=plural][:3]
    add('nouns_count',f'รูปพหูพจน์มาตรฐานที่ใช้ในข้อนี้ของ {singular} คือ {plural}.',f'Choose the standard plural of "{singular}" in ordinary English.|{plural}|'+ '|'.join(ds))
for n,unit in [('advice','piece'),('information','piece'),('equipment','piece'),('furniture','piece'),('luggage','piece'),('news','piece'),('bread','slice'),('water','glass'),('rice','bowl'),('milk','glass'),('coffee','cup'),('paper','sheet'),('soap','bar'),('chocolate','piece'),('cheese','slice'),('juice','glass'),('flour','bag'),('salt','pinch'),('sugar','spoonful'),('oil','bottle')]:
    add('nouns_count',f'ในบริบทนี้ {n} ใช้เป็นนามนับไม่ได้; เมื่อต้องระบุจำนวนใช้หน่วยนับ เช่น two {unit}s of {n}.',f'{{x}} needs two ____ of {n}.|{unit}s|{unit}|{unit}es|{unit}ing' if not unit.endswith('s') else f'{{x}} needs two ____ of {n}.|{unit}s|{unit}|{unit}ed|{unit}ing')
add('nouns_count','คำนามนับไม่ได้ไม่เติม -s เมื่อใช้ในความหมายทั่วไป; นามนับได้พหูพจน์ใช้รูปพหูพจน์.', '''
{x} received some useful ____ about {e}.|information|informations|an information|informationes
{x} bought new ____ for {p}.|equipment|equipments|an equipment|equipmentes
There are several ____ in {o}.|errors|error|erroring|errores
{x} gave me two useful pieces of ____.|advice|advices|an advice|advises
''')
# determiners
add('determiners_quant','many/few ตามด้วยนามนับได้พหูพจน์; much/little ตามด้วยนามนับไม่ได้; ดูความหมายปริมาณด้วย.', '''
How ____ time does {x} need to finish {o}?|much|many|few|several
How ____ pages are in {o}?|many|much|little|a little
{x} has only a ____ minutes before {e}.|few|little|much|any
There is very ____ information about {e}.|little|few|many|several
''')
add('determiners_dem','this/that ใช้กับเอกพจน์; these/those ใช้กับพหูพจน์; this/these ใกล้ผู้พูด.', '''
{x} points to the books right here and says, "____ books are mine."|These|This|That|It
Holding one object, {x} says, "____ is mine."|This|These|Those|They
{x} points to the people far across the street: "____ people are waiting for a bus."|Those|That|This|It
Pointing at one building far away, {x} says, "____ building is closed."|That|Those|These|They
''')
add('determiners_article','a/an ใช้กับนามเอกพจน์ไม่เฉพาะเจาะจง โดยดูเสียงต้นคำ; the ใช้กับสิ่งที่ระบุชัด.', '''
{x} needs ____ umbrella because it is raining.|an|a|many|those
{x} is looking for ____ university that offers evening courses.|a|an|many|these
{x} bought ____ notebook and a pen. The notebook is blue.|a|an|many|these
{x} waited for ____ hour at {p}.|an|a|many|these
{x} found a key. ____ key belonged to the manager.|The|An|Many|These
''')
# pronouns
add('pronouns_pos','Possessive determiner ต้องมีคำนามตามหลัง; possessive pronoun ใช้แทนนามที่ทราบแล้ว.', '''
{x} and I checked ____ tickets before entering {p}.|our|ours|us|we
The students left ____ bags at {p}.|their|theirs|them|they
I own {o}; it is ____.|mine|my|me|I
The two employees own the equipment; it is ____.|theirs|their|them|they
''')
add('pronouns_indef','Indefinite pronoun ใช้แทนบุคคลหรือสิ่งไม่ระบุชื่อ; another ใช้หมายถึงอีกหนึ่งจากหลายตัวเลือก.', '''
{x} looked inside the empty room and saw ____.|nobody|anybody else were|everybody are|somebody were
There are many pens available. {x} wants ____ one.|another|others|each others|theirs
{x} invited everyone, but ____ came; the room stayed empty.|nobody|everybody|all of them|someone
The two boxes are identical. One is open and ____ is closed.|the other|others|another ones|each others
''')
add('pronouns_subject','Subject pronoun อยู่ตำแหน่งประธาน เช่น I, he, she, we, they.', '''
{x} and I work at {p}. ____ are colleagues.|We|Us|Our|Ours
The documents are ready. ____ are on the desk.|They|Them|Their|Theirs
My brother and sister attended {e}. ____ enjoyed it.|They|Them|Their|Theirs
I spoke to my mother because ____ needed help.|she|her|hers|herself
''')
add('pronouns_object','Object pronoun ใช้หลังคำกริยาหรือบุพบท เช่น me, him, her, us, them.', '''
{x} invited my brother and me to {e}. Please send ____ the details.|us|we|our|ours
The students are here; {x} is going to help ____.|them|they|their|theirs
I called my sister because I needed to speak to ____.|her|she|hers|herself
My parents gave ____ a gift yesterday.|me|I|my|mine
''')
add('pronouns_ref','Reflexive pronoun ใช้เมื่อประธานและกรรมอ้างถึงบุคคลเดียวกัน หรือเน้นว่าทำเอง.', '''
I repaired the chair by ____.|myself|me|mine|my
The children prepared their lunch by ____.|themselves|themselfs|theirselves|they
We introduced ____ to the new staff at {p}.|ourselves|ourselfs|ours|we
You and your brother should be proud of ____.|yourselves|yourself|yours|youre
''')
add('pronouns_recip','each other ใช้แสดงการกระทำต่อกันระหว่างคนตั้งแต่สองคนขึ้นไป.', '''
{x} and a colleague exchanged phone numbers so they could contact ____.|each other|each others|each another|one others
The two teams helped ____ during {e}.|each other|each others|other each|one others
The twins look so alike that people often mistake them for ____.|each other|each others|each another|other one
''')
# agreement
add('subject_verb_agreement_main','หาประธานหลัก ไม่ใช่คำนามที่อยู่ใกล้กริยาที่สุด; เอกพจน์ใช้ is/has หรือ V-s.', '''
The list of items for {e} ____ on the desk.|is|are|were|have
The employees at {p} ____ ready for {e}.|are|is|was|has
Each of the students ____ a copy of {o}.|has|have|are having|were having
The number of applicants for {e} ____ increasing.|is|are|have|were
A number of people ____ waiting outside {p}.|are|is|has|was
''')
add('subject_verb_agreement_proximity','Either/or และ neither/nor ใช้กริยาตามประธานที่ใกล้ที่สุดตามแนวข้อสอบมาตรฐาน.', '''
Neither the assistants nor the manager ____ at {p} now.|is|are|were|have
Either the manager or the assistants ____ responsible for {o}.|are|is|has|was
Not only {x} but also the other employees ____ attending {e} now.|are|is|has|was
Neither the students nor their teacher ____ available now.|is|are|have|were
''')
add('subject_verb_agreement_relative','กริยาใน relative clause สอดคล้องกับคำนามที่ relative pronoun แทน.', '''
The worker who ____ at {p} is my friend.|works|work|are working|were working
The workers who ____ at {p} are experienced.|work|works|is working|has worked
{x} knows a student who ____ two languages fluently.|speaks|speak|are speaking|have spoken
The books that ____ on the table belong to {x}.|are|is|has|was
''')
# tense rules
add('tenses_pp','Present Perfect: have/has + V3; เหตุการณ์เชื่อมกับปัจจุบันหรือเริ่มในอดีตและยังต่อเนื่อง.', '''
{x} ____ at {p} since 2020 and still works there.|has worked|worked|works|had worked
{x} cannot find {o}; it seems that someone ____ it.|has taken|take|takes|taking
So far, {x} ____ three copies of {o}.|has printed|printed yesterday|prints yesterday|had print
''')
add('tenses_past','Past Simple: V2 สำหรับเหตุการณ์ที่จบแล้วในอดีตและมีเวลาที่สิ้นสุดชัดเจน.', '''
{x} ____ {o} yesterday.|submitted|has submitted|submits|will submit
Last Monday, {x} ____ at {p} at exactly nine.|arrived|has arrived|arrives|will arrive
{x} ____ a ticket for {e} two days ago.|bought|has bought|buys|will buy
''')
add('tenses_pastperf','Past Perfect: had + V3 สำหรับเหตุการณ์ที่เสร็จก่อนจุดอ้างอิงในอดีต.', '''
By the time {x} arrived yesterday, the staff ____ {o}.|had already prepared|have already prepared|will have prepared|are preparing
When {x} reached {p} yesterday, the last bus ____ already ____.|had / left|has / left|will / leave|is / leaving
{x} could not enter {e} because the doors ____ before the arrival.|had closed|have close|will close|are close
''')
add('tenses_pastmix','Past Continuous เป็นเหตุการณ์ที่ดำเนินอยู่; Past Simple เป็นเหตุการณ์สั้นที่เข้ามาแทรก.', '''
While {x} was reading {o}, the phone ____.|rang|has rung|rings tomorrow|will ring
{x} ____ {o} when the lights went out.|was reading|has reading|will read|is reading
The alarm rang while {x} ____ at {p}.|was working|has worked|will work|is working
''')
add('tenses_mix','พิจารณาเวลาของแต่ละเหตุการณ์; คำบอกเวลาที่จบแล้วใช้ Past Simple และ so far เชื่อมกับปัจจุบัน.', '''
{x} submitted {o} yesterday and ____ two more so far today.|has submitted|submits yesterday|had submit|will submitted
{x} usually arrives early, but yesterday ____ late.|arrived|has arrive|arrives|will arrive
{x} worked at {p} last year and ____ there now.|is not working|did not working|has not work|will not worked
''')
add('tenses_pastcont','Past Continuous: was/were + V-ing สำหรับสิ่งที่กำลังเกิดขึ้น ณ เวลาหนึ่งในอดีต.', '''
At 9 p.m. yesterday, {x} ____ {o} when I called.|was checking|is checking|has checked|will be checking
While the others were talking, {x} ____ notes.|was taking|is taking|will take|has take
At that moment yesterday, {x} ____ outside {p}.|was waiting|is waiting|will wait|has wait
''')
add('tenses_prescont','Present Continuous: am/is/are + V-ing สำหรับเหตุการณ์ที่กำลังเกิดขึ้นขณะพูด.', '''
Look! {x} ____ toward {p}.|is walking|walk yesterday|had walking|will walked
Please be quiet. {x} ____ {o} right now.|is reading|read yesterday|has reading|was read
Listen! The speaker ____ {e} now.|is introducing|introduced tomorrow|has introducing|will introduced
''')
add('tenses_time','since + จุดเริ่มต้น; for + ระยะเวลา; ago ใช้ระยะเวลาย้อนจากปัจจุบัน.', '''
{x} has lived near {p} ____ 2021.|since|for|ago|during of
{x} has worked at {p} ____ three years.|for|since|ago|at
{x} moved to the city two years ____.|ago|since|for|until of
''')
add('tenses_ppcont','Present Perfect Continuous: have/has been + V-ing เน้นการกระทำต่อเนื่องจนถึงปัจจุบัน.', '''
{x} is still waiting. The wait began two hours ago. {x} ____ for two hours.|has been waiting|had been waiting tomorrow|is waited|has been wait
{x} is tired because of the work that began this morning and is still ongoing. {x} ____ all morning.|has been working|had been work|has working|will have worked yesterday
''')
add('tenses_schedule','Present Simple ใช้บอกตารางเวลาที่กำหนดไว้; เลือกรูปกริยาที่สอดคล้องกับประธาน.', '''
According to the timetable, the bus to {p} ____ at six tomorrow.|leaves|leave|leaving|has leave
The published schedule says {e} ____ at nine next Monday.|starts|start|starting|has start
''')
add('tenses_present','Present Simple ใช้กับกิจวัตรและข้อเท็จจริง; ประธานเอกพจน์บุรุษที่สามเติม s/es.', '''
{x} usually ____ to {p} by bus.|goes|go|going|gone
Every Monday, {x} ____ {o} before lunch.|checks|check|checking|checked tomorrow
{x} ____ a glass of water every morning.|drinks|drink|drinking|drunk
''')
add('tenses_future','Future Simple: will + V1; หลัง will ไม่เติม s หรือใช้ V2/V-ing โดยตรง.', '''
I promise that {x} will ____ {o} tomorrow.|send|sends|sent|sending
{x} thinks the team ____ the work next week.|will finish|will finished|will finishing|will finishes
''')
add('tenses_going','be going to + V1 ใช้กับแผนหรือหลักฐานที่บ่งชี้เหตุการณ์ในอนาคต.', '''
{x} has decided on a plan: {x} is going to ____ {o} this evening.|review|reviews|reviewed|reviewing
The sky is very dark over {p}. It is going to ____.|rain|rains|rained|raining
''')
add('tenses_pastperfcont','Past Perfect Continuous: had been + V-ing เน้นระยะเวลาก่อนจุดอ้างอิงในอดีต.', '''
By the time {e} began yesterday, {x} ____ for two hours without a break.|had been waiting|has been waiting|will have been waiting|had been wait
{x} was exhausted yesterday because of continuous work before the break. {x} ____ all morning.|had been working|has been working|will be working|had working
''')
add('tenses_finite','ประโยคหลักต้องมีกริยาแท้ที่ผันตาม tense และประธาน; V-ing/to V1 ลำพังไม่เป็นกริยาแท้.', '''
{x} ____ {o} every Friday.|reviews|reviewing|to review|reviewed tomorrow
The staff ____ at {p} yesterday.|worked|working|to work|works tomorrow
''')
add('tenses_presmix','Present Simple ใช้กับกิจวัตร; Present Continuous ใช้กับสิ่งที่กำลังเกิดขึ้นชั่วคราว.', '''
{x} usually works at {p}, but right now ____ from home.|is working|work|has working|worked tomorrow
{x} normally checks {o} in the morning, but today at this moment ____ a call.|is taking|take|had taking|will took
''')
add('tenses_futureperfcont','Future Perfect Continuous: will have been + V-ing เน้นระยะเวลาต่อเนื่องจนถึงจุดในอนาคต.', '''
By next June, {x} ____ at {p} continuously for ten years.|will have been working|will have been work|has been work|had been work
By 6 p.m. tomorrow, {x} ____ for five hours without a break.|will have been studying|will have been study|will been studying|had been study
''')
add('tenses_timeclause','ใน future time clause หลัง when/as soon as/before โดยทั่วไปใช้ Present Simple แม้พูดถึงอนาคต.', '''
I will call {x} as soon as the bus ____ at {p}.|arrives|will arrives|arriving|will arrived
{x} will check {o} before the meeting ____.|begins|will begins|beginning|will began
''')
add('tenses_futuremix','Future Continuous: will be + V-ing; Future Perfect: will have + V3; เลือกตามจุดเวลาและความหมาย.', '''
At this time tomorrow, {x} will be ____ at {p}.|working|worked|works|work
By next Friday, {x} will have ____ {o}.|finished|finish|finishing|finishes
''')
add('tenses_futureperf','Future Perfect: will have + V3 สำหรับเหตุการณ์ที่จะเสร็จภายในจุดเวลาในอนาคต.', '''
By the time {e} starts tomorrow, {x} ____ {o}.|will have completed|will have complete|will has completed|will having completed
By next Monday, {x} will have ____ the training at {p}.|finished|finish|finishes|finishing
''')
add('tenses_futurecont','Future Continuous: will be + V-ing สำหรับเหตุการณ์ที่จะกำลังดำเนินอยู่ ณ เวลาในอนาคต.', '''
At 9 a.m. tomorrow, {x} ____ at {p}; please call later.|will be working|will be worked|will working|will be work
At this time next week, {x} will be ____ {e}.|attending|attended|attends|attend
''')
# non-finite verb
add('non_finite_verb_ger','กริยากลุ่ม enjoy, avoid, finish, consider, suggest ตามด้วย V-ing เมื่อมีกริยาอีกตัวเป็นกรรม.', '''
{x} enjoys ____ at {p}.|working|to work|work|worked
{x} avoided ____ about {o}.|talking|to talk|talk|talked
{x} finished ____ {o} before {e}.|reading|to read|read|reads
{x} suggested ____ early for {e}.|leaving|to leave|leave|left
''')
add('non_finite_verb_inf','กริยา decide, hope, agree, refuse, plan ตามด้วย to + V1.', '''
{x} decided ____ {o}.|to review|review|reviewed|reviewing
{x} hopes ____ {e}.|to attend|attend|attended|attending
{x} agreed ____ at {p}.|to meet|meeting|meet|met
{x} refused ____ {o} without permission.|to sign|signing|sign|signed
''')
add('non_finite_verb_mean','remember/forget + V-ing หมายถึงความทรงจำเกี่ยวกับสิ่งที่ทำแล้ว; + to V1 หมายถึงจำ/ลืมที่จะทำ; stop + V-ing คือเลิกทำ.', '''
{x} forgot ____ {o}, so it was never sent.|to send|sending|send|sent
{x} remembers ____ {p} as a child.|visiting|to visit|visit|visited
{x} stopped ____ sugary drinks and now drinks only water.|buying|to buy|buy|bought
{x} was tired, so stopped walking ____ a rest.|to have|having|have|had
''')
add('non_finite_verb_caus','have/make/let + คน + V1; get + คน + to V1; have/get + สิ่งของ + V3 เมื่อต้องการให้ผู้อื่นทำให้.', '''
{x} had the technician ____ the printer at {p}.|repair|to repair|repaired|repairs
{x} had {o} ____ by the assistant.|printed|print|to print|prints
{x} got a colleague ____ {o}.|to check|check|checked|checks
The manager made {x} ____ {o}.|rewrite|to rewrite|rewrote|rewrites
''')
add('non_finite_verb_obj','want/ask/encourage + object + to V1; let/make + object + V1.', '''
The manager asked {x} ____ {o}.|to send|send|sending|sent
We encouraged {x} ____ {e}.|to attend|attend|attending|attended
The supervisor let {x} ____ early.|leave|to leave|left|leaves
''')
add('non_finite_verb_part','Participle phrase ขยายประธานหลัก; V-ing สำหรับผู้กระทำ และ V3 สำหรับผู้ถูกกระทำ.', '''
____ {o} carefully, {x} noticed a mistake.|Reading|Readed|Reads|To reading
____ by the manager, {o} was ready for publication.|Approved|Approving|Approves|Approve
____ at {p}, {x} called a colleague.|Arriving|Arrives|Arrived at by|To arriving
''')
add('non_finite_verb_prep','หลัง preposition หากใช้กริยา ให้ใช้ V-ing เช่น after doing, without doing, interested in doing.', '''
{x} left {p} without ____ goodbye.|saying|to say|say|said
{x} is interested in ____ more about {e}.|learning|to learn|learn|learned
After ____ {o}, {x} went home.|finishing|to finish|finish|finished
''')
add('non_finite_verb_both','start/begin/continue ใช้ได้ทั้ง V-ing และ to V1 ในหลายบริบท; ข้อนี้ให้เลือกเฉพาะรูปที่ถูกจากตัวเลือก.', '''
{x} began ____ {o} after lunch.|reading|read|reads|to reading
{x} started ____ at {p} last year.|to work|work|worked|to working
{x} continued ____ {o} despite the noise.|writing|write|wrote|to writing
''')
add('non_finite_verb_wh','WH-word + to V1 ใช้บอกวิธีหรือสิ่งที่จะทำ เช่น how to use, what to do.', '''
{x} knows how ____ {o}.|to prepare|prepare|preparing|prepared
{x} could not decide where ____ before {e}.|to go|go|going|went
{x} asked what ____ next.|to do|do|doing|done
''')
add('non_finite_verb_perception','hear/see + object + V1 หรือ V-ing; รูป V-ing เน้นการกระทำกำลังดำเนินอยู่.', '''
{x} could hear people ____ in the next room.|talking|to talk|talks|to talking
{x} saw the bus ____ away from {p}.|drive|to drive|drives|drove
{x} watched the children ____ in the park.|playing|to play|plays|played
''')
add('non_finite_verb_bare','หลัง modal และ let/make + object ใช้ bare infinitive หรือ V1 ไม่ใส่ to.', '''
{x} must ____ {o} today.|finish|to finish|finished|finishing
The teacher let {x} ____ the classroom.|leave|to leave|left|leaves
{x} would rather ____ at home.|stay|to stay|stayed|staying
''')
# passive
add('passive_voice_past','Past Simple Passive: was/were + V3; ประธานรับการกระทำในอดีต.', '''
{o} ____ by {x} yesterday.|was submitted|was submitting|has submitted|is submitted tomorrow
The invitations for {e} ____ last Monday.|were sent|was sent|were sending|are sent tomorrow
The building near {p} ____ in 1990.|was built|built itself|is building|has build
''')
add('passive_voice_present','Present Simple Passive: am/is/are + V3 สำหรับกิจวัตรหรือข้อเท็จจริงที่ประธานถูกกระทำ.', '''
{o} ____ every Monday by the staff.|is checked|checks|are checked|is checking
Visitors at {p} ____ to show identification.|are required|is required|are requiring|requires
The rooms at {p} ____ daily by the cleaning team.|are cleaned|is cleaned|are cleaning|cleans
''')
add('passive_voice_perfect','Perfect Passive: have/has/had + been + V3; เน้นผลของการกระทำต่อประธาน.', '''
{o} has already been ____ by {x}.|signed|sign|signing|signs
All the tickets for {e} have been ____.|sold|sell|selling|sells
By the time {x} arrived yesterday, {o} had been ____.|printed|print|printing|prints
''')
add('passive_voice_modal','Modal Passive: modal + be + V3 เช่น must be completed.', '''
{o} must ____ before {e}.|be checked|be checking|checked|be check
The rules at {p} should ____ by every visitor.|be followed|be following|followed|be follow
The application can ____ online.|be submitted|submitted|be submit|be submitting
''')
add('passive_voice_inf','Passive infinitive: to be + V3 เมื่อต้องการให้ประธาน/กรรมได้รับการกระทำ.', '''
{o} needs to be ____ before {e}.|approved|approve|approving|approves
{x} expects the package to be ____ tomorrow.|delivered|deliver|delivering|delivers
The equipment at {p} has to be ____ regularly.|inspected|inspect|inspecting|inspects
''')
# relative
add('relative_clause_full','Relative pronoun เชื่อมส่วนขยายคำนาม: who แทนคน, which แทนสิ่งของ, whose แสดงเจ้าของ, where แทนสถานที่ในหน้าที่ adverb.', '''
{x}, ____ works at {p}, is my colleague.|who|which|whose|where
{o}, ____ was approved yesterday, is on the desk.|which|who|where|whose
The student ____ bag was lost at {p} reported it.|whose|who|which|where
This is the building ____ {x} works.|where|who|whose|whom
The employee to ____ {x} spoke was helpful.|whom|which|whose|where
''')
add('relative_clause_redactive','ลดรูป relative clause แบบ active ด้วย V-ing เมื่อคำนามเป็นผู้กระทำ.', '''
The people ____ outside {p} are waiting for {e}.|standing|stood|stand|are stand
The employee ____ {o} is {x}.|checking|checked by|checks|is check
The students ____ in {e} received certificates.|participating|participate|participates|are participate
''')
add('relative_clause_redpass','ลดรูป relative clause แบบ passive ด้วย V3 เมื่อคำนามเป็นผู้ถูกกระทำ.', '''
{o} ____ by {x} is on the desk.|prepared|preparing|prepares|was prepare
The tickets ____ online are valid for {e}.|purchased|purchasing|purchase|are purchase
The goods ____ to {p} yesterday were damaged.|delivered|delivering|deliver|were deliver
''')
# prepositions
add('preposition_coll','คำศัพท์บางคำใช้คู่กับ preposition เฉพาะ ต้องจำเป็นวลีและสังเกตความหมาย.', '''
{x} is interested ____ learning about {e}.|in|on|at|to
{x} is responsible ____ preparing {o}.|for|with|at|of
{x} apologized ____ being late for {e}.|for|at|with|of
{x} is good ____ solving problems.|at|to|of|with
{x} depends ____ public transport to reach {p}.|on|at|in|to
{x} agreed ____ the manager's suggestion.|with|at|in|to of
''')
add('preposition_place','บุพบทสถานที่บอกตำแหน่งสัมพันธ์หรือทิศทาง; between ใช้กับจุดอ้างอิงสองจุด.', '''
{x} put the key ____ the closed drawer and shut it.|inside|above|outside|across
The shop is ____ the bank and the library.|between|among of|under of|across of
{x} walked ____ the room through the doorway.|into|onto|above|between
The lamp hangs from the ceiling directly ____ the table.|above|inside|underneath|through
''')
add('preposition_time','at + เวลาตามนาฬิกา; on + วัน/วันที่; in + เดือน/ปี/ช่วงเวลา.', '''
{x} will arrive at {p} ____ 8:30 a.m.|at|on|in|of
{x} will attend {e} ____ Monday.|on|in|at|of
{x} started working at {p} ____ 2022.|in|on|at|of
{x} will visit {p} ____ the morning.|in|on|at|of
''')
add('preposition_agent','by + ผู้กระทำใน passive voice; with + เครื่องมือที่ใช้กระทำ.', '''
{o} was signed ____ {x}.|by|at|on|of
{x} broke the window ____ a stone.|with|at|of|to
The novel was written ____ a famous author.|by|on|at|of
The equipment at {p} was repaired ____ a qualified technician.|by|of|at|on
''')
# conjunction
add('conjunction_time','คำเชื่อมเวลา when/while/before/after ตามด้วย clause; เลือกคำที่สอดคล้องกับลำดับเหตุการณ์.', '''
{x} checked {o} ____ sending it; the check happened first.|before|after|because of|despite of
{x} was reading {o} ____ the phone rang.|when|during|despite|because of
{x} waited at {p} ____ the doors opened, then went inside.|until|during|despite|because of
''')
add('conjunction_cause','because + S + V; because of + noun phrase; บอกสาเหตุของเหตุการณ์.', '''
{x} stayed home ____ it was raining heavily.|because|because of|despite of|due
{x} was late for {e} ____ heavy traffic.|because of|because|although|even though
{x} left {p} early ____ feeling unwell.|because of|because|although|even though
''')
add('conjunction_contrast','although/even though + clause; despite/in spite of + noun phrase หรือ V-ing.', '''
____ {x} was tired, the work continued.|Although|Despite|In spite of|Because of
{x} attended {e} ____ the heavy rain.|despite|although|even though|but of
____ being busy, {x} helped a colleague.|In spite of|Although|Even though|But of
''')
add('conjunction_purpose','so that + clause; in order to + V1 ใช้บอกจุดประสงค์.', '''
{x} left early ____ arrive at {p} on time.|in order to|so that|because of|although
{x} spoke slowly ____ everyone could understand.|so that|in order to|because of|despite
{x} saved a copy of {o} ____ avoid losing it.|to|so that|because of|although
''')
add('conjunction_example','คำเชื่อมความหมาย: for example ยกตัวอย่าง, however ขัดแย้ง, therefore ผลลัพธ์, in addition เพิ่มข้อมูล.', '''
{x} missed the last bus. ____, a taxi was available.|However|Therefore of|For example of|Because of
The deadline was extended. ____, {x} had more time to finish {o}.|Therefore|Although|Because|Despite
{x} needs several office supplies; ____, pens and paper.|for example|although|because of|despite
''')
# comparison
add('comparison_comp','ขั้นกว่า: adjective สั้นเติม -er หรือ adjective ยาวใช้ more; ตามด้วย than.', '''
{o} is ____ than the previous version.|longer|longest|more longer|long
{x} found {e} ____ than expected.|more difficult|most difficult|difficulter|more difficultest
The new route to {p} is ____ than the old one.|shorter|shortest|more shorter|short
''')
add('comparison_super','ขั้นสูงสุด: the + -est หรือ the most + adjective เมื่อเปรียบเทียบกับทั้งกลุ่ม.', '''
This is ____ of all the rooms at {p}.|the largest|larger|the most largest|more large
{x} chose ____ option of the three.|the cheapest|cheaper|the more cheap|cheaply
{o} is ____ document in the entire file.|the most important|more important|the importantest|most importantly
''')
add('comparison_double','The + comparative, the + comparative แสดงว่าคุณสมบัติสองอย่างเปลี่ยนตามกัน.', '''
The harder {x} studies, ____ the results become.|the better|better than|the best|more good
The earlier {x} leaves, ____ the wait at {p} will be.|the shorter|shortest|shorter than|more shorter
The more {x} practices, ____ it becomes.|the easier|the easiest|more easy than|easiest than
''')
add('comparison_equal','as + adjective/adverb รูปปกติ + as ใช้แสดงความเท่ากัน.', '''
{o} is as ____ as the original.|clear|clearer|clearest|more clear
{x} can run as ____ as a trained athlete.|fast|faster|fastest|more faster
The new room at {p} is as ____ as the old one.|comfortable|more comfortable|most comfortable|comfortably
''')
# parallel
add('parallel_structure_form','รายการที่เชื่อมด้วย and/or ต้องใช้รูปคำหรือโครงสร้างที่สอดคล้องกัน.', '''
{x} likes reading, writing, and ____ stories.|telling|to tell|tells|told
The job requires patience, accuracy, and ____.|creativity|creative|creatively|create
{x} will review {o}, answer questions, and ____ the meeting.|lead|leading|led|leads
{x} wants to read, to write, and ____ more about {e}.|to learn|learning|learns|learned
''')
add('parallel_structure_pair','คำเชื่อมคู่ต้องใช้คู่ที่ถูกต้อง เช่น either/or, neither/nor, both/and, not only/but also.', '''
{x} can visit either {p} ____ the library.|or|nor|and|but
Neither {x} ____ the manager attended {e}.|nor|or|and|but
Both {x} ____ the assistant signed {o}.|and|or|nor|but
{x} is not only skilled ____ also reliable.|but|nor|or|and
''')
# conditionals
add('conditional_one','If-clause type 1: if + Present Simple, will + V1 สำหรับเงื่อนไขอนาคตที่เป็นไปได้.', '''
If {x} finishes {o} today, we ____ it tomorrow.|will send|would sent|will sent|would have send
If it rains tomorrow, {x} will ____ at home.|stay|stayed|staying|stays
If {x} ____ early tomorrow, we will meet at {p}.|arrives|will arrives|arriving|arrived yesterday
''')
add('conditional_two','If-clause type 2: if + Past Simple, would + V1 สำหรับสถานการณ์สมมติปัจจุบัน/อนาคต.', '''
If {x} had more free time, {x} would ____ {e}.|attend|attended|attending|attends
{x} does not have a car. If {x} had one, the trip to {p} ____ easier.|would be|will been|would was|would being
If I ____ you, I would check {o} again.|were|am|will be|have been
''')
add('conditional_three','If-clause type 3: if + had + V3, would have + V3 สมมติสิ่งที่ไม่ได้เกิดขึ้นในอดีต.', '''
If {x} had left earlier yesterday, {x} would have ____ {e}.|attended|attend|attending|attends
If {x} ____ {o} yesterday, we would have received it.|had sent|has sent|will send|would have send
If we had checked the address, we ____ the right building yesterday.|would have found|will have find|would found|would have find
''')
add('conditional_unless','unless = if ... not; ใช้เมื่อหมายถึงเว้นแต่เงื่อนไขนั้นเกิดขึ้น.', '''
{x} cannot enter {p} ____ a ticket is shown.|unless|because of|despite|although of
____ {x} submits {o} by Friday, it will be late.|Unless|Because of|Despite|During
You will miss {e} unless you ____ now.|leave|will leaves|leaving|left yesterday
''')
add('conditional_zero','If-clause type 0: if + Present Simple, Present Simple สำหรับความจริงทั่วไปหรือผลตามกฎ.', '''
If water reaches 100°C at standard atmospheric pressure, it ____.|boils|boiling|boiled yesterday|boil
If you mix red and blue paint, you ____ purple.|get|gets|getting|got tomorrow
If ice warms above its melting point, it ____.|melts|melt|melting|melted tomorrow
''')
for a,b1,b2,b3,b4 in [
('you freeze water','it turns into ice','it turn into ice','it turning into ice','it turned into ice tomorrow'),
('you heat ice','it melts','it melt','it melting','it melted tomorrow'),
('a plant receives no light for a long time','it usually dies','it usually die','it usually dying','it usually died tomorrow'),
('you press this switch','the light comes on','the light come on','the light coming on','the light came on tomorrow'),
('the temperature falls below freezing','water can freeze','water can freezes','water can froze','water can freezing'),
('you add salt to water','the salt dissolves','the salt dissolve','the salt dissolving','the salt dissolved tomorrow'),
('a person exercises','the heart usually beats faster','the heart usually beat faster','the heart usually beating faster','the heart usually beaten faster'),
('you divide an even integer by two','you get an integer','you gets an integer','you getting an integer','you got an integer tomorrow'),
('metal gets hot','it usually expands','it usually expand','it usually expanding','it usually expanded tomorrow'),
('you drop a ball near Earth’s surface','it falls','it fall','it falling','it fell tomorrow'),
('you mix yellow and blue paint','you usually get green','you usually gets green','you usually getting green','you usually got green tomorrow'),
('you touch a hot pan','your skin can burn','your skin can burns','your skin can burnt','your skin can burning'),
('a battery runs out of power','the device stops working','the device stop working','the device stopping working','the device stopped working tomorrow'),
('you enter the wrong password','the system rejects it','the system reject it','the system rejecting it','the system rejected it tomorrow'),
('the sun sets','it becomes darker outside','it become darker outside','it becoming darker outside','it became darker outside tomorrow'),
('a triangle has three equal sides','it is equilateral','it are equilateral','it being equilateral','it be equilateral'),
('you multiply a number by zero','you get zero','you gets zero','you getting zero','you got zero tomorrow'),
('a person drinks too little water','they may become dehydrated','they may becomes dehydrated','they may became dehydrated','they may becoming dehydrated'),
('the printer has no paper','it cannot print','it cannot prints','it cannot printed','it cannot printing'),
('you press the brake pedal','the car slows down','the car slow down','the car slowing down','the car slowed down tomorrow')]:
    add('conditional_zero','Type 0 ใช้แสดงผลทั่วไปหรือกฎที่เกิดซ้ำ; ประธานและกริยาต้องสอดคล้องกัน (กริยาหลัง modal ใช้ V1).',f'If {a}, ____.|{b1}|{b2}|{b3}|{b4}')
# modals
add('modal_verb_deduce','must ใช้สรุปว่ามีความเป็นไปได้สูง; might ใช้เมื่อไม่แน่ใจ; can’t ใช้สรุปว่าเป็นไปไม่ได้.', '''
The lights are on and I can hear {x}'s voice inside. {x} ____ be there.|must|musts|must to|must be to
I am not sure where {x} is. {x} ____ be at {p}.|might|mights|might to|might be to
{x} is definitely in another country today, so {x} ____ be in this room.|cannot|can to not|must not to|cannot to
''')
add('modal_verb_better','had better + V1; รูปปฏิเสธคือ had better not + V1.', '''
{x} had better ____ {o} before the deadline.|submit|to submit|submitted|submitting
{x} had better not ____ late for {e}.|be|to be|been|being
We had better ____ at {p} before dark.|arrive|to arrive|arrived|arriving
''')
add('modal_verb_perfect','modal + have + V3 ใช้ประเมินเหตุการณ์ในอดีต; should have หมายถึงควรทำแต่ไม่ได้ทำในบริบทนี้.', '''
{x} missed {e} yesterday. {x} should have ____ earlier.|left|leave|leaving|leaves
The office is empty. The staff must have ____ home.|gone|go|going|goes
{x} might have ____ {o} by mistake.|deleted|delete|deleting|deletes
''')
# questions
add('question_structure_wh','เลือก WH-word ตามข้อมูลที่ถาม เช่น where สถานที่, when เวลา, why เหตุผล, whose ความเป็นเจ้าของ.', '''
A: ____ did {x} go? B: To {p}.|Where|When|Why|Whose
A: ____ did {x} arrive? B: At 8 a.m.|When|Where|Who|Whose
A: ____ did {x} leave early? B: Because the bus was coming.|Why|Where|When|Whose
A: ____ bag is this? B: It belongs to {x}.|Whose|Who|When|Why
''')
add('question_structure_tag','Question tag มาตรฐาน: ประโยคบอกเล่าใช้ tag ปฏิเสธ; ประโยคปฏิเสธใช้ tag บอกเล่า; กริยาช่วยและสรรพนามต้องตรง.', '''
The documents are ready, ____?|aren't they|isn't it|are they|don't they
You didn't attend {e}, ____?|did you|didn't you|do you|don't you
{x} and I can enter {p}, ____?|can't we|can we|can't they|don't we
Let's start {e}, ____?|shall we|do we|will they|aren't we
''')
# special
add('special_structures_subj','Mandative subjunctive: recommend/insist/important + that + S + V1 รูปพื้นฐาน ไม่เติม s.', '''
Choose the formal mandative subjunctive: The manager insists that {x} ____ {o} today.|submit|submits|submitted|submitting
Choose the formal mandative subjunctive: It is essential that {x} ____ on time.|be|is|was|being
The committee demands that the report ____ revised. (Formal subjunctive)|be|is|was|being
''')
add('special_structures_agree','ตอบเห็นด้วยกับประโยคบอกเล่าใช้ So + auxiliary + subject; ปฏิเสธใช้ Neither/Nor + auxiliary + subject.', '''
A: I enjoyed {e}. B: So ____ I.|did|do|am|have
A: I cannot attend {e}. B: Neither ____ I.|can|do|am|have
A: I am ready. B: So ____ I.|am|do|did|have
''')
add('special_structures_wish','wish + past simple สำหรับความจริงปัจจุบันที่อยากให้ต่างไป; wish + past perfect สำหรับความเสียดายอดีต.', '''
{x} missed {e} yesterday and wishes {x} had ____ it.|attended|attend|attending|attends
I have no car. I wish I ____ one now.|had|have|will have|having
{x} wishes the weather ____ better right now.|were|will be|has be|being
''')
add('special_structures_so','so + adjective/adverb + that + clause บอกระดับมากจนเกิดผล.', '''
{o} was ____ confusing that {x} asked for help.|so|such|too much|enough
{x} spoke ____ quietly that nobody could hear.|so|such|too much|enough
The room at {p} was so cold ____ everyone left.|that|to|of|than
''')
add('special_structures_rather','would rather + V1 เมื่อต้องการทำเอง; would rather + subject + past simple เมื่อต้องการให้ผู้อื่นทำในปัจจุบัน/อนาคต.', '''
{x} would rather ____ at home tonight.|stay|to stay|staying|stayed
I would rather {x} ____ tomorrow instead of today. (Use the standard unreal-past form.)|came|will come|coming|to come
{x} would rather not ____ {e}.|attend|to attend|attended|attending
''')
add('special_structures_too','too + adjective/adverb + to V1 สื่อว่ามากเกินกว่าจะทำได้.', '''
{o} is too long ____ in five minutes.|to read|read|reading|reads
{x} was too tired ____ after {e}.|to work|working|worked|works
The box is too heavy for {x} ____ alone.|to lift|lifting|lifted|lifts
''')
add('special_structures_neg','any ในประโยคปฏิเสธ; หลีกเลี่ยง double negative ในภาษาอังกฤษมาตรฐาน.', '''
{x} did not receive ____ messages about {e}.|any|no|none of any|nothing of
Nobody at {p} knew ____ about the change.|anything|nothing|no things|none of any
{x} never makes ____ noise during {e}.|any|no|none of any|nothing of
''')
add('special_structures_such','such + (a/an) + adjective + noun + that + clause.', '''
It was ____ an interesting talk that {x} took notes.|such|so|too|enough
{x} gave such a clear explanation ____ everyone understood.|that|to|as|than
It was ____ bad weather that {e} was canceled.|such|so|too|enough
''')
add('special_structures_enough','adjective/adverb + enough + to V1; enough + noun.', '''
{x} is old enough ____ alone.|to travel|travel|traveling|traveled
The room is large ____ to hold the entire group.|enough|too|such|so
{x} has enough time ____ {o}.|to finish|finish|finishing|finished
''')
add('special_structures_used','used to + V1 คือเคยทำในอดีต; be used to + V-ing คือคุ้นเคยกับการทำ.', '''
{x} used to ____ at {p}, but now works elsewhere.|work|working|worked|works
{x} is used to ____ early for {e}.|arriving|arrive|arrived|arrives
{x} did not use to ____ coffee, but now drinks it daily.|drink|drinking|drank|drinks
''')
add('special_structures_invert','no sooner ... than เป็นโครงสร้างคู่; เมื่อนำ no sooner ขึ้นต้นประโยคใช้ inversion เช่น had + subject + V3.', '''
{x} had no sooner arrived at {p} ____ the phone rang.|than|when|that|as
No sooner had {x} finished {o} ____ another task appeared.|than|that|when|then
No sooner ____ {x} arrived than {e} began.|had|has|having|have been
''')
# noun clauses
add('noun_clause_wh','Indirect question / noun clause ใช้ WH-word + subject + verb โดยไม่สลับกริยาช่วยแบบคำถามตรง.', '''
I am looking for {x}. Can you tell me ____?|where {x} works|where does {x} work|where works {x}|where working {x}
I was not at {e}. I do not know ____ yesterday.|when {x} arrived|when did {x} arrive|when arrived {x}|when {x} arriving
{x} asked me ____ .|what the problem was|what was the problem is|what the problem were|what did the problem was
{x} left {p} early. Do you know ____?|why {x} left|why did {x} leave|why {x} leaving|why left {x}
''')
add('noun_clause_that','That-clause เป็นส่วนเติมเต็มของกริยาหรือคำนาม; ต้องมี subject + finite verb ในอนุประโยค.', '''
{x} believes that ____ ready.|the team is|is the team|the team being|the team to be
The fact that ____ surprised {x}.|the office was closed|was the office closed|the office closing|the office to close
{x} explained that ____ yesterday.|the meeting ended|did the meeting end|the meeting ending|the meeting to end
{x} hopes that ____ on time.|the bus arrives|arrives the bus|the bus arriving|the bus to arrive
''')
# Allocate exactly 100 enabled items per existing primary topic; retain every original record and ID.
order=['parts_of_speech','sentence_structure','nouns','determiners','pronouns','subject_verb_agreement','tenses','non_finite_verb','passive_voice','relative_clause','preposition','conjunction','comparison','parallel_structure','conditional','modal_verb','question_structure','special_structures','noun_clause']
T={t['id']:t for t in b['topics']};tt=T['tenses'];T['relative_clause']['name']='Relative Pronoun / Clause';T['conditional']['name']='If Clause / Conditional Sentences';
if not any(s['id']=='tenses_futurecont' for s in tt['subtopics']):tt['subtopics'].append({'id':'tenses_futurecont','name':'Future Continuous','count':0,'grammar_practice_count':0,'assessment_count':0})
# Add missing source-independent practice patterns only; distribute to the least populated subtopics first.
normalize=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
seen={normalize(q['question']) for q in b['questions']}; added=[]
for topic in order:
    t=T[topic]; ss=t['subtopics']; counts=collections.Counter(q['subtopic_id'] for q in b['questions'] if q['topic_id']==topic and q['grammar_practice_enabled']); ass=collections.Counter(q['subtopic_id'] for q in b['questions'] if q['topic_id']==topic and q['assessment_enabled']);
    # Candidate list per subtopic, round-robin templates to maximize rule coverage before contextual repetition.
    candidates={}
    for s in ss:
        k=s['id']; assert k in R,k
        rows=R[k]; ctx=contexts.copy();rng.shuffle(ctx); result=[]; local=set()
        for ci,c in enumerate(ctx):
            x,o,p,e,item=c; vals=dict(x=x,o=o,p=p,e=e,item=item)
            for qi,(stem,ans,wrong,ex) in enumerate(rows):
                fmt=lambda v:v.format(**vals)
                q,a=fmt(stem),fmt(ans); q=q[:1].upper()+q[1:]; d=[fmt(z) for z in wrong]; nk=normalize(q)
                if nk in seen or nk in local or len(set([a,*d]))!=4:continue
                local.add(nk);result.append((q,a,d,ex,qi,ci))
        candidates[k]=result
    num=0
    while sum(counts.values())<100:
        s=min((s for s in ss if candidates[s['id']]),key=lambda s:(counts[s['id']],ass[s['id']]))
        k=s['id']; q,a,d,ex,qi,ci=candidates[k].pop(0); nk=normalize(q)
        if nk in seen:continue
        seen.add(nk); num+=1; choices=[a,*d];rng.shuffle(choices)
        # New exercises explicitly test the indicated rule; incidental grammar is not a prerequisite tag.
        added.append(dict(id=f'GL2-{topic}-{num:03}',topic_id=topic,topic=t['name'],subtopic_id=k,subtopic=s['name'],related_topics=[],type='multiple_choice',question=q,choices=choices,correct_answer=choices.index(a),answer_text=a,explanation=f'{ex}\nคำตอบ: {a}',passage=None,blank_number=None,sources=[],review_status='authored_rule',review_notes=['New rule-based exercise; not an official exam question.'],practice_enabled=True,assessment_enabled=True,skill='grammar',explanation_status='authored_rule',grammar_practice_enabled=True,instruction='Choose the best answer.',origin='generated_rule',rule_id=f'{k}:{qi}'))
        counts[k]+=1;ass[k]+=1
    print(topic,'new',num,'min',min(counts[s['id']] for s in ss),'assessment min',min(ass[s['id']] for s in ss))
b['questions']+=added
for t in b['topics']:
    qs=[q for q in b['questions'] if q['topic_id']==t['id']];t.update(unique_count=len(qs),source_count=sum(len(q['sources']) for q in qs),practice_count=sum(q['practice_enabled'] for q in qs),grammar_practice_count=sum(q['grammar_practice_enabled'] for q in qs),assessment_count=sum(q['assessment_enabled'] for q in qs))
    for s in t['subtopics']:
        sq=[q for q in qs if q['subtopic_id']==s['id']];s.update(count=len(sq),grammar_practice_count=sum(q['grammar_practice_enabled'] for q in sq),assessment_count=sum(q['assessment_enabled'] for q in sq))
b['meta'].update(schema_version='1.1',unique_question_count=len(b['questions']),generated_count=len(added),original_unique_count=len(b['questions'])-len(added),practice_enabled=sum(q['practice_enabled'] for q in b['questions']),grammar_practice_enabled=sum(q['grammar_practice_enabled'] for q in b['questions']),assessment_enabled=sum(q['assessment_enabled'] for q in b['questions']),notes='Original 376 records preserved. Added original rule-based practice with Thai explanations; generated items are not official questions and not independently proofread one by one. 100 enabled practice items per main grammar topic; disabled source questions retained. Zero-based answer indices.')
P.write_text(json.dumps(b,ensure_ascii=False,separators=(',',':'))+'\n'); print(b['meta'])
