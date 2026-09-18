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
| [`talec.seed`](talec.seed) | F2/F3a…F3km: parser LL(1) consolidato, diagnostiche, A64 e TALO (PNT-0317) |
| [`talec.seedbc.*`](talec.seedbc.bin) | Seedbc VM ingresso `TalecExit42` → A64 |
| [`talec-talo.seedbc.*`](talec-talo.seedbc.bin) | Seedbc VM ingresso `TalecTaloExit42` → TALO |
| [`talec-funzioni.seed`](talec-funzioni.seed) | Profilo canone nominato PNT-0318…0358 Accettate; estensioni PNT-0366…0426 Bozze nello stesso modulo: parti posteriori AArch64 per RIM1 e RIG1, `MUL`, blocchi, accessi totalizzati, descrittore vettore compatto, cella posseduta e uno o due prestiti call-scoped distinti; i valori conservano ordine e identità entro il contratto corrente, con ingressi separati e diagnostiche TRD1/TRG1 |
| [`talec-funzioni-frontend.seed`](talec-funzioni-frontend.seed) | Profilo canone nominato PNT-0318…0358 Accettate; estensioni PNT-0365…0426 e PNT-0443…0479 Bozze nello stesso modulo: analizzatore storico, grammatica scalare comune con legami, iterazione, dati compatti, possesso e uno o due prestiti immutabili, produzione diretta `TALE → T0Z1`, tabella nominale condivisa fra tre classi composte, raccolta delle testate separata dai corpi nella classe PNT-0406 ed espressioni aritmetiche con fino a due legami locali immutabili dipendenti e zero o un parametro `Intero` negli osservatori PNT-0411, incluse misure chiuse o locali e una coordinatrice unaria nominale con sequenza scalare di zero o una misura e ingresso derivabile da vettore compatto totalizzato, prodotto da uno dei due osservatori o da una procedura di fase distinta nell'involucro `principale`; PNT-0463…0474 sviluppano trasporto, selezione, recupero, riuso, inoltro e coesistenza degli esiti strutturati, PNT-0475 consegna tre `RisultatoIntero` distinti e ordinati a una politica finale a sette blocchi, PNT-0476 espone PNT-0407, PNT-0477 aggiunge il ripiego scalare PNT-0408, PNT-0478 espone i verificatori unari parametrici PNT-0409 e PNT-0479 quelli binari atteso/osservato PNT-0410; migrazioni storiche usate come oracolo e trasformazione RIG1 |
| [`talec-tale0-semantica.seedbc.*`](talec-tale0-semantica.seedbc.bin) | PNT-0365/0367/0372…0426 Bozze: prodotto Seed dai formati storici o dagli ingressi diretti alla TALE-0 centrale binaria `T0Z1`, inclusi descrittore vettore compatto, firma vettoriale, proprietario di frame e uno o due prestiti immutabili, senza sorgente incorporato; 57.088 byte |
| [`talec-rig1.seedbc.*`](talec-rig1.seedbc.bin) | PNT-0366/0372…0426 e PNT-0443…0479 Bozze: trasformatore Seed comune `T0Z1` → `RIG1` da 17.306 byte nel canone incorporato, con categorie, controllo, risultati composti, nomi parametrici, ambienti osservatore, coordinatrice con sequenza scalare `0…1`, ingresso da vettore compatto totalizzato, fase distinta, risultati diagnostici prodotti da chiamate nominate, recupero esplicito, inoltro identità, due risultati locali distinti, politica ternaria strutturata a sette blocchi e rami PNT-0407…0410 del comando, inclusi verificatori unari o binari e ripiego scalare nel quinto argomento ABI, oltre a proprietario e prestiti; RIM1 resta invariata |
| [`talec-rig1-validatore.seedbc.*`](talec-rig1-validatore.seedbc.bin) | PNT-0366/0419/0421…0426/0444…0475 Bozze: validatore Seed strutturale e semantico `RIG1`, incluse firme, parametri, record composti di dimensione parametrica, aritmetica degli osservatori come DAG senza definizioni morte, coordinatrice nominale, fase distinta, proiezioni ordinate, ritorno `RisultatoIntero`, verificatori binari, procedura identità, recupero con unione parametrica, due risultati locali distinti e politica ternaria strutturata, canonicalità del descrittore, proprietà della cella, durata e non alias dei prestiti; 58.367 byte |
| [`talec-rig1-backend.seedbc.*`](talec-rig1-backend.seedbc.bin) | PNT-0366/0419/0421…0426/0444…0475 Bozze: parte posteriore Seed `RIG1` → AArch64/TALO oppure diagnostica TRG1, inclusi record composti di dimensione parametrica, aritmetica degli osservatori con riuso di parametro, locali, coordinatrice nominale e fase distinta, risultati strutturati conservati attraverso selezione, ritorno, verificatori annidati, inoltro identità, due risultati locali a singola valutazione e politica finale su tre somme ordinate, letterali SSA equivalenti e misure del chiamante, cella posseduta e indirizzi materializzati soltanto all'arco di chiamata; involucro RIG1 impacchettato in parole da 64…512 bit, 55.915 byte |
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
| [`talec-ri-minima-frontend.seedbc.*`](talec-ri-minima-frontend.seedbc.bin) | PNT-0412 Bozza: file sorgente esterno con profilo RIM1 esplicito 0…9 → parte anteriore Seed → RIM1 oppure TFD1/TRD1; riferimento parametrico da 55.523 byte |
| [`talec-ri-minima-backend-e2e.seedbc.*`](talec-ri-minima-backend-e2e.seedbc.bin) | VM: file RIM1 esterno → TALO/Mach-O oppure diagnostica TRD1; parte posteriore separata da 30.495 byte |
| [`talec-ri-minima-e2e.seedbc.*`](talec-ri-minima-e2e.seedbc.bin) | VM: `VistaByte` → `T0W1` → RIM1 profilo 9 → TALO diretto → Mach-O pre-firma |
| [`talec-ri-estesa-frontend.seedbc.*`](talec-ri-estesa-frontend.seedbc.bin) | PNT-0413 Bozza: file sorgente esterno con profilo esplicito 0…14 → parte anteriore Seed → RIM1 oppure TFD1/TRD1; 56.801 byte |
| [`talec-ri-estesa-backend-e2e.seedbc.*`](talec-ri-estesa-backend-e2e.seedbc.bin) | PNT-0413 Bozza: RIM1 candidata 0…14 → TALO/Mach-O oppure TRD1; 31.877 byte; separata dai prodotti Accettati 0…9 |
| [`talec-parte-anteriore.seedbc.*`](talec-parte-anteriore.seedbc.bin) | PNT-0414 Bozza: unico ingresso file sorgente, senza profilo pubblico → scelta Seed della forma minima → RIM1 oppure TFD1; 56.478 byte |
| [`talec-parte-anteriore-componibile.seedbc.*`](talec-parte-anteriore-componibile.seedbc.bin) | PNT-0415/0416/0443…0475 Bozze: tre grammatiche composte → `T0Z1` oppure TFD1; le classi PNT-0405/0406/PNT-0411 condividono la tabella nominale, risolvono le chiamate e derivano record parametrici; PNT-0406 raccoglie tre testate e intervalli in 24 byte prima di leggere i corpi, PNT-0411 conserva fino a sei simboli non d'ingresso, costruisce corpi aritmetici con fino a due legami locali immutabili dipendenti e zero o un parametro `Intero`, piega le misure chiuse, conserva quelle locali e ammette una coordinatrice unaria nominale con fase distinta; PNT-0465…0474 propagano, recuperano, riusano e distinguono gli esiti, mentre PNT-0475 consegna tre risultati strutturati alla politica finale; 65.121 byte, involucro d'ingresso reversibile fino a 64.160 byte nel caso massimo comprimibile e 64.148 byte in quello uniforme ostile di 2.048 byte sul limite interno di 65.536 byte, stesso abbassatore RIG1 della parte scalare e nessun discriminante di profilo |
| [`talec-parte-anteriore-scalare.seedbc.*`](talec-parte-anteriore-scalare.seedbc.bin) | PNT-0416…0426 Bozze: grammatica scalare comune con legami, iterazione, vettore compatto, proprietario e uno o due prestiti immutabili → `T0Z1` oppure TFD1; 49.191 byte, ingresso massimo 485 byte (49.805 byte nel caso limite misurato). `talec` passa la T0Z1 osservabile al trasformatore RIG1 separato; letterali e sorgente sono incorporati nell'involucro in parole `u64` e ricostruiti byte-identici da Seed |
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
| [`taleld-moduli.seed`](taleld-moduli.seed) | PNT-0329 Accettata: validazione e collegamento di due oggetti TALO con una `CALL26` esterna |
| [`talec-modulo-libreria.seedbc.*`](talec-modulo-libreria.seedbc.bin) | VM: oggetto TALO indipendente che definisce `_incrementa` |
| [`talec-modulo-principale.seedbc.*`](talec-modulo-principale.seedbc.bin) | VM: oggetto TALO con `_inizio`, `_incrementa` esterno e rilocazione |
| [`taleld-moduli.seedbc.*`](taleld-moduli.seedbc.bin) | VM: due oggetti TALO → risoluzione simbolica → Mach-O pre-firma |
| [`talec-moduli-sorgente.seed`](talec-moduli-sorgente.seed) | PNT-0330 Accettata: frontend di due unità con `modulo`, `esporta` e `usa` qualificato; PNT-0427 Bozza: ingresso candidato delle stesse unità nella RIG1 comune |
| [`talec-modulo-libreria-sorgente.seedbc.*`](talec-modulo-libreria-sorgente.seedbc.bin) | VM: sorgente libreria → TALO che definisce `_incrementa` |
| [`talec-modulo-principale-sorgente.seedbc.*`](talec-modulo-principale-sorgente.seedbc.bin) | VM: sorgente principale → TALO con dipendenza esterna |
| [`talec-moduli-sorgente-e2e.seedbc.*`](talec-moduli-sorgente-e2e.seedbc.bin) | VM: due sorgenti → due TALO → Mach-O pre-firma |
| [`talec-moduli-rig1.seedbc.*`](talec-moduli-rig1.seedbc.bin) | PNT-0427 Bozza: due unità esterne ordinate → RIG1 comune da 131 byte oppure TFD1; artefatto 3.069 byte, limite 512 byte per unità e 4.565 byte nel caso limite |
| [`taleld-moduli-multipli.seed`](taleld-moduli-multipli.seed) | PNT-0331 Accettata: due simboli esterni, due rilocazioni e collegamento ordinato |
| [`talec-moduli-multipli-sorgente.seed`](talec-moduli-multipli-sorgente.seed) | PNT-0331 Accettata: frontend con due esportazioni e due usi qualificati |
| [`talec-modulo-libreria-multipla.seedbc.*`](talec-modulo-libreria-multipla.seedbc.bin) | VM: libreria sorgente → TALO con `_incrementa` e `_raddoppia` |
| [`talec-modulo-principale-multiplo.seedbc.*`](talec-modulo-principale-multiplo.seedbc.bin) | VM: principale → TALO con due `CALL26` |
| [`talec-moduli-multipli-e2e.seedbc.*`](talec-moduli-multipli-e2e.seedbc.bin) | VM: due sorgenti multi-simbolo → Mach-O pre-firma |
| [`talec-interfaccia-moduli.seed`](talec-interfaccia-moduli.seed) | PNT-0332 Accettata: produttore, validatore e consumatore TALI v1 |
| [`talec-interfaccia-matematica.seedbc.*`](talec-interfaccia-matematica.seedbc.bin) | VM: sorgente libreria → TALI v1 |
| [`talec-principale-da-interfaccia.seedbc.*`](talec-principale-da-interfaccia.seedbc.bin) | VM: sorgente principale + TALI → TALO |
| [`talec-moduli-interfaccia-e2e.seedbc.*`](talec-moduli-interfaccia-e2e.seedbc.bin) | VM: catena con confine TALI → Mach-O pre-firma |
| [`talec-interfaccia-pubblica.seed`](talec-interfaccia-pubblica.seed) | PNT-0428…0442 Bozze: adattamento pubblico dei prodotti PNT-0329…0347, con TALP v2, pacchetto topologico ed emettitore generale `N=2…4` senza nuovi profili |
| [`talec-interfaccia-pubblica.seedbc.*`](talec-interfaccia-pubblica.seedbc.bin) | VM: sorgente libreria esterno → TALI v1 da 60, 62, 63, 87, 108 o 126 byte; 12.085 byte |
| [`talec-oggetto-libreria-interfaccia.seedbc.*`](talec-oggetto-libreria-interfaccia.seedbc.bin) | VM: sorgente libreria esterno → TALO separato da 168, 173, 216, 258 o 297 byte; 8.691 byte |
| [`talec-oggetto-principale-interfaccia.seedbc.*`](talec-oggetto-principale-interfaccia.seedbc.bin) | VM: sorgente principale + TALI esterna → TALO da 259/260/261/264/320 byte, incluse arità zero/uno/due; artefatto 10.088 byte |
| [`taleld-interfaccia-pubblica.seedbc.*`](taleld-interfaccia-pubblica.seedbc.bin) | VM: due TALO esterni compatibili → collegamento per nome e firma → Mach-O pre-firma; 12.560 byte |
| [`talec-oggetto-principale-tre-interfaccia.seedbc.*`](talec-oggetto-principale-tre-interfaccia.seedbc.bin) | VM: principale PNT-0337 esterno + due TALI → TALO da 316 byte; 5.786 byte |
| [`talec-oggetto-matematica-tre-interfaccia.seedbc.*`](talec-oggetto-matematica-tre-interfaccia.seedbc.bin) | VM: compilatore comune di ramo + TALI `algebra` → TALO foglia da 168 o non foglia da 303/327 byte; 7.131 byte |
| [`talec-oggetto-principale-transitivo-interfaccia.seedbc.*`](talec-oggetto-principale-transitivo-interfaccia.seedbc.bin) | VM: principale PNT-0338 + sola TALI `matematica` → TALO da 259 byte; 4.864 byte |
| [`taleld-tre-interfaccia-pubblica.seedbc.*`](taleld-tre-interfaccia-pubblica.seedbc.bin) | VM: tre TALO esterni di una famiglia compatibile → Mach-O pre-firma; 10.068 byte |
| [`talec-oggetto-principale-diamante-interfaccia.seedbc.*`](talec-oggetto-principale-diamante-interfaccia.seedbc.bin) | VM: principale PNT-0339 + TALI `matematica` e `calcolo` → TALO da 317 byte; 5.783 byte |
| [`taleld-diamante-interfaccia-pubblica.seedbc.*`](taleld-diamante-interfaccia-pubblica.seedbc.bin) | VM: quattro TALO esterni in ordine arbitrario → classificazione completa → Mach-O pre-firma; 12.219 byte |
| [`taleld-crea-pacchetto-interfaccia-pubblica.seedbc.*`](taleld-crea-pacchetto-interfaccia-pubblica.seedbc.bin) | VM: da due a quattro TALO esterni in ordine arbitrario → piano PNT-0345 → TALP v2; 14.580 byte |
| [`taleld-pacchetto-interfaccia-pubblica.seedbc.*`](taleld-pacchetto-interfaccia-pubblica.seedbc.bin) | VM: TALP v2 `N=2…4` → pacchetto topologico PNT-0346 → autenticazione → emettitore generale PNT-0347 → Mach-O pre-firma; 24.106 byte |
| [`talec-codegen-interfaccia.seed`](talec-codegen-interfaccia.seed) | PNT-0333 Accettata: simboli, rilocazioni e linker risolti per nome |
| [`talec-principale-importi-invertiti.seedbc.*`](talec-principale-importi-invertiti.seedbc.bin) | VM: importi invertiti → TALO con rilocazioni `[1,0]` |
| [`talec-moduli-codegen-interfaccia.seedbc.*`](talec-moduli-codegen-interfaccia.seedbc.bin) | VM: codegen/linker per nome → Mach-O pre-firma |
| [`talec-importi-parametrici.seed`](talec-importi-parametrici.seed) | PNT-0334 Accettata: piano iterato di importi e layout TALO derivato |
| [`talec-principale-un-importo.seedbc.*`](talec-principale-un-importo.seedbc.bin) | VM: sorgente con un importo + TALI → TALO da 261 byte |
| [`talec-moduli-importi-parametrici.seedbc.*`](talec-moduli-importi-parametrici.seedbc.bin) | VM: catena parametrica → Mach-O pre-firma |
| [`talec-firme-interfaccia.seed`](talec-firme-interfaccia.seed) | PNT-0335 Accettata: firme TALI unarie/nullarie e codegen conforme all'arità |
| [`talec-interfaccia-firme.seedbc.*`](talec-interfaccia-firme.seedbc.bin) | VM: libreria → TALI con firme `[1,1,0]` |
| [`talec-principale-firma-nullaria.seedbc.*`](talec-principale-firma-nullaria.seedbc.bin) | VM: `costante()` → TALO senza argomento sintetico |
| [`talec-moduli-firma-nullaria.seedbc.*`](talec-moduli-firma-nullaria.seedbc.bin) | VM: catena a firma nullaria → Mach-O pre-firma |
| [`talec-firme-binarie.seed`](talec-firme-binarie.seed) | PNT-0336 Accettata: firma TALI binaria omogenea e argomenti ABI `X0`/`X1` |
| [`talec-interfaccia-firme-binarie.seedbc.*`](talec-interfaccia-firme-binarie.seedbc.bin) | VM: libreria → TALI con firme `[1,1,0,2]` |
| [`talec-principale-firma-binaria.seedbc.*`](talec-principale-firma-binaria.seedbc.bin) | VM: `somma(20, 22)` → TALO con due argomenti |
| [`talec-moduli-firma-binaria.seedbc.*`](talec-moduli-firma-binaria.seedbc.bin) | VM: catena a firma binaria → Mach-O pre-firma |
| [`talec-tre-moduli.seed`](talec-tre-moduli.seed) | PNT-0337 Accettata: due librerie, due TALI e collegamento di tre TALO |
| [`talec-dipendenza-transitiva.seed`](talec-dipendenza-transitiva.seed) | PNT-0338 Accettata: una libreria importa un'altra libreria e conserva rilocazioni esterne |
| [`talec-grafo-diamante.seed`](talec-grafo-diamante.seed) | PNT-0339 Accettata: due librerie condividono la stessa dipendenza `algebra` |
| [`talec-grafo-cinque.seed`](talec-grafo-cinque.seed) | PNT-0348 Accettata: quinto fornitore `_identita` realmente chiamato dall'ingresso |
| [`taleld-ordine-oggetti.seed`](taleld-ordine-oggetti.seed) | PNT-0340 Accettata: classifica e normalizza quattro TALO in ordine arbitrario |
| [`taleld-pacchetto-oggetti.seed`](taleld-pacchetto-oggetti.seed) | PNT-0341 Accettata: valida un contenitore TALP v1 e ne collega i quattro TALO |
| [`taleld-pacchetto-parametrico.seed`](taleld-pacchetto-parametrico.seed) | PNT-0342 Accettata: TALP v2 parametrico per due, tre o quattro TALO |
| [`taleld-grafo-metadati.seed`](taleld-grafo-metadati.seed) | PNT-0343 Accettata: deriva i ruoli del diamante da `SIMBOLI`/`STRINGHE` TALO |
| [`taleld-ordinamento-topologico.seed`](taleld-ordinamento-topologico.seed) | PNT-0344 Accettata: risolve importi, ordina il grafo e rileva i cicli |
| [`taleld-piano-parametrico.seed`](taleld-piano-parametrico.seed) | PNT-0345/0348 Accettate: un solo piano topologico per due, tre, quattro o cinque TALO |
| [`taleld-pacchetto-topologico.seed`](taleld-pacchetto-topologico.seed) | PNT-0346/0349 Accettate: TALP v2 validato, estratto e pianificato dai simboli fino a cinque TALO |
| [`taleld-emissione-generale.seed`](taleld-emissione-generale.seed) | PNT-0347/0348 Accettate: layout e rilocazioni `CALL26` derivati dal grafo TALO, fino a cinque oggetti |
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

### Catene canoniche di funzioni, controllo, iterazione, aggregati e memoria

PNT-0318…0322 sono **Accettate** nel profilo canone nominato `talec-funzioni*`
([#347](https://github.com/gpicchiarelli/TALE/issues/347)); non modificano
`talec.seed` / F3. PNT-0323…0328 sono anch'esse Accettate nello stesso modulo. Il sorgente
`talec-funzioni-frontend.seed` produce le forme binarie `T0F1`,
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

Il primo comando confronta 46 forme TALE-0 storiche prodotte con l'oracolo,
verifica 57 diagnostiche del frontend Seed e, nell'oracolo generale, 60
positivi e 61 negativi. I dodici vettori PNT-0378…0389 appartengono al
percorso T0Z1 diretto e non vengono attribuiti al frontend storico T0A1. Il
secondo comando esegue sulla macchina Seed
le catene verticali dedicate a funzioni, locali, selezione, controllo e
iterazione, incluse coppia totalizzata, vettore nominabile e passaggio del suo
descrittore compatto per valore in `X0`, più il vettore da quattro membri
posseduto dal frame e fino a due prestiti immutabili call-scoped distinti.
L'intero nucleo PNT-0318…0328 è canone Accettato.

Il terzo comando confronta sette procedure, le loro sette varianti `funzione`,
quattro selezioni pure, inclusa quella annidata, un'alternativa funzionale su
parametro, una sottrazione letterale provata, il fattoriale moltiplicativo, tre forme di ricorsione diretta
disciplinata, una riduzione ramificata, un corpo con due destinazioni, una coppia
e una componente di tre funzioni mutuamente ricorsive,
oltre a una chiamata aciclica in avanti,
con la TALE-0 semantica centrale; inoltre rifiuta ingressi ostili. Il quarto
ricostruisce ed esegue sulla macchina Seed il produttore `T0Z1`: confronta
73 forme di base e cinquantacinque percorsi sorgente diretti, compresi ventaglio
condizionale monostadio e risultato interprocedurale fino all'inoltro di due
valori composti più un ripiego scalare e alle osservazioni scalari che
alimentano due verifiche binarie e la coordinatrice che conserva l'esito scelto
fino alla totalizzazione distinta con carico prodotto da una chiamata scalare
e ripiego verificato conservato una volta in un legame locale,
rifiutando anche ingressi e T0Z1 ostili. I due casi
PNT-0424 confrontano inoltre la migrazione T0M1
con la T0Z1 diretta e producono RIG1 da 81/85 byte per accesso e lunghezza;
i tre casi PNT-0425 confrontano T0R1 e percorso comune, producono RIG1 da
135/134/146 byte e terminano nativamente con 42. I due casi PNT-0426
confrontano T0B1 e percorso comune, producono RIG1 da 185/183 byte, conservano
l'ordine in `X0`/`X1` e terminano nativamente con 42.
`make
verifica-rig1-seed` e
`make prova-talec-rig1-vm` verificano poi l'abbassatore `T0Z1` → `RIG1`,
byte-identico all'oracolo da 527 byte e capace di conservare Fibonacci 55. Il
profilo PNT-0367 produce inoltre una
RIG1 da 253 byte per fattoriale(5),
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
seedbc transitorio del percorso migrato misura 64.418 byte, sotto il limite di
65.536. PNT-0375 rende diretto il percorso candidato `TALE → T0Z1`: condivide
scanner e parser, non materializza T0A1 e, dopo la validazione condivisa PNT-0390,
usa un seedbc transitorio da 36.232 byte. La T0Z1 da 130 byte è byte-identica
a quella migrata. PNT-0376 porta sullo stesso frontend diretto il prodotto
nominato monouso: T0Z1 da 76 byte, RIG1 da 80 byte e seedbc transitorio da
36.124 byte contro 64.310 del percorso migrato. PNT-0377 produce direttamente
anche la coppia incorporata, senza T0D1: T0Z1 da 76 byte, RIG1 da 80 byte e
seedbc da 33.775 byte contro 64.194 del percorso migrato. Quattro varianti
testuali reali sono accettate e i profili illeciti sono rifiutati. PNT-0378
aggiunge il primo prodotto con componenti calcolate: T0Z1 e RIG1 da 108 byte,
TALO da 340 byte, seedbc transitorio da 43.128 byte e uscita 42. Una quinta
variante testuale e cinque nuovi ingressi fuori profilo verificano il confine.
PNT-0379 aggiunge un legame `Intero` inizializzato una sola volta: la T0Z1 da
124 byte conserva le letture e la RIG1 da 102 byte riusa lo stesso valore
virtuale nelle due componenti; il TALO misura 332 byte, il seedbc transitorio
46.456 byte e il Mach-O termina con 42. Una sesta variante, sei ingressi
sorgente fuori profilo e tre corruzioni T0Z1 verificano il nuovo confine.
PNT-0380 aggiunge `scarto`, inizializzato da `base`, e richiede che entrambi i
legami alimentino il prodotto: T0Z1 da 156 byte, RIG1 da 110 byte, TALO da 348
byte, seedbc transitorio da 46.624 byte e Mach-O con uscita 42. Una settima
variante, dieci ingressi sorgente fuori profilo e quattro corruzioni T0Z1
verificano ordine lessicale, ambito e condivisione senza estendere TALE-Seed.
PNT-0381 aggiunge una procedura unaria chiamata da `principale`: il parametro
alimenta un legame scalare e insieme costruiscono il prodotto. La T0Z1 da 169
byte diventa RIG1 da 151 byte e TALO da 420 byte; il seedbc transitorio misura
63.986 byte dopo la validazione condivisa PNT-0390 e il Mach-O termina con 42. Un'ottava variante, undici ingressi
sorgente fuori profilo e quattro corruzioni T0Z1 verificano arità, indice del
parametro, indice locale e destinazione della chiamata.
PNT-0382 aggiunge una seconda posizione parametrica e una chiamata binaria:
`calcola(17, 8)` combina entrambi i parametri con il legame locale e produce
42 in modo sensibile all'ordine. La T0Z1 da 191 byte diventa RIG1 da 159 byte
e TALO da 436 byte; il seedbc transitorio misura 64.137 byte dopo PNT-0390. Una nona
variante, undici ingressi sorgente fuori profilo e cinque corruzioni T0Z1
verificano firma, tipi, indici e numero degli argomenti.
PNT-0383 usa il risultato della chiamata binaria come unico argomento di una
seconda procedura unaria: la T0Z1 da 257 byte diventa RIG1 da 231 byte e TALO
da 559 byte; il seedbc transitorio misura 64.540 byte dopo PNT-0390 e il Mach-O termina con
42. Una decima variante, dodici ingressi sorgente fuori profilo e quattro
corruzioni T0Z1 verificano ordine, destinazioni, arità e profondità della
composizione.
PNT-0384 conserva la composizione in un legame `Intero` di `principale` e usa
il valore due volte in una somma senza rieseguire le chiamate: la T0Z1 da 289
byte diventa RIG1 da 239 byte e TALO da 575 byte; il seedbc transitorio misura
64.744 byte dopo PNT-0390 e il Mach-O termina con 42. Un'undicesima variante, dodici ingressi
sorgente fuori profilo e cinque corruzioni T0Z1 verificano inizializzazione,
indice locale, riferimenti, dimensioni e assenza di ricalcolo.
PNT-0385 usa due risultati di `incrementa` come argomenti distinti di
`calcola`: la T0Z1 da 269 byte diventa RIG1 da 240 byte e TALO da 567 byte;
il seedbc transitorio misura 64.588 byte e il Mach-O termina con 42. Una
dodicesima variante, dodici ingressi sorgente fuori profilo e cinque
corruzioni T0Z1 verificano valutazione da sinistra a destra, destinazioni,
arità, dimensioni e ordine dei due valori virtuali.
PNT-0386 inizializza invece due legami `Intero` distinti con gli stessi
risultati e li passa in ordine a `calcola`: T0Z1 da 301 byte, RIG1 da 240 byte
byte-identica a PNT-0385, TALO da 567 byte, seedbc transitorio da 64.836 byte e
Mach-O con uscita 42. Una tredicesima variante, quattordici ingressi sorgente
fuori profilo e sei corruzioni T0Z1 verificano identità dei legami, dimensioni,
riferimenti e assenza di alias.
PNT-0387 usa `incrementa` e `raddoppia` come procedure produttrici distinte:
T0Z1 da 354 byte, RIG1 da 302 byte, TALO da 681 byte e Mach-O con uscita 42.
Il seedbc transitorio dedicato misura 55.167 byte e lascia 10.369 byte di
margine, senza aumentare i prodotti PNT-0381…0386. Una quattordicesima
variante, sedici ingressi sorgente fuori profilo e sette corruzioni T0Z1
verificano nomi, destinazioni, corpi, legami, riferimenti e ordine; l'inversione
finale produce 54 e l'alias del secondo produttore produce 32.
PNT-0388 inoltra invece il risultato di `incrementa(12)` sia ad
`aumenta(primo)` sia alla chiamata finale: T0Z1 da 352 byte, RIG1 da 294 byte,
TALO da 671 byte e Mach-O con uscita 42. Il seedbc transitorio dedicato misura
56.272 byte e lascia 9.264 byte di margine. Una quindicesima variante, diciotto
ingressi sorgente fuori profilo e sette corruzioni T0Z1 verificano che il primo
produttore sia eseguito una sola volta e che il suo riferimento non venga
sostituito con un letterale equivalente, ricalcolato o aliasato.
PNT-0389 inoltra `incrementa(8)` a due consumatori distinti, `aumenta` e
`raddoppia`, e ricompone i loro risultati in `calcola`: T0Z1 da 433 byte,
RIG1 da 365 byte, TALO da 793 byte e Mach-O con uscita 42. Il seedbc
transitorio dedicato misura 57.725 byte e lascia 7.811 byte di margine. Una
sedicesima variante, ventidue ingressi sorgente fuori profilo e otto
corruzioni T0Z1 verificano dominanza del risultato comune, destinazioni,
identità dei tre legami e ordine dei due risultati derivati; l'inversione
produce 48 e gli alias producono 36 o 54.
PNT-0390 compone le chiamate consumatrici con un'alternativa non stretta:
`scegli(incrementa(20), 1)` esegue soltanto `raddoppia` e restituisce 42,
mentre il selettore zero esegue `aumenta` e restituisce 24. Il percorso sulla
prima di PNT-0391 la macchina Seed materializzava T0K1 da 620 byte, T0Z1 da
337 byte, RIG1 da 438 byte e TALO da 816 byte mediante tre seedbc separati da
42.744, 13.092 e 14.546 byte. PNT-0391 sostituisce i primi due con un frontend
monostadio da 52.936 byte che riceve il sorgente e produce direttamente la
stessa T0Z1; T0K1 resta soltanto oracolo storico. Backend e linker producono
il Mach-O da 20.480 byte con uscita 42. Il nuovo negativo ha inoltre corretto l'abbassatore affinché rifiuti una
testata di alternativa il cui tipo non coincide con il risultato dichiarato.
PNT-0392 aggiunge un percorso Seed dedicato per `RisultatoIntero`: TALE→T0Z1,
T0Z1→RIG1, RIG1→TALO e TALO→Mach-O misurano rispettivamente
20.667/2.354/31.967/6.840 byte. T0Z1, RIG1 e TALO misurano 116/216/506 byte;
il canone `errore(7)` gestito termina con 42 e la variante `successo(24)` con
24. Il trasformatore dedicato evita di trascinare questo profilo nei prodotti
storici, il maggiore dei quali resta a 64.194 byte.
PNT-0393 aggiunge un percorso dedicato per il legame
`esito: RisultatoIntero`: T0Z1 cresce a 132 byte e rende osservabili tipo,
indice e riferimento; l'abbassamento riusa il valore virtuale della chiamata e
torna alla stessa RIG1/TALO da 216/506 byte di PNT-0392. I quattro stadi Seed
misurano 21.359/2.829/31.967/6.840 byte; `errore(7)` e `successo(24)` terminano
ancora con 42 e 24.
PNT-0394 porta lo stesso valore oltre un confine di parametro: `gestisce`
riceve `RisultatoIntero`, la RIG1 dichiara `(Somma) → Intero` e il backend
salva e ricarica i due componenti ricevuti in `X0`/`X1`. T0Z1/RIG1/TALO
misurano 179/272/619 byte; gli stadi Seed dedicati misurano
22.535/3.972/32.198/7.292 byte e le varianti terminano con 42/24.
PNT-0395 aggiunge il ripiego scalare scelto dal chiamante: `gestisce` riceve
`(RisultatoIntero, Intero)`, la RIG1 conserva `(Somma, Intero) → Intero` e il
backend dispone i tre registri macchina in `X0`/`X1`/`X2`. T0Z1/RIG1/TALO
misurano 198/280/635 byte; gli stadi Seed dedicati misurano
22.882/4.170/32.230/7.356 byte e le varianti terminano con 42/24/37.
PNT-0396 rende il ripiego un calcolo nel consumatore: `gestisce` riceve
`(RisultatoIntero, Intero, Intero)`, somma i due scalari nel ramo d'errore e
la RIG1 conserva `(Somma, Intero, Intero) → Intero`. Il backend dispone i
quattro registri macchina in `X0`/`X1`/`X2`/`X3`. T0Z1/RIG1/TALO misurano
233/302/675 byte; gli stadi Seed dedicati misurano
23.484/4.596/32.318/7.516 byte e le varianti terminano con 42/24/37.
PNT-0397 nomina quel calcolo in `ripiego: Intero`: T0Z1 conserva il legame e
il riferimento locale in 249 byte, mentre RIG1 lo elimina perché puro e
monouso e coincide con PNT-0396. Gli stadi Seed misurano
23.869/4.754/32.318/7.516 byte; RIG1/TALO restano 302/675 byte e le varianti
terminano con 42/24/37.
PNT-0398 separa `parziale` dall'alias tipato `ripiego`: T0Z1 conserva due
legami dipendenti in 265 byte, mentre RIG1 elimina l'alias e coincide con
PNT-0396/0397. Gli stadi Seed misurano 24.280/4.924/32.318/7.516 byte;
RIG1/TALO restano 302/675 byte e le varianti terminano con 42/24/37.
PNT-0399 rende il secondo legame un calcolo reale:
`ripiego = parziale più incremento`. T0Z1/RIG1/TALO misurano 281/310/691
byte; gli stadi Seed misurano 25.676/5.060/32.350/7.580 byte e le varianti
terminano con 42/24/37. La parte posteriore valida le dodici celle realmente
indirizzate invece delle diciotto posizioni riservate dal fotogramma; un
accesso con indice sedici resta diagnosticato come errore di risorsa.
PNT-0400 aggiunge `avanzato` e riusa `parziale` sia nel secondo sia nel terzo
calcolo. T0Z1/RIG1/TALO misurano 313/318/707 byte; gli stadi Seed misurano
24.989/5.348/32.382/7.644 byte e le varianti terminano con 42/24/37. RIG1
conserva tre somme e il valore virtuale condiviso; tredici celle sono
indirizzate in venti posizioni riservate.
PNT-0401 definisce `parziale` prima di una seconda diramazione e lo riusa nei
blocchi esclusivi `ripiego_vero` e `ripiego_falso`. T0Z1/RIG1/TALO misurano
334/385/771 byte; gli stadi Seed misurano 25.247/5.806/32.650/7.900 byte e le
varianti terminano con 42/24/37. RIG1 conserva il valore dominante, rifiuta
usi fra blocchi fratelli e indirizza quindici celle in ventiquattro posizioni
riservate.
PNT-0402 nomina il valore dei rami in `scelto` e lo consuma in una somma
successiva. T0Z1/RIG1/TALO misurano 366/416/779 byte; gli stadi Seed misurano
27.635/6.168/32.774/7.932 byte e le varianti terminano con 42/24/40. RIG1
conserva due `salta_con`, il parametro tipato del blocco `unione` e la somma
della continuazione; sedici celle sono indirizzate in ventisei posizioni
riservate.
PNT-0403 inoltra direttamente `parziale` dal ramo falso e riusa il parametro
tipato di `unione` in due somme dipendenti. T0Z1/RIG1/TALO misurano
382/416/779 byte; gli stadi Seed misurano 27.759/6.328/32.774/7.932 byte e le
varianti terminano con 42/24/70. RIG1 conserva sei blocchi e undici
destinazioni; sedici celle restano indirizzate in ventisei posizioni riservate.
PNT-0404 invia due componenti ordinate da entrambi i rami alla stessa
`unione`. T0Z1/RIG1/TALO misurano 403/417/779 byte; gli stadi Seed misurano
26.167/6.388/32.778/7.932 byte e le varianti terminano con 42/24/30. RIG1
conserva due `salta_con` di arità due, due parametri `Intero` distinti e
undici destinazioni; sedici celle restano indirizzate in ventisei posizioni
riservate.
PNT-0405 fa convergere invece un singolo `RisultatoIntero` logico: i rami
inviano variante e contenuto allo stesso parametro composto e `unione`
applica poi `salta_somma`. T0Z1/RIG1/TALO misurano 160/325/610 byte; gli
stadi Seed misurano 22.216/4.077/34.215/7.256 byte e le varianti terminano
con 42/24/30. `principale` indirizza sedici celle in diciotto posizioni
riservate.
PNT-0406 conserva due risultati locali composti prodotti da funzioni distinte:
T0Z1/RIG1/TALO misurano 176/330/585 byte, gli stadi Seed misurano
22.059/3.378/35.665/7.156 byte e le varianti terminano con 42/30/24. Le
destinazioni `%0` e `%1` restano distinte e due `salta_somma` applicano la
priorità sorgente senza aumentare il limite di celle.
PNT-0407 inoltra entrambi i risultati a una funzione binaria: T0Z1/RIG1/TALO
misurano 242/394/730 byte, gli stadi Seed misurano
23.359/4.232/37.637/7.736 byte e le varianti terminano con 42/30/24. Il
consumatore riceve il primo valore in `X0`/`X1` e il secondo in `X2`/`X3`, li
copia in destinazioni distinte e applica due `salta_somma` ordinati.
PNT-0408 aggiunge alla chiamata il ripiego scalare del chiamante:
T0Z1/RIG1/TALO misurano 261/402/746 byte, gli stadi Seed
23.720/4.472/39.421/7.800 byte e le varianti terminano con 42/30/24/37. Le
due coppie restano in `X0`…`X3` e il ripiego occupa `X4` prima di essere
copiato nel parametro scalare di indice due. PNT-0477 rende questa grammatica
raggiungibile anche dal comando pubblico: il candidato esterno misura 20.404
byte e l'involucro del trasformatore comune 57.221 byte, senza modificare i
prodotti canonici da 65.121 e 17.306 byte.
PNT-0409 rende unarie le due produttrici: `verificaSintassi` e `verificaTipi`
ricevono un codice, costruiscono un `RisultatoIntero` attraverso alternativa e
unione e lo restituiscono a `principale`. T0Z1/RIG1/TALO misurano
394/643/1.003 byte, gli stadi Seed 24.890/5.940/42.655/8.828 byte e le
varianti terminano con 42/30/24/37. Il ramo d'errore riusa direttamente il
parametro dominante e non aumenta il limite del frame. PNT-0478 rende questa
grammatica raggiungibile dal comando pubblico: il candidato esterno misura
21.297 byte e l'involucro del trasformatore comune 60.000 byte, senza modificare
i prodotti canonici da 65.121 e 17.306 byte.
PNT-0410 rende binarie le stesse produttrici: `atteso` e `osservato` sono
parametri distinti, il confronto usa entrambi e il ramo d'errore conserva
direttamente il valore osservato. T0Z1/RIG1/TALO misurano 436/659/1.035 byte,
gli stadi Seed 25.694/6.412/45.103/8.956 byte e le varianti terminano con
42/30/24/37. La somma restituita e la chiamata al consumatore non cambiano ABI.
PNT-0479 rende anche questa grammatica raggiungibile dal comando unificato con
un candidato Seed da 21.813 byte. L'involucro comune corrente misura 62.735
byte, lascia 2.801 byte sotto `FILE_CAP` e conserva confronto `%1`/`%0`,
contenuto d'errore `%1`, chiamate binarie e risultati distinti.
PNT-0411 antepone due osservatrici nulle e pure: ciascuna calcola una somma e
restituisce lo scalare usato come secondo argomento annidato della verifica
corrispondente. T0Z1/RIG1/TALO misurano 538/793/1.255 byte, gli stadi Seed
27.268/7.632/48.277/9.836 byte e le varianti terminano con 42/30/24/37. Il
profilo conserva frame, codifiche e ABI; gli osservatori non sono ancora le
fasi reali del compilatore.
Quattro ingressi oltre il profilo di risorse sono
rifiutati con diagnostica `TRG1` prima dell'emissione. Il quarto artefatto `taleld-rig1.seedbc`
consuma il solo TALO, produce il Mach-O pre-firma da 20.480 byte byte-identico,
diagnostica cinque TALO ostili e termina con stato 55, 120, 42, 30, 24 o 37
dopo la firma ad hoc.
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
