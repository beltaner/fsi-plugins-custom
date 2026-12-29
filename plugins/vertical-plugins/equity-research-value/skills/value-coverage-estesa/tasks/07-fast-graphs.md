# Task 7 — Lettura di FAST Graphs

## Goal

Add section 18, "{Società} nella Lettura di FAST Graphs", to the finished
report: everything the FAST Graphs **Quick View** and **Summary** pages show for
the company, redrawn in the platform's own visual style, translated into
Italian, explained, and compared with the conclusions of the report.

The reference is the GDDY coverage of December 2026: 29 figures, 10 tables,
about 23 pages, about 6,000 words. A dividend payer gets one more figure and one
more table. **This task is part of every coverage. It is never shortened,
reduced to a summary, or skipped in silence.**

## Output

- `charts/{TICKER}_fg-*.png` — 29 figures (30 with dividends), plus
  `fg_indice.json`, `fg_tabelle.md`, `fg_scheletro.md`, `fg_dati.json`
- `{TICKER}_fast_graphs.md` — the section in markdown (reusable)
- the report `.docx` with section 18 inserted before "Metodologia e Fonti", and
  its `.pdf`

## Prerequisites

- Task 6 complete (the `.docx` exists). Tasks 3 and 4 supply the comparison.
- `references/style-guide.md` read, including the exception for these figures.
- A browser in which **the user is signed in to FAST Graphs** (Premium pages not
  required). Try the built-in browser first, then Claude in Chrome.
- Python with `playwright` (chromium), `python-docx`, `pillow`, `numpy`;
  LibreOffice, `poppler-utils`; Inter and Liberation Serif fonts.

### Access rules (binding)

1. Open `https://www.fastgraphs.com/security/{ticker}`. If the page asks for a
   sign-in, **stop and ask the user to sign in in that browser**; never type
   credentials, never create an account, never sign out or change settings.
2. If the platform cannot be reached (no browser tool, no subscription, ticker
   not covered), **say so explicitly** and leave the report without section 18,
   stating it in the hand-off. Never rebuild the section from other sources and
   never invent a value.
3. Read only what the page shows to that user. Do not open or work around locked
   content (Fungraphs, Fiscal fitness, "Broader market", hidden company names on
   the map): the section says it was not consulted.
4. Read the page as a user would: no calls to the platform's API, no mass
   download. One company, two pages, for private use.
5. **The user's repository is public.** Never commit collected data, figures of a
   real company, screenshots or the platform's logo.

## Independence rule

FAST Graphs values never enter the model, the quality score or the fair value.
The section is a second opinion on a finished report. If it brings out an error
in the report, correct the report from the primary documents and tell the user.

## Step 1 — Collect

Work folder: `fast_graphs/grezzi/` inside the working directory.

1. Set the browser window to **2400×1400** (charts must be wide enough to show
   every label), load the Quick View page.
2. The scripts are in `scripts/fastgraphs/raccolta/`. Run
   `00-prepara.js` first on every page loaded: it defines the reading functions
   and scrolls until all charts exist. It must report 17-18 charts and the
   closing date. If it reports fewer, run it again.
3. On **Quick View** run, in this order, `01-testo.js` (twice, `PARTE=1` and
   `PARTE=2`), `02-storico.js`, `03-anno-rendimenti.js`, `04-previsioni.js`,
   `05-trimestre-punteggi.js`, `06-bilanci.js`.
4. Open the **Summary** page (`/security/{ticker}/summary`), run `00-prepara.js`
   again, then `07-sommario.js`.
5. Each script returns a block `<<<FG name rows … FG>>>`. Copy every block
   **exactly** into a `.txt` file in `grezzi/`. Each row starts with a 4-character
   check code: `crea.py` recomputes it and names the rows copied wrongly, so a
   mistake costs one row, not a block. Long series travel as differences,
   because runs of 4-digit numbers are masked as card numbers.
6. Take one full-page look (screenshots) at both pages, to compare the figures
   with later. Reset the browser window to its normal size when finished.

If a script returns an empty or truncated field, the page has changed: read the
page, fix the selector for this run, tell the user which script needs updating in
the repository. Never fill the hole by hand with an estimate.

## Step 2 — Draw

```
python3 {skill}/scripts/fastgraphs/crea.py fast_graphs/grezzi charts --conf fast_graphs/conf.json
```

`conf.json` holds `nome` (short company name), `primo_numero`, `fair_value` (from
Task 4), `stati` (names of the report's scenarios), `didascalie`
(`"chiave": ["titolo", "commento"]`), `traduzioni`, and optionally
`anno_confronto` with `motivo_confronto` for the revenue-to-profit figure.

- The program verifies the transcription, calibrates every scale against printed
  values and prints `ATTENZIONE` when one does not match. Resolve every warning.
- **English must never remain in a figure.** Sentences and labels not yet in
  `testi.py` are listed in `da_tradurre.json` and the program stops: translate
  them faithfully into `traduzioni` and run again. List the new ones in the
  hand-off, so that they can be added to the skill.
- A text reported as outside its borders must be fixed, not ignored.
- **Captions** (`didascalie`) are written by hand, one or two sentences each: what
  the reader should notice, not what the figure is. Example: "Due crolli in un
  giorno solo, a febbraio e a fine luglio, e due recuperi."
- Open every figure and compare it with the page: values, colors, order,
  verdicts, labels that overlap.

### Figure list (order in the report)

| Subsection | Figures (`fg-…`) | Tables |
|---|---|---|
| {Società} in trenta secondi | trenta-secondi | – |
| {N} anni di prezzi e di utili | grafico-storico, grafico-sommario | dati per azione, con il bilancio e "che cosa altera il confronto" |
| Il multiplo equo cambia con l'anno di partenza | finestre | tutte le finestre della pagina |
| Valutazione normale, crescita e persistenza | valutazione-normale, ricavi-per-azione | – |
| Quanto sono affidabili i dividendi (solo se li paga) | dividendi | dividendi di società simili |
| Il prezzo nell'ultimo anno | settimane-52 | – |
| Il rendimento a confronto | rendimento-simili, rendimento-1-3, prezzo-e-utili, cumulato | rendimento annuo contro SPY |
| Che cosa indicano le previsioni | previsioni-quadro, previsioni, da-dove-viene | stime degli analisti e del report; i tre scenari |
| Quanto sono affidabili le stime | domande-stime, centro-stime | – |
| L'ultimo trimestre | ultimo-trimestre, sorprese | otto trimestri e quattro di stime |
| I numeri chiave | numeri-chiave | – |
| Il punteggio e le società simili | punteggi, mappa | società simili |
| I bilanci in figure | quanto-guadagna, dal-ricavo-all-utile, utili-e-cassa, entrate-uscite, bilancio, bilancio-anni, proprietari | cassa in entrata e in uscita; cinque anni di bilanci |
| Che cosa aggiunge e che cosa non cambia | letture | FAST Graphs e report a confronto, con il perché |

## Step 3 — Check against the filings

`fg_tabelle.md` contains every table already filled with the platform's values, in
Italian format. Cells marked `DA COMPLETARE` need the report: EPS from the
filings year by year, what distorts each year, the model's EPS by scenario, the
report's own value of each compared quantity and **why it differs**.

- Compare platform figures with the 10-K/10-Q for revenue, margins, EPS, cash
  flow, debt, share count. The filing prevails. Explain every difference above
  1% (reclassified data, amortization in gross margin, leases in debt, tax
  items, share classes, splits); if no cause is found, write that.
- Look for events the platform draws as if they were results: tax benefits,
  special dividends, discontinued operations, splits, IPO, negative years.
- Data derived from a chart line instead of a printed value (the first year of
  the history) is declared in the table note.

## Step 4 — Write

File `{TICKER}_fast_graphs.md`: `# 18. {Società} nella Lettura di FAST Graphs`,
`## ` for subsections, paragraphs separated by blank lines, `[[FIG fg-chiave]]`,
`[[T titolo]]` + markdown table + `[[N nota con fonte]]`. `{F:fg-chiave}` and
`{T:chiave}` (table opened with `[[T#chiave titolo]]`) become numbers.
Start from `charts/fg_scheletro.md`: it already holds titles, figures and tables in the
right order, with `SCRIVERE` where prose is needed (one mark is a place, not a quota).

**Opening, three paragraphs.** What the platform is and why to put it beside the
report. What was read, on which date, at which closing price, that the figures are
redrawn from the values of the page and the comments belong to the report, and
which pages were not accessible. What limits its method for *this* company
(GAAP earnings against normalized cash, cyclicality, tax items), with the
statement that the fair value was not changed.

**Every subsection.** At least one paragraph before or after each figure and table.
Each paragraph does at least one of these: explains how to read the picture to
someone who has never opened the platform; says which number is true but
misleading, and proves it with the filing; links the picture to a section of the
report; draws a consequence for the investor. Never describe a figure by listing
the numbers visible in it.

**Closing.** Apply every multiple on the page to today's earnings and place the
report's fair value within that range. Say on what the two methods agree, where
they disagree and why. Give the controls the reader gains for the next quarters,
with thresholds.

Style: the rules of the style guide hold in full (discursive Italian, bold only as
the lead-in of parallel items, no "~" or "/" in prose, multiples written as
"13,9 volte" in prose and "13,9x" in tables). Every length in this skill is a
minimum. Do not judge the company with the platform's verdicts: report them as the
platform's.

## Step 5 — Insert and lay out

```
python3 {skill}/scripts/fastgraphs/inserisci.py REPORT.docx {TICKER}_fast_graphs.md --figure charts --uscita REPORT_nuovo.docx
```

The program copies the report's own styles, continues the numbering of figures and
tables, updates the table of contents, and chooses the order of figures within
each subsection and their width (5.5 to 6.27 inches) so that pages do not end in
large gaps. It refuses to run while a `SCRIVERE` or `DA COMPLETARE` is left, a caption is missing
or a drawn figure is absent from the text. It prints the pages whose bottom gap
exceeds 13%.

- It tries several layouts and measures the real PDF: allow about two minutes and a
  long command timeout.
- Aim: no gap above 25% of a page, and at most three above 15%. To close one, move
  a paragraph, lengthen the prose where it deserves it, or split a subsection.
  Never drop a figure, never shrink the text, never cut content.
- In "Metodologia e Fonti" add the paragraph "La lettura di FAST Graphs": pages and
  date, redrawn figures, values not used in the valuation, content not accessible,
  data derived from chart lines. Add the two links to the sources.
- Section 1 gets one sentence that announces section 18. If the report's own text
  counts sections, figures or tables, update the counts.

## Quality checks before concluding

- [ ] All figures of the list present, in Italian, each opened and compared with
      the page; no warning left from `crea.py`
- [ ] All tables present, no `DA COMPLETARE`, every difference explained
- [ ] Every number in the prose traced to `fg_dati.json`, to a filing or to the
      report's files; percentages and multiples recomputed
- [ ] Date of reading, closing price and inaccessible pages declared
- [ ] Fair value, rating, price levels and quality score unchanged from Task 4
- [ ] No screenshot, logo or locked content; no collected data in the repository
- [ ] Rest of the report unchanged except contents page, announcement, methodology
- [ ] Document validated, PDF rebuilt, every page of the section looked at

## Hand off

Deliver `.docx`, `.pdf`, figures and markdown, replacing the previous report files
in the user's folder. State: pages, figures and tables added; the two or three
conclusions the section contributes; what was not accessible; warnings and new
translations to add to the skill.

The workflow is complete.
