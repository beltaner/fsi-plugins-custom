// 00 - Funzioni di lettura. Le serie escono come differenze (F.dl): i numeri assoluti a 4 cifre in fila
// vengono scambiati per numeri di carta e oscurati.
// Si esegue per prima su ogni pagina aperta (e di nuovo dopo ogni cambio di pagina).
window.F={w:ms=>new Promise(r=>setTimeout(r,ms)),sc:()=>document.querySelector('.app-sidenav__content'),
H:()=>[...document.querySelectorAll('svg.highcharts-root')],
tx:e=>(e?.textContent||'').replace(/\u200b/g,' ').replace(/\s+/g,' ').trim(),
top:e=>e.getBoundingClientRect().top+F.sc().scrollTop,
T:()=>F.sc().innerText.replace(/[\u200b\u00a0\u202f]/g,' ').replace(/\t/g,';').replace(/ *\n+ */g,'|').replace(/ +/g,' '),
cut:(a,b)=>{const t=F.T(),i=t.indexOf(a),j=b?t.indexOf(b,i+a.length):t.length;return i<0?'':t.slice(i,j<0?t.length:j)},
ck:l=>{let a=1,b=0;for(let i=0;i<l.length;i++){a=(a+l.charCodeAt(i))%65521;b=(b+a)%65521}return ((b*65536+a)%1679616).toString(36).padStart(4,'0')},
out:(n,s)=>{const r=[];s.split('\n').forEach(l=>{let q=0;while(l.length>640){const m=l.slice(0,620),c=Math.max(m.lastIndexOf('|'),m.lastIndexOf(','),m.lastIndexOf(' '))+1;r.push((q?'+':'')+l.slice(0,c));l=l.slice(c);q=1}r.push((q?'+':'')+l)});return '<<<FG '+n+' '+r.length+'\n'+r.map(l=>F.ck(l)+' '+l).join('\n')+'\nFG>>>'},
g:(s,k)=>F.H().filter(x=>F.tx(x).includes(s))[k||0],
nx:(s,k)=>{const L=F.H();return L[L.indexOf(s)+(k||1)]},
btn:t=>[...document.querySelectorAll('button,[role=radio]')].filter(x=>(x.innerText||'').trim().replace(/\s+/g,' ')==t),
near:(t,s)=>{const y=F.top(s);return F.btn(t).sort((a,b)=>Math.abs(F.top(a)-y)-Math.abs(F.top(b)-y))[0]},
n:d=>(d||'').match(/-?[\d.]+/g)?.map(Number)||[],
P:(s,c)=>{const n=F.n(s.querySelector(c+' path.highcharts-graph')?.getAttribute('d'));const o=[];for(let i=0;i<n.length;i+=2)o.push([n[i],n[i+1]]);return o},
st:(s,v)=>[...s.querySelectorAll('.highcharts-series')].filter(g=>(g.querySelector('path.highcharts-graph')?.getAttribute('stroke')||'').includes(v)).map(g=>'.'+g.getAttribute('class').match(/highcharts-series-\d+/)[0])[0],
dl:a=>{let p=0;return a.map(v=>{const r=Math.round(v*10),d=r-p;p=r;return d}).join(',')},
tips:async(s,sel,m)=>{s.scrollIntoView({block:'center'});await F.w(500);let o=[];for(let r=0;r<2;r++){o=[];for(const e of [...s.querySelectorAll(sel||'.highcharts-point')].slice(0,r?(m||60):1)){const b=e.getBoundingClientRect(),v={bubbles:true,clientX:b.left+b.width/2,clientY:b.top+Math.min(b.height/2,10)};for(const t of ['pointerover','mouseover','pointermove','mousemove'])e.dispatchEvent(new (t[0]=='p'?PointerEvent:MouseEvent)(t,v));await F.w(130);o.push([...document.querySelectorAll('.highcharts-tooltip')].map(F.tx).filter(Boolean).pop()||'')}}return [...new Set(o)].filter(Boolean)}};
await F.w(2500);let n0=-1;for(let k=0;k<4&&n0!=F.H().length;k++){n0=F.H().length;for(let y=0;y<F.sc().scrollHeight;y+=700){F.sc().scrollTop=y;await F.w(350)}}
location.href+' | grafici '+F.H().length+' | '+(F.T().match(/At close: [^|]+/)||[''])[0]
