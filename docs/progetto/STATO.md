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
| `talec` | Attuato per il profilo aritmetico F2–F3km | analisi consolidata, emissione AArch64/TALO e prove F |
| Nucleo semantico | Oracolo candidato completo nel profilo intero puro; non ancora prodotto né canone | PNT-0361/0362 Bozze, `funzione`, riferimenti risolti, tipi ed effetti vuoti |
| TALE-0 semantica | Confine centrale testuale completo nell'oracolo; primo sottoinsieme binario nel prodotto Seed | PNT-0363/0365/0367/0368/0371…0375 Bozze, trentadue `T0Z1` tipizzate e risolte; coppia e vettore nominato migrati da T0D1/T0A1, legame composto riusato prodotto direttamente dal sorgente; canone funzionale da 108 byte sulla macchina Seed |
| RI generale | Catena candidata separata nel prodotto Seed fino al Mach-O pre-firma, con diagnostica TRG1; non ancora canone | PNT-0364/0366…0375 Bozze, RIG1 Fibonacci/fattoriale/unione/prodotto diretto/prodotto nominato/prodotto riusato/prodotto RI/somma da 527/253/245/80/80/95/95/305 byte → TALO da 871/495/478/292/292/316/316/572 byte → Mach-O da 20.480 byte, byte-identici all'oracolo; categorie funzione/procedura, `MUL`, parametri di blocco, composti locali e casi ostili verificati |
| Calcolo funzionale ricorsivo | Oracolo e catena Seed candidati completi; non ancora canone | PNT-0360…0368 Bozze: ricorsione disciplinata, unioni esplicite, confini binari separati e macchina Seed → Mach-O nativo → uscite 55, 120 e 42 |
| Procedure intere | Catena prodotto candidata completa; non ancora canone | PNT-0318 Bozza, frontend/TALE-0/backend Seed, VM sorgente → Mach-O → uscita 42 |
| Legami locali immutabili | Catena prodotto candidata completa; non ancora canone | PNT-0319 Bozza, forma `T0V1`, frame AArch64, VM sorgente → Mach-O → uscita 42 |
| Selezione intera pura | Catena prodotto candidata completa; non ancora canone | PNT-0320 Bozza, forma `T0S1`, `CSET`/`CSEL`, VM sorgente → Mach-O → uscita 42 |
| Ambiti e controllo condizionale | Catena prodotto candidata completa; non ancora canone | PNT-0321 Bozza, forma `T0C1`, salti e ambiti fratelli, VM sorgente → Mach-O → uscita 42 |
| Iterazione limitata | Catena prodotto candidata completa; non ancora canone | PNT-0322 Bozza, forma `T0I1`, riduzione immutabile, `B.HS` e arco all'indietro, VM sorgente → Mach-O → uscita 42 |
| Coppia indicizzabile | Catena prodotto candidata completa; non ancora canone | PNT-0323 Bozza, forma `T0D1`, accesso totalizzato con ripiego e `CSEL`, VM sorgente → Mach-O → uscita 42 |
| Vettore immutabile nominabile | Catena prodotto candidata completa; non ancora canone | PNT-0324 Bozza, forma `T0A1`, descrittore `u64` da 1…3 elementi, frame e accesso totalizzato, VM sorgente → Mach-O → uscita 42 |
| Passaggio del vettore per valore | Catena prodotto candidata completa; non ancora canone | PNT-0325 Bozza, forma `T0P1`, descrittore compatto in `X0`, inoltro e accesso totalizzato, VM sorgente → Mach-O → uscita 42 |
| Memoria posseduta nel frame | Catena prodotto candidata completa; non ancora canone | PNT-0326 Bozza, forma `T0M1`, quattro membri impacchettati in una cella del frame, nessun alias, VM sorgente → Mach-O → uscita 42 |
| Prestito immutabile | Catena prodotto candidata completa; non ancora canone | PNT-0327 Bozza, forma `T0R1`, `presta(dati)`, durata call-scoped, puntatore di sola lettura in `X0`, VM sorgente → Mach-O → uscita 42 |
| Due prestiti immutabili | Catena prodotto candidata completa; non ancora canone | PNT-0328 Bozza, forma `T0B1`, proprietari distinti, puntatori di sola lettura in `X0`/`X1`, VM sorgente → Mach-O → uscita 42 |
| Collegamento separato | Catena oggetto candidata completa; non ancora canone | PNT-0329 Bozza, due TALO indipendenti, simbolo esterno `_incrementa`, rilocazione `CALL26`, VM → Mach-O → uscita 42 |
| Moduli sorgente | Catena candidata completa nel profilo minimo; non ancora canone | PNT-0330 Bozza, `modulo`/`esporta`/`usa`, due sorgenti → due TALO → VM → Mach-O → uscita 42 |
| Interfaccia multi-simbolo | Catena candidata completa per due simboli; non ancora canone | PNT-0331 Bozza, due esportazioni/usi, due `CALL26` verso offset distinti, VM → uscita 42 |
| Interfaccia binaria di modulo | Catena candidata con confine serializzato; non ancora canone | PNT-0332 Bozza, TALI v1 parametrica prodotta e consumata sulla VM → uscita 42 |
| Codegen guidato dall'interfaccia | Catena candidata indipendente dall'ordine; non ancora canone | PNT-0333 Bozza, simboli `[incrementa,raddoppia]`/`[raddoppia,incrementa]`, rilocazioni `[0,1]`/`[1,0]`, linker per nome → 42 |
| Importi parametrici | Catena candidata per una o due dipendenze; non ancora canone | PNT-0334 Bozza, piano iterato, TALI minima, TALO 260/261/320 byte, VM → 42 |
| Firme TALI nullarie | Catena candidata con arità consumata; non ancora canone | PNT-0335 Bozza, firme `[1,1,0]`, `costante()` senza argomento sintetico, VM → 42 |
| Firma TALI binaria | Catena candidata con due argomenti ABI; non ancora canone | PNT-0336 Bozza, firme `[1,1,0,2]`, `somma(20, 22)` in `X0`/`X1`, VM → 42 |
| Tre moduli separati | Catena candidata multi-libreria; non ancora canone | PNT-0337 Bozza, due TALI autonome, tre TALO, `somma(incrementa(19),22)`, VM → 42 |
| Dipendenza transitiva | Catena candidata con libreria non foglia; non ancora canone | PNT-0338 Bozza, `applicazione → matematica → algebra`, tre `CALL26`, VM → 42 |
| Grafo a diamante | Catena candidata con dipendenza condivisa; non ancora canone | PNT-0339 Bozza, quattro TALO, sette `CALL26`, `matematica` e `calcolo` → `algebra`, VM → 42 |
| Ordine oggetti indipendente | Linker candidato non posizionale; non ancora canone | PNT-0340 Bozza, classificazione completa, duplicati/estranei rifiutati, VM → 42 |
| Pacchetto di oggetti | Contenitore candidato auto-delimitante; non ancora canone | PNT-0341 Bozza, TALP v1, quattro lunghezze validate, VM → 42 |
| Pacchetto parametrico | Tre profili candidati con un solo parser; non ancora canone | PNT-0342 Bozza, TALP v2 con 2–4 TALO, tre esecuzioni VM → 42 |
| Grafo derivato dai metadati | Piano del diamante candidato ricavato dai TALO; non ancora canone | PNT-0343 Bozza, `SIMBOLI`/`STRINGHE` → ruoli, validazione integrale separata, VM → 42 |
| Ordinamento topologico | Pianificatore candidato indipendente dai nomi storici; non ancora canone | PNT-0344 Bozza, risoluzione univoca, spareggio lessicografico, cicli rifiutati, VM → 42 |
| Piano topologico parametrico | Pianificatore candidato unico fino a cinque oggetti; non ancora canone | PNT-0345/0348 Bozza, N=2…5; il caso cinque è attraversato dall'emettitore generale |
| Pacchetto topologico | TALP v2 candidato integrato col piano fino a cinque oggetti; non ancora canone | PNT-0346/0349 Bozza, intervalli validati prima dell'estrazione, piano dai simboli, quattro VM → 42 |
| Emissione generale TALO | Linker candidato senza profili chiusi fino a cinque oggetti; non ancora canone | PNT-0347/0348 Bozza, layout e `CALL26` dal grafo, rinomina verificata, quattro VM → 42 |
| Rappresentazione intermedia minima | Confine candidato serializzato, fornito come file esterno e consumato direttamente fino alla vista byte con lunghezza nominale verificata; non ancora canone | PNT-0350…0358 Bozze, RIM1 profili 0…9, riferimento 421 byte, diagnostica TRD1 sugli ingressi ostili, VM → Mach-O → 42 |
| Sequenza byte e testo UTF-8 compatti | Valore immutabile incorporato di 1…3 byte, accesso totale e UTF-8 canonico; non ancora sequenza generale | PNT-0351 Bozza, `T0Q1`, RIM1 profilo 6, casi positivi/negativi e uscita 42 |
| Sequenza byte parametrica | Descrittore compatto passato per valore; la stessa procedura osserva lunghezze diverse in esecuzione | PNT-0352 Bozza, `T0L1`, RIM1 profilo 7, casi positivi/negativi e uscita 42 |
| Inoltro sequenza byte | Descrittore e lunghezza conservati lungo una pipeline di procedure | PNT-0353 Bozza, `T0N1`, RIM1 profilo 8, firma aggregata a ogni chiamata e uscita 42 |
| Vista byte immutabile | Prefisso variabile di un vettore posseduto, senza copia né fuga del prestito | PNT-0354…0356 Bozze, `T0W1`, RIM1 profilo 9, ABI `X0` puntatore/`X1` lunghezza, somma e legame staticamente provati `1…4`, accesso totalizzato e uscita 42 |

## Che cosa sa fare oggi `talec`

Il compilatore Seed riconosce un modulo molto piccolo: fino a tre binding
immutabili di interi nell’intervallo `0…255`, seguiti da una restituzione
aritmetica. Gli operandi possono essere letterali o nomi definiti dai binding;
gli operatori sono `più`, `meno` e `per`; la valutazione è da sinistra verso
destra. Il limite corrente è di settantaquattro operandi.

Se il modulo è valido, l’analisi produce un valore tra `0` e `255`. Da quel
valore il compilatore può emettere la sequenza AArch64 di terminazione o un
oggetto TALO minimo. La catena successiva produce il Mach-O corrispondente.
Dettagli e limiti sono in
[`docs/linguaggio/profilo-aritmetico.md`](../linguaggio/profilo-aritmetico.md).

## Che cosa non va ancora promesso

Il deposito non dimostra ancora:

- il linguaggio TALE completo delineato nel documento fondativo;
- una forma TALE-0 generale per tutti i costrutti previsti;
- il calcolo funzionale ricorsivo come parte del canone Accettato o in RIM1;
  PNT-0360…0375 restano Bozze, pur essendo dimostrate nell'oracolo e, dai
  rispettivi confini osservabili, nel prodotto Seed;
- una RI completa e stabile; RIM1 copre soltanto procedure, locali, selezione,
  controllo terminale, iterazione limitata, la coppia incorporata di T0D1 e la
  sequenza/testo compatta di T0Q1, il parametro `SequenzaByte` di T0L1, il suo
  inoltro in T0N1 e la vista call-scoped di T0W1, pur essendo consumati direttamente;
- procedure oltre i profili candidati `Intero`, parametri aggregati omogenei e
  la firma isolata `(VistaByte, Intero)`;
  PNT-0318 e PNT-0325 restano Bozze e non estendono il canone;
- variabili mutabili, assegnazione o ombreggiamento; PNT-0319 propone soltanto
  legami locali immutabili e resta una Bozza senza autorità normativa;
- controllo generale annidato o non terminale; PNT-0321 propone soltanto due
  blocchi terminali, pur valutando realmente il solo ramo scelto;
- cicli generali, annidati o con uscita anticipata; PNT-0322 propone soltanto
  una riduzione crescente e finita su intervallo semiaperto;
- vettori vuoti, dinamici, mutabili, annidati, oltre quattro membri o
  restituibili; PNT-0326 propone nel prodotto un solo vettore da quattro membri
  posseduto dal frame, distinto dal descrittore compatto da uno a tre membri
  di PNT-0324/0325;
- sequenze di ingresso di lunghezza arbitraria, testo modificabile,
  concatenazione o normalizzazione Unicode; PNT-0351…0358 propongono valori
  compatti e una vista immutabile locale limitata a quattro byte e restano Bozze;
- concorrenza strutturata, che resta legata a una PNT non Accettata;
- un assemblatore e un collegatore generali per l’intera piattaforma;
- un sistema di moduli generale: PNT-0330…0348 portano il candidato a cinque
  unità acicliche, con sole firme intere omogenee fino ad arità due, pur serializzando fino a
  sedici record TALI;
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
3. nuove PNT in Bozza propongono il meccanismo formale con cui consolidare la
   famiglia senza riscrivere PNT Accettate.

Fino all’eventuale accettazione delle nuove proposte, il canone resta la serie
indicata nell’indice ufficiale.

## Prossimo incremento utile

Il passo più utile non è aggiungere un settantacinquesimo caso o una nuova
cardinalità quasi identica. Le PNT-0318…0358 devono attraversare il processo
senza anticiparne l'accettazione. La RIM1 minima è ora osservabile, consumata
direttamente e provata per una vista immutabile su memoria posseduta, con
puntatore in `X0`, lunghezza in `X1` e durata confinata alla chiamata. Il
PNT-0356 collega ora la prova di capacità a un legame immutabile, conservando
definizione e lettura locale in RIM1. PNT-0357 propone ora il file RIM1 esterno:
la parte anteriore con traduttore occupa 49.792 byte e la parte posteriore
RIM1→Mach-O o TRD1 30.495, con confine da 421 byte e risultato valido
byte-identico al monolite storico da 64.780. PNT-0358 propone il risultato
d'errore strutturato con codice e posizione. PNT-0359 e PNT-0360 aprono ora il
percorso funzionale: oracolo e prodotto Seed dimostrano ricorsione disciplinata
fino al Mach-O nativo con uscite 55 e 120. PNT-0364…0375 trasferiscono il
confine in `RI-generale-v1`/`RIG1`, lasciando RIM1 invariata, selezionano
`MUL` dai dati d'ingresso, trasportano un risultato attraverso un parametro
di blocco, dispongono un prodotto binario, analizzano esaustivamente una somma
binaria locale e portano prodotti diretto e nominato dal sorgente, tramite
T0D1/T0A1, alla T0Z1 centrale e alla RIG1 fino all'uscita 42 sulla macchina
Seed. Il legame composto binario monouso è risolto ed eliminato prima della RI;
quando entrambe le componenti sono usate, PNT-0374 lo conserva in T0Z1 e genera
una sola costruzione RIG1. PNT-0375 elimina T0A1 dal percorso candidato di
questo caso, produce direttamente la T0Z1 byte-identica e riduce il seedbc
transitorio da 61.892 a 32.825 byte. Il prossimo incremento prioritario riguarda
un inizializzatore composto calcolato o un'altra classe centrale diretta; provenienza
diagnostica autenticata e contratto
generale di traboccamento restano rafforzamenti distinti.
Più definizioni, sezioni dati e collezioni oltre i limiti correnti sono
giustificate soltanto quando uno di questi dimostratori le richiede.

La [strategia di autocompilazione](STRATEGIA-DI-AUTOCOMPILAZIONE.md) e la
[scala di autosufficienza](SCALA-AUTOSUFFICIENZA.md) fissano i criteri di
ingresso e la mappa degli stadi. Un'altra soglia numerica interna non
costituisce un incremento prioritario.
