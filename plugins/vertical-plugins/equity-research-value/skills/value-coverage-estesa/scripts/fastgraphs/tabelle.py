"""Le tabelle della sezione FAST Graphs, gia' in italiano, nel formato [[T titolo]] / tabella markdown / [[N nota]].
I campi «DA COMPLETARE» chiedono un confronto con il bilancio, il modello o il report: vanno riempiti, mai lasciati."""
import re
from dati import num
from stile import nit

DC = 'DA COMPLETARE'
ME = lambda s: s.replace('-', '−')


def pc(v, d=1): return '–' if v is None else ME(nit(v, d, True)) + '%'
def us(v, s0='$', d=2): return '–' if v is None else f'({s0}{nit(-v, d)})' if v < 0 else f'{s0}{nit(v, d)}'
def x1(v): return '–' if v is None else nit(v, 1) + 'x'
def riga(*c): return '| ' + ' | '.join(str(x) for x in c) + ' |'
def tav(tit, H, R, nota): return f'[[T {tit}]]\n\n' + '\n'.join([riga(*H), '|' + '---|' * len(H)] + [riga(*r) for r in R]) + f'\n\n[[N {nota}]]\n'


def scrivi(D, conf):
    s0 = '$' if D['valuta'] == 'USD' else D['valuta'] + ' '; nome = conf.get('nome') or D['nome']; O = []; e = D['sig']; US = lambda v: us(v, s0); F = 'Fonte: FAST Graphs'; mld = lambda v: v / 1e9
    corto = lambda n: re.sub(r',? (Inc\.?|Corporation|Corp\.?|Ltd\.?|plc|PLC|N\.?V\.?|S\.?A\.?|Co\.|Class [A-C]|ETF).*$', '', n).strip(' ,.')
    # 1 dati per azione
    sp = {a: (b, c) for a, b, c in D['sps']}; dv = dict(D['div']['serie']) if D['div'] else {}; y0 = D['anni'][0]; ult = D['anni'][-1]; R = []
    for k in D['anni'] + [ult + 1]:
        t = D['eps_tab'].get(k); st = k > ult; R.append((f'{k}E' if st else k, US(D['eps'].get(k)), DC, '–' if not t or t[1] == '--' else ME(re.sub(r'^(?=\d)', '+', t[1])), US(sp[k][0]) if k in sp else '–', pc(num(sp[k][1])) if k in sp and sp[k][1] else '–') + ((US(dv[k]) if k in dv else US(num(t[2])) if t and num(t[2]) is not None else '–',) if dv else ()) + (DC,))
    parole = {n: p for n, p in zip(range(5, 22), 'Cinque Sei Sette Otto Nove Dieci Undici Dodici Tredici Quattordici Quindici Sedici Diciassette Diciotto Diciannove Venti Ventuno'.split())}; na = ult - y0
    O.append(tav(f'{parole.get(na, na)} anni di dati per azione', ['Esercizio', f'{e}, FAST Graphs', f'{e}, bilancio', f'Variaz. {e}', 'Ricavi per azione', 'Variaz.'] + (['Dividendo'] if dv else []) + ['Che cosa altera il confronto'], R, f"Variazioni come indicate dalla piattaforma. Il dato del {y0} non compare nella tabella della pagina: è ricavato dalla linea del grafico. {F}, pagina Quick View; bilanci annuali."))
    # 2 finestre
    R = [(f'Massima, {na} anni' if w['k'] == 'MAX' else '1 anno' if w['k'] == '1Y' else w['k'][:-1] + ' anni', x1(w['fv']), x1(w['n']), 'in linea' if not num(w['v']) else ('−' if 'below' in w['v'] else '+') + re.match(r'[\d.]+%', w['v'])[0], pc(w['p']), 'n.s.' if w['eps'] is None else pc(w['eps']), 'n.s.' if w['sps'] is None else pc(w['sps'])) for w in D['fin']]
    O.append(tav('Le finestre della pagina', ['Finestra', f"{D['mult']} equo", f"{D['mult']} normale", f"{D['mult']} di oggi sulla norma", "Prezzo, all'anno", f"{e}, all'anno", "Ricavi per azione, all'anno"], R, f"{D['mult']} di oggi: {nit(D['pe'])} volte l'utile combinato di {US(D['eps_oggi'])}. n.s.: la piattaforma non indica un tasso significativo, di solito perché l'anno di partenza è in perdita. {F}, grafico principale della Quick View, una finestra alla volta."))
    # 3 rendimenti
    A = D['annui']; N = {'1Y': 'Ultimo anno', '3Y': 'Tre anni', '5Y': 'Cinque anni', '10Y': 'Dieci anni', '15Y': 'Quindici anni', '20Y': 'Venti anni'}; a, b = A['righe'][D['sigla']], A['righe'].get('SPY:US', ['--'] * 6); pt = lambda u, v: ME(nit(num(u) - num(v), 1, True)) if num(u) is not None and num(v) is not None else '–'
    O.append(tav('Rendimento annuo composto, dividendi reinvestiti', ['Orizzonte', nome, 'S&P 500, fondo SPY', 'Differenza, punti'], [(N[o], pc(num(u)), pc(num(v)), pt(u, v)) for o, u, v in zip(A['oriz'], a, b) if num(u) is not None], f'{F}, pagine Summary e Performance.'))
    # 4 stime
    T = D['prev']['tab']; H = [f'20{r[0][-2:]}' + ('E' if r[1].endswith('E') else '') for r in T]; rv = {k[2:4]: z for k, _, z in D['stime_anno']}
    O.append(tav('Le stime degli analisti e quelle di questo report', ['Utile per azione'] + H, [('Mediana degli analisti', *(US(num(r[1])) for r in T)), ('  variazione annua', *(pc(num(r[2])) for r in T)), ('  numero di analisti', *(r[3] for r in T)), ('  revisione negli ultimi tre mesi', *(pc(num(rv[r[0][-2:]].split()[0])) if '3 months' in rv.get(r[0][-2:], '') else '–' for r in T))] + ([('Dividendo per azione', *(US(num(r[4])) for r in T))] if dv else []) + [('Report, ' + s, *([DC] * len(T))) for s in conf.get('stati', ['scenario ottimista', 'scenario centrale', 'scenario pessimista', 'media ponderata'])], f'L\'utile per azione del report è quello del modello, diviso per le azioni medie diluite. {F}; modello del Task 3.'))
    # 5 scenari
    S = D['prev']['sc']; n_ = lambda z: 'Torna al fair value' if z['nome'].startswith('Back to fair') else "Resta dov'è" if z['nome'].startswith('Stays') else 'Torna alla norma a cinque anni'; g = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + s0 + nit(abs(v))
    O.append(tav('I tre scenari della piattaforma', ['Scenario', f"{D['mult']} finale", 'Contributo degli utili'] + (['Dividendi'] if dv else []) + [f"Contributo del {D['mult']}", 'Prezzo finale' if not dv else 'Prezzo e dividendi', 'Rendimento annuo'], [(n_(z), z['a'].replace('.', ',') + 'x', g(z['x'][1])) + ((g(z['x'][2]),) if dv else ()) + (g(z['x'][3]), US(z['x'][4]), pc(num(z['r']))) for z in S], f"Prezzo di partenza {US(D['prezzo'])}. {F}."))
    # 6 trimestri
    E, V = D['tr'][e if e in D['tr'] else 'EPS']['r'], next(v for k, v in D['tr'].items() if k not in (e, 'EPS'))['r']; Q0 = D['q8'][0]; R = []
    for i, (p, q) in enumerate(zip(E, V)):
        t, y = (Q0[0] - 1 + i) % 4 + 1, Q0[1] + (Q0[0] - 1 + i) // 4; f = p['act'] is None; R.append((f'Q{t} {y}' + ('E' if f else ''), US(p['est']), US(p['act']), '–' if f else pc(num(p['s'])), US(q['est']), US(q['act']), '–' if f else pc(num(q['s']))))
    ns = [r['n'] for r in E + V]; O.append(tav('Otto trimestri di risultati e quattro di stime', ['Trimestre', f'{e} stimato', f'{e} effettivo', 'Sorpresa', 'Ricavi per azione stimati', 'Effettivi', 'Sorpresa'], R, f'Mediane degli analisti. Fra {min(ns)} e {max(ns)} stime per trimestre.' + ('' if D['mese'] == 12 else f" I trimestri sono quelli dell'esercizio che si chiude a {['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'][D['mese'] - 1]}.") + f' {F}.'))
    # 7 dividendi di societa' simili
    if D['div']: O.append(tav('Dividendi di società simili secondo la piattaforma', ['Società', 'Anni di aumenti di fila', 'Rendimento'], [(nome, re.match(r'\d+', D['div']['giud'])[0] if re.match(r'\d+', D['div']['giud']) else '–', D['div']['kv'][0][1].replace('.', ','))] + [(corto(a), b.split()[0], c.replace('.', ',')) for a, _, b, c in D['div']['simili']], F + '.'))
    # 8 simili
    def rn(v): return 'in linea' if 'lose' in v else '–' if num(v) is None else ('−' if 'below' in v else '+') + re.match(r'[\d.]+%', v)[0]
    hd = any(num(r[6]) for r in D['simili']); O.append(tav('Società simili secondo la piattaforma', ['Società', 'Capitaliz.', f"{e}, 5 anni all'anno", D['mult'], 'Rispetto alla norma'] + (['Rendim. da dividendo'] if hd else []) + ['Rendim. 1 anno', 'Punteggio', 'Rendim. stimato 3 anni'], [(nome if r[0] == D['sigla'] else corto(r[1]), f'{s0}{nit(mld(num(r[2])))} mld', pc(num(r[3])), x1(num(r[4])), rn(r[5])) + ((nit(num(r[6]) or 0, 1) + '%',) if hd else ()) + (pc(num(r[7])), r[8], pc(num(r[9]))) for r in D['simili']], f'Il rendimento stimato è annuo e suppone il ritorno al multiplo equo. Non sono i comparabili usati per il fair value. {F}.'))
    # 9 cassa
    Y = D['fy']; K = ['5Y'] + Y; NV = [('From operations', 'Dalla gestione operativa', 1), ('Borrowed & raised', 'Debito e capitale raccolti', 1), ('Investments sold', 'Investimenti ceduti', 1), ('Paid to shareholders & lenders', 'Ad azionisti e creditori', -1), ('Investments & acquisitions', 'Investimenti e acquisizioni', -1), ('Capital spending', 'Investimenti in capitale fisso', -1), ('Currency & other', 'Cambi e altro', -1)]
    mx = max(num(D['cassa'][k]['tin'][0]) for k in Y); u, un = (1e9, 'mld') if mx >= 1e9 else (1e6, 'mln'); f2 = lambda v: '–' if v is None else ME(nit(v / u, 2 if u == 1e9 else 1)); R = []; alt = {a for k in K for a, _, _ in D['cassa'][k]['inn'] + D['cassa'][k]['out']} - {a for a, _, _ in NV}
    for a, t, s in NV + [(z, z, -1) for z in sorted(alt)]:
        v = [next((num(b) * (1 if q in D['cassa'][k]['inn'] else -1) for q in D['cassa'][k]['inn'] + D['cassa'][k]['out'] for b in [q[1]] if q[0] == a), None) for k in K]
        if any(z is not None for z in v): R.append((t, *(f2(z) for z in v)))
    R += [('Variazione della cassa', *(f2(num(D['cassa'][k]['net'][0])) for k in K)), ('Rimasti di ogni $100 entrati', *(ME(nit(num(D['cassa'][k]['net'][1]), 0 if abs(num(D['cassa'][k]['net'][1])) >= 1 else 1)) for k in K))]
    O.append(tav(f'Cassa in entrata e in uscita, {s0.strip()} {un}', ['Voce', '5 anni'] + ['20' + y[2:] for y in Y], R, f'La colonna dei cinque anni compensa le voci di segno opposto. {F}.'))
    # 10 bilanci
    NT = {'Revenue': 'Ricavi', 'Gross income': 'Utile lordo', 'Operating income': 'Utile operativo', 'Adjusted net income': 'Utile netto rettificato', 'Operating margin': 'Margine operativo', 'Adjusted net margin': 'Margine netto rettificato', 'Operating cash flow': 'Flusso di cassa operativo', 'Investing cash flow': 'Flusso di cassa da investimenti', 'Financing cash flow': 'Flusso di cassa da finanziamento', 'Net change in cash': 'Variazione della cassa', 'Free cash flow': 'Flusso di cassa libero', 'Free cash flow margin': 'Margine di cassa libera', 'Total assets': 'Totale attivo', 'Total liabilities': 'Totale passività', 'Total debt': 'Debito totale', 'Total equity': 'Patrimonio netto', 'Long-term debt to capital': 'Debito a lungo termine sul capitale', 'Return on equity': 'Ritorno sul patrimonio netto', 'Return on invested capital': 'Ritorno sul capitale investito'}
    mx = max(abs(num(v) or 0) for v in D['tab']['Revenue']); u, un = (1e9, 'mld') if mx >= 1e9 else (1e6, 'mln'); f3 = lambda v: '–' if num(v) is None else ME(v.replace('.', ',')) if '%' in v else ME(nit(num(v) / u, 2 if u == 1e9 else 1))
    O.append(tav(f'Cinque anni di bilanci secondo la piattaforma, {s0.strip()} {un}', ['Voce'] + ['20' + y[2:] for y in Y], [(NT.get(k, k), *(f3(x) for x in v)) for k, v in D['tab'].items() if k not in ('Investing cash flow', 'Financing cash flow', 'Net change in cash')], f'Il flusso di cassa libero è quello operativo meno gli investimenti in capitale fisso. {F}, vista Table dei bilanci.'))
    # 11 confronto con il report
    p = D['prev']; fz = D['num'].get('Valuation', {}).get('kv', []); fy = next((b for a, b in fz if 'yield' in a), '–').replace('.', ','); t = D['trim']['carte'][0]; gm = nit(100 * D['w'][Y[-1]]['Gross income'][0] / D['w'][Y[-1]]['Revenue'][0], 0) + '%' if 'Gross income' in D['w'][Y[-1]] else '–'; nd = dict(D['num'].get('Financial strength', {}).get('kv', [])).get('Net debt to EBITDA', '–').replace('×', 'x').replace('.', ',')
    R = [('Valore per azione', US(p['fvusd'])), ('Base del calcolo', US(D['eps_oggi'])), ('Multiplo pagato oggi', x1(D['pe'])), ('Multiplo ritenuto equo', x1(p['fv'])), (f"{e} nel {p['da_a'][1]}", US(D['eps'][int(p['da_a'][1])])), ('Rendimento annuo atteso', f"{p['sc'][0]['r'].lstrip('+').replace('.', ',')}, fino al {p['da_a'][1]}"), ('Rendimento della cassa', fy), (f"Crescita dei ricavi, {D['trim']['q'].replace('FY', '')}", t['kv'][0][1].replace('.', ',')), (f'Margine lordo 20{Y[-1][2:]}', gm), (f'ROIC 20{Y[-1][2:]}', nit(D['roic'][-1], 1) + '%'), ('Debito netto su EBITDA', nd)] + ([('Quota di cassa distribuita', D['div']['sic'][1])] if D['div'] else []) + [('Qualità', f"{D['fg']} su 100")]
    O.append(tav('Le stesse grandezze secondo FAST Graphs e secondo questo report', ['Grandezza', 'FAST Graphs', 'Questo report', 'Perché differiscono'], [(*r, DC, DC) for r in R], f'{F}; {D["ticker"]}_model.xlsx e {D["ticker"]}_valuation.xlsx.'))
    return '\n'.join(O)


SEZ = [('{n} in trenta secondi', ['trenta-secondi'], []), ('{a} anni di prezzi e di utili', ['grafico-storico', 'grafico-sommario'], ['anni di dati per azione']), ("Il multiplo equo cambia con l'anno di partenza", ['finestre'], ['Le finestre della pagina']), ('Valutazione normale, crescita e persistenza', ['valutazione-normale', 'ricavi-per-azione'], []), ('Quanto sono affidabili i dividendi', ['dividendi'], ['Dividendi di società simili']), ("Il prezzo nell'ultimo anno", ['settimane-52'], []),
       ('Il rendimento a confronto', ['rendimento-simili', 'rendimento-1-3', 'prezzo-e-utili', 'cumulato'], ['Rendimento annuo composto']), ('Che cosa indicano le previsioni', ['previsioni-quadro', 'previsioni', 'da-dove-viene'], ['Le stime degli analisti', 'I tre scenari']), ('Quanto sono affidabili le stime', ['domande-stime', 'centro-stime'], []), ("L'ultimo trimestre", ['ultimo-trimestre', 'sorprese'], ['Otto trimestri']), ('I numeri chiave', ['numeri-chiave'], []), ('Il punteggio e le società simili', ['punteggi', 'mappa'], ['Società simili']),
       ('I bilanci in figure', ['quanto-guadagna', 'dal-ricavo-all-utile', 'utili-e-cassa', 'entrate-uscite', 'bilancio', 'bilancio-anni', 'proprietari'], ['Cassa in entrata', 'Cinque anni di bilanci']), ('Che cosa aggiunge e che cosa non cambia', ['letture'], ['Le stesse grandezze'])]


def scheletro(tab, K, nome):
    """La sezione pronta da scrivere: titoli, figure e tabelle al loro posto, SCRIVERE dove va la prosa."""
    T = re.split(r'\n(?=\[\[T )', tab); parole = next(t for t in T if 'anni di dati per azione' in t).split('[[T ')[1].split(' anni')[0]; O = [f'# 18. {nome} nella Lettura di FAST Graphs', 'SCRIVERE: apertura in tre paragrafi.']
    for h, F, B in SEZ:
        F = [f for f in F if f in K]
        if not F: continue
        O.append('## ' + h.format(n=nome, a=parole))
        for f in F: O += [f'SCRIVERE: che cosa mostra e perché conta ({f}).', f'[[FIG fg-{f}]]']
        for b in B: O += [t.strip() for t in T if t.startswith('[[T ') and b in t.split(']]')[0]] + ['SCRIVERE: che cosa dice la tabella.']
    return '\n\n'.join(O) + '\n'
