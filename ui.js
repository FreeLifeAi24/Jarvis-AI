'use strict';
const $=id=>document.getElementById(id);
const key=location.hash.slice(1)||sessionStorage.getItem('session');
if(key)sessionStorage.setItem('session',key);
history.replaceState(null,'','/');
let state, busy=false, speaking=false, image='', pending='', tab='chat';
function notice(s=''){$('notice').textContent=s}
function node(tag,s,cls){
 const n=document.createElement(tag); n.textContent=s;
 if(cls)n.className=cls; return n;
}
function button(s,fn,cls){
 const b=node('button',s,cls);b.type='button';b.onclick=fn;return b
}
function show(next){
 tab=next;$('tools').hidden=next!=='chat';$('routeInfo').hidden=next!=='chat';
 for(const n of document.querySelectorAll('.pane'))n.hidden=n.id!==tab;
 for(const b of document.querySelectorAll('nav button'))b.classList.toggle('selected',b.dataset.tab===tab);
 $('input').placeholder={chat:'Schreib mir eine Nachricht …',notes:'Eine neue Notiz speichern …',tasks:'Eine neue Aufgabe anlegen …'}[tab];
 $('submit').textContent=tab==='chat'?'Senden ↑':'Speichern';
 $('memory').disabled=tab!=='chat';
 $('controls').hidden=!pending||tab!=='chat';
}
function render(r,action){
 state=r;
 speaking=r.prefs.sound;
 $('keep').checked=r.prefs.keep;
 $('voice').textContent=speaking?'Stimme an':'Stimme';
 if(action==='state')for(const entry of r.restored||[])msg(entry.content,entry.role==='user');
 if(r.warning)notice(r.warning);
 if(r.result)$('result').textContent=r.result;
 if(action==='backup')listCopies();
 paintEvents();tick();
 if(!$('source').children.length)for(const file of r.files){
   const opt=node('option',file);opt.value=file;$('source').append(opt)
 }
 if(['clear','save','code','edit','export'].includes(action))$('export').hidden=!r.draftReady;
 $('mode').textContent=r.model||'Offline';
 $('mode').title=r.model?'127.0.0.1:'+r.port+' · '+r.model:'Kein Modell gewählt';
 $('count').textContent=r.tasks.filter(t=>!t[2]).length;
 $('taskList').replaceChildren(...r.tasks.map(([id,title,done])=>button((done?'☑ ':'☐ ')+id+'   '+title,()=>send('say',(done?'offen ':'fertig ')+id),done?'done':'')));
 $('noteList').replaceChildren(...r.notes.map(([id,text])=>{
  const row=node('div','','row');row.append(node('span',text),button('Löschen',()=>{if(confirm('Diese Notiz löschen?'))send('forget',String(id))}));return row
 }));
 if(!r.tasks.length)$('taskList').textContent='Noch keine Aufgaben.';
 if(!r.notes.length)$('noteList').textContent='Noch keine Notizen.';
}
function msg(s,mine=false){
 $('welcome').hidden=true;
 const n=node('div',s,'msg'+(mine?' mine':''));
 n.prepend(node('small',mine?'DU':'JARVIS')); $('chat').append(n);$('chat').scrollTop=$('chat').scrollHeight;
}
let audio=null,playingURL='',generation=0;
function voices(){
 const found=window.speechSynthesis?.getVoices()||[];
 return found.filter(v=>v.localService&&/^de/i.test(v.lang)).sort((a,b)=>Number(/stefan|conrad|hans|martin/i.test(b.name))-Number(/stefan|conrad|hans|martin/i.test(a.name)))
}
function stopVoice(){
 generation++;window.speechSynthesis?.cancel();
 if(audio){audio.pause();audio=null}
 if(playingURL){URL.revokeObjectURL(playingURL);playingURL=''}
}
function voiceError(text){
 $('speechInfo').textContent=text;
 notice(text)
}
async function talk(s,opt=state?.prefs,demo=false){
 if(!opt||(!speaking&&!demo))return;
 stopVoice();const gen=generation;
 const text=s.replace(/```[\s\S]*?```/g,' Code siehe Anzeige. ').replace(/https?:\/\/\S+/g,' Link siehe Anzeige. ').replace(/[*#_`]/g,'').trim().slice(0,1200);
 if(!text)return;
 if((opt.voice==='piper'||!opt.voice)&&state.piper){
  try{
   $('speechInfo').textContent='Stimme wird vorbereitet …';
   const r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Jarvis':key},body:JSON.stringify({action:'speech',text,rate:opt.rate,pitch:opt.pitch})});
   if(!r.ok)throw Error();
   const blob=await r.blob();if(gen!==generation)return;
   playingURL=URL.createObjectURL(blob);
   audio=new Audio(playingURL);audio.playbackRate=opt.pitch;audio.preservesPitch=false;
   audio.onended=()=>{if(gen===generation)stopVoice()};
   await audio.play();$('speechInfo').textContent='Piper lokal aktiv.';return
  }catch(e){if(gen!==generation)return;voiceError('Piper nicht verfügbar. Verwende eine Windows-Stimme.')}
 }
 const list=voices(),v=list.find(v=>v.voiceURI===opt.voice)||list[0];
 if(!v){voiceError('Keine deutsche Stimme verfügbar. Starte Stimme.cmd oder installiere eine lokale deutsche Windows-Stimme.');return}
 const chunks=text.match(/.{1,190}(?:\s|$)|.{1,190}/g)||[text];
 for(const part of chunks){
  const u=new SpeechSynthesisUtterance(part);u.voice=v;u.lang=v.lang;u.rate=opt.rate;u.pitch=opt.pitch;
  u.onerror=e=>{if(gen===generation&&e.error!=='canceled')voiceError('Vorlesen fehlgeschlagen. Prüfe die Stimme.')};
  window.speechSynthesis.speak(u)
 }
}
function preview(s){
 image=s;$('photo').hidden=!s;
 if(s){$('photo').querySelector('img').src=s;show('chat');notice('Erst Senden übergibt dieses Einzelbild an dein Modell.')}
 else{$('photo').querySelector('img').removeAttribute('src');notice()}
}
async function send(action,text='',extra={}){
 if(busy)return;
 busy=true;notice();document.body.classList.add('busy');
 $('status').textContent=action==='mic'?'Sprich jetzt':'Arbeite';
 $('submit').disabled=true;
 try{
  const res=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Jarvis':key||''},body:JSON.stringify({action,text,...extra})});
  if(!res.ok)throw Error('Anfrage fehlgeschlagen ('+res.status+'). Bitte Eingabe und Sitzung prüfen.');
  const r=await res.json();
  if(action==='stop'){clearInterval(timer);stopVoice();document.body.replaceChildren(node('h2','Jarvis beendet. Du kannst den Tab schließen.'));return}
  render(r,action);
  if(action==='check')$('diagnostic').textContent=r.check;
  if(action==='scan'){
   $('found').replaceChildren(...r.found.map(([p,m])=>button(p+' · '+m,()=>{$('port').value=p;$('name').value=m;$('diagnostic').textContent=''})));
   if(!r.found.length)$('found').textContent='Kein Modell gefunden. Starte zuerst deinen lokalen Server.';
  }
  if(action==='mic'&&r.draft){$('input').value=r.draft;$('input').focus();notice('Bitte Diktat prüfen und senden.')}
  if(action==='clear'){
   pending='';$('chat').replaceChildren($('welcome'));$('welcome').hidden=false;preview('');$('input').value='';$('memory').checked=false;show('chat')
  }
  if(action==='say'&&/^(notiere |erledige |zeige (?:mir )?(?:alle|offene) |erinnere mich an |markiere aufgabe |auftrag |ki-auftrag |ausführen$|ausfuehren$|abbrechen$)/i.test(text))pending='';
  if(r.pending)pending='plan';
  if(r.app)pending=r.app;
  $('controls').hidden=!pending||tab!=='chat';
  $('yes').textContent=pending==='plan'?'Ausführen':pending+' öffnen';
  if(r.sources?.length){
   const panel=node('div','','links');
   r.sources.forEach(([title,url,excerpt],i)=>{
    const a=node('a','['+(i+1)+'] '+title);a.href=url;a.rel='noopener noreferrer';a.target='_blank';
    panel.append(a,node('p',excerpt.slice(0,350)))
   });
   $('chat').append(panel);$('chat').scrollTop=$('chat').scrollHeight;
  }
  if(r.answer&&['remind','snooze','dismiss'].includes(action))$('eventStatus').textContent=r.answer;
  else if(r.answer){
   if(tab==='chat'&&action!=='mic'&&action!=='save'){msg(r.answer);if(!['code','edit','export','overview'].includes(action))talk(r.answer)}
   else notice(r.answer)
  }
  return r
 }catch(e){notice(e.message||'Verbindung unterbrochen. Starte Jarvis erneut.')}
 finally{busy=false;document.body.classList.remove('busy');if($('status')){$('status').textContent='Bereit';$('submit').disabled=false}}
}
for(const b of document.querySelectorAll('nav button'))b.onclick=()=>{if(!busy&&!image){show(b.dataset.tab);if(tab==='chat')chooseRoute()}else if(image)notice('Entferne oder sende zuerst das Bild.')};
for(const b of document.querySelectorAll('[data-fill]'))b.onclick=()=>{$('input').value=b.dataset.fill;$('input').focus()};
for(const b of document.querySelectorAll('#apps button'))b.onclick=()=>{if(!busy){show('chat');send('app',b.textContent.toLowerCase())}};
$('send').onsubmit=async e=>{
 e.preventDefault();if(busy)return;
 const t=$('input').value.trim()||(image?'Was erkennst du auf diesem Bild?':'');if(!t)return;
 if(image&&!state?.model){notice('Wähle zuerst ein lokales Bildmodell.');return}
 if(tab==='notes'&&t.length>500){notice('Maximal 500 Zeichen pro Notiz.');return}
 const route=tab==='chat'?$('route').value||'say':'say';
 if(route!=='say'&&image){notice('Bild bitte im Dialog senden oder entfernen.');return}
 if(route==='web'&&!confirm('Öffentlich abrufen? Suchbegriffe gehen an DuckDuckGo, bei Bedarf an Wikipedia. Bis zu drei Treffer oder der eingegebene Link werden direkt abgerufen. Prüfe die Eingabe auf private Daten.\n\n'+t))return;
 const cmd=tab==='notes'?'Merke dir: '+t:tab==='tasks'?'+ '+t:t;
 if(tab==='chat')msg(t+(image?' [Bild]':''),true);
 $('input').value='';
 const extra={image,memory:$('memory').checked&&tab==='chat'};
 $('memory').checked=false;preview('');
 const result=await send(route,cmd,{...extra,source:$('source').value});
 if(!result&&!$('input').value)$('input').value=t;
};
$('input').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$('send').requestSubmit()}};
$('yes').onclick=()=>{if(busy)return;const value=pending;pending='';$('controls').hidden=true;if(value==='plan')send('say','ausführen');else if(value)send('app',value)};
$('no').onclick=()=>{if(!busy){pending='';$('controls').hidden=true;send('say','abbrechen')}};
$('mic').onclick=()=>{if(!busy){stopVoice();notice();send('mic')}};
function fillVoices(selected){
 const opts=voices().map(v=>[v.voiceURI,v.name]);
 if(state.piper)opts.unshift(['piper','Piper · Thorsten (lokal)']);
 $('speaker').replaceChildren(...opts.map(([val,title])=>{const el=node('option',title);el.value=val;return el}));
 if(opts.some(([id])=>id===selected))$('speaker').value=selected;
}
function factors(){
 $('speedValue').textContent=Number($('speed').value).toFixed(2);
 $('pitchValue').textContent=Number($('pitch').value).toFixed(2);
}
function getVoicePrefs(){
 return {voice:$('speaker').value,rate:Number($('speed').value),pitch:Number($('pitch').value),sound:$('readAloud').checked,keep:state.prefs.keep}
}
window.speechSynthesis?.getVoices();
if(window.speechSynthesis)window.speechSynthesis.onvoiceschanged=()=>{if($('soundPanel').open)fillVoices($('speaker').value)};
$('voice').onclick=()=>{
 if(!state||busy)return;
 stopVoice();fillVoices(state.prefs.voice);
 $('speed').value=state.prefs.rate;$('pitch').value=state.prefs.pitch;factors();
 $('readAloud').checked=state.prefs.sound;
 $('speechInfo').textContent=state.piper?'Piper ist installiert.':'Optional: Stimme.cmd installiert eine deutsche Männerstimme.';
 $('soundPanel').showModal()
};
$('speed').oninput=$('pitch').oninput=factors;
$('butler').onclick=()=>{$('speed').value=.94;$('pitch').value=.88;factors()};
$('neutral').onclick=()=>{$('speed').value=1;$('pitch').value=1;factors()};
$('audition').onclick=()=>talk('Guten Abend, Master. Ich bin bereit. Welches Problem darf ich uns heute ersparen?',getVoicePrefs(),true);
$('soundPanel').oncancel=stopVoice;
$('soundClose').onclick=()=>{stopVoice();$('soundPanel').close()};
$('soundSave').onclick=async()=>{stopVoice();const r=await send('preferences','',{prefs:getVoicePrefs()});if(r)$('soundPanel').close()};
$('keep').onchange=async()=>{
 const keep=$('keep').checked;
 if(!keep&&!confirm('Gespeicherten Gesprächsverlauf löschen?')){$('keep').checked=true;return}
 const r=await send('preferences','',{prefs:{...state.prefs,keep}});
 if(!r)$('keep').checked=state.prefs.keep
};
function listCopies(){
 $('copies').replaceChildren(...state.backups.map(name=>{const n=node('option',name);n.value=name;return n}));
 $('recover').disabled=!state.backups.length;
}
$('project').onclick=()=>{if(!busy&&state){listCopies();$('result').textContent='';$('lab').showModal()}};
$('closeLab').onclick=()=>$('lab').close();
$('mapProject').onclick=()=>{$('lab').close();show('chat');send('overview')};
for(const [id,action] of [['makeCopy','backup'],['recover','restore'],['testProject','selftest']]){
 $(id).onclick=async()=>{
  if(busy)return;
  $('result').textContent='Arbeite …';
  if(!await send(action,action==='restore'?$('copies').value:''))$('result').textContent='Vorgang fehlgeschlagen.'
 }
}
$('clear').onclick=()=>{if(confirm('Dialog, gespeicherte Gespräche und Vorschau löschen? Aufgaben und Notizen bleiben erhalten.')){stopVoice();send('clear')}};
$('quit').onclick=()=>{if(!busy&&confirm('Jarvis beenden?'))send('stop')};
$('model').onclick=()=>{if(!busy&&state){$('name').value=state.model;$('port').value=state.port;$('found').replaceChildren();$('diagnostic').textContent='';$('settings').showModal()}};
$('scan').onclick=async()=>{$('found').textContent='Suche …';const r=await send('scan','',{port:Number($('port').value)});if(!r)$('found').textContent='Suche fehlgeschlagen.'};
$('back').onclick=()=>$('settings').close();
$('config').onsubmit=e=>{e.preventDefault();if(!busy){$('settings').close();send('save',$('name').value.trim(),{port:Number($('port').value)})}};
function snapshot(src,w,h){
 if(!w||!h)throw Error();
 const f=Math.min(1,1440/Math.max(w,h)),c=document.createElement('canvas');
 c.width=Math.max(1,w*f);c.height=Math.max(1,h*f);
 c.getContext('2d').drawImage(src,0,0,c.width,c.height);
 preview(c.toDataURL('image/jpeg',.84))
}
$('file').onchange=async e=>{
 const file=e.target.files[0];if(!file)return;
 try{if(file.size>16000000)throw Error();const pic=await createImageBitmap(file);snapshot(pic,pic.width,pic.height);pic.close()}
 catch{notice('Bild konnte nicht geladen werden. Maximal 16 MB.')}finally{e.target.value=''}
};
$('capture').onclick=async()=>{
 let stream;
 try{
  stream=await navigator.mediaDevices.getDisplayMedia({video:true,audio:false});
  const v=document.createElement('video');v.srcObject=stream;v.muted=true;await v.play();
  snapshot(v,v.videoWidth,v.videoHeight)
 }catch{notice('Keine Aufnahme. Du kannst auch eine Bilddatei wählen.')}
 finally{stream?.getTracks().forEach(t=>t.stop())}
};
$('remove').onclick=()=>preview('');

const alerted=new Set();
function tick(){
 if(!state)return;
 const due=state.reminders.filter(([,stamp])=>stamp*1000<=Date.now());
 $('alarm').hidden=!due.length;
 document.title=due.length?'Erinnerung · Jarvis':'Jarvis · Persönlicher Assistent';
 if(!due.length)return;
 $('alarm').textContent='Jetzt fällig · '+due[0][2]+(due.length>1?' (+'+(due.length-1)+')':'')+'   ↗';
 let changed=false;
 for(const [id,stamp] of due){
  const token=id+'-'+stamp;
  if(!alerted.has(token)){changed=true;alerted.add(token)}
 }
 if(changed){
  paintEvents();
  talk('Master, eine Erinnerung ist fällig.');
 }
}
function paintEvents(){
 $('num').textContent=state.reminders.length||'';
 $('events').replaceChildren(...state.reminders.map(([id,stamp,title])=>{
  const expired=stamp*1000<=Date.now();
  const when=new Date(stamp*1000).toLocaleString('de-DE',{dateStyle:'short',timeStyle:'short'});
  const item=node('div','',expired?'event expired':'event');
  item.append(node('small',(expired?'FÄLLIG · ':'')+when),node('div',title));
  if(expired)item.append(button('+10 Min.',()=>send('snooze',String(id))));
  item.append(button(expired?'Erledigt':'Entfernen',()=>{
   if(expired||confirm('Diese Erinnerung entfernen?'))send('dismiss',String(id))
  }));
  return item
 }));
 if(!state.reminders.length)$('events').textContent='Noch keine Erinnerungen.';
}
function openClock(){
 if(!state||busy)return;
 const d=new Date(Date.now()+11*60000);
 $('when').value=new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16);
 $('eventStatus').textContent='';paintEvents();$('clock').showModal();
}
$('agenda').onclick=$('alarm').onclick=openClock;
$('closeClock').onclick=()=>$('clock').close();
$('newEvent').onsubmit=async e=>{
 e.preventDefault();if(busy)return;
 const d=new Date($('when').value);
 const local=new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16);
 if(local!==$('when').value){$('eventStatus').textContent='Bitte überprüfe die Ortszeit.';return}
 const r=await send('remind',$('subject').value,{due:Math.floor(d.getTime()/1000)});
 if(r?.saved)$('subject').value='';
 if(!r)$('eventStatus').textContent='Nicht gespeichert. Prüfe die Eingabe.';
};
$('today').onclick=()=>{if(!busy){msg('Was steht heute an?',true);send('say','Heute')}};
$('probe').onclick=async()=>{
 if(busy)return;
 $('diagnostic').textContent='Teste Modell … Bitte beim ersten Start etwas Geduld.';
 const r=await send('check',$('name').value.trim(),{port:Number($('port').value)});
 if(!r)$('diagnostic').textContent='Test fehlgeschlagen.';
};
$('port').oninput=$('name').oninput=()=>{$('diagnostic').textContent=''};
const timer=setInterval(tick,2000);
function chooseRoute(){
 const mode=$('route').value;
 const code=mode==='code'||mode==='edit';
 $('source').hidden=!code;
 $('export').hidden=true;
 $('memory').checked=false;
 $('memory').disabled=mode!=='say';
 $('routeInfo').textContent={say:'',web:'Nur diese Eingabe geht ins Internet. Gib Suchbegriffe oder eine HTTPS-Adresse ein.',
 code:'Projektübersicht, Ausschnitte aus vier Dateien und zwei Gesprächspaare gehen an das lokale Modell.',
 edit:'Beschreibe eine kleine Änderung. Jarvis zeigt zuerst die Unterschiede.'}[mode]||'';
 $('input').placeholder={web:'Suchbegriffe oder https://…',code:'Wie funktioniert diese Datei?',edit:'Welche Stelle möchtest du ändern?',say:'Schreib mir eine Nachricht …'}[mode];
}
$('route').onchange=chooseRoute;
$('source').onchange=()=>{$('export').hidden=true};
$('export').onclick=()=>{if(confirm('Diesen Vorschlag als eigene ZIP speichern? Das laufende Programm bleibt unverändert.'))send('export')};
send('state');
