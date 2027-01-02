"""Le figure della sezione FAST Graphs. Ogni funzione decorata con @fg produce una figura a partire dai dati D di dati.py.
prepara(D, conf) va chiamata prima di disegnare. Nessun valore e' scritto qui dentro: tutto viene dalla pagina."""
import math, re
from stile import *
from testi import I, fr, giud, et, art, MESE
from dati import num

FIG, D, C = {}, {}, {}


def fg(f): FIG['fg-' + f.__name__.replace('_', '-')] = f; return f


def prepara(dati, conf=None):
    D.clear(); D.update(dati); C.clear(); C.update(conf or {})
    if not D.get('div'): FIG.pop('fg-dividendi', None)
    if not D.get('mappa'): FIG.pop('fg-mappa', None)


def passo(m, n=6):
    """Passo tondo della scala, con al massimo n intervalli."""
    e = 10 ** math.floor(math.log10(max(m, 1e-9)) - 1)
    while True:
        for k in (1, 2, 2.5, 5):
            if m / (k * e) <= n and (k != 2.5 or e >= 10): return k * e
        e *= 10


def scala(vals, n=6, zero=True):
    hi, lo = max(vals), min(vals); lo = min(0, lo) if zero else lo; st = passo(max(hi - lo, 1e-9), n); return math.floor(lo / st + 1e-9) * st, math.ceil(hi / st - 1e-9) * st, st


S0 = lambda: '$' if D['valuta'] == 'USD' else D['valuta'] + ' '
eu = lambda v, d=2: S0() + nit(v, d) if v >= 0 else '-' + S0() + nit(-v, d)
px = lambda v: eu(v)
segno = lambda t: 'rd' if t.strip()[0] in '-−' else 'gr'
gd = lambda s, i=True: (lambda z: pill(z[0], z[1], i))(giud(s))
kvr = lambda P: ''.join(kv(et(a), et(b), 'rd' if b.strip()[0] in '-−' else 'gr' if b.strip()[0] == '+' else '') for a, b in P)
fye = lambda k: f"{D['mese']:02d}/{k % 100:02d}"
sig = lambda: D['sigla']
big = lambda s: (lambda m: f'{I(m[1])} <small>{m[2]}</small>' if m else I(s))(re.fullmatch(r'(\S+) (/\d+)', s))


def scala_usd(vals):
    m = max(abs(v) for v in vals if v is not None); return (1e9, 'Miliardi', 'mld') if m >= 1e9 else (1e6, 'Milioni', 'mln')


VAL = {'USD': 'di dollari', 'EUR': 'di euro', 'GBP': 'di sterline', 'CHF': 'di franchi', 'JPY': 'di yen', 'CAD': 'di dollari canadesi', 'DKK': 'di corone danesi'}
unita = lambda u: f"{u[1]} {VAL.get(D['valuta'], 'in ' + D['valuta'])}"
dec = lambda v, u: nit(v / u[0], 2 if u[0] == 1e9 else 1 if abs(v) < 1e8 else 0)


# ---------- grafico FAST Graphs
def fastgraph(W, H, U, E, fv, npe, ymax, st, labels=None, call=None, oggi=None, L=44, R=98, small=False, xl=None, div=None, fascia=False):
    """U: posizioni degli esercizi (l'ultima puo' essere oggi), E: utili per azione, oggi: da dove cominciano le stime."""
    s = S(W, H); T = 10; B = H - (78 if labels and len(labels) > 3 else 61 if labels else 18); a, b = U[0], U[-1]; x = lambda u: L + (u - a) * (W - L - R) / (b - a); y = lambda v: B - min(v, ymax) * (B - T) / ymax; X1 = x(b)
    for r0, r1 in ((2007.96, 2009.46), (2020.12, 2020.33)):   # recessioni americane NBER
        q0, q1 = max(r0 - D['mese'] / 12, a), min(r1 - D['mese'] / 12, b)
        if q1 > q0: s.rect(x(q0), T, x(q1) - x(q0), B - T, '#eef0f3')
    for i in range(int(ymax / st + .5) + 1):
        v = i * st; s.line(L, y(v), X1, y(v), GRID, 1, '2,2')
        if v < ymax or small:
            if small: s.t(L - 5, y(v) + 3.5, nit(v, 0 if v == int(v) else 1), 9.5, GREY, 'end')
            else: s.t(L - 6, y(v) - 3, D['valuta'], 10.5, GREY, 'end'); s.t(L - 6, y(v) + 9, nit(v, 0 if v == int(v) else 1), 10.5, GREY, 'end')
    for u in U: s.line(x(u), T, x(u), B, GRID, 1, '2,2')
    k = lambda m: [(x(u), y(max(e, 0) * m)) for u, e in zip(U, E)]; O, N = k(fv), k(npe); c = len(U)
    if oggi is not None:
        v = next((i for i, u in enumerate(U) if abs(u - oggi) < .06), None)
        if v is None: v = next(i for i, u in enumerate(U) if u > oggi); q = (oggi - U[v - 1]) / (U[v] - U[v - 1]); O, N = ([*Z[:v], tuple(a_ + (b_ - a_) * q for a_, b_ in zip(Z[v - 1], Z[v])), *Z[v:]] for Z in (O, N)); fuori = v
        else: fuori = None
        c = v + 1
    else: fuori = None
    if fascia and div:   # i dividendi sommati agli utili, come nella pagina Summary
        dd = dict(div); F_ = [(x(u), y(max(e, 0) * fv + dd[u])) for u, e in zip(U, E) if u in dd]; s.path(F_ + [(F_[-1][0], B), (F_[0][0], B)], 'none', 0, fill='#ccffc8', close=True)
    s.path(O[:c] + [(O[c - 1][0], B), (x(a), B)], 'none', 0, fill=AREA, close=True)
    if c < len(O): s.path(O[c - 1:] + [(X1, B), (O[c - 1][0], B)], 'none', 0, fill=AREAE, close=True)
    if div: s.path([(x(u), y(v)) for u, v in div if a - .01 <= u <= b + .01], '#fed257', 1.8)
    s.path(N[:c], BLUE, 1.6); s.path(O[:c], ORANGE, 1.8)
    if c < len(O): s.path(N[c - 1:], BLUE, 2.2, '5,2.5'); s.path(O[c - 1:], ORANGE, 2.4, '5,2.5')
    f = small or len(U) > 17
    if fuori is not None: O, N = O[:fuori] + O[fuori + 1:], N[:fuori] + N[fuori + 1:]
    for p in N: s.dot(*p, 2 if f else 2.7, BLUE)
    s.path([(x(u), y(v)) for u, v in zip(D['pu'], D['pv']) if a - .01 <= u <= b + .001], INK, 1.2 if small else 1.7)
    for p in O: s.house(*p, k=.72 if small else .85 if f else 1)
    if labels:
        z = 7.7 if len(U) > 22 else 9 if len(U) > 17 else 10.5; pw = min(x(q) - x(p) for p, q in zip(U, U[1:])) if len(U) > 1 else 99
        for i, (n, row) in enumerate(labels):
            yy = B + 20 + i * 17; s.t(2, yy, n, 11 if z > 10 else 10, GREY)
            for u, v in row.items(): s.t(x(u), yy, v, z, RED if v.startswith('-') and v != '--' and i == 2 else INK, 'middle', 600 if i in (1, 3) else 400)
    elif xl:
        for u, t in xl: s.t(x(u), H - 4, t, 9.5, GREY, 'middle')
    if call:
        (f1, f2), (p1, p2) = call; ye, yp = O[-1][1], y(D['prezzo']); su = [('Fair Value Ratio', f1, f2, '#fff3eb', '#e46500', ye), ('Prezzo', p1, p2, '#f1f4f9', INK, yp)]
        if yp < ye: su.reverse()
        m = (ye + yp) / 2; y1 = max(T, min(m - 49, B - 100)); y1 = min(max(su[0][5] - 26, T), y1) if su[1][5] - su[0][5] > 52 else y1; y2 = max(y1 + 52, min(su[1][5] - 20, B - 48))
        for (t1, t2, t3, bg, co, yv), q in zip(su, (y1, y2)):
            s.rect(X1 + 12, q, 86, 46, bg, 4); [s.t(X1 + 17, q + 14 + i * 13, t, 10.5, co, 'start', 600) for i, t in enumerate((t1, t2, t3))]; s.line(X1 + 2, yv, X1 + 12, q + 20, GREY, 1, '2,2')
    return s.out()


def leg(div=False, fascia=False):
    g = ['<span><i style="background:#ccffc8"></i>Dividendi sopra gli utili</span>' if fascia else '', f'<span><svg width="11" height="10" style="display:inline-block;vertical-align:-1px;margin-right:4px"><path d="M1 9V5L5.5 1L10 5V9Z" fill="#fff" stroke="#141726" stroke-width="1.2"/></svg>Fair Value Ratio</span>', f'<span><i class="dt" style="background:#0f69ff"></i>{D["mult"]} normale</span>', '<span><i class="ln" style="background:#fed257"></i>Dividendi</span>' if div else '', '<span><i class="ln" style="background:#141726"></i>Prezzo</span>']
    return '<div class="leg">' + ''.join(g) + '</div>'


BT = lambda on, L_: f'<div class="btns{" fitti" if len(L_) > 16 else ""}">' + ''.join(f'<span class="{"on" if x == on else ""}">{x}</span>' for x in L_) + '</div>'
METR = {'Adjusted (Operating) Earnings': 'Utili rettificati (operativi)', 'Basic EPS': 'EPS base', 'Diluted EPS': 'EPS diluito', 'Funds From Operations (FFO)': 'Fondi dalla gestione (FFO)', 'Adjusted Funds From Operations (AFFO)': 'Fondi dalla gestione rettificati (AFFO)', 'Operating Cash Flow': 'Flusso di cassa operativo', 'Free Cash Flow to Equity': 'Flusso di cassa libero per gli azionisti'}
SEL = lambda: f'<div class="sel"><b>Prezzo correlato con:</b> {METR.get(D["metrica"], D["metrica"])}</div>'


def righe(cols):
    """cols: {posizione: (data, eps, variazione, dividendo)}"""
    d = [('FY', 0), (D['sig'], 1), ('Var./anno', 2)] + ([('Div.', 3)] if D['div'] or True else []); return [(n, {u: I(v[i]) for u, v in cols.items()}) for n, i in d]


@fg
def trenta_secondi():
    mini = lambda a, b, on='': f'<div class="card" style="padding:9px 14px;border-radius:9px;{on}"><div class="g" style="font-size:12.5px">{a}</div><div style="font-size:20px;line-height:26px">{b}</div></div>'
    T4 = ("L'attività cresce?", 'Gli utili crescono?', 'È finanziariamente solida?', 'Quanto stai pagando?'); h = ''
    for t, (b, g, d) in zip(T4, D['q30']):
        m = re.match(r'(\S+)\s*(.*)', b); u = {'/yr revenue': "l'anno, ricavi", '/yr avg': "l'anno", 'earnings': 'gli utili', '/yr': "l'anno"}.get(m[2], m[2])
        h += f'<div class="card"><div class="ct">{t}</div><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><div class="big">{I(m[1])} <small>{u}</small></div>{gd(g, g != "Back to profit")}</div><div class="p">{fr(d)}</div></div>'
    v = D['var_giorno']; d = D['data']; cl = ' › '.join(['Azioni', 'Stati Uniti' if D['classe'][0] == 'United States' else D['classe'][0]] + [I(x) for x in D['classe'][1:]])
    return (f'<div class="g" style="font-size:13px">{cl}</div><div style="font-size:22px;line-height:32px;font-weight:500">{I(D["nome"])} ({sig()})</div><div style="margin-bottom:10px"><span class="g" style="font-size:15px">{D["valuta"]}</span> <span style="font-size:22px;font-weight:600">{nit(D["prezzo"])}</span> <span class="pill p{"r" if v[0] in "-−" else "g"}">{I(v)}</span> <span class="g" style="font-size:13px">Chiusura del {d.day} {list(MESE.values())[d.month - 1]} {d.year}</span></div>'
            f'<div class="grid4" style="margin-bottom:16px">' + mini('FG Score', f'<span style="color:#0f69ff">{D["fg"]}</span>/100', 'background:#f1f6ff;border-color:#d5e4ff') + mini(D['mult'], nit(D['pe']) + 'x') + mini('Rendimento da dividendo', nit(D['div_pct']) + '%') + mini('Capitalizzazione', I(D['cap'])) + '</div>'
            f'<div class="h2">{sig()} in 30 secondi</div><div class="sub">Quattro domande, quattro risposte, una riga di spiegazione ciascuna.</div><div class="grid2">{h}</div>')


def anni_oggi(da=None):
    A = [k for k in D['anni'] if da is None or k >= da]; return A + [D['u_oggi']], [D['eps'][k] for k in A] + [D['eps_oggi']]


@fg
def grafico_storico():
    U, E = anni_oggi(); w = D['fin'][0]; st = passo(max(max(E) * max(w['fv'], w['n']), max(D['pv'])) * 1.02); ym = st * math.ceil(max(max(E) * max(w['fv'], w['n']), max(D['pv'])) / st)
    col = {k: (fye(k),) + D['eps_tab'][k] for k in D['tab_max'] if k in D['eps_tab']}; o = D['oggi_tab']; col[D['u_oggi']] = o
    return ('<div class="h2">Come è stata valutata in passato?</div><div class="sub">Quanto gli investitori hanno di norma pagato i suoi utili, e con quanta regolarità l\'attività è cresciuta.</div>' + SEL() + BT('MAX', [w_['k'] for w_ in D['fin']])
            + fastgraph(756, 392, U, E, w['fv'], D['fin'][0]['n'], ym, st, righe(col), ((nit(w['fv']) + 'x', nit(w['g'], 1) + '%/anno'), (px(D['prezzo']), nit(w['p'], 1) + '%/anno')), div=D['divline']) + leg(bool(D['divline'])))


@fg
def grafico_sommario():
    A = [D['anni'][0]] + sorted(D['eps_tab']); E = [D['eps'][k] for k in A]; K = D['chiave']; fv, n = num(K['fv']), num(K['n']); m = max(max(E) * max(fv, n), max(D['pv'])); st = passo(m * 1.02, 7); kvv = K['kv']
    u = D['u_oggi']; r = lambda a, b: f'<div class="row" style="padding:2px 0"><span>{a}</span><span>{I(b)}</span></div>'; g = lambda k: kvv.get(k, '--')
    key = (f'<div class="card" style="margin-top:10px;display:grid;grid-template-columns:230px 1fr 1fr;gap:24px;align-items:start"><div><div class="ct" style="text-align:center">Legenda del grafico</div><div style="display:flex;justify-content:space-between;text-align:center;font-size:12px;margin-top:4px"><div><span class="pill pg">{I(K["cresc"])}</span><br>Crescita</div><div><span class="pill po">{I(K["fv"])}</span><br>Fair value</div><div><span class="pill" style="background:#dfeaff;color:#0f55cc">{I(K["n"])}</span><br>{D["mult"]} normale</div></div></div>'
           '<div style="font-size:13px">' + r(D['mult'] + ' combinato', next((v for k, v in kvv.items() if k.startswith('Blended')), '--')) + r('Rendimento degli utili', next((v for k, v in kvv.items() if k.endswith('Yld') and not k.startswith('Div')), '--')) + r('Rendimento da dividendo', g('Div Yld')) + r('Rating S&amp;P', g('S&P Credit Rating')) + '</div><div style="font-size:13px">' + r('Capitalizzazione', g('Market Cap')) + r('TEV', g('TEV')) + r('Debito LT su capitale', g('LT Debt/Capital')) + r('Paese', 'Stati Uniti' if g('Country') == 'United States' else g('Country')) + '</div></div>')
    fin = ['MAX'] + [f'{i}Y' for i in range(min(19, len(A) - 2), 0, -1)]
    dv = {**dict(D['div']['serie']), **{k: num(v[2]) for k, v in D['eps_tab'].items() if num(v[2]) is not None}} if D['div'] else {}   # dividendo per azione, anche quello stimato
    dl = [(k, dv[k] * fv) for k in A if dv.get(k)]
    if dl: m = max(m, max(max(D['eps'][k], 0) * fv + v for k, v in dl)); st = passo(m * 1.02, 7)
    return SEL() + BT('MAX', [w['k'] for w in D['fin']]) + fastgraph(756, 380, A, E, fv, n, st * math.ceil(m / st), st, righe({k: (fye(k),) + D['eps_tab'][k] for k in A[1:]}), oggi=u, R=20, div=dl, fascia=True) + leg(bool(dl), bool(dl)) + key


def sei_finestre():
    n = sorted((int(w['k'][:-1]) for w in D['fin'] if w['k'] != 'MAX'), reverse=True)
    for z in ((15, 10, 8, 5, 3, 1), (10, 8, 6, 5, 3, 1)):
        if all(k in n for k in z): return z
    return tuple(n[:: max(1, len(n) // 6)][:5]) + (n[-1],) if len(n) > 6 else tuple(n)


@fg
def finestre():
    h = ''; F = {w['k']: w for w in D['fin']}
    for n in sei_finestre():
        w = F[f'{n}Y']; a = D['anni'][-1] - n; U, E = anni_oggi(a); m = max(max(max(e, 0) for e in E) * max(w['fv'], w['n']), max(v for u, v in zip(D['pu'], D['pv']) if u >= a)) * 1.04; st = passo(m, 5); k = 1 if n < 7 else 2 if n < 13 else 3; UU = [(u, fye(u)) for u in range(a, D['anni'][-1] + 1)] + ([(D['u_oggi'], D['oggi_tab'][0])] if D['u_oggi'] - D['anni'][-1] > .85 else []); xl = UU[::-1][::k][::-1]
        h += f'<div class="card" style="padding:10px 8px 8px"><div style="display:flex;justify-content:space-between;align-items:center;padding:0 4px"><span class="btns" style="margin:0"><span class="on">{n}Y</span></span><span style="font-size:11px;line-height:14px;text-align:right"><span style="color:#d95f00;font-weight:600">Fair value {nit(w["fv"])}x</span><br><span style="color:#0f55cc;font-weight:600">{D["mult"]} normale {nit(w["n"], 1)}x</span></span></div>' + fastgraph(224, 176, U, E, w['fv'], w['n'], st * math.ceil(m / st), st, L=24, R=15, small=True, xl=xl) + f'<div style="font-size:11px;line-height:15px;color:#667085;text-align:center">prezzo {nit(w["p"], 1)}%/anno</div></div>'
    return f'<div class="ct" style="margin-bottom:8px">Lo stesso grafico, {["", "una finestra", "due", "tre", "quattro", "cinque", "sei"][len(sei_finestre())]} finestre diverse</div><div class="grid3">{h}</div>' + leg()


@fg
def valutazione_normale():
    st = 'style="font-size:13px;line-height:19px"'; n, a, p = D['norma'], D['attiv'], D['pers']; o, nn = D['pe'], num(n['n']); r = o / nn; sm = lambda t: t.replace('class="p"', 'class="p" style="font-size:13px;line-height:18px"')
    c1 = f'<div class="card" {st}><div class="ct">Come viene valutata di norma</div><div class="big">{I(n["oggi"].split()[0])} <small>{D["mult"]} oggi</small></div>{gd(n["giud"])}<div style="height:6px"></div>' + kv(et(n['et']), I(n['n'])) + sm(f'<div class="p">{fr(n["fr"])}</div>') + hbar('Oggi', min(r, 1), GREEN if r <= 1 else ORANGE, lw=48) + hbar('Norma', min(1 / r, 1), GREY, lw=48) + '</div>'
    e, v = num(a['eps']), num(a['sps']); yy = re.search(r'\d+', a['et'])[0]
    c2 = f'<div class="card" {st}><div class="ct">L\'attività negli ultimi {yy} anni</div><div class="big">{I(a["eps"].split()[0])} <small>l\'anno, {D["sig"]}</small></div>{gd(a["giud"])}<div style="height:6px"></div>' + kv('Ricavi per azione', I(a['sps'].split()[0]) + " l'anno", segno(a['sps'])) + sm(f'<div class="p">{fr(a["fr"])}</div>') + '<div style="height:18px"></div>' + (hbar(D['sig'], max(e, .02) / max(e, v, .02), GREEN, lw=48) + hbar('Ricavi', max(v, .02) / max(e, v, .02), BLUE, lw=48) if e is not None and v is not None else '') + '</div>'
    c3 = f'<div class="card" {st}><div class="ct">Persistenza degli utili</div><div class="big">{big(p["p"])}</div>{gd(p["giud"])}<div style="height:6px"></div>' + kvr(p['kv']) + sm(f'<div class="p">{fr(p["fr"])}</div>') + '</div>'
    return '<div class="grid3">' + c1 + c2 + c3 + '</div>'


def colonne(P, W, H, col, f, ogni=1, rosso=()):
    s = S(W, H); m = max(v for _, v in P); n = len(P); pw = (W - 10) / n; bw = pw * .68
    for i, (k, v) in enumerate(P):
        x = 8 + i * pw; h = max(v, 0) / m * (H - 56); s.col(x, H - 36 - h, bw, h, RED if k in rosso else col)
        if (n - 1 - i) % ogni == 0 or (v == m and ogni == 1) or (k in rosso and P[i - 1][1] != m): s.t(x + bw / 2, H - 42 - h, f(v), 10 if n < 14 else 9, INK, 'middle', 500)
        if (n - 1 - i) % ogni == 0: s.t(x + bw / 2, H - 18, fye(k), 10 if n < 14 else 9, GREY, 'middle')
    return s.out()


@fg
def ricavi_per_azione():
    k = D['spsk']; P = [(a, b) for a, b, _ in D['sps']]; n = len(P)
    l = f'<div class="ct">Ricavi per azione</div><div style="display:flex;justify-content:space-between;align-items:center"><div class="big">{I(k["cresc"].split()[0])} <small>l\'anno</small></div>{gd(k["giud"])}</div><div style="height:6px"></div>' + kv('Per azione', I(k['da_a'])) + kv('Anni di crescita', et(k['anni'])) + kv(f'Anno migliore ({k["best"][0]})', I(k['best'][1]), segno(k['best'][1])) + kv(f'Anno peggiore ({k["worst"][0]})', I(k['worst'][1]), segno(k['worst'][1])) + f'<div class="p">{fr(k["fr"])}</div>'
    return f'<div class="card" style="display:grid;grid-template-columns:300px 1fr;gap:20px"><div>{l}</div><div><div class="g" style="font-size:13px">FY{P[0][0]}–FY{P[-1][0]} · {D["valuta"]} per azione</div>' + colonne(P, 400, 206, BLUE, lambda v: nit(v, 2 if v < 1000 else 0), 1 if n < 14 else 2) + '</div></div>'


TT = '<style>.tt{width:100%;border-collapse:collapse;font-size:14px;margin-top:6px}.tt td,.tt th{padding:5px 0;border-bottom:1px solid #dce1e8;text-align:right;font-weight:400}.tt th{font-weight:500}.tt td:first-child,.tt th:first-child{text-align:left}.tt tr:last-child td{border:0}</style>'


@fg
def dividendi():
    d = D['div']; P = d['serie']; giu = [k for (_, a), (k, b) in zip(P, P[1:]) if b < a - .001]; a, b, c, e = d['sic']
    c1 = f'<div class="card" style="display:grid;grid-template-columns:290px 1fr;gap:22px"><div><div class="ct">Andamento del dividendo</div>{gd(d["giud"])}<div style="height:8px"></div>' + kvr(d['kv']) + f'<div class="p" style="font-size:13px;line-height:18px">{fr(d["fr"])}</div></div><div><div class="g" style="font-size:13px">Dividendo per azione per esercizio, {D["valuta"]}</div>' + colonne(P, 408, 220, ORANGE, lambda v: nit(v), 1 if len(P) < 14 else 2, giu) + (f'<div class="g" style="font-size:12px">In rosso gli anni in cui il dividendo dell\'esercizio è sceso.</div>' if giu else '') + '</div></div>'
    s = S(330, 44); D4 = d['date'][-4:]; [(s.dot(20 + i * 97, 8, 5, GREY), s.t(20 + i * 97, 26, I(z[0]), 12, INK, 'middle', 500), s.t(20 + i * 97, 41, data_it(z[1]), 11, GREY, 'middle')) for i, z in enumerate(D4)]
    c2 = f'<div class="card"><div class="ct">Sicurezza e date</div><div style="display:flex;justify-content:space-between;align-items:center"><div class="big">{I(b)} <small>della cassa libera</small></div>{gd(a)}</div>' + f'<div class="trk" style="flex:none;margin:6px 0"><i style="width:{min(num(b), 100):.0f}%;background:{ORANGE if giud(a)[1] in "or" else GREEN}"></i></div><div class="p" style="font-size:13px;line-height:18px;margin-bottom:10px">{fr(e)}</div><div class="g" style="font-size:12.5px;margin-bottom:6px">Ultime date</div>' + s.out() + f'<div class="g" style="font-size:12.5px;margin-top:4px">{fr(d["fr2"])}</div></div>'
    c3 = '<div class="card"><div class="ct">Dividendi di società simili</div>' + TT + '<table class="tt" style="font-size:13px"><tr><th>Società</th><th style="padding-right:12px;white-space:nowrap">Aumenti di fila</th><th>Rendimento</th></tr>' + ''.join(f'<tr><td>{corto(n)}<br><span class="g" style="font-size:11.5px">{t}</span></td><td>{(x.split()[0] + (" anno" if x.split()[0] == "1" else " anni")) if x.strip() not in ("--", "") else "--"}</td><td>{I(y)}</td></tr>'.replace('</span></td><td>', '</span></td><td style="padding-right:12px">') for n, t, x, y in d['simili']) + '</table></div>'
    return '<div class="h2">Quanto sono affidabili i dividendi?</div><div class="sub">Rendimento, crescita e sicurezza della distribuzione, con le ultime date e il confronto con società simili.</div>' + c1 + '<div class="grid2" style="margin-top:12px">' + c2 + c3 + '</div>'


def data_it(s):
    m = re.match(r'(\w{3})\w* (\d+)', s); return f'{m[2]} {MESE[m[1]][:3]}' if m and m[1] in MESE else s


@fg
def settimane_52():
    a = D['anno']; CL, LO, HI, V = a['C'], a['L'], a['H'], a['V']; n = len(CL); W, H = 756, 330; s = S(W, H); L, R, T, VB = 46, 96, 8, 300; st = passo(a['max'] - a['min'], 4); lo, hi = math.floor(a['min'] / st) * st, math.ceil((a['max'] + .12 * (a['max'] - a['min'])) / st) * st; YB = 226
    x = lambda i: L + i * (W - L - R) / (n - 1); y = lambda v: T + (hi - v) * (YB - T) / (hi - lo); s.rect(L, T, W - L - R, VB - T, '#f3f6fc'); v = lo
    while v <= hi + 1e-9:
        s.line(L, y(v), W - R, y(v), GRID, 1, '2,2')
        if v < hi: s.t(L - 6, y(v) - 2, D['valuta'], 10.5, GREY, 'end'); s.t(L - 6, y(v) + 10, nit(v, 0 if st >= 1 else 1), 10.5, GREY, 'end')
        v += st
    s.path([(x(i), y(v)) for i, v in enumerate(HI)] + [(x(i), y(LO[i])) for i in range(n - 1, -1, -1)], 'none', 0, fill='#d9dce3', close=True); vm = max(V)
    for i, v in enumerate(V[:n]):
        if v: s.rect(x(i) - .95, VB - v * 58 / vm, 1.9, v * 58 / vm, '#8fd1bc' if i == 0 or CL[i] >= CL[i - 1] else '#f08ea3')
    s.line(L, VB, W - R, VB, GRID); tm, tn = f'Massimo a 52 settimane {px(a["max"])}', f'Minimo a 52 settimane {px(a["min"])}'
    for v in (a['max'], a['min']): s.line(L, y(v), W - R, y(v), '#4a5368', 1, '4,3')
    s.path([(x(i), y(v)) for i, v in enumerate(CL)], INK, 1.8); s.tag(L + 4, y(a['max']) - 11, tm, 10.5); s.tag(L + 4, y(a['min']) + 13, tn, 10.5); seen = set()
    for i, d in enumerate(a['giorni']):
        if (d.year, d.month) not in seen and d.day < 6 and i > 0: seen.add((d.year, d.month)); s.t(x(i), VB + 18, f'{d.month:02d}/{d.year % 100}', 11, GREY, 'middle')
    yy = max(T + 24, min(y(D['prezzo']), VB - 50)); vr = a['var']; r_ = vr[0] in '-−'; s.rect(W - R + 8, yy - 24, 86, 32, '#f1f4f9', 4); s.t(W - R + 14, yy - 11, 'Prezzo', 10.5, INK, 'start', 600); s.t(W - R + 14, yy + 3, px(D['prezzo']), 10.5, INK, 'start', 600)
    s.rect(W - R + 8, yy + 14, 86, 32, '#fdeaee' if r_ else '#e0f1ec', 4); s.t(W - R + 14, yy + 27, 'Var. giorno', 10.5, RED if r_ else '#14805e', 'start', 600); s.t(W - R + 14, yy + 41, I(vr), 10.5, RED if r_ else '#14805e', 'start', 600)
    f = (D['prezzo'] - a['min']) / (a['max'] - a['min']); r = S(340, 34); r.rect(0, 8, 340, 11, '#dce1e8', 5.5); r.rect(0, 8, 340 * f, 11, BLUE, 5.5); r.dot(max(7, min(333, 340 * f)), 13.5, 7, BLUE, '#fff', 2)
    PER = {'1 week': '1 settimana', '1 month': '1 mese', '1 year': '1 anno', 'YTD (Year to date)': 'Da inizio anno', '3 months': '3 mesi', '6 months': '6 mesi'}; t = a['tab']
    ta = TT + f'<table class="tt"><tr><th>Periodo</th><th>{t[0][1]}</th><th>{t[0][2]}</th></tr>' + ''.join(f'<tr><td class="g">{PER.get(z[0], z[0])}</td><td class="{segno(z[1])}">{I(z[1])}</td><td class="{segno(z[2])}">{I(z[2])}</td></tr>' for z in t[1:]) + '</table>'; giu = ' down ' in a['tit']
    return ('<div class="h2">Come si è mosso il prezzo quest\'anno?</div><div class="sub">La linea è la chiusura giornaliera, la fascia è l\'intervallo fra minimo e massimo di ogni giorno, con volumi ed estremi a 52 settimane.</div>' + f'<div class="ban" style="background:{"#fdeff2" if giu else "#eef7f4"}">' + (TDN if giu else TUP) + f'<div class="t">{fr(a["tit"])}</div><div class="d">{fr(a["fr"])}</div></div>' + s.out()
            + '<div class="grid2" style="margin-top:8px"><div class="card"><div class="ct">Dove si trova nel suo intervallo a 52 settimane</div>' + r.out() + f'<div style="display:flex;justify-content:space-between"><span class="g">Minimo <span class="b">{px(a["min"])}</span></span><span class="g">Massimo <span class="b">{px(a["max"])}</span></span></div><div class="p">{fr(a["pos"])}</div></div><div class="card"><div class="ct">Rendimenti di prezzo</div><div class="g" style="font-size:13px">Solo variazione del prezzo, dividendi esclusi.</div>{ta}</div></div>')


maiusc = lambda s: s[:1].upper() + s[1:]


def corto(n): return I(re.sub(r',? (Inc\.?|Corporation|Corp\.?|Ltd\.?|plc|PLC|N\.?V\.?|S\.?A\.?|Co\.?|Company|Limited|Holdings?|Class [A-C]|ETF)(?=[ ,.]|$)', '', n).strip(' ,.'))


def retbars(W, soc, rowh=38, LW=210, nomi=True):
    P = [(t, n, num(p), num(d) or 0, num(r)) for t, n, p, d, r in soc]; P.sort(key=lambda z: -z[4]); lo, hi, st = scala([min(0, z[2], z[4]) for z in P] + [max(0, z[2], z[4], z[3] if z[2] < 0 else 0) for z in P], 11 if nomi else 6); H = len(P) * rowh + 30; s = S(W, H); R = 60; x = lambda v: LW + (v - lo) * (W - LW - R) / (hi - lo); B = len(P) * rowh; v = lo
    for i, z in enumerate(P):
        k = 'g' if z[0] == sig() else 's' if z[0] == 'SPY:US' else ''
        if k: s.rect(LW, i * rowh, W - LW - R, rowh, '#fff3eb' if k == 's' else '#eff4ff')
    while v <= hi + 1e-9: s.line(x(v), 0, x(v), B, GRID, 1, '2,2'); s.t(x(v), B + 18, nit(v, 0 if st == int(st) else 1) + '%', 11, GREY, 'middle'); v += st
    s.line(x(0), 0, x(0), B, '#4a5368', 1)
    for i, (t, n, p, dv, tot) in enumerate(P):
        c = BLUE if t == sig() else ORANGE if t == 'SPY:US' else GREY; y = i * rowh + rowh / 2; h = min(18, rowh * .5); a, b = sorted((x(0), x(p))); s.rect(a, y - h / 2, max(b - a, 1.2), h, c)
        if dv > 0: z0 = max(p, 0); s.rect(x(z0), y - h / 2, x(z0 + dv) - x(z0), h, c, 0, '', .4)
        lab = f'{t} ({corto(n)[:26]})' if nomi and t != 'SPY:US' else 'SPY:US (State Street SPDR S&amp;P 500)' if nomi else t; s.t(LW - 8, y + 4, lab, 11.5, INK, 'end', 600 if t == sig() else 400); s.t(W - R + 10, y + 4, nit(tot, 1, True) + '%', 12, RED if tot < 0 else INK, 'start', 500)
    return s.out()


LR = lambda: f'<div class="leg"><span><i style="background:#0f69ff"></i>{sig()}</span><span><i style="background:#667085"></i>Società simili</span><span><i style="background:#fe7100"></i>State Street SPDR S&amp;P 500 ETF</span></div>'


@fg
def rendimento_simili():
    p = '5Y' if '5Y' in D['rend'] else list(D['rend'])[-1]; r = D['rend'][p]
    return f'<div class="h2">Quanto è stato forte il suo rendimento?</div><div class="sub" style="margin-bottom:8px">Rendimento annuo negli ultimi {p[0]} anni, dividendi reinvestiti</div><div style="display:flex;justify-content:space-between;align-items:start;margin-bottom:10px"><div style="width:560px"><div class="ct">Come è andata rispetto a società simili?</div><div class="g">{fr(r["fr"])}</div></div>' + BT(p, list(D['rend'])) + '</div>' + retbars(756, r['soc'], 36, 240) + LR()


@fg
def rendimento_1_3():
    ks = [k for k in D['rend'] if k != '5Y'][:2]; tot = max(len(D['rend'][k]['soc']) for k in ks) * 31
    c = lambda p: f'<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><div class="ct">{"Ultimo anno" if p == "1Y" else f"Ultimi {p[:-1]} anni"}</div><span class="btns" style="margin:0"><span class="on">{p}</span></span></div><div class="g" style="font-size:13px;line-height:18px;min-height:54px;margin-bottom:8px">{maiusc(re.sub(r"^(Nell'ultimo anno|Negli ultimi [0-9]+ anni) ", "", fr(D["rend"][p]["fr"]))).replace("State Street SPDR S&amp;P 500 ETF", "S&amp;P 500").replace("allo S&amp;P", "all&#39;S&amp;P")}</div>{retbars(338, D["rend"][p]["soc"], tot / len(D["rend"][p]["soc"]), 70, False)}</div>'
    return '<div class="grid2">' + ''.join(c(k) for k in ks) + '</div>' + LR()


def linec(W, H, xs, ys, lo, hi, st, fmt, col=BLUE, L=40, R=16, ref=None, lbl=None, d=1):
    s = S(W, H); T, B = 18, H - 24; x = lambda i: L + 12 + i * (W - L - R - 24) / (len(xs) - 1); y = lambda v: B - (v - lo) * (B - T) / (hi - lo); v = lo
    while v <= hi + 1e-9: s.line(L, y(v), W - R, y(v), GRID, 1, '2,2'); s.t(L - 6, y(v) + 4, fmt(v), 11, GREY, 'end'); v += st
    if ref: s.line(L, y(ref[0]), W - R, y(ref[0]), '#4a5368', 1, '4,3')
    P = [(x(i), y(v)) for i, v in enumerate(ys)]; s.path(P, col, 2)
    for (a, b), v in zip(P, ys): s.dot(a, b, 3.6, col if not (ref and ref[2] and v < ref[0]) else '#c95400', '#fff', 1.5)
    et_ = []
    for i, (a, b) in enumerate(P):
        if not lbl: break
        t = lbl(ys[i]); hw = len(t) * 3.3; n = len(ys); pr, po = (ys[i - 1] if i else None), (ys[i + 1] if i < n - 1 else None)
        if i == 0: dx, dy = ((22, -6) if y(po) - y(ys[0]) > 14 else (2, -9)) if po < ys[0] else (2, 17)
        elif i == n - 1: dx, dy = (0, 18) if ys[i] < pr else (0, -9)
        elif ys[i] <= min(pr, po): dx, dy = 0, 18
        elif ys[i] >= max(pr, po): dx, dy = 0, -9
        else: dx, dy = (0 if max(abs(y(pr) - y(ys[i])), abs(y(po) - y(ys[i]))) < 14 else 16 if pr > ys[i] else -16), -9
        if b + dy > B - 1: dy = -9
        cx = min(max(a + dx, hw), W - hw); s.t(cx, b + dy, t, 11, INK, 'middle', 600); et_.append((cx, b + dy - 4, hw))
    if ref:   # l'etichetta del riferimento va dove linea e valori sono piu' lontani
        w = len(ref[1]) * 6.1 + 10; Q = [(a + (c - a) * j / 14, b + (d_ - b) * j / 14, 2) for (a, b), (c, d_) in zip(P, P[1:]) for j in range(15)] + et_
        yr = y(ref[0]); libero = lambda q, dy: min(math.hypot(max(0, abs(a - (q + w / 2)) - w / 2 - h_), max(0, abs(b - (yr + dy)) - 13)) for a, b, h_ in Q)
        best = max(((min(libero(q, dy), 12) - .06 * max(0, abs(dy) - 12) + .002 * q, q, dy) for q in [L + 6 + j * (W - R - L - 12 - w) / 10 for j in range(11)] for dy in [-11, 12] + [k * 9 - yr for k in range(2, int(B / 9))]), key=lambda z: z[0]); s.tag(best[1], yr + best[2], ref[1], 10.5)
    for i, t in enumerate(xs): s.t(x(i), H - 6, t, 11, GREY, 'middle')
    return s.out()


@fg
def prezzo_e_utili():
    r = D['rend']; p = '5Y' if '5Y' in r else list(r)[-1]; q = r[p]; a, b = num(q['prezzo']), num(q['eps']); m = max(abs(a), abs(b or 0), .01)
    bi = lambda t, v, f, c: f'<div style="flex:1"><div class="g">{t}</div><div class="big">{I(v.replace("/yr", "").strip())} <small>l\'anno</small></div><div class="trk" style="flex:none;margin-top:4px"><i style="width:{100 * f:.0f}%;background:{c}"></i></div></div>'
    rg = ''.join(f'<tr><td class="g">{k}</td>' + ''.join(f'<td class="{segno(v)}">{I(v.replace("/yr", "").strip())}</td>' for v in (z['prezzo'], z['eps'])) + '</tr>' for k, z in r.items())
    c1 = '<div class="card"><div class="ct">Gli utili hanno tenuto il passo del prezzo?</div><div style="display:flex;gap:16px;margin-top:8px">' + bi('Prezzo', q['prezzo'], abs(a) / m, BLUE if a >= 0 else RED) + '<div style="width:1px;background:#dce1e8"></div>' + bi(D['sig'], q['eps'], abs(b or 0) / m, GREEN if (b or 0) >= 0 else RED) + f'</div><div class="p" style="margin-bottom:12px">{fr(q["fr2"])}</div>' + TT + f'<table class="tt" style="font-size:13px"><tr><th>Finestra</th><th>Prezzo</th><th>{D["sig"]}</th></tr>{rg}</table></div>'
    P = D['pe5']; v = [z[1] for z in P]; lo, hi, st = scala([max(v) * 1.12, P[0][2], 0], 4); c2 = f'<div class="card"><div class="ct">Quanto pagano gli investitori i suoi utili?</div>' + linec(340, 196, ['Oggi' if z[0] == 'Today' else 'FY' + z[0][-2:] for z in P], v, 0, hi, st, lambda x: nit(x, 0) + 'x', ref=(P[0][2], f'Normale {nit(P[0][2], 1)}×', False), lbl=lambda x: nit(x, 1) + '×') + f'<div class="p">{fr(D["pe5_fr"])}</div></div>'
    return '<div class="grid2">' + c1 + c2 + '</div>'


@fg
def cumulato():
    c = D['cum']; x0, y0, w, h = c['pb']; W, H = 756, 300; s = S(W, H); L, R, T, B = 56, 108, 10, 268; x = lambda v: L + v * (W - L - R) / w; y = lambda p: T + p * (B - T) / h
    for p, l in c['gy']: s.line(L, y(p - y0), W - R, y(p - y0), GRID, 1, '2,2'); s.t(L - 6, y(p - y0) + 4, l.replace('K%', '.000%'), 11, GREY, 'end')
    gx = [(a, b) for a, b in c['gx'] if 0 <= b - x0 <= w - 10]; k = math.ceil(len(gx) / 12)
    for i, (a, b) in enumerate(gx):
        if (len(gx) - 1 - i) % k == 0: s.t(x(b - x0), H - 10, a, 11, GREY, 'middle')
    for z in sorted(c['serie'], key=lambda z: z['chi'] == 's'): s.path([(x(a), y(b)) for a, b in zip(z['x'], z['y'])], BLUE if z['chi'] == 's' else ORANGE, 1.9, '6,4' if z['tipo'] == 'eps' else None)
    E = sorted(((y(z['y'][-1]), z) for z in c['serie']), key=lambda q: q[0]); Y = [e[0] for e in E]
    for _ in range(60):
        for i in range(len(Y) - 1):
            if Y[i + 1] - Y[i] < 20: d = (20 - Y[i + 1] + Y[i]) / 2; Y[i] -= d; Y[i + 1] += d
    for q, (_, z) in zip(Y, E): t = I(z['et'].replace('Price', 'Prezzo')); s.rect(W - R + 5, q - 9, 103, 18, '#eaf1ff' if z['chi'] == 's' else '#fff0e6', 3); s.t(W - R + 8, q + 4, t, 10, '#0f55cc' if z['chi'] == 's' else '#d95f00', 'start', 600)
    d = D['data']; return f'<div class="h2">Rendimento</div><div class="sub">Variazione cumulata di prezzo e utili per azione, da {c["gx"][0][0] if len(c["gx"]) else ""} al {d.day} {list(MESE.values())[d.month - 1]} {d.year}.</div>'.replace(f'da {c["gx"][0][0]}', "dall'inizio della storia disponibile") + s.out() + f'<div class="leg"><span><i class="ln" style="background:#0f69ff"></i>{sig()}</span><span><i class="ln" style="background:#fe7100"></i>SPY:US</span><span class="g">Linea piena: prezzo. Linea tratteggiata: {D["sig"]}.</span></div>'


SCN = lambda n: 'Torna al fair value' if n.startswith('Back to fair') else f"Torna alla norma a {re.search(r'[0-9]+', n)[0]} anni" if n.startswith('Back to its') else "Resta dov'è"


@fg
def previsioni_quadro():
    p = D['prev']; m = D['mult']; y5 = re.search(r'\d+', p['kv'][2][0])[0]; q = p['quando'].split(); q = f'{MESE[q[0][:3]]} {q[1]}'
    k = lambda a, b, c, x='': f'<div style="padding:12px 8px 12px 12px"><div class="g" style="font-size:12.5px">{a}</div><div style="font-size:19px;line-height:27px" class="{x}">{b}</div><div class="g" style="font-size:12px;line-height:16px">{c}</div></div>'
    sc = lambda z, on: f'<div style="border:{"2px solid #fe7100" if on else "1px solid #dce1e8"};background:{"#fff6f0" if on else "#fff"};border-radius:9px;padding:9px 10px;display:flex;justify-content:space-between;font-size:13px;line-height:19px"><div><div style="font-weight:500">{SCN(z["nome"])}</div><div class="g">{m}: <span class="b">{I(z["da"])}× → {I(z["a"])}×</span></div></div><div style="text-align:right"><div class="{segno(z["r"])}" style="font-size:15px">{I(z["r"])}</div><div class="g">l\'anno</div></div></div>'
    v = p['kv']; sotto = 'below' in v[4][1]; su = num(v[0][1]) >= 0
    return ('<div class="h2">Che cosa indicano le previsioni?</div><div class="sub">Scenari di rendimento costruiti sulle stime degli analisti, e da dove verrebbe quel rendimento.</div>' + f'<div class="ban" style="background:{"#eef7f4" if su else "#fdeff2"}">' + (TUP if su else TDN) + f'<div class="t">{fr(p["tit"])}</div><div class="d">{fr(p["fr"])}</div></div>'
            '<div class="strip" style="grid-template-columns:repeat(5,1fr);margin-bottom:12px">' + k(f'Crescita {D["sig"]} attesa', I(v[0][1].split()[0]), f"consenso fino al {v[0][2].split()[-1]}") + k(f'{m} di fair value', I(v[1][1]), 'fair value FAST Graphs') + k(f'{m} normale a {y5} anni', I(v[2][1]), 'quanto ha pagato il mercato') + k(f'{m} di oggi', I(v[3][1]), I(v[3][2])) + k('Prezzo e fair value', I(v[4][1]).replace('below', 'sotto').replace('above', 'sopra'), I(v[4][2]).replace(' vs ', ' contro '), 'gr' if sotto else 'or')
            + f'</div><div class="ct">Prezzo e utili, dal FY{p["da_a"][0]} al FY{p["da_a"][1]}</div><div class="g" style="margin-bottom:8px">Dove potrebbe trovarsi il {m} a {q}</div><div class="grid3" style="gap:8px">' + ''.join(sc(z, i == 0) for i, z in enumerate(p['sc'])) + '</div>')


@fg
def previsioni():
    p = D['prev']; A, Z = (int(x) for x in p['da_a']); u0 = D['u_oggi']; yy = list(range(A, Z + 1)); E = {k: D['eps'][k] for k in yy}; W, H = 756, 430; s = S(W, H); L, R, T, B = 48, 112, 22, 320; M = [(D['pe'], RED), (p['n'], BLUE), (p['fv'], ORANGE)]; dentro = [(u, v) for u, v in zip(D['pu'], D['pv']) if u >= A - .01]
    m = max(max(E.values()) * max(z[0] for z in M), max(v for _, v in dentro)) * 1.03; st = passo(m, 5); ym = st * math.ceil(m / st); x = lambda u: L + (u - A) * (W - L - R) / (Z - A); y = lambda v: B - max(v, 0) * (B - T) / ym
    for i in range(int(ym / st + .5) + 1):
        v = i * st; s.line(L, y(v), x(Z), y(v), GRID, 1, '2,2')
        if v < ym: s.t(L - 6, y(v) - 3, D['valuta'], 10.5, GREY, 'end'); s.t(L - 6, y(v) + 9, nit(v, 0), 10.5, GREY, 'end')
    e0 = D['eps_oggi']; vicino = min(abs(u0 - k) for k in yy) < .06; pre = [(k, E[k]) for k in yy if k <= u0 + .06]; post = [(k, E[k]) for k in yy if k > u0 + .06]; mezzo = pre[-1:] if vicino else [(u0, e0)]
    q = lambda mm, P: [(x(u), y(e * mm)) for u, e in P]; full = pre + ([] if vicino else mezzo) + post; s.path(q(p['fv'], full) + [(x(Z), B), (x(A), B)], 'none', 0, fill=AREA, close=True)
    for k in yy: s.line(x(k), T, x(k), B, '#c9d3cf', .8, '2,2')
    for mm, c in M: o = 1 if c == ORANGE else .5; s.path(q(mm, pre + ([] if vicino else mezzo)), c, 1.6 if c == ORANGE else 1.3, o=o); s.path(q(mm, mezzo + post), c, 3, '8,3' if c == ORANGE else '3,2.2', o=o)
    s.line(x(u0), T, x(u0), B, INK, 1, '2,2'); s.t(x(u0), T - 7, 'Oggi', 12, GREY, 'middle'); s.path([(x(min(u, u0)), y(v)) for u, v in dentro], INK, 1.9); fine = num(re.search(r'[\d.,]+', p['et'].split('Ratio')[1])[0]) if p['et'] else E[Z] * p['fv']
    s.path([(x(u0), y(D['prezzo'])), (x(Z), y(fine))], ORANGE, 2.6, '9,3')
    for mm, c in M: [s.house(x(k), y(E[k] * mm), INK if c == ORANGE else GREY) for k in yy]
    s.dot(x(u0), y(D['prezzo']), 4.5, INK); s.dot(x(Z), y(fine), 5, ORANGE); K = sorted([[y(fine), 'f'], [y(E[Z] * p['n']), 'n'], [y(E[Z] * D['pe']), 'o']]); Y = [k[0] for k in K]
    for _ in range(80):
        for i in range(2):
            g = 27 if 'f' in (K[i][1], K[i + 1][1]) else 18
            if Y[i + 1] - Y[i] < g: d = (g - Y[i + 1] + Y[i]) / 2; Y[i] -= d; Y[i + 1] += d
    for yv, (_, k) in zip(Y, K):
        if k == 'f': s.rect(x(Z) + 8, yv - 17, 104, 34, '#fff3eb', 4); s.t(x(Z) + 13, yv - 3, 'Fair Value Ratio', 10.5, '#e46500', 'start', 600); s.t(x(Z) + 13, yv + 11, f'{px(fine)} · {nit(p["fv"])}x', 10.5, '#e46500', 'start', 600)
        else: mm, c = (p['n'], '#0f55cc') if k == 'n' else (D['pe'], '#c0395a'); s.t(x(Z) + 10, yv + 4, f'{px(p["sc"][1 if k == "n" else -1]["x"][4] - p["sc"][1 if k == "n" else -1]["x"][2])} · {nit(mm)}x', 10, c, 'start', 500)
    N = ['FY', D['sig'], 'Var./anno', 'Analisti', 'Dividendi']
    for i, n in enumerate(N):
        s.t(4, B + 20 + i * 18, n, 12, GREY, 'start', 600 if i in (1, 4) else 400)
        for r in p['tab']:
            k = 2000 + int(r[0][-2:])
            if A <= k <= Z: s.t(max(x(k), L + 34), B + 20 + i * 18, I(r[i]), 12, INK, 'middle', 600 if i in (1, 4) else 400)
    q_ = p['quando'].split(); mu = D['mult']
    return f'<div style="display:flex;gap:16px;align-items:center;margin-bottom:6px">{SEL()}<div class="g" style="font-size:13px">In evidenza: <span style="color:#e46500;font-weight:600">Torna al fair value</span>, {mu} {nit(p["fv"], 1)}× a {MESE[q_[0][:3]]} {q_[1]}</div></div>' + s.out() + f'<div class="leg"><span><i class="ln" style="background:#fe7100"></i>Fair Value Ratio</span><span><i class="ln" style="background:#141726"></i>Prezzo</span><span><i class="ln" style="background:#87b4ff"></i>{mu} normale</span><span><i class="ln" style="background:#f08ea3"></i>{mu} di oggi mantenuto</span></div>'


@fg
def da_dove_viene():
    p = D['prev']; m = re.search(r'by (\w+ \d{4})', p['sc'][0]['fr']); q = (m[1] if m else p['quando']).split();   # la data degli scenari, che puo' non essere quella del riquadro in alto
    fine = f'{MESE[q[0][:3]].capitalize()[:3]} {q[1]}'
    def w(z, on):
        a, u, dv, pe, e = z['x']; L = [0, a, a + u, a + u + dv, a + u + dv + pe]; m = max(max(sum(s_['x'][:i]) for i in range(1, 5)) for s_ in p['sc']) * 1.14; m = max(m, max(s_['x'][4] for s_ in p['sc']) * 1.14); s = S(220, 232); B = 196; y = lambda v: B - v * (B - 22) / m; X = [1, 46, 91, 136, 181]; bw = 36
        for i, (lo, hi, c) in enumerate([(0, a, INK), (L[1], L[2], AREA if u >= 0 else RED), (L[2], L[3], '#98fb98'), (L[3], L[4], RED), (0, e, INK)]):
            t, b = y(max(lo, hi)), y(min(lo, hi)); h = max(b - t, 3); s.rect(X[i], t if b - t >= 3 else b - 3, bw, h, c, 2); s.t(X[i] + bw / 2, (t if b - t >= 3 else b - 3) - 7, I(z['v'][i]), 9.6 if len(z['v'][i]) < 9 else 8.6, INK, 'middle', 600)
        s.line(0, B, 220, B, GRID)
        for i, l in enumerate(('Oggi', 'Utili', 'Divid.', D['mult'], fine)): s.t(X[i] + bw / 2, B + 16, l, 10, GREY, 'middle')
        t = {'T': f'Torna al fair value ({I(z["a"])}×)', 'B': f'Torna alla norma ({I(z["a"])}×)', 'S': f"Resta dov'è ({I(z['a'])}×)"}['T' if on else 'S' if z['nome'].startswith('Stays') else 'B']
        return f'<div class="card" style="padding:12px 9px;{"border:2px solid #fe7100;background:#fffaf6" if on else ""}"><div class="ct" style="font-size:14.5px">{t}</div><div class="g" style="font-size:12.5px">Rendimento totale</div><div class="big {segno(z["r"])}">{I(z["r"])} <small>l\'anno</small></div>{s.out()}</div>'
    g = I(p['kv'][0][1].split()[0]); return f'<div class="ct">Da dove viene questo rendimento</div><div class="g" style="margin-bottom:8px">Prezzo di oggi, contributo degli utili, dei dividendi e della variazione del {D["mult"]}, prezzo a {MESE[q[0][:3]]} {q[1]}. La piattaforma indica per tutti e tre i casi utili per azione in crescita {art("del", g)}{g} l\'anno.</div><div class="grid3">' + ''.join(w(z, i == 0) for i, z in enumerate(p['sc'])) + '</div>'


@fg
def domande_stime():
    A, B_, G, X_ = D['dom']; ends = lambda a, b: f'<div style="display:flex;justify-content:space-between;font-size:12px;color:#667085"><span>{a}</span><span>{b}</span></div>'
    c = lambda t, b, sm, p, rows, tx, g: f'<div class="card" style="display:flex;flex-direction:column"><div class="ct">{t}</div><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px"><div class="big">{b} <small>{sm}</small></div>{p}</div>{rows}<div class="p" style="font-size:13px;line-height:18px;margin-bottom:12px">{tx}</div><div style="margin-top:auto">{g}</div></div>'
    a = S(338, 30); w = 338 / 3 - 2; [a.rect(i * (w + 3), 8, w, 11, k, 5.5) for i, k in enumerate(('#f6bbc8', '#d19b00', '#bce3d7') if 33 <= num(A['big']) < 67 else ('#f6bbc8', '#f0dfae', '#20a37a') if num(A['big']) >= 67 else ('#e11d48', '#f0dfae', '#bce3d7'))]; a.rect(338 * num(A['big']) / 100 - 1.5, 2, 3, 23, INK)
    b = S(338, 66); f = lambda p: (4 + p[0] * 3.3, 2 + p[1] * .62); su = num(B_['big']) >= 0; cc = GREEN if su else ORANGE
    if D['rev']: P = D['rev']; b.path([f(p) for p in P], cc, 2); b.dot(*f(P[0]), 4, cc); b.dot(*f(P[-1]), 4, cc); y0, y1 = f(P[0])[1], f(P[-1])[1]; b.t(2, y0 - 12 if y0 > 24 else y0 + 18, I(B_['dopo'][0]), 11.5, INK, 'start', 500); yl = f(max((p for p in P if p[0] <= 88), key=lambda p: p[0]))[1]; piatta = y1 < 30 and abs(yl - y1) < 13; b.t(334 if piatta or y1 >= 30 else 300, y1 + 20 if piatta else y1 + 4 if y1 < 30 else y1 - 9, I(B_['dopo'][1]), 11.5, INK, 'end', 500)
    lo, hi = (num(z) for z in X_['big'].split('–')); md = num(X_['kv'][0][1]); d = S(338, 30); d.rect(0, 8, 338, 11, '#dce1e8', 5.5); d.rect(39, 8, 260, 11, BLUE, 5.5); d.rect(39 + (md - lo) * 260 / (hi - lo) - 1.5, 2, 3, 23, INK); v, e = num(G['big']), num(G['kv'][0][1]); mx = max(v, e, .1); nx = lambda t: t.split()[0]
    return ('<div class="ct" style="margin-bottom:8px">Domande frequenti sulle stime</div><div class="grid2">' + c('Quanto sono state accurate le stime?', nx(A['big']), '/100', gd(A['giud']), kvr(A['kv']), fr(A['fr']), a.out() + ends('Rischio alto', 'Rischio basso')) + c('Le stime salgono o scendono?', I(nx(B_['big'])), D['sig'] + ' stimato', gd(B_['giud']), kvr(B_['kv']), fr(B_['fr']), b.out() + ends('12 mesi fa', 'Oggi'))
            + c('La crescita è sostenuta dai ricavi?', I(nx(G['big'])), "l'anno, ricavi" if len(nx(G['big'])) < 5 else "l'anno", gd(G['giud']), kvr(G['kv']), fr(G['fr']), hbar('Ricavi', max(v, 0) / mx, BLUE, lw=42) + hbar(D['sig'], max(e, 0) / mx, GREEN, lw=42) + '<div style="height:5px"></div>' + ends('0%', nit(mx, 1) + '%')) + c('Quanto divergono gli analisti?', I(X_['big']), '', gd(X_['giud']), kvr(X_['kv']), fr(X_['fr']), d.out() + ends('Minimo', 'Massimo')) + '</div>')


def donut(vals, cx, cy, r, s, wd=26):
    a = -math.pi / 2; vals = [z for z in vals if z[0] > 0]; gap = .025 if len(vals) > 1 else .001
    for v, c in vals:
        b = a + 2 * math.pi * min(v, 99.99) / 100 - gap; P = lambda t, q: (cx + q * math.cos(t), cy + q * math.sin(t)); l = 1 if b - a > math.pi else 0; (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(a, r), P(b, r), P(b, r - wd), P(a, r - wd)
        s.a(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 {l} 1 {x2:.1f},{y2:.1f} L{x3:.1f},{y3:.1f} A{r - wd},{r - wd} 0 {l} 0 {x4:.1f},{y4:.1f} Z" fill="{c}"/>'); a = b + gap


@fg
def centro_stime():
    def c(t, m, v):
        s = S(150, 140); donut([(v[0], '#8b5cf6'), (v[1], GREEN), (v[2], RED)], 75, 70, 62, s); r = lambda n, x, col: f'<div class="row" style="font-size:14px"><span><i style="display:inline-block;width:9px;height:9px;border-radius:50%;background:{col};margin-right:6px"></i>{n}</span><span>{nit(x)}%</span></div>'
        return f'<div class="card"><div class="ct">{t}</div><div class="g" style="font-size:13px">Con un margine di errore del {m}%</div><div style="display:flex;align-items:center;gap:18px;margin-top:6px">{s.out()}<div style="flex:1">{r("Battuta", v[0], "#8b5cf6")}{r("Centrata", v[1], GREEN)}{r("Mancata", v[2], RED)}</div></div></div>'
    m = D['centro_m'] or ['10', '20']; return '<div class="grid2">' + c('Stime a un anno', m[0], D['centro'][0]) + c('Stime a due anni', m[1], D['centro'][1]) + '</div>'


@fg
def ultimo_trimestre():
    t = D['trim']; r = D['q_ric']; u = scala_usd(r); q = re.match(r'(Q\d) FY(\d+)', t['q']); K = t['carte']; eps = [z['act'] for z in D['tr'][D['sig'] if D['sig'] in D['tr'] else 'EPS']['r'] if z['act'] is not None][-8:]
    def c(k, v, f, ti):
        s = S(210, 128); m = max(max(v), .001); bw = 23; col = '#0f69ff'; giu = k['br'][0] in '-−'
        for i, x in enumerate(v): h = max(x, 0) / m * 62; s.col(i * 26.7, 104 - h, bw, h, BLUE if i == 7 else '#9bbffc' if i == 3 else '#cdd4df', 3); s.t(i * 26.7 + bw / 2, 99 if h > 14 else 104 - h - 3, f(x), 8.6, '#fff' if i == 7 and h > 14 else INK, 'middle', 500)
        x3, x7 = 3 * 26.7 + bw / 2, 7 * 26.7 + bw / 2; s.path([(x3, 104 - max(v[3], 0) / m * 62 - 3), (x3, 30), (x7, 30), (x7, 104 - max(v[7], 0) / m * 62 - 3)], BLUE, 1.6); punti = 'pts' in k['br']; s.rect((x3 + x7) / 2 - 32, 6, 64, 20, '#f7f9fc' if punti else '#ffe9d9' if giu else '#e0f1ec', 4, 'stroke="#dce1e8"' if punti else ''); s.t((x3 + x7) / 2, 20.5, I(k['br'].replace('pts', 'pt')), 12.5, INK if punti else '#d95f00' if giu else '#14805e', 'middle', 500); s.t(0, 122, k['da'], 11, GREY); s.t(210, 122, k['a'], 11, GREY, 'end')
        return f'<div class="card"><div class="ct" style="font-size:15px">{ti}</div><div class="big">{I(k["big"])}</div><div style="font-size:13px">{kvr(k["kv"]).replace("class=\"rd\"", "" if "pts" in k["br"] else "style=\"color:#d95f00\"")}</div><div style="height:8px"></div>{s.out()}</div>'
    ok = t['tit'].startswith('Beat on rev') and 'missed' not in t['tit']; mix = t['tit'].startswith('Mixed')
    return ('<div style="display:flex;justify-content:space-between"><div><div class="h2">Come sono andati gli ultimi risultati?</div><div class="sub">L\'ultimo trimestre contro un anno prima e contro le stime degli analisti.</div></div>' + f'<div class="g">{t["q"]}</div></div><div class="ban" style="background:{"#eef7f4" if ok else "#eff4ff" if mix else "#fdf3ea"}">' + (TUP if ok else TUP.replace('#20a37a', '#0f69ff') if mix else TDN) + f'<div class="t">{fr(t["tit"])}</div><div class="d">{fr(t["fr"])}</div></div><div class="grid3">'
            + c(K[0], r, lambda x: nit(x / u[0], 2 if max(r) / u[0] < 100 else 0), 'Ricavi') + c(K[1], eps, lambda x: nit(x), D['sig'] + ' rettificato') + c(K[2], D['q_mar'], lambda x: nit(x, 1), 'Margine netto, 12 mesi') + '</div>')


@fg
def sorprese():
    def c(on, nome):
        z = D['tr'][on]; e = [r['est'] for r in z['r']]; a = [r['act'] for r in z['r']]; n = len(e); lo, hi, st = scala(e + [v for v in a if v is not None], 4, False); s = S(338, 170); x = lambda i: 14 + i * 310 / (n - 1); y = lambda v: 136 - (v - lo) * 112 / (hi - lo)
        for v in (lo, (lo + hi) / 2, hi): s.line(0, y(v), 338, y(v), GRID, 1, '2,2')
        s.path([(x(i), y(v)) for i, v in enumerate(e)], GRID, 1.5); f = lambda v: nit(v, 2 if abs(v) < 100 else 0)
        for i, v in enumerate(e): s.dot(x(i), y(v), 4.8, '#fff' if a[i] is not None else '#cdd4df', GREY, 1.8)
        for i, v in enumerate(a):
            if v is None: s.t(x(i), y(e[i]) - 9, f(e[i]), 9.2, GREY, 'middle')
            else: s.dot(x(i), y(v), 4.8, {'Beat': '#8b5cf6', 'Hit': GREEN}.get(z['r'][i]['e'], RED)); s.t(x(i), y(max(v, e[i])) - 9, f(v), 9.2, INK, 'middle', 500)
        s.t(0, 162, z['da'], 11, GREY); s.t(338, 162, z['a'], 11, GREY, 'end'); k = re.match(r'(\d+) of (\d+)', z['big']); seg = '<div class="seg">' + ''.join(f'<span class="{"on" if q == nome else ""}">{q}</span>' for q in (D['sig'], 'Ricavi')) + '</div>'
        mi = z['miss']; mi = f"nessuna in {re.search('[0-9]+', mi)[0]} trimestri" if mi.startswith('None') else mi
        return f'<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><div class="ct">Storico contro le stime</div>{seg}</div><div class="big">{k[1]} su {k[2]} <small>stime battute o centrate</small></div><div style="font-size:13.5px">{kv("Sorpresa media", I(z["media"]), segno(z["media"])) + kv("Ultima mancata", mi)}</div>{s.out()}</div>'
    def k(t, b, d):
        m = re.match(r'(\S+) vs (.*)', d); q = m[2].replace('3 months ago', '3 mesi fa'); q = 'sul ' + q if q.startswith('FY') else 'su ' + q
        return f'<div><div class="g" style="font-size:13px">{et(t)}</div><div style="font-size:20px;line-height:28px">{I(b)}</div><div class="g" style="font-size:12.5px"><span class="{segno(m[1])}">{I(m[1])}</span> {q}</div></div>'
    e = D['sig'] if D['sig'] in D['tr'] else 'EPS'; r = next(q for q in D['tr'] if q != e)
    return ('<div class="grid2">' + c(e, D['sig']) + c(r, 'Ricavi') + '</div><div class="leg"><span><i class="dt" style="background:#8b5cf6"></i>Battuta</span><span><i class="dt" style="background:#20a37a"></i>Centrata</span><span><i class="dt" style="background:#e11d48"></i>Mancata</span><span><i class="dt" style="border:2px solid #667085;background:#fff"></i>Stima mediana</span><span class="g">Valori per azione, ' + VAL.get(D['valuta'], D['valuta']).replace('di ', 'in ') + '</span></div>'
            f'<div class="ct" style="margin-top:12px">Stime annuali di {D["sig"]}</div><div class="g" style="margin-bottom:8px">Ultimo dato effettivo e consenso degli analisti per esercizio</div><div class="strip" style="grid-template-columns:repeat({len(D["stime_anno"])},1fr)">' + ''.join(k(*z) for z in D['stime_anno']) + '</div>')


@fg
def numeri_chiave():
    r = lambda a, b, bd=1: f'<div style="display:flex;justify-content:space-between;align-items:center;padding:5px 0;{"border-bottom:1px solid #dce1e8;" if bd else ""}font-size:13px"><span style="display:flex;align-items:center;gap:5px;color:#30374b">{et(a)}<span class="i" style="opacity:.55"></span></span><span style="font-weight:500">{et(b)}</span></div>'
    N = D['num']; hd = lambda g: f'<div style="display:flex;justify-content:space-between;align-items:baseline"><div class="ct" style="font-size:15px">{et(g)}</div><span class="g" style="font-size:12px">{et(N[g]["sub"])}</span></div>'; c = lambda g: f'<div class="card nk" style="padding:13px 14px">{hd(g)}' + ''.join(r(a, b) for a, b in N[g]['kv']) + '</div>' if g in N else ''
    fila = lambda g, k: f'<div class="card" style="padding:13px 14px;margin-top:10px">{hd(g)}<div style="display:grid;grid-template-columns:repeat({k},1fr);gap:0 28px">' + ''.join(r(a, b, 0) for a, b in N[g]['kv']) + '</div></div>' if g in N else ''; cl = lambda *g: '<div style="display:flex;flex-direction:column;gap:10px">' + ''.join(c(x) for x in g) + '</div>'
    return '<style>.nk>div:last-child{border:0!important}</style><div class="h2">I numeri chiave che contano</div><div class="sub">Dimensione, valutazione, crescita, redditività' + (', solidità finanziaria e dividendi' if 'Dividends' in N else ' e solidità finanziaria') + ' in un solo posto.</div><div class="grid2" style="gap:10px;align-items:start">' + cl('Price and size', 'Profitability') + cl('Valuation', 'Financial strength') + '</div>' + fila('Growth', 3) + fila('Dividends', 2)


VH, HI_, ME, LOW, VL = '#1ac06e', '#82df8c', '#fcd332', '#f08528', '#f06560'
banda = lambda v: VH if v >= 80 else HI_ if v >= 60 else ME if v >= 40 else LOW if v >= 20 else VL
PK = (('Predictability', 'Prevedibilità'), ('Financial strength', 'Solidità'), ('Cash flow', 'Cassa'), ('Profitability', 'Redditività'), ('Growth', 'Crescita'))


@fg
def punteggi():
    p = {b: int(D['punt'][a]) for a, b in PK}; F = D['fg']; cb = lambda n, v: LOW if n == 'Solidità' and v < 40 else VH if v >= 80 else HI_ if v >= 60.5 else ME if v >= 40 else LOW if v >= 20 else VL
    b = lambda n, v: f'<div style="display:flex;align-items:center;gap:10px;margin:7px 0"><span style="width:118px;font-weight:500">{n}</span><div class="trk" style="height:10px;background:#cdd4df"><i style="width:{v}%;background:{cb(n, v)}"></i></div><span style="width:52px;text-align:right"><b style="font-weight:600">{v}</b> <span class="g">/100</span></span></div>'
    l = f'<div class="card"><div class="ct">Dove guida e dove resta indietro</div><div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:8px"><span style="font-size:15px;font-weight:500">Punteggio FAST Graphs</span><span><b style="font-size:22px;font-weight:600">{F}</b> <span class="g">/100</span></span></div><div class="trk" style="flex:none;height:13px;background:#cdd4df;margin:4px 0 10px"><i style="width:{F}%;background:{cb("", F)}"></i></div><hr>' + ''.join(b(n, p[n]) for _, n in PK) + f'<div class="p" style="font-size:13px;line-height:18px">Sono i punteggi compositi di {sig()}, su una scala da zero a 100.</div><hr><div style="font-weight:500">Che cos\'è il punteggio FAST Graphs</div><div class="g" style="font-size:13px;line-height:18px">È un sistema di classificazione proprietario: confronta la società con quelle simili, con il mercato intero e con la sua stessa storia.</div></div>'
    s = S(336, 268); cx, cy, R = 172, 140, 98; [s.dot(cx, cy, R * r / 100, c) for r, c in ((100, '#a9d8c0'), (80, '#cfe9c6'), (60, '#f4e7b0'), (40, '#f1cdb0'), (20, '#dcb6c8'))]; V = [(n, p[n]) for n in ('Redditività', 'Cassa', 'Solidità', 'Crescita', 'Prevedibilità')]; pt = lambda i, v: (cx + R * v / 100 * math.sin(2 * math.pi * i / 5), cy - R * v / 100 * math.cos(2 * math.pi * i / 5))
    for i in range(5): s.line(cx, cy, *pt(i, 100), '#fff', 1)
    s.path([pt(i, v) for i, (n, v) in enumerate(V)], BLUE, 2, fill='#0f69ff33', close=True)
    for i, (n, v) in enumerate(V): s.dot(*pt(i, v), 3, BLUE); lx, ly = pt(i, 113); (s.t(42, ly - 4, n, 12, INK, 'middle', 500) if i == 4 else s.t(lx - 2, ly + 4, n, 12, INK, 'start', 500) if i == 1 else s.t(lx, ly + (-2 if i == 0 else 6), n, 12, INK, ['middle', '', 'start', 'end'][i], 500))
    return f'<div class="h2">Come {sig()} si confronta con società simili</div><div class="sub">Punteggio, valutazione e rendimenti accanto a quelli di società della stessa attività.</div><div class="ban" style="background:#eff4ff">{BARS}<div class="t">{fr(D["punt_tit"])}</div><div class="d">{fr(D["punt_fr"])}</div></div><div class="grid2">{l}<div class="card"><div class="ct">Composizione del punteggio</div><div class="g" style="font-size:13px">Più vicino al bordo, più alto il punteggio.</div>{s.out()}</div></div>'


@fg
def mappa():
    K = {'very-low': VL, 'low': LOW, 'medium': ME, 'high': HI_, 'very-high': VH}; W, H = 724, 364; s = S(W, H); L, R, T, B = 52, 20, 30, 318; x = lambda v: L + v * (W - L - R) / 100; y = lambda v: B - v * (B - T) / 100; io = D['mappa_io']
    for v in (0, 25, 50, 75, 100): s.t(x(v), B + 18, str(v), 12, GREY, 'middle'); s.line(x(v), B, x(v), B + 4, GRID); (s.t(L - 10, y(v) + 4, str(v), 12, GREY, 'end'), s.line(L - 5, y(v), L, y(v), GRID)) if v else 0
    s.line(x(50), T, x(50), B, '#aab3c2', 1, '2,2'); s.line(L, y(50), W - R, y(50), '#aab3c2', 1, '2,2')
    for i, (g, p, f, c, k) in enumerate(D['mappa']):
        if i != io: s.a(f'<circle cx="{x(g):.1f}" cy="{y(p):.1f}" r="{5 + c * .135:.1f}" fill="{K.get(k, GREY)}" fill-opacity=".7" stroke="{K.get(k, GREY)}"/>')
    g, p, f, c, k = D['mappa'][io]; gx, gy = x(g), y(p); q = 9 + c * .12; s.a(f'<path d="M{gx - q:.1f},{gy - q * .86:.1f} L{gx + q:.1f},{gy - q * .86:.1f} L{gx:.1f},{gy + q * .95:.1f} Z" fill="{K.get(k, GREY)}" stroke="{INK}" stroke-width="2"/>'); s.tag(gx, gy - q - 11, sig(), 11.5, INK, 600, '#fff', GRID, 'middle')
    tg = lambda a, b, t, bg, c_, an: s.tag(a, b, t, 11, c_, 600, bg, None, an); tg(x(1), T - 14, 'Crescita più lenta, più redditizie', '#ffe9d9', '#d95f00', 'start'); tg(x(99), T - 14, 'Crescita più rapida, più redditizie', '#e0f1ec', '#14805e', 'end'); tg(x(1), B + 35, 'Crescita più lenta, meno redditizie', '#fbe0e6', '#d61a44', 'start'); tg(x(99), B + 35, 'Crescita più rapida, meno redditizie', '#ffe9d9', '#d95f00', 'end')
    s.t(x(50), B + 38, 'Crescita', 11.5, GREY, 'middle', 500); s.a(f'<text x="14" y="{y(50):.0f}" font-size="11.5" fill="{GREY}" font-weight="500" text-anchor="middle" transform="rotate(-90 14 {y(50):.0f})">Redditività</text>'); d = lambda c_: f'<i class="dt" style="background:{c_}"></i>'
    return f'<div class="card"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px"><div class="ct">{sig()} e altre {D["mappa_n"] - 1} società simili</div><div class="seg"><span class="on">Società simili</span><span class="g">Tutto il mercato</span></div></div>' + s.out() + f'<div class="leg"><span>▼ {sig()}</span><span><span class="g">Dimensione:</span> generazione di cassa</span><span><span class="g">Colore:</span> solidità finanziaria</span><span>{d(VL)}molto debole</span><span>{d(LOW)}debole</span><span>{d(ME)}media</span><span>{d(HI_)}buona</span><span>{d(VH)}forte</span></div></div>'


# ---------- bilanci
RV, AN, GI, OM, CO = '#119be1', '#ffb82b', '#168260', '#ab79fe', '#f6914b'
tab = lambda k: [num(v) for v in D['tab'][k]] if k in D['tab'] else None
lg = lambda *z: '<div class="leg">' + ''.join(f'<span><i class="{c}" style="background:{k}"></i>{t}</span>' for t, k, c in z) + '</div>'
two = lambda a, b, w='1fr 1fr': f'<div style="display:grid;grid-template-columns:{w};margin-top:14px"><div style="padding-right:16px;border-right:1px solid #dce1e8">{a}</div><div style="padding-left:16px">{b}</div></div>'
SUB = {'adjusted net margin': 'margine netto rettificato', 'cash conversion': 'conversione in cassa', 'net debt / EBITDA': 'debito netto su EBITDA', 'ROIC': 'ROIC', 'adjusted FFO margin': 'margine FFO rettificato'}
SUB2 = {'free cash flow ÷ adjusted net income, 5 years': '5 anni', 'net debt ÷ EBITDA, last 12 months': 'ultimi 12 mesi', 'average return on invested capital, 5 years': 'media di 5 anni'}


def head(t, k):
    z = D['fin4'][k]; m = re.match(r'(\S+) (.*)', z['big'].replace('No net debt', 'Nessun debito netto')); q = re.fullmatch(r'cash is ([\d.]+)× its debt', z['sub']); sub = f'la cassa è {I(q[1])} volte il debito' if q else SUB2.get(z['sub'], z['sub'])
    return f'<div style="display:grid;grid-template-columns:1fr 250px;gap:20px"><div><div class="h2" style="font-size:18px;font-weight:500">{t}</div><div class="g">{fr(z["fr"])}</div></div><div style="text-align:right"><div class="big" style="font-size:22px"><span style="font-weight:600">{I(m[1])}</span> <small>{SUB.get(m[2], m[2])}</small></div>{gd(z["giud"])} <span class="g" style="font-size:12.5px">{sub}</span></div></div>'


def cols(W, H, ser, colr, fmt, wd=30, gap=2, dentro=False, base=24, fin=None):
    s = S(W, H); lo = min(0, min(v for z in ser for v in z if v is not None)); m = max(v for z in ser for v in z if v is not None); n = len(ser[0]); pw = W / n; k_ = (H - base - 20) / ((m - lo) or 1); Z = H - base + lo * k_
    def b(x, v, w, c, r=3): (s.col(x, Z - v * k_, w, v * k_, c, r) if v >= 0 else s.cold(x, Z, w, -v * k_, c, r))
    for i in range(n):
        c = pw * (i + .5)
        if dentro:
            v = ser[0][i]; b(c - wd / 2, v, wd, colr[0]); s.t(c, Z - v * k_ - 6, fmt(v), 11, INK, 'middle', 500); v = ser[1][i]
            if v is not None: b(c - wd * .21, v, wd * .42, colr[1], 2); h = v * k_; intero = wd * .42 < 26 and h > 24 and len((fin or fmt)(v)) > 3; s.t(c, Z - max(h, 0) - 4, (fin or fmt)(v), 9.5, '#fff', 'middle', 600) if not intero else s.a(f'<text x="{c + 3.2:.1f}" y="{Z - h / 2:.1f}" transform="rotate(-90 {c + 3.2:.1f} {Z - h / 2:.1f})" font-size="9.5" fill="#fff" text-anchor="middle" font-weight="600">{(fin or fmt)(v)}</text>')
        else:
            t = len(ser) * wd + (len(ser) - 1) * gap
            for j, z in enumerate(ser): X = c - t / 2 + j * (wd + gap); b(X, z[i], wd, colr[j]); s.t(X + wd / 2, Z - max(z[i], 0) * k_ - 5, fmt(z[i]), 10.5 if len(ser) == 1 else 9.5, INK, 'middle', 500)
        s.t(c, H - 6, D['fy'][i], 11, GREY, 'middle')
    if lo < 0: s.line(0, Z, W, Z, '#aab3c2')
    return s.out()


@fg
def quanto_guadagna():
    r, u_ = tab('Revenue'), tab('Adjusted net income') or tab(next(k for k in D['tab'] if k.startswith('Adjusted'))); u = scala_usd(r); f = lambda v: dec(v, u)
    a = f'<div class="ct">L\'attività cresce?</div><div class="g" style="min-height:40px">Ricavi, con l\'utile netto rettificato disegnato dentro ogni barra. {unita(u)}.</div>' + cols(340, 236, [r, u_], [RV, AN], lambda v: S0() + f(v), 46, dentro=True, fin=f) + lg(('Ricavi', RV, ''), ('Utile netto rettificato', AN, ''))
    g, o, n = ([100 * D['w'][y][k][0] / D['w'][y]['Revenue'][0] for y in D['fy']] for k in ('Gross income', 'Operating income', 'Adjusted net income')) if all(k in D['w'][D['fy'][0]] for k in ('Gross income', 'Operating income')) else (None, [num(v) for v in D['tab']['Operating margin']], [num(v) for v in D['tab']['Adjusted net margin']])
    P = [(c, z, t) for c, z, t in ((GI, g, 'Lordo'), (OM, o, 'Operativo'), (AN, n, 'Netto rettificato')) if z]; al = [v for _, z, _ in P for v in z]; lo, hi, st = scala(al, 5, min(al) < 25); hi = max(hi, max(al) + .08 * (hi - lo)); s = S(340, 236); L, T, B = 36, 10, 206; x = lambda i: L + 16 + i * (340 - L - 42) / (len(D['fy']) - 1); y = lambda v: B - (v - lo) * (B - T) / (hi - lo); v = lo
    while v <= hi + 1e-9: s.line(L, y(v), 330, y(v), GRID, 1, '2,2'); s.t(L - 6, y(v) + 4, nit(v, 0) + '%', 11, GREY, 'end'); v += st
    for c, z, _ in P: s.path([(x(i), y(v)) for i, v in enumerate(z)], c, 2.2)
    for i in range(len(D['fy'])):   # etichette sopra o sotto il punto, senza sovrapporsi
        q = sorted(((z[i], c) for c, z, _ in P), reverse=True)
        for j, (v, c) in enumerate(q):
            up = q[j - 1][0] if j else 1e9; dn = q[j + 1][0] if j + 1 < len(q) else -1e9; su = y(v) - y(up) > 26 or j == 0; su = su if not (j == len(q) - 1 and len(q) > 1 and y(v) - y(up) < 30) else False
            pag = D['w'][D['fy'][i]].get({GI: 'Gross income', OM: 'Operating income', AN: 'Adjusted net income'}[c], (0, ''))[1]   # la percentuale stampata nella pagina, non il rapporto ricalcolato
            s.dot(x(i), y(v), 3.8, c, '#fff', 1.5); s.t(x(i), y(v) + (-9 if su else 17), I(pag) if pag else nit(v, 0) + '%', 10, INK, 'middle', 500)
    for i, k in enumerate(D['fy']): s.t(x(i), 230, k, 11, GREY, 'middle')
    b = '<div class="ct">I margini migliorano?</div><div class="g" style="min-height:40px">Margine lordo, operativo e netto rettificato, in percentuale dei ricavi.</div>' + s.out() + lg(*((t, c, 'dt') for c, _, t in P))
    return '<div class="card">' + head('Quanto guadagna la società?', 'guad') + two(a, b) + '</div>'


VOCI = ('Revenue', 'Cost of sales', 'Gross income', 'Operating expenses', 'Operating income', 'Taxes & other', 'Net income', 'Adjustments', 'Adjusted net income')


def anno_confronto():
    if C.get('anno_confronto'): return C['anno_confronto']
    f = lambda y: abs(D['w'][y]['Taxes & other'][0] - .2 * D['w'][y]['Operating income'][0]) / D['w'][y]['Revenue'][0] + abs(D['w'][y]['Adjustments'][0]) / D['w'][y]['Revenue'][0]; return max(D['fy'][:-1], key=f)


@fg
def dal_ricavo_all_utile():
    ya, yb = anno_confronto(), D['fy'][-1]; mx = max(D['w'][y]['Revenue'][0] for y in (ya, yb)) * 1.01; NO = ('Ricavi', 'Costo del venduto', 'Utile lordo', 'Spese operative', 'Utile operativo', 'Imposte e altro', 'Utile netto', 'Rettifiche', 'Utile netto rett.')
    def w(yr):
        z = {k: D['w'][yr][k] for k in VOCI}; r, g, o, n, an = (z[k][0] for k in ('Revenue', 'Gross income', 'Operating income', 'Net income', 'Adjusted net income')); lo = min(0, o, n, an); s = S(342, 226); L, R = 106, 58 if r / scala_usd([r])[0] < 10 else 66; x = lambda v: L + (v - lo) * (342 - L - R) / (mx - lo); pc = lambda k: I(re.sub(r'^-', '', z[k][1]) if k in ('Adjustments',) else ('+' + z[k][1][1:] if k == 'Taxes & other' and z[k][1].startswith('-') and num(z[k][1]) <= -1 else z[k][1])); u = scala_usd([r])
        Z = [(0, r, RV), (r, g, CO), (0, g, GI), (g, o, CO), (0, o, OM), (o, n, CO if n < o else GREEN), (0, n, AN), (n, an, CO), (0, an, AN)]
        for i, (a, b, c) in enumerate(Z):
            y = 6 + i * 24; bo = c in (RV, GI, OM, AN); s.t(L - 8, y + 12, NO[i], 10.8, INK if bo else GREY, 'end', 600 if bo else 400); s.rect(x(min(a, b)), y, max(abs(x(b) - x(a)), 1.2), 17, c, 1.5); s.t(342 - R + 8, y + 12, f'{S0()}{dec(r, u)} {u[2]}' if i == 0 else pc(VOCI[i]), 10.3, INK, 'start', 500 if bo else 400)
        s.line(x(0), 2, x(0), 222, '#4a5368'); return '<div class="seg" style="margin:4px 0 8px">' + ''.join(f'<span class="{"on" if k == yr else ""}">{k}</span>' for k in D['fy']) + '</div>' + s.out()
    return f'<div class="card"><div class="ct">Dai ricavi all\'utile netto rettificato</div><div class="g">Dove è andato ogni dollaro di ricavi, con le voci straordinarie riaggiunte. A destra, la quota sui ricavi. Le due viste mostrano {C.get("motivo_confronto") or "l&#39;anno più insolito per imposte e rettifiche"} ({ya}) e l\'ultimo esercizio ({yb}).</div>' + two(w(ya), w(yb)) + '</div>'


@fg
def utili_e_cassa():
    an, fc = tab('Adjusted net income'), tab('Free cash flow'); u = scala_usd(an + fc); O, Iv, Fi, Ch = (tab(k) for k in ('Operating cash flow', 'Investing cash flow', 'Financing cash flow', 'Net change in cash')); u2 = scala_usd(O + Iv + Fi)
    a = f'<div class="ct">Gli utili sono cassa vera?</div><div class="g" style="min-height:40px">Utile netto rettificato accanto al flusso di cassa libero, ogni anno. {unita(u)}.</div>' + cols(340, 264, [an, fc], [AN, GI], lambda v: dec(v, u), 28) + lg(('Utile netto rettificato', AN, ''), ('Flusso di cassa libero', GI, ''))
    s = S(340, 264); n = len(O); up_ = [sum(max(z[i], 0) for z in (O, Iv, Fi)) for i in range(n)]; dn_ = [sum(max(-z[i], 0) for z in (O, Iv, Fi)) for i in range(n)]; k = 212 / (max(up_) + max(dn_)); Z = 16 + max(up_) * k; x = lambda i: 40 + i * 264 / (n - 1)
    for i in range(n):
        up = dn = 0
        for z, c in ((Fi, '#e7807f'), (Iv, '#c95400'), (O, '#932a4a')):
            v = z[i] * k
            if v > 0: s.rect(x(i) - 21, Z - up - v, 42, v, c); up += v
            else: s.rect(x(i) - 21, Z + dn, 42, -v, c); dn -= v
        s.t(x(i), Z - up - 4, '+' + dec(up_[i], u2), 9.5, GREY, 'middle'); s.t(x(i), Z + dn + 11, '-' + dec(dn_[i], u2), 9.5, GREY, 'middle'); s.t(x(i), 258, D['fy'][i], 11, GREY, 'middle')
    s.line(6, Z, 334, Z, '#6b6aa8', 1); s.path([(x(i), Z - v * k) for i, v in enumerate(Ch)], '#28bdb4', 2); [s.dot(x(i), Z - v * k, 4.5, '#28bdb4', '#fff', 2.2) for i, v in enumerate(Ch)]
    b = f'<div class="ct">Da dove è venuta la cassa di ogni anno?</div><div class="g" style="min-height:40px">Sopra la linea le entrate, sotto le uscite. Il punto è la variazione di cassa. {unita(u2)}.</div>' + s.out() + lg(('Operativa', '#932a4a', ''), ('Investimenti', '#c95400', ''), ('Finanziamento', '#e7807f', ''), ('Variazione', '#28bdb4', 'dt'))
    return '<div class="card">' + head('I profitti diventano cassa?', 'cassa') + two(a, b) + '</div>'


def seghb(items, tot, H=18, cap=1.0): return f'<div style="display:flex;gap:2px;height:{H}px;border-radius:4px;overflow:hidden;margin:3px 0 5px;width:{100 * cap:.1f}%">' + ''.join(f'<div style="width:{100 * v / tot:.2f}%;background:{c}"></div>' for v, c in items) + '</div>'
def lr(c, n, v, p): return f'<div style="display:grid;grid-template-columns:1fr auto 42px;gap:6px;font-size:13px;line-height:20px"><span class="g"><i style="display:inline-block;width:9px;height:9px;border-radius:3px;background:{c};margin-right:6px"></i>{et(n)}</span><span class="b">{I(v)}</span><span class="g" style="text-align:right">{I(p)}</span></div>'
def lh(n, v, p, x=''): return f'<div style="display:grid;grid-template-columns:1fr auto 42px;gap:6px;font-size:12.5px;font-weight:600;line-height:19px" class="{x}"><span style="color:#141726">{n}</span><span>{I(v)}</span><span style="text-align:right">{I(p)}</span></div>'


CC = {'From operations': '#932a4a', 'Borrowed & raised': '#e7807f', 'Investments sold': '#c95400', 'Paid to shareholders & lenders': '#e7807f', 'Investments & acquisitions': '#c95400', 'Capital spending': '#f6914b', 'Currency & other': '#98a2b3'}


@fg
def entrate_uscite():
    def c(on):
        z = D['cassa'][on]; i, o = num(z['tin'][0]), num(z['tout'][0]); m = max(i, o); nv = num(z['net'][0]); sc = abs(num(z['sc'])); f = min(1, abs(nv) / sc); s = S(342, 22); s.rect(0, 2, 342, 17, '#dce1e8', 3); s.rect(171 if nv > 0 else 171 * (1 - f), 2, 171 * f, 17, '#28bdb4'); s.line(171, 0, 171, 21, '#4a5368'); g = lambda R: seghb([(num(b), CC.get(a, '#98a2b3')) for a, b, _ in R], sum(num(b) for _, b, _ in R), cap=(i if R is z['inn'] else o) / m); q = lambda R: ''.join(lr(CC.get(a, '#98a2b3'), a, b, p) for a, b, p in R)
        return '<div class="seg" style="margin-bottom:8px">' + ''.join(f'<span class="{"on" if k == on else ""}">{k}</span>' for k in ['5Y'] + D['fy']) + '</div>' + lh('Entrate di cassa', *z['tin']) + g(z['inn']) + q(z['inn']) + '<div style="height:8px"></div>' + lh('Uscite di cassa', *z['tout']) + g(z['out']) + q(z['out']) + '<hr>' + lh('Variazione netta della cassa', *z['net'], 'gr' if nv > 0 else 'rd') + s.out() + f'<div class="g" style="display:flex;justify-content:space-between;font-size:12px"><span>{I(z["sc"].replace("+", "-"))}</span><span>0</span><span>{I(z["sc"])}</span></div><div class="g" style="font-size:13px;margin-top:4px">{fr(z["fr"])}</div>'
    return '<div class="card"><div class="ct">Cassa in entrata e in uscita</div><div class="g">Che cosa è entrato, che cosa è uscito e di quanto è cambiata la cassa: i 5 anni insieme e l\'ultimo esercizio.</div>' + two(c('5Y'), c(D['fy'][-1])) + '</div>'


AS = {'Cash & short-term investments': '#0c3fb3', 'Other current assets': '#0f69ff', 'Property & other long-term assets': '#74a8ff', 'Goodwill & intangibles': '#ab79fe'}
LI = {'Debt': '#b3123a', 'Other liabilities': '#f78f95', 'Shareholders’ equity': '#20a37a'}


@fg
def bilancio():
    y = D['fy'][-1]; z = D['bil'][y]; T = num(z['att']); neg = num(z['l'][-1][1]) < 0; tl = num(z['pas'][0]) if neg else T; m = max(T, tl)
    l = lh('Attività', z['att'], '100%') + seghb([(num(b), AS[a]) for a, b, _ in z['a']], T, cap=T / m) + ''.join(lr(AS[a], a, b, p) for a, b, p in z['a']) + '<div style="height:12px"></div>' + (lh('Passività', *z['pas']) if neg else lh('Passività e patrimonio netto', z['att'], '100%')) + seghb([(num(b), LI[a]) for a, b, _ in z['l'] if num(b) > 0], tl, cap=tl / m) + ''.join(lr(LI[a], a, b, p) for a, b, p in z['l'])
    k = lambda t, p, b, d: f'<div style="margin-bottom:8px"><div style="display:flex;justify-content:space-between;gap:4px;align-items:start;min-height:54px"><span class="g" style="font-size:13px;line-height:18px">{t}</span>{p}</div><div style="font-size:18px;line-height:24px">{b}</div><div class="g" style="font-size:12.5px;line-height:17px">{d}</div></div>'; K = D['bil_k']; at = lambda s: I(s).replace('of assets', "dell'attivo"); i = K.index('How much is goodwill?') if 'How much is goodwill?' in K else None; j = len(K) - 1 - K[::-1].index('Shareholders’ equity'); e = K[j:]
    r = '<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">' + k('Cassa e investimenti a breve', gd(K[1], False), I(K[2]), 'Cassa e investimenti vendibili in fretta.') + k('Tutto il debito', '', I(K[K.index('All debt') + 1]), 'A breve e a lungo termine.') + (k("Quanto pesa l'avviamento?", gd(K[i + 1], False), at(K[i + 2]), 'Avviamento e intangibili, quasi tutti da acquisizioni.') if i is not None else '') + k('Patrimonio netto', gd(e[1], False), at(e[2]), I(e[3]) if len(e) > 3 else '') + '</div>'
    seg = '<div class="seg">' + ''.join(f'<span class="{"on" if q == y else ""}">{q}</span>' for q in D['fy']) + '</div>'
    return '<div class="card">' + head('Quanto è solido il bilancio?', 'bil') + f'<div style="display:flex;justify-content:space-between;align-items:end;margin-top:12px"><div><div class="ct">Che cosa possiede, e chi l\'ha pagato</div><div class="g">{fr(D["bil_fr"])}</div></div>{seg}</div>' + two(l, r, '1.02fr .98fr') + '</div>'


@fg
def bilancio_anni():
    s = S(724, len(D['fy']) * 62 + 4); L = 60; T = [max(num(b['att']), num(b['pas'][0]) if num(b['l'][-1][1]) < 0 else 0) for b in D['bil'].values()]; k = (724 - L - 64) / max(T); u = scala_usd(T)
    for i, (y, b) in enumerate(D['bil'].items()):
        Y = i * 62 + 16; e = b['l'][-1]; t = num(b['att']); neg = num(e[1]) < 0; pp = b['pas'][1] if neg else (nit(100 - num(e[2]), 0) + '%'); s.t(0, Y + 17, y, 13, INK, 'start', 600)
        s.t(L, Y - 4, f"Attivo {I(b['att'])} · passività {I(pp)}, " + (f'patrimonio netto negativo per {I(e[1]).lstrip("-")}' if neg else f"patrimonio netto {I(e[2])} dell'attivo"), 11, GREY)
        for q, P, c in ((0, b['a'], AS), (18, b['l'], LI)):
            X = L
            for a, v, _ in P:
                v = num(v)
                if v <= 0: continue
                s.rect(X, Y + q, v * k - 1.5, 15, c[a], 1.5)
                if v * k > 34: s.t(X + v * k / 2, Y + q + 11.5, dec(v, u), 10, '#fff', 'middle', 500)
                X += v * k
        if neg: xa = L + t * k; s.line(xa, Y - 2, xa, Y + 37, INK, 1.2, '3,2'); s.t(xa + 6, Y + 11.5, "100% dell'attivo", 10, INK)
    NB = ('Cassa', 'Altre correnti', 'Altre a lungo termine', 'Avviamento e intangibili', 'Debito', 'Altre passività', 'Patrimonio netto'); return f'<div class="card"><div class="ct">Le stesse barre, anno per anno</div><div class="g" style="margin-bottom:8px">Sopra le attività, sotto chi le ha finanziate. {unita(u)}.</div>' + s.out() + lg(*((n, c, '') for n, c in zip(NB, [*AS.values(), *LI.values()]))) + '</div>'


@fg
def proprietari():
    W = 222; r = D['roic']; lo, hi, st = scala(r + [10], 4); roic = linec(W, 176, D['fy'], r, lo, hi, st, lambda v: nit(v, 0) + '%', '#8c6fe0', L=36, R=2, ref=(10, 'Soglia 10%', True), lbl=lambda v: nit(v, 1) + '%'); az = [num(v) for v in D['az']]; ua = scala_usd(az); FP = [z[0] for z in D['fps']]; dv = [z[1] for z in D['fps']]; ha = any(v for v in dv if v)
    sh = cols(W, 176, [az], ['#74a8ff'], lambda v: nit(v / ua[0], 2 if v / ua[0] < 1000 else 0), 34); fc = cols(W, 176, [FP, dv] if ha else [FP], ['#9cc8bc', '#168260'], lambda v: S0() + nit(v), 34 if not ha else 38, dentro=ha, fin=lambda v: nit(v)) if ha else cols(W, 176, [FP], ['#9cc8bc'], lambda v: S0() + nit(v), 34)
    c = lambda t, p, d, g, l: f'<div><div class="ct" style="font-size:15px">{t}</div>{p}<div class="g" style="font-size:12.5px;line-height:17px;min-height:70px;margin-top:4px">{d}</div>{g}{l}</div>'; P = D['prop3']; ffo = 'Funds' in P[2][0]; nome = 'FFO per azione' if ffo else 'Cassa libera per azione'
    return '<div class="card">' + head('Che cosa ottengono i proprietari?', 'prop') + '<div style="display:grid;grid-template-columns:repeat(3,222px);justify-content:space-between;margin-top:14px">' + c('Il capitale è usato bene?', gd(P[0][1]), fr(P[0][2]), roic, lg(('ROIC', '#8c6fe0', 'dt'))) + c('Numero di azioni', gd(P[1][1]), fr(P[1][2]) + f' {ua[1]} di azioni.', sh, lg(('Azioni', '#74a8ff', ''))) + c(nome, gd(P[2][1]), fr(P[2][2]), fc, lg((('Flusso di cassa libero' + ('' if ha else ' per azione')) if not ffo else 'FFO', '#9cc8bc', ''), *([('Dividendo', '#168260', '')] if ha else []))) + '</div></div>'


@fg
def letture():
    F = [w for w in D['fin']]
    if len(F) > 11: F = [w for w in F if w['k'] in ('MAX', '15Y', '12Y', '10Y', '8Y', '7Y', '6Y', '5Y', '4Y', '3Y', '2Y', '1Y')][:12]
    e = D['eps_oggi']; rp = C.get('fair_value'); W, H = 724, 298; s = S(W, H); L, R, T, B = 48, 118, 16, 274; al = [w[k] * e for w in F for k in ('fv', 'n')] + [D['prezzo'], rp or 0]; st = passo(max(al) * 1.05, 5); m = st * math.ceil(max(al) * 1.05 / st); y = lambda v: B - v * (B - T) / m; pw = (W - L - R) / len(F); bw = min(21, pw / 2 - 3)
    for i in range(int(m / st + .5) + 1): s.line(L, y(i * st), W - R, y(i * st), GRID, 1, '2,2'); s.t(L - 6, y(i * st) + 4, S0() + nit(i * st, 0), 11, GREY, 'end')
    vic = lambda q: any(-16 < y(q) - y(v) < 6 for v in (D['prezzo'], rp or -1e9))
    for i, w in enumerate(F):
        c = L + pw * (i + .5)
        for v, x, cc in ((w['fv'] * e, c - bw - 1, ORANGE), (w['n'] * e, c + 1, BLUE)): s.col(x, y(v), bw, B - y(v), cc); dn = vic(v + 10 * m / (B - T)); s.t(x + bw / 2, y(v) + 30 if dn else y(v) - 4, nit(v, 0), 9.8, '#fff' if dn else INK, 'middle', 700 if dn else 500)
        s.t(c, B + 17, w['k'], 11.5, GREY, 'middle')
    K = [[y(D['prezzo']), f'Prezzo {px(D["prezzo"])}', INK, '#f1f4f9']] + ([[y(rp), f'Report {S0()}{nit(rp, 0)}', RED, '#fdeaee']] if rp else []); K.sort(); Y = [k[0] for k in K]
    if len(Y) == 2 and Y[1] - Y[0] < 22: d = (22 - Y[1] + Y[0]) / 2; Y = [Y[0] - d, Y[1] + d]
    for q, (v, t, cc, bg) in zip(Y, K): s.line(L, v, W - R + 4, v, cc, 1.6, '5,3'); s.rect(W - R + 8, q - 10, 108, 20, bg, 4); s.t(W - R + 14, q + 4, t, 11.5, cc, 'start', 600)
    return f'<div class="card"><div class="ct">Quanto varrebbe {sig()} con ogni multiplo della pagina</div><div class="g" style="margin-bottom:8px">Utile combinato di {px(e)} per azione moltiplicato per i due multipli che la piattaforma calcola in ciascuna finestra.</div>' + s.out() + lg(('Fair Value Ratio', ORANGE, ''), (D['mult'] + ' normale', BLUE, '')) + '</div>'
