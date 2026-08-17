<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Scala di autosufficienza e stadi del compilatore

Questa pagina orienta la pianificazione tecnica. È informativa: non modifica
la sintassi, la semantica o lo stato di alcuna PNT. Gli stati normativi restano
quelli dell'[indice ufficiale](../normativa/INDICE.md); le capacità candidate
attuate sotto PNT in Bozza non estendono il canone Accettato.

La definizione del traguardo, le condizioni obbligatorie e i programmi
dimostrativi sono nella
[strategia di autocompilazione](STRATEGIA-DI-AUTOCOMPILAZIONE.md); questa pagina
resta la vista compatta dello stato osservato.

## Criterio di avanzamento

Il prossimo incremento non è il più piccolo scarto numerico dimostrabile, ma la
più piccola estensione semantica che renda esprimibile una nuova classe di
programmi e avanzi la costruzione del compilatore.

Prima di aprire una nuova fase non banale, la sua scheda deve rispondere:

1. Quale nuova classe di programmi diventa esprimibile?
2. Quale nuova proprietà del compilatore viene realizzata?
3. Quanto avvicina alla possibilità di scrivere `talec` in TALE?

Se la terza risposta è trascurabile, la fase non è normalmente prioritaria.
Un limite interno più ampio appartiene a implementazione e prove, salvo che
attraversi una codifica, un contratto di risorse o un confine osservabile.

## Dorsale semantica

La scala non promette sintassi futura e non sostituisce il processo PNT.
Ordina le capacità necessarie al TALE nucleare e all'autocompilazione.

| Gradino | Stato osservato | Criterio per superarlo |
| --- | --- | --- |
| Espressioni | Attuato nel profilo Accettato F2–F3km | Espressioni tipate compilate fino a Mach-O |
| Nucleo e dialetti | Architettura PNT-0359 e calcolo PNT-0361 proposti; dialetti distinti dai profili di garanzia | Attraversare il processo e ampliare il calcolo senza confonderlo con Seed o RI |
| Procedure | Candidato attuato, PNT-0318 Bozza | Parametri, chiamate e ritorni sottoposti al processo |
| Variabili locali | Candidato attuato, PNT-0319 Bozza | Legami locali tipati e frame verificabile |
| Ambiti | Candidato attuato, PNT-0321 Bozza | Ambiti lessicali di ramo sottoposti al processo |
| Condizioni | Selezione pura PNT-0320 e controllo PNT-0321 candidati attuati | Valutazione del solo ramo scelto e flusso verificabile sottoposti al processo |
| Ricorsione funzionale | PNT-0360…0375 candidate: `funzione`, TALE-0 centrale e RI a blocchi; Seed migra coppia diretta T0D1 e prodotto nominato T0A1, produce direttamente in T0Z1 il prodotto riusato, valida, diagnostica e abbassa `RIG1`, trasporta risultati fra blocchi, dispone prodotto e somma binari locali, collega il TALO ed esegue Fibonacci 55, fattoriale 120 e i dimostratori 42 nel Mach-O nativo | Prossimo nodo semantico: inizializzatore composto calcolato o ampliamento della produzione centrale diretta; provenienza resta un rafforzamento separato |
| Cicli | Candidato attuato, PNT-0322 Bozza | Iterazione limitata e riduzione immutabile sottoposte al processo |
| Strutture dati | Vettori candidati da 1…3 membri per valore e da quattro membri posseduto nel prodotto, PNT-0324…0326 Bozze | Sottoporre i profili al processo e definire composizione senza alias impliciti |
| Sequenze e testo | Valore immutabile di 1…3 byte, vista call-scoped su 1…4 byte e file RIM1 esterno verso la parte posteriore, PNT-0351…0358 Bozze | Collegare capacità dinamica all'ingresso del linguaggio |
| Riferimenti e memoria | Possesso PNT-0326, prestiti PNT-0327/0328 e vista puntatore-lunghezza PNT-0354 nel prodotto Seed, tutte Bozze | Estendere la composizione senza alias impliciti né fuga |
| Moduli | Profilo candidato PNT-0339: due librerie possono condividere una dipendenza tramite TALI | Tipi eterogenei e nomi disponibili generali rispetto a TALI |
| Compilazione separata | TALP v2 con 2–5 TALO → piano → layout e `CALL26` generali → Mach-O, PNT-0329…0349 Bozze | Collezione dinamica o più definizioni/sezioni dati |
| Rappresentazione intermedia | RIM1 candidata per dieci profili, passata come file esterno fra due stadi Seed da 49.792 e 30.495 byte con diagnostica TRD1, PNT-0350…0358 Bozze | Ampliare capacità e tassonomia degli errori senza fondere gli stadi |
| Libreria fondamentale | Non attuato | Primitive necessarie a software ordinario e al compilatore |
| `talec` scritto in TALE | Non attuato | Il compilatore è esprimibile e costruibile con la catena TALE |
| Autocompilazione riproducibile | Non attuato | Generazioni successive di `talec` coincidono secondo il contratto adottato |

## Stadi del compilatore

Ogni confine deve tendere ad avere ingresso e uscita osservabili,
deterministici e verificabili. «Parziale» indica che la funzione esiste ma il
confine è ancora incorporato in uno stadio più grande o non possiede una forma
serializzata autonoma.

| Stadio | Stato osservato | Prossimo rafforzamento |
| --- | --- | --- |
| Testo sorgente | Osservabile | Conservare lessico e diagnostiche deterministici |
| Analisi lessicale | Parziale, incorporata nel frontend | Esporre token e posizioni con un contratto verificabile |
| Analisi sintattica | Parziale, incorporata nel frontend | Separare il riconoscimento dalla semantica |
| Albero sintattico | Non autonomo | Definire una forma osservabile senza confonderla con TALE-0 |
| Risoluzione dei nomi | Osservabile fino al candidato `T0B1`, inclusi locali posseduti e due prestiti espliciti | Estendere la gerarchia oltre blocchi e cicli terminali |
| Controllo dei tipi | Parziale nei profili correnti | Produrre esito tipato indipendente dall'abbassamento |
| TALE-0 | Varianti storiche fino a `T0W1`; trentadue `T0Z1` PNT-0365/0367/0372…0375 prodotte in Seed, inclusi fattoriale ricorsivo, prodotti migrati e primo percorso diretto dal sorgente | Ampliare gradualmente la produzione diretta e relegare le forme storiche a oracoli del bootstrap |
| Rappresentazione intermedia | RIM1 nel prodotto per profili 0…9; Seed produce, valida, diagnostica e abbassa `RIG1` PNT-0366…0375 da T0Z1 o da RI osservabile fino a TALO e Mach-O tramite stadi separati, inclusi `moltiplica`, parametro di blocco, prodotto e somma binari locali; il prodotto riusato mantiene una sola costruzione e due proiezioni | Aggiungere inizializzatori composti calcolati senza sostituire implicitamente RIM1 |
| Selezione delle istruzioni | Osservabile e byte-identica dall'ingresso RIG1 nel prodotto Seed e nell'oracolo | Ampliarla soltanto su richiesta semantica |
| AArch64 | Osservabile nel profilo | Estendere catalogo e validazione con le capacità semantiche |
| TALO | Osservabile e validato | Supportare le nuove forme senza perdere determinismo |
| Collegamento | Osservabile nel profilo minimo | Evolvere verso più unità e simboli |
| Mach-O | Osservabile ed eseguibile | Conservare riproducibilità pre-firma ed esecuzione verificata |

## Prossimo varco

Il varco di **calcolo funzionale ricorsivo disciplinato** è ora dimostrato
nell'oracolo candidato PNT-0360. Compone controllo condizionale non stretto,
sottrazione controllata e ricorsione mutua su un argomento intero staticamente
decrescente. `fibonacci(10) = 55` attraversa TALE-0 testuale, AArch64, TALO,
Mach-O ed esecuzione nativa senza precalcolo ospitante. La selezione pura a
valutazione completa di PNT-0320 resta inadatta al caso base perché valuta
entrambi i rami.

Il confine è ora nel prodotto fino al Mach-O: PNT-0365 propone `T0Z1` e il
trasformatore scritto in Seed produce forme centrali per sette procedure, le
sette varianti `funzione`, quattro alternative storiche, un'alternativa
funzionale su parametro, una sottrazione letterale, tre forme di ricorsione
diretta disciplinata, una riduzione ramificata, un corpo con due destinazioni,
una coppia e una componente di tre funzioni mutuamente ricorsive, incluse catene di somme e il fattoriale moltiplicativo,
senza sorgente incorporato.
La macchina Seed produce il canone funzionale da 108 byte in modo byte-identico;
PNT-0366/0368 lo abbassano nella `RIG1` da 527 byte, la validano e generano lo stesso TALO
AArch64 da 871 byte dell'oracolo. Il collegatore Seed separato produce il Mach-O
pre-firma da 20.480 byte e l'esecuzione termina con 55. PNT-0367 aggiunge la
RIG1 del fattoriale da 253 byte e il TALO da 495 byte con `MUL`; il Mach-O
termina con 120. PNT-0368 rende canonica l'unione esplicita: il dimostratore
da 245 byte produce un TALO da 478 byte e termina con 42. PNT-0369 aggiunge un
prodotto binario locale direttamente alla RI: il vettore da 95 byte produce un
TALO da 316 byte e termina con 42 sulla macchina Seed. PNT-0370 aggiunge la
somma binaria e l'analisi totale: entrambe le varianti attraversano la RIG1 da
305 byte, il TALO da 572 byte e terminano complessivamente con 42. Le diagnostiche `TRG1`
distinguono forma, semantica e risorse RIG1 dal TALO
illecito. PNT-0371 porta `elemento(coppia(20, 42), 1, 0)` nel confine TALE-0
centrale e lo specializza nella RIG1 da 80 byte e nel TALO da 292 byte; la
parte posteriore Seed produce il Mach-O con uscita 42. PNT-0372 chiude il tratto
anteriore: la macchina Seed produce T0D1 da 119 byte, T0Z1 da 76 byte e la
stessa RIG1, conservando la categoria di procedura. PNT-0373 risolve poi un
vettore binario locale T0A1 da 159 byte, elimina il legame immutabile monouso
e lo normalizza nella stessa T0Z1/RIG1 fino al Mach-O con uscita 42. PNT-0374
conserva un legame composto T0Z1 quando entrambe le componenti sono proiettate:
T0A1 da 196 byte diventa T0Z1 da 130 byte e RIG1 da 95 byte con una costruzione
e due proiezioni, fino al Mach-O con uscita 42. PNT-0375 produce direttamente
la stessa T0Z1 dal sorgente e riduce il seedbc transitorio da 61.892 a 32.825
byte, lasciando T0A1 al solo percorso di confronto. Il prossimo ampliamento utile
introduce un inizializzatore composto calcolato o un'altra forma centrale diretta, senza far
crescere Seed come linguaggio né reinterpretare RIM1.

| Quesito | Risposta del varco selezionato |
| --- | --- |
| Nuova classe di programmi | Selezioni il cui risultato continua a vivere oltre la convergenza dei rami |
| Nuova proprietà del compilatore | Parametri di blocco e argomenti sugli archi attraversano RIG1 e diventano copie verificate nel backend |
| Avanzamento verso `talec` in TALE | Parser e verificatori possono condividere una continuazione dopo decisioni semantiche senza duplicarla nei rami |

Il varco di **prodotto binario nella RI generale** è attuato come candidato
PNT-0369. La coppia di interi è immutabile, locale al blocco e priva di identità:
costruzione e proiezioni statiche sono tipizzate e serializzate in RIG1, mentre
il backend usa due celle interne soltanto nelle procedure interessate. TALE-0,
firme e ABI restano invariati.

| Quesito | Risposta del varco del prodotto |
| --- | --- |
| Nuova classe di programmi | Trasformazioni RI che conservano e separano due risultati correlati |
| Nuova proprietà del compilatore | Valore composto non scalare validato, serializzato e disposto nel frame |
| Avanzamento verso `talec` in TALE | Parser e verificatori possono rappresentare risultati strutturati prima delle varianti d'errore |

Il varco di **somma binaria nella RI generale** è attuato come candidato
PNT-0370. Le iniezioni sinistra e destra conservano un contenuto intero; il
terminale di analisi deve nominare due blocchi distinti e trasferisce il
contenuto al parametro del solo ramo scelto.

| Quesito | Risposta del varco della somma |
| --- | --- |
| Nuova classe di programmi | Trasformazioni RI con due esiti distinti e contenuto tipato |
| Nuova proprietà del compilatore | Analisi esaustiva verificata e selezione del ramo dal discriminante |
| Avanzamento verso `talec` in TALE | Risultati di parser e verificatori possono distinguere successo ed errore senza sentinelle |

Il varco di **prodotto nei confini centrali** è attuato come candidato
PNT-0371. Riusa la coppia letterale di PNT-0323, conserva prodotto e accesso
totalizzato nella TALE-0 semantica e abbassa soltanto indici statici zero/uno
nelle operazioni RIG1 già validate.

| Quesito | Risposta del varco della parte anteriore |
| --- | --- |
| Nuova classe di programmi | Funzioni pure che costruiscono una coppia letterale e ne selezionano una componente statica |
| Nuova proprietà del compilatore | Tipo e struttura composti attraversano sorgente, TALE-0 e RI senza una seconda grafia |
| Avanzamento verso `talec` in TALE | Alberi e risultati strutturati iniziano a condividere la dorsale semantica centrale |

Il varco di **migrazione composta nella catena Seed** è attuato come candidato
PNT-0372. Il prodotto non è incorporato nella RI: nasce dal sorgente, attraversa
la forma storica T0D1, viene conservato nella T0Z1 tipata e soltanto allora è
specializzato nella proiezione RIG1.

| Quesito | Risposta del varco Seed |
| --- | --- |
| Nuova classe di programmi | Procedure pure con coppia letterale e accesso statico compilate interamente dalla catena Seed |
| Nuova proprietà del compilatore | Migrazione semantica composta e categoria di procedura restano osservabili e verificabili |
| Avanzamento verso `talec` in TALE | La prima struttura dati centrale non dipende più da un abbassamento ospitante |

Il varco di **prodotto nominato nei confini centrali** è attuato come candidato
PNT-0373. Il vettore binario letterale di PNT-0324 acquisisce un nome locale;
la migrazione Seed ne verifica l'unico uso, risolve il riferimento e normalizza
il programma nelle forme prodotto già esistenti senza introdurre memoria.

| Quesito | Risposta del varco nominato |
| --- | --- |
| Nuova classe di programmi | Procedure che nominano un prodotto immutabile prima di proiettarne una componente |
| Nuova proprietà del compilatore | Un legame composto attraversa risoluzione e confine storico ed è eliminato con equivalenza verificata |
| Avanzamento verso `talec` in TALE | Tabelle e risultati strutturati possono iniziare a essere nominati localmente senza alias o allocazione |

Il varco di **riuso del prodotto locale** è attuato come candidato PNT-0374.
La TALE-0 conserva il legame risolto e il riferimento composto; la RIG1 emette
una sola costruzione e usa lo stesso valore virtuale per entrambe le proiezioni.

| Quesito | Risposta del varco di riuso |
| --- | --- |
| Nuova classe di programmi | Procedure che usano entrambe le componenti di un prodotto immutabile |
| Nuova proprietà del compilatore | Condivisione composta osservabile dal legame T0Z1 fino al valore virtuale RIG1 |
| Avanzamento verso `talec` in TALE | Tabelle e risultati strutturati alimentano più trasformazioni senza duplicare la costruzione |

Il varco di **produzione centrale diretta** è attuato come candidato PNT-0375:
scanner e parser Seed costruiscono T0Z1 senza materializzare T0A1; la migrazione
storica resta un oracolo byte-identico.

| Quesito | Risposta del varco diretto |
| --- | --- |
| Nuova classe di programmi | Nessuna; il profilo PNT-0374 conserva la stessa semantica |
| Nuova proprietà del compilatore | Produzione sorgente → TALE-0 centrale senza documento storico intermedio |
| Avanzamento verso `talec` in TALE | Primo tratto della parte anteriore allineato all'architettura finale, con metà circa dell'artefatto transitorio |

La sezione seguente conserva la cronologia dei varchi candidati già attuati.

Il varco di **ambiti lessicali e controllo condizionale** è ora attuato come
candidato isolato PNT-0321: una condizione valuta soltanto il ramo scelto e ogni
ramo delimita la visibilità dei propri legami. Il blocco è insieme unità di
ambito e unità di flusso.

| Quesito | Risposta del prossimo varco |
| --- | --- |
| Nuova classe di programmi | Programmi che prendono decisioni, evitano computazioni non selezionate e mantengono nomi locali ai rami |
| Nuova proprietà del compilatore | Blocchi, archi di controllo, unioni, risoluzione lessicale e verifica dei tipi per ramo diventano rappresentabili e verificabili |
| Avanzamento verso `talec` in TALE | Lexer, parser, diagnostiche e trasformazioni del compilatore possono esprimere decisioni reali e stato temporaneo circoscritto |

La selezione pura di PNT-0320 resta distinta e non viene reinterpretata
retroattivamente.

Il varco di **iterazione limitata con riduzione immutabile** è ora attuato come
candidato isolato PNT-0322. Rende esprimibili visite e riduzioni finite,
rappresenta intestazioni e archi all'indietro e conserva terminazione
strutturale, senza introdurre mutazione generale.

Il varco di **struttura dati minima indicizzabile** è ora attuato come candidato
isolato PNT-0323: una coppia letterale, lunghezza normalizzata e accesso totale
con ripiego attraversano `T0D1`, AArch64, TALO e Mach-O.

Il varco di **vettore immutabile nominabile** è attuato come candidato isolato
PNT-0324: da uno a tre membri `u16`, lunghezza e accesso totale attraversano
`T0A1`, un descrittore `u64` nel frame, AArch64, TALO e Mach-O.

Il varco di **passaggio esplicito del vettore per valore** è attuato come
candidato isolato PNT-0325: il descrittore compatto attraversa `T0P1`, entra in
`X0`, può essere inoltrato e resta distinto dagli argomenti `Intero`.

Il varco di **memoria posseduta nel frame** è attuato come candidato isolato
PNT-0326: un quarto membro oltrepassa il descrittore compatto; la parola
posseduta attraversa `T0M1`, frontend, backend e VM Seed, con durata locale e
nessun alias. Il ritorno di aggregati resta fuori perimetro.

Il varco di **prestito immutabile limitato alla chiamata** è proposto da
PNT-0327 e attuato nel prodotto Seed: `presta(dati)` attraversa `T0R1`, conserva
il proprietario, passa in `X0` una vista di sola lettura e ne termina la durata
al ritorno. Frontend, backend, VM e Mach-O verificano la catena completa.

Il varco di **due prestiti immutabili simultanei** è proposto da PNT-0328 e
attuato nel prodotto Seed: due proprietari distinti attraversano `T0B1`, gli
indirizzi sono valutati da sinistra a destra e passano separatamente in `X0` e
`X1`; alias duplicati, omissioni di `presta` e vettori compatti sono rifiutati.

Il varco di **vista byte immutabile con lunghezza esplicita** è proposto da
PNT-0354 e attuato nel prodotto Seed: un vettore locale di quattro byte resta
posseduto dal chiamante, mentre `presta(dati)` e una lunghezza letterale `1…4`
attraversano `T0W1` e RIM1 profilo 9 in `X0`/`X1`. L'operazione 32 totalizza
l'accesso rispetto al limite dinamico e il prestito termina al ritorno.

Il varco di **lunghezza byte composta verificata** è proposto da PNT-0355 e
attuato nello stesso `T0W1`/RIM1 profilo 9: `1 più 0` e `1 più 1` restano
operazioni osservabili, mentre frontend e validatore RIM1 provano staticamente
che il risultato appartenga a `1…4`. Il valore calcolato raggiunge `X1` senza
saturazione o normalizzazione nascosta.

Il varco di **legame immutabile di lunghezza verificato** è proposto da
PNT-0356 e attuato nello stesso profilo: `limite = 1 più 1` produce una
definizione `15`, il punto d'uso resta una lettura locale `16` e il validatore
RIM1 ricostruisce la prova dalla definizione. La parte posteriore carica realmente la
cella del frame in `X1`. Il prodotto è inoltre separato al confine RIM1: il
primo stadio da 49.792 byte emette 421 byte osservabili. PNT-0357 propone
l'involucro seedbc che riceve quegli stessi byte come file esterno; il secondo
stadio da 30.495 byte li valida nel prodotto e produce Mach-O byte-identico al
monolite storico da 64.780 byte. L'ambiente ospitante materializza soltanto i
byte e non interpreta RIM1.

Il varco di **collegamento separato minimo** è proposto da PNT-0329 e attuato
al confine oggetto: libreria e principale sono TALO v1 distinti, il riferimento
`_incrementa` resta esterno fino al linker e una `AARCH64_CALL26` viene risolta
deterministicamente. La sintassi sorgente resta deliberatamente fuori dal
perimetro della sola PNT-0329 ed è affrontata separatamente da PNT-0330.

Il varco di **moduli sorgente minimi** è proposto da PNT-0330 e attuato nel
prodotto Seed: `modulo matematica` esporta `incrementa(Intero)`, `modulo
applicazione` dichiara `usa matematica.incrementa`, e i due file attraversano
compilazioni distinte, due TALO, collegamento e VM fino all'uscita `42`. La
codifica generale dei nomi e le interfacce con più simboli restano fuori.

Il varco di **interfaccia ordinata a due simboli** è proposto da PNT-0331 e
attuato nel prodotto Seed: `incrementa` e `raddoppia` conservano ordine e
identità in due simboli esterni e due `CALL26`, risolte rispettivamente in
`BL +4` e `BL +5`.

Il varco di **interfaccia binaria parametrica** è proposto da PNT-0332 e
attuato nel prodotto Seed: la libreria produce TALI v1, il principale la
valida e risolve per nome le due dipendenze; un terzo record compatibile è
accettato senza cambiare l'oggetto.

Il varco di **codegen guidato dall'interfaccia** è proposto da PNT-0333 e
attuato nel prodotto Seed: invertendo gli importi, la tabella simboli passa a
`[_raddoppia,_incrementa]` e le rilocazioni a `[1,0]`; il linker risolve per
nome lo stesso payload `BL +4`, `BL +5`. Restano fuori il ciclo di parsing e
codegen e le firme generali parametrizzati su quantità arbitrarie.

Il varco di **importi parametrici guidati da TALI** è proposto da PNT-0334 e
attuato nel prodotto Seed: un ciclo raccoglie una o due dipendenze e governa
simboli, stringhe, rilocazioni e offset TALO. Una TALI a un record basta al
modulo che usa soltanto `incrementa` o soltanto `raddoppia`; i TALO risultano
di 261 o 260 byte, contro 320 per due importi. Restano chiusi il catalogo dei
nomi e la firma unaria intera.

Il varco di **firme nullarie nell'interfaccia TALI** è proposto da PNT-0335 e
attuato nel prodotto Seed: la libreria espone due procedure unarie e
`costante()` nullaria; il consumatore verifica arità e tipo parametro nel
record prima di emettere un TALO che inizia direttamente con `CALL26`. TALI,
due TALO e Mach-O attraversano la VM fino a `42`.

Il varco di **firma binaria omogenea** è proposto da PNT-0336 e attuato nel
prodotto Seed: `somma(20, 22)` è validata contro l'arità due TALI, dispone i
valori in `X0`/`X1` e raggiunge `_somma` tramite `CALL26`. Restano fuori arità
oltre due e tipi eterogenei.

Il varco di **tre moduli guidati da due interfacce** è proposto da PNT-0337 e
attuato nel prodotto Seed: `algebra` e `matematica` producono TALI autonome;
`applicazione` compone `somma(incrementa(19), 22)` e il linker risolve due
`CALL26` attraverso tre TALO. Restano fuori grafi e quantità arbitrarie.

Il varco di **dipendenza transitiva fra moduli** è proposto da PNT-0338 e
attuato nel prodotto Seed: `matematica` consuma la TALI di `algebra`, conserva
due `CALL26` verso `_incrementa` nel proprio TALO ed espone `duevolte`; il
principale importa soltanto quest'ultima procedura. Il linker risolve chiamate
originate sia dal principale sia dalla libreria non foglia e il Mach-O termina
42. Restano fuori il grafo arbitrario, i cicli e l'ordinamento automatico.

Il varco di **grafo a diamante** è proposto da PNT-0339 e attuato nel prodotto
Seed: `matematica` e `calcolo` consumano la stessa TALI `algebra`, espongono
interfacce autonome e sono entrambe consumate dal principale. Quattro TALO e
sette `CALL26` attraversano il linker e la Seed VM fino all'uscita 42. Restano
fuori quantità arbitrarie, cicli e ordinamento topologico automatico.

Il varco di **ordine indipendente degli oggetti** è proposto da PNT-0340 e
attuato nel prodotto Seed: i quattro TALO del diamante sono classificati per
identità e contenuto, normalizzati e collegati nello stesso Mach-O per ordini
non topologici; duplicati, mancanti ed estranei sono rifiutati.

Il varco di **pacchetto auto-delimitante** è proposto da PNT-0341 e attuato nel
prodotto Seed: TALP v1 raccoglie i quattro TALO in un solo ingresso binario,
valida intestazione, lunghezze e consumo completo, quindi conserva la
normalizzazione e il Mach-O deterministico del profilo precedente.

Il varco di **pacchetto parametrico** è proposto da PNT-0342 e attuato nel
prodotto Seed: TALP v2 deriva da `N` una tabella di due, tre o quattro
lunghezze, seleziona il profilo chiuso corrispondente e normalizza ogni insieme
per contenuto. Tre invocazioni Seed VM producono tre Mach-O con uscita 42.

Il varco di **grafo derivato dai metadati** è proposto da PNT-0343 e attuato
nel prodotto Seed per il diamante chiuso: il linker valida le sezioni
`SIMBOLI`/`STRINGHE`, ricava ruoli da importi e definizioni, normalizza gli
oggetti e conserva una verifica integrale distinta prima del Mach-O. La Seed VM
produce 20.480 byte con uscita 42.

Il varco di **ordinamento topologico** è proposto da PNT-0344 e attuato nel
prodotto Seed per quattro TALO: ogni importo si risolve univocamente, i nodi
pronti sono ordinati per nome della definizione e uno stallo residuo rifiuta il
ciclo. Rinomine coerenti possono cambiare deterministicamente lo spareggio;
l'emissione resta limitata al diamante chiuso.

Il varco di **piano topologico parametrico** è proposto da PNT-0345 e
attuato nel prodotto Seed: gli stessi cicli validano e ordinano due, tre o
quattro TALO; `N` instrada poi uno dei tre emettitori già verificati. Tre
SeedBC sulla VM producono Mach-O da 20.480 byte con uscita 42.

Il varco di **pacchetto topologico** è proposto da PNT-0346 e PNT-0349 e attuato nel
prodotto Seed: TALP v2 valida gli intervalli, estrae 2–5 TALO e li passa al
pianificatore senza classificarne prima il contenuto completo. La validazione
integrale resta nell'emettitore; tre SeedBC sulla VM producono Mach-O da 20.480
byte con uscita 42.

Il varco di **emissione generale** è proposto da PNT-0347 e attuato nel
prodotto Seed: un solo algoritmo dispone l'ingresso e i suoi fornitori, copia
il codice e applica le rilocazioni `AARCH64_CALL26` risolte per nome. I tre
prodotti canonici restano byte-identici; una rinomina coerente dei rami produce
un layout differente e valido.

Il varco di **cinque oggetti realmente collegati** è proposto da PNT-0348 e
attuato nel prodotto Seed: `_inizio` importa anche `_identita`, il quinto TALO
partecipa a piano, layout e rilocazione, e lo stesso emettitore copre N=2…5.
Il quarto prodotto Seed VM conserva l'uscita 42. PNT-0349 porta anche il quinto
oggetto nel percorso TALP v2: il pacchetto auto-delimitante produce lo stesso
piano, lo stesso Mach-O e la stessa uscita 42 dell'ingresso diretto.
