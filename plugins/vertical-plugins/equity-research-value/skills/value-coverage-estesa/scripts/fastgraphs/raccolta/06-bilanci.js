// 06 - Bilanci: valori di ogni grafico, selettori per esercizio, vista Table.
const o=[],Y=[...new Set(F.T().match(/\|FY\d\d(?=\|)/g))].map(x=>x.slice(1)).slice(-5);
const i=F.H().findIndex(s=>F.tx(s).includes('Gross margin')),c=t=>t.replace(/ · [A-Z][a-z]+ \d+/,'').replace(/(Return on invested capital|Shares|Free cash flow per share|Funds from operations per share) /,'').replace(' Dividend per share ',';').replace(/ Change since.*| Paid out.*/,'');
for(const [k,d] of [['ROIC',4],['SH',5],['FPS',6]])o.push(k+' '+(await F.tips(F.H()[i+d])).map(c).join('|'));
const G=F.btn(Y[0]).map(b=>b.parentElement);const pk=(k,t)=>[...G[k].querySelectorAll('button,[role=radio]'),...G[k].parentElement.querySelectorAll('button,[role=radio]')].find(x=>x.innerText.trim()==t);
for(const y of Y){pk(0,y)?.click();await F.w(1200);o.push('W'+y+' '+(await F.tips(F.H()[i+1],'.highcharts-point',12)).map(t=>t.replace(/ (Adjusted net income leaves|One-off items).*/,'').replace(/, FY\d+ Amount /,':').replace(' Share of revenue ',':').replace(/ vs FY.*/,'')).filter((t,j,a)=>a.findLastIndex(z=>z.split(':')[0]==t.split(':')[0])==j).join('|'))}
for(const y of [...Y,'5Y']){pk(1,y)?.click();await F.w(900);o.push('C'+y+' '+F.cut('Cash inflow|','How strong is the balance'))}
for(const y of Y){pk(2,y)?.click();await F.w(900);o.push('B'+y+' '+F.cut('|Assets|','Cash and short-term investments|').slice(1))}
F.btn('Table').pop().click();await F.w(1800);o.push('TAB '+F.cut('Income statement;','Back to top'));F.btn('Charts').pop().click();
F.out('bilanci',o.join('\n'))
