# Stato effettivo del progetto

Questa pagina descrive lo stato osservabile del deposito. È informativa e deve
essere letta insieme all’[indice PNT](../normativa/INDICE.md): una capacità può
essere normata ma non ancora attuata, oppure presente come esperimento senza
essere ancora canone.

## Quadro sintetico

| Componente | Stato | Evidenza principale |
| --- | --- | --- |
| Processo PNT | Operativo | `make docs-check`, controllo `talenorma` |
| TALO minimo | Attuato nel profilo iniziale | vettori e validatore PNT-0002 |
| AArch64 minimo | Attuato nel profilo iniziale | catalogo e vettore `exit42` PNT-0003 |
| Mach-O minimo | Attuato nel profilo iniziale | riferimento binario pre-firma e prova di esecuzione PNT-0004 |
| TALE-Seed | Attuato per la catena corrente | sorgenti `.seed`, interprete-oracolo e macchina Seed |
| seedbc / macchina Seed | Attuati | validazione del formato e prove minime della macchina su macOS arm64 |
| Abbassamento Seed | Attuato nei profili ufficiali | equivalenza byte con i riferimenti e percorso su macchina Seed |
| `taleas` | Attuato per exit42 e un catalogo AArch64 circoscritto | sorgente Seed e prove dedicate |
| `taleld` | Attuato per il TALO minimo | validazione, CRC e costruzione Mach-O del profilo |
| `talec` | Attuato: profilo aritmetico F2–F3km, nucleo di controllo e confine RIM1 (`talec-funzioni*`) | analisi/emissione F; PNT-0318…0358 Accettate; RIM1 esterna verificata fino a Mach-O |
| Nucleo semantico | Oracolo candidato completo nel profilo intero puro; non ancora prodotto né canone | PNT-0361/0362 Bozze, `funzione`, riferimenti risolti, tipi ed effetti vuoti |
| TALE-0 semantica | Confine centrale testuale completo nell'oracolo; primo sottoinsieme binario nel prodotto Seed | PNT-0363/0365/0367/0368/0371…0411/0422…0426/0443…0479 Bozze, 73 `T0Z1` tipizzate e risolte di base; cinquantasette prodotti diretti fino alla politica finale che riceve tre esiti strutturati distinti; PNT-0476…0479 portano nel comando pubblico i T0Z1 PNT-0407…0410 già esistenti, inclusi ripiego scalare e verificatori unari o binari, oltre a parametro vettore, proprietario e due prestiti call-scoped; T0K1/T0M1/T0R1/T0B1 restano oracoli storici dove applicabile |
| RI generale | Catena candidata separata nel prodotto Seed fino al Mach-O pre-firma, con diagnostica TRG1; non ancora canone | PNT-0364/0366…0411 Bozze; il nuovo profilo calcola due osservazioni in funzioni nulle, le inoltra a verifiche binarie che producono `Somma[Intero,Intero]` e usa un ripiego `Intero`; T0Z1/RIG1/TALO misurano 538/793/1.255 byte, il Mach-O da 20.480 byte è byte-identico all'oracolo; ritorno scalare `X0`, ABI composta `X0`/`X1` e consumo `X0`…`X4` verificati per le uscite 42, 30, 24 e 37 |
| Calcolo funzionale ricorsivo | Oracolo e catena Seed candidati completi; non ancora canone | PNT-0360…0368 Bozze: ricorsione disciplinata, unioni esplicite, confini binari separati e macchina Seed → Mach-O nativo → uscite 55, 120 e 42 |
| Procedure intere | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0318 Accettata, frontend/TALE-0/backend Seed, VM sorgente → Mach-O → uscita 42 |
| Legami locali immutabili | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0319 Accettata, forma `T0V1`, frame AArch64, VM sorgente → Mach-O → uscita 42 |
| Selezione intera pura | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0320 Accettata, forma `T0S1`, `CSET`/`CSEL`, VM sorgente → Mach-O → uscita 42 |
| Ambiti e controllo condizionale | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0321 Accettata, forma `T0C1`, salti e ambiti fratelli, VM sorgente → Mach-O → uscita 42 |
| Iterazione limitata | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0322 Accettata, forma `T0I1`, riduzione immutabile, `B.HS` e arco all'indietro, VM sorgente → Mach-O → uscita 42 |
| Coppia indicizzabile | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0323 Accettata, forma `T0D1`, accesso totalizzato con ripiego e `CSEL`, VM sorgente → Mach-O → uscita 42 |
| Vettore immutabile nominabile | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0324 Accettata, forma `T0A1`, descrittore `u64` da 1…3 elementi, frame e accesso totalizzato, VM sorgente → Mach-O → uscita 42 |
| Passaggio del vettore per valore | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0325 Accettata, forma `T0P1`, descrittore compatto in `X0`, inoltro e accesso totalizzato, VM sorgente → Mach-O → uscita 42 |
| Memoria posseduta nel frame | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0326 Accettata, forma `T0M1`, quattro membri impacchettati in una cella del frame, nessun alias, VM sorgente → Mach-O → uscita 42 |
| Prestito immutabile | Canone Accettato; prodotto nel profilo `talec-funzioni*`; fusione candidata nel comando comune | PNT-0327 Accettata per `T0R1`; PNT-0425 Bozza per `TALE → T0Z1 → RIG1`, proprietario tipo `6`, parametro prestato tipo `7`, indirizzo materializzato solo alla chiamata e uscita nativa 42 |
| Due prestiti immutabili | Canone Accettato; prodotto nel profilo `talec-funzioni*`; fusione candidata nel comando comune | PNT-0328 Accettata per `T0B1`; PNT-0426 Bozza per `TALE → T0Z1 → RIG1`, proprietari distinti, tipo prestato `7`, ordine conservato e indirizzi materializzati soltanto in `X0`/`X1`, con uscita nativa 42 |
| Collegamento separato | Canone Accettato; prodotto Seed dedicato | PNT-0329 Accettata, due TALO indipendenti, simbolo esterno `_incrementa`, rilocazione `CALL26`, VM → Mach-O → uscita 42 |
| Moduli sorgente | Canone Accettato; prodotto separato preservato e fusione candidata nel comando comune | PNT-0330 Accettata: due sorgenti → due TALO → Mach-O; PNT-0427 conserva la regressione RIG1, mentre PNT-0438 usa nel comando i due TALO separati e TALP v2 `N=2` → uscita 42 |
| Interfaccia multi-simbolo | Canone Accettato; prodotto dedicato preservato e invocazione comune candidata | PNT-0331 Accettata, due esportazioni/usi e due `CALL26`; PNT-0428…0442 Bozze portano gli stessi sorgenti nel comando pubblico, fanno convergere PNT-0342 su TALP v2 e applicano pacchetto topologico ed emissione generale a `N=2…4`, VM → uscita 42 |
| Interfaccia binaria di modulo | Canone Accettato; prodotto dedicato preservato e invocazione comune candidata | PNT-0332 Accettata, TALI v1 parametrica; PNT-0428…0442 Bozze producono e conservano TALI da 60, 62, 63, 87, 108 o 126 byte fra compilazioni separate nella stessa invocazione |
| Generazione guidata dall'interfaccia | Canone Accettato; prodotto Seed dedicato e invocazione comune candidata | PNT-0333 Accettata, simboli e rilocazioni risolti per nome → 42; PNT-0429…0442 integrano permutazioni, piano, arità, due fornitori, dipendenza transitiva/condivisa, ordine TALO indipendente, TALP v2, pacchetto topologico ed emettitore generale nel comando pubblico |
| Importi parametrici | Canone Accettato; prodotto Seed dedicato e invocazione comune candidata | PNT-0334 Accettata, piano iterato, TALI minima, TALO 260/261/320 byte, VM → 42; PNT-0430 Bozza integra i quattro piani nel comando pubblico |
| Firme TALI nullarie | Canone Accettato; prodotto Seed dedicato e invocazione comune candidata | PNT-0335 Accettata, firme `[1,1,0]`, `costante()` senza argomento sintetico, VM → 42; PNT-0431 Bozza integra TALI 108 e TALO 258/259 nel comando pubblico |
| Firma TALI binaria | Canone Accettato; prodotto Seed dedicato e invocazione comune candidata | PNT-0336 Accettata, firme `[1,1,0,2]`, `somma(20, 22)` in `X0`/`X1`, VM → 42; PNT-0432 Bozza integra TALI 126 e TALO 297/264 nel comando pubblico |
| Tre moduli separati | Canone Accettato; prodotto dedicato preservato e invocazione comune candidata | PNT-0337 Accettata, due TALI autonome, tre TALO, `somma(incrementa(19),22)`, VM → 42; PNT-0433 Bozza conserva gli stessi cinque prodotti nel comando pubblico |
| Dipendenza transitiva | Canone Accettato; prodotto dedicato preservato e invocazione comune candidata | PNT-0338 Accettata, `applicazione → matematica → algebra`, tre `CALL26`, VM → 42; PNT-0434 Bozza conserva due TALI e tre TALO nello stesso `talec` |
| Grafo a diamante | Canone Accettato; prodotto dedicato preservato e invocazione comune candidata | PNT-0339 Accettata, quattro TALO, sette `CALL26`, `matematica` e `calcolo` → `algebra`, VM → 42; PNT-0435 Bozza conserva tre TALI e quattro TALO nello stesso `talec` |
| Ordine oggetti indipendente | Canone Accettato; prodotto Seed dedicato preservato e invocazione comune candidata | PNT-0340 Accettata, classificazione completa, duplicati/estranei rifiutati, VM → 42; PNT-0436 Bozza integra la stessa proprietà nel collegatore pubblico senza riordinamento host |
| Pacchetto di oggetti | Canone Accettato; prodotto Seed dedicato e regressione candidata preservati | PNT-0341 Accettata, TALP v1 e quattro lunghezze validate, VM → 42; PNT-0437 resta provata, mentre PNT-0438 usa TALP v2 nell'invocazione comune |
| Pacchetto parametrico | Canone Accettato; prodotto Seed dedicato preservato e invocazione comune candidata | PNT-0342 Accettata, TALP v2 con 2–4 TALO; PNT-0438 integra gli esatti tre insiemi, PNT-0439…0441 derivano grafo e piano, PNT-0442 applica PNT-0346/PNT-0347 a tutti i conteggi, con pacchetti da 450/677/1.144 byte e tre esecuzioni VM → 42 |
| Grafo derivato dai metadati | Canone Accettato; prodotto Seed dedicato e invocazione comune candidata | PNT-0343 Accettata, `SIMBOLI`/`STRINGHE` → ruoli, validazione integrale separata, VM → 42; PNT-0439 integra lo stesso grafo nel consumatore TALP v2 `N=4` |
| Ordinamento topologico | Canone Accettato; prodotto Seed dedicato e invocazione comune candidata | PNT-0344 Accettata, risoluzione univoca, spareggio lessicografico, cicli rifiutati, VM → 42; PNT-0440 integra lo stesso piano nel TALP v2 pubblico `N=4` |
| Piano topologico parametrico | Canone Accettato fino a N=5 (0345+0348); invocazione comune candidata N=2…4 | PNT-0345 Accettata N=2…4 e PNT-0348 Accettata N=5; PNT-0441 porta il piano nel TALP v2 pubblico e PNT-0442 lo consuma attraverso PNT-0346 |
| Pacchetto topologico | Canone Accettato fino a N=5 | PNT-0346 Accettata N=2…4; PNT-0349 Accettata N=5 |
| Emissione generale TALO | Canone Accettato fino a N=5 | PNT-0347 Accettata N=2…4; PNT-0348 Accettata N=5 |
| Rappresentazione intermedia minima | Canone Accettato; confine serializzato e consumato fino alla vista byte | PNT-0350…0358 Accettate, RIM1 profili 0…9, riferimento 421 byte, diagnostica TRD1, VM → Mach-O → 42 |
| Sequenza byte e testo UTF-8 compatti | Canone Accettato; valore immutabile incorporato di 1…3 byte, UTF-8 canonico | PNT-0351 Accettata, `T0Q1`, RIM1 profilo 6, casi positivi/negativi e uscita 42 |
| Sequenza byte parametrica | Canone Accettato; descrittore compatto passato per valore | PNT-0352 Accettata, `T0L1`, RIM1 profilo 7, casi positivi/negativi e uscita 42 |
| Inoltro sequenza byte | Canone Accettato; descrittore e lunghezza lungo una pipeline di procedure | PNT-0353 Accettata, `T0N1`, RIM1 profilo 8, firma aggregata a ogni chiamata e uscita 42 |
| Vista byte immutabile | Canone Accettato; prefisso variabile senza copia né fuga del prestito | PNT-0354…0356 Accettate, `T0W1`, RIM1 profilo 9, ABI `X0`/`X1`, legame lunghezza `1…4`, uscita 42 |
| Ingresso RIM1 esterno | Canone Accettato; parte posteriore Seed consuma confine esterno | PNT-0357 Accettata; byte-identico al monolite |
| Diagnostica RIM1 | Canone Accettato; rifiuto strutturato TRD1 | PNT-0358 Accettata; prove ostili posizionate |
| Ingresso sorgente unificato | Candidato attuato; da uno a quattro file `.tale` → parti anteriori Seed → RIM1, `T0Z1 → RIG1` oppure TALI/TALO/TALP separati → Mach-O | PNT-0412…0479 Bozze; nessun profilo pubblico, quindici classi storiche, diciotto grafi scalari e sette classi composte raggiungono T0Z1/RIG1 nel comando; PNT-0444…0474 sviluppano risoluzione, fase e diagnostiche fino ai locali distinti `s` e `r`, PNT-0475 consegna alla politica finale tre risultati strutturati e ordinati, PNT-0476 aggiunge l'inoltro simultaneo PNT-0407, PNT-0477 il ripiego scalare PNT-0408 in `X4`, PNT-0478 i verificatori unari parametrici PNT-0409 e PNT-0479 i verificatori binari atteso/osservato PNT-0410, sempre senza analisi ospitante; firme 0/1/2 e i tre insiemi modulari PNT-0342 con TALP v2 raggiungono l'uscita nativa; `N=2…4` usa PNT-0346/PNT-0347, mentre i prodotti Accettati restano invariati |

## Che cosa sa fare oggi `talec`

`talec` ufficiale espone due profili linguistici canone e un confine RI canonico:

**Profilo aritmetico** (`talec.seed`, PNT-0317): fino a tre binding immutabili
di interi nell’intervallo `0…255`, restituzione aritmetica con `più`, `meno` e
`per`, fino a settantaquattro operandi. L’analisi produce un valore `0…255` e
può emettere AArch64 di terminazione o TALO minimo. Dettagli:
[`profilo-aritmetico.md`](../linguaggio/profilo-aritmetico.md).

**Profilo nucleo di controllo** (`talec-funzioni*`, PNT-0318…0328 Accettate):
procedure intere, legami locali immutabili, selezione pura, ambiti/controllo
terminale, iterazione limitata, coppia, vettore nominabile, passaggio per
valore, possesso nel frame e prestiti call-scoped (singolo e doppio)
(`T0F1`…`T0B1`), fino a Mach-O eseguito sulla Seed VM. Dettagli:
[`profilo-nucleo-controllo.md`](../linguaggio/profilo-nucleo-controllo.md).
I moduli `*-funzioni*` / `*-dati*` / `*-aggregati*` / `*-passaggio-aggregati*`
/ `*-memoria*` / `*-prestiti*` / `*-doppio-prestito*` sono il prodotto ufficiale
di questo nucleo (profilo canone nominato); non sono un tool «ombra» e non
sostituiscono `talec.seed` per F2–F3km.

**Confine RIM1** (PNT-0350…0358 Accettate): dieci profili serializzati,
validazione difensiva, ingresso file esterno della parte posteriore e
diagnostica TRD1 posizionata. I due stadi Seed da 50.559 e 30.495 byte
conservano il riferimento RIM1 da 421 byte e il Mach-O finale byte-identici al
percorso monolitico. Le verifiche RIM1 fanno parte del controllo aggregato del
compilatore e della CI.

## Che cosa non va ancora promesso

Il deposito non dimostra ancora:

- il linguaggio TALE completo delineato nel documento fondativo;
- una forma TALE-0 generale per tutti i costrutti previsti;
- il calcolo funzionale ricorsivo come parte del canone Accettato o in RIM1;
  PNT-0360…0411 restano Bozze, pur essendo dimostrate nell'oracolo e, dai
  rispettivi confini osservabili, nel prodotto Seed;
- una RI completa e stabile; RIM1 copre soltanto procedure, locali, selezione,
  controllo terminale, iterazione limitata, la coppia incorporata di T0D1 e la
  sequenza/testo compatta di T0Q1, il parametro `SequenzaByte` di T0L1, il suo
  inoltro in T0N1 e la vista call-scoped di T0W1, pur essendo consumati direttamente;
- procedure generali oltre le firme Accettate `Intero`, il descrittore compatto
  per valore e la firma isolata `(VistaByte, Intero)`; non sono ancora canone
  sovraccarico, arità generali o restituzione di aggregati;
  PNT-0325 Accettata chiude il passaggio per valore del descrittore compatto;
  PNT-0326 Accettata chiude il possesso di un vettore da quattro membri nel
  frame, senza alias né cessione;
  PNT-0327 Accettata chiude il prestito immutabile call-scoped;
  PNT-0328 Accettata chiude due prestiti immutabili nella stessa chiamata;
- variabili mutabili, assegnazione o ombreggiamento; PNT-0319 Accettata copre
  soltanto legami locali immutabili;
- controllo generale annidato o non terminale; PNT-0321 Accettata copre soltanto
  due blocchi terminali, pur valutando realmente il solo ramo scelto;
- cicli generali, annidati o con uscita anticipata; PNT-0322 Accettata copre
  soltanto una riduzione crescente e finita su intervallo semiaperto;
- vettori vuoti, dinamici, mutabili, annidati, oltre quattro membri o
  restituibili; PNT-0326 Accettata copre un solo vettore da quattro membri
  posseduto dal frame, distinto dal descrittore compatto da uno a tre membri
  di PNT-0324/0325;
- sequenze di ingresso di lunghezza arbitraria, testo modificabile,
  concatenazione o normalizzazione Unicode; PNT-0351…0358 Accettate coprono
  valori compatti e una vista immutabile locale limitata a quattro byte;
- concorrenza strutturata, che resta legata a una PNT non Accettata;
- un assemblatore e un collegatore generali per l’intera piattaforma;
- un sistema di moduli generale: PNT-0329…0349 Accettate chiudono fino a cinque unità acicliche (TALP/topologia/emissione); PNT-0350…0358 Accettate chiudono RIM1 minima; PNT-0360+ restano Bozze;
- l’autocompilazione del compilatore TALE;
- portabilità oltre Apple Silicon / Mach-O.

Il marcatore di prontezza della catena indica che esiste un prodotto reale nel
profilo dimostrato; non certifica la completezza del linguaggio.

## Debito strutturale riconosciuto

La famiglia F3 è stata estesa mediante una PNT e un verificatore per quasi ogni
combinazione di lunghezza e numero di binding. L’implementazione principale è
già consolidata e usa un ciclo, ma la documentazione normativa, i vettori e la
storia delle prove conservano la matrice originaria.

La riorganizzazione corrente affronta il problema su tre livelli:

1. una guida umana descrive il profilo come un solo modello parametrico;
2. un oracolo consolidato conserva la compatibilità dei comandi e dei casi;
3. [PNT-0316](../normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)
   e [PNT-0317](../normativa/proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md)
   sono **Accettate**: processo di consolidamento e testa vigente del profilo
   aritmetico (PNT-0315 **Sostituita**).

Il canone del profilo aritmetico è PNT-0317; la serie storica 0016–0315 resta
agli atti (0315 Sostituita).

## Prossimo incremento utile

PNT-0316/0317 sono **Accettate** ([#346](https://github.com/gpicchiarelli/TALE/issues/346)).
PNT-0318…0322 sono **Accettate** ([#347](https://github.com/gpicchiarelli/TALE/issues/347));
PNT-0323…0325 sono **Accettate** ([#348](https://github.com/gpicchiarelli/TALE/issues/348));
PNT-0326…0328 sono **Accettate** ([#349](https://github.com/gpicchiarelli/TALE/issues/349)):
nucleo di controllo, aggregati, possesso e prestiti call-scoped
(`T0F1`…`T0B1`) nel **profilo canone nominato** `talec-funzioni*` (distinto da
`talec.seed` / F2–F3km).
PNT-0329…0332 sono **Accettate** ([#350](https://github.com/gpicchiarelli/TALE/issues/350)):
nucleo moduli (collegamento separato, sorgente minimi, due simboli, TALI v1).
PNT-0333…0344 sono **Accettate** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)/[#352](https://github.com/gpicchiarelli/TALE/issues/352)/[#353](https://github.com/gpicchiarelli/TALE/issues/353));
PNT-0345…0349 sono **Accettate** ([#354](https://github.com/gpicchiarelli/TALE/issues/354)):
piano parametrico ed emissione fino a cinque TALO.
PNT-0350…0358 sono **Accettate** ([#355](https://github.com/gpicchiarelli/TALE/issues/355)):
RIM1 tipizzata, sequenze/viste byte, ingresso esterno e diagnostica TRD1.
Evidenza: `make verifica-ri-minima-tale`, `make prova-talec-ri-minima-vm`;
entrambi sono ora richiesti dai controlli aggregati e dalla CI.

**Checkpoint operativo:** il canone RIM1 fino a 0358 è attuato e protetto da un
controllo automatico di coerenza con l'indice PNT. PNT-0412 **Bozza** costruisce
su quel canone il primo percorso invocabile da file sorgente. PNT-0413
**Bozza** aggiunge in prodotti separati i discriminanti RIM1 `10…14`.
PNT-0414 **Bozza** fonde il punto d'ingresso: la parte anteriore unificata da
56.478 byte riceve soltanto il sorgente, sceglie in Seed la forma minima
sufficiente e produce RIM1 o TFD1; la parte posteriore estesa da 31.877 byte
produce Mach-O o TRD1. PNT-0415 **Bozza** aggiunge la prima composizione
semantica reale: sei funzioni con chiamate, parametri, legami, somme e risultati
composti producono una sola RIG1 da 793 byte, un TALO da 1.255 byte e un Mach-O
con uscita 42 tramite lo stesso `talec`. PNT-0416 **Bozza** aggiunge la parte
anteriore scalare generale; PNT-0417 **Bozza** vi integra i legami immutabili e
PNT-0418 **Bozza** la riduzione finita, PNT-0419 **Bozza** la visita
totalizzata della coppia nello stesso ciclo, PNT-0420 **Bozza** il primo
vettore binario nominato, PNT-0421 **Bozza** conserva quel legame durante la
visita dinamica, PNT-0422 **Bozza** sostituisce l'attuazione a prodotto con il
descrittore compatto PNT-0324, PNT-0423 **Bozza** lo passa per valore a una
procedura, PNT-0424 **Bozza** fonde la cella posseduta PNT-0326, PNT-0425
**Bozza** fonde il prestito immutabile PNT-0327 e PNT-0426 **Bozza** fonde i
due prestiti PNT-0328 nella stessa RIG1. La parte anteriore scalare T0Z1 misura
49.191 byte e il trasformatore comune PNT-0443…0479 conserva i diciotto grafi e le composizioni aritmetiche, che producono RIG1 da
121, 199, 438, 144, 230, 234, 80, tre volte 201, 135, 81, 85, 135, 134, 146,
185 e 183 byte; il quarto usa due legami
dipendenti, il quinto espone un ciclo a quattro blocchi e il sesto usa il suo
indice per selezionare i membri `(19, 42)`; il settimo risolve il nome `dati`
e abbassa il vettore nelle operazioni di prodotto esistenti; tre grafi
vettoriali conservano un unico descrittore `u64` da uno, due o tre membri
attraverso
quattro blocchi e lo accedono con l'indice del ciclo; l'undicesimo conserva il
tipo `VettoreCompatto[Intero]` nella firma, passa la parola in `X0` e la legge
nel chiamato. I due grafi successivi inizializzano una cella posseduta da quattro
membri e ne osservano accesso o lunghezza senza esporre indirizzi. I tre
successivi passano la sola vista call-scoped al chiamato; il tipo prestato non
può essere restituito, inoltrato o conservato. Gli ultimi due verificano
proprietari distinti e materializzano gli indirizzi soltanto in `X0`/`X1`. Il
controllo con unione composta storico produce T0Z1/RIG1 da 160/325 byte e
uscite 42/30. PNT-0444 **Bozza** legge invece i nomi `fallisce`/`propaga`, li
conserva e risolve nelle T0Z1/RIG1 da 163/328 byte, quindi raggiunge le uscite
33/40; un riferimento ignoto e una dichiarazione duplicata producono TFD1
senza uscita parziale. PNT-0445 **Bozza** legge anche i nomi dei due osservatori
della composizione maggiore, condivide il nodo di somma e produce l'istanza
T0Z1/RIG1 parametrica da 534/789 byte con uscita 42; altri due casi nominali
producono TFD1. PNT-0446 **Bozza** completa i due verificatori e il consumatore:
il vettore con cinque nomi sorgente produce T0Z1/RIG1 da 535/790 byte e uscita
42, mentre quattro duplicati o riferimenti ignoti producono TFD1. PNT-0447
**Bozza** condivide una tabella nominale fra PNT-0405, PNT-0406 e PNT-0411:
`primaProva`/`secondaProva` producono T0Z1/RIG1 da 179/333 byte e uscita 42;
nome ignoto e duplicato producono TFD1, mentre il vettore storico conserva
176/330 byte. PNT-0448 **Bozza** raccoglie prima le tre testate e gli intervalli
PNT-0406 in una tabella interna da 24 byte, poi legge i corpi entro quei limiti:
un corpo malformato produce il diagnostico sintattico, mentre lo stesso corpo
seguito da una dichiarazione duplicata produce deterministicamente `NOME-002`.
I prodotti validi da 179/333 e 176/330 byte restano byte-identici. PNT-0449
**Bozza** riusa quindi analizzatore di espressioni, costruttore T0Z1 e abbassatore
RIG1 comuni nei due osservatori PNT-0411: il vettore con `più`/`per` e
sottrazione controllata produce T0Z1/RIG1/TALO da 567/818/1.300 byte e uscita
42; le istanze precedenti restano byte-identiche e nessun prodotto introduce
discriminanti. PNT-0450 **Bozza** aggiunge un solo legame `Intero` a ciascun
osservatore: gli inizializzatori sono valutati una volta e i corpi ne riusano
la destinazione virtuale. Il vettore produce T0Z1/RIG1/TALO da
599/812/1.292 byte, raggiunge ancora l'uscita 42 e rifiuta locali inutilizzati,
autoreferenziali, duplicati, fuori ambito o di tipo errato.
PNT-0451 **Bozza** aggiunge il secondo legame dipendente: il suo
inizializzatore deve leggere il primo e il corpo deve leggere il secondo. Il
vettore produce T0Z1/RIG1/TALO da 647/826/1.316 byte, raggiunge l'uscita 42 e
rifiuta dipendenza assente, autoreferenzialità, duplicato, ultimo locale morto,
terzo locale e riferimento in avanti.
PNT-0452 **Bozza** aggiunge un parametro `Intero` a ciascun osservatore: firma
e chiamata concordano, il primo legame usa il parametro e l'abbassamento lo
carica una volta. Il vettore produce T0Z1/RIG1/TALO da 679/836/1.340 byte,
raggiunge l'uscita 42 e rifiuta tipo o arità errati, parametro inutilizzato,
nome locale duplicato e indici parametro T0Z1/RIG1 fuori dominio.
PNT-0453 **Bozza** consente alla chiamata di derivare il parametro con una
misura aritmetica chiusa. `4 meno 2` è valutato nella parte anteriore Seed e
piegato nel letterale T0Z1 `2`; T0Z1/RIG1/TALO misurano ancora
679/836/1.340 byte, l'uscita resta 42 e overflow, underflow o nome libero sono
rifiutati prima dell'abbassamento.
PNT-0454 **Bozza** conserva invece nel chiamante una somma locale `Intero`:
T0Z1 assegna alla misura e ai due risultati gli indici 0/1/2, mentre RIG1
calcola la somma una volta e ne riusa la destinazione nelle due chiamate. Il
vettore produce T0Z1/RIG1/TALO da 711/838/1.348 byte, raggiunge l'uscita 42 e
rifiuta operatore, valori attesi, nomi, riferimenti o riuso SSA incoerenti
senza modificare il limite di risorse.
PNT-0455 **Bozza** rende quella misura dipendente da una base locale precedente:
T0Z1 assegna a base, misura e risultati gli indici 0/1/2/3, mentre RIG1 emette
una sola costante, somma due usi della sua destinazione e inoltra la nuova
destinazione alle due chiamate. Il vettore produce T0Z1/RIG1/TALO da
727/832/1.340 byte, raggiunge l'uscita 42 e rifiuta riferimenti alla base
assenti, discordanti, futuri o non dominanti senza aumentare i limiti.
PNT-0456 **Bozza** sposta la base nel parametro `Intero` di una coordinatrice:
T0Z1 conserva sette procedure, tre locali e l'involucro nullario; RIG1 mantiene
otto definizioni nella coordinatrice e una chiamata esplicita da `principale`.
Il vettore produce T0Z1/RIG1/TALO da 757/888/1.437 byte, raggiunge l'uscita 42
e rifiuta firma, riferimento, operando o arco di chiamata incoerenti.
PNT-0457 **Bozza** rende nominali coordinatrice, parametro, misura e risultati
locali: T0Z1 conserva procedura e parametro, risolve i legami negli indici
`0/1/2` e RIG1 conserva il nome della coordinatrice sullo stesso grafo SSA.
Il vettore produce T0Z1/RIG1/TALO da 769/892/1.441 byte, raggiunge l'uscita 42
e rifiuta collisioni, nomi vuoti e riferimenti incoerenti. PNT-0458 **Bozza**
rende parametrica la sequenza scalare della coordinatrice: la forma senza
misura locale usa direttamente il parametro, assegna i due risultati agli
indici `0/1` e produce quindici componenti RIG1; la forma PNT-0457 conserva
misura, indici `0/1/2`, sedici componenti e byte invariati. Il nuovo vettore
produce T0Z1/RIG1/TALO da 740/887/1.428 byte, raggiunge l'uscita 42 e rifiuta
cardinalità, indici, usi futuri o componenti incoerenti. A quel varco la parte
anteriore componibile, il validatore e la parte posteriore misuravano
63.688/56.703/62.498 byte; il caso sorgente massimo misurava 65.120 byte, con
416 byte di margine. PNT-0459 **Bozza** compone poi
l'argomento della coordinatrice da un vettore compatto e un accesso totalizzato:
T0Z1/RIG1/TALO misurano 768/909/1.484 byte, l'eseguibile termina con 42 e la
forma PNT-0458 resta byte-identica. PNT-0460 **Bozza** applica prima il secondo
osservatore all'accesso: T0Z1/RIG1/TALO misurano 780/918/1.500 byte, le due
chiamate sono ordinate e PNT-0459 resta byte-identica.
PNT-0461 **Bozza** seleziona ora per nome anche il primo osservatore: l'indice
`0` attraversa T0Z1/RIG1, il valore cambia da 1 a 7 prima della coordinatrice e
PNT-0460 resta byte-identica.
PNT-0462 **Bozza** separa infine quel ruolo: `preparaFase` è raccolta come
ottava procedura unaria, occupa l'indice `5`, sposta la coordinatrice a `6` e
produce T0Z1/RIG1/TALO da 837/982/1.608 byte fino all'uscita nativa 42. Le
forme a sette procedure restano byte-identiche. PNT-0463 **Bozza** fa restituire
alla fase un prodotto binario per valore: la coordinatrice ne proietta il
secondo membro e produce T0Z1/RIG1/TALO da 894/1.001/1.636 byte fino all'uscita
nativa 42; tutte le forme PNT-0449…0462 restano byte-identiche.
PNT-0464 **Bozza** proietta entrambe le componenti dello stesso prodotto: la
prima alimenta il cammino sintattico ed è riusata come ripiego, la seconda
alimenta il cammino dei tipi. T0Z1/RIG1/TALO misurano 931/1.001/1.635 byte e
l'uscita nativa resta 42; le forme PNT-0449…0463 restano byte-identiche.
PNT-0465 **Bozza** conserva l'esito scelto come `RisultatoIntero` attraverso
quattro blocchi RIG1 e lo recupera soltanto in `principale` con ripiego zero.
T0Z1/RIG1/TALO misurano 953/1.136/1.748 byte, il telaio usa diciannove celle
su 32 e l'uscita nativa resta 42; le forme PNT-0449…0464 restano
byte-identiche.
PNT-0466 **Bozza** inoltra quell'esito al consumatore storico `combina` con
`errore(0)` e ripiego zero. T0Z1/RIG1/TALO misurano 976/1.110/1.756 byte,
l'uscita nativa resta 42 e le forme PNT-0449…0465 restano byte-identiche.
PNT-0467 **Bozza** sostituisce il carico neutro con
`errore(sondaSintassi(1))`: una sola chiamata scalare produce 7 prima della
costruzione composta. T0Z1/RIG1/TALO misurano 988/1.119/1.764 byte, l'uscita
nativa resta 42 e le forme PNT-0449…0466 restano byte-identiche.
PNT-0468 **Bozza** sostituisce anche il ripiego finale zero con
`sondaTipi(1)`: le due chiamate scalari restano ordinate e riusano il
letterale uno nella RIG1. T0Z1/RIG1/TALO misurano 1.000/1.122/1.772 byte,
l'uscita nativa resta 42 e le forme PNT-0449…0467 restano byte-identiche.
PNT-0469 **Bozza** sostituisce la costruzione diretta del secondo errore con
`controllaSintassi(0, sondaSintassi(1))`: il verificatore binario riceve una
sola valutazione della sonda e il risultato attraversa `combina` come secondo
argomento. T0Z1/RIG1/TALO misurano 1.014/1.126/1.772 byte, l'uscita nativa
resta 42 e le forme PNT-0449…0468 restano byte-identiche.
PNT-0470 **Bozza** sostituisce il ripiego scalare diretto con
`recupera(controllaTipi(0, sondaTipi(1)), 1)`: RIG1 usa `salta_somma`, due
bracci e un blocco di unione parametrico prima di passare lo scalare a
`combina`. T0Z1/RIG1/TALO misurano 1.049/1.218/1.844 byte, l'uscita nativa
resta 42 e le forme PNT-0449…0469 restano byte-identiche.
PNT-0471 **Bozza** conserva il risultato di `controllaTipi` nel legame locale
stabile `r: RisultatoIntero` prima di `recupera(r, 1)`: T0Z1 conserva legame e
riferimento locale zero, RIG1 riusa una sola definizione SSA e la catena misura
1.065/1.218/1.844 byte con uscita nativa 42. Le forme PNT-0449…0470 restano
byte-identiche.
PNT-0472 **Bozza** inoltra lo stesso `r` come secondo argomento strutturato di
`combina` e lo ispeziona anche mediante `recupera(r, 1)`: i due riferimenti
T0Z1 risolvono il locale zero e una sola definizione SSA alimenta entrambi gli
usi. T0Z1/RIG1/TALO misurano 1.032/1.198/1.812 byte con uscita nativa 42; le
forme PNT-0449…0471 restano byte-identiche.
PNT-0473 **Bozza** interpone la procedura identità tipata
`inoltraDiagnostica` prima del secondo argomento: parametro e ritorno
`RisultatoIntero` attraversano il nono record, mentre `recupera` continua a
usare la stessa produzione SSA di `r`. T0Z1/RIG1/TALO misurano
1.089/1.264/1.943 byte con uscita nativa 42; la parte anteriore componibile
misura 64.586 byte e l'involucro limite uniforme da 2.048 byte 63.606 byte,
con 1.930 byte sotto `FILE_CAP`. Le forme PNT-0449…0472 restano
byte-identiche.
PNT-0474 **Bozza** aggiunge il secondo legame locale
`s: RisultatoIntero`, prodotto da `controllaSintassi`: `s` attraversa
`inoltraDiagnostica`, mentre `r` resta lo scrutinio del recupero. La catena
T0Z1/RIG1/TALO misura 1.138/1.284/1.975 byte e termina con 42; la parte
anteriore misura 65.134 byte, il vettore positivo 65.473 byte e il caso
uniforme massimo 64.118 byte. Le forme PNT-0449…0473 restano byte-identiche.
PNT-0475 **Bozza** sposta tutti i recuperi nella politica finale: `combina`
riceve l'esito della coordinatrice, `s` inoltrato e `r` ancora strutturato. La
catena T0Z1/RIG1/TALO misura 1.136/1.297/2.023 byte, la politica RIG1 ha sette
blocchi e l'uscita resta 42. La parte anteriore misura 65.121 byte, il vettore
positivo 65.397 byte e i casi massimi 64.160/64.148 byte. Le forme precedenti
restano accettate e deterministiche.
PNT-0476 **Bozza** aggiunge al comando pubblico un candidato Seed dedicato alla
grammatica PNT-0407, senza analisi semantica ospitante: il prodotto da 20.138
byte emette la T0Z1 canonica da 242 byte e il trasformatore comune produce
RIG1/TALO da 394/730 byte. Il Mach-O firmato termina con 42, mentre la parte
anteriore componibile e il trasformatore canonico restano byte-identici a
65.121 e 17.306 byte.
PNT-0477 **Bozza** applica lo stesso confine pubblico alla grammatica PNT-0408:
il candidato Seed da 20.404 byte emette la T0Z1 canonica da 261 byte e
l'involucro comune da 57.221 byte produce RIG1/TALO da 402/746 byte. I due
risultati conservano ordine e identità in `X0`…`X3`, il ripiego scalare occupa
`X4` e il Mach-O firmato termina con 42; i prodotti canonici restano ancora
byte-identici a 65.121 e 17.306 byte.
PNT-0478 **Bozza** porta nello stesso confine la grammatica PNT-0409: il
candidato Seed da 21.297 byte emette la T0Z1 canonica da 394 byte e l'involucro
comune da 60.000 byte produce RIG1/TALO da 643/1.003 byte. I verificatori unari
conservano parametri, quattro blocchi ciascuno e destinazioni distinte; il
ripiego resta in `X4` e il Mach-O firmato termina con 42. Il dispatcher lascia
5.536 byte sotto `FILE_CAP` e i prodotti canonici restano byte-identici.
PNT-0479 **Bozza** porta nello stesso confine la grammatica PNT-0410: il
candidato Seed da 21.813 byte emette la T0Z1 canonica da 436 byte e l'involucro
comune corrente da 62.735 byte produce RIG1/TALO da 659/1.035 byte. I
verificatori binari conservano ordine atteso/osservato, confronto `%1`/`%0`,
contenuto d'errore `%1` e destinazioni distinte; il Mach-O firmato termina con
42. Il dispatcher lascia 2.801 byte sotto `FILE_CAP` e i prodotti canonici
restano byte-identici.
`strumenti/talec.py` orchestra
i confini senza analizzare il sorgente; i prodotti RIM1 Accettati restano
byte-identici. PNT-0427 **Bozza** completa il primo varco modulare: libreria e
principale sono convalidate come unità distinte, poi il legame qualificato
risolto produce RIG1/TALO da 131/383 byte e Mach-O pre-firma con SHA-256
`bcaca719337957466c3fc205e099fae71ef25bf47ef4958b5ef43ab5e84d61c1`.
L'artefatto della parte anteriore modulare misura 3.069 byte (4.565 con entrambe
le unità al limite di 512 byte). PNT-0428 **Bozza** completa il varco
multi-simbolo senza monoliticizzarlo: la stessa invocazione produce TALI da 87
byte, TALO da 216 e 320 byte e Mach-O pre-firma con SHA-256
`abdf5b32b49f4ecfc55cb381d9b67fdecd1985190def2a6bfa4ae18af42fd354`.
PNT-0429 **Bozza** integra ora il collegamento per nome PNT-0333: gli ordini
canonico e invertito producono TALO principali distinti da 320 byte con
rilocazioni `[0,1]` e `[1,0]`, ma lo stesso Mach-O. PNT-0430 **Bozza** integra
il piano PNT-0334: i casi con solo `incrementa` o solo `raddoppia` producono
TALO da 261 o 260 byte, mentre lo stadio autonomo consuma anche una TALI minima.
Fino a PNT-0430 i quattro involucri Seed misuravano 5.597, 4.106, 7.587 e
10.128 byte. PNT-0431 **Bozza** consuma la firma nullaria PNT-0335: TALI 108,
TALO 258/259 e chiamata senza argomento sintetico. PNT-0432 **Bozza** consuma
ora la firma binaria PNT-0336: TALI 126, TALO 297/264, argomenti ordinati in
`X0`/`X1` e Mach-O con uscita 42. PNT-0433 **Bozza** porta quindi le tre unità
PNT-0337 nello stesso comando: conserva due TALI da 62/60 byte, tre TALO da
173/168/316 byte e collega due simboli provenienti da oggetti distinti.
PNT-0434 **Bozza** integra la catena PNT-0338: la libreria intermedia
consuma la TALI di `algebra`, espone TALI 63 e conserva due rilocazioni nel
TALO da 303 byte; il principale da 259 byte consuma soltanto la sua TALI. Gli
PNT-0435 **Bozza** integra PNT-0339: `matematica` e `calcolo` ricevono la
stessa TALI 62, espongono TALI 63/60 e producono TALO 303/327; il principale
consuma soltanto le due TALI derivate e produce TALO 317. I sette prodotti
restano distinti. PNT-0436 **Bozza** incorpora nel collegatore pubblico la
classificazione PNT-0340: le 24 disposizioni sono coperte dall'invariante, cinque
collegamenti rappresentativi producono lo stesso Mach-O e duplicati, corruzioni
o troncamenti sono rifiutati. Il linker misura ora 12.219 byte. Il produttore
TALI comune misura 12.085 byte e il compilatore comune dei rami 7.131 byte. Il
PNT-0437 **Bozza** conserva la regressione TALP v1 dedicata. PNT-0438 **Bozza**
integra PNT-0342 nel comando comune e PNT-0439 **Bozza** compone PNT-0343.
PNT-0440 **Bozza** porta quindi PNT-0344 nello stesso confine per `N=4`.
PNT-0441 **Bozza** integra ora PNT-0345: il produttore SeedBC da 14.560 byte
costruisce lo stesso piano topologico parametrico per `N=2…4`; il consumatore
da 21.433 byte lo ricava da `SIMBOLI`/`STRINGHE`, rifiuta i grafi invalidi,
autentica gli oggetti e seleziona soltanto allora uno dei tre emettitori
Accettati. I tre Mach-O canonici e i pacchetti da 450, 677 e 1.144 byte restano
byte-identici; TALI e TALO restano distinti. PNT-0442 **Bozza** sostituisce nel
percorso attivo quella scelta finale: il produttore misura 14.580 byte, il
consumatore 24.106 byte e usa PNT-0346 per delimitazione/piano e PNT-0347 per
layout e `CALL26`. N=5 resta escluso e diagnostica, TALP e Mach-O restano
invariati. PNT-0443 **Bozza** fa convergere anche le due classi composte sul
confine T0Z1 e sulla parte posteriore RIG1 comune. PNT-0444 **Bozza** rende
parametriche dichiarazioni, riferimenti e dimensioni della prima classe
composta. PNT-0445 **Bozza** rende parametrici i due osservatori della seconda
e porta entrambe le somme nel costruttore T0Z1 comune. PNT-0446 **Bozza** rende
parametrici anche i verificatori e il consumatore, lasciando fisso soltanto
`principale`. PNT-0447 **Bozza** estrae e riusa la tabella nominale anche per i
due produttori PNT-0406. PNT-0448 **Bozza** raccoglie le tre testate prima di
leggere i corpi delimitati e fissa la precedenza diagnostica senza aggiungere
profili. PNT-0449 **Bozza** generalizza poi i due corpi osservatore ai
letterali combinati da `più`, `meno` e `per`, conservando nodi, tipi, profili e
formati. PNT-0450 **Bozza** applica quindi un ambiente locale concreto agli
osservatori e conserva la singola valutazione anche quando il corpo riusa il
valore. PNT-0451 **Bozza** estende l'ambiente a due legami ordinati e conserva
dipendenza e dominanza nel DAG RIG1. PNT-0452 **Bozza** aggiunge zero o un
parametro `Intero`, distinto dai locali e inoltrato dalla chiamata, con singolo
caricamento nel DAG RIG1. PNT-0453 **Bozza** collega la prima misura concreta,
chiusa e statica, normalizzandola nel letterale T0Z1 equivalente. PNT-0454
**Bozza** conserva quindi una somma locale del chiamante, con dominanza e
singola valutazione esplicite fino a RIG1. PNT-0455 **Bozza** fa dipendere la
misura da una base locale precedente e ne conserva il riuso SSA nei due
operandi della somma. PNT-0456 **Bozza** trasferisce la base nel parametro di
una coordinatrice unaria, conserva una sola misura dominatrice e mantiene
`principale` come involucro nullario esplicito. PNT-0457 **Bozza** risolve poi
per ambito i nomi strutturali di coordinatrice, parametro, misura e risultati.
PNT-0458 **Bozza** deriva quindi indici e componenti dalla presenza di zero o
una misura locale. PNT-0459 **Bozza** deriva l'ingresso da un accesso totalizzato
a vettore compatto e PNT-0460 **Bozza** ne fa produrre il valore dal secondo
osservatore prima della coordinatrice. PNT-0461 **Bozza** risolve nominalmente
il produttore fra entrambi gli osservatori e rende osservabile la trasformazione
`1 → 7`; PNT-0462 **Bozza** ne separa il ruolo in una terza procedura unaria
con record e indice propri. PNT-0463 **Bozza** rende l'uscita di quella fase un
prodotto binario e ne conserva costruzione, passaggio per valore e proiezione
attraverso T0Z1/RIG1. PNT-0464 **Bozza** proietta entrambe le componenti in
ordine e le usa in cammini osservatore distinti, mantenendo la prima come
ripiego. PNT-0465 **Bozza** conserva il risultato selezionato dalla
coordinatrice fino al chiamante, PNT-0466 **Bozza** lo passa a una procedura
di totalizzazione distinta, PNT-0467 **Bozza** calcola mediante una chiamata
scalare il carico del secondo esito e PNT-0468 **Bozza** calcola con una
seconda chiamata il ripiego finale; PNT-0469 **Bozza** produce poi il secondo
esito mediante un verificatore binario nominato e PNT-0470 **Bozza** fa
attraversare anche al ripiego un secondo verificatore e un recupero esplicito.
PNT-0471 **Bozza** conserva prima quell'esito nel legame locale `r`, che viene
risolto nel T0Z1 ed eliminato in favore del valore SSA nella RIG1.
PNT-0472 **Bozza** riusa quel valore sia nel confine di totalizzazione sia nel
recupero a blocchi, senza una seconda produzione.
PNT-0473 **Bozza** interpone una procedura identità tipata, conservando
parametro, ritorno e riuso SSA del risultato composto attraverso il nuovo
confine nominale.
PNT-0474 **Bozza** mantiene due risultati locali distinti: inoltra `s` e
recupera `r`, conservando produttori, indici e valori SSA separati.
PNT-0475 **Bozza** inoltra anche `r` ancora strutturato alla politica ternaria,
che concentra i tre recuperi in sette blocchi e conserva l'ordine dei tre
valori SSA.
PNT-0476 **Bozza** rende raggiungibile dallo stesso comando anche la grammatica
PNT-0407 con due produttori e una politica binaria su risultati composti; T0Z1,
RIG1 e TALO restano quelli già verificati e l'ospite seleziona soltanto prodotti
Seed. PNT-0477 **Bozza** estende il medesimo schema alla grammatica PNT-0408:
la politica riceve i due risultati e il ripiego scalare nel quinto argomento
ABI, senza reinterpretazione ospitante. PNT-0478 **Bozza** applica lo schema a
PNT-0409: due verificatori unari dipendenti dai rispettivi parametri producono
gli esiti strutturati prima della stessa politica. PNT-0479 **Bozza** porta
nello stesso percorso i verificatori binari PNT-0410, conservando separati
riferimento e misura. PNT-0411 non richiede un candidato
dedicato: il comando la raggiunge già attraverso la parte anteriore componibile
PNT-0443 (T0Z1/RIG1 da 538/793 byte) e la prova pubblica ne verifica le uscite
42, 30, 24 e 37. Il prossimo incremento utile riduce un riconoscitore chiuso,
tenendo conto dei 2.801 byte residui nel dispatcher comune.
Niente F3kn e nessun merge implicito di `talec-funzioni*` in `talec.seed`.

## Esperimenti successivi non canonici

PNT-0359 e PNT-0360 aprono ora il
percorso funzionale: oracolo e prodotto Seed dimostrano ricorsione disciplinata
fino al Mach-O nativo con uscite 55 e 120. PNT-0364…0411 trasferiscono il
confine in `RI-generale-v1`/`RIG1`, lasciando RIM1 invariata, selezionano
`MUL` dai dati d'ingresso, trasportano un risultato attraverso un parametro
di blocco, dispongono un prodotto binario, analizzano esaustivamente una somma
binaria locale e portano prodotti incorporato, nominato e riusato dal sorgente
alla T0Z1 centrale e alla RIG1 fino all'uscita 42 sulla macchina
Seed. Il legame composto binario monouso è risolto ed eliminato prima della RI;
quando entrambe le componenti sono usate, PNT-0374 lo conserva in T0Z1 e genera
una sola costruzione RIG1. PNT-0375 elimina T0A1 dal percorso candidato di
questo caso e produce direttamente la T0Z1 byte-identica. PNT-0376 generalizza
il frontend diretto al prodotto nominato monouso; PNT-0377 porta sullo stesso
varco la coppia incorporata. Gli artefatti diretti riusato/nominato/incorporato
misurano 36.232/36.124/33.775 byte dopo la validazione condivisa PNT-0390;
PNT-0387, PNT-0388 e PNT-0389 restano isolate. I percorsi migrati misurano
64.418/64.310/64.194 byte. PNT-0378 conserva
due componenti aritmetiche nella T0Z1/RIG1 da 108 byte e usa un frontend
separato da 43.128 byte; il TALO da 340 byte e il Mach-O terminano con 42.
PNT-0379 conserva un legame intero precedente nella T0Z1 da 124 byte e ne
riusa un solo valore virtuale nella RIG1 da 102 byte; il frontend da 46.456
byte produce TALO da 332 byte e Mach-O con uscita 42. PNT-0380 annida due
legami interi nella T0Z1 da 156 byte e li elimina in due valori virtuali RIG1
condivisi; RIG1 110 byte, TALO 348 byte, frontend 46.624 byte e uscita 42.
PNT-0381 compone una procedura unaria, un legame locale e una chiamata: T0Z1
169 byte, RIG1 151 byte, TALO 420 byte, frontend 63.986 byte e uscita 42.
PNT-0382 distingue due parametri e due argomenti nella stessa composizione:
T0Z1 191 byte, RIG1 159 byte, TALO 436 byte, frontend 64.137 byte e uscita 42.
PNT-0383 inoltra poi il risultato di questa chiamata binaria a una seconda
procedura unaria: T0Z1 257 byte, RIG1 231 byte, TALO 559 byte, frontend 64.540
byte e uscita RI e nativa 42. PNT-0384 nomina il risultato composto in un
legame locale e lo usa due volte senza ricalcolo: T0Z1 289 byte, RIG1 239 byte,
TALO 575 byte, frontend 64.744 byte e uscita RI e nativa 42. PNT-0385 conserva
due risultati unari distinti come argomenti ordinati di una chiamata binaria:
T0Z1 269 byte, RIG1 240 byte, TALO 567 byte, frontend 64.588 byte e uscita RI
e nativa 42. PNT-0386 conserva gli stessi risultati in due legami distinti:
T0Z1 301 byte, RIG1 240 byte, TALO 567 byte, frontend 64.836 byte e uscita RI
e nativa 42. PNT-0387 distingue anche le procedure `incrementa` e `raddoppia`:
T0Z1 354 byte, RIG1 302 byte, TALO 681 byte, frontend dedicato 55.167 byte e
uscita RI e nativa 42; inversione e alias producono rispettivamente 54 e 32.
PNT-0388 riusa poi il risultato di `incrementa(12)` sia presso `aumenta` sia
nella chiamata finale: T0Z1 352 byte, RIG1 294 byte, TALO 671 byte, frontend
dedicato 56.272 byte con 9.264 byte di margine e uscita RI e nativa 42. La
sostituzione con il letterale equivalente resta fuori dal profilo.
PNT-0389 dirama invece `incrementa(8)` verso `aumenta` e `raddoppia`, poi
ricompone i risultati distinti: T0Z1 433 byte, RIG1 365 byte, TALO 793 byte,
frontend dedicato 57.725 byte con 7.811 byte di margine e uscita RI e nativa
42. L'inversione produce 48 e gli alias producono 36 o 54. PNT-0390 rende i
consumatori mutuamente esclusivi: T0K1 620 byte, T0Z1 337 byte, RIG1 438 byte,
TALO 816 byte e uscita RI e nativa 42; il selettore vero produce 24. La
macchina Seed usa stadi da 42.744/13.092/14.546/25.407/8.080 byte e rifiuta
anche il tipo corrotto della testata dell'alternativa. PNT-0391 sostituisce i
primi due stadi candidati con una parte anteriore monostadio da 52.936 byte: riceve il
sorgente, produce direttamente la stessa T0Z1 da 337 byte e lascia T0K1 al
solo oracolo storico. RIG1, TALO, Mach-O e uscite restano invariati. PNT-0392
introduce poi `RisultatoIntero`: T0Z1 116 byte, RIG1 216 byte, TALO 506 byte e
stadi Seed 20.667/2.354/31.967/6.840 byte conservano variante e contenuto lungo
due chiamate; `errore(7)` gestito produce 42 e `successo(24)` produce 24.
PNT-0393 nomina il risultato in un legame immutabile: T0Z1 132 byte e stadi
Seed 21.359/2.829/31.967/6.840 byte conservano tipo e ambito; RIG1/TALO/Mach-O
restano byte-identici a PNT-0392 e le uscite restano 42/24. PNT-0394 passa il
legame a `gestisce(esito: RisultatoIntero)`: T0Z1/RIG1/TALO misurano
179/272/619 byte, gli stadi Seed 22.535/3.972/32.198/7.292 byte e il parametro
composto attraversa `X0`/`X1` con uscite 42/24. PNT-0395 aggiunge
`ripiego: Intero`: T0Z1/RIG1/TALO misurano 198/280/635 byte, gli stadi Seed
22.882/4.170/32.230/7.356 byte e l'ABI `X0`/`X1`/`X2` produce 42/24/37.
PNT-0396 aggiunge `base: Intero` e `incremento: Intero`: il ripiego è la loro
somma reale nel blocco d'errore; T0Z1/RIG1/TALO misurano 233/302/675 byte, gli
stadi Seed 23.484/4.596/32.318/7.516 byte e l'ABI
`X0`/`X1`/`X2`/`X3` conserva le uscite 42/24/37. PNT-0397 nomina la somma in
un legame locale: T0Z1 cresce a 249 byte, gli stadi Seed misurano
23.869/4.754/32.318/7.516 byte e l'eliminazione pura e monouso torna agli
stessi RIG1/TALO/Mach-O di PNT-0396. PNT-0398 aggiunge `ripiego` come alias
tipato del locale `parziale`: T0Z1 cresce a 265 byte, gli stadi Seed misurano
24.280/4.924/32.318/7.516 byte e l'alias è eliminato senza cambiare ABI o
risorse. PNT-0399 rende il secondo legame una nuova somma dipendente:
T0Z1/RIG1/TALO crescono a 281/310/691 byte, gli stadi Seed misurano
25.676/5.060/32.350/7.580 byte e il criterio delle celle effettivamente
indirizzate accetta dodici accessi in diciotto posizioni riservate. PNT-0400
riusa `parziale` sia nel secondo sia nel terzo calcolo: T0Z1/RIG1/TALO
misurano 313/318/707 byte, gli stadi Seed 24.989/5.348/32.382/7.644 byte e
tredici celle sono indirizzate in venti posizioni riservate. PNT-0401 porta
`parziale` attraverso la diramazione verso due blocchi dominati: T0Z1/RIG1/TALO
misurano 334/385/771 byte, gli stadi Seed 25.247/5.806/32.650/7.900 byte e
quindici celle sono indirizzate in ventiquattro posizioni riservate. Il
PNT-0402 riunisce poi i valori dei due rami in un parametro `Intero` e lo
consuma in una somma successiva: T0Z1/RIG1/TALO misurano 366/416/779 byte, gli
stadi Seed 27.635/6.168/32.774/7.932 byte e sedici celle sono indirizzate in
ventisei posizioni riservate. PNT-0403 inoltra direttamente `parziale` dal
ramo falso e riusa il parametro di `unione` nelle somme di `ripiego` e
`totale`: T0Z1/RIG1/TALO misurano 382/416/779 byte, gli stadi Seed
27.759/6.328/32.774/7.932 byte e le sedici celle indirizzate restano entro
ventisei posizioni riservate. PNT-0404 trasporta invece due componenti
ordinate attraverso la stessa `unione`: i due predecessori usano `salta_con`
di arità due e la continuazione riceve parametri distinti. T0Z1/RIG1/TALO
misurano 403/417/779 byte, gli stadi Seed 26.167/6.388/32.778/7.932 byte e le
uscite native sono 42/24/30; il fotogramma conserva sedici celle indirizzate
in ventisei posizioni riservate. PNT-0405 trasporta quindi un solo
`RisultatoIntero` attraverso l'unione: variante e contenuto occupano un
parametro `Somma[Intero,Intero]` e alimentano `salta_somma` nella
continuazione. T0Z1/RIG1/TALO misurano 160/325/610 byte, gli stadi Seed
22.216/4.077/34.215/7.256 byte e le uscite native sono 42/24/30; il
fotogramma di `principale` conserva sedici celle indirizzate in diciotto
posizioni riservate. PNT-0406 conserva poi due risultati composti locali
prodotti da `iniziale()` e `alternativo()`: T0Z1/RIG1/TALO misurano
176/330/585 byte, gli stadi Seed 22.059/3.378/35.665/7.156 byte e le uscite
native 42/30/24 provano la priorità dei due recuperi; il fotogramma resta entro
quattordici posizioni. PNT-0407 inoltra poi i due risultati insieme a
`gestisce`: T0Z1/RIG1/TALO misurano 242/394/730 byte, gli stadi Seed
23.359/4.232/37.637/7.736 byte e le due coppie composte attraversano l'ABI in
`X0`/`X1` e `X2`/`X3`; le uscite native restano 42/30/24. PNT-0408 aggiunge
il ripiego scalare scelto dal chiamante: T0Z1/RIG1/TALO misurano
261/402/746 byte, gli stadi Seed 23.720/4.472/39.421/7.800 byte e `X4` resta
distinto dalle due coppie; le uscite native sono 42/30/24/37. PNT-0409 rende
poi unarie entrambe le produttrici: il codice zero produce successo, gli altri
codici diventano il contenuto dell'errore; l'esito attraversa unione, ritorno
e chiamata prima del consumatore ternario. T0Z1/RIG1/TALO misurano
394/643/1.003 byte, gli stadi Seed 24.890/5.940/42.655/8.828 byte e le uscite
native restano 42/30/24/37 senza aumentare il limite del frame. PNT-0410
separa quindi riferimento e misura: `verificaSintassi` e `verificaTipi`
ricevono `atteso` e `osservato`, confrontano i due parametri e conservano il
valore osservato nell'errore. T0Z1/RIG1/TALO misurano 436/659/1.035 byte, gli
stadi Seed 25.694/6.412/45.103/8.956 byte e le uscite native restano
42/30/24/37 con produttori binari. PNT-0411 calcola poi le osservazioni in due
funzioni nulle e pure, ciascuna composta da una somma, e le usa come secondi
argomenti annidati delle verifiche. T0Z1/RIG1/TALO misurano 538/793/1.255
byte, gli stadi Seed 27.268/7.632/48.277/9.836 byte e le uscite native restano
42/30/24/37. Il profilo rende osservabile il confine di chiamata scalare ma
non rappresenta ancora fasi reali di `talec`. PNT-0452 prova ora lo stesso
confine con un parametro `Intero` e fino a due locali dipendenti; PNT-0453
deriva tale parametro da una misura aritmetica chiusa e PNT-0454 conserva la
somma nel chiamante con due usi. PNT-0455 fa dipendere la somma da una base
locale precedente e PNT-0456 la sposta nel parametro di una coordinatrice
unaria; PNT-0457 ne rende nominali procedura, parametro e legami, PNT-0458
deriva la sequenza a zero o una misura, PNT-0459 compone un ingresso
strutturato incorporato, PNT-0460 ne fa produrre il valore dal secondo
osservatore, PNT-0461 seleziona nominalmente anche il primo, PNT-0462 aggiunge
la procedura produttrice distinta e PNT-0463 ne trasporta il risultato composto
fino alla proiezione nella coordinatrice; PNT-0464 consuma separatamente le due
componenti nei cammini sintattico e dei tipi; PNT-0465 conserva l'esito
strutturato scelto dalla coordinatrice fino a `principale`, PNT-0466 lo
inoltra al consumatore storico, PNT-0467 calcola il carico dell'esito di
supporto e PNT-0468 calcola anche il ripiego finale prima della riduzione
scalare; PNT-0469 sostituisce il costruttore diretto dell'esito di supporto
con `controllaSintassi` e PNT-0470 recupera il ripiego dal `RisultatoIntero`
prodotto da `controllaTipi`; PNT-0471 lo conserva prima nel locale stabile `r`
e PNT-0472 riusa lo stesso `r` come argomento strutturato senza rivalutare la
catena; PNT-0473 lo fa attraversare una procedura identità tipata prima del
consumo, mantenendo la medesima produzione SSA; PNT-0474 conserva inoltre il
distinto `s` per l'inoltro e lascia `r` al recupero. Il prossimo
incremento può estendere la propagazione diagnostica o separare un ulteriore stadio;
provenienza diagnostica autenticata e contratto generale di traboccamento
restano rafforzamenti distinti.
Più definizioni, sezioni dati e collezioni oltre i limiti correnti sono
giustificate soltanto quando uno di questi dimostratori le richiede.

La [strategia di autocompilazione](STRATEGIA-DI-AUTOCOMPILAZIONE.md) e la
[scala di autosufficienza](SCALA-AUTOSUFFICIENZA.md) fissano i criteri di
ingresso e la mappa degli stadi. Un'altra soglia numerica interna non
costituisce un incremento prioritario.
