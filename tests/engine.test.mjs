import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {fresh,valid,load,pool,makeSession,recordSeen,finish,percent,mastery,STORE_KEY,order} from '../src/engine.js'
const bank=JSON.parse(fs.readFileSync(new URL('../src/data/question-bank.json',import.meta.url),'utf8'))
const topics=bank.topics.filter(t=>order.includes(t.id)), questions=bank.questions, lookup=Object.fromEntries(questions.map(q=>[q.id,q]))
const archived=JSON.parse(fs.readFileSync(new URL('../src/data/legacy-questions-v1.1.json',import.meta.url),'utf8'))
const activeIds=new Set(questions.map(q=>q.id))
const combinedLookup=Object.fromEntries([...archived,...questions].map(q=>[q.id,q]))
const protectedTopics=new Set(bank.meta.protected_topic_ids)
test('bank integrity and metadata',()=>{
 assert.equal(questions.length,2539);assert.equal(activeIds.size,questions.length);
 assert.equal(bank.meta.unique_question_count,questions.length);
 assert.equal(bank.meta.grammar_practice_enabled,2460);assert.equal(bank.meta.assessment_enabled,2447);
 assert.equal(questions.reduce((n,q)=>n+q.sources.length,0),bank.meta.source_question_count);
 for(const field of ['practice_enabled','grammar_practice_enabled','assessment_enabled']){
   assert.equal(questions.filter(q=>q[field]).length,bank.meta[field]);
 }
 assert.equal(topics.length,19);assert.equal(protectedTopics.size,8);
 for(const q of questions){
   assert.equal(q.choices.length,4);assert(Number.isInteger(q.correct_answer)&&q.correct_answer>=0&&q.correct_answer<4);
   assert(q.question);assert(bank.topics.some(t=>t.id===q.topic_id&&t.subtopics.some(s=>s.id===q.subtopic_id)));
   if(q.assessment_enabled){assert(q.grammar_practice_enabled);assert(['reviewed_key','authored_rule'].includes(q.review_status))}
 }
})
test('topic and subtopic filters exclude other material',()=>{const items=pool(questions,topics,fresh(),{mode:'practice',topic:'tenses',subtopic:'tenses_pp',strict:true});assert(items.length>=7);assert(items.every(q=>q.subtopic_id==='tenses_pp'&&q.grammar_practice_enabled))})
test('mixed exam only includes learned subtopics and prerequisites',()=>{const s=fresh();assert.equal(pool(questions,topics,s,{mode:'mixed'}).length,0);s.learned=['tenses_pp'];const items=pool(questions,topics,s,{mode:'mixed'});assert(items.length>0);assert(items.every(q=>q.subtopic_id==='tenses_pp'&&q.assessment_enabled));s.learned=['conditional_type1'];const conditional=questions.filter(q=>q.topic_id==='conditional'&&q.related_topics?.includes('tenses')&&q.assessment_enabled);if(conditional.length){s.learned=[conditional[0].subtopic_id];assert(!pool(questions,topics,s,{mode:'mixed'}).some(q=>q.id===conditional[0].id))}})
test('unseen filter, bounded shuffle, wrong answer review',()=>{const s=fresh(),cfg={mode:'practice',topic:'tenses',subtopic:'tenses_pp',count:50,strict:true,unseen:true};const items=pool(questions,topics,s,cfg),ses=makeSession(items,cfg,()=>0.5);assert.equal(ses.ids.length,Math.min(50,items.length));assert.equal(new Set(ses.ids).size,ses.ids.length);recordSeen(s,ses.ids[0]);assert.equal(pool(questions,topics,s,cfg).length,items.length-1);ses.answers=ses.ids.map((id,i)=>i===0?(lookup[id].correct_answer+1)%4:lookup[id].correct_answer);s.session=ses;const h=finish(s,ses,lookup);assert.equal(h.answers.filter(a=>!a.correct).length,1);assert.equal(s.history.length,1);assert.equal(s.session,null);assert.equal(pool(questions,topics,s,{mode:'mistakes'}).length,1);const retry=makeSession(pool(questions,topics,s,{mode:'mistakes'}),{mode:'mistakes',count:5});retry.answers=[lookup[retry.ids[0]].correct_answer];finish(s,retry,lookup);assert.equal(Object.keys(s.mistakes).length,0)})
test('assessment score and mastery only for >=5 unseen questions',()=>{const s=fresh(),cfg={mode:'assessment',topic:'tenses',subtopic:'tenses_pp',count:5,unseen:true,strict:true};const ses=makeSession(pool(questions,topics,s,cfg),cfg);ses.answers=ses.ids.map(id=>lookup[id].correct_answer);const h=finish(s,ses,lookup);assert.equal(percent(h),100);assert.equal(mastery(s,'tenses_pp').id,h.id);assert(valid(s));assert.deepEqual(load({getItem:k=>k===STORE_KEY?JSON.stringify(s):null}),s)})
test('invalid saved state is ignored',()=>{assert.deepEqual(load({getItem:()=>'{broken'}),fresh());assert(!valid({version:1}));assert.throws(()=>finish(fresh(),{answers:[null]},lookup))})

test('each topic has its expected count and all subtopics still work',()=>{
 for(const t of topics){
   const expected=protectedTopics.has(t.id)?170:100;
   assert.equal(questions.filter(q=>q.topic_id===t.id&&q.grammar_practice_enabled).length,expected);
   assert.equal(t.grammar_practice_count,expected);
   for(const sub of t.subtopics){
     const cfg={mode:'practice',topic:t.id,subtopic:sub.id,strict:true};
     assert(pool(questions,topics,fresh(),cfg).length>0,sub.id);
     assert(pool(questions,topics,fresh(),{...cfg,mode:'assessment'}).length>0,sub.id);
     assert.equal(pool(questions,topics,fresh(),{...cfg,strict:false,mode:'assessment'}).length,sub.assessment_count);
     assert.equal(sub.grammar_practice_count,questions.filter(q=>q.subtopic_id===sub.id&&q.grammar_practice_enabled).length);
   }
   if(expected===170){
     for(const mode of ['practice','assessment']){
       const cfg={mode,topic:t.id,count:170,strict:true,unseen:true};
       const ses=makeSession(pool(questions,topics,fresh(),cfg),cfg,()=>0.5);
       assert.equal(ses.ids.length,170);assert.equal(new Set(ses.ids).size,170);
     }
   }
 }
})
test('authored V1.2 exercises have unique stems, choices and explanations',()=>{
 const items=questions.filter(q=>protectedTopics.has(q.topic_id));
 assert.equal(items.length,1360);assert.equal(bank.meta.priority_question_count,1360);
 assert.equal(new Set(items.map(q=>q.topic_id+' '+q.question.trim().toLowerCase().replace(/\s+/g,' '))).size,items.length);
 assert.equal(items.filter(q=>q.type==='error_identification').length,60);
 for(const q of items){
   assert.equal(q.origin,'authored_practice');assert.equal(new Set(q.choices).size,4);
   assert.equal(q.choices[q.correct_answer],q.answer_text);
   assert(q.explanation.trim());assert(q.instruction.trim());assert.equal(q.sources.length,0);
   if(q.type==='error_identification')assert(q.question.includes(q.answer_text));
   else {assert.equal(q.type,'multiple_choice');assert(q.question.includes('____'))}
 }
})
test('old history and in-progress sessions still resolve to the original items only',()=>{
 assert.equal(archived.length,851);assert.equal(archived.length,bank.meta.legacy_archive_count);
 assert.equal(new Set(archived.map(q=>q.id)).size,archived.length);
 assert(archived.every(q=>protectedTopics.has(q.topic_id)&&!activeIds.has(q.id)));
 const old=archived.filter(q=>q.subtopic_id==='tenses_pp'&&q.assessment_enabled).slice(0,5);
 assert.equal(old.length,5);
 const cfg={mode:'assessment',topic:'tenses',subtopic:'tenses_pp',count:5,unseen:true};
 const s=fresh(), first=makeSession(old,cfg);
 first.answers=first.ids.map(id=>combinedLookup[id].correct_answer);
 const history=finish(s,first,combinedLookup);
 s.session=makeSession(old,cfg);
 s.session.answers[0]=combinedLookup[s.session.ids[0]].correct_answer;
 s.learned.push('tenses_pp');s.mistakes[old[0].id]={count:1,date:Date.now()};
 const saved=load({getItem:()=>JSON.stringify(s)});
 assert.deepEqual(saved,s);assert.equal(percent(saved.history[0]),100);
 assert.equal(combinedLookup[history.answers[0].id].question,old.find(q=>q.id===history.answers[0].id).question);
 assert.equal(mastery(saved,'tenses_pp',activeIds),null);
 assert.equal(pool(questions,topics,saved,{mode:'mistakes'}).length,0);
 const newer=pool(questions,topics,saved,{...cfg,subtopic:''});
 assert.equal(newer.length,170);assert(newer.every(q=>!saved.seen.includes(q.id)));
 saved.session.answers=saved.session.ids.map(id=>combinedLookup[id].correct_answer);
 assert.equal(percent(finish(saved,saved.session,combinedLookup)),100);
})

test('explicit mixed topics work without learned marks, and empty selection never starts',()=>{
 const s=fresh(), cfg={mode:'mixed',mixedTopics:['tenses','pronouns'],count:20}
 const items=pool(questions,topics,s,cfg)
 assert.equal(items.length,340)
 assert(items.every(q=>q.assessment_enabled&&cfg.mixedTopics.includes(q.topic_id)))
 assert.equal(pool(questions,topics,s,{...cfg,mixedTopics:[]}).length,0)
 assert.equal(pool(questions,topics,s,{...cfg,learnedOnly:true}).length,0)
 s.learned=['tenses_pp']
 assert(pool(questions,topics,s,{...cfg,learnedOnly:true}).every(q=>q.subtopic_id==='tenses_pp'))
 const ses=makeSession(items,cfg,()=>0.5)
 assert.equal(ses.ids.length,20)
 assert.equal(new Set(ses.ids).size,20)
 assert.equal(ses.ids.filter(id=>lookup[id].topic_id==='tenses').length,10)
 assert.equal(ses.ids.filter(id=>lookup[id].topic_id==='pronouns').length,10)
 recordSeen(s,ses.ids[0])
 assert(!pool(questions,topics,s,{...cfg,unseen:true}).some(q=>q.id===ses.ids[0]))
 s.session=ses
 assert.deepEqual(load({getItem:()=>JSON.stringify(s)}),s)
 ses.answers=ses.ids.map(id=>lookup[id].correct_answer)
 assert.equal(percent(finish(s,ses,lookup)),100)
})

test('mixed sampling uses remaining topics when a selected group has fewer questions',()=>{
 const cfg={mode:'mixed',mixedTopics:['tenses','pronouns'],count:10}
 const items=[...questions.filter(q=>q.topic_id==='tenses').slice(0,1),...questions.filter(q=>q.topic_id==='pronouns').slice(0,12)]
 const session=makeSession(items,cfg,()=>0.5)
 assert.equal(session.ids.length,10)
 assert(session.ids.includes(items[0].id))
 assert.equal(new Set(session.ids).size,10)
})

test('selected subtopics in one topic support practice and assessment with balanced sampling',()=>{
 const s=fresh(), selected=['tenses_pp','tenses_past'], cfg={mode:'practice',topic:'tenses',subtopicIds:selected,count:10,strict:false}
 const expected=questions.filter(q=>q.grammar_practice_enabled&&q.topic_id==='tenses'&&selected.includes(q.subtopic_id))
 const items=pool(questions,topics,s,cfg)
 assert(items.length>=10)
 assert.equal(items.length,expected.length)
 assert(items.every(q=>q.topic_id==='tenses'&&selected.includes(q.subtopic_id)))
 assert.equal(pool(questions,topics,s,{...cfg,subtopicIds:[]}).length,0)
 const ses=makeSession(items,cfg,()=>0.5)
 assert.equal(ses.ids.length,10)
 assert.equal(ses.ids.filter(id=>lookup[id].subtopic_id===selected[0]).length,5)
 assert.equal(ses.ids.filter(id=>lookup[id].subtopic_id===selected[1]).length,5)
 assert.equal(new Set(ses.ids).size,10)
 recordSeen(s,ses.ids[0])
 const assessed=pool(questions,topics,s,{...cfg,mode:'assessment',unseen:true})
 assert(assessed.length>0)
 assert(assessed.every(q=>q.assessment_enabled&&q.id!==ses.ids[0]&&selected.includes(q.subtopic_id)))
 const assessment=makeSession(assessed,{...cfg,mode:'assessment',unseen:true})
 assessment.answers=assessment.ids.map(id=>lookup[id].correct_answer)
 const result=finish(s,assessment,lookup)
 assert.equal(result.subtopic,'')
 assert.equal(mastery(s,selected[0]),null)
 assert(valid(s))
})
