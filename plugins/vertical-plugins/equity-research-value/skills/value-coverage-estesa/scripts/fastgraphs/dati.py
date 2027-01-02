"""Legge i blocchi grezzi raccolti nella pagina FAST Graphs, ne verifica i codici di controllo e li trasforma in dati.

Uso: from dati import carica; D = carica('cartella/grezzi')
Ogni riga di un blocco e' «codice testo»: il codice (4 caratteri) segnala gli errori di trascrizione, riga per riga.
Una riga che comincia con + continua quella precedente.
"""
import datetime as dt, glob, os, re

A36 = '0123456789abcdefghijklmnopqrstuvwxyz'


def codice(l):
    a, b = 1, 0
    u = l.encode('utf-16-le')
    for i in range(0, len(u), 2):
        a = (a + u[i] + 256 * u[i + 1]) % 65521
        b = (b + a) % 65521
    n, s = (b * 65536 + a) % 1679616, ''
    for _ in range(4):
        s = A36[n % 36] + s
        n //= 36
    return s


def leggi(cartella):
    """Restituisce {blocco: testo} e l'elenco degli errori di trascrizione."""
    B, err = {}, []
    for f in sorted(glob.glob(os.path.join(cartella, '*.txt'))):
        nome = None
        for k, r in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
            m = re.match(r'<<<FG (\w+) (\d+)', r)
            if m:
                nome, attese = m.group(1), int(m.group(2)); B[nome] = []; lette = 0; continue
            if r.startswith('FG>>>'):
                if nome and lette != attese: err.append(f'{os.path.basename(f)}: blocco {nome}, {lette} righe invece di {attese}')
                nome = None; continue
            if nome is None or not r: continue
            c, _, l = r.partition(' ')
            if codice(l) != c and codice(l + ' ') == c: l += ' '
            if codice(l) != c: err.append(f'{os.path.basename(f)} riga {k}, blocco {nome}: codice {c} atteso, {codice(l)} calcolato: «{l[:60]}…»')
            lette += 1
            if l.startswith('+') and B[nome]: B[nome][-1] += l[1:]
            else: B[nome].append(l)
    return B, err


MULT = {'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12}


def num(s):
    """'−$1.35B' -> -1350000000.0; None se non c'e' un numero."""
    s = (s or '').replace('−', '-').replace(',', '')
    m = re.search(r'([+-]?)[^\d+-]{0,4}?([+-]?)(\d+(?:\.\d+)?)\s*([KMBT](?![a-z]))?', s)
    if not m: return None
    v = float(m.group(3)) * MULT.get(m.group(4), 1)
    return -v if '-' in (m.group(1), m.group(2)) else v


def cumula(t):
    o, p = [], 0
    for x in (t or '').replace(' ', '').split(','):
        if x: p += int(x); o.append(p / 10)
    return o


class Sez(list):
    """Lista di voci di una sezione della pagina, con ricerca per etichetta."""
    def dopo(s, et, k=1, d=None):
        for i, x in enumerate(s):
            if x == et or (hasattr(et, 'search') and et.search(x)): return s[i + k] if i + k < len(s) else d
        return d

    def trova(s, rx, d=None):
        for x in s:
            m = re.search(rx, x)
            if m: return m
        return d

    def tra(s, a, b=None, da=0):
        i = next((i for i, x in enumerate(s) if i >= da and (x == a or (hasattr(a, 'search') and a.search(x)))), None)
        if i is None: return Sez()
        j = next((j for j, x in enumerate(s) if j > i and b is not None and (x in b if isinstance(b, (list, tuple, set)) else x == b)), len(s))
        return Sez(s[i:j])


def retta(X, Y, W=None):
    W = W or [1] * len(X); w = sum(W); mx = sum(a * b for a, b in zip(X, W)) / w; my = sum(a * b for a, b in zip(Y, W)) / w
    k = sum(c * (a - mx) * (b - my) for a, b, c in zip(X, Y, W)) / sum(c * (a - mx) ** 2 for a, c in zip(X, W))
    return my - k * mx, k


def ascisse(x0, x1, x2, passo, n):
    """Posizioni degli n punti del prezzo. x1 e' arrotondato a due decimali: moltiplicato per centinaia di punti porterebbe la linea oltre
    la data di oggi, quindi serve solo a contare i punti originali (uno ogni `passo`), e il passo esatto viene dai due estremi."""
    u = min(range(passo * (n - 2) + 1, passo * (n - 1) + 1), key=lambda q: abs(q - (x2 - x0) * passo / (x1 - x0)))
    return [x0 + (x2 - x0) * passo / u * i for i in range(n - 1)] + [x2]


MESI = dict(zip('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), range(1, 13)))


def carica(cartella):
    B, err = leggi(cartella)
    if err: raise SystemExit('Trascrizione da correggere, rileggi queste righe dalla pagina:\n- ' + '\n- '.join(err))
    manca = [b for b in ('testo1', 'testo2', 'storico', 'anno', 'previsioni', 'trimestre', 'bilanci', 'sommario') if b not in B]
    if manca: raise SystemExit('Mancano i blocchi: ' + ', '.join(manca))
    R = lambda b: {l.split(' ', 1)[0]: (l.split(' ', 1)[1] if ' ' in l else '') for l in B[b]}
    T = Sez(x.strip() for x in (B['testo1'][0] + '|' + B['testo2'][0]).split('|') if x.strip())
    D, avv = {}, []
    # ---- testata
    i = next(i for i, x in enumerate(T) if re.search(r'\(\S+:\w+\)$', x)); m = re.match(r'(.*) \((\S+:\w+)\)$', T[i])
    D['nome'], D['sigla'] = m.groups(); D['ticker'] = D['sigla'].split(':')[0]; D['classe'] = T[1:i]; D['valuta'] = T[i + 1]
    D['prezzo'], D['var_giorno'] = num(T[i + 2]), T[i + 3]; g, me, a = re.search(r'At close: (\d+) (\w+) (\d+)', '|'.join(T)).groups()
    D['data'] = dt.date(int(a), MESI[me[:3]], int(g)); D['fg'] = int(T.dopo('FG Score')); D['pe'] = num(T.dopo('P/E')); D['div_pct'] = num(T.dopo('Dividend Yield')); D['cap'] = T.dopo('Market Cap')
    D['metrica'] = T.dopo('Price Correlated with:'); D['sig'] = T.dopo('FY Date'); D['mult'] = 'P/E' if D['sig'] == 'EPS' else 'P/' + D['sig']
    # ---- trenta secondi
    q = T.tra('Is the business growing?', 'How has it been valued historically?')
    D['q30'] = [(q.dopo(k), q.dopo(k, 2), q.dopo(k, 3)) for k in ('Is the business growing?', 'Are profits growing?', 'Is the business financially sound?', 'What are you paying?')]
    # ---- storico
    S = R('sommario'); st = B['storico']; W = []
    for l in st:
        if '~' in l:
            z = l.split('~'); W.append(dict(k=z[0], fv=num(z[1]), g=num(z[2]), p=num(z[3]), n=num(z[4]), v=z[5], eps=None if z[6] == 'ns' else num(z[6]), sps=None if z[7] == 'ns' else num(z[7])))
    H = R('storico'); X, O, Bl, Dv = (cumula(H.get(k)) for k in 'XOBD'); P = cumula(H['P']); px0, px1, px2, passo = (float(x) for x in H['PX'].split())
    righe = re.findall(r'(\d\d)/(\d\d)\|(-?[\d.,]+)(E?)\|([^|]*)\|([^|]*)', S['EP'] + '|'); mese = int(righe[0][0]); D['mese'] = mese
    eps = {2000 + int(y): num(v) for _, y, v, *_ in righe}; D['eps_tab'] = {2000 + int(y): (v + e, c, d) for _, y, v, e, c, d in righe}; D['prima_stima'] = min([2000 + int(y) for _, y, v, e, *_ in righe if e] or [9999])
    s1 = T.tra('How has it been valued historically?', 'Sales per share'); rr = re.findall(r'(\d\d)/(\d\d)\|(-?[\d.,]+)(E?)\|([^|]*)\|([^|]*)', '|'.join(s1))
    D['oggi_tab'] = (f'{rr[-1][0]}/{rr[-1][1]}', rr[-1][2] + rr[-1][3], rr[-1][4], rr[-1][5]); D['eps_oggi'] = num(rr[-1][2]); D['tab_max'] = [2000 + int(r[1]) for r in rr[:-1]]
    sps = re.findall(r'FY(\d{4}) \$?(-?[\d.,]+)(?: ([+-]?[\d.,]+%))?', R('anno')['SPS']); D['sps'] = [(int(a), num(b), c) for a, b, c in sps]
    y0 = min(D['tab_max']) - 1; n = len(X) - 1; pas = (X[n - 1] - X[0]) / (n - 1); ANNI = [y0 + i for i in range(n)]; D['anni'] = ANNI; D['u_oggi'] = ANNI[-1] + (X[n] - X[n - 1]) / pas
    fv0 = W[0]['fv']; pt = [(k, o) for k, o in zip(ANNI, O) if k in eps]; A, K = [max(eps[k], 0) * fv0 for k, _ in pt], [o for _, o in pt]
    A += [D['eps_oggi'] * fv0, D['prezzo']]; K += [O[-1], P[-1]]; b, k_ = retta(A, K, [1] * (len(A) - 1) + [3]); usd = lambda y: (y - b) / k_
    for a_, y_ in zip(A, K):
        if a_ > .25 * max(A) and abs(usd(y_) / a_ - 1) > .04: avv.append(f'scala del grafico storico: letto {usd(y_):.1f}, atteso {a_:.1f}')
    if y0 not in eps: eps[y0] = round(max(usd(O[0]), 0) / fv0, 2) if usd(O[0]) > .004 * max(A) else 0.0; D['eps_ricavato'] = y0
    D['eps'] = eps; D['fin'] = W; NP = len(P); xs = ascisse(px0, px1, px2, int(passo), NP)
    U = ANNI + [D['u_oggi']]
    def u(x):
        i = max(0, min(len(X) - 2, next((i for i in range(len(X) - 1) if x <= X[i + 1]), len(X) - 2))); return U[i] + (x - X[i]) * (U[i + 1] - U[i]) / (X[i + 1] - X[i])
    D['pu'] = [u(x) for x in xs]; D['pv'] = [max(usd(y), 0) for y in P]; D['pv'][-1] = D['prezzo']; D['divline'] = [(uu, max(usd(y), 0)) for uu, y in zip(U, Dv)] if Dv else []
    # ---- ricavi per azione, norma, persistenza
    z = T.tra('Sales per share', 'How it’s normally valued') or T.tra(re.compile(r'per share$'), 'How it’s normally valued')
    D['spsk'] = dict(cresc=z[1], giud=z[2], da_a=z.dopo('Per share'), anni=z.dopo('Years sales grew'), best=(z.trova(r'Best year \((\w+)\)')[1], z.dopo(re.compile('^Best year'))), worst=(z.trova(r'Worst year \((\w+)\)')[1], z.dopo(re.compile('^Worst year'))), fr=z.dopo(re.compile('^Worst year'), 2))
    z = T.tra('How it’s normally valued', ['How dependable are the dividends?', 'How has the share price moved this year?'])
    i = next(i for i, x in enumerate(z) if x.startswith('The business last')); j = next(i for i, x in enumerate(z) if 'persistence' in x)
    D['norma'] = dict(oggi=z[1], giud=z[2], et=z[3], n=z[4], fr=z[5]); y = Sez(z[i:j]); D['attiv'] = dict(et=y[0], eps=y[1], giud=y[2], sps=y.dopo(re.compile('growth$')), fr=max(y, key=len)); y = Sez(z[j:]); D['pers'] = dict(p=y[1], giud=y[2], kv=[(y[a], y[a + 1]) for a in range(3, len(y) - 1, 2)], fr=y[-1])
    # ---- dividendi
    z = T.tra('How dependable are the dividends?', 'How has the share price moved this year?'); D['div'] = None
    if z:
        v = re.findall(r'FY(\d{4}) \$?([\d.,]+)', R('anno').get('DIV', '')); s_ = z.tra('Dividend safety and dates', 'Dividends at similar companies'); f = z.tra('Dividend trends', 'Dividend safety and dates')
        dd = s_.tra('Dividend dates'); sim = re.findall(r'\|([^|;]+)\|(\S+:\w+)\|;([^;|]*);([^|]*)', '|' + '|'.join(z.tra('Dividends at similar companies')))
        kv = [(f[a], f[a + 1]) for a in range(2, 8, 2)]
        D['div'] = dict(serie=[(int(a), num(b)) for a, b in v], giud=f[1], kv=kv, fr=f[-1], sic=(s_[1], s_[2], s_[3], s_[4]), date=[(a, b) for a, b in zip(dd[1::2], dd[2::2]) if a.startswith('$')], fr2=dd[-1], simili=sim)
    # ---- cinquantadue settimane
    z = T.tra('How has the share price moved this year?', 'How strong has its performance been?'); N = R('anno'); c = cumula(N['C']); dl = lambda k: [a + int(v) / 10 for a, v in zip(c, N[k].split(','))]; lo, hi = dl('L'), dl('HH')
    mx, mn = num(z.trova(r'^52-week high (.*)')[1]), num(z.trova(r'^52-week low (.*)')[1]); k_ = (mx - mn) / (max(lo) - min(hi)); f = lambda y: mx - (y - min(hi)) * k_
    if abs(f(c[-1]) / D['prezzo'] - 1) > .012: avv.append(f"scala delle 52 settimane: ultima chiusura letta {f(c[-1]):.2f}, pagina {D['prezzo']}")
    gg, d_ = [], D['data']
    while len(gg) < len(c):
        if d_.weekday() < 5: gg.append(d_)
        d_ -= dt.timedelta(1)
    C = [f(y) for y in c]; C[-1] = D['prezzo']
    D['anno'] = dict(giorni=gg[::-1], C=C, L=[min(a, f(y)) for a, y in zip(C, lo)], H=[max(a, f(y)) for a, y in zip(C, hi)], V=[float(v) for v in N['V'].split()], max=mx, min=mn, tit=z[2], fr=z[3], var=z.trova(r'^Day change (.*)')[1], pos=z.trova(r'^Today .*')[0], tab=[x.split(';') for x in z if x.count(';') == 2])
    # ---- rendimenti
    D['rend'] = {}
    for p in ('1Y', '3Y', '5Y'):
        if 'R' + p in N:
            fr, *r = N['R' + p].split('|'); k = Sez(x for x in N['K' + p].split('|') if x); D['rend'][p] = dict(fr=fr, soc=[tuple(x.split(';')) for x in r if x], prezzo=k[1], eps=k[3], fr2=k[4])
    D['pe5'] = [(a, num(b), num(c_)) for a, b, c_ in re.findall(r'(FY\d{4}|Today) ([\d.,]+)× ([\d.,]+)×', N.get('PE', ''))]; z = T.tra('What do investors pay for its earnings?', 'What do the forecasts point to?'); D['pe5_fr'] = z[-1]
    # ---- cumulato
    ry, rl = S['GY'].split('|'); D['cum'] = dict(gy=list(zip([float(x) for x in ry.split()], rl.split())), gx=[(a, float(b)) for a, b in (x.split('=') for x in S['GX'].split())], pb=[float(x) for x in S['PB'].split()], serie=[])
    for l in B['sommario']:
        if l.startswith('SR '):
            t, col, a, b = l[3:].split('|'); a, b = [x * 10 for x in cumula(a)], cumula(b); D['cum']['serie'].append(dict(tipo=t, chi='s' if 'primary' in col else 'i', x=[v for v in a], y=b))
    for et, z in zip([x for x in S['LB'].split('|')], sorted(D['cum']['serie'], key=lambda z: z['y'][-1])): z['et'] = et
    for z in D['cum']['serie']:
        if ('Price' in z.get('et', '')) != (z['tipo'] == 'prezzo'): avv.append('etichette del cumulato non abbinate alle linee: ' + str(z.get('et')))
    ar = S['AR'].split('|', 1)[1].strip('|;').split(';'); D['annui'] = dict(oriz=ar[1:7], righe={ar[i]: ar[i + 1:i + 7] for i in range(7, len(ar) - 5, 7)})
    ks = S['KEY'].split('|'); D['chiave'] = dict(cresc=ks[1], fv=ks[3], n=ks[5], kv=dict(zip([x.rstrip(':') for x in ks[7::2]], ks[8::2])))
    # ---- previsioni
    z = T.tra('What do the forecasts point to?', 'Common questions about the estimates'); L = [l[2:].split('|') for l in B['previsioni'] if l.startswith('S ')]
    sc = []
    for a, b, c in L:
        m = re.match(r'(.*?) P/\w+: ([\d.,]+)× → ([\d.,]+)× ([+−-][\d.,]+%) a year', a); v = [x for x in b.split('~')]; sc.append(dict(nome=m[1], da=m[2], a=m[3], r=m[4], v=v, x=[num(q_) or 0 for q_ in v], fr=c))
    fq = S['FC'].split('|'); fk = dict(zip([x.rstrip(':') for x in fq[3::2]], fq[4::2]))
    i = z.index('FY Date') if 'FY Date' in z else 0; tb = re.findall(r'(\d\d/\d\d)\|(-?[\d.,]+E?)\|([^|]*)\|([^|]*)\|([^|]*)', '|'.join(z[i:]))
    D['prev'] = dict(tit=z[2], fr=z[3], kv=[(z[a], z[a + 1], z[a + 2]) for a in range(4, 19, 3)], sc=sc, tab=tb, fv=num(fk['Fair Value Ratio']), n=num(fk['Normal P/E Ratio'] if 'Normal P/E Ratio' in fk else next(v for k, v in fk.items() if k.startswith('Normal'))), et=z.trova(r'^Fair Value Ratio \D{0,4}[\d.,]+ · ')[0] if z.trova(r'^Fair Value Ratio \D{0,4}[\d.,]+ · ') else '', cresc=z.dopo('EPS growth'), da_a=z.trova(r'^Price and earnings, FY(\d{4}) to FY(\d{4})').groups(), quando=re.search(r'by (\w+ \d{4})', z[3])[1], fvusd=num(fk['Fair value']))
    m = re.findall(r'(Beat|Hit|Miss)\|([\d.]+)%', S['FC']); D['centro'] = ([num(v) for _, v in m[:3]], [num(v) for _, v in m[3:6]]); D['centro_m'] = re.findall(r'With (\d+)% margin', S['FC'])
    # ---- domande sulle stime
    z = T.tra('Common questions about the estimates', 'How did the latest results land?'); D['dom'] = []
    H4 = ['How accurate have past estimates been?', 'Are estimates going up or down?', next((x for x in z if x.startswith('Is the growth backed by')), ''), 'How much do analysts disagree?']
    for a, b in zip(H4, H4[1:] + [None]):
        y = z.tra(a, b); k = max(range(len(y)), key=lambda i: len(y[i])); D['dom'].append(dict(big=y[1], giud=y[2], kv=[(y[i], y[i + 1]) for i in range(3, k - 1, 2)], fr=y[k], dopo=y[k + 1:]))
    rv = [float(x) for x in re.findall(r'-?[\d.]+', R('previsioni').get('REV', ''))]; D['rev'] = list(zip(rv[::2], rv[1::2]))
    # ---- ultimo trimestre
    z = T.tra('How did the latest results land?', 'The key numbers that matter'); q = R('trimestre'); h = [float(x) for x in q['Q'].split()]; D['trim'] = dict(q=z[2], tit=z[3], fr=z[4], carte=[])
    for a, b in ((z[5], z.index(z[5], 5)), ('Adjusted EPS', None), ('Profit margin, last 12 months', None)):
        i = b if b is not None else next(i for i, x in enumerate(z) if x == a or (a == 'Adjusted EPS' and re.match(r'(Adjusted )?(EPS|FFO|AFFO)$', x) and i > 9)); D['trim']['carte'].append(dict(nome=z[i], big=z[i + 1], kv=[(z[i + 2], z[i + 3]), (z[i + 4], z[i + 5])], br=z[i + 6], da=z[i + 7], a=z[i + 8]))
    tr = {}
    for k, v in q.items():
        if k.startswith('TR'):
            r = [x.split(';') for x in v.split('|') if re.match(r'\d\d/\d\d;', x)]; j = Sez(x for x in v.split('|') if x and ';' not in x); tr[k[2:]] = dict(r=[dict(p=x[0], est=num(x[1]), act=num(x[2]) if len(x) > 4 else None, n=int(x[3] if len(x) > 4 else x[2]), s=x[4] if len(x) > 4 else None, e=x[5] if len(x) > 5 else None) for x in r], big=j.trova(r'^(\d+ of \d+) ')[1], media=j.dopo(re.compile('^Average')), miss=j.dopo('Last miss'), da=j.dopo('Last miss', 2), a=j[-1])
    D['tr'] = tr; z = z.tra('Annual EPS estimates') or z.tra(re.compile('^Annual .* estimates')); D['stime_anno'] = [(z[i], z[i + 1], z[i + 2]) for i in range(3, len(z) - 2, 3)]
    # ---- numeri chiave
    z = T.tra('The key numbers that matter', re.compile('^How .* compares')); gr = ['Price and size', 'Valuation', 'Growth', 'Profitability', 'Financial strength', 'Dividends']; D['num'] = {}
    j = next(i for i, x in enumerate(z) if re.match('^How .* compares', x)); z = Sez(z[:j]); pos = [(z.index(g_, 2), g_) for g_ in gr if g_ in z[2:]]
    for (i, g_), (e, _) in zip(pos, pos[1:] + [(len(z), '')]):
        y = z[i + 1:e]; sub = y.pop(0) if len(y) % 2 else ''; D['num'][g_] = dict(sub=sub, kv=[(y[a], y[a + 1]) for a in range(0, len(y), 2)])
    # ---- punteggi, mappa, simili
    z = Sez(T[T.index('The key numbers that matter') + j:]); D['punt_tit'], D['punt_fr'] = z[2], z[3].split(' Compare it')[0]; D['punt'] = {k: num(z.dopo(k)) for k in ('Predictability', 'Financial strength', 'Cash flow', 'Profitability', 'Growth')}
    D['mappa'] = [tuple(float(v) for v in x.split()) + (c,) for x, c in zip(q['MAP'].split('|'), q['CL'].split())] if q.get('MAP') else []; D['mappa_n'] = z.trova(r'against (\d+) similar')
    D['mappa_n'] = int(D['mappa_n'][1]) if D['mappa_n'] else len(D['mappa']); D['simili'] = [x.rstrip(';').split(';') for x in z if x.count(';') >= 9 and not x.startswith('Ticker')]
    if D['mappa']: s_, D['mappa_io'] = min((abs(p[0] - D['punt']['Growth']) + abs(p[1] - D['punt']['Profitability']) + abs(p[2] - D['punt']['Financial strength']), i) for i, p in enumerate(D['mappa']))
    # ---- bilanci
    F_ = R('bilanci'); D['tab'] = {}; tt = F_['TAB'].split('|')
    for r in tt:
        v = r.split(';')
        if len(v) > 2 and v[1]: D['tab'][v[0]] = v[1:]
    Y = [k[1:] for k in F_ if re.match(r'WFY\d\d$', k)]; D['fy'] = Y; D['w'] = {}
    for y in Y:
        w = {a: (num(b), c) for a, b, c in (x.rsplit(':', 2) for x in F_['W' + y].split('|'))}
        if abs(w['Revenue'][0] / num(D['tab']['Revenue'][Y.index(y)]) - 1) > .01: w['Revenue'] = (num(D['tab']['Revenue'][Y.index(y)]), '100%')
        D['w'][y] = w
    def cas(t):
        v = Sez(x for x in t.split('|') if x); r = []; i = 0; fr = v.pop(); io = v.index('Cash outflow'); ne = v.index('Net change in cash'); tri = lambda a, b: [(v[k], v[k + 1], v[k + 2]) for k in range(a, b, 3)]
        return dict(tin=(v[1], v[2]), inn=tri(3, io), tout=(v[io + 1], v[io + 2]), out=tri(io + 3, ne), net=(v[ne + 1], v[ne + 2]), sc=v[-1], fr=fr)
    D['cassa'] = {k: cas(F_['C' + k]) for k in ['5Y'] + Y if 'C' + k in F_}
    D['bil'] = {}
    for y in Y:
        v = Sez(x for x in F_['B' + y].split('|') if x); g3 = lambda k: (v.dopo(k), v.dopo(k, 2)); i = len(v) - 1 - v[::-1].index('Shareholders’ equity'); pn = (v[i + 2], v[i + 3]) if v[i + 1] == 'Negative' else (v[i + 1], v[i + 2])
        D['bil'][y] = dict(att=v[1], a=[(k, *g3(k)) for k in ('Cash & short-term investments', 'Other current assets', 'Property & other long-term assets', 'Goodwill & intangibles') if k in v], l=[(k, *g3(k)) for k in ('Debt', 'Other liabilities') if k in v] + [('Shareholders’ equity', *pn)], pas=g3('Liabilities') if 'Liabilities' in v else g3('Liabilities + equity'))
    ser = lambda k: [tuple(x.split(' ', 1)[1].split(';')) for x in F_[k].split('|')]; D['roic'], D['az'], D['fps'] = [num(x[0]) for x in ser('ROIC')], [x[0] for x in ser('SH')], [(num(x[0]), num(x[1]) if len(x) > 1 else None) for x in ser('FPS')]
    z = T.tra('What do the financial statements show?'); tr_ = lambda a: (lambda i: dict(fr=z[i + 1], big=z[i + 2], giud=z[i + 3], sub=z[i + 4]))(z.index(a)); D['fin4'] = {k: tr_(a) for k, a in (('guad', 'How much does the company earn?'), ('cassa', 'Do profits turn into cash?'), ('bil', 'How strong is the balance sheet?'), ('prop', 'What do owners get?'))}
    y = z.tra('What it owns, and who paid for it', 'What do owners get?'); D['bil_fr'] = y[1]; i = y.index('Cash and short-term investments'); D['bil_k'] = y[i:]
    y = z.tra('How well is capital used?'); i, k = y.index('Share count'), next(i for i, x in enumerate(y) if i > 5 and re.match(r'.* per share$', x) and i > y.index('Share count')); D['prop3'] = [(y[0], y[1], y[2]), ('Share count', y[i + 1], y[i + 2]), (y[k], y[k + 1], y[k + 2])]
    # quarto trimestre: i ricavi si ancorano all'esercizio intero compreso negli otto trimestri, il margine al dato dello stesso esercizio
    qq = [(int(a), 2000 + int(b)) for a, b in [re.match(r'Q(\d) FY(\d\d)', D['trim']['carte'][0]['da']).groups()]][0]; Q8 = []
    for i in range(8): Q8.append(((qq[0] - 1 + i) % 4 + 1, qq[1] + (qq[0] - 1 + i) // 4))
    D['q8'] = Q8; e = next((i for i, (a, b) in enumerate(Q8) if a == 4 and i >= 3 and f'FY{b % 100:02d}' in Y), None)
    if e is not None:
        fy = f'FY{Q8[e][1] % 100:02d}'; rv = num(D['tab']['Revenue'][Y.index(fy)]); D['q_ric'] = [x * rv / sum(h[e - 3:e + 1]) for x in h[:8]]; mg = 100 * D['w'][fy]['Net income'][0] / D['w'][fy]['Revenue'][0]; D['q_mar'] = [x * mg / h[16 + e] for x in h[16:24]]
    else: D['q_ric'] = [x * num(D['trim']['carte'][0]['big']) / h[7] for x in h[:8]]; D['q_mar'] = [x * num(D['trim']['carte'][2]['big']) / h[23] for x in h[16:24]]
    if abs(D['q_ric'][7] / num(D['trim']['carte'][0]['big']) - 1) > .02: avv.append('ricavi trimestrali: la scala delle barre non torna con il dato della pagina')
    if abs(D['q_mar'][7] - num(D['trim']['carte'][2]['big'])) > 1: avv.append(f"margine degli ultimi 12 mesi: letto {D['q_mar'][7]:.1f}, pagina {D['trim']['carte'][2]['big']}")
    D['avvisi'] = avv; return D
