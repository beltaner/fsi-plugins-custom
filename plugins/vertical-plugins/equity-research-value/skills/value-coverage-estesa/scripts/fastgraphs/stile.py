"""Stile e strumenti di disegno: colori, caratteri e forme della pagina FAST Graphs, ridisegnati in SVG e HTML."""
import math
from decimal import Decimal, ROUND_HALF_UP
INK,GREY,GRID,BLUE,ORANGE,GREEN,RED='#141726','#667085','#dce1e8','#0f69ff','#fe7100','#20a37a','#e11d48'
AREA='#6da98a'   # #2e8b57 al 75% su bianco
AREAE='#97c5ab'
CSS='''
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,"Inter Display",sans-serif;color:#141726;background:#fff;-webkit-font-smoothing:antialiased;font-size:14px;line-height:20px;font-feature-settings:"cv11" 0}
.fig{width:760px;background:#fff;padding:2px;margin-bottom:40px}
.h2{font-size:20px;font-weight:600;line-height:26px;letter-spacing:-.2px}
.sub{color:#667085;font-size:14px;margin-bottom:12px}
.card{background:#f9f9fa;border:1px solid #e9ebef;border-radius:12px;padding:16px}
.ct{font-size:16px;font-weight:500;line-height:24px}
.big{font-size:22px;line-height:28px;font-weight:400}
.big small{font-size:15px;color:#667085}
.g{color:#667085}.b{font-weight:500;color:#141726}
.gr{color:#168a66}.or{color:#e46500}.rd{color:#d61a44}
.row{display:flex;justify-content:space-between;gap:8px;align-items:baseline;padding:1px 0}
.row span:first-child{color:#667085}.row span:last-child{font-weight:500;text-align:right;white-space:nowrap}
.pill{display:inline-flex;align-items:center;gap:4px;border-radius:5px;padding:2px 8px;font-size:13px;line-height:19px;font-weight:500;white-space:nowrap}
.pg{background:#e0f1ec;color:#14805e}.po{background:#ffe9d9;color:#d95f00}.py{background:#f7ecd0;color:#a07600}.pn{background:#f7f9fc;border:1px solid #dce1e8;color:#141726;padding:1px 8px}
.pr{background:#fbe0e6;color:#d61a44}
.i{width:11px;height:11px;border:1.2px solid currentColor;border-radius:50%;display:inline-block;position:relative;opacity:.85}
.i:after{content:"";position:absolute;left:50%;top:4px;width:1.2px;height:3px;background:currentColor;transform:translateX(-50%)}
.i:before{content:"";position:absolute;left:50%;top:1.8px;width:1.3px;height:1.3px;background:currentColor;transform:translateX(-50%)}
.p{color:#667085;font-size:14px;line-height:20px;margin-top:8px}.p b{font-weight:500;color:#141726}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}.grid3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.trk{height:11px;border-radius:6px;background:#dce1e8;overflow:hidden;flex:1}.trk i{display:block;height:100%;border-radius:6px}
.bar{display:flex;align-items:center;gap:8px;font-size:12px;color:#667085;margin-top:6px}
.leg{display:flex;justify-content:center;gap:0 14px;font-size:12px;font-weight:500;margin-top:6px;flex-wrap:wrap}
.leg i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px}.leg .ln{height:3px;width:11px;vertical-align:3px;border-radius:2px}.leg .dt{border-radius:50%;width:8px;height:8px}
.btns{display:flex;gap:5px;margin:8px 0 4px}.btns span{background:#fff3eb;color:#e46500;border-radius:7px;padding:5px 9px;font-size:13px;font-weight:500;line-height:18px}.btns .on{background:#fe7100;color:#fff}
.btns.fitti{gap:3px}.btns.fitti span{padding:5px 5.4px;font-size:12px}
.sel{border:1px solid #dce1e8;border-radius:7px;padding:5px 12px;font-size:13px;display:inline-block;min-width:340px}.sel b{color:#e46500;font-weight:500}
.seg{display:inline-flex;border:1px solid #dce1e8;border-radius:6px;overflow:hidden;background:#fff;font-size:12.5px;font-weight:500}.seg span{padding:3px 10px;border-left:1px solid #dce1e8}.seg span:first-child{border:0}.seg .on{background:#e9f1ff;color:#0f69ff}
.ban{border-radius:8px;padding:12px 16px 12px 40px;position:relative;margin-bottom:12px}.ban svg{position:absolute;left:14px;top:16px}
.ban .t{font-size:16px;font-weight:500;line-height:22px}.ban .d{color:#667085;font-size:14px}.ban .d b{color:#4a5368;font-weight:600}
.strip{display:grid;background:#f9f9fa;border:1px solid #e9ebef;border-radius:12px}.strip>div{padding:14px 12px 14px 16px;border-left:1px solid #dce1e8}.strip>div:first-child{border:0}
hr{border:0;border-top:1px solid #dce1e8;margin:10px 0}
svg{display:block}svg text{font-family:Inter,sans-serif}
'''
I='<span class="i"></span>'
def pill(t,k='g',i=True): return f'<span class="pill p{k}">{t}{I if i else ""}</span>'
def kv(a,b,c=''): return f'<div class="row"><span>{a}</span><span class="{c}">{b}</span></div>'
def hbar(lab,frac,col,w=None,lw=62): return f'<div class="bar"><span style="width:{lw}px;white-space:nowrap">{lab}</span><div class="trk"><i style="width:{100*frac:.1f}%;background:{col}"></i></div></div>'
def nit(x,d=2,s=False):
    x=float(Decimal(repr(round(float(x),9))).quantize(Decimal(1).scaleb(-d),ROUND_HALF_UP))+0.0   # arrotonda come la pagina: 13,85 -> 13,9
    t=f'{abs(x):,.{d}f}'.replace(',','X').replace('.',',').replace('X','.'); return ('-' if x<0 else '+' if s else '')+t
class S:
    def __init__(s,w,h): s.w,s.h,s.o=w,h,[]
    def a(s,x): s.o.append(x); return s
    def line(s,x1,y1,x2,y2,c=GRID,w=1,d=None,cap=''): return s.a(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{d}"' if d else '')+(f' stroke-linecap="{cap}"' if cap else '')+'/>')
    def rect(s,x,y,w,h,c,r=0,st='',o=1): return s.a(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w,0):.1f}" height="{max(h,0):.1f}" rx="{r}" fill="{c}" fill-opacity="{o}" {st}/>')
    def col(s,x,y,w,h,c,r=3):   # barra con angoli alti arrotondati
        r=min(r,h); return s.a(f'<path d="M{x:.1f},{y+h:.1f} V{y+r:.1f} Q{x:.1f},{y:.1f} {x+r:.1f},{y:.1f} H{x+w-r:.1f} Q{x+w:.1f},{y:.1f} {x+w:.1f},{y+r:.1f} V{y+h:.1f} Z" fill="{c}"/>')
    def cold(s,x,y,w,h,c,r=3):  # angoli bassi arrotondati
        r=min(r,h); return s.a(f'<path d="M{x:.1f},{y:.1f} V{y+h-r:.1f} Q{x:.1f},{y+h:.1f} {x+r:.1f},{y+h:.1f} H{x+w-r:.1f} Q{x+w:.1f},{y+h:.1f} {x+w:.1f},{y+h-r:.1f} V{y:.1f} Z" fill="{c}"/>')
    def t(s,x,y,t,sz=12,c=INK,an='start',w=400,extra=''): return s.a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" fill="{c}" text-anchor="{an}" font-weight="{w}" {extra}>{t}</text>')
    def path(s,P,c,w=2,d=None,fill='none',o=1,close=False): return s.a('<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in P)+(' Z' if close else '')+f'" stroke="{c}" stroke-width="{w}" fill="{fill}" opacity="{o}" stroke-linejoin="round"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
    def dot(s,x,y,r=3,c=BLUE,st='#fff',sw=0): return s.a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="{st}" stroke-width="{sw}"/>')
    def house(s,x,y,c=INK,k=1): return s.a(f'<path d="M{x-4.6*k:.1f},{y+3.2*k:.1f} V{y-.2*k:.1f} L{x:.1f},{y-4.6*k:.1f} L{x+4.6*k:.1f},{y-.2*k:.1f} V{y+3.2*k:.1f} Z" fill="#fff" stroke="{c}" stroke-width="1.2" stroke-linejoin="round"/>')
    def tag(s,x,y,t,sz=11,c=INK,w=500,bg='#fff',bd=GRID,anchor='start',pad=5):
        W=len(t)*sz*.58+2*pad; X=x if anchor=='start' else x-W if anchor=='end' else x-W/2
        s.rect(X,y-sz/2-4.5,W,sz+8,bg,3,f'stroke="{bd}"' if bd else ''); return s.t(X+W/2,y+sz*.36,t,sz,c,'middle',w)
    def out(s): return f'<svg width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" xmlns="http://www.w3.org/2000/svg">'+''.join(s.o)+'</svg>'
TUP='<svg width="18" height="16" viewBox="0 0 18 16"><path d="M1 13 L6 7 L9.5 10 L16 3 M11.5 2.6 H16.4 V7.5" fill="none" stroke="#20a37a" stroke-width="1.8"/></svg>'
TDN='<svg width="18" height="16" viewBox="0 0 18 16"><path d="M1 3 L6 9 L9.5 6 L16 13 M11.5 13.4 H16.4 V8.5" fill="none" stroke="#e11d48" stroke-width="1.8"/></svg>'
BARS='<svg width="18" height="16" viewBox="0 0 18 16"><path d="M1 15V8h4v7zM7 15V2h4v13zM13 15V6h4v9z" fill="#0f69ff"/></svg>'
