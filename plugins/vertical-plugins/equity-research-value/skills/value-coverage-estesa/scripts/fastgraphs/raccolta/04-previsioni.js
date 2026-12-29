// 04 - I tre scenari con la scomposizione del rendimento, il percorso delle revisioni.
const o=[];const B=['Back to fair value','Back to its','Stays where it is'];
for(const p of B){const b=[...document.querySelectorAll('button,[role=radio]')].find(x=>(x.innerText||'').trim().startsWith(p));if(!b)continue;b.click();await F.w(1700);const s=F.g('# of Analysts',0),w=F.nx(s);o.push('S '+b.innerText.trim().replace(/\s+/g,' ')+'|'+[...w.querySelectorAll('.highcharts-data-label text')].map(F.tx).join('~')+'|'+(F.T().match(/Total return: [^|]*/)||[''])[0])}
[...document.querySelectorAll('button,[role=radio]')].find(x=>(x.innerText||'').trim().startsWith(B[0]))?.click();
const y0=F.top(F.g('# of Analysts',0));const v=[...document.querySelectorAll('svg')].filter(s=>s.getAttribute('viewBox')=='0 0 100 100'&&F.top(s)>y0).map(s=>s.querySelector('path')?.getAttribute('d')||'')[0];o.push('REV '+(v||''));
F.out('previsioni',o.join('\n'))
