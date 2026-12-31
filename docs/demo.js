'use strict';

// Each tile is one decoded frame from the CLI demo, in original sequence order.
const sample = [
  {start:12, end:60, text:"Start with the wide shot."},
  {start:84, end:120, text:"Cut on movement."},
  {start:144, end:204, text:"Hold the last frame a little longer."}
];
const colors = ['#f5bb56','#f0d7af','#a9c5bd'];
const fps = 24;
const get = id => document.getElementById(id);
const context = get('frame').getContext('2d');
const atlas = new Image();
const label = n => String(n).padStart(2,'0');
const seconds = frame => (frame/fps).toFixed(2)+' s';
const lengthOf = cut => cut.end - cut.start;
function make(tag, text, className=''){
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

let rows, sequence, total, cursor = 0, timer, ready = false;
function seek(position){
  cursor = total ? Math.max(0, Math.min(position, total-1)) : 0;
  get('scrub').value = cursor;
  get('clock').textContent = seconds(cursor);
  get('track').style.setProperty('--cursor', (total ? cursor/total*100 : 0)+'%');
  const active = sequence.find(shot => cursor < shot.out + lengthOf(shot.cut));
  if(!active){
    context.clearRect(0,0,189,336);
    get('caption').textContent = '';
    get('badge').textContent = 'No shots';
    return;
  }
  for (const shot of sequence) shot.button.setAttribute('aria-current', String(shot===active));
  get('caption').textContent = active.cut.text;
  get('badge').textContent = label(active.id);
  const tile = active.tile + cursor - active.out;
  if(ready) context.drawImage(atlas, (tile%12)*189, Math.floor(tile/12)*336,189,336,0,0,189,336);
}
function pause(){
  cancelAnimationFrame(timer);
  timer = null;
  get('play').textContent='▶';
  get('play').setAttribute('aria-label','Play preview');
}
get('play').onclick=()=>{
  if(timer){pause(); return}
  if(cursor===total-1) seek(0);
  const start = performance.now() - cursor * 1000/fps;
  get('play').textContent='Ⅱ';
  get('play').setAttribute('aria-label','Pause preview');
  function next(now){
    const at = Math.floor((now-start)*fps/1000);
    if(at!==cursor) seek(at);
    if(at>=total){
      pause();
      get('clock').textContent=seconds(total);
      get('track').style.setProperty('--cursor','100%');
    }
    else timer=requestAnimationFrame(next);
  }
  timer=requestAnimationFrame(next);
};
get('scrub').oninput=e=>{pause();seek(Number(e.target.value))};
document.addEventListener('visibilitychange',()=>{if(document.hidden) pause()});
function update(){
  pause();
  total=0;
  sequence=rows.filter(row=>row.keep);
  get('track').replaceChildren();
  for (const shot of sequence){
    shot.out=total;
    total+=lengthOf(shot.cut);
    const part=make('button','');
    part.style.flexGrow=lengthOf(shot.cut);
    part.style.backgroundColor=colors[shot.id-1];
    part.append(make('span',label(shot.id)));
    part.setAttribute('aria-label','Jump to cut '+shot.id+' at '+seconds(shot.out));
    part.onclick=()=>{pause();seek(shot.out)};
    get('track').append(part);
    shot.button=part;
  }
  get('count').textContent=total+' frames';
  get('end').textContent=get('total').textContent=seconds(total);
  get('scrub').max=Math.max(0,total-1);
  get('play').disabled=!total || !ready;
  get('scrub').disabled=!total;
  get('save').disabled=!total;
  get('srt').disabled=!sequence.some(shot=>shot.cut.text.trim());
  const done=sequence.map(s=>s.id).join('')==='13';
  get('hint').textContent=!total?'Choose at least one shot.':done?
    'Two shots, 108 frames. The last shot now starts at 2.00 seconds.':
    'Edit a caption or use the arrows to change the order. Select a block to preview it.';
  seek(done ? sequence[1].out : 0);
}
function drawRows(){
  get('rows').replaceChildren();
  rows.forEach((shot,i)=>{
    const line=make('div','',shot.keep?'row':'row off');
    const toggle=make('label','');
    const check=make('input','');
    check.type='checkbox';
    check.checked=shot.keep;
    check.setAttribute('aria-label','Keep cut '+shot.id);
    check.onchange=()=>{
      shot.keep=check.checked;
      line.classList.toggle('off',!shot.keep);
      update();
      if(shot.keep)seek(shot.out);
    };
    const info=make('span','','label');
    info.append(make('b',label(shot.id)),make('span',seconds(lengthOf(shot.cut))));
    toggle.append(check,info);
    const text=make('input','');
    text.type='text';
    text.maxLength=92;
    text.setAttribute('aria-label','Caption for cut '+shot.id);
    text.placeholder='Add caption';
    text.value=shot.cut.text;
    text.oninput=()=>{
      text.value=text.value.replace(/[\u0000-\u001f\u007f-\u009f\u2028\u2029]/g,'');
      shot.cut.text=text.value;
      update();
      if(shot.keep) seek(shot.out);
    };
    const swap=make('div','','swap');
    for(const direction of [-1,1]){
      const button=make('button',direction<0?'↑':'↓');
      const j=i+direction;
      button.disabled=!rows[j];
      button.setAttribute('aria-label','Move cut '+shot.id+(direction<0?' earlier':' later'));
      button.onclick=()=>{
        [rows[i],rows[j]]=[rows[j],rows[i]];
        drawRows();
        if(shot.keep)seek(shot.out);
        get('rows').children[j].querySelector('input').focus();
      };
      swap.append(button);
    }
    line.append(toggle,text,swap);
    get('rows').append(line);
  });
  update();
}
function save(contents,name,type){
  const url=URL.createObjectURL(new Blob([contents],{type}));
  const link=make('a','');
  link.href=url;
  link.download=name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
}
function stamp(frame){
  const ms=Math.round(frame*1000/fps);
  return '00:00:'+label(Math.floor(ms/1000))+','+String(ms%1000).padStart(3,'0');
}
get('save').onclick=()=>{
  const plan={version:1,fps:String(fps),cuts:sequence.map(shot=>shot.cut)};
  save(JSON.stringify(plan,null,2)+'\n','reviewed.json','application/json');
};
get('srt').onclick=()=>{
  let srt='',n=0;
  for(const {cut,out} of sequence){
    if(cut.text.trim())srt+=[++n,stamp(out)+' --> '+stamp(out+lengthOf(cut)),cut.text.trim(),'',''].join('\n');
  }
  save(srt,'reviewed.srt','text/plain;charset=utf-8');
};
function reset(){
  let tile=0;
  rows=sample.map((cut,i)=>{
    const item={id:i+1,cut:{...cut},keep:true,tile};
    tile+=lengthOf(cut);
    return item;
  });
  drawRows();
}
get('reset').onclick=reset;
atlas.onload=()=>{
  ready=true;
  get('notice').textContent='';
  get('play').disabled=!total;
  seek(cursor);
};
atlas.onerror=()=>{get('notice').textContent='Preview unavailable. You can still edit and download the plan.'};
reset();
atlas.src='frames.webp';
