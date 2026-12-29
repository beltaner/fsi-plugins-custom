#!/usr/bin/env python3
"""Inserisce la sezione FAST Graphs nel report Word e ne ottimizza l'impaginazione.

python3 inserisci.py REPORT.docx SEZIONE.md --figure CARTELLA --uscita NUOVO.docx [--prima "Metodologia"]

SEZIONE.md: «# titolo», «## titoletto», paragrafi separati da una riga vuota, [[FIG fg-chiave]], [[T titolo]] seguito dalla
tabella markdown e da [[N nota]]; {F:fg-chiave} e {T:chiave} (con [[T#chiave titolo]]) sono rimandi numerati.
CARTELLA e' quella scritta da crea.py (PNG e fg_indice.json).

Il programma copia lo stile di corpo, titoli, didascalie e note dal report, continua la numerazione di figure e tabelle,
aggiorna l'indice e sceglie ordine e larghezza delle figure perche' le pagine non finiscano con grandi vuoti: una figura
puo' scendere di tre paragrafi al massimo e misurare fra 5,5 pollici e l'intera giustezza. Alla fine misura il PDF vero.
"""
import argparse, copy, json, os, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as VA, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement as OE
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph
from PIL import Image, ImageFont

NUM = re.compile(r'^(?:circa |oltre il )?[\s$(+−\-]*[\d.,]+(%|x| mln| mld| pp)?\)?( e [\d.,]+%)?$')
VUOTI = ('', '–', 'n.d.', 'n.s.', '0', 'in linea')


def carattere(corpo, grassetto=False, corsivo=False, _c={}):
    k = (corpo, grassetto, corsivo)
    if k not in _c:
        n = {(0, 0): 'Regular', (1, 0): 'Bold', (0, 1): 'Italic', (1, 1): 'BoldItalic'}[(int(grassetto), int(corsivo))]; f = subprocess.run(['fc-match', '-f', '%{file}', f'Liberation Serif:style={n}'], capture_output=True, text=True).stdout; _c[k] = ImageFont.truetype(f, int(corpo * 20))
    return _c[k]


def righe(t, larg, corpo, **k):
    f = carattere(corpo, **k); n, x = 1, 0; sp = f.getlength(' ') / 20
    for p in t.split():
        w = f.getlength(p) / 20
        if x and x + sp + w > larg - .1: n += 1; x = w
        else: x += (sp if x else 0) + w
    return n


def spazio(p, nome):
    v = getattr(p.paragraph_format, nome); s = p.style
    while v is None and s is not None: v = getattr(s.paragraph_format, nome); s = s.base_style
    return v.pt if v is not None else 0


def corpo_di(p, d=11):
    for r in p.runs:
        if r.font.size: return r.font.size.pt
    s = p.style
    while s is not None:
        if s.font.size: return s.font.size.pt
        s = s.base_style
    return d


def modelli(doc, prima):
    P = doc.paragraphs; iF = next((i for i, p in enumerate(P) if p.style.name in ('Heading 1', 'Titolo 1') and p.text.strip().startswith(prima)), None)
    if iF is None: raise SystemExit(f'Non trovo un titolo di primo livello che comincia con «{prima}».')
    M = dict(h1=P[iF], h2=next((p for p in P if p.style.name in ('Heading 2', 'Titolo 2')), None)); corpo = [p for p in P if len(p.text) > 280 and not re.match(r'(Figura|Tabella) \d', p.text) and not p.style.name.startswith(('Head', 'Tit'))]; st = max({p.style.name for p in corpo}, key=lambda n: sum(p.style.name == n for p in corpo)); M['corpo'] = next(p for p in corpo if p.style.name == st and not (p.runs and p.runs[0].bold)); M['aperto'] = next((p for p in corpo if p.runs and p.runs[0].bold), M['corpo'])
    M['did'] = next(p for p in P if re.match(r'Figura \d+\.', p.text)); M['tt'] = next((p for p in P if re.match(r'Tabella \d+\.', p.text)), M['did']); M['fig'] = next(p for p in P if p._p.findall('.//' + qn('w:drawing'))); nota = None
    for t in doc.tables:
        n = t._tbl.getnext()
        if n is not None and n.tag == qn('w:p') and 'Fonte' in Paragraph(n, None).text: nota = Paragraph(n, M['did']._parent); break
    M['nota'] = nota or M['did']; M['pos'] = M['h1']._p; return M


class Scrivi:
    """Aggiunge blocchi prima di un elemento, clonando la formattazione dei modelli."""
    def __init__(s, doc, M, larg): s.doc, s.M, s.larg, s.pos = doc, M, larg, M['pos']; s.fatti = []
    def par(s, m, pezzi):
        q = s.M[m]._p; p = OE('w:p')
        if q.pPr is not None: p.append(copy.deepcopy(q.pPr)); [p.pPr.remove(x) for x in p.pPr.findall(qn('w:pageBreakBefore'))]
        rp = [r._r.rPr for r in s.M[m].runs]
        for t, i in pezzi:
            r = OE('w:r'); v = rp[min(i, len(rp) - 1)] if rp else None
            if v is not None: r.append(copy.deepcopy(v))
            e = OE('w:t'); e.set(qn('xml:space'), 'preserve'); e.text = t; r.append(e); p.append(r)
        s.pos.addprevious(p); s.fatti.append(p); return Paragraph(p, s.M[m]._parent)
    def corpo(s, t):
        m = re.match(r'\*\*(.+?)\*\*\s*(.*)$', t, re.S); return s.par('aperto', [(m[1] + ' ', 0), (m[2], 1)]) if m else s.par('corpo', [(t, 0)])
    def stacco(s): p = s.par('corpo', []); p.paragraph_format.line_spacing = Pt(6); p.paragraph_format.space_after = Pt(10); r = p.add_run(''); r.font.size = Pt(4)
    def figura(s, f, w, did, titolo):
        p = s.par('fig', []); p.paragraph_format.keep_with_next = True; pic = p.add_run().add_picture(f, width=Inches(w)); [pic._inline.set(k, '0') for k in ('distT', 'distB', 'distL', 'distR')]; pic._inline.docPr.set('descr', did); pic._inline.docPr.set('title', titolo); s.par('did', [(did, 0)])
    def tabella(s, H, R, w, fs, nota):
        d = s.doc; tb = d.add_table(rows=1 + len(R), cols=len(H)); tb.alignment = WD_TABLE_ALIGNMENT.CENTER; tb.autofit = False; pr = tb._tbl.tblPr; b = OE('w:tblBorders')
        for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'): x = OE('w:' + e); [x.set(qn('w:' + k), v) for k, v in (('val', 'single'), ('sz', '4'), ('space', '0'), ('color', 'BFC8D2'))]; b.append(x)
        m = OE('w:tblCellMar')
        for e, v in (('top', 30), ('left', 70), ('bottom', 30), ('right', 70)): x = OE('w:' + e); x.set(qn('w:w'), str(v)); x.set(qn('w:type'), 'dxa'); m.append(x)
        lay = pr.find(qn('w:tblLayout')); i = list(pr).index(lay) if lay is not None else len(pr); pr.insert(i, b); (lay if lay is not None else b).addnext(m)
        for g, x in zip(tb._tbl.tblGrid.findall(qn('w:gridCol')), w): g.set(qn('w:w'), str(int(x * 1440)))
        numc = [all(NUM.match(r[j].strip()) or r[j].strip() in VUOTI for r in R) for j in range(len(H))]; et = 2 * sum(bool(re.search(r'\d', r[0])) for r in R) < len(R); base = d.styles['Normal']
        for i, r in enumerate([H] + R):
            row = tb.rows[i]; tr = row._tr.get_or_add_trPr(); tr.append(OE('w:cantSplit'))
            if i == 0: tr.append(OE('w:tblHeader'))
            for j, v in enumerate(r):
                c = row.cells[j]; c.width = Inches(w[j]); c.vertical_alignment = VA.CENTER; p = c.paragraphs[0]; p.style = base; p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0); q = p.add_run(v.strip()); q.font.size = Pt(fs)
                if v.startswith('  '): p.paragraph_format.left_indent = Inches(.09)
                if i < len(R) and (len(R) <= 14 or i < 5 or i >= len(R) - 2) or (nota and i == len(R)): p.paragraph_format.keep_with_next = True
                tinta = '1F4E79' if i == 0 else 'F2F5F9' if i % 2 == 0 else None
                if tinta: sh = OE('w:shd'); [sh.set(qn('w:' + k), z) for k, z in (('val', 'clear'), ('color', 'auto'), ('fill', tinta))]; pc = c._tc.get_or_add_tcPr(); va = pc.find(qn('w:vAlign')); (va.addprevious(sh) if va is not None else pc.append(sh))
                p.alignment = AL.RIGHT if j and numc[j] else AL.LEFT
                if i == 0: q.font.bold = True; q.font.color.rgb = RGBColor(255, 255, 255)
                elif j == 0 and et and not v.startswith('  '): q.font.bold = True
        s.pos.addprevious(tb._tbl); s.fatti.append(tb._tbl)


def larghezze(H, R, tot):
    L = []
    for j in range(len(H)): mx = max([len(r[j]) for r in R] + [1]); w = max([len(x) for r in R + [H] for x in re.split(r'[\s/–-]', r[j])] + [3]); L.append(max(w * 1.12, min(mx, 46) ** .82 if mx > 14 else mx * .85, 4.2))
    return [tot * x / sum(L) for x in L]


def leggi_tab(b):
    R = [[c.rstrip() if i else c.rstrip() for i, c in enumerate(re.sub(r'^\||\|\s*$', '', l).split('|'))] for l in b.split('\n') if l.startswith('|')]; R = [r for r in R if not all(re.match(r'^\s*:?-+:?$', c) for c in r)]; k = max(map(len, R)); R = [[(c[1:] if c.startswith(' ') else c) for c in r] + [''] * (k - len(r)) for r in R]
    f = lambda c: re.sub(r'^−([\d.,]+(?:%|x)?)$', r'(\1)', c); return [[f(c) for c in r] for r in R]


def blocchi(md, idx, larg, M):
    """Elenco dei blocchi con le altezze in punti."""
    B = [b.strip('\n') for b in re.split(r'\n\s*\n', md.strip())]; X, i = [], 0; lp = larg * 72; cf = corpo_di(M['did']); cn = corpo_di(M['nota']); ct = corpo_di(M['tt']); cb = corpo_di(M['corpo']); LN = cb * 1.15
    while i < len(B):
        b = B[i]; i += 1; t = b.strip()
        if t.startswith('## ') or t.startswith('# '): X.append(dict(k='H1' if t.startswith('# ') else 'H', b=t)); continue
        m = re.match(r'\[\[FIG ([\w-]+)\]\]$', t)
        if m:
            if m[1] not in idx: raise SystemExit(f'Figura sconosciuta: {m[1]}')
            d = idx[m[1]]; w, h = Image.open(d['percorso']).size; X.append(dict(k='F', s=m[1], r=h / w, c=righe(f"Figura 00. {d['cap'] or d['title']}", lp, cf, corsivo=True), b=t)); continue
        m = re.match(r'\[\[T(?:#(\w+))? (.+?)\]\]$', t)
        if m:
            tab = leggi_tab(B[i]); i += 1; nota = None
            if i < len(B) and B[i].strip().startswith('[[N'): nota = re.match(r'\[\[N (.+)\]\]$', B[i].strip(), re.S)[1]; i += 1
            H, R = tab[0], tab[1:]; w = larghezze(H, R, larg); fs = 8.5 if len(H) >= 7 else 9 if len(H) >= 4 else 9.5; h = righe('Tabella 00. ' + m[2], lp, ct, grassetto=True) * ct * 1.15 + spazio(M['tt'], 'space_after')
            for q, r in enumerate(tab): h += max(righe(c, x * 72 - 7.5 - (6.5 if c.startswith('  ') else 0), fs, grassetto=q == 0 or z == 0) for z, (c, x) in enumerate(zip(r, w))) * fs * 1.15 + 3.5
            h += spazio(M['nota'], 'space_before') + righe(nota, lp, cn, corsivo=True) * cn * 1.15 if nota else 6; X.append(dict(k='T', key=m[1], tit=m[2], H=H, R=R, w=w, fs=fs, nota=nota, h=h, rows=len(R), b=t)); continue
        if t.startswith(('|', '[[')): raise SystemExit('Blocco fuori posto: ' + t[:80])
        for q in t.split('\n'): X.append(dict(k='P', b=q.strip(), n=righe(re.sub(r'\{[FT]:[\w-]+\}', '00', re.sub(r'\*\*', '', q)), lp, cb)))
    return X, LN


def disponi(X, LN, M, PH, Y0, larg, giu=3, eps=.5, agg=0.0):
    """Programmazione dinamica: in ogni sottosezione intercala figure e tabelle ai paragrafi e sceglie le larghezze."""
    ap, dp = spazio(M['corpo'], 'space_after'), corpo_di(M['did']) * 1.15; aF, aT = spazio(M['did'], 'space_after'), spazio(M['nota'], 'space_after'); bF, bT = spazio(M['fig'], 'space_before'), spazio(M['tt'], 'space_before'); sd = spazio(M['did'], 'space_before')
    hh = {k: (spazio(M[m], 'space_before'), corpo_di(M[m]) * 1.15, spazio(M[m], 'space_after')) for k, m in (('H1', 'h1'), ('H', 'h2'))}; fh = lambda x, w: w * 72 * x['r'] + sd + dp * x['c'] + agg
    def posa(y, pa, x, w):
        if x['k'] == 'P':
            n = x['n']; top = y + pa if y > 0 else 0
            if top + n * LN <= PH + eps: return top + n * LN, ap, 0
            fit = int((PH - top + eps) // LN); fit = min(fit, n - 2)
            return (n * LN, ap, PH - y) if fit < 2 else ((n - fit) * LN, ap, 0)
        h, b, a = (fh(x, w), bF, aF) if x['k'] == 'F' else (x['h'], bT, aT); top = y + max(pa, b) if y > 0 else 0
        if top + h <= PH + eps: return top + h, a, 0
        if x['k'] == 'T' and x['rows'] > 14:
            r = h / (x['rows'] + 2); fit = int((PH - top) // r)
            if fit >= 5: return h - fit * r + r, a, 0
        return h, a, PH - y
    def testa(y, pa, k, serve):
        b, l, a = hh[k]; top = y + max(pa, b) if y > 0 else 0; return (l, a, PH - y) if top + l + a + serve > PH + eps else (top + l, a, 0)
    pena = lambda g: max(0, g / PH - .06) ** 1.25 * 3; WS = [larg - d for d in (0, .17, .32, .47, .62, .77)]; sez, cur = [], []
    for x in X:
        if x['k'] == 'H' and any(z['k'] != 'H1' for z in cur): sez.append(cur); cur = []
        cur.append(x)
    sez.append(cur); st = {(round(Y0, 1), 0): (0, [])}
    for s in sez:
        hd = [x for x in s if x['k'] in ('H', 'H1')]; P = [x for x in s if x['k'] == 'P']; I, n = [], 0
        for x in s:
            if x['k'] == 'P': n += 1
            elif x['k'] in 'FT': I.append((x, n))
        lay = {(0, 0, y, pa, True): (c, q + [(h, larg) for h in hd]) for (y, pa), (c, q) in st.items()}
        for _ in range(len(P) + len(I)):
            nl = {}
            for (i, j, y, pa, hp), (c, q) in lay.items():
                op = []
                if i < len(P) and (j >= len(I) or i - I[j][1] < giu): op.append((P[i], larg, i + 1, j, 0))
                if j < len(I) and I[j][1] <= i: op += [(I[j][0], w, i, j + 1, .03 * (i - I[j][1]) + (larg - w) * .05) for w in (WS if I[j][0]['k'] == 'F' else (larg,))]
                for x, w, a, b, pc in op:
                    yy, pp, cc = y, pa, c + pc
                    if hp:
                        sr = min(2, x['n']) * LN if x['k'] == 'P' else fh(x, w) + bF if x['k'] == 'F' else x['h'] if x['rows'] <= 14 else 80
                        for h in hd: yy, pp, g = testa(yy, pp, h['k'], sr); cc += pena(g)
                    yy, pp, g = posa(yy, pp, x, w); cc += pena(g); key = (a, b, round(yy), pp, False)
                    if key not in nl or nl[key][0] > cc: nl[key] = (cc, q + [(x, w)])
            lay = dict(sorted(nl.items(), key=lambda z: z[1][0])[:3000])
        st = {}
        for (i, j, y, pa, hp), v in lay.items():
            if (y, pa) not in st or st[(y, pa)][0] > v[0]: st[(y, pa)] = v
    return min(st.values(), key=lambda v: v[0])[1]


def pdf(f, dove):
    subprocess.run(['soffice', f'-env:UserInstallation=file://{dove}/profilo', '--headless', '--convert-to', 'pdf', '--outdir', dove, f], capture_output=True, timeout=600); return os.path.join(dove, os.path.splitext(os.path.basename(f))[0] + '.pdf')


def trova(p, testo):
    """(pagina, y) della riga che comincia con testo, cercata dal fondo."""
    x = subprocess.run(['pdftotext', '-bbox-layout', p, '-'], capture_output=True, text=True).stdout.split('<page ')[1:]; import html
    for n in range(len(x), 0, -1):
        for m in re.finditer(r'<line xMin="[\d.]+" yMin="([\d.]+)"[^>]*>(.*?)</line>', x[n - 1], re.S):
            t = ' '.join(html.unescape(w) for w in re.findall(r'>([^<]+)</word>', m[2]))
            if t and testo.startswith(t[:40]) and len(t) > 6: return n, float(m[1])
    return None


def vuoti(p, sopra, sotto, da=1, a=9999, soglia=.13):
    """Quota di pagina vuota in fondo, solo dove supera la soglia."""
    import numpy as np
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['pdftoppm', '-jpeg', '-r', '50', '-f', str(da), '-l', str(a), p, d + '/p']); out = {}
        for f in sorted(os.listdir(d)):
            z = np.array(Image.open(os.path.join(d, f)).convert('L')); h = z.shape[0]; lo, hi = int(h * (sopra - .01)), int(h * (1 - sotto + .005)); r = np.where((z[lo:hi] < 200).any(axis=1))[0]; g = (hi - lo - (r[-1] if len(r) else 0)) / (hi - lo)
            if g > soglia: out[int(re.search(r'(\d+)\.jpg', f)[1])] = round(float(g), 2)
    return out


def indice(doc, titolo, prima, M, segn):
    """Aggiunge la voce nell'indice clonando quella che precede; i numeri di pagina si aggiornano dopo."""
    H1 = [p.text.strip() for p in doc.paragraphs if p.style.name in ('Heading 1', 'Titolo 1')]; V = {}
    for p in doc.paragraphs:
        t = ''.join(x.text or '' for x in p._p.iter(qn('w:t'))).strip(); h = re.sub(r'[\s.…]*\d*$', '', t)
        if p.style.name not in ('Heading 1', 'Titolo 1'):
            for z in H1:
                if h == z and re.search(r'\d$', t): V[z] = p._p
        elif V: break
    vp = V.get(M['h1'].text.strip()); prec = vp.getprevious() if vp is not None else None
    if prec is None: return None
    n = copy.deepcopy(prec); W = list(n.iter(qn('w:t'))); W[0].text = titolo; [setattr(x, 'text', '') for x in W[1:-1]]
    for h in n.iter(qn('w:hyperlink')): h.set(qn('w:anchor'), segn)
    prec.addnext(n); V[titolo] = n; return V


def main():
    a = argparse.ArgumentParser(); a.add_argument('report'); a.add_argument('sezione'); a.add_argument('--figure', required=True); a.add_argument('--uscita', required=True); a.add_argument('--prima', default='Metodologia'); a.add_argument('--fisso', action='store_true', help="non riordina e non ridimensiona"); a = a.parse_args()
    md = open(a.sezione, encoding='utf-8').read(); idx = {d['slug']: d for d in json.load(open(os.path.join(a.figure, 'fg_indice.json')))}; [d.update(percorso=os.path.join(a.figure, d['file'])) for d in idx.values()]
    if 'DA COMPLETARE' in md: raise SystemExit(f"Restano {md.count('DA COMPLETARE')} caselle DA COMPLETARE nella sezione.")
    if 'SCRIVERE' in md: raise SystemExit(f"Restano {md.count('SCRIVERE')} paragrafi da scrivere.")
    usate = re.findall(r'\[\[FIG ([\w-]+)\]\]', md); m_ = [s for s in idx if s not in usate]
    if m_: raise SystemExit('Figure disegnate ma assenti dalla sezione: ' + ', '.join(m_))
    s_ = [s for s in usate if not idx[s]['cap']]
    if s_: raise SystemExit('Didascalie mancanti: ' + ', '.join(s_))
    tmp = tempfile.mkdtemp(); titolo = re.search(r'^# (.+)$', md, re.M)[1].strip()
    def apri(): d = Document(a.report); return d, modelli(d, a.prima)
    doc, M = apri(); sec = doc.sections[-1]; larg = (sec.page_width - sec.left_margin - sec.right_margin) / 914400; PH = (sec.page_height - sec.top_margin - sec.bottom_margin) / 12700; sopra = sec.top_margin.pt
    # posizione di partenza: si misura inserendo solo il titolo e tre righe
    S = Scrivi(doc, M, larg); S.par('h1', [(titolo, 0)]); S.corpo('Prova ' * 40); S.corpo('Prova ' * 200); p0 = os.path.join(tmp, 'prova.docx'); doc.save(p0); pag, y = trova(pdf(p0, tmp), titolo); doc, M = apri(); b1 = spazio(M['h1'], 'space_before'); Y0 = max(0, y - sopra - 1.5 - b1); Y0 = 0 if y - sopra < 6 else Y0
    X, LN = blocchi(md, idx, larg, M); migliore = None
    # la simulazione e' accurata al punto, ma un paragrafo al limite puo' cadere da una parte o dall'altra: si provano piu' tolleranze e si misura il PDF
    for n, (eps, agg) in enumerate([(0, 0)] if a.fisso else [(.5, 0), (0, .4), (-.6, .4), (-1.5, .8), (1, 0), (-4, 1)]):
        doc, M = apri(); seq = [(x, larg) for x in X] if a.fisso else disponi(X, LN, M, PH, Y0, larg, 3, eps, agg); f, ris = componi(doc, M, seq, idx, titolo, a, larg, tmp, f'prova{n}'); ini, fine, v = ris[0], ris[1], vuoti(f, sopra / (PH + sopra * 2), sec.bottom_margin.pt / (PH + sopra * 2), ris[0], ris[1] - 1); costo = sum((g - .06) ** 1.5 for g in v.values()) + .02 * (fine - ini)
        if migliore is None or costo < migliore[0] - 1e-6: migliore = (costo, f, ris, v, seq)
        if not v: break
    _, f, (ini, fine, NF, NT, nt, (doc, ok)), v, seq = migliore; chiudi(doc, ok, f); subprocess.run(['cp', f[:-4] + '.docx', a.uscita]); subprocess.run(['cp', f, os.path.splitext(a.uscita)[0] + '.pdf'])
    if not ok: print("ATTENZIONE, non ho trovato un indice con numeri di pagina scritti: aggiornalo a mano")
    print(f"Sezione alle pagine {ini}-{fine}; figure {min(NF.values())}-{max(NF.values())}, tabelle {min(NT.values(), default=0)}-{nt - 1}. Fondo pagina vuoto oltre il 13%: {v or 'nessuna pagina'}.")
    st = {x['s']: round(w, 2) for x, w in seq if x['k'] == 'F' and w < larg - .01}; print('Figure ristrette:', st or 'nessuna')


def componi(doc, M, seq, idx, titolo, a, larg, tmp, nome):
    """Scrive la sezione nel documento, aggiorna numerazione e indice, produce il PDF."""
    PF = [int(re.match(r'Figura (\d+)', p.text)[1]) for p in doc.paragraphs if re.match(r'Figura \d+\.', p.text)]; dopo = False; TB, dietro = [], []
    for p in doc.paragraphs:
        dopo = dopo or p._p is M['pos']; q = re.match(r'Tabella (\d+)\.', p.text)
        if q: (dietro if dopo else TB).append((int(q[1]), p))
    nf, nt = max(PF) + 1, max([n for n, _ in TB] + [0]) + 1; NF, NT = {}, {}
    for x, _ in seq:
        if x['k'] == 'F': NF[x['s']] = nf; nf += 1
        if x['k'] == 'T': NT[x['key'] or x['tit']] = nt; nt += 1
    rif = lambda t: re.sub(r'\{T:(\w+)\}', lambda m: str(NT[m[1]]), re.sub(r'\{F:([\w-]+)\}', lambda m: str(NF[m[1]]), t))
    for n, p in dietro:   # tabelle dopo la sezione: numerazione spostata
        for r in p.runs:
            if f'Tabella {n}' in r.text: r.text = r.text.replace(f'Tabella {n}', f'Tabella {n + len(NT)}', 1); break
    segn = '_TocFastGraphs'; S = Scrivi(doc, M, larg)
    for x, w in seq:
        if x['k'] == 'H1':
            p = S.par('h1', [(rif(x['b'][2:]), 0)]); i = OE('w:bookmarkStart'); i.set(qn('w:id'), '99018'); i.set(qn('w:name'), segn); e = OE('w:bookmarkEnd'); e.set(qn('w:id'), '99018'); (p._p.pPr.addnext(i) if p._p.pPr is not None else p._p.insert(0, i)); p._p.append(e)
        elif x['k'] == 'H': S.par('h2', [(rif(x['b'][3:]), 0)])
        elif x['k'] == 'P': S.corpo(rif(x['b']))
        elif x['k'] == 'F': d = idx[x['s']]; S.figura(d['percorso'], w, f"Figura {NF[x['s']]}. {rif(d['cap'])}", d['title'])
        else: S.par('tt', [(f"Tabella {NT[x['key'] or x['tit']]}. {x['tit']}", 0)]); S.tabella([rif(c) for c in x['H']], x['R'], x['w'], x['fs'], bool(x['nota'])); S.par('nota', [(rif(x['nota']), 0)]) if x['nota'] else S.stacco()
    V = indice(doc, titolo, a.prima, M, segn); out = os.path.join(tmp, nome + '.docx'); doc.save(out); f = pdf(out, tmp); return f, (trova(f, titolo)[0], trova(f, M['h1'].text.strip())[0], NF, NT, nt, (doc, V))


def chiudi(doc, V, f):
    """Scrive nell'indice i numeri di pagina letti nel PDF."""
    if V:
        t = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True).stdout.split('\f')
        for h, p in V.items():
            n = next((i for i, z in enumerate(t[1:], 2) if any(l.strip() == h for l in z.split('\n'))), None); W = list(p.iter(qn('w:t')))
            if n: W[-1].text = str(n)
        doc.save(f[:-4] + '.docx'); pdf(f[:-4] + '.docx', os.path.dirname(f))


if __name__ == '__main__': main()
