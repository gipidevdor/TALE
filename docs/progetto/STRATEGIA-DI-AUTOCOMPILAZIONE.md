# Strategia di autocompilazione

Questo documento è informativo. Ordina il lavoro verso l'autocompilazione e
non modifica sintassi, semantica, formati o stati PNT. Il canone resta formato
dalle PNT Accettate elencate nell'[indice ufficiale](../normativa/INDICE.md).

## Obiettivo terminale

TALE deve costruire il più piccolo sottoinsieme coerente capace di esprimere,
compilare e ricompilare il proprio compilatore. Il risultato terminale non è
soltanto un eseguibile: due generazioni consecutive del compilatore devono
produrre artefatti conformi e riproducibili secondo un contratto approvato.

La piattaforma iniziale resta Apple Silicon, AArch64 e Mach-O. LLVM, Clang e
GCC non sono dipendenze obbligatorie della catena ufficiale. La portabilità
verso altre piattaforme è rinviata finché non rimuove un impedimento diretto.

## Profilo di autocompilazione TALE

Il **Profilo di autocompilazione TALE** è il sottoinsieme minimo del linguaggio,
della biblioteca fondamentale e della catena degli strumenti necessario per
scrivere `talec`. Non coincide con il linguaggio completo immaginato nel
documento fondativo e non autorizza automaticamente capacità ulteriori.

Una capacità entra nel Profilo quando almeno un passaggio del compilatore o un
programma dimostrativo ne mostra la necessità e quando può essere definita,
rappresentata e provata senza eccezioni private. È rinviata quando serve solo a
software applicativo, amplia una soglia già parametrica o aumenta la base
fidata senza sostituire logica ospitante.

Il nucleo previsto comprende:

- scalari, procedure, parametri, chiamate e restituzione;
- dichiarazioni locali immutabili e variabili locali mutabili con
  inizializzazione obbligatoria;
- selezione e iterazione strutturata;
- record, unioni discriminate, sequenze e testo UTF-8;
- accesso indicizzato sicuro e gestione esplicita degli errori;
- moduli, ingresso e uscita minimi;
- rappresentazione di alberi sintattici e diagnostica strutturata;
- memoria dinamica controllata o regioni, con proprietà e prestiti nella
  misura necessaria al compilatore;
- serializzazione canonica degli stadi osservabili.

Concorrenza generale, rete, interfacce grafiche, orientamento agli oggetti,
metaprogrammazione estesa e portabilità multipiattaforma restano escluse salvo
un impedimento architetturale documentato.

## Quattro compilatori da distinguere

| Denominazione | Funzione | Appartenenza al prodotto |
| --- | --- | --- |
| Compilatore di riferimento | Stabilisce un confronto eseguibile e diagnostico; può dipendere dall'ambiente ospitante | No, salvo decisione normativa successiva |
| Compilatore di fondazione | Primo `talec` eseguito dalla macchina di fondazione e limitato ai profili attuati | Sì, nel perimetro dichiarato |
| Compilatore del Profilo di autocompilazione | Compila tutti i costrutti necessari a esprimere `talec` | Sì, quando ogni capacità supera le condizioni di avanzamento |
| Compilatore TALE autocompilante | È scritto nel Profilo e ricompila sé stesso con risultato conforme e riproducibile | Sì; rappresenta il traguardo terminale |

Il compilatore di riferimento non diventa canone per il solo fatto di produrre
un risultato corretto. Il compilatore di fondazione non è dichiarato
autocompilante finché il proprio sorgente non attraversa la catena ufficiale.

## Successione delle capacità

La dorsale è: espressioni → procedure → stato locale → controllo → dati
strutturati → sequenze e testo → memoria controllata → moduli ed errori →
parte anteriore sostanziale → rappresentazione intermedia (RI) → parte
posteriore sostanziale → compilazione incrociata → autocompilazione.

Il [piano delle capacità](PIANO-DELLE-CAPACITA.md) descrive dipendenze,
dimostratori e prove. La [matrice di conformità](MATRICE-DI-CONFORMITA.md)
separa progetto, norma, attuazione ed evidenza.

## Condizioni di avanzamento

Una capacità è completa soltanto quando soddisfa tutte le condizioni seguenti.

| Condizione | Criterio obbligatorio |
| --- | --- |
| Normativa | Una PNT Accettata la disciplina oppure l'esperimento è marcato esplicitamente come Bozza |
| Semantica | Formazione, tipi, esecuzione, errori e interazioni precedenti sono definiti |
| Rappresentazione | TALE-0 e RI la rappresentano senza scorciatoie private non documentate |
| Attuazione | Attraversa la catena ufficiale, non soltanto uno strumento di riferimento |
| Negativa | Ingressi illeciti producono diagnostiche deterministiche e classificate |
| Riproducibilità | Gli artefatti canonici coincidono byte per byte dove richiesto |
| Regressione | Le capacità già completate continuano a superare le prove |
| Ambiente ospitante | La logica esterna diminuisce o il mancato calo è motivato e misurato |

Un aumento di quantità non supera queste condizioni se non rimuove un limite
di codifica, di risorsa o di interfaccia osservabile.

## Programmi dimostrativi

| Progressione | Capacità rese necessarie |
| ---: | --- |
| 1. Calcolatore aritmetico | scalari, nomi, espressioni, restituzione |
| 2. Analizzatore di sequenze di byte | sequenze, iterazione, accesso sicuro, errori |
| 3. Classificatore di unità lessicali | testo UTF-8, unioni discriminate, posizioni |
| 4. Analizzatore sintattico di espressioni | record, memoria controllata, ricorsione disciplinata |
| 5. Serializzatore TALE-0 | rappresentazioni canoniche, ingresso e uscita |
| 6. Verificatore TALE-0 | tipi, diagnostica strutturata, negativi ostili |
| 7. Generatore RI | blocchi, valori, salti e chiamate indipendenti da AArch64 |
| 8. Generatore AArch64 | selezione delle istruzioni e convenzione binaria |
| 9. Assemblatore TALO | sezioni, simboli, rilocazioni e serializzazione |
| 10. Collegatore Mach-O minimo | moduli, grafo delle dipendenze e disposizione |
| 11. Compilatore del Profilo | composizione di tutte le capacità precedenti |
| 12. Compilatore autoricompilato | compilazione del proprio sorgente e confronto fra generazioni |

Una nuova capacità deve essere richiesta da almeno un dimostratore o da un
impedimento architetturale esplicito.

## Rappresentazione intermedia

Lo stato corrente dispone di forme TALE-0 osservabili per candidati isolati e
della RIM1 proposta dalle PNT-0350…0358 Bozze per procedure, legami locali,
selezione, controllo, iterazione limitata, dati minimi, sequenza/testo compatti
passaggio e inoltro di `SequenzaByte` e una vista byte call-scoped con puntatore,
lunghezza separata, composizione di capacità provata e suo trasporto tramite
un legame immutabile. RIM1 è autonoma, serializzabile e
consumata direttamente dalla parte posteriore, ma non è ancora una RI generale.
La RI generale futura deve essere piccola, tipizzata,
deterministica, serializzabile, verificabile separatamente e indipendente da
AArch64. Il nucleo previsto comprende procedure, parametri, blocchi, valori,
costanti, operazioni, confronti, caricamenti, memorizzazioni, chiamate, salti,
diramazioni e restituzioni.

TALE-0 conserva la forma semantica validata; la RI esplicita il flusso e i
valori necessari alla generazione del codice. L'albero sintattico astratto
conserva invece struttura e posizioni del sorgente. Nessuna delle tre forme
deve fungere contemporaneamente da tutte le altre. Una forma ad assegnazione
singola statica (SSA) completa non è requisito iniziale.

PNT-0350 propone il primo formato osservabile senza modificarne da sola lo
stato normativo. Estensioni e sostituzioni del formato seguono il processo PNT.
La catena è separata in un primo prodotto Seed da 49.792 byte che emette RIM1
e un secondo da 30.495 byte che la valida e produce Mach-O oppure la diagnostica
strutturata `TRD1`. PNT-0357 propone
il contratto file esterno → involucro seedbc v1: l'ambiente ospitante copia
byte e dimensione senza interpretare RIM1, mentre il prodotto conserva la
validazione. Il confronto con il monolite storico da 64.780 byte è
byte-identico.

## Misure reali di progresso

Il quadro periodico deve misurare:

- quota del compilatore espressa in TALE;
- logica e dimensione della base fidata esterna;
- passaggi ufficiali eseguiti dal prodotto;
- formati verificati da strumenti TALE;
- componenti ricompilabili;
- copertura delle diagnostiche negative;
- artefatti riproducibili byte per byte;
- equivalenza osservabile con il compilatore di riferimento;
- eccezioni architetturali residue.

Numero di PNT, file, righe, operandi e casi quasi equivalenti sono dati di
inventario, non misure strategiche principali.

## Riduzione dell'ambiente ospitante

La [base fidata](BASE-FIDATA.md) registra ogni dipendenza esterna. La riduzione
procede sostituendo, nell'ordine: generazione predisposta di artefatti,
validazione di formati, analisi del sorgente, generazione del codice e
collegamento. Gli strumenti Python restano confronti e diagnostica finché una
controparte TALE produce lo stesso esito; non acquistano autorità normativa.

## Autocompilazione parziale, incrociata e completa

| Stato | Criterio |
| --- | --- |
| Autocompilazione parziale | Una parte sostanziale di `talec` è scritta in TALE, ma altri stadi di prodotto restano nella Fondazione o nell'ambiente ospitante |
| Compilazione incrociata | Un compilatore eseguito in un ambiente costruisce `talec` per la piattaforma TALE iniziale senza essere esso stesso il prodotto ricompilato |
| Autocompilazione completa | `talec` scritto nel Profilo compila il proprio sorgente; il risultato ricompila ancora lo stesso sorgente e le generazioni coincidono secondo il contratto approvato |

Non basta che il secondo compilatore sia avviabile. Devono coincidere versione
del sorgente, ingressi, configurazione, piattaforma, formati pre-firma e metodo
di confronto; differenze ammesse devono essere normate e spiegate.

## Rischi architetturali

- una RI troppo vicina ad AArch64 renderebbe costosa ogni evoluzione;
- una TALE-0 sovraccarica confonderebbe struttura, significato e flusso;
- una biblioteca fondamentale prematura amplierebbe il canone senza necessità;
- memoria dinamica senza regioni o proprietà esplicite indebolirebbe la
  sicurezza statica;
- strumenti di riferimento troppo potenti potrebbero nascondere lacune del
  prodotto;
- una migrazione terminologica indiscriminata romperebbe storia e interfacce.

Ogni rischio compare nella matrice o nella base fidata finché non possiede una
mitigazione verificata.
