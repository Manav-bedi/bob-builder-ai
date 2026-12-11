// Conversation is held in this browser tab, not in a server-side global session.
(()=>{
  let draft={}, last=null;
  const log=$('chat-log'), input=$('chat-input'), send=$('chat-send'), reset=$('chat-reset'), apply=$('chat-apply'), fields=$('chat-fields');
  const names={width:'Width (ft)',depth:'Depth (ft)',location:'Location',bedrooms:'Bedrooms',bathrooms:'Bathrooms',parking:'Parking',budget:'Budget (INR)',floors:'Floors',mode:'Mode',rate:'Rate',draft_setback:'Draft setback'};
  function bubble(text,kind){const p=document.createElement('p');p.className='chat-'+kind;p.textContent=text;log.append(p);log.scrollTop=log.scrollHeight;}
  function line(text){const p=document.createElement('p');p.textContent=text;fields.append(p);}
  async function status(){try{const r=await fetch('/api/assistant/status');if(!r.ok)throw Error();const s=await r.json();$('ai-status').textContent=s.configured?'Configured: '+s.provider+' / '+s.model+' (not yet verified)':'Offline parser · No model configured';}catch{$('ai-status').textContent='Configuration unavailable';}}
  function display(r){fields.replaceChildren();for(const [k,v] of Object.entries(r.draft))line((names[k]||k)+': '+(typeof v==='boolean'?(v?'Yes':'No'):v)+(r.issues[k]?' — '+r.issues[k]:''));if(r.missing.length)line('Still needed: '+r.missing.map(k=>names[k]||k).join(', '));if(r.unsupported.length)line('Not modeled: '+r.unsupported.join('; '));apply.disabled=!r.ready;}
  send.onclick=async()=>{const text=input.value.trim();if(!text)return;send.disabled=true;reset.disabled=true;apply.disabled=true;input.disabled=true;bubble(text,'user');input.value='';$('ai-status').textContent='Processing requirements…';try{const r=await post('/api/assistant',{text,previous:draft});draft=r.draft;last=r;display(r);$('ai-status').textContent='Used: '+r.engine;bubble([r.fallback_reason,r.question||'All required fields are valid. Review the values and apply them to the planning form.',...r.notes,...r.unsupported.map(x=>'Not modeled: '+x)].filter(Boolean).join('\n'),'bot');}catch(e){bubble('Request failed. Please retry. '+e.message,'bot');input.value=text;apply.disabled=!last?.ready;status();}finally{send.disabled=false;reset.disabled=false;input.disabled=false;input.focus();}};
  input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!send.disabled){e.preventDefault();send.click();}});
  reset.onclick=()=>{draft={};last=null;log.replaceChildren();fields.replaceChildren();input.value='';apply.disabled=true;bubble('Tell me about your plot and house. I will ask for missing details.','bot');status();};
  apply.onclick=()=>{if(!last?.ready)return;for(const [k,v] of Object.entries(last.fields)){const el=form.elements.namedItem(k);if(el){if(el.type==='checkbox')el.checked=v;else el.value=v;}}bubble('Applied to the form. Check all values, then click Generate floor plans.','bot');};
  status();
})();
