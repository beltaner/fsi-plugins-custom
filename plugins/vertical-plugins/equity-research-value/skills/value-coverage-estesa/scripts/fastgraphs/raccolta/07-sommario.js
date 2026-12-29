// 07 - Pagina Summary (aprila dalla scheda, poi esegui 00 e questo): legenda, utili con stime, centro delle stime, rendimenti annui, cumulato.
const rdp=(a,e)=>{if(a.length<3)return a;const u=a[0],z=a[a.length-1];let k=0,m=0;for(let i=1;i<a.length-1;i++){const h=Math.abs(u[1]+(z[1]-u[1])*(a[i][0]-u[0])/(z[0]-u[0]||1)-a[i][1]);if(h>m){m=h;k=i}}return m>e?rdp(a.slice(0,k+1),e).slice(0,-1).concat(rdp(a.slice(k),e)):[u,z]};
const o=[],t=F.T(),m=r=>(t.match(r)||[''])[0];
o.push('KEY '+m(/Graph Key\|.*?Type:\|[^|]*/));o.push('EP '+m(/\d\d\/\d\d\|-?[\d.,]+\|.*?(?=\|FY Date)/));
o.push('FC '+m(/Est\. Annual ROR.*?Miss\|[\d.]+%.*?Miss\|[\d.]+%/));o.push('AR '+m(/Annualized Return %\|.*?(?=\|Financial Statements)/).replace(/\|;\|/g,';'));
const s=F.H().find(s=>/Price: [+-][\d,.]+%/.test(F.tx(s)));s.scrollIntoView({block:'center'});await F.w(900);
o.push('LB '+[...s.querySelectorAll('text')].map(F.tx).filter(x=>/%/.test(x)&&/:/.test(x)).join('|'));
o.push('GY '+[...s.querySelectorAll('.highcharts-yaxis-grid path')].map(p=>F.n(p.getAttribute('d'))[1]).join(' ')+'|'+[...s.querySelectorAll('.highcharts-yaxis-labels text')].map(F.tx).join(' '));
o.push('GX '+[...s.querySelectorAll('.highcharts-xaxis-labels text')].map(x=>F.tx(x)+'='+Math.round(x.getAttribute('x'))).join(' '));
const r=s.querySelector('.highcharts-plot-background,.highcharts-plot-border');o.push('PB '+['x','y','width','height'].map(k=>r?.getAttribute(k)).join(' '));
[...s.querySelectorAll('.highcharts-series')].forEach(g=>{const p=g.querySelector('path.highcharts-graph');if(!p)return;const n=F.n(p.getAttribute('d')),a=[];for(let i=0;i<n.length;i+=2)a.push([n[i],n[i+1]]);
const d=(p.getAttribute('stroke-dasharray')||'none')!='none',lin=rdp(a,d?.4:1.2);o.push('SR '+(d?'eps':'prezzo')+'|'+(p.getAttribute('stroke')||'')+'|'+F.dl(lin.map(z=>z[0]/10))+'|'+F.dl(lin.map(z=>z[1])))});
F.out('sommario',o.join('\n'))
