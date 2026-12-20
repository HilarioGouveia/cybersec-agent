(()=>{'use strict';
const FALLBACK_SKILLS=[
  ['vulnerability-analysis','Análise de vulnerabilidades','CVE, risco e priorização','⌕'],
  ['incident-response','Resposta a incidentes','Triagem, contenção e recuperação','⚑'],
  ['threat-intelligence','Threat intelligence','Indicadores e contexto MITRE ATT&CK','◎'],
  ['log-analysis','Análise de logs','Correlação de eventos de segurança','▥'],
  ['security-code-review','Revisão de código seguro','AppSec e recomendações de correção','⌘'],
  ['security-assessment','Avaliação de segurança','Controles e postura de risco','⬡'],
  ['security-report','Geração de relatórios','Síntese técnica e executiva','▤']
];
const SKILL_META=Object.fromEntries(FALLBACK_SKILLS.map(([id,title,desc,icon])=>[id,{title,desc,icon}]));
const MAX_CHARS=20000;
const $=selector=>document.querySelector(selector);
let session='',count=0,busy=false,csrfToken='';
const form=$('#chat-form'),input=$('#chat-input'),messages=$('#messages'),select=$('#skill-select'),charCount=$('#char-count');
const viewNames={overview:'Visão geral',chat:'Chat do agente',skills:'Skills',knowledge:'Conhecimento',activity:'Atividade'};

function toast(message){
  const el=$('#toast');
  el.textContent=message;
  el.classList.add('show');
  clearTimeout(toast._timer);
  toast._timer=setTimeout(()=>el.classList.remove('show'),4500);
}

function updateCharCount(){
  if(!charCount)return;
  const len=input.value.length;
  charCount.textContent=len.toLocaleString('pt-BR')+' / 20.000';
  charCount.classList.toggle('warn',len>=MAX_CHARS*0.9);
}

function switchView(name){
  if(name==='chat'){name='overview';setTimeout(()=>input.focus(),100)}
  document.querySelectorAll('.panel-view').forEach(e=>e.classList.toggle('active',e.id==='view-'+name));
  document.querySelectorAll('.nav-btn').forEach(e=>e.classList.toggle('active',e.dataset.view===name));
  $('#breadcrumb').textContent=viewNames[name]||'Visão geral';
}

document.querySelectorAll('[data-view]').forEach(el=>el.addEventListener('click',()=>switchView(el.dataset.view)));

function populateSkillSelect(skillIds){
  const current=select.value;
  select.replaceChildren();
  const autoOpt=document.createElement('option');
  autoOpt.value='';
  autoOpt.textContent='✧ Skill automática';
  select.append(autoOpt);
  skillIds.forEach(id=>{
    const meta=SKILL_META[id]||{title:id};
    const o=document.createElement('option');
    o.value=id;
    o.textContent=meta.title;
    select.append(o);
  });
  if(current && skillIds.includes(current))select.value=current;
}

function skillRow([id,title,desc,icon],idx){
  const row=document.createElement('div');
  row.className='skill-row';
  const badge=document.createElement('span');
  badge.className='skill-icon'+(idx%3===1?' purple':'');
  badge.textContent=icon;
  const text=document.createElement('div');
  const b=document.createElement('strong');
  b.textContent=title;
  const small=document.createElement('small');
  small.textContent=desc;
  text.append(b,small);
  const arrow=document.createElement('span');
  arrow.className='arrow';
  arrow.textContent='↗';
  row.append(badge,text,arrow);
  return row;
}

function renderSkillsCatalog(skillIds){
  const entries=skillIds.map(id=>{
    const m=SKILL_META[id]||{title:id,desc:'Habilidade declarativa',icon:'◇'};
    return [id,m.title,m.desc,m.icon];
  });
  $('#skill-preview').replaceChildren();
  $('#skill-grid').replaceChildren();
  entries.forEach((s,i)=>{
    $('#skill-preview').append(skillRow(s,i));
    const tile=document.createElement('button');
    tile.type='button';
    tile.className='skill-tile';
    const code=document.createElement('div');
    code.textContent=s[3];
    code.style.color='#60dced';
    code.style.fontSize='27px';
    const b=document.createElement('b');
    b.textContent=s[1];
    const sm=document.createElement('small');
    sm.textContent=s[2];
    tile.append(code,b,sm);
    tile.addEventListener('click',()=>{
      select.value=s[0];
      switchView('overview');
      input.focus();
      toast('Skill selecionada: '+s[1]);
    });
    $('#skill-grid').append(tile);
  });
  populateSkillSelect(skillIds);
}

function addMessage(role,text,label,skillsList=[]){
  const box=document.createElement('div');
  box.className='message '+role;
  const tag=document.createElement('div');
  tag.className='role';
  tag.textContent=label;
  const body=document.createElement('div');
  body.textContent=text;
  box.append(tag,body);
  if(role==='bot' && Array.isArray(skillsList) && skillsList.length){
    const chips=document.createElement('div');
    chips.className='skill-chips';
    skillsList.forEach(sk=>{
      const chip=document.createElement('span');
      chip.className='skill-chip';
      chip.textContent=sk;
      chips.append(chip);
    });
    box.append(chips);
  }
  messages.append(box);
  $('.chat-area').classList.add('has-messages');
  box.scrollIntoView({block:'nearest',behavior:'smooth'});
}

function startNewSession(){
  session='';
  count=0;
  messages.replaceChildren();
  $('.chat-area').classList.remove('has-messages');
  $('#sessions-count').innerHTML='00 <small>nesta sessão</small>';
  $('#activity-list').textContent='Nenhuma interação enviada.';
  toast('Nova sessão local iniciada.');
  input.focus();
}

async function sendMessage(text){
  if(busy)return;
  if(!csrfToken){toast('Proteção da sessão ainda não foi carregada. Atualize a página e tente novamente.');return}
  const user=text.trim();
  if(!user){toast('Digite uma mensagem.');return}
  if(user.length>MAX_CHARS){toast('Mensagem acima do limite de 20.000 caracteres.');return}
  busy=true;
  $('#send').disabled=true;
  addMessage('user',user,'Você');
  input.value='';
  updateCharCount();
  addMessage('bot','Processando a solicitação...','CyberSec Agent');
  const pending=messages.lastElementChild;
  try{
    const res=await fetch('/api/chat',{
      method:'POST',
      headers:{'Content-Type':'application/json','X-CyberSec-Token':csrfToken},
      body:JSON.stringify({message:user,skill:select.value||null,session})
    });
    const data=await res.json();
    if(!res.ok)throw Error(data.error||'Falha na comunicação');
    session=data.session;
    const activeSkills=Array.isArray(data.skills)?data.skills:[];
    pending.querySelector('.role').textContent='CyberSec Agent · '+(activeSkills.join(', ')||'geral');
    pending.lastElementChild.textContent=data.answer;
    if(activeSkills.length){
      const chips=document.createElement('div');
      chips.className='skill-chips';
      activeSkills.forEach(sk=>{
        const chip=document.createElement('span');
        chip.className='skill-chip';
        chip.textContent=sk;
        chips.append(chip);
      });
      pending.append(chips);
    }
    count+=1;
    $('#sessions-count').innerHTML=String(count).padStart(2,'0')+' <small>nesta sessão</small>';
    const activity=document.createElement('div');
    activity.className='activity-item';
    activity.textContent=new Date().toLocaleTimeString('pt-BR')+' · '+user.slice(0,160);
    if(count===1)$('#activity-list').replaceChildren();
    $('#activity-list').prepend(activity);
  }catch(err){
    pending.lastElementChild.textContent='Não foi possível concluir: '+err.message;
    toast(err.message);
  }finally{
    busy=false;
    $('#send').disabled=false;
    input.focus();
  }
}

renderSkillsCatalog(FALLBACK_SKILLS.map(s=>s[0]));
updateCharCount();

$('#new-session').addEventListener('click',startNewSession);
input.addEventListener('input',updateCharCount);
form.addEventListener('submit',e=>{e.preventDefault();sendMessage(input.value)});
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();form.requestSubmit()}});
document.querySelectorAll('[data-prompt]').forEach(b=>b.addEventListener('click',()=>{input.value=b.dataset.prompt;updateCharCount();input.focus()}));

fetch('/api/skills').then(r=>r.ok?r.json():null).then(d=>{
  if(d && Array.isArray(d.skills) && d.skills.length)renderSkillsCatalog(d.skills);
}).catch(()=>{});

fetch('/api/status').then(r=>r.json()).then(d=>{
  csrfToken=typeof d.csrf_token==='string'?d.csrf_token:'';
  $('#model-label').textContent=d.provider==='dry-run'?'Modo demonstração':d.provider;
  $('#model-note').textContent=d.model==='Não definido'?'Sem LLM configurado':d.model;
  $('#top-status').textContent='Harness disponível';
}).catch(()=>{
  csrfToken='';
  $('#top-status').textContent='Harness indisponível';
  $('#model-label').textContent='Sem conexão';
  toast('Não foi possível conectar ao Harness local');
});
})();
