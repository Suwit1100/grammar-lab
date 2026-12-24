export const STORE_KEY='grammar-lab-v1'
export const order=['parts_of_speech','sentence_structure','nouns','determiners','pronouns','subject_verb_agreement','tenses','non_finite_verb','passive_voice','relative_clause','preposition','conjunction','comparison','parallel_structure','conditional','modal_verb','question_structure','special_structures','noun_clause']
export const fresh=()=>({version:1,learned:[],history:[],seen:[],mistakes:{},session:null})
export function load(storage){try{const x=JSON.parse(storage.getItem(STORE_KEY));return valid(x)?x:fresh()}catch{return fresh()}}
export function valid(x){return x?.version===1&&Array.isArray(x.learned)&&x.learned.every(v=>typeof v==='string')&&Array.isArray(x.history)&&x.history.every(h=>h&&typeof h.id==='string'&&Array.isArray(h.answers)&&h.answers.every(a=>typeof a.id==='string'&&Number.isInteger(a.selected)&&typeof a.correct==='boolean')&&['practice','assessment','mixed','mistakes'].includes(h.mode)&&Number.isFinite(h.date))&&Array.isArray(x.seen)&&x.seen.every(v=>typeof v==='string')&&x.mistakes&&typeof x.mistakes==='object'&&!Array.isArray(x.mistakes)&&Object.values(x.mistakes).every(v=>v&&Number.isInteger(v.count))&&(!x.session||(Array.isArray(x.session.ids)&&x.session.ids.every(v=>typeof v==='string')&&Array.isArray(x.session.answers)&&x.session.answers.every(a=>a===null||Number.isInteger(a)&&a>=0&&a<4)&&x.session.ids.length===x.session.answers.length&&Number.isInteger(x.session.index)&&x.session.index>=0&&x.session.index<x.session.ids.length&&['practice','assessment','mixed','mistakes'].includes(x.session.mode)))}
export function learnedTopics(topics, learned){return new Set(topics.filter(t=>t.subtopics.filter(s=>s.grammar_practice_count>0).length>0&&t.subtopics.filter(s=>s.grammar_practice_count>0).every(s=>learned.includes(s.id))).map(t=>t.id))}
export function pool(questions,topics,state,config){const learned=new Set(state.learned), full=learnedTopics(topics,state.learned), seen=new Set(state.seen); const mode=config.mode, selected=mode==='mixed'&&Array.isArray(config.mixedTopics)?new Set(config.mixedTopics):null, selectedSubs=['practice','assessment'].includes(mode)&&Array.isArray(config.subtopicIds)?new Set(config.subtopicIds):null;return questions.filter(q=>{
 if(!q.grammar_practice_enabled||!order.includes(q.topic_id))return false
 if((mode==='assessment'||mode==='mixed')&&!q.assessment_enabled)return false
 if(mode==='mistakes'&&!state.mistakes[q.id])return false
 if(mode==='mixed'&&selected&&!selected.has(q.topic_id))return false
 if(mode==='mixed'&&(!selected||config.learnedOnly)&&!learned.has(q.subtopic_id))return false
 if(mode!=='mixed'&&mode!=='mistakes'&&config.topic&&q.topic_id!==config.topic)return false
 if(selectedSubs&&!selectedSubs.has(q.subtopic_id))return false
 if(!selectedSubs&&mode!=='mixed'&&mode!=='mistakes'&&config.subtopic&&q.subtopic_id!==config.subtopic)return false
 if(config.strict||(mode==='mixed'&&!selected)){if((q.related_topics||[]).some(t=>t!==q.topic_id&&!full.has(t)))return false}
 if(config.unseen&&seen.has(q.id))return false
 return true
})}
export function shuffle(items,random=Math.random){const a=[...items];for(let i=a.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function mixedSample(items,count,random,groupField='topic_id'){
 const byTopic=new Map()
 for(const q of items){const key=q[groupField];if(!byTopic.has(key))byTopic.set(key,[]);byTopic.get(key).push(q)}
 const groups=shuffle([...byTopic.values()],random).map(group=>shuffle(group,random))
 const picked=[]
 while(picked.length<count&&groups.some(group=>group.length)){
  for(const group of groups){if(group.length&&picked.length<count)picked.push(group.pop())}
 }
 return shuffle(picked,random)
}
export function makeSession(items,config,random=Math.random){const count=Math.max(1,Math.floor(Number(config.count)||10));const ids=(config.mode==='mixed'&&Array.isArray(config.mixedTopics)?mixedSample(items,count,random):['practice','assessment'].includes(config.mode)&&Array.isArray(config.subtopicIds)?mixedSample(items,count,random,'subtopic_id'):shuffle(items,random).slice(0,count)).map(q=>q.id);if(!ids.length)return null;return {id:globalThis.crypto?.randomUUID?.()||`${Date.now()}-${random()}`,mode:config.mode,topic:config.topic||'',subtopic:config.subtopic||'',label:config.label||'',ids,answers:ids.map(()=>null),index:0,checked:false,unseen:!!config.unseen,started:Date.now()}}
export function recordSeen(state,id){if(!state.seen.includes(id))state.seen.push(id)}
export function finish(state,session,lookup){if(!session||session.answers.some(a=>a===null))throw Error('Incomplete session');if(state.history.some(h=>h.id===session.id))return state.history.find(h=>h.id===session.id);const answers=session.ids.map((id,i)=>{const q=lookup[id];if(!q)throw Error('Missing question');return {id,selected:session.answers[i],correct:session.answers[i]===q.correct_answer}});for(const a of answers){recordSeen(state,a.id);if(a.correct)delete state.mistakes[a.id];else state.mistakes[a.id]={count:(state.mistakes[a.id]?.count||0)+1,date:Date.now()}}const result={id:session.id,date:Date.now(),mode:session.mode,label:session.label,topic:session.topic,subtopic:session.subtopic,unseen:session.unseen,answers};state.history.unshift(result);state.session=null;return result}
export function percent(h){return h?.answers.length?Math.round(h.answers.filter(a=>a.correct).length/h.answers.length*100):0}
export function mastery(state,subtopic,activeIds){return state.history.find(h=>h.mode==='assessment'&&h.subtopic===subtopic&&h.unseen&&h.answers.length>=5&&(!activeIds||h.answers.every(a=>activeIds.has(a.id))))||null}
