# `src/seed/` — sorgenti TALE-Seed

Sorgenti ufficiali **algoritmiche** degli strumenti della catena, in lessico
[PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) §5.2.1.
Estensione file: **`.seed`**.

Sono eseguibili via oracolo Onda C (`make verifica-onda-c`) e come prodotto
seedbc sulla Seed VM (`make seed-run-*`). Gli script Python di confronto sono
oracoli ospite; i file `.seed` sono le implementazioni ufficiali previste da
PNT-0005.

## Indice

| File | Ruolo |
| --- | --- |
| [`abbassa.seed`](abbassa.seed) | Lower Seed: profili taleas / taleld / **talec** (F2b-8) |
| [`abbassa.seedbc.*`](abbassa.seedbc.bin) | Seedbc VM `AbbassaFixture` → ≡ taleas.seedbc |
| [`abbassa-taleld.seedbc.*`](abbassa-taleld.seedbc.bin) | Seedbc VM `AbbassaFixtureTaleld` → ≡ taleld.seedbc |
| [`abbassa-talec.seedbc.*`](abbassa-talec.seedbc.bin) | Seedbc VM `AbbassaFixtureTalec` → ≡ talec.seedbc |
| [`abbassa-taleld-strutturato.seedbc.*`](abbassa-taleld-strutturato.seedbc.bin) | Seedbc VM fixture → ≡ taleld-strutturato (F2b-11) |
| [`taleas.seed`](taleas.seed) | Assemblatore Seed: profilo exit42 + encode catalogo (MOVK/RET/MOVZ-P3) |
| [`taleas.seedbc.bin`](taleas.seedbc.bin) / [`.hex`](taleas.seedbc.hex) | Abbassamento seedbc v1 di `TaleasExit42` (artefatto; non sostituisce `.seed`) |
| [`talec.seed`](talec.seed) | F2/F3a…F3km: parser LL(1) consolidato, diagnostiche, A64 e TALO |
| [`talec.seedbc.*`](talec.seedbc.bin) | Seedbc VM ingresso `TalecExit42` → A64 |
| [`talec-talo.seedbc.*`](talec-talo.seedbc.bin) | Seedbc VM ingresso `TalecTaloExit42` → TALO |
| [`talec-funzioni.seed`](talec-funzioni.seed) | PNT-0318…0328/0350…0358/0366…0375 Bozze: parti posteriori AArch64 per RIM1 e RIG1, `MUL`, parametri di blocco, prodotto e somma binari, ingressi separati e diagnostiche TRD1/TRG1 |
| [`talec-funzioni-frontend.seed`](talec-funzioni-frontend.seed) | PNT-0318…0328/0351…0356/0365…0375 Bozze: parser storico, prima produzione diretta `TALE → T0Z1`, migrazione dei formati storici, legame composto condiviso, abbassamento RIG1, ambiti, tipi, UTF-8 e diagnostica TFD1 |
| [`talec-tale0-semantica.seedbc.*`](talec-tale0-semantica.seedbc.bin) | PNT-0365/0367/0372…0375 Bozze: prodotto Seed dai formati storici o dal primo ingresso diretto alla TALE-0 centrale binaria `T0Z1`, senza sorgente incorporato |
| [`talec-rig1.seedbc.*`](talec-rig1.seedbc.bin) | PNT-0366/0372…0375 Bozze: abbassatore Seed `T0Z1` → RI generale binaria `RIG1`, con categorie funzione/procedura e prodotti diretto, nominato e riusato; RIM1 resta invariata |
| [`talec-rig1-validatore.seedbc.*`](talec-rig1-validatore.seedbc.bin) | PNT-0366 Bozza: validatore Seed strutturale e semantico `RIG1`, incluse firme di chiamata, nomi, raggiungibilità e sottrazione guardata |
| [`talec-rig1-backend.seedbc.*`](talec-rig1-backend.seedbc.bin) | PNT-0366 Bozza: parte posteriore Seed `RIG1` → AArch64/TALO oppure diagnostica TRG1 |
| [`taleld-rig1.seedbc.*`](taleld-rig1.seedbc.bin) | PNT-0004 e PNT-0364/0366 Bozze: TALO RIG1 → Mach-O pre-firma oppure diagnostica TRG1 |
| [`talec-funzioni-e2e.seedbc.*`](talec-funzioni-e2e.seedbc.bin) | VM: sorgente → TALE-0 → TALO → Mach-O pre-firma |
| [`talec-funzioni.seedbc.*`](talec-funzioni.seedbc.bin) | Seedbc VM → TALO funzioni da 274 byte |
| [`talec-funzioni-macho.seedbc.*`](talec-funzioni-macho.seedbc.bin) | Seedbc VM → Mach-O pre-firma da 20.480 byte |
| [`talec-variabili-frontend.seedbc.*`](talec-variabili-frontend.seedbc.bin) | VM: sorgente con locali → forma `T0V1` |
| [`talec-variabili-e2e.seedbc.*`](talec-variabili-e2e.seedbc.bin) | VM: sorgente con locali → `T0V1` → TALO → Mach-O pre-firma |
| [`talec-selezione-frontend.seedbc.*`](talec-selezione-frontend.seedbc.bin) | VM: sorgente con selezione pura → forma `T0S1` |
| [`talec-selezione-e2e.seedbc.*`](talec-selezione-e2e.seedbc.bin) | VM: sorgente → `T0S1` → TALO → Mach-O pre-firma |
| [`talec-controllo-frontend.seedbc.*`](talec-controllo-frontend.seedbc.bin) | VM: sorgente con ambiti e controllo → forma `T0C1` |
| [`talec-controllo-e2e.seedbc.*`](talec-controllo-e2e.seedbc.bin) | VM: sorgente → `T0C1` → TALO → Mach-O pre-firma |
| [`talec-ri-minima.seedbc.*`](talec-ri-minima.seedbc.bin) | VM: `VistaByte` → `T0W1` → RIM1 profilo 9 serializzata e validata |
| [`talec-ri-minima-backend-e2e.seedbc.*`](talec-ri-minima-backend-e2e.seedbc.bin) | VM: file RIM1 esterno → TALO/Mach-O oppure diagnostica TRD1; parte posteriore separata da 30.495 byte |
| [`talec-ri-minima-e2e.seedbc.*`](talec-ri-minima-e2e.seedbc.bin) | VM: `VistaByte` → `T0W1` → RIM1 profilo 9 → TALO diretto → Mach-O pre-firma |
| [`talec-iterazione-frontend.seedbc.*`](talec-iterazione-frontend.seedbc.bin) | VM: sorgente con riduzione finita → forma `T0I1` |
| [`talec-iterazione-e2e.seedbc.*`](talec-iterazione-e2e.seedbc.bin) | VM: sorgente → `T0I1` → TALO → Mach-O pre-firma |
| [`talec-dati-frontend.seedbc.*`](talec-dati-frontend.seedbc.bin) | VM: coppia letterale indicizzabile → forma `T0D1` |
| [`talec-dati-e2e.seedbc.*`](talec-dati-e2e.seedbc.bin) | VM: sorgente → `T0D1` → TALO → Mach-O pre-firma |
| [`talec-aggregati-frontend.seedbc.*`](talec-aggregati-frontend.seedbc.bin) | VM: vettore immutabile nominabile → forma `T0A1` |
| [`talec-aggregati-e2e.seedbc.*`](talec-aggregati-e2e.seedbc.bin) | VM: sorgente → `T0A1` → TALO → Mach-O pre-firma |
| [`talec-passaggio-aggregati-frontend.seedbc.*`](talec-passaggio-aggregati-frontend.seedbc.bin) | VM: parametro `Vettore` per valore → forma `T0P1` |
| [`talec-passaggio-aggregati-e2e.seedbc.*`](talec-passaggio-aggregati-e2e.seedbc.bin) | VM: sorgente → `T0P1` → TALO → Mach-O pre-firma |
| [`talec-memoria-frontend.seedbc.*`](talec-memoria-frontend.seedbc.bin) | VM: vettore da quattro membri posseduto → forma `T0M1` |
| [`talec-memoria-e2e.seedbc.*`](talec-memoria-e2e.seedbc.bin) | VM: sorgente → `T0M1` → TALO → Mach-O pre-firma |
| [`talec-prestiti-frontend.seedbc.*`](talec-prestiti-frontend.seedbc.bin) | VM: prestito immutabile call-scoped → forma `T0R1` |
| [`talec-prestiti-e2e.seedbc.*`](talec-prestiti-e2e.seedbc.bin) | VM: sorgente → `T0R1` → TALO → Mach-O pre-firma |
| [`talec-doppio-prestito-frontend.seedbc.*`](talec-doppio-prestito-frontend.seedbc.bin) | VM: due prestiti immutabili → forma `T0B1` |
| [`talec-doppio-prestito-e2e.seedbc.*`](talec-doppio-prestito-e2e.seedbc.bin) | VM: sorgente → `T0B1` → TALO → Mach-O pre-firma |
| [`taleld-moduli.seed`](taleld-moduli.seed) | PNT-0329 Bozza: validazione e collegamento di due oggetti TALO con una `CALL26` esterna |
| [`talec-modulo-libreria.seedbc.*`](talec-modulo-libreria.seedbc.bin) | VM: oggetto TALO indipendente che definisce `_incrementa` |
| [`talec-modulo-principale.seedbc.*`](talec-modulo-principale.seedbc.bin) | VM: oggetto TALO con `_inizio`, `_incrementa` esterno e rilocazione |
| [`taleld-moduli.seedbc.*`](taleld-moduli.seedbc.bin) | VM: due oggetti TALO → risoluzione simbolica → Mach-O pre-firma |
| [`talec-moduli-sorgente.seed`](talec-moduli-sorgente.seed) | PNT-0330 Bozza: frontend di due unità con `modulo`, `esporta` e `usa` qualificato |
| [`talec-modulo-libreria-sorgente.seedbc.*`](talec-modulo-libreria-sorgente.seedbc.bin) | VM: sorgente libreria → TALO che definisce `_incrementa` |
| [`talec-modulo-principale-sorgente.seedbc.*`](talec-modulo-principale-sorgente.seedbc.bin) | VM: sorgente principale → TALO con dipendenza esterna |
| [`talec-moduli-sorgente-e2e.seedbc.*`](talec-moduli-sorgente-e2e.seedbc.bin) | VM: due sorgenti → due TALO → Mach-O pre-firma |
| [`taleld-moduli-multipli.seed`](taleld-moduli-multipli.seed) | PNT-0331 Bozza: due simboli esterni, due rilocazioni e collegamento ordinato |
| [`talec-moduli-multipli-sorgente.seed`](talec-moduli-multipli-sorgente.seed) | PNT-0331 Bozza: frontend con due esportazioni e due usi qualificati |
| [`talec-modulo-libreria-multipla.seedbc.*`](talec-modulo-libreria-multipla.seedbc.bin) | VM: libreria sorgente → TALO con `_incrementa` e `_raddoppia` |
| [`talec-modulo-principale-multiplo.seedbc.*`](talec-modulo-principale-multiplo.seedbc.bin) | VM: principale → TALO con due `CALL26` |
| [`talec-moduli-multipli-e2e.seedbc.*`](talec-moduli-multipli-e2e.seedbc.bin) | VM: due sorgenti multi-simbolo → Mach-O pre-firma |
| [`talec-interfaccia-moduli.seed`](talec-interfaccia-moduli.seed) | PNT-0332 Bozza: produttore, validatore e consumatore TALI v1 |
| [`talec-interfaccia-matematica.seedbc.*`](talec-interfaccia-matematica.seedbc.bin) | VM: sorgente libreria → TALI v1 |
| [`talec-principale-da-interfaccia.seedbc.*`](talec-principale-da-interfaccia.seedbc.bin) | VM: sorgente principale + TALI → TALO |
| [`talec-moduli-interfaccia-e2e.seedbc.*`](talec-moduli-interfaccia-e2e.seedbc.bin) | VM: catena con confine TALI → Mach-O pre-firma |
| [`talec-codegen-interfaccia.seed`](talec-codegen-interfaccia.seed) | PNT-0333 Bozza: simboli, rilocazioni e linker risolti per nome |
| [`talec-principale-importi-invertiti.seedbc.*`](talec-principale-importi-invertiti.seedbc.bin) | VM: importi invertiti → TALO con rilocazioni `[1,0]` |
| [`talec-moduli-codegen-interfaccia.seedbc.*`](talec-moduli-codegen-interfaccia.seedbc.bin) | VM: codegen/linker per nome → Mach-O pre-firma |
| [`talec-importi-parametrici.seed`](talec-importi-parametrici.seed) | PNT-0334 Bozza: piano iterato di importi e layout TALO derivato |
| [`talec-principale-un-importo.seedbc.*`](talec-principale-un-importo.seedbc.bin) | VM: sorgente con un importo + TALI → TALO da 261 byte |
| [`talec-moduli-importi-parametrici.seedbc.*`](talec-moduli-importi-parametrici.seedbc.bin) | VM: catena parametrica → Mach-O pre-firma |
| [`talec-firme-interfaccia.seed`](talec-firme-interfaccia.seed) | PNT-0335 Bozza: firme TALI unarie/nullarie e codegen conforme all'arità |
| [`talec-interfaccia-firme.seedbc.*`](talec-interfaccia-firme.seedbc.bin) | VM: libreria → TALI con firme `[1,1,0]` |
| [`talec-principale-firma-nullaria.seedbc.*`](talec-principale-firma-nullaria.seedbc.bin) | VM: `costante()` → TALO senza argomento sintetico |
| [`talec-moduli-firma-nullaria.seedbc.*`](talec-moduli-firma-nullaria.seedbc.bin) | VM: catena a firma nullaria → Mach-O pre-firma |
| [`talec-firme-binarie.seed`](talec-firme-binarie.seed) | PNT-0336 Bozza: firma TALI binaria omogenea e argomenti ABI `X0`/`X1` |
| [`talec-interfaccia-firme-binarie.seedbc.*`](talec-interfaccia-firme-binarie.seedbc.bin) | VM: libreria → TALI con firme `[1,1,0,2]` |
| [`talec-principale-firma-binaria.seedbc.*`](talec-principale-firma-binaria.seedbc.bin) | VM: `somma(20, 22)` → TALO con due argomenti |
| [`talec-moduli-firma-binaria.seedbc.*`](talec-moduli-firma-binaria.seedbc.bin) | VM: catena a firma binaria → Mach-O pre-firma |
| [`talec-tre-moduli.seed`](talec-tre-moduli.seed) | PNT-0337 Bozza: due librerie, due TALI e collegamento di tre TALO |
| [`talec-dipendenza-transitiva.seed`](talec-dipendenza-transitiva.seed) | PNT-0338 Bozza: una libreria importa un'altra libreria e conserva rilocazioni esterne |
| [`talec-grafo-diamante.seed`](talec-grafo-diamante.seed) | PNT-0339 Bozza: due librerie condividono la stessa dipendenza `algebra` |
| [`talec-grafo-cinque.seed`](talec-grafo-cinque.seed) | PNT-0348 Bozza: quinto fornitore `_identita` realmente chiamato dall'ingresso |
| [`taleld-ordine-oggetti.seed`](taleld-ordine-oggetti.seed) | PNT-0340 Bozza: classifica e normalizza quattro TALO in ordine arbitrario |
| [`taleld-pacchetto-oggetti.seed`](taleld-pacchetto-oggetti.seed) | PNT-0341 Bozza: valida un contenitore TALP v1 e ne collega i quattro TALO |
| [`taleld-pacchetto-parametrico.seed`](taleld-pacchetto-parametrico.seed) | PNT-0342 Bozza: TALP v2 parametrico per due, tre o quattro TALO |
| [`taleld-grafo-metadati.seed`](taleld-grafo-metadati.seed) | PNT-0343 Bozza: deriva i ruoli del diamante da `SIMBOLI`/`STRINGHE` TALO |
| [`taleld-ordinamento-topologico.seed`](taleld-ordinamento-topologico.seed) | PNT-0344 Bozza: risolve importi, ordina il grafo e rileva i cicli |
| [`taleld-piano-parametrico.seed`](taleld-piano-parametrico.seed) | PNT-0345/0348 Bozza: un solo piano topologico per due, tre, quattro o cinque TALO |
| [`taleld-pacchetto-topologico.seed`](taleld-pacchetto-topologico.seed) | PNT-0346/0349 Bozze: TALP v2 validato, estratto e pianificato dai simboli fino a cinque TALO |
| [`taleld-emissione-generale.seed`](taleld-emissione-generale.seed) | PNT-0347/0348 Bozza: layout e rilocazioni `CALL26` derivati dal grafo TALO, fino a cinque oggetti |
| [`talec-interfaccia-algebra-tre.seedbc.*`](talec-interfaccia-algebra-tre.seedbc.bin) | VM: libreria `algebra` → TALI autonoma |
| [`talec-interfaccia-matematica-tre.seedbc.*`](talec-interfaccia-matematica-tre.seedbc.bin) | VM: libreria `matematica` → TALI autonoma |
| [`talec-principale-tre.seedbc.*`](talec-principale-tre.seedbc.bin) | VM: principale + due TALI → TALO con due importi |
| [`talec-tre-moduli.seedbc.*`](talec-tre-moduli.seedbc.bin) | VM: tre sorgenti → tre TALO → Mach-O pre-firma |
| [`talec-dipendenza-transitiva.seedbc.*`](talec-dipendenza-transitiva.seedbc.bin) | VM: catena transitiva principale → matematica → algebra → Mach-O |
| [`talec-{interfaccia-matematica-transitiva,matematica-transitiva,principale-transitivo}.seedbc.*`](talec-interfaccia-matematica-transitiva.seedbc.bin) | VM: prodotti intermedi osservabili della catena PNT-0338 |
| [`talec-grafo-diamante.seedbc.*`](talec-grafo-diamante.seedbc.bin) | VM: quattro sorgenti e dipendenza condivisa → Mach-O |
| [`talec-{interfaccia-calcolo-diamante,calcolo-diamante,principale-diamante}.seedbc.*`](talec-interfaccia-calcolo-diamante.seedbc.bin) | VM: prodotti intermedi osservabili del diamante PNT-0339 |
| [`taleld-ordine-oggetti.seedbc.*`](taleld-ordine-oggetti.seedbc.bin) | VM: oggetti permutati → Mach-O canonico |
| [`taleld-pacchetto-oggetti.seedbc.*`](taleld-pacchetto-oggetti.seedbc.bin) | VM: pacchetto TALP v1 → Mach-O canonico |
| [`taleld-pacchetto-parametrico{,-due,-tre}.seedbc.*`](taleld-pacchetto-parametrico.seedbc.bin) | VM: tre conteggi TALP v2 → tre Mach-O canonici |
| [`taleld-grafo-metadati.seedbc.*`](taleld-grafo-metadati.seedbc.bin) | VM: grafo derivato dai metadati TALO → Mach-O canonico |
| [`taleld-ordinamento-topologico.seedbc.*`](taleld-ordinamento-topologico.seedbc.bin) | VM: piano topologico deterministico → Mach-O canonico |
| [`taleld-piano-parametrico{,-due,-tre}.seedbc.*`](taleld-piano-parametrico.seedbc.bin) | VM: piani N=2…4 → tre Mach-O canonici |
| [`taleld-pacchetto-topologico{,-due,-tre,-cinque}.seedbc.*`](taleld-pacchetto-topologico.seedbc.bin) | VM: TALP v2 → piano topologico N=2…5 → quattro Mach-O canonici |
| [`taleld-emissione-generale{,-due,-tre,-cinque}.seedbc.*`](taleld-emissione-generale.seedbc.bin) | VM: un emettitore generale N=2…5 → quattro Mach-O con uscita 42 |
| [`taleld.seed`](taleld.seed) | Collegatore Seed: CRC + CODICE N∈0…255; `TaleldExit42` (VM strutturato) |
| [`taleld.seedbc.*`](taleld.seedbc.bin) | Golden C2 flattened exit42 (regressione; invariato F2b-9) |
| [`taleld-strutturato.seedbc.*`](taleld-strutturato.seedbc.bin) | Seedbc VM `TaleldExit42` (algoritmo host; ≡ macho canone) |
| [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md) | Sezione satellite: dettaglio `taleld` |

Lessico machine-readable: [`lessico-seed-v1.yml`](../../docs/normativa/vettori/lessico-seed-v1.yml).
Verifica (non esegue Seed): `make verifica-seed`.

## `abbassa` (`abbassa.seed`)

Lower **algoritmico** in Seed (Onda E3–E5): Passo 1–3 SPEC + emit flattened
taleas ≡ `taleas.seedbc.bin`.

- **Prodotto VM:** `abbassa.seedbc.*` / `abbassa-taleld.seedbc.*` strutturati
  (PNT-0012 Accettata); `make verifica-seed-lower-prodotto` (fixture taleas+taleld).
- **Host:** `make verifica-abbassa-host` (`Abbassa(taleas)` e `Abbassa(taleld)` ≡ golden).
- **Bootstrap:** `python3 strumenti/seed-emit-strutturato.py --write`.
- Gli emettitori Python sono oracoli di bootstrap; il lower prodotto è
  `abbassa.seedbc` eseguito dalla Seed VM.

### Procedure principali

| Procedura | Ruolo |
| --- | --- |
| `Abbassa(ingresso, n)` | Pipeline completa: UTF-8 + lunghezza → seedbc flattened o `[]` |
| `Passo1Lexer` / `Passo2Parser` / `Passo3ControlloModulo` | Passi SPEC 1–3 |
| `EmettiSeedbcTaleasCanone` | Solo emit flattened dal TALO canone (177 byte) |
| `AbbassaFixture` / `ProvaPassiFixture` | Smoke host senza passare i byte di `taleas.seed` |
| `AbbassaFixtureTalec` / `EmettiSeedbcTalecCanone` | Fixture VM → ≡ `talec.seedbc` (F2b-7/8) |
| `AbbassaFixtureTaleldStrutturato` / `EmettiSeedbcTaleldStrutturatoCanone` | Fixture VM → ≡ `taleld-strutturato` (F2b-11) |

Seed v1 non espone un operatore lunghezza: il chiamante passa `n` = numero di
byte UTF-8 di `ingresso`.

### Ponte host (traccia C)

Hook di regressione:
[`strumenti/verifica-abbassa-host.py`](../../strumenti/verifica-abbassa-host.py)
— **host di sviluppo**, analogia PNT-0010 / `seed-lower.py`. **Non** è
`taleas`/`taleld`/`abbassa` prodotto né path seed-vm (slice 2). Complemento host del path VM. Emissione strutturata: PNT-0012 Accettata + `abbassa.seedbc.*`.

```text
load abbassa.seed
ingresso ← byte di src/seed/taleas.seed
uscita  ← Abbassa(ingresso, len(ingresso))
cmp uscita ≡ src/seed/taleas.seedbc.bin
```

```bash
make verifica-abbassa-host
python3 strumenti/seed-interprete.py --seed src/seed/abbassa.seed --call AbbassaFixture
python3 strumenti/seed-interprete.py --seed src/seed/abbassa.seed --call EmettiSeedbcTaleasCanone
```

### Mappa sui passi SPEC

| Passo SPEC | Procedura Seed |
| --- | --- |
| 1 Lexer | `Passo1Lexer` (rifiuta `routine` / `->`; tabella nomi `procedura`) |
| 2 Parser | `Passo2Parser` (valida tabella) |
| 3 Controllo modulo | `Passo3ControlloModulo` (univocità + `TaleasExit42`) |
| 4 Emissione flattened taleas | `EmettiSeedbcFlattenedTaleas` / `EmettiSeedbcTaleasCanone` |

## `talec` (`talec.seed`)

Il compilatore Seed attua il sottoinsieme F2 e i profili F3a…F3km accettati
(PNT-0016…0315). Un solo analizzatore gestisce da zero a tre binding e da uno
a 74 operandi, con valutazione sinistra-associativa di `più`, `meno` e `per`.
Conserva i codici diagnostici normativi per lessico, sintassi, tipo e
semantica.

| Procedura | Ruolo |
| --- | --- |
| `AnalizzaTale` | ingresso pubblico del parser consolidato |
| `Talec` / `TalecCodice` | sorgente TALE → A64 testuale / 12 byte di codice |
| `TalecTalo` | sorgente TALE → oggetto TALO v1 |
| `DiagnosticaTale` | codice diagnostico stabile oppure elenco vuoto |
| `TalecExit42` / `TalecTaloExit42` | ingressi deterministici degli artefatti VM |

Gli artefatti strutturati misurano 8.123 byte (`talec.seedbc`) e 9.028 byte
(`talec-talo.seedbc`); la fixture `abbassa-talec.seedbc` misura 32.538 byte.
Sono quindi tutti sotto il limite seedbc di 65.536 byte e vengono verificati
dalla VM senza salti condizionali.

```bash
make verifica-profili-f3-tale   # 299 canoni + 841 negativi, oracolo
make verifica-talec-seedbc      # riproducibilità degli artefatti
make verifica-seed-lower-talec  # abbassa-talec sulla Seed VM
```

### Catene funzioni, controllo, iterazione, aggregati e memoria candidate

PNT-0318…0328 restano Bozze e non modificano il canone F3. Il sorgente
separato `talec-funzioni-frontend.seed` produce le forme binarie `T0F1`,
`T0V1`, `T0S1`, `T0C1`, `T0I1`, `T0D1`, `T0A1`, `T0P1`, `T0M1`, `T0R1` e `T0B1`, risolve parametri, legami e ambiti nell'ordine,
controlla tipi/arità e produce diagnostiche TFD1 con posizione. `talec-funzioni.seed` valida la forma
prima di consumarla, emette pila temporanea, frame locali, argomenti `X0`/`X1`,
`BL`/`RET`, simboli TALO dinamici e collega il Mach-O.

```bash
make verifica-funzioni-tale
make prova-talec-funzioni-vm
make verifica-tale0-semantica-seed
make prova-talec-tale0-semantica-vm
```

Il primo comando confronta 45 forme TALE-0 prodotte con l'oracolo, verifica 57
diagnostiche e genera/esegue 45 Mach-O. Il secondo esegue sulla macchina Seed
le catene verticali dedicate a funzioni, locali, selezione, controllo e
iterazione, incluse coppia totalizzata, vettore nominabile e passaggio del suo
descrittore compatto per valore in `X0`, più il vettore da quattro membri
posseduto dal frame e fino a due prestiti immutabili call-scoped distinti. Le PNT restano Bozze.

Il terzo comando confronta sette procedure, le loro sette varianti `funzione`,
quattro selezioni pure, inclusa quella annidata, un'alternativa funzionale su
parametro, una sottrazione letterale provata, il fattoriale moltiplicativo, tre forme di ricorsione diretta
disciplinata, una riduzione ramificata, un corpo con due destinazioni, una coppia
e una componente di tre funzioni mutuamente ricorsive,
oltre a una chiamata aciclica in avanti,
con la TALE-0 semantica centrale;
inoltre rifiuta ingressi ostili. Il quarto ricostruisce ed
esegue sulla macchina Seed il produttore `T0Z1`. `make verifica-rig1-seed` e
`make prova-talec-rig1-vm` verificano poi l'abbassatore `T0Z1` → `RIG1`,
byte-identico all'oracolo da 527 byte e capace di conservare Fibonacci 55;
il profilo PNT-0367 produce inoltre una RIG1 da 253 byte per fattoriale(5),
insieme al validatore strutturale e semantico e alla parte posteriore
`RIG1` → AArch64/TALO eseguiti come seedbc. Il TALO risultante misura 871 byte
ed è byte-identico all'oracolo; il TALO moltiplicativo misura 495 byte e
contiene `MUL` reale. PNT-0368 aggiunge un parametro di blocco e un arco con
argomento: la RIG1 da 245 byte produce un TALO da 478 byte e uscita 42.
PNT-0369 aggiunge un prodotto RI locale di due interi: costruzione e due
proiezioni attraversano la RIG1 da 95 byte, il TALO da 316 byte e il Mach-O
con uscita 42, senza aggiungere sintassi a TALE-Seed.
PNT-0370 aggiunge una somma RI locale: entrambe le iniezioni attraversano un
terminale esaustivo verso blocchi parametrizzati; la RIG1 da 305 byte produce
un TALO da 572 byte e un Mach-O con uscita 42.
PNT-0371 non estende TALE-Seed: l'oracolo della parte anteriore specializza una
coppia TALE statica nella RIG1 esistente da 80 byte; validatore, backend e
collegatore Seed producono un TALO da 292 byte e un Mach-O con uscita 42.
PNT-0372 chiude il tratto ospitante senza aggiungere costrutti a TALE-Seed: la
parte anteriore Seed produce T0D1 da 119 byte, la migra nella T0Z1 composta da
76 byte e la abbassa nella stessa RIG1 da 80 byte. La macchina Seed esegue tutti
gli stadi fino al Mach-O con uscita 42; la categoria `procedura` resta distinta.
PNT-0373 porta nello stesso percorso il primo prodotto nominato: il vettore
binario locale di `accesso-diretto.tale` attraversa T0A1 da 159 byte, viene
risolto e normalizzato nella T0Z1 da 76 byte, quindi produce RIG1 da 80 byte,
TALO da 292 byte e Mach-O con uscita 42. Il legame monouso non diventa memoria.
PNT-0374 conserva invece un legame composto T0Z1 quando entrambe le componenti
sono usate: T0A1 da 196 byte diventa T0Z1 da 130 byte, quindi RIG1 da 95 byte
con una sola costruzione, due proiezioni, TALO da 316 byte e uscita 42. Il
seedbc transitorio del percorso migrato misura 61.892 byte, sotto il limite di
65.536. PNT-0375 rende diretto il percorso candidato `TALE → T0Z1`: condivide
scanner e parser, non materializza T0A1 e riduce il seedbc transitorio a 32.825
byte. La T0Z1 da 130 byte è byte-identica a quella migrata; due varianti
testuali reali sono accettate e cinque forme fuori profilo sono rifiutate.
Quattro ingressi oltre il profilo di risorse sono
rifiutati con diagnostica `TRG1` prima dell'emissione. Il quarto artefatto `taleld-rig1.seedbc`
consuma il solo TALO, produce il Mach-O pre-firma da 20.480 byte byte-identico,
diagnostica cinque TALO ostili e termina con stato 55, 120 o 42 dopo la firma ad hoc.
Questi passaggi aggiungono strumenti di bootstrap, non capacità al linguaggio
TALE-Seed.

## `taleas` (questo file / `taleas.seed`)

Sorgente ufficiale di `taleas`: profilo **exit42** (TALO 177 byte) più encode
del catalogo A64 **oltre** exit42 (Slice 3). Pipeline SPEC:

```text
testo UTF-8 → Lexer → Analizzatore → Encode catalogo → Writer TALO v1
```

Uscita profilo 42 byte-identica a
[`exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin) (177 byte,
CRC-32 `0x891900BB`). **Nessun bump** dei golden C2 flattened: `TaleasExit42`
resta invariato.

### Oltre exit42 (Slice 3)

Formule `EncodeMovk64` / `EncodeRet` + verifiche catalogo
(`MOVZ-P3`, `MOVK-P1`/`P2`, `RET-P1`). Prove host:

```bash
make prova-taleas-catalogo
```

Non è ancora un assemblatore generico (lexer ancora ancorato al canone 42);
è il primo passo oltre il solo encode `movz`/`svc` del profilo exit42.

### Procedure principali

| Procedura | Ruolo |
| --- | --- |
| `Taleas(ingresso: Elenco[Byte]) -> Elenco[Byte]` | Punto d’ingresso: A64 testo → TALO, oppure `[]` se rifiuto |
| `TaleasExit42() -> Elenco[Byte]` | Convenienza: assembla il canone `exit42.a64.txt` incorporato |
| `Passo1Lexer` … `Passo4WriterTalo` | Passi SPEC 1–4 (profilo 42) |
| `EncodeMovk64` / `EncodeRet` | Encode catalogo oltre exit42 |
| `VerificaEncodeCatalogoOltreExit42` | Aggregato prove catalogo (host) |
| `TestoCanoneA64` | Byte UTF-8 del canone vettori (171 byte) |

Ingresso atteso (traguardo 42): buffer byte-identico a
`docs/normativa/vettori/exit42.a64.txt`.

### Mappa sui passi SPEC

| Passo SPEC | Procedura Seed |
| --- | --- |
| 1 Lexer A64 minimo | `Passo1Lexer`, `TokenExit42`, `TestoCanoneA64` |
| 2 Analizzatore LL(1) | `Passo2Analizzatore` |
| 3 Encode catalogo v1 | `EncodeMovz64`, `EncodeSvc`, `EncodeMovk64`, `EncodeRet`, `Passo3Encode` |
| 4 Writer TALO v1 | `Passo4WriterTalo`, descrittori, `VerificaTaloExit42` |

Profilo congelato exit42: tre istruzioni (`movz X0, #42`; `movz X16, #1`;
`svc #0x80`); simbolo `_inizio` iniettato dal writer (non letto dal testo).

### Convenzioni Seed

Lessico chiuso PNT-0006 §5.2.1; unica struttura composta `Elenco[Byte]`.

- letterale `Elenco[Byte]`: `[…]` / `[]`;
- indice: `e[i]` → `Byte`;
- `più` tra due `Elenco[Byte]`: concatenazione (`Unisci`);
- interi little-endian: `Pack16` / `Pack32`.

Impronta CRC-32 (SPEC §5.6): Seed v1 non ha operatori bit a bit; si usa il
valore normativo del golden (`0x891900BB`). Un CRC bit-a-bit completo richiederà
estensione normativa oltre il lessico congelato.

### Nota seedbc — `TaleasExit42` → 177 byte

Artefatto di abbassamento documentato (Onda C2a / PNT-0007), non prodotto
`taleas` ospite (PNT-0005). I `.seed` restano sorgente ufficiale.

| Artefatto | Ruolo |
| --- | --- |
| [`taleas.seedbc.bin`](taleas.seedbc.bin) | seedbc v1 (magia `SBCv`), little-endian |
| [`taleas.seedbc.hex`](taleas.seedbc.hex) | Stesso contenuto in hex tipografico |

**Mappa mentale (profilo exit42):** punto d’ingresso = `TaleasExit42` (come in
`taleas.seed`). Il body abbassato costruisce un `Elenco[Byte]` byte-identico a
[`exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin) (**177** byte)
tramite `elenco_vuoto` + (`push_u8` · `da_byte` · `concat`)×177, poi `halt`
(buffer di uscita = quel `Elenco`). Opcode: `seedbc-opcode.yml`; semantica:
`SPEC-seed-vm.md`; contenitore: `seedbc-v1.md`.

### Oracolo lower (Onda D) — non è prodotto

La riproducibilità `.seed` → seedbc è verificata da
[`strumenti/seed-lower.py`](../../strumenti/seed-lower.py) /
`make verifica-seed-lower` secondo
[`SPEC-seed-lower.md`](../bootstrap/SPEC-seed-lower.md).

- **Oracolo ≠ prodotto:** lo script host **non** è `taleas`/`taleld`
  (PNT-0005) e non abilita da solo `TOOLCHAIN_READY`. Onda E è chiusa: il
  lower prodotto è `abbassa` eseguito dalla Seed VM.
- Criterio: uscita **byte-identica** a `taleas.seedbc.bin` /
  `taleld.seedbc.bin` (layout flattened C2).
- Catena e2e: `.seed --(verifica-seed-lower)--> ≡ .seedbc.bin
  --(seed-run-*)--> golden / exit 42`.
- Documentazione onda: [`src/bootstrap/onda-d/LEGGIMI.md`](../bootstrap/onda-d/LEGGIMI.md).

### Riferimenti

- SPEC: `src/bootstrap/SPEC-assemblatore.md`
- Canone: `docs/normativa/vettori/exit42.a64.txt`, `exit42.talo.bin`
- Catalogo: `docs/normativa/vettori/catalogo-a64-minimo.yml`
- Collegatore Seed: [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md)
- PNT-0002, PNT-0003, PNT-0005, PNT-0006, PNT-0007
