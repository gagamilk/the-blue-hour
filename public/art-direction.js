/* The Blue Hour / V6.0 — deterministic editorial studies. No network or personal data. */
(function(){
'use strict';
const styles=['Orbital atlas','Wave field','Chromatic architecture','Interference study'];
const palettes=[['#0B1532','#2547E8','#A8BAFD','#E9EEFF'],['#081B34','#1674CB','#7CC8E8','#D7F3FC'],['#17133D','#4C47D8','#9BA5FF','#F1EDFF'],['#081E3A','#285F9A','#9CBFE4','#E6F1FF']];
const hash=s=>Array.from(String(s)).reduce((n,c)=>Math.imul(n^c.charCodeAt(0),16777619)>>>0,2166136261);
function rng(seed){let a=seed>>>0;return ()=>{a=(a+0x6D2B79F5)>>>0;let t=Math.imul(a^(a>>>15),1|a);t^=t+Math.imul(t^(t>>>7),61|t);return ((t^(t>>>14))>>>0)/4294967296;};}
const num=n=>Number(n.toFixed(2));
const safe=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
const initial=id=>hash(id)%styles.length;
function art(id,variant=initial(id),density=50){
 variant=Number.isInteger(variant)&&variant>=0&&variant<4?variant:initial(id);density=Math.max(0,Math.min(100,Number(density)||0));
 const seed=hash(id+'|'+variant),r=rng(seed),[bg,blue,light,white]=palettes[hash(id+'color')%palettes.length];
 const count=12+Math.round(density*.27),cx=440+num(r()*150),cy=270+num(r()*65),phase=r()*Math.PI*2;
 let shapes='';
 if(variant===0){
  for(let i=0;i<count;i++){const radius=45+i*9;shapes+=`<ellipse cx="${cx}" cy="${cy}" rx="${radius}" ry="${num(radius*.42)}" transform="rotate(${num(i*5+phase*12)} ${cx} ${cy})" fill="none" stroke="${light}" stroke-opacity=".58" stroke-width="1"/>`;}
  shapes+=`<circle cx="${cx}" cy="${cy}" r="96" fill="${blue}"/><path d="M${cx} ${cy-96} A96 96 0 0 1 ${cx} ${cy+96}Z" fill="${light}"/>`;
  for(let i=0;i<7;i++){const a=phase+i*.9,rad=150+i*19;shapes+=`<circle cx="${num(cx+Math.cos(a)*rad)}" cy="${num(cy+Math.sin(a)*rad*.74)}" r="${i%3+3}" fill="${white}"/>`;}
 }else if(variant===1){
  for(let i=0;i<count;i++){let d='';for(let x=-30;x<=990;x+=12){const y=65+i*(450/count)+Math.sin(x/110+phase+i*.18)*(26+i*1.6)+Math.cos(x/190-i*.14)*37;d+=`${x===-30?'M':'L'}${x} ${num(y)} `;}shapes+=`<path d="${d}" fill="none" stroke="${i%6===0?white:light}" stroke-width="${i%6===0?2.5:1.05}" opacity="${num(.38+i/count*.48)}"/>`;}
  shapes+=`<circle cx="${cx}" cy="${cy}" r="105" fill="${blue}" opacity=".58"/><circle cx="${cx}" cy="${cy}" r="105" fill="none" stroke="${white}" stroke-width="1.4"/>`;
 }else if(variant===2){
  const cols=6,rows=4,cell=104;for(let y=0;y<rows;y++)for(let x=0;x<cols;x++){const X=335+x*cell,Y=60+y*cell,k=Math.floor(r()*4),c=[blue,light,white,blue][Math.floor(r()*4)];shapes+=`<rect x="${X}" y="${Y}" width="${cell}" height="${cell}" fill="none" stroke="${light}" stroke-opacity=".23"/>`;if(k===0)shapes+=`<path d="M${X} ${Y}h${cell}v${cell}Z" fill="${c}"/>`;else if(k===1)shapes+=`<path d="M${X} ${Y}h${cell}a${cell} ${cell} 0 0 1 -${cell} ${cell}Z" fill="${c}"/>`;else if(k===2)shapes+=`<circle cx="${X+52}" cy="${Y+52}" r="${num(20+density*.28)}" fill="${c}"/>`;else shapes+=`<rect x="${X+12}" y="${Y+12}" width="80" height="80" fill="${c}"/>`;}
 }else{
  for(let j=0;j<2;j++)for(let i=0;i<count;i++){const x=cx+(j===0?-104:104),y=cy+(j===0?-25:25),radius=12+i*10;shapes+=`<circle cx="${x}" cy="${y}" r="${radius}" fill="none" stroke="${j===0?blue:light}" stroke-width="${i%5===0?3:1.2}" opacity=".78"/>`;}
  shapes+=`<path d="M${cx-10} 72V468M270 ${cy}H900" stroke="${white}" stroke-dasharray="3 7" opacity=".7"/>`;
 }
 const date=/^\d{4}-\d{2}-\d{2}$/.test(id)?id:'DAILY STUDY';
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 576" role="img" aria-label="${styles[variant]} — generative geometric cover for ${safe(date)}"><title>${styles[variant]} / ${safe(date)}</title><rect width="960" height="576" fill="${bg}"/><g stroke="${light}" stroke-opacity=".14">${Array.from({length:13},(_,i)=>`<path d="M${i*80} 0V576"/>`).join('')}${Array.from({length:9},(_,i)=>`<path d="M0 ${i*72}H960"/>`).join('')}</g><g class="bh6-art-form">${shapes}</g><rect x="25" y="25" width="910" height="526" fill="none" stroke="${light}" stroke-opacity=".6"/><rect x="26" y="26" width="267" height="524" fill="${bg}" fill-opacity=".94"/><path d="M293 26V550" stroke="${light}" stroke-opacity=".55"/><g fill="${white}" font-family="Arial, Helvetica, sans-serif"><text x="49" y="68" font-size="13" letter-spacing="2.8">THE BLUE HOUR</text><text x="48" y="236" font-size="61" font-weight="700" letter-spacing="-4">${['ORBIT','WAVE','FORM','FIELD'][variant]}</text><text x="49" y="263" font-size="12" letter-spacing="2">VISUAL STUDY / 0${variant+1}</text><text x="49" y="501" font-size="13" letter-spacing="1.7">${safe(date)}</text><text x="49" y="523" font-size="10" letter-spacing="1.4">GENERATIVE EDITORIAL</text></g><g>${[bg,blue,light,white].map((c,i)=>`<rect x="${49+i*45}" y="287" width="41" height="24" fill="${c}" stroke="${light}" stroke-width=".5"/>`).join('')}</g><path d="M908 47v22m-11-11h22M908 507v22m-11-11h22" stroke="${white}" stroke-width="1"/></svg>`;
}
if(typeof module==='object'&&module.exports)module.exports={art,hash,initial,styles};
if(typeof document==='undefined')return;
const main=document.getElementById('main');if(!main)return;
const storeKey='bh6-motion';let motion=false;try{motion=localStorage.getItem(storeKey)==='true';}catch(_){}
function enhance(){
 const figure=main.querySelector('.hero-art'), select=main.querySelector('#edition-select');if(!figure||!select||figure.querySelector('.bh6-studio'))return;
 const id=select.value, original=figure.querySelector('img'),caption=figure.querySelector('figcaption');if(!original||!caption)return;
 const panel=document.createElement('div');panel.className='bh6-studio';panel.innerHTML='<div class="bh6-plate"></div><div class="bh6-meta"><span>ART DIRECTION / V6.0</span><span class="bh6-art-name"></span></div><details class="bh6-controls"><summary>Explore the cover <span>↗</span></summary><div class="bh6-control-grid"><label>Composition<select class="bh6-variant"></select></label><label>Detail <input class="bh6-density" type="range" min="0" max="100" value="50"></label><label class="bh6-motion-label"><input class="bh6-motion" type="checkbox"> Animate cover</label><button type="button" class="bh6-reset">Daily artwork</button><button type="button" class="bh6-original">Original illustration</button><button type="button" class="bh6-download">Save SVG ↓</button></div><p class="bh6-note">A date-seeded graphic study, created in your browser. Motion is optional. Original illustrations are still available.</p></details>';
 const q=s=>panel.querySelector(s),picker=q('.bh6-variant'),slider=q('.bh6-density'),plate=q('.bh6-plate'),toggle=q('.bh6-motion'),originalButton=q('.bh6-original');
 styles.forEach((name,i)=>{const option=document.createElement('option');option.value=i;option.textContent=name;picker.append(option);});picker.value=initial(id);toggle.checked=motion;
 let originalMode=false;
 function draw(){plate.innerHTML=art(id,+picker.value,+slider.value);q('.bh6-art-name').textContent=styles[+picker.value];plate.classList.toggle('bh6-animate',motion);plate.hidden=originalMode;original.hidden=!originalMode;caption.hidden=!originalMode;originalButton.textContent=originalMode?'Generative artwork':'Original illustration';q('.bh6-download').disabled=originalMode;picker.disabled=originalMode;slider.disabled=originalMode;toggle.disabled=originalMode;}
 picker.addEventListener('change',draw);slider.addEventListener('input',draw);toggle.addEventListener('change',()=>{motion=toggle.checked;try{localStorage.setItem(storeKey,String(motion));}catch(_){}draw();});
 originalButton.addEventListener('click',()=>{originalMode=!originalMode;draw();});q('.bh6-reset').addEventListener('click',()=>{originalMode=false;picker.value=initial(id);slider.value=50;draw();});
 q('.bh6-download').addEventListener('click',()=>{const blob=new Blob([art(id,+picker.value,+slider.value)],{type:'image/svg+xml'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`blue-hour-${id}-study-${+picker.value+1}.svg`;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);});
 figure.append(panel);draw();
}
new MutationObserver(enhance).observe(main,{childList:true});enhance();
})();
