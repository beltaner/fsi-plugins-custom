// 01 - Tutto il testo della Quick View, in due parti: esegui con PARTE=1 e poi con PARTE=2.
const PARTE=1;const t=F.cut('|Stock|')||F.T(),k=t.indexOf('|The key numbers that matter|');
const p=t.slice(0,k).replace(/\|Quick View\|New\|.*?\|Financials\|/,'|').replace(/in 30 seconds\|.*?\|Is the business growing/,'in 30 seconds|Is the business growing').replace(/\|Have a question about.*?\|(How has it been valued historically\?)/,'|$1').replace(/\|MAX\|(\d+Y\|)+/,'|');
const q=t.slice(k).replace(/\|Back to top\|.*$/,'').replace(/\|From revenue to adjusted net income\|.*?(?=\|Do profits turn)/,'').replace(/\|Are the profits real cash.*?(?=\|How strong is)/,'').replace(/\|About the FAST Graphs score\|.*?(?=\|\S+ against)/,'');
F.out('testo'+PARTE,PARTE==1?p:q)
