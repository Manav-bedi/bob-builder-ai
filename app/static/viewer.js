/* Shared backend geometry, rendered offline using SVG and a Canvas orthographic projection. */
const furnitureColors={'Bed':'#b6cad8','Wardrobe':'#ab8e71','Sofa':'#809b91','Coffee table':'#b28e68','Counter':'#b9afa0','Shower':'#b8d7df','WC':'#e9e7dc'};
function renderComparison(){
 const p=result.alternatives[selected]; $('export-svg').disabled=!p;
 $('plan-metrics').innerHTML=p?`<div><small>ROOM AREA</small><b>${num(p.metrics.room_area)} ft²</b></div><div><small>CIRCULATION</small><b>${num(p.metrics.circulation_percent)}%</b></div><div><small>OPENINGS</small><b>${p.metrics.doors} doors · ${p.metrics.windows} windows</b></div>`:'';
 $('comparison').innerHTML=p?`<h3>Ranked design alternatives</h3><div class="comparison-grid">${result.alternatives.map((a,i)=>`<button class="compare-card ${i===selected?'chosen':''}" data-index="${i}"><strong>${a.id}</strong><span class="score">${a.score}<small>/100</small></span><span class="score-track"><i style="width:${a.score}%"></i></span><small>Wing split ${Math.round(a.wing_ratio*100)} / ${Math.round((1-a.wing_ratio)*100)}</small><small>${money(a.estimate)}</small></button>`).join('')}</div><details><summary>How this layout is ranked</summary><p class="muted">100 minus the following heuristic penalties (lower is better). Not an architectural quality certification.</p>${Object.entries(p.penalties).map(([k,v])=>`<div class="penalty"><span>${k}</span><b>${v.toFixed(2)}</b></div>`).join('')}</details>`:'';
 $('comparison').querySelectorAll('[data-index]').forEach(b=>b.onclick=()=>{selected=Number(b.dataset.index);render();});
}
function draw(){
 if(!result)return;
 const p=result.alternatives[selected],r=result.requirements;
 for(const [id,v] of [['view2d','2d'],['view3d','3d'],['draft','draft']]){$(id).classList.toggle('active',view===v);$(id).setAttribute('aria-pressed',String(view===v));}
 $('rotation').hidden=view!=='3d'||!p;
 $('caption').textContent=view==='draft'?'Initial footprint before correction.':!p?result.message:view==='3d'?'Drag to orbit · scroll to zoom · toggle full-height walls. Conceptual 3D projection, not a structural model.':'Conceptual room geometry with shared openings and indicative furniture. No wall-thickness or furniture-clearance validation.';
 if(view==='3d'&&p){draw3d(p,r);return;}
 $('drawing').innerHTML=makeSVG(p,r,view==='draft');
}
function makeSVG(p,r,draft=false){
 const s=Math.min(570/r.width,382/r.depth),ox=(760-r.width*s)/2,oy=52;
 const X=x=>ox+x*s,Y=y=>oy+(r.depth-y)*s;
 const rect=(a,fill,stroke='#426058',sw=1,rx=0)=>`<rect x="${X(a.x)}" y="${Y(a.y+a.d)}" width="${a.w*s}" height="${a.d*s}" rx="${rx}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
 const line=(x1,y1,x2,y2,stroke,sw=1,dash='')=>`<line x1="${X(x1)}" y1="${Y(y1)}" x2="${X(x2)}" y2="${Y(y2)}" stroke="${stroke}" stroke-width="${sw}" ${dash?'stroke-dasharray="'+dash+'"':''}/>`;
 let out=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 510" role="img" aria-label="Generated architectural concept plan"><defs><pattern id="grid" width="18" height="18" patternUnits="userSpaceOnUse"><path d="M18 0H0V18" fill="none" stroke="#e4ebe4"/></pattern></defs><rect width="760" height="510" fill="#f7faf6"/><rect width="760" height="510" fill="url(#grid)"/>${rect({x:0,y:0,w:r.width,d:r.depth},'#edf2e9','#78917b',1.5)}<text x="380" y="23" text-anchor="middle" font-size="12" fill="#38564c" font-family="Arial">${r.width} ft × ${r.depth} ft · PLOT BOUNDARY</text><path d="M690 66V32l-5 10m5-10 5 10" stroke="#184d40" fill="none" stroke-width="2"/><text x="690" y="25" text-anchor="middle" font-size="12" fill="#184d40">N</text>`;
 if(draft||!p){out+=rect(draft?result.draft:result.corrected,draft?'#efc6b7':'#dae7d2',draft?'#a14228':'#47734d',2);}
 else {
  const g=p.geometry;
  if(g.parking){const a=g.parking;out+=rect(a,'#d6ddd4','#9ba99b');out+=rect({x:a.x+1.7,y:a.y+1,w:a.w-3.4,d:a.d-2},'#a7b6ad','#5a7467',1,4);out+=rect({x:a.x+2.1,y:a.y+5,w:a.w-4.2,d:6},'#dfe9e5','#5a7467',1,3);out+=`<text x="${X(a.x+a.w/2)}" y="${Y(a.y+a.d/2)}" font-size="9" text-anchor="middle" fill="#273f36">PARKING</text>`;}
  out+=rect(p.corridor,'#f7f4e8','none',0);
  for(const a of p.rooms)out+=rect(a,colors[a.kind],'none',0);
  for(const f of g.furniture){out+=rect(f,furnitureColors[f.name]||'#b9b3a2','#64756d',.7,2);if(f.name==='Bed'){out+=rect({x:f.x+.08*f.w,y:f.y+.7*f.d,w:.84*f.w,d:.22*f.d},'#f0f4f5','#879fae',.5,1);}}
  for(const w of g.walls){const {x1,y1,x2,y2,opening:o}=w;const len=Math.hypot(x2-x1,y2-y1);const at=t=>[x1+(x2-x1)*t,y1+(y2-y1)*t];if(!o){out+=line(x1,y1,x2,y2,'#233b35',3);continue;}const lo=o.center-o.width/len/2,hi=o.center+o.width/len/2;const a=at(lo),b=at(hi);out+=line(x1,y1,...a,'#233b35',3)+line(...b,x2,y2,'#233b35',3);if(o.kind==='window'){out+=line(...a,...b,'#3588a2',4);out+=line(...a,...b,'#c8edf2',1);}else{const room=p.rooms.find(r=>r.name===o.room);const direction=room?(room.x<p.corridor.x?-1:1):0;const end=direction?[a[0]+direction*o.width,a[1]]:[a[0],a[1]+o.width];out+=line(...a,...end,'#8c7450',1.5);const sweep=direction===-1?1:0;out+=`<path d="M${X(end[0])} ${Y(end[1])} A${o.width*s} ${o.width*s} 0 0 ${o.room==='Entrance'?0:sweep} ${X(b[0])} ${Y(b[1])}" fill="none" stroke="#9e9076" stroke-width=".8" stroke-dasharray="2 2"/>`;}}
  for(const a of p.rooms){const cx=X(a.x+a.w/2),cy=Y(a.y+a.d/2),fs=Math.max(7,Math.min(12,a.w*s/8));out+=`<text x="${cx}" y="${cy-4}" font-size="${fs}" text-anchor="middle" font-weight="bold" fill="#19372e" paint-order="stroke" stroke="white" stroke-width="2">${a.name}</text><text x="${cx}" y="${cy+9}" font-size="${Math.max(6,fs-2)}" text-anchor="middle" fill="#263e36" paint-order="stroke" stroke="white" stroke-width="1.8">${num(a.w)} × ${num(a.d)} ft</text>`;}
  const c=p.corridor,cx=X(c.x+c.w/2),cy=Y(c.y+c.d/2);out+=`<text x="${cx}" y="${cy}" transform="rotate(-90 ${cx} ${cy})" text-anchor="middle" font-size="9" fill="#55635c">ACCESS CORRIDOR</text>`;
 }
 out+=`<rect x="${ox}" y="${Y(0)+8}" width="${r.width*s}" height="17" rx="3" fill="#8a9a91"/><path d="M${ox} ${Y(0)+16}h${r.width*s}" stroke="#f7faf6" stroke-dasharray="8 6"/><text x="380" y="${Y(0)+39}" font-size="11" text-anchor="middle" fill="#38564c">ROAD / FRONT</text><g font-size="10" fill="#38564c"><rect x="26" y="483" width="13" height="4" fill="#3588a2"/><text x="45" y="489">Window</text><path d="M116 488h14v-12" stroke="#8c7450" fill="none"/><text x="137" y="489">Door</text><text x="730" y="489" text-anchor="end">CONCEPT ONLY · FEET</text></g></svg>`;
 return out;
}
function draw3d(p,r){
 let cv=$('drawing').querySelector('canvas');
 if(!cv){cv=document.createElement('canvas');cv.width=1000;cv.height=650;cv.setAttribute('aria-label','Furnished 3D conceptual model');cv.tabIndex=0;$('drawing').replaceChildren(cv);let drag=null;cv.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY};cv.setPointerCapture(e.pointerId);};cv.onpointermove=e=>{if(!drag)return;$('angle').value=(+$('angle').value+(e.clientX-drag.x)*.65+360)%360;$('tilt').value=Math.max(20,Math.min(75,+$('tilt').value+(e.clientY-drag.y)*.3));drag={x:e.clientX,y:e.clientY};draw();};cv.onpointerup=cv.onpointercancel=()=>{drag=null;};cv.onwheel=e=>{e.preventDefault();$('zoom').value=Math.max(65,Math.min(145,+$('zoom').value+(e.deltaY<0?5:-5)));draw();};}
 // Callbacks use current selection, including after switching alternative tabs.
 const ctx=cv.getContext('2d'),a=+$('angle').value*Math.PI/180,t=+$('tilt').value*Math.PI/180,s=Math.min(750/Math.hypot(r.width,r.depth),620/Math.hypot(r.width,r.depth))*+$('zoom').value/100;
 const project=(x,y,z)=>{x-=r.width/2;y-=r.depth/2;return [500+(x*Math.cos(a)-y*Math.sin(a))*s,350+(x*Math.sin(a)+y*Math.cos(a))*s*Math.sin(t)-z*s*Math.cos(t)];};
 const depth=(x,y,z=0)=>(x-r.width/2)*Math.sin(a)*Math.cos(t)+(y-r.depth/2)*Math.cos(a)*Math.cos(t)+z*Math.sin(t);
 function poly(points,fill,stroke='#6a8178'){ctx.beginPath();points.map(v=>project(...v)).forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fillStyle=fill;ctx.fill();ctx.strokeStyle=stroke;ctx.lineWidth=.85;ctx.stroke();}
 const flat=(x,y,w,d,z=0)=>[[x,y,z],[x+w,y,z],[x+w,y+d,z],[x,y+d,z]];
 ctx.clearRect(0,0,cv.width,cv.height);ctx.fillStyle='#f6f9f5';ctx.fillRect(0,0,cv.width,cv.height);
 poly(flat(0,-3,r.width,3,-.18),'#8e9f96');poly(flat(0,0,r.width,r.depth,-.12),'#dce7d8');
 for(const q of [...p.rooms,{...p.corridor,kind:'Corridor'}])poly(flat(q.x,q.y,q.w,q.d,0),colors[q.kind]||'#f7f4e8');
 const faces=[];function face(pts,col,stroke){faces.push({pts,col,stroke,depth:pts.reduce((sum,v)=>sum+depth(...v),0)/pts.length});}
 function block(x,y,w,d,h,col,z=0){const q=flat(x,y,w,d,z),top=flat(x,y,w,d,z+h);for(let i=0;i<4;i++){const j=(i+1)%4;face([q[i],q[j],top[j],top[i]],col,'#62766c');}face(top,col,'#52695e');}
 if(p.geometry.parking){const q=p.geometry.parking;poly(flat(q.x,q.y,q.w,q.d,.01),'#becbc0');block(q.x+1.7,q.y+1.2,q.w-3.4,q.d-2.4,2.2,'#91a69e');block(q.x+2.2,q.y+5,q.w-4.4,5,1.5,'#c8d9d5',2.2);}
 const h=$('full-walls').checked?8:3.6;
 for(const w of p.geometry.walls){const {x1,y1,x2,y2,opening:o}=w,len=Math.hypot(x2-x1,y2-y1);const at=t=>[x1+(x2-x1)*t,y1+(y2-y1)*t];function panel(lo,hi,z0,z1,col){if(z1<=z0||hi<=lo)return;const A=at(lo),B=at(hi);face([[...A,z0],[...B,z0],[...B,z1],[...A,z1]],col,'#63796e');}
  if(!o){panel(0,1,0,h,'#e5e2d6');continue;}const lo=o.center-o.width/len/2,hi=o.center+o.width/len/2;panel(0,lo,0,h,'#e5e2d6');panel(hi,1,0,h,'#e5e2d6');if(o.kind==='door'){panel(lo,hi,6.8,h,'#e5e2d6');}else{const sill=Math.min(2.4,h*.55),top=Math.min(6,h);panel(lo,hi,0,sill,'#e5e2d6');panel(lo,hi,top,h,'#e5e2d6');panel(lo,hi,sill,top,'#a6d4e0');}}
 for(const f of p.geometry.furniture){block(f.x,f.y,f.w,f.d,Math.min(f.h,h-.15),furnitureColors[f.name]||'#b9b3a2',.04);if(f.name==='Bed')block(f.x+f.w*.1,f.y+f.d*.69,f.w*.8,f.d*.22,.3,'#f2f5f4',Math.min(f.h,h-.15)+.04);}
 faces.sort((a,b)=>a.depth-b.depth).forEach(f=>poly(f.pts,f.col,f.stroke));
 ctx.font='bold 13px Segoe UI, Arial';ctx.textAlign='center';ctx.fillStyle='#23483c';ctx.strokeStyle='#f7faf6';ctx.lineWidth=3;
 if(!$('full-walls').checked)for(const q of p.rooms){const [x,y]=project(q.x+q.w/2,q.y+q.d/2,h+.5);ctx.strokeText(q.name,x,y);ctx.fillText(q.name,x,y);}
 ctx.textAlign='left';ctx.font='bold 15px Segoe UI, Arial';ctx.fillText('BOB / FURNISHED CONCEPT',25,29);ctx.font='12px Segoe UI, Arial';ctx.fillText(`${p.id} · ${r.width} × ${r.depth} ft · ${$('full-walls').checked?'Full-height':'Cutaway'} walls`,25,48);
}
$('zoom').oninput=$('full-walls').onchange=()=>draw();
$('reset-view').onclick=()=>{$('angle').value=35;$('tilt').value=45;$('zoom').value=100;$('full-walls').checked=false;draw();};
$('export-svg').onclick=()=>{const p=result?.alternatives[selected];if(!p)return;const url=URL.createObjectURL(new Blob([makeSVG(p,result.requirements)],{type:'image/svg+xml'}));const a=document.createElement('a');a.href=url;a.download=`bob-${p.id.toLowerCase()}.svg`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
