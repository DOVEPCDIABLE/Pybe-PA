'use strict';
const $ = id => document.getElementById(id);
const floating = new URLSearchParams(location.search).get('floating') === '1';
if (floating) document.body.classList.add('floating');
let token = location.hash.slice(1) || sessionStorage.getItem('pybe-token') || '';
if (token) sessionStorage.setItem('pybe-token', token);
history.replaceState(null, '', floating ? '/?floating=1' : '/');
let state = {}, lastAnswer = '', pollTimer;
function notice(message) { $('notice').textContent = message; }
async function api(path, data) {
  const response = await fetch('/api/' + path, {method: data === undefined ? 'GET' : 'POST', headers: {'Content-Type':'application/json','X-Pybe-Token':token}, body:data === undefined ? undefined : JSON.stringify(data)});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Request failed');
  return result;
}
function tab(name) {
  document.querySelectorAll('.tab').forEach(el => el.classList.toggle('hidden', el.id !== name));
  document.querySelectorAll('[data-tab]').forEach(el => el.classList.toggle('active', el.dataset.tab === name));
}
document.querySelectorAll('[data-tab]').forEach(el => el.onclick = () => tab(el.dataset.tab));
document.querySelectorAll('[data-agent]').forEach(el => el.onclick = () => { $('agent').value = el.dataset.agent; $('prompt').focus(); });
async function action(button, fn) {
  button.disabled = true;
  try { await fn(); } catch(error) { notice(error.message); }
  finally { button.disabled = false; }
}
function list(id, items, collection, content) {
  $(id).replaceChildren();
  for (const item of items) {
    const row = document.createElement('div'); row.className = 'item';
    const text = document.createElement('div'); content(text, item); row.append(text);
    const remove = document.createElement('button'); remove.textContent = 'Delete';
    remove.onclick = () => action(remove, async () => {await api('delete',{collection,id:item.id}); await refresh();});
    row.append(remove); $(id).append(row);
  }
}
async function refresh() {
  state = await api('state');
  $('float').classList.toggle('hidden', !state.desktop || floating);
  $('mode-label').textContent = state.desktop ? (floating ? 'FLOATING ASSISTANT · ALWAYS ON TOP' : 'PYBE DESKTOP') : 'BROWSER MODE';
  $('model').value = state.config.model; $('folders').value = state.config.folders.join('\n');
  list('documents',state.documents,'documents',(el,item) => {el.textContent = item.title;});
  list('memories',state.memories,'memories',(el,item) => {el.textContent = item.body;});
  list('runs',state.runs,'runs',(el,item) => {
    const detail = document.createElement('details'), summary = document.createElement('summary'), answer = document.createElement('pre');
    summary.textContent = item.prompt.slice(0,100) + ' · ' + item.agent; answer.textContent = item.answer;
    detail.append(summary,answer); el.append(detail);
  });
}
$('ask').onsubmit = event => {
  event.preventDefault(); action(event.submitter,async () => {
    notice('Thinking locally… Larger documents and workflows can take a few minutes.');
    const choice = $('agent').value, workflow = choice in state.workflows;
    const result = await api(workflow ? 'workflow' : 'run', {agent:choice,name:choice,prompt:$('prompt').value,text:$('context').value});
    lastAnswer = result.answer; $('answer').textContent = result.answer;
    $('sources').textContent = result.sources?.length ? 'Reference sources: ' + result.sources.join(', ') : '';
    $('steps').replaceChildren();
    for (const step of result.steps || []) {
      const d = document.createElement('details'), s = document.createElement('summary'), p = document.createElement('pre');
      s.textContent = step.agent + ' · workflow output'; p.textContent = step.answer; d.append(s,p); $('steps').append(d);
    }
    $('result').classList.remove('hidden'); notice('Ready. Saved to recent work.'); await refresh();
  });
};
$('download').onclick = () => {const url = URL.createObjectURL(new Blob([lastAnswer],{type:'text/markdown'})); const a = document.createElement('a'); a.href=url; a.download='pybe-notes.md'; a.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);};
$('file').onchange = async () => {const file=$('file').files[0]; if (!file) return; if(file.size>200000){notice('Choose a text file under 200 KB.');return;} $('title').value=file.name; $('body').value=await file.text();};
$('import').onsubmit = event => {event.preventDefault(); action(event.submitter,async()=>{await api('import',{title:$('title').value,body:$('body').value});event.target.reset();notice('Saved to knowledge.');await refresh();});};
$('remember').onsubmit = event => {event.preventDefault(); action(event.submitter,async()=>{await api('memory',{body:$('preference').value});event.target.reset();notice('Preference saved.');await refresh();});};
$('settings').onsubmit = event => {event.preventDefault(); action(event.submitter,async()=>{await api('settings',{model:$('model').value,folders:$('folders').value.split('\n').map(x=>x.trim()).filter(Boolean)});notice('Settings saved. Index folders in Knowledge when ready.');await refresh();await health();});};
$('index').onclick = event => action(event.target,async()=>{notice('Indexing selected folders…');const r=await api('index',{});notice(`Indexed ${r.indexed} files. Skipped ${r.skipped}.${r.limited?' Reached the 1,000-file limit; choose a smaller folder.':''}`);await refresh();});
$('connect').onclick = event => action(event.target,async()=>{
  clearTimeout(pollTimer);
  const result=await api('outlook/begin',{client_id:$('client').value.trim()});
  $('login').textContent=result.message || `${result.verification_uri}\nCode: ${result.user_code}`;
  const poll=async()=>{try{const r=await api('outlook/poll',{});if(r.status==='connected'){$('login').textContent='Connected. You can now import your calendar and inbox.';await refresh();}else{pollTimer=setTimeout(poll,(r.interval||5)*1000);}}catch(error){notice(error.message);}};
  pollTimer=setTimeout(poll,(result.interval||5)*1000);
});
$('sync').onclick=event=>action(event.target,async()=>{const r=await api('outlook/sync',{});notice(`Imported ${r.events} events and ${r.messages} inbox previews. ${r.note}`);await refresh();});
$('disconnect').onclick=event=>action(event.target,async()=>{clearTimeout(pollTimer);await api('outlook/disconnect',{});$('login').textContent='Disconnected.';notice('Outlook disconnected. Delete imported items in Knowledge if needed.');});
function setupButton(label, path, name) {
  const button=document.createElement('button'); button.textContent=label;
  button.onclick=()=>action(button,async()=>{const result=await api(path,{name});notice(result.note || (path.endsWith('download')?'Official download page opened. Install the app, then recheck.':'Working…'));await health();});
  return button;
}
async function health(){
  const r=await api('health');
  $('health').textContent=r.ready?'● Local AI ready':r.ollama?'○ Local model needed':'○ Ollama is not running';
  $('dependencies').replaceChildren();
  const items=[
    {name:'ollama',title:'Ollama',status:r.apps.ollama.running?'Running locally':r.apps.ollama.installed?'Installed · not running':'Not detected',ready:r.apps.ollama.running},
    {name:'yogurt',title:'Yogurt meetings',status:r.apps.yogurt.connected?'Local connection reachable · confirm read access below':r.apps.yogurt.installed?'Installed · open Yogurt and enable Settings → AI apps':'Not detected',ready:r.apps.yogurt.connected}
  ];
  for(const item of items){
    const row=document.createElement('div'); row.className='dependency';
    const text=document.createElement('div'), title=document.createElement('strong'), status=document.createElement('p');
    title.textContent=(item.ready?'● ':'○ ')+item.title;status.textContent=item.status;text.append(title,status);row.append(text);
    const buttons=document.createElement('div'); buttons.className='actions';
    if(!item.ready && r.apps[item.name].installed) buttons.append(setupButton('Start / open','dependencies/start',item.name));
    buttons.append(setupButton('Download','dependencies/download',item.name));row.append(buttons);$('dependencies').append(row);
  }
  const model=document.createElement('div');model.className='dependency';
  const label=document.createElement('div');label.textContent=(r.ready?'● ':'○ ')+'Local model · '+state.config.model;model.append(label);
  if(!r.ready && r.ollama){const button=setupButton('Download model','dependencies/model');button.disabled=r.model_download.status==='downloading';model.append(button);}
  $('dependencies').append(model);
  if(r.apps.webview2.required && !r.apps.webview2.available){
    const row=document.createElement('div');row.className='dependency';const text=document.createElement('p');text.textContent='Microsoft WebView2 Runtime is missing. It is required for desktop windows.';row.append(text,setupButton('Download WebView2','dependencies/download','webview2'));$('dependencies').append(row);
  }
  $('download-status').textContent=r.model_download.status==='downloading'?'Downloading '+r.model_download.model+'… Keep Pybe open. This can take several minutes.':r.model_download.status==='failed'?r.model_download.error:r.model_download.status==='complete'?'Model download complete.':'';
  $('setup').classList.toggle('all-ready',r.ready && r.apps.yogurt.connected);
}
$('recheck').onclick=event=>action(event.target,async()=>{await health();notice('App checks refreshed.');});
$('float').onclick=event=>action(event.target,async()=>{await api('desktop/floating',{});});
$('yogurt-start').onclick=event=>action(event.target,async()=>{const r=await api('dependencies/start',{name:'yogurt'});notice(r.note);});
$('yogurt-list').onclick=event=>action(event.target,async()=>{
  const r=await api('yogurt/list',{});$('yogurt-meeting').replaceChildren();
  for(const meeting of r.meetings){const option=document.createElement('option');option.value=meeting.id;option.textContent=meeting.title || 'Untitled meeting';$('yogurt-meeting').append(option);}
  notice(r.meetings.length?'Yogurt connected. Choose a meeting to import.':'Yogurt connected. No meetings found yet.');await health();
});
$('yogurt-import').onclick=event=>action(event.target,async()=>{const r=await api('yogurt/import',{id:$('yogurt-meeting').value});notice('Imported '+(r.title || 'meeting')+' into Knowledge.');await refresh();});
setInterval(()=>health().catch(()=>{}),15000);
(async()=>{try{await refresh();await health();}catch(error){notice(error.message);}})();
