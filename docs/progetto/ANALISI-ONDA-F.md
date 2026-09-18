# Analisi qualitativa dell'Onda F

Stato riesaminato il 2026-09-01. Questa vista è informativa: numeri e stati
ufficiali restano in [`INDICE.md`](../normativa/INDICE.md).

## Esito

L'ultimo incremento completato è PNT-0315/F3km: `talec.seed` accetta fino a
tre binding e 74 operandi e attraversa la catena fino a Mach-O. La baseline
locale ha verificato 299 canoni, 841 negativi, gli artefatti seedbc e la catena
host. Non sono stati rilevati fallimenti preesistenti.

## Classificazione

| Intervallo | Natura prevalente | Proprietà introdotta |
| --- | --- | --- |
| PNT-0016 | Qualitativa | primo periodo TALE compilabile |
| PNT-0017–0231 circa | Mista | binding, nomi, tre operatori e crescita iniziale delle espressioni |
| Famiglia successiva fino a PNT-0315 | Quantitativa | combinazioni di 1…3 binding e soglie adiacenti fino a 74 operandi |
| PNT-0316/0317 | Consolidamento | 0316 e 0317 Accettate (#346); 0317 testa vigente; 0315 Sostituita |
| PNT-0318 | Qualitativa Accettata | procedure, parametri, chiamata e ritorno tipati |
| PNT-0319 | Qualitativa Accettata | legami locali immutabili, risoluzione ordinata e frame AArch64 |
| PNT-0320 | Qualitativa Accettata | uguaglianza e selezione intera pura senza salti |
| PNT-0321 | Qualitativa Accettata | ambiti fratelli e controllo con valutazione del solo ramo scelto |
| PNT-0322 | Qualitativa Accettata | iterazione finita e riduzione con indice e accumulatore immutabili per passo |
| PNT-0323 | Qualitativa Accettata | coppia letterale indicizzabile con accesso totalizzato e ripiego esplicito |
| PNT-0324 | Qualitativa Accettata | vettore locale immutabile nominabile con descrittore compatto e accesso totale |
| PNT-0325 | Qualitativa Accettata | passaggio del descrittore vettore per valore, controllo di tipo e inoltro tra procedure |
| PNT-0326 | Qualitativa Accettata | quarto membro posseduto nel frame, durata locale e assenza di alias; catena prodotto `T0M1` |
| PNT-0327 | Qualitativa Accettata | prestito immutabile call-scoped, proprietario conservato e nessuna fuga; catena prodotto `T0R1` |
| PNT-0328 | Qualitativa Accettata | due prestiti immutabili simultanei, proprietari distinti e ABI `X0`/`X1`; catena prodotto `T0B1` |
| PNT-0329 | Qualitativa Accettata | due oggetti TALO indipendenti, simbolo esterno e risoluzione `AARCH64_CALL26`; catena prodotto VM |
| PNT-0330 | Qualitativa Accettata | due unità sorgente con esportazione e uso qualificato, compilate separatamente fino al Mach-O |
| PNT-0331 | Qualitativa Accettata | interfaccia ordinata a due simboli, due rilocazioni e destinazioni macchina distinte |
| PNT-0332 | Qualitativa Accettata | interfaccia TALI v1 autonoma, parametrica, prodotta e consumata fra compilazioni |
| PNT-0333 | Qualitativa Accettata | codegen e linker risolti per nome, indipendenti dall'ordine di importi e record TALI |
| PNT-0334 | Qualitativa Accettata | piano iterato per una o due dipendenze, layout TALO derivato e TALI minima |
| PNT-0335 | Qualitativa Accettata | firme TALI unarie/nullarie consumate dal codegen, chiamata senza argomento sintetico |
| PNT-0336 | Qualitativa Accettata | firma TALI binaria omogenea, argomenti ordinati in `X0`/`X1` e chiamata a `_somma` |
| PNT-0337 | Qualitativa Accettata | due librerie con TALI autonome e collegamento deterministico di tre TALO |
| PNT-0338 | Qualitativa Accettata | dipendenza transitiva con libreria non foglia e rilocazioni originate da due oggetti |
| PNT-0339 | Qualitativa Accettata | diamante di quattro moduli con dipendenza condivisa e sette rilocazioni |
| PNT-0340 | Qualitativa Accettata | classificazione dei TALO e collegamento indipendente dall'ordine d'ingresso |
| PNT-0341 | Qualitativa Accettata | pacchetto TALP v1 auto-delimitante validato prima del collegamento |
| PNT-0342 | Qualitativa Accettata | TALP v2 parametrico per profili da due, tre e quattro oggetti |
| PNT-0343 | Qualitativa Accettata | ruoli del diamante derivati da importi e definizioni nelle sezioni TALO |
| PNT-0344 | Qualitativa Accettata | risoluzione univoca e ordinamento topologico deterministico con rifiuto dei cicli |
| PNT-0345 | Qualitativa Accettata | unico piano topologico parametrico e instradamento dei profili N=2…4 |
| PNT-0346 | Qualitativa Accettata | integrazione TALP v2/piano senza classificazione completa pre-ordinamento |
| PNT-0347 | Qualitativa Accettata | layout e rilocazioni `CALL26` derivati dal grafo senza linker di profilo |
| PNT-0348 | Qualitativa Accettata | pianificazione ed emissione generali estese a un quinto fornitore realmente chiamato |
| PNT-0349 | Qualitativa Accettata | TALP v2 auto-delimitante esteso allo stesso grafo di cinque oggetti |
| PNT-0350 | Qualitativa Accettata | RIM1 tipizzata, serializzabile e consumata direttamente; profili, confine e diagnostica estesi da PNT-0351…0358 |
| PNT-0351 | Qualitativa Accettata | sequenza byte/testo UTF-8 compatta attraversata da `T0Q1` a RIM1 profilo 6 e Mach-O |
| PNT-0352 | Qualitativa Accettata | descrittore `SequenzaByte` con lunghezza conservata in esecuzione, passato per valore alla stessa procedura in `T0L1`/RIM1 profilo 7 |
| PNT-0353 | Qualitativa Accettata | descrittore `SequenzaByte` conservato lungo due chiamate tipizzate in `T0N1`/RIM1 profilo 8 |
| PNT-0354 | Qualitativa Accettata | vista byte call-scoped su memoria posseduta, ABI `X0` puntatore/`X1` lunghezza e accesso totalizzato in `T0W1`/RIM1 profilo 9 |
| PNT-0355 | Qualitativa Accettata | somma chiusa di due letterali provata in `1…4`, conservata in `T0W1`/RIM1 e calcolata in `X1` |
| PNT-0356 | Qualitativa Accettata | proprietà `1…4` associata a un legame immutabile, ricostruita dalla definizione RIM1 e caricata dal frame in `X1` |
| PNT-0357 | Qualitativa Accettata | file RIM1 esterno materializzato senza semantica ospitante e validato dalla parte posteriore Seed |
| PNT-0358 | Qualitativa Accettata | diagnostica TRD1 classificata e posizionata per gli ingressi RIM1 illeciti |
| PNT-0412 | Qualitativa proposta | file sorgente esterno con uno dei dieci profili RIM1 esplicitamente selezionato, materializzato senza analisi ospitante, parte anteriore Seed parametrica e catena invocabile con TFD1/TRD1 |
| PNT-0413 | Qualitativa proposta | estensione append-only ai profili 10…14 per aggregati, memoria e prestiti, in due prodotti Seed separati che preservano byte per byte gli artefatti RIM1 Accettati |
| PNT-0414 | Qualitativa proposta | unico ingresso Seed da file sorgente, selezione deterministica della forma minima sufficiente e comando `talec` senza profilo pubblico; nessun nuovo numero RIM1 |
| PNT-0415 | Qualitativa proposta | prima classe composta nel comando pubblico: funzioni, chiamate, legami, calcoli e risultati composti convergono su RIG1 senza un nuovo profilo |
| PNT-0416 | Qualitativa proposta | grammatica funzionale scalare parametrica con T0Z1 interno e RIG1 diretta per tre grafi; controllo con unione tipata nella stessa RIG1; nessun nuovo profilo |

La parte quantitativa non è inutile: ha esercitato il ciclo consolidato, il
limite seedbc e il corpus diagnostico. Dopo la generalizzazione interna del
parser, però, le soglie adiacenti non rappresentano più decisioni linguistiche
distinte. I limiti artificiali correnti sono tre binding e 74 operandi; restano
normativi nel profilo consolidato di PNT-0317.

## Duplicazioni e consolidamento

Le PNT della matrice lunghezza × numero di binding × posizione del nome sono
casi applicativi di invarianti comuni: ambiente ordinato, risoluzione locale,
valutazione sinistra-associativa e intervallo 0…255. Non vanno riscritte
retroattivamente. [PNT-0316](../normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)
è **Accettata** ([#346](https://github.com/gpicchiarelli/TALE/issues/346)) e
fissa la regola di granularità; [PNT-0317](../normativa/proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md)
è **Accettata** e fornisce il contratto parametrico vigente. PNT-0315 è
**Sostituita**; la serie 0016–0314 resta storia. F3kn non è un incremento
previsto.

## Nuova direzione

La [scala di autosufficienza](SCALA-AUTOSUFFICIENZA.md) è la vista operativa
della nuova direzione. Mantiene distinti progresso semantico e maturità dei
confini del compilatore.

La pianificazione usa due assi indipendenti:

| Asse | Tratto corrente | Prossimo avanzamento |
| --- | --- | --- |
| Verticale | da uno a quattro file sorgente esterni → parti anteriori Seed senza profilo pubblico: percorsi RIM1/T0Z1/RIG1 e catena modulare separata TALI/TALO con collegamento per nome → Mach-O; il diamante conserva tre TALI e quattro TALO, una dipendenza condivisa e ordine degli oggetti indipendente, mentre le classi già integrate terminano con 42, con varianti 21/30/43 | integrare il pacchetto TALO PNT-0341, poi ridurre l'involucro ospitante |
| Orizzontale | letterali → nomi → espressioni → procedure → legami locali → selezione → ambiti → controllo → iterazione → vettore nominabile → passaggio per valore → possesso locale → due prestiti call-scoped → libreria non foglia → dipendenza condivisa canonica | catalogo e firma parametrici |

Ogni onda successiva deve dichiarare: quale nuova classe di programmi diventa
esprimibile; quale nuova proprietà del compilatore viene realizzata; quanto
avvicina a `talec` scritto in TALE; tratto verticale; nuovo errore diagnosticato;
evidenza riproducibile. Una soglia numerica merita norma separata soltanto se
attraversa una codifica, rimuove un limite architetturale o dimostra una
proprietà prima non verificata. Il layout posseduto di PNT-0326 verifica durata
locale e assenza di alias nella forma `T0M1` e nel prodotto Seed. Un eventuale
prestito è definito da PNT-0327 con ABI, durata e alias espliciti e attraversa
la forma binaria `T0R1`; PNT-0425 Bozza lo fonde ora in T0Z1/RIG1 senza
trasformare l'indirizzo in un valore della RI. PNT-0328 compone due viste
distinte nella forma `T0B1`, con ordine sinistra-destra e ABI `X0`/`X1`;
PNT-0426 Bozza fonde anche questa capacità nella stessa T0Z1/RIG1 e relega
T0B1 a oracolo storico. PNT-0427 Bozza attraversa il primo confine modulare
nel comando comune: due unità ordinate producono una RIG1 da 131 byte senza
perdere le regressioni a due TALO. PNT-0428 Bozza integra il caso
multi-simbolo mantenendo TALI e due TALO separati; PNT-0429 Bozza aggiunge i
due ordini degli importi e il collegamento per nome PNT-0333; PNT-0430 Bozza
aggiunge i quattro piani a uno/due importi PNT-0334; PNT-0431 Bozza consuma la
firma nullaria PNT-0335 senza argomento sintetico; PNT-0432 Bozza consuma la
firma binaria PNT-0336 conservando ordine e registri `X0`/`X1`; PNT-0433 porta
le tre unità PNT-0337, PNT-0434 aggiunge la libreria non foglia PNT-0338 e
PNT-0435 integra il diamante PNT-0339 con la TALI condivisa fra due rami;
PNT-0436 porta nello stesso collegatore la classificazione completa PNT-0340 e
gli passa deliberatamente i quattro oggetti in ordine non canonico. PNT-0437
integra quindi PNT-0341: Seed produce TALP v1 dai quattro TALO e il collegatore
pubblico riceve soltanto il pacchetto auto-delimitante. PNT-0438 integra poi
PNT-0342: i due moduli minimi, i tre indipendenti e il diamante convergono sullo
stesso produttore/consumatore TALP v2 con pacchetti da 450, 677 e 1.144 byte,
senza aggiungere profili. PNT-0439 integra poi il grafo PNT-0343: il diamante
`N=4` deriva i ruoli da `SIMBOLI`/`STRINGHE` prima della validazione integrale.
PNT-0440 integra PNT-0344 nello stesso confine: importi e definizioni producono
il piano topologico stabile e i cicli sono rifiutati. PNT-0441 integra quindi
PNT-0345: lo stesso algoritmo topologico pianifica i pacchetti `N=2`, `N=3` e
`N=4`, lasciando al conteggio la sola scelta dell'emettitore verificato.
PNT-0442 integra quindi PNT-0346 e PNT-0347: il TALP viene delimitato e
pianificato dal prodotto topologico, poi un solo emettitore deriva layout e
`CALL26`. PNT-0443 rende poi T0Z1 il confine osservabile comune delle parti
anteriori scalare e composta e le porta sullo stesso abbassatore RIG1.
PNT-0444 sostituisce quindi nella classe PNT-0405 i nomi incorporati con
dichiarazioni e riferimenti risolti dal sorgente, conservati in record di
dimensione parametrica. PNT-0445 applica la stessa analisi ai due osservatori
della composizione maggiore PNT-0411 e costruisce le due somme attraverso un
solo nodo T0Z1. PNT-0446 completa quindi i due verificatori e il consumatore:
tutte le funzioni non d'ingresso provengono dal sorgente e solo `principale`
resta fisso. PNT-0447 rende la tabella nominale una struttura interna comune a
PNT-0405, PNT-0406 e PNT-0411 e parametrizza i due produttori locali della
seconda classe. PNT-0448 separa poi le tre testate PNT-0406 dai corpi: il primo
passaggio produce una tabella interna da 24 byte e il secondo resta confinato
agli intervalli raccolti. PNT-0449 generalizza quindi i due corpi osservatore
PNT-0411 ai letterali combinati da `più`, `meno` e `per`, riusando analizzatore sintattico,
costruttore T0Z1 e abbassatore RIG1. PNT-0450 realizza il confine successivo:
ciascun osservatore può nominare un risultato `Intero`, valutarlo una volta e
riusarlo nel corpo attraverso l'ambiente locale comune. PNT-0451 compone due
legami ordinati: il secondo dipende dal primo e il corpo consuma il secondo,
con dominanza e singola valutazione conservate in RIG1. PNT-0452 aggiunge zero
o un parametro `Intero` a ciascun osservatore: firma, ambiente e chiamata
attraversano T0Z1/RIG1 e il valore è caricato una sola volta. PNT-0453 collega
ora il parametro a una prima misura concreta, `4 meno 2`, calcolata nella parte
anteriore Seed e piegata nel letterale T0Z1 canonico. PNT-0454 conserva quindi
`1 più 1` in un locale `Intero` del chiamante: T0Z1 mantiene gli indici
`0/1/2`, mentre RIG1 emette una sola somma SSA usata da entrambi gli
osservatori e resta entro il contratto vigente riusando operando e risultato
come valori attesi. PNT-0455 antepone la base e rende la misura dipendente dal
locale precedente: T0Z1 conserva gli indici `0/1/2/3`, RIG1 usa una sola
costante nei due operandi e resta a quindici componenti. PNT-0456 sposta la base
nel parametro di `coordina`, conserva tre locali e lascia `principale` nullaria
come involucro di chiamata. PNT-0457 risolve poi per ambito coordinatrice,
parametro, misura e risultati, lasciando invariati gli indici e il grafo SSA.
PNT-0458 rende parametrica a zero o una misura locale la sequenza della
coordinatrice: il caso diretto riusa il parametro e assegna ai risultati gli
indici `0/1`, mentre quello con misura conserva gli indici `0/1/2`; il contratto
RIG1 resta derivato a quindici o sedici componenti. PNT-0459 compone inoltre
nell'involucro un vettore compatto e un accesso
totalizzato, così la coordinatrice riceve un valore strutturato già validato
senza nuovi tag o opcode. PNT-0460 inoltra prima quel valore al secondo
osservatore e usa il risultato come ingresso della coordinatrice: T0Z1 conserva
due chiamate annidate e RIG1 due archi ordinati. PNT-0461 risolve nominalmente
anche il primo osservatore e conserva l'indice `0` nei due confini; il valore
passa da 1 a 7 prima della coordinatrice. PNT-0462 assegna quel ruolo a
`preparaFase`, procedura unaria distinta all'indice `5`, e conserva la
coordinatrice a `6`. PNT-0463 cambia il confine della fase in
`Intero → Prodotto[Intero,Intero]`: la coppia attraversa chiamata e firma per
valore, la coordinatrice ne proietta staticamente il secondo membro e l'uscita
nativa resta 42. PNT-0464 proietta entrambi i membri in ordine, invia il primo
al cammino sintattico e il secondo al cammino dei tipi, e riusa il primo come
ripiego senza introdurre un profilo. PNT-0465 conserva invece l'esito scelto
come `RisultatoIntero` attraverso la coordinatrice e lo recupera soltanto
nell'involucro: T0Z1/RIG1/TALO misurano 953/1.136/1.748 byte e l'uscita resta
42. PNT-0466 aggiunge quindi un secondo confine: `principale` passa l'esito al
consumatore ternario storico con un errore neutro e ripiego zero;
T0Z1/RIG1/TALO misurano 976/1.110/1.756 byte e l'uscita resta 42. PNT-0467
calcola il carico del secondo esito mediante `sondaSintassi(1)`, valutata una
volta prima della costruzione `errore`: i tre confini misurano
988/1.119/1.764 byte e l'uscita resta 42. Il prossimo
varco PNT-0468 calcola anche il ripiego finale mediante `sondaTipi(1)`: le due
chiamate scalari restano ordinate, riusano il letterale uno nella RIG1 e
producono T0Z1/RIG1/TALO da 1.000/1.122/1.772 byte, con uscita 42. PNT-0469
fa poi produrre il secondo esito da
`controllaSintassi(0, sondaSintassi(1))`: la chiamata binaria annidata porta i
tre confini a 1.014/1.126/1.772 byte, mentre la compattazione interna recupera
354 byte di margine nell'involucro massimo. PNT-0470 fa derivare anche il
ripiego da `recupera(controllaTipi(0, sondaTipi(1)), 1)`: il recupero diventa
un grafo RIG1 a quattro blocchi e porta i confini a 1.049/1.218/1.844 byte;
il riuso degli slot nominali fuori vita mantiene 199 byte di margine nel caso
massimo. PNT-0471 conserva ora lo stesso esito verificato nel legame locale
`r: RisultatoIntero` prima del recupero: T0Z1 cresce a 1.065 byte, RIG1/TALO
restano 1.218/1.844 byte e il riuso SSA evita una seconda valutazione.
PNT-0472 inoltra lo stesso locale anche come argomento strutturato e lo
recupera senza ricrearlo: la catena misura 1.032/1.198/1.812 byte; la parte
anteriore storica misura 63.688 byte. PNT-0473 interpone una procedura identità
tipata: la catena misura 1.089/1.264/1.943 byte. PNT-0474 conserva quindi due
risultati locali distinti, inoltrando `s` e recuperando `r`: la catena misura
1.138/1.284/1.975 byte, la parte anteriore corrente 65.134 byte e l'involucro
uniforme da 2.048 byte 64.118, con 1.418 byte di margine. PNT-0475 concentra
la politica in `combina`: l'esito della coordinatrice, `s` inoltrato e `r`
raggiungono il consumatore come tre `RisultatoIntero` ordinati. La catena
misura 1.136/1.297/2.023 byte; la parte anteriore corrente misura 65.121 byte,
il vettore positivo 65.397 e i due casi massimi 64.160/64.148 byte. PNT-0476
propaga quindi il comando pubblico alla grammatica PNT-0407 mediante un
candidato Seed da 20.138 byte: T0Z1/RIG1/TALO restano 242/394/730 byte,
l'eseguibile firmato termina con 42 e i prodotti componibile e canonico restano
byte-identici. PNT-0477 estende il comando alla grammatica PNT-0408 con un
candidato da 20.404 byte: T0Z1/RIG1/TALO restano 261/402/746 byte, i due
risultati mantengono ordine e identità, il ripiego passa in `X4` e l'eseguibile
firmato termina con 42. PNT-0478 porta nello stesso comando PNT-0409 con un
candidato da 21.297 byte: T0Z1/RIG1/TALO restano 394/643/1.003 byte, i due
verificatori unari conservano parametri e unioni distinte e il dispatcher da
60.000 byte lascia 5.536 byte di margine. PNT-0479 applica lo stesso schema a
PNT-0410 con un candidato da 21.813 byte: T0Z1/RIG1/TALO restano
436/659/1.035 byte, riferimento e misura restano distinti e il dispatcher
corrente da 62.735 byte lascia 2.801 byte di margine. PNT-0411 è già raggiunta dal comando
attraverso la parte anteriore componibile PNT-0443. Il prossimo varco utile
rende la diagnostica informativa o riduce un riconoscitore chiuso.
PNT-0329 rende osservabile il
primo confine di compilazione separata a livello TALO; PNT-0330 vi aggiunge
identità, esportazione e uso qualificato in due unità sorgente; PNT-0331
verifica due simboli e due rilocazioni distinti; PNT-0332 rende la tabella
d'interfaccia TALI autonoma e parametrica; PNT-0333 verifica due permutazioni
di importi, simboli e rilocazioni con collegamento per nome; PNT-0334 introduce
il piano iterato e il layout derivato per una o due dipendenze, lasciando
aperti firme e cataloghi generali.
PNT-0335 rende effettiva l'arità TALI distinguendo `costante()` dalle due
procedure unarie. PNT-0336 aggiunge `somma(Intero, Intero)` e rende osservabili
ordine e registri dei due argomenti. PNT-0337 separa `incrementa` e `somma` in
due librerie con TALI autonome; lascia aperti grafi generali e tipi eterogenei.
PNT-0338 rende `matematica` dipendente da `algebra`, verificando il salvataggio
di `X30` e le rilocazioni originate da una libreria non foglia.
PNT-0339 aggiunge `calcolo` come secondo ramo dipendente da `algebra` e verifica
che sette rilocazioni convergano sulle definizioni condivise senza duplicarle.
PNT-0340 rimuove il significato posizionale degli ingressi del linker e
normalizza gli oggetti validi prima del collegamento canonico.
PNT-0341 serializza i quattro oggetti in TALP v1, ne valida delimitazione e
consumo completo e passa al linker una collezione estratta da un solo ingresso.
PNT-0342 rende parametrico il conteggio 2–4 in TALP v2 e seleziona tre profili
chiusi, ciascuno verificato separatamente sulla Seed VM.
PNT-0343 deriva invece i quattro ruoli del diamante dalle sezioni
`SIMBOLI`/`STRINGHE` dei TALO e mantiene separata la validazione integrale
dell'oggetto; lascia aperti ordinamento topologico e cicli generali.
PNT-0344 sostituisce il catalogo dei nomi nel pianificatore con risoluzione
univoca, ordinamento topologico e spareggio lessicografico, rifiutando
auto-dipendenze e stalli ciclici; l'emettitore resta quello del diamante chiuso.
PNT-0345 rende parametrico il pianificatore per N=2…4 e usa il piano per
instradare i tre linker già verificati, senza duplicare risoluzione o
ordinamento; resta aperta l'emissione generale di nuovi profili.
PNT-0346 integra il parser TALP v2 col pianificatore: delimita ed estrae gli
oggetti prima di leggerne i simboli, senza riconoscerne il contenuto completo;
PNT-0347 ne sostituisce ora la validazione finale specifica con controlli
strutturali generali su sezioni, simboli e rilocazioni.
PNT-0347 sostituisce quei tre emettitori con un solo stadio che valida sezioni
e rilocazioni, calcola il layout dai consumatori e applica ogni `CALL26` per
nome. PNT-0348 porta lo stesso stadio a cinque oggetti: il nuovo `_identita` è
chiamato dall'ingresso e non può essere ignorato dal piano o dal collegamento;
PNT-0349 porta il medesimo insieme nel confine TALP v2 e verifica la quinta
lunghezza, il consumo esatto e l'equivalenza con l'emissione diretta;
restano aperti la collezione dinamica, più definizioni e sezioni dati.
