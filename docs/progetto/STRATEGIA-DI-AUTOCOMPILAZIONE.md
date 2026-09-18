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

Lo stato corrente dispone di forme TALE-0 osservabili per profili isolati e
della RIM1 canonica delle PNT-0350…0358 Accettate per procedure, legami locali,
selezione, controllo, iterazione limitata, dati minimi, sequenza/testo compatti
passaggio e inoltro di `SequenzaByte` e una vista byte call-scoped con puntatore,
lunghezza separata, composizione di capacità provata e suo trasporto tramite
un legame immutabile. RIM1 è autonoma, serializzabile, verificata come file
esterno e consumata direttamente dalla parte posteriore, ma non è ancora una RI generale.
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

PNT-0350 definisce il primo formato RI osservabile canonico. Estensioni e
sostituzioni del formato seguono il processo PNT.
La catena è separata in un primo prodotto Seed da 50.559 byte che emette RIM1
e un secondo da 30.495 byte che la valida e produce Mach-O oppure la diagnostica
strutturata `TRD1`. PNT-0357 definisce
il contratto file esterno → involucro seedbc v1: l'ambiente ospitante copia
byte e dimensione senza interpretare RIM1, mentre il prodotto conserva la
validazione. Il confronto con il monolite storico da 64.780 byte è
byte-identico.

PNT-0412…0479 **Bozze** applicano lo stesso principio al lato sorgente: la parte
anteriore unificata da 56.478 byte riceve un file `.tale` senza profilo pubblico,
sceglie in Seed la forma minima sufficiente e restituisce RIM1/TFD1; il secondo
prodotto da 31.877 byte restituisce Mach-O/TRD1. Lo strumento di coordinamento
ospitante non contiene lessico, sintassi, tipi, selezione della forma o
generazione. Tutte le quindici classi già attuate, fino a memoria posseduta e
doppio prestito, producono Mach-O con uscita 42; una variante produce 43. I
prodotti RIM1 Accettati `0…9` restano byte-identici. La parte anteriore
componibile PNT-0415/0416/0443…0475 da 65.121 byte porta inoltre fino a nove funzioni con
chiamate, legami, calcoli e risultati composti in T0Z1 fino a 1.138 byte e fino
alla RIG1 da 1.297 byte e al Mach-O con uscita 42; nelle istanze precedenti un
parametro `Intero` alimenta due locali osservatore valutati in ordine, il
secondo dipende dal primo e tutti i valori sono riusabili. La chiamata può
derivare il parametro con una misura aritmetica chiusa, piegata nel letterale
T0Z1 canonico. PNT-0454 conserva invece una somma locale nel chiamante e la
riusa due volte dopo una sola valutazione SSA. PNT-0455 fa dipendere la somma
da una base locale precedente, riusando un'unica definizione della base nei due
operandi e restando a quindici componenti. PNT-0456 trasferisce la base nel
parametro della coordinatrice, conserva una sola definizione della misura e
porta il contratto a sedici componenti. PNT-0457 risolve quindi per ambito i
nomi di coordinatrice, parametro e legami locali senza cambiare il grafo.
PNT-0458 deriva poi la sequenza scalare a zero o una misura: la forma diretta
da 740/887/1.428 byte usa quindici componenti, mentre la forma PNT-0457 mantiene
769/892/1.441 byte e sedici componenti. PNT-0459 compone nell'involucro un
accesso totalizzato a vettore compatto e produce 768/909/1.484 byte senza
sommare le risorse di chiamante e chiamato. PNT-0460 applica prima il secondo
osservatore all'accesso e produce 780/918/1.500 byte con due archi di chiamata
ordinati. PNT-0461 risolve nominalmente anche il primo osservatore, conserva
l'indice `0` nei due confini e trasforma il valore 1 in 7 prima della
coordinatrice. PNT-0462 separa il produttore in `preparaFase`, un'ottava
procedura unaria conservata all'indice `5`, e sposta la coordinatrice a `6`
senza cambiare formati o ABI. PNT-0463 rende il risultato della fase un
`Prodotto[Intero,Intero]`, lo passa per valore alla coordinatrice e ne proietta
staticamente il secondo membro senza nuovi tag od operazioni. PNT-0464 proietta
entrambi i membri in ordine e instrada il primo nel cammino sintattico e il
secondo nel cammino dei tipi, conservando il primo anche come ripiego.
PNT-0465 restituisce invece dalla coordinatrice il `RisultatoIntero` scelto e
ne rinvia il recupero a `principale`, rendendo osservabile il tag diagnostico
oltre il confine di fase senza nuovi tipi o opcode. PNT-0466 passa poi lo
stesso esito al consumatore ternario storico, insieme a `errore(0)` e al
ripiego zero: coordinamento e totalizzazione attraversano così confini distinti
senza una nona procedura.
PNT-0467 sostituisce quindi il carico neutro del secondo esito con una chiamata
unaria valutata una volta prima della costruzione `errore`; la nuova catena
misura 988/1.119/1.764 byte e conserva l'uscita nativa 42 senza nuovi formati.
PNT-0468 sostituisce anche il ripiego finale zero con una seconda chiamata
unaria, ordinata dopo l'errore: riusa il letterale uno nella RIG1 e porta la
catena a 1.000/1.122/1.772 byte, ancora con uscita nativa 42 e formati invariati.
PNT-0469 sostituisce infine la costruzione diretta dell'errore con il
verificatore binario `controllaSintassi`, alimentato dalla chiamata annidata:
la catena misura 1.014/1.126/1.772 byte e l'involucro massimo compattato lascia
354 byte sotto `FILE_CAP`.
PNT-0470 sostituisce il ripiego scalare diretto con il recupero del risultato
prodotto da `controllaTipi`: `salta_somma`, due bracci e unione parametrica
portano la catena a 1.049/1.218/1.844 byte; l'involucro massimo misura 65.337
byte e lascia 199 byte sotto `FILE_CAP`.
PNT-0471 conserva infine quel `RisultatoIntero` nel legame locale stabile `r`
prima di `recupera`: T0Z1 cresce a 1.065 byte, RIG1/TALO restano
1.218/1.844 byte, la singola definizione SSA viene riusata e l'involucro
massimo misura 65.530 byte, sei byte sotto `FILE_CAP`.
PNT-0472 inoltra lo stesso `r` anche come secondo argomento di `combina` e lo
ispeziona con `recupera(r, 1)`: la catena misura 1.032/1.198/1.812 byte e una
sola definizione SSA alimenta entrambi gli usi. La compattazione equivalente
degli immediati e dei blocchi letterali porta l'involucro massimo a 65.120
byte, con 416 byte sotto `FILE_CAP`, senza cambiare SeedBC o i prodotti non
dipendenti.
PNT-0473 interpone `inoltraDiagnostica`, una procedura identità tipata
`RisultatoIntero → RisultatoIntero`, fra il locale e il secondo argomento: la
catena misura 1.089/1.264/1.943 byte e conserva una sola produzione SSA del
risultato verificato.
PNT-0474 conserva due risultati locali distinti: `s`, prodotto dalla verifica
sintattica, attraversa l'identità, mentre `r`, prodotto dalla verifica dei
tipi, controlla il recupero. La catena misura 1.138/1.284/1.975 byte e conserva
due produzioni SSA separate. La parte anteriore componibile misura 65.134 byte;
la codifica reversibile adattiva dei lessemi e la ricostruzione delle code
uniformi portano l'involucro limite da 2.048 byte a 64.118 byte, con 1.418 byte
sotto `FILE_CAP`, senza cambiare il formato SeedBC.
PNT-0475 lascia strutturato anche `r` fino alla politica finale: `combina`
riceve tre `RisultatoIntero` ordinati e li scrutina in sette blocchi RIG1. La
catena misura 1.136/1.297/2.023 byte; il vettore positivo misura 65.397 byte,
139 byte sotto `FILE_CAP`, mentre gli ingressi massimi lasciano almeno 1.376
byte.
PNT-0476 applica il medesimo confine pubblico alla grammatica PNT-0407 mediante
un candidato Seed esterno da 20.138 byte. Produce la T0Z1 canonica da 242 byte;
il trasformatore comune emette RIG1/TALO da 394/730 byte e il Mach-O firmato
termina con 42. Il prodotto componibile da 65.121 byte e il trasformatore
canonico da 17.306 byte restano byte-identici; il coordinatore ospitante non
analizza lessico, tipi o semantica.
PNT-0477 applica il medesimo confine alla grammatica PNT-0408: il candidato
esterno da 20.404 byte produce la T0Z1 canonica da 261 byte e l'involucro comune
da 57.221 byte emette RIG1/TALO da 402/746 byte. I due risultati attraversano
`X0`…`X3`, il ripiego scalare resta in `X4`, il Mach-O firmato termina con 42 e
i prodotti componibile/canonico restano byte-identici a 65.121/17.306 byte.
PNT-0478 estende il confine alla grammatica PNT-0409: il candidato da 21.297
byte produce la T0Z1 canonica da 394 byte e l'involucro comune da 60.000 byte
emette RIG1/TALO da 643/1.003 byte. Due verificatori unari conservano parametri,
unioni e destinazioni distinte prima della politica con ripiego in `X4`; il
Mach-O firmato termina con 42 e il dispatcher lascia 5.536 byte sotto
`FILE_CAP` invariato.
PNT-0479 estende il confine alla grammatica PNT-0410: il candidato da 21.813
byte produce la T0Z1 canonica da 436 byte e l'involucro comune corrente da
62.735 byte emette RIG1/TALO da 659/1.035 byte. I due verificatori binari
conservano ordine atteso/osservato, confronto `%1`/`%0`, contenuto d'errore
`%1` e destinazioni distinte; il Mach-O firmato termina con 42 e il dispatcher
lascia 2.801 byte sotto `FILE_CAP` invariato.
Nella classe PNT-0405 la stessa parte anteriore legge anche nomi effettivi,
produce T0Z1/RIG1 da 163/328 byte e raggiunge le uscite
33/40. La parte scalare
PNT-0416…0426 produce anch'essa T0Z1 con un artefatto da 49.191 byte; il
trasformatore comune da al massimo 59.406 byte porta ventuno
grafi distinti in RIG1,
inclusi un grafo da 144 byte con due legami dipendenti e uno da 230 byte con
iterazione a quattro blocchi; il sesto visita una coppia con indice dinamico e
produce RIG1 da 234 byte, il settimo dichiara un vettore binario nominato e
produce RIG1 da 80 byte, mentre tre grafi conservano un descrittore
compatto da uno, due o tre elementi nel ciclo e producono RIG1 da 201 byte.
La catena modulare separata arriva inoltre a quattro unità: tre TALI e quattro
TALO autonomi PNT-0337/PNT-0338/PNT-0339 attraversano lo stesso comando
pubblico e restano conservabili byte per byte prima del collegamento. Nel caso
transitivo la libreria intermedia consuma realmente la prima TALI; nel diamante
due compilatori distinti consumano gli stessi byte della dipendenza condivisa
e conservano complessivamente cinque rilocazioni esterne nei propri oggetti.
L'undicesimo passa il descrittore compatto per valore in `X0` a una procedura
che lo accede e produce T0Z1/RIG1/TALO da 127/135/411 byte. I due successivi
costruiscono una cella posseduta di quattro membri nel frame e producono
T0Z1/RIG1 da 83/81 e 77/85 byte per accesso e lunghezza. I tre successivi
prestano la cella a una procedura e producono T0Z1/RIG1/TALO da
127/135/419, 121/134/387 e 148/146/434 byte. Gli ultimi due correlano due
proprietari distinti e producono 215/185/529 e 213/183/527 byte, con gli
indirizzi materializzati soltanto in `X0`/`X1`. La compattazione interna
mantiene l'involucro al limite di 485 byte a 49.805 byte. PNT-0416
aggiunge una RIG1 da 325 byte con unione composta e uscite 42/30. Le
due unità PNT-0330 restano convalidate dalla parte anteriore PNT-0427 da 3.069
byte; PNT-0438 ne sostituisce però il percorso pubblico appiattito: due TALO
separati vengono raccolti in TALP v2 `N=2` da 450 byte e raggiungono lo stesso
Mach-O con uscita 42. Il prodotto RIG1 PNT-0427 resta una regressione candidata.
Le due
unità multi-simbolo PNT-0331/0332 attraversano inoltre i quattro stadi separati
PNT-0428: TALI da 87 byte, TALO da 216 e 320 byte e collegatore verso Mach-O.
Il comando può conservare i tre prodotti intermedi byte-identici.
PNT-0429 conserva due TALO principali distinti da 320 byte per gli ordini
degli importi `[incrementa,raddoppia]` e `[raddoppia,incrementa]`; il
collegatore PNT-0333 risolve entrambi per nome nello stesso Mach-O. Il comando
non sostituisce i prodotti con RIG1 e non introduce un profilo. PNT-0430
estende gli stessi stadi ai quattro piani PNT-0334: un solo importo produce un
TALO da 260 o 261 byte, due importi uno da 320 byte, e lo stadio del principale
accetta anche la TALI minima. PNT-0431 aggiunge una TALI da 108 byte con firme
`[1,1,0]` e una chiamata `costante()` senza argomento sintetico; i TALO da
258/259 byte restano separati e osservabili. PNT-0432 aggiunge la firma
`somma(Intero, Intero)`: TALI 126, TALO 297/264 e argomenti ordinati in
`X0`/`X1` restano osservabili. PNT-0433 aggiunge la seconda libreria: due TALI
da 62/60 byte e tre TALO da 173/168/316 byte restano autonomi e vengono
collegati per nome. PNT-0434 usa gli stessi cinque confini per la catena
transitiva: TALI 62/63 e TALO 173/303/259, con il principale dipendente dalla
sola interfaccia intermedia. PNT-0435 aggiunge il diamante senza nuovi formati:
TALI 62/63/60 e TALO 173/303/327/317 restano distinti; `matematica` e `calcolo`
consumano la medesima TALI di `algebra`, mentre il principale consuma solo le
due interfacce derivate. PNT-0436 integra quindi l'ordine indipendente PNT-0340:
il coordinatore passa i quattro TALO in ordine non canonico e il linker Seed li
classifica integralmente, normalizza e collega nello stesso Mach-O. Le classi
restano delimitate. PNT-0437 integra PNT-0341 in due stadi ulteriori: il primo
produce il TALP v1 canonico da 1.144 byte, il secondo riceve il solo pacchetto,
ne valida delimitazione, lunghezze, consumo e payload e produce lo stesso
Mach-O. I quattro TALO e le tre TALI restano conservabili; il coordinatore
ospite trasferisce il pacchetto senza costruirlo o interpretarlo. Il percorso
resta candidato finché le PNT non completano il processo.
PNT-0438 sostituisce nel comando comune TALP v1 con l'esatta forma parametrica
PNT-0342: i casi normati a due, tre e quattro oggetti producono pacchetti da
450, 677 e 1.144 byte e attraversano lo stesso consumatore Seed. TALI e TALO
restano autonomi; le famiglie non coperte da PNT-0342 conservano i collegatori
precedenti. PNT-0439 integra PNT-0343 nel diamante: il consumatore deriva i
ruoli da `SIMBOLI`/`STRINGHE` prima dell'autenticazione completa. PNT-0440
integra PNT-0344: lo stesso confine costruisce il piano topologico stabile e
rifiuta i cicli. PNT-0441 integra PNT-0345 nello stesso percorso per `N=2…4`:
un solo algoritmo costruisce il piano. PNT-0442 integra poi PNT-0346 e PNT-0347:
il prodotto topologico delimita ed estrae i TALO prima dell'autenticazione e un
solo emettitore generale deriva layout e `CALL26`. PNT-0443 rende quindi T0Z1
il confine comune delle parti anteriori scalare e composta. PNT-0444
sostituisce nel primo riconoscitore composto i simboli incorporati con
dichiarazioni, riferimenti e dimensioni derivati dal sorgente. PNT-0445 estende
la stessa analisi ai due osservatori PNT-0411 e condivide il costruttore delle
somme. PNT-0446 completa poi i due verificatori e il consumatore: tutti i cinque
simboli non d'ingresso attraversano T0Z1 e RIG1, mentre `principale` resta il
solo ruolo fisso. PNT-0447 estrae la tabella nominale riusabile, la applica a
PNT-0405/PNT-0406/PNT-0411 e rende parametrici i due produttori locali della
classe intermedia. PNT-0448 raccoglie quindi le tre testate PNT-0406 e i loro
intervalli in 24 byte prima di leggere un corpo, rendendo indipendente la
precedenza dei diagnostici nominali. PNT-0449 sostituisce poi i due corpi di
somma rigidi PNT-0411 con espressioni aritmetiche pure costruite dall'analizzatore sintattico
T0Z1 e abbassate dal traduttore RIG1 comuni. PNT-0450 applica quindi un ambiente
locale concreto agli osservatori: ogni inizializzatore è valutato una volta e
il corpo può riusarne il valore virtuale. PNT-0451 aggiunge la prima catena di
due legami dipendenti, con ambienti incrementali e dominanza esplicita fino al
grafo RIG1. PNT-0452 aggiunge un parametro `Intero` distinto dai locali: firma
e chiamata attraversano i confini comuni, il parametro è caricato una volta e
il chiamante riusa un letterale SSA equivalente quando disponibile. PNT-0453
calcola una misura statica chiusa nella parte anteriore Seed e la normalizza nel
letterale T0Z1 equivalente. PNT-0454 conserva nel confine una misura locale
prodotta dalla somma del chiamante, ne rende esplicita la dominanza e la
calcola una volta nel grafo RIG1 senza alzare il limite di risorse. PNT-0455
antepone una base locale, conserva la dipendenza in T0Z1 e riusa nel grafo
aciclico diretto le sole definizioni dominatrici di base e misura. PNT-0456
rende la misura dipendente dal parametro della coordinatrice e conserva
attraverso i confini la chiamata unaria d'ingresso. PNT-0457 ne risolve i nomi
strutturali mantenendo indici e valori SSA. PNT-0458 deriva quindi la presenza
di zero o una misura locale e il relativo contratto di quindici o sedici
componenti. PNT-0459 ricava poi l'argomento da vettore compatto e accesso
totalizzato già normati. PNT-0460 ne fa produrre il valore dal secondo
osservatore e lo inoltra alla coordinatrice. Il prossimo confine utile rende la
fase semanticamente distinta, senza aprire un altro profilo o conteggio.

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
