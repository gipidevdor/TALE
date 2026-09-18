<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Onda F — primo compilatore `talec`

Onda F porta la catena oltre TALE-Seed. Lo stato attuato comprende **F3km**
(`talec.seed`: F2 e i 299 profili F3a…F3km; testa normativa PNT-0317) e il
**nucleo di controllo** Accettato PNT-0318…0322 nel profilo canone nominato
`talec-funzioni*`. Il limite aritmetico corrente è una catena di 74 operandi,
con al massimo tre binding `sia`.

**Non** è previsto un F3kn (settantacinquesimo letterale): le soglie adiacenti
non aggiungono capacità semantica. [PNT-0316](../../../docs/normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)
e [PNT-0317](../../../docs/normativa/proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md)
sono **Accettate** ([#346](https://github.com/gpicchiarelli/TALE/issues/346)).
[PNT-0318](../../../docs/normativa/proposte/PNT-0318-funzioni-intere-minime.md)…
[PNT-0322](../../../docs/normativa/proposte/PNT-0322-iterazione-limitata-riduzione.md)
sono **Accettate** ([#347](https://github.com/gpicchiarelli/TALE/issues/347)).

PNT-0323…0328 / 0329…0349 sono **Accettate** (aggregati, prestiti, moduli fino a
cinque TALO); PNT-0350…0358 sono **Accettate** (RIM1; [#355](https://github.com/gpicchiarelli/TALE/issues/355));
PNT-0360+ restano **Bozze**. La coda Accettata
aggiunge aggregati indicizzabili totalizzati, fino al vettore nominabile compatto passato
per valore tra procedure, al vettore da quattro membri posseduto dal frame e
fino a due prestiti immutabili limitati alla chiamata e un profilo minimo di
moduli sorgente con esportazione e uso qualificato, fino a due simboli
pubblici ordinati e due rilocazioni distinte, quindi a una TALI v1 autonoma
con conteggio parametrico, al codegen/linker risolto per nome e a firme
nullarie/binarie consumate dal codegen.
PNT-0337 separa inoltre due librerie con TALI autonome e collega tre TALO.
PNT-0338 rende una delle librerie non foglia e conserva le sue rilocazioni
esterne fino al collegamento transitivo.
PNT-0339 aggiunge un secondo ramo che condivide `algebra`, formando un diamante
chiuso di quattro moduli.
PNT-0340 rende indipendente l'ordine di ingresso dei quattro TALO.
PNT-0341 racchiude gli stessi oggetti nel contenitore auto-delimitante TALP v1.
PNT-0342 aggiunge TALP v2 con conteggio parametrico da due a quattro TALO.
PNT-0343 deriva i ruoli del diamante dalle sezioni `SIMBOLI` e `STRINGHE` TALO,
mantenendo separata la validazione integrale dell'oggetto.
PNT-0344 risolve gli importi senza catalogo di nomi, costruisce un piano
topologico stabile e rifiuta cicli e simboli irrisolti.
PNT-0345 applica lo stesso pianificatore ai conteggi da due a quattro e
instrada tre emettitori già verificati.
PNT-0346 integra TALP v2 e piano: valida ed estrae gli oggetti, quindi li
ordina dai simboli senza classificarne prima il contenuto completo.
PNT-0347 deriva dal grafo il layout e applica le rilocazioni `CALL26` con un
solo emettitore, senza selezionare un linker per conteggio.
PNT-0348 estende lo stesso pianificatore ed emettitore a cinque TALO; il nuovo
fornitore `_identita` è realmente chiamato e la VM conserva l'uscita 42.
PNT-0349 trasporta lo stesso grafo in TALP v2, validando cinque intervalli
prima di pianificazione ed emissione.
PNT-0350 rende osservabile una rappresentazione intermedia minima, tipizzata,
serializzabile e indipendente da AArch64; PNT-0351 vi aggiunge sequenza byte e
testo UTF-8 compatti, PNT-0352 il loro passaggio per valore, PNT-0353
l'inoltro lungo più chiamate, PNT-0354 una vista byte call-scoped con
puntatore e lunghezza separati, PNT-0355 la prima somma di lunghezza provata e
PNT-0356 il suo trasporto tramite un legame immutabile verificato, PNT-0357
l'ingresso RIM1 esterno della parte posteriore e PNT-0358 la diagnostica
strutturata `TRD1` sugli ingressi illeciti.
La parte posteriore valida e consuma direttamente
tutti i dieci profili, senza ricostruire TALE-0.
Frontend, TALE-0, backend e collegamento RIM1 sono attuati in Seed e coperti
dalle PNT-0318…0358 Accettate. Le estensioni PNT-0359+ restano distinte.
Il prodotto RIM1 è separato in due SeedBC da 50.559 e 30.495 byte. Il confine
RIM1 da 421 byte e il Mach-O finale coincidono byte per byte con il prodotto
monolitico storico da 64.780 byte. L'uscita del primo stadio alimenta come file
esterno l'involucro seedbc v1 della parte posteriore; il prodotto Seed conserva
l'autorità di validazione e produce codice, posizione e formato diagnostico.

## Catena dimostrata

```text
.tale
  └─ talec.seed / seed-vm → A64
       └─ taleas.seed     → TALO
            └─ taleld.seed → Mach-O pre-firma
                 └─ firma ad hoc → processo con uscita 42
```

La firma ad hoc è una verifica locale della piattaforma, non parte
dell’artefatto deterministico pre-firma.

## Componenti

| Componente | Ruolo |
| --- | --- |
| [`talec.seed`](../../seed/talec.seed) | lexer, parser LL(1), diagnostica e generazione A64/TALO |
| [`talec.seedbc.bin`](../../seed/talec.seedbc.bin) | ingresso VM `TalecExit42` (8.123 byte) |
| [`talec-talo.seedbc.bin`](../../seed/talec-talo.seedbc.bin) | ingresso VM `TalecTaloExit42` (9.028 byte) |
| [`abbassa-talec.seedbc.bin`](../../seed/abbassa-talec.seedbc.bin) | fixture prodotto che emette `talec.seedbc` (32.538 byte) |
| [`verifica-profili-f3-tale.py`](../../../strumenti/verifica-profili-f3-tale.py) | oracolo host consolidato; non è `talec` |
| [`prova-talec-exit42.py`](../../../strumenti/prova-talec-exit42.py) | confronto host fra prodotto Seed, vettori e diagnostiche |
| [`talec-funzioni.seed`](../../seed/talec-funzioni.seed) | Profilo canone nominato PNT-0318…0328 Accettate: backend `BL`/`RET`, frame, salti, cicli, vettori per valore, memoria posseduta, prestiti call-scoped, TALO e linker Seed |
| [`talec-funzioni-frontend.seed`](../../seed/talec-funzioni-frontend.seed) | parser, forme `T0F1`…`T0B1`, nomi, tipi e diagnostiche prodotto |
| [`talec-funzioni-e2e.seedbc.bin`](../../seed/talec-funzioni-e2e.seedbc.bin) | catena VM unica da sorgente a Mach-O |
| [`talec-variabili-frontend.seedbc.bin`](../../seed/talec-variabili-frontend.seedbc.bin) | frontend VM dei legami locali PNT-0319 |
| [`talec-variabili-e2e.seedbc.bin`](../../seed/talec-variabili-e2e.seedbc.bin) | catena VM da sorgente con locali a Mach-O |
| [`talec-selezione-frontend.seedbc.bin`](../../seed/talec-selezione-frontend.seedbc.bin) | frontend VM della selezione pura PNT-0320 |
| [`talec-selezione-e2e.seedbc.bin`](../../seed/talec-selezione-e2e.seedbc.bin) | catena VM da selezione pura a Mach-O |
| [`talec-controllo-frontend.seedbc.bin`](../../seed/talec-controllo-frontend.seedbc.bin) | frontend VM degli ambiti e del controllo PNT-0321 |
| [`talec-controllo-e2e.seedbc.bin`](../../seed/talec-controllo-e2e.seedbc.bin) | catena VM da controllo condizionale a Mach-O |
| [`talec-iterazione-frontend.seedbc.bin`](../../seed/talec-iterazione-frontend.seedbc.bin) | frontend VM dell'iterazione limitata PNT-0322 |
| [`talec-iterazione-e2e.seedbc.bin`](../../seed/talec-iterazione-e2e.seedbc.bin) | catena VM da riduzione finita a Mach-O |
| [`talec-dati-frontend.seedbc.bin`](../../seed/talec-dati-frontend.seedbc.bin) | frontend VM della coppia indicizzabile PNT-0323 |
| [`talec-dati-e2e.seedbc.bin`](../../seed/talec-dati-e2e.seedbc.bin) | catena VM da visita della coppia a Mach-O |
| [`talec-aggregati-frontend.seedbc.bin`](../../seed/talec-aggregati-frontend.seedbc.bin) | frontend VM del vettore nominabile PNT-0324 |
| [`talec-aggregati-e2e.seedbc.bin`](../../seed/talec-aggregati-e2e.seedbc.bin) | catena VM da visita del vettore a Mach-O |
| [`talec-passaggio-aggregati-frontend.seedbc.bin`](../../seed/talec-passaggio-aggregati-frontend.seedbc.bin) | frontend VM del parametro `Vettore` PNT-0325 |
| [`talec-passaggio-aggregati-e2e.seedbc.bin`](../../seed/talec-passaggio-aggregati-e2e.seedbc.bin) | catena VM dal passaggio per valore a Mach-O |
| [`talec-memoria-frontend.seedbc.bin`](../../seed/talec-memoria-frontend.seedbc.bin) | frontend VM della memoria posseduta PNT-0326 |
| [`talec-memoria-e2e.seedbc.bin`](../../seed/talec-memoria-e2e.seedbc.bin) | catena VM dal vettore posseduto nel frame a Mach-O |
| [`talec-prestiti-frontend.seedbc.bin`](../../seed/talec-prestiti-frontend.seedbc.bin) | frontend VM del prestito immutabile PNT-0327 |
| [`talec-prestiti-e2e.seedbc.bin`](../../seed/talec-prestiti-e2e.seedbc.bin) | catena VM dal prestito call-scoped a Mach-O |
| [`talec-doppio-prestito-frontend.seedbc.bin`](../../seed/talec-doppio-prestito-frontend.seedbc.bin) | frontend VM dei due prestiti PNT-0328 |
| [`talec-doppio-prestito-e2e.seedbc.bin`](../../seed/talec-doppio-prestito-e2e.seedbc.bin) | catena VM dal doppio prestito a Mach-O |
| [`taleld-moduli.seed`](../../seed/taleld-moduli.seed) | PNT-0329 Accettata: collegatore minimo di due oggetti TALO indipendenti |
| [`talec-modulo-libreria.seedbc.bin`](../../seed/talec-modulo-libreria.seedbc.bin) | VM: definizione separata di `_incrementa` |
| [`talec-modulo-principale.seedbc.bin`](../../seed/talec-modulo-principale.seedbc.bin) | VM: `_inizio` con riferimento esterno e `CALL26` |
| [`taleld-moduli.seedbc.bin`](../../seed/taleld-moduli.seedbc.bin) | VM: collegamento separato → Mach-O |
| [`talec-moduli-sorgente.seed`](../../seed/talec-moduli-sorgente.seed) | PNT-0330 Accettata: frontend delle due unità sorgente |
| [`talec-modulo-libreria-sorgente.seedbc.bin`](../../seed/talec-modulo-libreria-sorgente.seedbc.bin) | VM: libreria sorgente → TALO |
| [`talec-modulo-principale-sorgente.seedbc.bin`](../../seed/talec-modulo-principale-sorgente.seedbc.bin) | VM: principale sorgente → TALO esterno |
| [`talec-moduli-sorgente-e2e.seedbc.bin`](../../seed/talec-moduli-sorgente-e2e.seedbc.bin) | VM: due sorgenti separati → Mach-O |
| [`taleld-moduli-multipli.seed`](../../seed/taleld-moduli-multipli.seed) | PNT-0331 Accettata: linker di due simboli distinti |
| [`talec-moduli-multipli-sorgente.seed`](../../seed/talec-moduli-multipli-sorgente.seed) | PNT-0331 Accettata: frontend multi-simbolo |
| [`talec-modulo-libreria-multipla.seedbc.bin`](../../seed/talec-modulo-libreria-multipla.seedbc.bin) | VM: due esportazioni → TALO |
| [`talec-modulo-principale-multiplo.seedbc.bin`](../../seed/talec-modulo-principale-multiplo.seedbc.bin) | VM: due usi → TALO |
| [`talec-moduli-multipli-e2e.seedbc.bin`](../../seed/talec-moduli-multipli-e2e.seedbc.bin) | VM: due simboli → Mach-O |
| [`talec-interfaccia-moduli.seed`](../../seed/talec-interfaccia-moduli.seed) | PNT-0332 Accettata: formato TALI v1 parametrico |
| [`talec-interfaccia-matematica.seedbc.bin`](../../seed/talec-interfaccia-matematica.seedbc.bin) | VM: libreria → TALI |
| [`talec-principale-da-interfaccia.seedbc.bin`](../../seed/talec-principale-da-interfaccia.seedbc.bin) | VM: principale + TALI → TALO |
| [`talec-moduli-interfaccia-e2e.seedbc.bin`](../../seed/talec-moduli-interfaccia-e2e.seedbc.bin) | VM: catena TALI → Mach-O |
| [`talec-codegen-interfaccia.seed`](../../seed/talec-codegen-interfaccia.seed) | PNT-0333 Accettata: codegen e linker name-driven |
| [`talec-principale-importi-invertiti.seedbc.bin`](../../seed/talec-principale-importi-invertiti.seedbc.bin) | VM: importi invertiti → TALO |
| [`talec-moduli-codegen-interfaccia.seedbc.bin`](../../seed/talec-moduli-codegen-interfaccia.seedbc.bin) | VM: linker per nome → Mach-O |
| [`talec-importi-parametrici.seed`](../../seed/talec-importi-parametrici.seed) | PNT-0334 Accettata: parsing e layout iterati |
| [`talec-principale-un-importo.seedbc.bin`](../../seed/talec-principale-un-importo.seedbc.bin) | VM: un importo → TALO dinamico |
| [`talec-moduli-importi-parametrici.seedbc.bin`](../../seed/talec-moduli-importi-parametrici.seedbc.bin) | VM: catena parametrica → Mach-O |
| [`talec-firme-interfaccia.seed`](../../seed/talec-firme-interfaccia.seed) | PNT-0335 Accettata: firme TALI unarie/nullarie |
| [`talec-interfaccia-firme.seedbc.bin`](../../seed/talec-interfaccia-firme.seedbc.bin) | VM: libreria → TALI a firme miste |
| [`talec-principale-firma-nullaria.seedbc.bin`](../../seed/talec-principale-firma-nullaria.seedbc.bin) | VM: `costante()` → TALO |
| [`talec-moduli-firma-nullaria.seedbc.bin`](../../seed/talec-moduli-firma-nullaria.seedbc.bin) | VM: firma nullaria → Mach-O |
| [`talec-firme-binarie.seed`](../../seed/talec-firme-binarie.seed) | PNT-0336 Accettata: firma binaria omogenea e ABI `X0`/`X1` |
| [`talec-interfaccia-firme-binarie.seedbc.bin`](../../seed/talec-interfaccia-firme-binarie.seedbc.bin) | VM: libreria → TALI `[1,1,0,2]` |
| [`talec-principale-firma-binaria.seedbc.bin`](../../seed/talec-principale-firma-binaria.seedbc.bin) | VM: `somma(20, 22)` → TALO |
| [`talec-moduli-firma-binaria.seedbc.bin`](../../seed/talec-moduli-firma-binaria.seedbc.bin) | VM: firma binaria → Mach-O |
| [`talec-tre-moduli.seed`](../../seed/talec-tre-moduli.seed) | PNT-0337 Accettata: due librerie, due TALI e tre TALO |
| [`talec-tre-moduli.seedbc.bin`](../../seed/talec-tre-moduli.seedbc.bin) | VM: tre sorgenti separate → Mach-O |
| [`talec-dipendenza-transitiva.seed`](../../seed/talec-dipendenza-transitiva.seed) | PNT-0338 Accettata: applicazione → matematica → algebra |
| [`talec-dipendenza-transitiva.seedbc.bin`](../../seed/talec-dipendenza-transitiva.seedbc.bin) | VM: collegamento transitivo → Mach-O |
| [`talec-grafo-diamante.seed`](../../seed/talec-grafo-diamante.seed) | PNT-0339 Accettata: due rami condividono `algebra` |
| [`talec-grafo-diamante.seedbc.bin`](../../seed/talec-grafo-diamante.seedbc.bin) | VM: quattro TALO → Mach-O |
| [`talec-grafo-cinque.seed`](../../seed/talec-grafo-cinque.seed) | PNT-0348 Accettata: quinto TALO `_identita` e principale a tre importi |
| [`taleld-ordine-oggetti.seedbc.bin`](../../seed/taleld-ordine-oggetti.seedbc.bin) | VM: quattro TALO permutati → Mach-O canonico |
| [`taleld-pacchetto-oggetti.seedbc.bin`](../../seed/taleld-pacchetto-oggetti.seedbc.bin) | VM: contenitore TALP v1 → Mach-O canonico |
| [`taleld-pacchetto-parametrico{,-due,-tre}.seedbc.bin`](../../seed/taleld-pacchetto-parametrico.seedbc.bin) | VM: TALP v2 a 2–4 TALO → tre Mach-O canonici |
| [`taleld-pacchetto-topologico{,-due,-tre,-cinque}.seedbc.bin`](../../seed/taleld-pacchetto-topologico.seedbc.bin) | VM: TALP v2 → piano topologico N=2…5 → quattro Mach-O canonici |
| [`taleld-emissione-generale{,-due,-tre,-cinque}.seedbc.bin`](../../seed/taleld-emissione-generale.seedbc.bin) | VM: layout e rilocazioni generali N=2…5 → quattro Mach-O con uscita 42 |
| [`prova-talec-funzioni-vm.py`](../../../strumenti/prova-talec-funzioni-vm.py) | TALO e Mach-O prodotti dalla VM, rifiuto ingressi TALO ostili, esecuzione 42 |

Tutti gli artefatti rientrano nel `FILE_CAP` seedbc di 65.536 byte. La prova
`verifica-seed-lower-talec` esegue quindi il lower in Seed VM e confronta
l’uscita byte per byte; non usa più il precedente percorso di salto per
dimensione eccessiva.

## Verifiche

```bash
# Portabile: norma, vettori, diagnostiche e prodotto tramite oracolo host
make verifica-onda-f-host

# Compatibilità con un singolo profilo
make verifica-f3a-tale
make verifica-f3km-tale

# macOS Apple Silicon: artefatti realmente eseguiti dalla Seed VM
make verifica-onda-f-vm

# Nucleo Accettato PNT-0318…0358; PNT-0359+ restano Bozze nei target dedicati
make verifica-funzioni-tale prova-talec-funzioni-vm
make verifica-ri-minima-tale prova-talec-ri-minima-vm
make verifica-moduli-sorgente-tale prova-talec-moduli-sorgente-vm
make verifica-moduli-multipli-tale prova-talec-moduli-multipli-vm
make verifica-interfaccia-moduli-tale prova-talec-interfaccia-moduli-vm
make verifica-codegen-interfaccia-tale prova-talec-codegen-interfaccia-vm
make verifica-importi-parametrici-tale prova-talec-importi-parametrici-vm
make verifica-firme-interfaccia-tale prova-talec-firme-interfaccia-vm
make verifica-firme-binarie-tale prova-talec-firme-binarie-vm
make verifica-tre-moduli-tale prova-talec-tre-moduli-vm
make verifica-dipendenza-transitiva-tale prova-talec-dipendenza-transitiva-vm
make verifica-grafo-diamante-tale prova-talec-grafo-diamante-vm
make verifica-ordine-oggetti-tale prova-taleld-ordine-oggetti-vm
make verifica-pacchetto-oggetti-tale prova-taleld-pacchetto-oggetti-vm
make verifica-pacchetto-parametrico-tale prova-taleld-pacchetto-parametrico-vm
make verifica-grafo-metadati-tale prova-taleld-grafo-metadati-vm
make verifica-ordinamento-topologico-tale prova-taleld-ordinamento-topologico-vm
make verifica-piano-parametrico-tale prova-taleld-piano-parametrico-vm
make verifica-pacchetto-topologico-tale prova-taleld-pacchetto-topologico-vm
make verifica-emissione-generale-tale prova-taleld-emissione-generale-vm
```

`make verifica-profili-f3-tale` controlla in un’unica esecuzione:

- 299 profili, da F3a a F3km;
- 299 vettori canonici con risultato 42;
- 841 vettori negativi e i rispettivi codici diagnostici.

I target storici `verifica-f3X-tale` sono conservati tramite una regola
parametrica del `Makefile`.

## Confini di autorità

- Le PNT Accettate e [`INDICE.md`](../../../docs/normativa/INDICE.md) sono il
  canone; codice e prove non creano norma.
- Gli script Python sotto `strumenti/` sono oracoli di sviluppo ammessi da
  PNT-0005/PNT-0010; non sostituiscono gli strumenti ufficiali Seed.
- `.github/TOOLCHAIN_READY` attesta gli smoke del prodotto VM, non un
  compilatore TALE completo né la chiusura delle questioni del §50 fondativo.
- I golden `.seedbc.bin` e i body `.seed` sono path caldi: per rigenerarli si
  segue [`coordinamento-onde.md`](../../../docs/agentic/coordinamento-onde.md).

## Rigenerazione deterministica

Dopo una modifica autorizzata a `talec.seed`:

```bash
python3 strumenti/seed-emit-strutturato.py --talec --write
python3 strumenti/seed-emit-strutturato.py --talec-talo --write
python3 strumenti/genera-abbassa-fixture-embed.py --talec
python3 strumenti/seed-emit-strutturato.py --abbassa-talec --write
make verifica-talec-seedbc verifica-seed-lower-talec
```

Il controllo finale resta l’aggregato host più quello VM, quando la
piattaforma è disponibile.
