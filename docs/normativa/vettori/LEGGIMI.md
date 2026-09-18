# Vettori di prova (golden)

Artefatti documentali e binari di riferimento per il traguardo «eseguibile 42»
(PNT-0001 §36, PNT-0002, PNT-0003 §5.5, PNT-0004).

| File | Contenuto |
| --- | --- |
| [exit42.tale.txt](exit42.tale.txt) | Sorgente TALE minimo F2 (`restituisce 42.`; PNT-0016 Accettata) |
| [exit42-sia.tale.txt](exit42-sia.tale.txt) | Sorgente TALE F3a (`sia`+nome; PNT-0017 Accettata) |
| [exit42.a64.txt](exit42.a64.txt) | Sorgente assembly minimo (mnemonici PNT-0003) |
| [exit42.codice.hex](exit42.codice.hex) / [.bin](exit42.codice.bin) | Payload `CODICE` (12 byte LE) |
| [exit42.talo.hex](exit42.talo.hex) / [.bin](exit42.talo.bin) | Oggetto **TALO v1** con `_inizio` |
| [exit42.macho.pre.hex](exit42.macho.pre.hex) / [.bin](exit42.macho.pre.bin) | Mach-O **pre-firma** (`MH_EXECUTE`, oracolo `--no-sign`) |
| [catalogo-a64-minimo.yml](catalogo-a64-minimo.yml) | Catalogo dichiarativo AArch64 minimo |
| [exit42.macho.mappa.md](exit42.macho.mappa.md) | Layout Mach-O dell’oracolo |
| [firma-e-run-exit42.md](firma-e-run-exit42.md) | Stadio firma ad hoc + run exit 42 (Binario G; non `taleld`) |
| [roundtrip-a64.md](roundtrip-a64.md) | Prove documentali encode/decode A64 (Fase 1) |
| [negativi/](negativi/LEGGIMI.md) | Corpus **negativo** (A64 / TALO / Mach-O pre-firma; TALO in `negativi/talo/`) |
| [seedbc-v1.md](seedbc-v1.md) | Formato bytecode Seed (seedbc v1: magia, LE, versionato) |
| [seedbc-opcode.yml](seedbc-opcode.yml) | Lessico opcode seedbc v1 (id → mnemonico) |
| [memoria-posseduta/](memoria-posseduta/) | PNT-0326 Accettata: quarto membro nel frame, possesso esclusivo e negativi di proprietà |
| [prestiti/](prestiti/) | PNT-0327 Accettata: prestito immutabile call-scoped, accesso/lunghezza e negativi di proprietà; PNT-0425 Bozza: fusione candidata in T0Z1/RIG1 senza nuovo profilo |
| [doppio-prestito/](doppio-prestito/) | PNT-0328 Accettata: due prestiti immutabili simultanei e proprietari distinti; PNT-0426 Bozza: fusione candidata in T0Z1/RIG1 e ABI `X0`/`X1` senza nuovo profilo |
| [aggregati/](aggregati/) | PNT-0323/0324 Accettate e PNT-0373…0389 Bozze: coppie e vettori, componenti calcolate, legami locali, parametri, composizione fra chiamate, risultati calcolati da procedure distinte, riuso interprocedurale e ricomposizione di consumatori |
| [moduli/](moduli/) | PNT-0330 Accettata: libreria/principale sorgente e corpus negativo di interfaccia; PNT-0427 Bozza: stessi ingressi nella RIG1 comune senza nuovo profilo |
| [moduli-multipli/](moduli-multipli/) | PNT-0331…0347 Accettate: TALI v1, firme, diamante condiviso, TALP, piano topologico ed emissione generale; PNT-0428…0433 Bozze: fino a due TALI e tre TALO separati, firme 0/1/2 e collegamento per nome nella stessa invocazione pubblica |
| [ri-minima/](ri-minima/) | PNT-0350…0358 Accettate: riferimento RIM1, ingresso esterno e TRD1; PNT-0412…0479 Bozze: comando sorgente unificato senza profilo pubblico, percorsi RIM1/T0Z1/RIG1 e catena TALI/TALO separata, TFD1/TRG1 |
| [funzionale-ricorsivo/](funzionale-ricorsivo/) | PNT-0360 Bozza: Fibonacci ricorsivo e rifiuti della disciplina di diminuzione |
| [nucleo-semantico/](nucleo-semantico/) | PNT-0361…0426 e PNT-0443…0479 Bozze: `funzione`, TALE-0 centrale, percorsi scalari con legami, iterazione, descrittore copiabile, cella posseduta, prestiti distinti e classi composte fino alla coordinatrice con ingresso totalizzato prodotto da una procedura di fase distinta; PNT-0465…0475 sviluppano trasporto e politica finale su tre risultati, mentre PNT-0476…0479 portano nel comando PNT-0407…0410 fino a verificatori binari e ripiego scalare; Fibonacci 55, fattoriale 120 e risultati 42/30/24/37/33/40 |

SPEC bootstrap (algoritmi, non implementazione host):
[`../../../src/bootstrap/SPEC-assemblatore.md`](../../../src/bootstrap/SPEC-assemblatore.md),
[`../../../src/bootstrap/SPEC-collegatore.md`](../../../src/bootstrap/SPEC-collegatore.md),
[`../../../src/bootstrap/SPEC-seed-vm.md`](../../../src/bootstrap/SPEC-seed-vm.md).

Oracolo Mach-O (prova host, **non** `taleld`):
[`../../../strumenti/macho42-ref.py`](../../../strumenti/macho42-ref.py).
Vettore pre-firma riproducibile:

```bash
python3 strumenti/macho42-ref.py --no-sign \
  --out docs/normativa/vettori/exit42.macho.pre.bin
```

## Verifiche host (senza `TOOLCHAIN_READY`)

| Target | Script | Cosa controlla |
| --- | --- | --- |
| `make verifica-vettori` | [`verifica-vettori.py`](../../../strumenti/verifica-vettori.py) | Golden TALO/A64 + magic/`__text`/`entryoff` sul pre-firma |
| `make verifica-decode` | [`verifica-decode.py`](../../../strumenti/verifica-decode.py) | Encode↔decode A64 (catalogo + exit42) |
| `make verifica-talo` | [`verifica-talo.py`](../../../strumenti/verifica-talo.py) | Validatore TALO v1 + corpus `negativi/talo/` |
| `make verifica-negativi` | [`verifica-negativi.py`](../../../strumenti/verifica-negativi.py) | Corpus [`negativi/`](negativi/LEGGIMI.md) effettivamente rifiutato |
| `make verifica-onda-c` | [`seed-interprete.py`](../../../strumenti/seed-interprete.py) | Seed exit42 vs golden TALO/Mach-O |
| `make verifica-exit42-tale` | [`verifica-exit42-tale.py`](../../../strumenti/verifica-exit42-tale.py) | PNT-0016 canone + negativi `tale/` (≠ `talec`) |
| `make verifica-profili-f3-tale` | [`verifica-profili-f3-tale.py`](../../../strumenti/verifica-profili-f3-tale.py) | PNT-0017…0315: 299 canoni e 841 negativi F3a…F3km (≠ `talec`) |
| `make verifica-memoria-tale` | [`verifica-funzioni-tale.py`](../../../strumenti/verifica-funzioni-tale.py) | PNT-0326 Accettata: `T0M1`, frame AArch64, TALO e Mach-O nel prodotto canonico |
| `make verifica-prestiti-tale` | [`verifica-funzioni-tale.py`](../../../strumenti/verifica-funzioni-tale.py) | PNT-0327 Accettata: `T0R1`, prestito immutabile call-scoped nel prodotto Seed e nell'oracolo |
| `make verifica-doppio-prestito-tale` | [`verifica-funzioni-tale.py`](../../../strumenti/verifica-funzioni-tale.py) | PNT-0328 Accettata: `T0B1`, due prestiti in `X0`/`X1` nel prodotto Seed e nell'oracolo |
| `make verifica-moduli-sorgente-tale` | [`verifica-moduli-sorgente-tale.py`](../../../strumenti/verifica-moduli-sorgente-tale.py) | PNT-0330 Accettata: due sorgenti, interfaccia qualificata e due TALO; PNT-0427 Bozza: RIG1 comune, TFD1 per unità e Mach-O |
| `make verifica-moduli-multipli-tale` | [`verifica-moduli-multipli-tale.py`](../../../strumenti/verifica-moduli-multipli-tale.py) | PNT-0331 Accettata: due simboli, due rilocazioni e destinazioni distinte |
| `make verifica-interfaccia-moduli-tale` | [`verifica-interfaccia-moduli-tale.py`](../../../strumenti/verifica-interfaccia-moduli-tale.py) | PNT-0332 Accettata: TALI parametrica, CRC e rifiuti ostili |
| `make verifica-interfaccia-pubblica-tale` | [`verifica-interfaccia-pubblica-tale.py`](../../../strumenti/verifica-interfaccia-pubblica-tale.py) | PNT-0428…0433 Bozze: comando pubblico, fino a due TALI e tre TALO conservabili, firme 0/1/2 e uscita nativa 42 |
| `make verifica-codegen-interfaccia-tale` | [`verifica-codegen-interfaccia-tale.py`](../../../strumenti/verifica-codegen-interfaccia-tale.py) | PNT-0333 Accettata: permutazioni di simboli/rilocazioni e linker per nome |
| `make verifica-importi-parametrici-tale` | [`verifica-importi-parametrici-tale.py`](../../../strumenti/verifica-importi-parametrici-tale.py) | PNT-0334 Accettata: uno/due importi, TALI minima e layout TALO derivato |
| `make verifica-firme-interfaccia-tale` | [`verifica-firme-interfaccia-tale.py`](../../../strumenti/verifica-firme-interfaccia-tale.py) | PNT-0335 Accettata: firme TALI unarie/nullarie e codegen senza argomento sintetico |
| `make verifica-firme-binarie-tale` | [`verifica-firme-binarie-tale.py`](../../../strumenti/verifica-firme-binarie-tale.py) | PNT-0336 Accettata: firma omogenea binaria, argomenti `X0`/`X1` e collegamento a `_somma` |
| `make verifica-tre-moduli-tale` | [`verifica-tre-moduli-tale.py`](../../../strumenti/verifica-tre-moduli-tale.py) | PNT-0337 Accettata: due TALI autonome, tre TALO e composizione fra librerie |
| `make verifica-dipendenza-transitiva-tale` | [`verifica-dipendenza-transitiva-tale.py`](../../../strumenti/verifica-dipendenza-transitiva-tale.py) | PNT-0338 Accettata: una libreria non foglia importa e chiama un'altra libreria |
| `make verifica-grafo-diamante-tale` | [`verifica-grafo-diamante-tale.py`](../../../strumenti/verifica-grafo-diamante-tale.py) | PNT-0339 Accettata: due librerie condividono una dipendenza e quattro TALO sono collegati |
| `make verifica-ordine-oggetti-tale` | [`verifica-ordine-oggetti-tale.py`](../../../strumenti/verifica-ordine-oggetti-tale.py) | PNT-0340 Accettata: normalizzazione e rifiuto di duplicati/estranei |
| `make verifica-pacchetto-oggetti-tale` | [`verifica-pacchetto-oggetti-tale.py`](../../../strumenti/verifica-pacchetto-oggetti-tale.py) | PNT-0341 Accettata: parsing TALP, consumo esatto e rifiuto di pacchetti ostili |
| `make verifica-pacchetto-parametrico-tale` | [`verifica-pacchetto-parametrico-tale.py`](../../../strumenti/verifica-pacchetto-parametrico-tale.py) | PNT-0342 Accettata: TALP v2 con conteggio 2–4 e selezione del profilo |
| `make verifica-grafo-metadati-tale` | [`verifica-grafo-metadati-tale.py`](../../../strumenti/verifica-grafo-metadati-tale.py) | PNT-0343 Accettata: ruoli del diamante da importi e definizioni TALO, con validazione finale separata |
| `make verifica-ordinamento-topologico-tale` | [`verifica-ordinamento-topologico-tale.py`](../../../strumenti/verifica-ordinamento-topologico-tale.py) | PNT-0344 Accettata: risoluzione univoca, piano stabile, rinomina e rifiuto dei cicli |
| `make verifica-piano-parametrico-tale` | [`verifica-piano-parametrico-tale.py`](../../../strumenti/verifica-piano-parametrico-tale.py) | PNT-0345 Accettata: unico piano N=2…4 e instradamento dei tre linker |
| `make verifica-pacchetto-topologico-tale` | [`verifica-pacchetto-topologico-tale.py`](../../../strumenti/verifica-pacchetto-topologico-tale.py) | PNT-0346/0349 Accettate: validazione TALP, piano N=2…5 da simboli e validazione finale separata |
| `make verifica-emissione-generale-tale` | [`verifica-emissione-generale-tale.py`](../../../strumenti/verifica-emissione-generale-tale.py) | PNT-0347/0348 Accettate: layout N=2…5, `CALL26`, quinto fornitore reale, rinomina e negativi |
| `make verifica-ri-minima-tale` | [`verifica-ri-minima-tale.py`](../../../strumenti/verifica-ri-minima-tale.py) | PNT-0350…0358 Accettate: RIM1 e parte posteriore; PNT-0412…0479 Bozze: comando unico per quindici classi storiche, diciotto grafi scalari e sette classi RIG1 composte, incluse le politiche finali, verificatori unari o binari, ripiego scalare, equivalenza e TFD1/TRD1/TRG1 |
| `make verifica-funzionale-ricorsivo-tale` | [`verifica-funzioni-tale.py`](../../../strumenti/verifica-funzioni-tale.py) | PNT-0360 Bozza: oracolo TALE-0 testuale → AArch64 → TALO → Mach-O, `fibonacci(10) = 55`; non prodotto Seed/RIM1 |
| `make verifica-nucleo-semantico-tale` | [`verifica-nucleo-semantico-tale.py`](../../../strumenti/verifica-nucleo-semantico-tale.py) | PNT-0361…0411 e PNT-0418…0426 Bozze: RI a blocchi con dominanza, unioni, iterazione finita, vettore per valore, proprietario e uno o due prestiti, osservazioni calcolate, RIG1 canoniche e AArch64/TALO/Mach-O; PNT-0444/0445 sono coperte dalle prove `verifica-ri-minima-tale` e `prova-talec-ri-minima-vm` |
| `make verifica-tale0-semantica-seed` | [`verifica-tale0-semantica-seed.py`](../../../strumenti/verifica-tale0-semantica-seed.py) | PNT-0365/0367/0372…0411/0422…0426/0443…0479 Bozze: 73 forme di base, cinquantasette percorsi sorgente diretti e sessantaquattro varianti fino a `T0Z1`; confronto semantico e storico e ingressi ostili; PNT-0476…0479 riusano le forme PNT-0407…0410 |
| `make verifica-rig1-seed` | [`verifica-rig1-seed.py`](../../../strumenti/verifica-rig1-seed.py) | PNT-0366…0411 e PNT-0476…0479 Bozze: catena Seed separata fino a Fibonacci 55, fattoriale 120, unioni, prodotti e risultati composti; PNT-0476…0479 provano l'identità fra instradamento comune e abbassamento PNT-0407…0410; ingressi strutturali, semantici e di risorsa producono `TRG1` |
| `make verifica-seed-lower` | [`seed-lower.py`](../../../strumenti/seed-lower.py) | `.seed` ≡ golden `*.seedbc.bin` (Onda D; ≠ prodotto) |

Nessuno di questi script è `talec`, `taleas` o `taleld`.

### Catena e2e (Onda D + C3)

```text
.seed --(verifica-seed-lower)--> ≡ .seedbc.bin
     --(seed-run-taleas/taleld)--> golden TALO/Mach-O / exit 42
```

Dettaglio: [`src/bootstrap/onda-d/LEGGIMI.md`](../../../src/bootstrap/onda-d/LEGGIMI.md).
Verifica coerenza golden (TALO/A64 + magic/`__text`/`entryoff` sul pre-firma):
[`../../../strumenti/verifica-vettori.py`](../../../strumenti/verifica-vettori.py)
(`make verifica-vettori`).

Binario F — `Taleld` Seed sul golden TALO ≡ Mach-O pre-firma + mappa:
`make prova-taleld-exit42`
([`prova-taleld-exit42.py`](../../../strumenti/prova-taleld-exit42.py);
oracolo Onda C, non prodotto `taleld`).
Firma ad hoc + esecuzione del pre-firma (stadio separato, **non** `taleld`):
[`firma-e-run-exit42.md`](firma-e-run-exit42.md) · `make prova-exit42-run`
(solo Darwin arm64; su Linux lo script SKIP / CI con
`if: runner.os == 'macOS' && runner.arch == 'ARM64'`).

## Prova taleas exit42 (oracolo Onda C)

Percorso documentato Binario E: sorgente A64 → `taleas.seed` via interprete
host → confronto bit-identico con `exit42.talo.bin`.

```bash
make prova-taleas-exit42
```

Dettaglio e SHA-256: [`../../../prove/taleas-exit42.md`](../../../prove/taleas-exit42.md).

**Classificazione:** oracolo Onda C (PNT-0010), **non** prodotto `taleas` in
TALE; **non** attiva `TOOLCHAIN_READY`. Per TALO+Mach-O insieme resta
`make verifica-onda-c`.
