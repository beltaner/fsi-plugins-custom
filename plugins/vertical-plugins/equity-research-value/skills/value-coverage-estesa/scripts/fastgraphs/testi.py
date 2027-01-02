"""Traduzione in italiano delle etichette e delle frasi della pagina FAST Graphs.

Le frasi note sono modelli: i numeri vengono dalla pagina, le parole da qui. Una frase o un'etichetta che non rientra
nei modelli finisce in MANCANTI: crea.py si ferma e la scrive in da_tradurre.json, da completare a mano. Non resta mai
testo inglese in una figura e non si inventa una traduzione.
"""
import re

MANCANTI, EXTRA, CTX = [], {}, {'mese': 12, 'sig': 'EPS', 'mult': 'P/E'}
SUF = {'K': ' mila', 'M': ' mln', 'B': ' mld'}


def I(s):
    """Numeri in formato italiano dentro qualunque testo: $1,234.5M -> $1.234,5 mln."""
    def f(m):
        i, d, u = m.group(1), m.group(2) or '', m.group(3)
        if u == 'T': return f"{float(i.replace(',', '') + d) * 1000:,.0f}".replace(',', '.') + ' mld'
        return i.replace(',', '.') + d.replace('.', ',') + SUF.get(u, '')
    return re.sub(r'(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?([KMBT]\b)?', f, (s or '').replace('−', '-')).replace('&', '&amp;').replace('&amp;amp;', '&amp;')


def art(p, n):
    """Articolo o preposizione davanti a un numero: del 18%, dell'8%, dello 0,6%."""
    m = re.search(r'\d+', n.replace('.', '')); k = int(m[0]) if m else 2; t = m[0] if m else '2'
    j = 1 if k in (1, 11) or t[0] == '8' or (len(t) in (5,) and t[:2] == '11') else 2 if k == 0 else 0
    return {'il': ('il ', "l'", 'lo '), 'del': ('del ', "dell'", 'dello '), 'al': ('al ', "all'", 'allo '), 'dal': ('dal ', "dall'", 'dallo ')}[p][j]


MESE = dict(zip('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()))
ORD = 'prima seconda terza quarta quinta sesta settima ottava nona decima undicesima dodicesima'.split()
TRI = ('primo', 'secondo', 'terzo', 'quarto')
mese = lambda s: re.sub(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b', lambda m: MESE[m[1]], s)
VOC = {'below': 'sotto', 'above': 'sopra', 'up': 'salita', 'down': 'scesa', 'grew': 'cresciuti', 'fell': 'scesi', 'rose': 'salito', 'raised': 'alzato', 'cut': 'tagliato', 'lowered': 'abbassato', 'behind': 'dietro', 'ahead of': 'davanti',
       'cash flow': 'cassa', 'profitability': 'redditività', 'financial strength': 'solidità finanziaria', 'predictability': 'prevedibilità', 'growth': 'crescita',
       'exceptional': 'eccezionale', 'strong': 'forte', 'good': 'buono', 'solid': 'solido', 'average': 'nella media', 'fair': 'discreto', 'weak': 'debole', 'poor': 'scarso', 'low': 'basso',
       'in the last 3 months': 'negli ultimi 3 mesi', '3 to 6 months ago': 'fra 3 e 6 mesi fa', '6 to 12 months ago': 'fra 6 e 12 mesi fa',
       'paid to shareholders & lenders': 'il pagamento ad azionisti e creditori', 'investments & acquisitions': 'quello per investimenti e acquisizioni', 'capital spending': "quello per gli investimenti in capitale fisso", 'debt repaid': 'il rimborso di debiti'}


def _rend(m):
    n, un, v, o, tot, w, sp = m.groups(); neg = v.startswith('-') or v.startswith('−'); v = I(v.lstrip('+-−')); per = '' if un == 'year' else " l'anno"
    quando = "Nell'ultimo anno" if un == 'year' else f'Negli ultimi {n.strip()} anni'; k = int(re.match(r'\d+', o)[0]); sp_ = I(sp.lstrip('+-−'))
    return f"{quando} {CTX['ticker']} ha {'perso' if neg else 'reso'} {art('il', v)}<span class=\"b\">{v}</span>{per}, {ORD[k - 1] if k <= 12 else str(k) + 'ª'} fra {tot} società simili e {VOC[w]} allo State Street SPDR S&amp;P 500 ETF, {'in perdita ' + art('del', sp_) if sp[0] in '-−' else art('al', sp_)}<span class=\"b\">{sp_}</span>."


def _trim(m):
    q, a, s, v, d, w, e = m.groups(); t = f"Nel {TRI[int(q) - 1]} trimestre {'' if CTX['mese'] == 12 else 'dell’esercizio '}{a} {s} ha {'aumentato' if v == 'grew' else 'ridotto'} i ricavi {art('del', I(d))}<b>{I(d)}</b> su un anno prima"
    return t.replace('’', "'") + (f" e ha {'battuto' if w == 'beat' else 'mancato'} le stime sugli utili {art('del', I(e))}<b>{I(e)}</b>." if e else '.')


def _lead(m):
    def f(t): v = [VOC.get(x.strip(), x) for x in re.split(r',| and ', t) if x.strip()]; return 'sulla ' + v[0] if len(v) == 1 else 'su ' + ', '.join(v[:-1]) + ' e ' + v[-1]
    a, b = m.group(1), m.group(2)
    return f"Guida {f(a)}" + (f", resta indietro {f(b)}." if b else '.')


N, X, U = r'([+-−]?\$?[\d.,]+%?)', r'([\d.,]+×)', r'([+-−]?\$[\d.,]+[KMBT]?)'
FRASI = [  # (modello inglese, italiano). {1} gruppo, {b1} in grassetto, {del1} con preposizione e grassetto, {w1} parola tradotta
    (rf'Revenue has grown every year for the last (\d+) years, {N} a year on average', "I ricavi sono saliti in ognuno degli ultimi {1} anni, in media {del2} l'anno."),
    (rf'Revenue has grown in (\d+) of the last (\d+) years, {N} a year on average', "I ricavi sono saliti in {1} degli ultimi {2} anni, in media {del3} l'anno."),
    (rf'Earnings per share have grown every year for the last (\d+) years, {N} a year on average', "Gli utili per azione sono saliti in ognuno degli ultimi {1} anni, in media {del2} l'anno."),
    (rf'Earnings per share have grown in (\d+) of the last (\d+) years, {N} a year on average', "Gli utili per azione sono saliti in {1} degli ultimi {2} anni, in media {del3} l'anno."),
    (rf'Revenue grew {N} a year over (\d+) years, but fell {N} last year', "I ricavi sono cresciuti {del1} l'anno in {2} anni, ma nell'ultimo anno sono scesi {del3}."),
    (rf'Earnings per share grew {N} a year over (\d+) years, but fell {N} last year', "Gli utili per azione sono cresciuti {del1} l'anno in {2} anni, ma nell'ultimo anno sono scesi {del3}."),
    (r"Returned to profit after a loss (\d+) years ago, so a growth rate isn['’]t meaningful", "È tornata in utile dopo una perdita di {1} anni fa: un tasso di crescita non avrebbe senso."),
    (r'Could pay off its debt quickly from its earnings', "Con i suoi utili potrebbe estinguere il debito in poco tempo."),
    (r'Has a comfortable cushion for bills due this year', "Ha un cuscinetto comodo per i pagamenti in scadenza nell'anno."),
    (r'Has a thinner cushion than most for bills due this year', "Ha un cuscinetto più sottile della media per i pagamenti in scadenza nell'anno."),
    (rf"\S+ trades at {X} (?:earnings|\w+), {N} (below|above) its FAST Graphs fair value of {X}, based on analysts['’] \w+ estimates for the next (\d+) years", "Tratta a {b1} gli utili, {il2} {w3} il fair value di FAST Graphs di {b4}, basato sulle stime degli analisti per i prossimi {5} anni."),
    (r'Sales per share are ([\d.,]+) times what they were in FY(\d+)', 'Sono {b1} volte quelli del FY{r2}.'),
    (r'They fell in (\d+) of (\d+) years, so demand moves with the cycle', 'Sono scesi in {1} anni su {2}, quindi la domanda segue il ciclo.'),
    (r'They (?:rose|grew) in (?:every one of|all) (\d+) years.*', 'Sono saliti in ognuno dei {1} anni.'),
    (rf'At {X}, you pay about \$([\d.,]+) today for every \$1 of yearly \w+', 'A {b1} si pagano circa <b>${2}</b> per ogni <b>$1</b> di utile annuo.'),
    (rf'Over the last \d+ years, \S+ has normally traded at {X} \w+', ''),
    (r'Paying below that normal multiple can flag a bargain, or a market that sees trouble ahead', 'Un multiplo sotto la norma può segnalare un affare, oppure un mercato che vede problemi in arrivo.'),
    (r'Paying above that normal multiple means the market expects faster growth from here, and leaves less cushion if it falls short', 'Un multiplo sopra la norma significa che il mercato si aspetta una crescita più rapida, e lascia meno margine se non arriva.'),
    (rf'EPS grew (faster|slower) than sales per share, {N} vs {N} a year', lambda m: f"Gli utili per azione sono cresciuti {'più in fretta' if m[1] == 'faster' else 'più lentamente'} dei ricavi per azione, <b>{I(m[2])}</b> contro <b>{I(m[3])}</b> l'anno."),
    (rf"\S+[’']s earnings (grew|fell) {N} a year from FY(\d+) to FY(\d+)", "Gli utili sono {w1} {del2} l'anno fra il FY{r3} e il FY{r4}."),
    (r'They rose in (\d+) of (\d+) years and the worst year turned into a loss', "Sono saliti in {1} anni su {2} e l'anno peggiore è finito in perdita."),
    (rf'They rose in (\d+) of (\d+) years and the worst year fell {N}, so the record is uneven — lean on the long-run trend over any single year', "Sono saliti in {1} anni su {2} e l'anno peggiore è sceso {del3}: la serie è irregolare, e conta più la tendenza lunga del singolo anno."),
    (rf'They rose in (\d+) of (\d+) years and (?:fell|dropped) {N} in the worst(?: one| year)?', "Sono saliti in {1} anni su {2} e nell'anno peggiore sono scesi {del3}."),
    (r'(\S+) has raised its dividend every year for the last (\d+) years and paid one for (\d+) years in a row', '{1} ha alzato il dividendo in ognuno degli ultimi {b2} anni e ne paga uno da {b3} anni di fila.'),
    (rf'Today[’\']s yield of {N} is below its normal {N}: .*', 'Il rendimento di oggi, {b1}, è sotto la norma {del2}: ogni dollaro investito compra meno dividendo del solito, e spesso vuol dire che il titolo tratta sopra la sua valutazione normale.'),
    (rf'Today[’\']s yield of {N} is above its normal {N}: each dollar invested buys more dividend than usual, which can point to good value', 'Il rendimento di oggi, {b1}, è sopra la norma {del2}: ogni dollaro investito compra più dividendo del solito, e può essere il segno di un buon prezzo.'),
    (rf'Over the last (\d+) years (\S+) paid out {N} of its free cash flow as dividends, which leaves plenty of room', 'Negli ultimi {1} anni {2} ha distribuito {il3} del flusso di cassa libero: resta molto spazio.'),
    (rf'Over the last (\d+) years (\S+) paid out {N} of its free cash flow as dividends, which leaves little room if free cash flow falls', 'Negli ultimi {1} anni {2} ha distribuito {il3} del flusso di cassa libero: resta poco spazio se il flusso di cassa libero scende.'),
    (rf'Over the last (\d+) years (\S+) paid out {N} of its free cash flow as dividends', 'Negli ultimi {1} anni {2} ha distribuito {il3} del flusso di cassa libero.'),
    (r'No upcoming dividend announced yet', 'Nessun prossimo dividendo annunciato.'),
    (rf'(\S+) is (up|down) {N} since (\w+ \d+)', '{1} è {w2} {delr3} da {m4}'),
    (rf'It closed at {U} on (\d+ \w+ \d+), with ([\d.,]+[KMB]?) shares traded', 'Ha chiuso a {b1} il {m2}, con {b3} di azioni scambiate.'),
    (r'Past performance does not predict future returns', 'I risultati passati non predicono quelli futuri.'),
    (rf'Today {U}, {N} of the way from its 52-week low to its high', 'Oggi {b1}: ha percorso {il2} della strada dal minimo al massimo a 52 settimane.'),
    (rf'Over the last (\d+ )?(years?), \S+ returned {N}(?: a year)?, (\d+\w\w) of (\d+) similar companies, and (behind|ahead of) .* at {N}', _rend),
    (r'Earnings grew faster than the price, .*', 'Gli utili sono cresciuti più del prezzo: gli investitori oggi pagano meno ogni dollaro di utile.'),
    (r'The price grew faster than earnings, .*', 'Il prezzo è cresciuto più degli utili: gli investitori oggi pagano di più ogni dollaro di utile.'),
    (r'The price fell faster than earnings, .*', 'Il prezzo è sceso più degli utili: gli investitori oggi pagano meno ogni dollaro di utile.'),
    (r'Earnings fell faster than the price, .*', 'Gli utili sono scesi più del prezzo: gli investitori oggi pagano di più ogni dollaro di utile.'),
    (r'Earnings rose while the price fell, .*', 'Gli utili sono saliti mentre il prezzo scendeva: gli investitori oggi pagano meno ogni dollaro di utile.'),
    (r'Earnings fell while the price rose, .*', 'Gli utili sono scesi mentre il prezzo saliva: gli investitori oggi pagano di più ogni dollaro di utile.'),
    (rf"(\S+)['’]s P/\w+ went from {X} to {X}, (below|above) its (\d+)-year normal of {X}", 'Il {M} di {1} è passato da {b2} a {b3}, {w4} la norma a {5} anni di {b6}.'),
    (rf'Analysts expect (?:earnings|\w+) per share to grow {N} a year', "Gli analisti si aspettano {S} in crescita {delr1} l'anno"),
    (rf'Analysts expect (?:earnings|\w+) per share to (?:fall|shrink) {N} a year', "Gli analisti si aspettano {S} in calo {delr1} l'anno"),
    (rf'At {X} \w+, (\S+) is priced {N} (below|above) its fair value', 'A {b1} gli utili {2} è prezzata {il3} {w4} il suo fair value.'),
    (rf'If its P/\w+ returns to fair value \({X}\) by (\w+ \d+), the shares would return about {N} a year, dividends included.*', "Se il {M} tornasse a {b1} entro {m2} le azioni renderebbero circa {il3} l'anno, dividendi inclusi."),
    (r'Based on consensus estimates through FY\d+', ''),
    (rf'Sales are expected to grow {N} a year', "I ricavi sono attesi in crescita {del1} l'anno."),
    (rf'Sales are expected to (?:fall|shrink) {N} a year', "I ricavi sono attesi in calo {del1} l'anno."),
    (r"Analysts['’] past \w+ forecasts for (\S+) have usually landed close to the actual results.*", 'Le previsioni passate sugli {S} di {1} sono cadute di solito vicino ai risultati: meritano un peso vero.'),
    (r"Analysts['’] past \w+ forecasts for (\S+) have landed somewhat close to the actual results.*", 'Le previsioni passate sugli {S} di {1} sono cadute abbastanza vicino ai risultati: sono una guida discreta, non una promessa.'),
    (rf'Analysts (raised|cut|lowered) their FY(\d+) \w+ estimate by {N} over (\d+) months, most of it (.*)', "In {4} mesi gli analisti hanno {w1} la stima per il FY{r2} {del3}, quasi tutto {w5}."),
    (r'(?:Rising|Falling) estimates mean .*', ''),
    (rf'\w+ is expected to grow {N} points a year faster than sales, so .*', "Gli {S} sono attesi crescere {b1} punti l'anno più dei ricavi: il resto deve venire da margini più alti o riacquisti."),
    (r'That kind of growth is harder to repeat', 'È una crescita più difficile da ripetere.'),
    (rf'A few analysts are far more cautious than the rest: the low is {N} below the median, the high only {N} above', 'Alcuni sono molto più prudenti degli altri: il minimo è {il1} sotto la mediana, il massimo solo {il2} sopra.'),
    (rf'A few analysts are far more optimistic than the rest: the high is {N} above the median, the low only {N} below', 'Alcuni sono molto più ottimisti degli altri: il massimo è {il1} sopra la mediana, il minimo solo {il2} sotto.'),
    (r'The median is the safer number to plan with', 'Per fare i conti la mediana è il numero più sicuro.'), (r'The median may be on the optimistic side', 'La mediana può essere ottimista.'), (r'The median may be on the cautious side', 'La mediana può essere prudente.'),
    (rf'Estimates sit evenly around the median: the high is {N} above it and the low {N} below, so analysts broadly agree', "Le stime sono distribuite in modo equilibrato: il massimo è {il1} sopra la mediana, il minimo {il2} sotto. Gli analisti sono sostanzialmente d'accordo."),
    (rf'In Q(\d) FY(\d+), (\S+) (grew|cut|shrank) revenue {N} from a year ago(?: and (beat|missed) \w+ estimates by {N})?', _trim),
    (r'(\S+) has an? (\w+) FAST Graphs score', '{1} ha un punteggio FAST Graphs {w2}'), (r'It leads on (.*?)(?:, and trails on (.*))?', _lead),
    (rf'In FY(\d+) (\S+) turned {U} of revenue into {U} of adjusted (?:net income|FFO|\w+)', 'Nel FY{r1} {2} ha trasformato {3} di ricavi in {4} di utile netto rettificato.'),
    (rf'Revenue (grew|fell) {N} from FY(\d+) to FY(\d+), and the adjusted net margin (rose|fell) from {N} to {N}', lambda m: f"I ricavi sono {VOC[m[1]]} {art('del', I(m[2]))}{I(m[2])} dal FY{m[3]} e il margine netto rettificato è {'salito' if m[5] == 'rose' else 'sceso'} {art('dal', I(m[6]))}{I(m[6])} {art('al', I(m[7]))}{I(m[7])}."),
    (rf'Revenue (grew|fell) {N} from FY(\d+) to FY(\d+), and the adjusted net margin .*', 'I ricavi sono {w1} {delr2} dal FY{r3} e il margine netto rettificato è rimasto stabile.'),
    (rf'Over (\d+) years, (\S+) turned {N} of its {U} of profit into {U} of free cash flow', 'In {1} anni {2} ha trasformato {ilr3} dei suoi {4} di profitti in {5} di flusso di cassa libero.'),
    (rf'The biggest use of cash was (.*) \({U}\)', "L'uso maggiore è stato {w1} ({2})."),
    (rf'(\S+) has {U} of debt against {U} of cash and short-term investments, so its net debt is {U}', '{1} ha {2} di debito contro {3} di cassa e investimenti a breve: il debito netto è di {4}.'),
    (rf'(\S+) has {U} of debt against {U} of cash and short-term investments, so (?:it has net cash of|its net cash is) {U}', '{1} ha {2} di debito contro {3} di cassa e investimenti a breve: la cassa netta è di {4}.'),
    (rf'(\S+) holds {U} of cash and short-term investments against {U} of debt, so it has more cash than debt', '{1} ha {2} di cassa e investimenti a breve contro {3} di debito: ha più cassa che debito.'),
    (rf'Goodwill and intangibles are {N} of assets, more than its equity', "Avviamento e intangibili sono {ilr1} dell'attivo, più del patrimonio netto."),
    (rf'Goodwill and intangibles are {N} of assets and fully covered by equity', "Avviamento e intangibili sono {ilr1} dell'attivo, interamente coperti dal patrimonio netto."),
    (rf'Liabilities are {N} of assets, so shareholders[’\'] equity is {N} of assets', "Le passività sono {ilr1} dell'attivo, il patrimonio netto {ilr2}."),
    (rf'Liabilities exceed assets by {U} \({N} of assets\)', "Le passività superano l'attivo di {1}, {ilr2} dell'attivo."), (rf'Liabilities are {N} of assets.*', "Le passività sono {ilr1} dell'attivo."),
    (rf'Each \$100 tied up in (\S+) earned {U} a year on average over (\d+) years \({U} in (FY\d+)\)', "Ogni $100 impegnati in {1} hanno reso in media {2} l'anno in {3} anni ({4} nel {r5})."),
    (rf'The share count (fell|rose|grew) {N} in (\d+) years', lambda m: f"Le azioni sono {'scese' if m[1] == 'fell' else 'salite'} {art('del', I(m[2]))}{I(m[2])} in {m[3]} anni."),
    (r'It paid no dividend in the last (\d+) years', 'Nessun dividendo in {1} anni.'),
    (rf'Free cash flow per share (?:grew|rose) from {U} to {U}, all kept in the business', "Il flusso di cassa libero per azione è salito da {1} a {2}, tutto trattenuto nell'impresa."),
    (rf'Free cash flow per share fell from {U} to {U}.*', 'Il flusso di cassa libero per azione è sceso da {1} a {2}.'),
    (rf'Dividends used {N} of free cash flow over (\d+) years, and the dividend per share grew {N} a year', "I dividendi hanno assorbito {ilr1} del flusso di cassa libero in {2} anni e il dividendo per azione è cresciuto {delr3} l'anno."),
    (r'Return on invested capital', 'Rendimento del capitale investito.'), (r'Dashed line: 10%, a rough cost of capital', 'Linea tratteggiata: 10%, un costo del capitale approssimativo.'),
    (r'Fewer shares are better for you: each one owns more of the company', 'Meno azioni sono un bene: ognuna possiede una fetta più grande della società.'), (r'More shares are worse: each one owns less', ''),
    (r'Free cash flow per share, with the dividend per share inside it', 'Flusso di cassa libero per azione, con il dividendo per azione disegnato dentro.'), (r'Free cash flow per share', 'Flusso di cassa libero per azione.'), (r'No dividend: all of it stays in the business', "Senza dividendo, resta tutto nell'impresa."),
    (r'Of every \$100 that came in, \$([\d.]+) stayed in the bank', lambda m: f"Di ogni $100 entrati, ${I(m[1])} {'è rimasto' if m[1] == '1' else 'sono rimasti'} in banca."), (r'For every \$100 that came in, \$([\d.]+) went out, so the cash balance fell', 'Per ogni $100 entrati ne sono usciti ${1}: la cassa è scesa.'),
    (r'Earnings per share has fallen (\d+) years in a row', "L'utile per azione scende da {1} anni di fila."), (r'Mixed results', 'Risultati contrastanti'),
    (r'Beat on revenue and (EPS|FFO)', 'Ricavi ed {1} sopra le stime'), (r'Missed on revenue and (EPS|FFO)', 'Ricavi ed {1} sotto le stime'), (r'Beat on (EPS|FFO), missed on revenue', '{1} sopra le stime, ricavi sotto'), (r'Beat on revenue, missed on (EPS|FFO)', 'Ricavi sopra le stime, {1} sotto'),
]


def _riempi(t, m):
    t = t.replace('{S}', CTX['sig']).replace('{M}', CTX['mult'])
    def f(k):
        o, i = k[1], int(k[2]); v = m.group(i); n = I(v)
        if o == '': return n
        if o == 'r': return v
        if o == 'b': return f'<b>{n}</b>'
        if o == 'm': return mese(v)
        if o == 'w':
            if v not in VOC: MANCANTI.append(v)
            return VOC.get(v, v)
        z = n.lstrip('+'); a = art(o.rstrip('r'), z); return a + (z if o.endswith('r') else f'<b>{n}</b>')
    return re.sub(r'\{([a-z]*)(\d)\}', f, t)


def fr(s):
    """Traduce un testo della pagina, frase per frase."""
    if not s: return ''
    if s in EXTRA: return EXTRA[s]
    out = []
    for p in re.split(r'(?<=[.!?])\s+(?=[A-Z$])', s.strip()):
        p0 = p.rstrip('.').strip()
        if EXTRA.get(p) or EXTRA.get(p0): out.append(EXTRA.get(p) or EXTRA.get(p0)); continue
        for rx, t in FRASI:
            m = re.fullmatch(rx, p0)
            if m: out.append(t(m) if callable(t) else _riempi(t, m)); break
        else: MANCANTI.append(p); out.append(p)
    return ' '.join(x for x in out if x)


# etichette con il colore del riquadro: g verde, o arancione, y giallo, r rosso, n neutro
GIUD = {'Steady growth': ('Crescita regolare', 'y'), 'Fast growth': ('Crescita rapida', 'g'), 'Very fast growth': ('Crescita molto rapida', 'g'), 'Slow growth': ('Crescita lenta', 'o'), 'Uneven growth': ('Crescita irregolare', 'o'), 'Consistent growth': ('Crescita costante', 'g'), 'Shrinking': ('In calo', 'r'), 'Back to profit': ("Ritorno all'utile", 'n'),
        'Weak': ('Debole', 'o'), 'Strong': ('Solida', 'g'), 'Average': ('Nella media', 'y'), 'Moderate': ('Moderato', 'n'), 'Low': ('Basso', 'g'), 'High': ('Alto', 'o'), 'At fair value': ('Al fair value', 'n'), 'Close to normal': ('Vicino alla norma', 'n'), 'Near normal': ('Vicino alla norma', 'n'),
        'EPS falling': ('EPS in calo', 'r'), 'EPS ahead of sales per share': ('EPS davanti ai ricavi', 'g'), 'Sales per share ahead of EPS': ("Ricavi davanti all'EPS", 'o'), 'Persistent': ('Persistenti', 'g'), 'Moderately persistent': ('Moderatamente persistenti', 'y'), 'Highly persistent': ('Molto persistenti', 'g'), 'Not persistent': ('Poco persistenti', 'o'),
        'Low forecast risk': ('Rischio di previsione basso', 'g'), 'Medium forecast risk': ('Rischio di previsione medio', 'y'), 'High forecast risk': ('Rischio di previsione alto', 'r'), 'Estimates raised': ('Stime alzate', 'g'), 'Estimates cut': ('Stime tagliate', 'r'), 'Estimates lowered': ('Stime abbassate', 'o'), 'Estimates steady': ('Stime stabili', 'n'),
        'EPS outruns sales': ('EPS più veloci dei ricavi', 'o'), 'Backed by sales': ('Sostenuta dai ricavi', 'g'), 'Leans cautious': ('Orientati alla cautela', 'o'), 'Leans optimistic': ("Orientati all'ottimismo", 'o'), 'Broad agreement': ("Sostanziale accordo", 'g'), 'Wide disagreement': ('Ampio disaccordo', 'r'),
        'Tight': ('Stretto', 'o'), 'Very strong': ('Molto solida', 'g'), 'Well covered': ('Ben coperto', 'g'), 'Covered': ('Coperto', 'g'), 'Stretched': ('Tirato', 'o'), 'Margin rising': ('Margine in crescita', 'g'), 'Margin steady': ('Margine stabile', 'n'), 'Margin falling': ('Margine in calo', 'o'), 'Good cash': ('Buona cassa', 'g'), 'Weak cash': ('Cassa debole', 'o'),
        'Average returns': ('Rendimenti medi', 'n'), 'High returns': ('Rendimenti alti', 'g'), 'Low returns': ('Rendimenti bassi', 'o'), 'Above 10%': ('Sopra il 10%', 'n'), '15%+ every year': ('Oltre il 15% ogni anno', 'g'), 'Below 10%': ('Sotto il 10%', 'o'), 'Your stake grows': ('La tua quota cresce', 'g'), 'Your stake shrinks': ('La tua quota si riduce', 'o'), 'Your stake holds': ('La tua quota resta uguale', 'n'),
        'Growing': ('In crescita', 'g'), 'Falling': ('In calo', 'o'), 'More debt': ('Più debito', 'o'), 'More cash': ('Più cassa', 'g'), 'Positive': ('Positivo', 'g'), 'Negative': ('Negativo', 'r')}


def giud(s):
    if s in EXTRA: v = EXTRA[s]; return tuple(v) if isinstance(v, list) else (v, 'n')
    if s in GIUD: return GIUD[s]
    m = re.fullmatch(r'([\d.,]+%) (below|above) (fair value|normal)', s)
    if m: return f"{I(m[1])} {VOC[m[2]]} {'il fair value' if m[3] == 'fair value' else 'la norma'}", 'g' if m[2] == 'below' else 'o'
    m = re.fullmatch(r'(\d+)-year raise streak', s)
    if m: return f'{m[1]} anni di aumenti di fila', 'g'
    MANCANTI.append(s); return s, 'n'


ETI = {'Market cap': 'Capitalizzazione', 'Enterprise value (TEV)': "Valore d'impresa (TEV)", '52-week range': 'Intervallo a 52 settimane', 'Average daily value traded': 'Controvalore medio giornaliero', 'Shares outstanding': 'Azioni in circolazione', 'Price to sales': 'Prezzo su ricavi', 'Price to book': 'Prezzo su patrimonio', 'EV / EBITDA': 'EV su EBITDA', 'Free cash flow yield': 'Rendimento del flusso di cassa libero', 'FFO yield': 'Rendimento degli FFO',
       'Revenue growth': 'Ricavi', 'Free cash flow growth': 'Flusso di cassa libero', 'Gross margin': 'Margine lordo', 'Operating margin': 'Margine operativo', 'Net margin': 'Margine netto', 'Free cash flow margin': 'Margine di flusso di cassa libero', 'Cash conversion': 'Conversione in cassa', 'Return on equity (ROE)': 'Ritorno sul patrimonio (ROE)', 'Return on invested capital (ROIC)': 'Ritorno sul capitale (ROIC)', 'Return on assets (ROA)': "Ritorno sull'attivo (ROA)",
       'Net debt to EBITDA': 'Debito netto su EBITDA', 'Interest coverage': 'Copertura degli interessi', 'Cash to debt': 'Cassa su debito', 'Current ratio': 'Liquidità corrente', 'Debt to capital': 'Debito su capitale', 'Credit rating (S&P)': 'Rating di credito (S&amp;P)', 'Dividend yield': 'Rendimento da dividendo', 'Payout ratio': 'Quota di utile distribuita', 'Raise streak': 'Anni di aumenti di fila', 'Ex-dividend date': 'Data di stacco',
       'Price and size': 'Prezzo e dimensione', 'Valuation': 'Valutazione', 'Growth': 'Crescita', 'Profitability': 'Redditività', 'Financial strength': 'Solidità finanziaria', 'Dividends': 'Dividendi', 'Per year, last 5 years': "All'anno, ultimi 5 anni", 'Last 12 months': 'Ultimi 12 mesi', '': '',
       'Estimates': 'Stime', 'Biggest move': 'Movimento maggiore', 'Analysts': 'Analisti', 'Generally reliable': 'In genere affidabili', 'Use with some care': 'Da usare con cautela', 'Use with care': 'Da usare con cautela', 'Last 3 months': 'Ultimi 3 mesi', '3 to 6 months ago': 'Fra 3 e 6 mesi fa', '6 to 12 months ago': 'Fra 6 e 12 mesi fa',
       'From operations': 'Dalla gestione operativa', 'Borrowed & raised': 'Debito e capitale raccolti', 'Investments sold': 'Investimenti ceduti', 'Paid to shareholders & lenders': 'Ad azionisti e creditori', 'Investments & acquisitions': 'Investimenti e acquisizioni', 'Capital spending': 'Investimenti in capitale fisso', 'Currency & other': 'Cambi e altro',
       'Cash & short-term investments': 'Cassa e investimenti a breve', 'Other current assets': 'Altre attività correnti', 'Property & other long-term assets': 'Immobili e altre a lungo termine', 'Goodwill & intangibles': 'Avviamento e intangibili', 'Debt': 'Debito', 'Other liabilities': 'Altre passività', 'Shareholders’ equity': 'Patrimonio netto',
       'United States': 'Stati Uniti', 'years': 'anni', 'Net cash': 'Cassa netta', 'None in 8 quarters': 'nessuna in 8 trimestri', 'Close to normal': 'in linea'}
RXE = [(r'P/(\w+) \(blended\)', r'P/\1 combinato'), (r'Normal P/(\w+) \((\d+)Y\)', r'P/\1 normale a \2 anni'), (r'(EPS|FFO|OCF) growth', r'\1'), (r'(\w+) est\. change', r"Variazione dell'\1 stimato"), (r'(\w+) growth to (FY\d+)', r'Crescita \1 fino al \2'), (r'(FY\d+) actual sales/share', r'Ricavi per azione \1'), (r'Median (FY\d+) (\w+)', r'\2 mediano \1'), (r'(FY\d+) actual (\w+)', r'\2 effettivo \1'),
       (r'Years \w+ grew, last (\d+)', r'Anni di crescita, ultimi \1'), (r'Worst annual drop \((\w+)\)', r'Calo peggiore (\1)'), (r'(\d+) of (\d+)( \(\d+%\))?', r'\1 su \2\3'), (r'(\d+)-year normal P/(\w+)', r'P/\2 normale a \1 anni'), (r'Dividend growth · (\d+) yrs', r'Crescita · \1 anni'), (r'Normal yield · (\d+) yrs', r'Rendimento normale · \1 anni'), (r'Dividend per share \((\w+)\)', r'Dividendo per azione (\1)'), (r'Dividend growth \((\d+)Y\)', r'Crescita del dividendo (\1 anni)'),
       (r'vs (Q\d FY\d+)', r'su \1'), (r'vs estimate (.*)', r'su stima \1'), (r'vs a year ago', r'su un anno fa'), (r'Keeps per \$1 of revenue', r'per ogni $1 di ricavi'), (r'(Q\d FY\d+)', r'\1'), (r'(\d+) years', r'\1 anni'), (r'(FY\d+) actual', r'\1 effettivo'), (r'(FY\d+) estimate', r'\1 stimato')]


def et(s):
    """Etichetta di una voce, o valore: prima il dizionario, poi i modelli, poi i soli numeri."""
    if s in EXTRA: v = EXTRA[s]; return v[0] if isinstance(v, list) else v
    if s in ETI: return ETI[s]
    for rx, t in RXE:
        if re.fullmatch(rx, s): return I(re.sub(rx, t, s))
    v = re.sub(r' a year$|\s?/yr\b.*$', " l'anno", s).replace(' pts', ' punti')
    if re.search(r'[A-Za-z]{3,}', re.sub(r"l'anno|punti", '', v)) and not re.fullmatch(r'\w{3} \d+, \d+', s): MANCANTI.append(s)
    m = re.fullmatch(r'(\w{3}) (\d+), (\d+)', s)
    return f'{m[2]} {MESE.get(m[1], m[1])} {m[3]}' if m else I(v)
