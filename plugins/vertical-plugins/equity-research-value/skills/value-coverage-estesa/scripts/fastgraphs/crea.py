#!/usr/bin/env python3
"""Disegna le figure FAST Graphs dai blocchi grezzi.

python3 crea.py GREZZI USCITA [--conf conf.json] [--solo fg-chiave ...] [--bozza]

GREZZI   cartella con i blocchi <<<FG ... FG>>> copiati dalla pagina (vedi tasks/07-fast-graphs.md)
USCITA   cartella dei PNG; vi scrive anche fg_indice.json, fg_tabelle.md, fg_scheletro.md, fg_dati.json
conf     {"primo_numero": 40, "nome": "Società", "fair_value": 100, "didascalie": {"trenta-secondi": ["titolo", "commento"], ...},
          "traduzioni": {"frase inglese": "frase italiana"}, "anno_confronto": "FY23", "motivo_confronto": "l'anno del beneficio fiscale"}
"""
import argparse, datetime, json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dati, figure, tabelle, testi
from stile import CSS

TITOLI = {'trenta-secondi': '{s} in 30 secondi', 'grafico-storico': 'Prezzo e utili dal {a0} a oggi', 'grafico-sommario': 'Il grafico della pagina Summary, con le stime al {z}', 'finestre': 'Lo stesso grafico, {nf} finestre diverse', 'valutazione-normale': 'Valutazione normale, crescita e persistenza', 'ricavi-per-azione': 'Ricavi per azione', 'dividendi': 'Quanto sono affidabili i dividendi',
          'settimane-52': 'Dodici mesi di prezzo e volumi', 'rendimento-simili': 'Rendimento a cinque anni contro società simili', 'rendimento-1-3': 'Rendimento a uno e a tre anni', 'prezzo-e-utili': 'Prezzo, utili e multiplo pagato', 'cumulato': 'Prezzo e utili cumulati, {n} e indice', 'previsioni-quadro': 'Che cosa indicano le previsioni', 'previsioni': 'Prezzo e utili dal {pa} al {z}',
          'da-dove-viene': 'Da dove viene il rendimento atteso', 'domande-stime': 'Quattro domande sulle stime', 'centro-stime': 'Quanto spesso gli analisti hanno avuto ragione', 'ultimo-trimestre': "L'ultimo trimestre", 'sorprese': 'Risultati e stime, trimestre per trimestre', 'numeri-chiave': 'I numeri chiave', 'punteggi': 'I punteggi', 'mappa': '{n} fra le società simili', 'quanto-guadagna': 'Quanto guadagna la società',
          'dal-ricavo-all-utile': "Dai ricavi all'utile, nel {yc} e nel {yu}", 'utili-e-cassa': 'Utili e cassa', 'entrate-uscite': 'Cassa in entrata e in uscita', 'bilancio': "Che cosa possiede e chi l'ha pagato", 'bilancio-anni': 'Il bilancio dal {b0} al {yu}', 'proprietari': 'Che cosa ottengono i proprietari', 'letture': 'Il valore con ogni multiplo della pagina'}
# ordine nel report
ORDINE = ['trenta-secondi', 'grafico-storico', 'grafico-sommario', 'finestre', 'valutazione-normale', 'ricavi-per-azione', 'dividendi', 'settimane-52', 'rendimento-simili', 'rendimento-1-3', 'prezzo-e-utili', 'cumulato', 'previsioni-quadro', 'previsioni', 'da-dove-viene', 'domande-stime', 'centro-stime', 'ultimo-trimestre', 'sorprese', 'numeri-chiave', 'punteggi', 'mappa', 'quanto-guadagna', 'dal-ricavo-all-utile', 'utili-e-cassa', 'entrate-uscite', 'bilancio', 'bilancio-anni', 'proprietari', 'letture']


def main():
    p = argparse.ArgumentParser(); p.add_argument('grezzi'); p.add_argument('uscita'); p.add_argument('--conf'); p.add_argument('--solo', nargs='*'); p.add_argument('--bozza', action='store_true', help='disegna anche se mancano traduzioni o didascalie'); a = p.parse_args()
    conf = json.load(open(a.conf, encoding='utf-8')) if a.conf else {}; D = dati.carica(a.grezzi); testi.CTX.update(ticker=D['ticker'], mese=D['mese'], sig=D['sig'], mult=D['mult']); testi.EXTRA.update({k: v for k, v in conf.get('traduzioni', {}).items() if v}); figure.prepara(D, conf); os.makedirs(a.uscita, exist_ok=True)
    for x in D['avvisi']: print('ATTENZIONE,', x)
    K = [k for k in ORDINE if 'fg-' + k in figure.FIG]; assert len(K) == len(figure.FIG), set(figure.FIG) ^ {'fg-' + k for k in K}
    H = {k: figure.FIG['fg-' + k]() for k in K}; tab = tabelle.scrivi(D, conf); manca = sorted(set(testi.MANCANTI))
    if manca:
        json.dump({m: '' for m in manca}, open(os.path.join(a.uscita, 'da_tradurre.json'), 'w'), ensure_ascii=False, indent=1); print(f'{len(manca)} testi senza traduzione in da_tradurre.json: completali e mettili in conf["traduzioni"].')
        for m in manca: print('  -', m)
        if not a.bozza: sys.exit(2)
    open(os.path.join(a.uscita, 'fg_tabelle.md'), 'w').write(tab); open(os.path.join(a.uscita, 'fg_scheletro.md'), 'w').write(tabelle.scheletro(tab, K, conf.get('nome') or D['nome'])); json.dump(D, open(os.path.join(a.uscita, 'fg_dati.json'), 'w'), ensure_ascii=False, default=str)
    from playwright.sync_api import sync_playwright
    from PIL import Image
    fai = [k for k in K if not a.solo or k in a.solo or 'fg-' + k in a.solo]; html = '<html><head><meta charset="utf-8"><style>' + CSS + '</style></head><body>' + ''.join(f'<div class="fig" id="fg-{k}">{H[k]}</div>' for k in fai) + '</body></html>'
    with sync_playwright() as q:
        b = q.chromium.launch(); pg = b.new_page(viewport=dict(width=800, height=1000), device_scale_factor=3); pg.set_content(html); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        font = pg.evaluate("document.fonts.check('14px Inter')"); fuori = pg.evaluate('''()=>[...document.querySelectorAll('.fig')].filter(f=>f.scrollWidth>f.clientWidth+1||[...f.querySelectorAll('.card,svg text')].some(e=>{const r=e.getBoundingClientRect(),q=(e.closest('svg')||f).getBoundingClientRect();return r.width&&(r.right>q.right+2.5||r.left<q.left-2.5)})).map(f=>f.id)''')
        for k in fai:
            f = os.path.join(a.uscita, f"{D['ticker']}_fg-{k}.png"); pg.query_selector('#fg-' + k).screenshot(path=f); Image.open(f).convert('RGB').quantize(256, method=Image.MEDIANCUT, dither=Image.NONE).save(f, optimize=True, dpi=(364, 364))
        b.close()
    if fuori: print('TESTO FUORI DAI BORDI in:', ', '.join(fuori))
    if not font: print("ATTENZIONE, il carattere Inter non e' installato: le figure usano un carattere sostitutivo")
    pa, z = D['prev']['da_a']; F = dict(s=D['sigla'], a0=D['anni'][0], z=z, pa=pa, nf={3: 'tre', 4: 'quattro', 5: 'cinque', 6: 'sei'}.get(len(figure.sei_finestre()), 'più'), n=conf.get('nome', D['nome']), yc='20' + figure.anno_confronto()[2:], yu='20' + D['fy'][-1][2:], b0='20' + D['fy'][0][2:]); did = conf.get('didascalie', {}); idx = []
    for n, k in enumerate(K, conf.get('primo_numero', 1)):
        t, c = (did[k] if isinstance(did.get(k), list) else (None, did.get(k, '')))
        idx.append(dict(n=n, slug='fg-' + k, file=f"{D['ticker']}_fg-{k}.png", title=t or TITOLI[k].format(**F), cap=c, sec='18. FAST Graphs', src=f"FAST Graphs, pagine Quick View e Summary di {D['ticker']}, lette il {oggi_it()}; grafico ridisegnato dai valori della pagina."))
    json.dump(idx, open(os.path.join(a.uscita, 'fg_indice.json'), 'w'), ensure_ascii=False, indent=1); senza = [k for k in K if not did.get(k)]
    print(f"{len(fai)} figure in {a.uscita}, tabelle in fg_tabelle.md, traccia in fg_scheletro.md." + (f' Didascalie da scrivere: {len(senza)}.' if senza else ''))


def oggi_it(): d = datetime.date.today(); return f'{d.day} {list(testi.MESE.values())[d.month - 1]} {d.year}'


if __name__ == '__main__': main()
