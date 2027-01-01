<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dalle parole all’albero delle espressioni

Confronta `x + 1 * y` e `(x + 1) * y`. Per `x = 2` e `y = 3` ottieni 5 e 9.
Nel primo albero la radice è `+` e il prodotto è il figlio destro. Nel
secondo la radice è `*` e la somma è il figlio sinistro.

Parti dalle [precedenze](espressioni.md) e segui le due espressioni fino
al [nastro del compilatore](canali.md). Per risalire dai nodi alle parole usa
il [lettore del sorgente](lettore.md).

## Quando si legge un altro operatore o un’altra clausola?

Il nucleo [fasi](../../compilatore/fasi.tale) riceve quattro interi e indica
che cosa fare e in quale fase proseguire. Nella fase zero il lettore sta
costruendo un’espressione. Deve decidere se l’operatore che ha davanti
appartiene a quell’espressione oppure a quella che la contiene.

Il simbolo vale quanto la precedenza dell’operatore successivo, oppure −1
se manca l’operatore. La soglia minima varia da 0 a 6. L’ultimo ingresso
vale 1 quando si è superata la riga di un legame locale. Solo l’azione 1
autorizza il lettore a consumare l’operatore. In caso di arresto la parola
rimane disponibile per chi prosegue la lettura.

```sh
printf '0 4 5 0\n0 4 4 0\n0 4 4 1\n2 4 0 0\n' | ./talec compilatore/fasi.tale
```

Le prime due righe hanno lo stesso operatore, di livello 4. Con minimo 5
è troppo debole e la risposta è `0 0`. Con minimo 4 viene accettato e la
risposta è `1 0`. Nella terza riga il livello sarebbe sufficiente, ma il
legame è finito alla riga precedente. La risposta torna a essere `0 0`.

La quarta riga riguarda il contratto. La risposta `6 2` indica che dopo
la misura occorre una garanzia, esplicita o derivata dal tipo del risultato.
Nelle fasi del contratto i codici 1, 2, 3 e 4 indicano `richiede`, `diminuisce`, `garantisce` e `dimostra`.
Il codice 0 rappresenta ogni altra parola, compresa la fine del testo.

| Fase | richiede | diminuisce | garantisce | dimostra | Altro |
|---|---|---|---|---|---|
| 1 · inizio | 2 → 1 | 3 → 2 | 4 → 3 | errore | errore |
| 2 · misura letta | errore | errore | 4 → 3 | errore | errore |
| 3 · garanzie | corpo | corpo | 4 → 3 | 5 → 4 | corpo |
| 4 · passi di prova | corpo | corpo | corpo | 5 → 4 | corpo |

Leggi ciascuna coppia come azione da eseguire e fase da raggiungere dopo
la lettura del blocco. Con l’azione 0 riprende il lettore del corpo, che
si aspetta una graffa aperta. L’azione 6 segnala la garanzia mancante.
In entrambi i casi la parola resta disponibile per la diagnosi.

Per vedere perché la misura compare al massimo una volta, segui la fase 2.
L’unica uscita valida porta alla fase 3 e consuma una garanzia. Anche
partendo dalla fase 1, ogni percorso ammesso verso il corpo passa per 3.
A ogni altro passo il lettore consuma una parola e un blocco. La lettura
termina quindi anche in presenza di più clausole della stessa specie.

Quando la firma dichiara `restituisce Intero da 0 a 1` nella grafia di `talec`
(`Intero64 da 0 a 1` nella [specifica](tipi.md)), il lettore fornisce
un simbolo 3 a `fasi` prima delle garanzie scritte. L’intervallo vale come
prima garanzia senza consumare una parola del documento. Puoi così passare
dalla misura al corpo o direttamente a `dimostra`. Per verificare la differenza usa
`./talec esempi/restanti.tale --verifica`. In una copia togli soltanto
`da 0 a lunghezza` dal risultato. La firma senza intervallo richiede ora una
garanzia esplicita e il lettore si arresta davanti alla graffa del corpo.

La stessa [regola](../../tale/fasi.py) vale per le funzioni scalari e generiche.
Le [prove](../../prove/test_fasi.py) coprono tutte le 490 righe del contratto,
incluse quelle fuori dalla grammatica corrente ma ammesse dal dominio.

## Come si raggruppano le espressioni?

Durante la compilazione nativa su macOS arm64 il [compilatore](../../tale/comando.py) invia a
[precedenza](../../compilatore/precedenza.tale) un unico lotto con tutti gli
operatori infissi della grammatica moderna. Per ciascun operatore invia
i primi due valori scalari Unicode della grafia, con zero al posto del
secondo se manca. Per esempio, `<` produce la coppia `60 0` e `<=` produce
`60 61`. Per `implica` bastano i codici di `im` perché il [lettore Python](../../tale/modello.py)
cerca nella tabella la parola intera. Il nome `importo` resta quindi un
identificatore.

Il compilatore prepara questo lotto in parallelo con il lettore di avvio.
Il canale del lotto si apre dopo il riscontro e la firma di `precedenza`
e si chiude appena riceve la tabella. Il lettore attende la tabella prima
di usarla per il sorgente.

TALE restituisce due interi per operatore. Il primo è la precedenza,
il secondo è il livello minimo ammesso nell’operando destro. Una coppia
di codici sconosciuta dà `-1 -1`. A `implica` spetta il livello 0, a `o` 1,
a `e` 2, ai confronti 3, a `+` e `-` 4 e a `*` 5. Per esempio,
`2 + 3 * 4` vale 14 perché il prodotto si calcola prima della somma.
Per un operatore di livello `n` associativo a sinistra la soglia per il
lato destro è `n + 1`. Nella sottrazione `8 - 3 - 1`, dopo il primo meno
di livello 4, il lettore esige almeno 5. Il secondo meno rimane quindi
fuori dall’operando destro. Si ottiene `(8 - 3) - 1`, che vale 4.

Per `implica` TALE restituisce `0 0`. Un’altra implicazione raggiunge il minimo
richiesto a destra, così `A implica B implica C` significa `A implica (B implica C)`.

Prima di usare la tabella, Python confronta entrambi i valori di ogni operatore
con quelli del primo avvio. Una sola differenza interrompe la compilazione.
Il lettore usa la precedenza per decidere se consumare l’operatore e il
secondo valore per leggere l’espressione alla sua destra.
Il primo avvio e la grammatica storica usano ancora le rispettive tabelle Python.

Su macOS arm64 la [prova di rilettura](../../prove/test_avvio.py) usa la tabella
prodotta da TALE per leggere di nuovo `precedenza.tale`. Confronta con il primo
avvio tre risultati per lo stesso nucleo. Devono coincidere l’albero, gli
obblighi di prova e i byte dell’immagine a lotti prima della firma.

Per confrontare `<`, `<=`, `implica` e `!` da solo, esegui

```sh
printf '60 0\n60 61\n105 109\n33 0\n' | ./talec compilatore/precedenza.tale
```

Le prime due righe danno `3 4`, la terza `0 0`. L’ultima dà `-1 -1` perché `!` richiede un
secondo carattere per formare `!=`.

### Come si verifica la precedenza senza affidarsi alla tabella?

**Regola R1.** Confronta la radice e i figli ottenuti con la
[grammatica dichiarata](grammatica.md#grammatica-differenziale-di-r1).
Ricostruisci prima le associazioni e poi le condizioni che delimitano i
percorsi di valutazione. Una funzione che legge un albero già costruito
deve poter rifare la distinzione anche quando le foglie sono costanti.

Prendi `falso implica vero implica falso`. L’implicazione più a destra ha
come figli `vero` e `falso`. Quella di sinistra riceve `falso` e il risultato
della prima. La [regola della scelta](semantica.md#estendere-il-calcolo-scalare)
consegna subito vero, senza valutare l’implicazione interna. Sposta solo
le parentesi per ottenere `(falso implica vero) implica falso`. Ora il
figlio sinistro dà vero e il risultato dell’intera frase è falso.
Entrambi gli alberi hanno due implicazioni. Per distinguere le letture
contano gli archi e l’ordine dei figli.

Nella rappresentazione espansa conserva il collegamento al segno originario
e agli intervalli dei due operandi. Se il secondo operando contiene un
accesso in memoria, registra che la guardia lo protegge. La sua presenza
nell’albero autorizza il controllo del tipo. L’esecuzione di una lettura
richiede anche la prova del permesso sul percorso selezionato.

**Confronto riproducibile nel profilo 0.1.0.** Salva in `guardia.tale`
la funzione seguente e avvia `printf '0\n' | ./talec guardia.tale`.

```tale
pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == 1 }
{ se falso implica vero implica falso { 1 } altrimenti { 0 } }
```

Alla revisione `75578de` il comando ha stampato 1. Con le sole parentesi
intorno a `falso implica vero` ha segnalato una garanzia violata. Basta
l’ingresso zero a smentirla perché il secondo albero restituisce sempre zero.

## Chi costruisce i nodi degli operatori?

Su macOS arm64, per ogni operatore esplicito di un’espressione moderna,
il lettore nativo consulta [nodi](../../compilatore/nodi.tale). A questo punto
ha già letto gli operandi. Invia quattro interi. `primo` e `secondo` codificano
la grafia come per [precedenza](#come-si-raggruppano-le-espressioni), con
`110 111` per l’inizio di `non`. `sinistro` e `destro` sono indici positivi
dei figli. Per un prefisso l’unico operando occupa `sinistro` e `destro` vale
zero. Il segno di una costante appartiene alla lettura del numero.

La risposta comprende due terne `(codice, sinistro, destro)` in ordine
di costruzione, dai figli al padre. Gli operatori di un solo carattere
usano il suo codice Unicode, salvo il meno unario. La tabella raccoglie
questo caso e gli operatori con più caratteri che producono un solo nodo.

| Operatore | Codice del nodo |
| --- | ---: |
| `==` | 61 |
| `!=` | 33 |
| `<=` | 316 |
| `>=` | 318 |
| `-` unario | 126 |
| `non` | 110 |

Di solito la seconda terna contiene tre zeri. Per capire quando occorre
un secondo nodo, considera `A implica B`. Con gli indici 1 per `A` e 2 per
`B`, TALE risponde `110 1 0 111 -1 2`.

1. La terna `110 1 0` crea `non A`. Lo zero indica che manca il secondo operando.
2. La terna `111 -1 2` costruisce la disgiunzione. Il valore −1 indica il nodo
   appena creato, che diventa il figlio sinistro di `o`. Il figlio destro è `B`.

L’albero rappresenta quindi `(non A) o B`. Una grafia sconosciuta o un numero
errato di operandi produce sei zeri.

```sh
printf '105 109 1 2\n110 111 1 0\n110 111 1 2\n' | ./talec compilatore/nodi.tale
```

La seconda riga restituisce `110 1 0 0 0 0`. La terza rifiuta il secondo
operando di `non` con sei zeri.

Il lettore confronta la risposta con quella del primo avvio prima di
costruire i nodi. Una differenza ferma la compilazione. Python conserva
la posizione dell’operatore e applica i limiti dell’espressione.
Per `nodi.tale` la [prova di rilettura](../../prove/test_avvio.py) ripete con
il nucleo nativo i [tre confronti usati per le precedenze](#come-si-raggruppano-le-espressioni).

## Dove si chiude il corpo di una funzione generica?

La prima volta che legge una funzione generica, il compilatore ne salta il
corpo e ne conserva la posizione per specializzarlo. Quale graffa chiude
`{ se vero { 1 } altrimenti { 2 } }`? Le prime due chiusure terminano i rami
di `se`. Il [nastro dei confini](../../compilatore/confini.tale) associa la prima
apertura all’ultima chiusura.

Ogni cella contiene quattro interi e occupa 32 byte. La cella zero dichiara
il numero di parole, esclusa la sentinella finale. Per ogni parola il lettore
scrive 1 se apre una graffa, 2 se la chiude e 0 negli altri casi. Le graffe
all’interno dei commenti restano fuori dal nastro.

Leggi i primi due campi della risposta per conoscere la profondità prima
e dopo la parola. Per ogni apertura il terzo campo indica la posizione della
chiusura corrispondente, contando da uno. Se manca la chiusura, il campo vale
zero. Durante la scansione il quarto campo rinvia all’apertura che contiene
quella corrente. Il nucleo lo azzera prima di consegnare il risultato e
registra nell’intestazione la profondità residua.
Il nastro ammette 65 536 parole più l’intestazione, anche se ogni parola
occupa un solo byte. La [prova del limite](../../prove/test_confini_lettore.py)
controlla anche il passaggio effettivo sul canale nativo.

Dopo ogni parola la pila contiene le aperture ancora prive di chiusura
nel prefisso che il lettore ha esaminato. Questa è la proprietà da mantenere.

Quando incontra una graffa aperta, il lettore salva la cima precedente e
porta in cima la nuova posizione. Se incontra una chiusura e la pila contiene
almeno un indice, diminuisce la profondità e torna all’apertura più interna.
Lì registra la posizione della chiusura e rimette in cima l’apertura
precedente. Alla fine del testo svuota la pila senza assegnare alle graffe
rimaste una chiusura fittizia.

Ogni rinvio a un’apertura precedente diminuisce strettamente l’indice.
Basta una visita per parola e al massimo una visita in più per apertura,
oltre ai due passi sull’intestazione. I contratti controllano un passo
alla volta. La [verifica della risposta](../../tale/confini.py) ricostruisce
la pila completa prima di utilizzare il corpo. Il lettore segnala le graffe
mancanti quando arriva al blocco interessato. Così un errore in un corpo
successivo mantiene la sua posizione nell’ordine delle diagnosi.

## Come inizia un’espressione?

Nella compilazione nativa ARM64 della grammatica moderna,
[atomi](../../compilatore/atomi.tale) sceglie l’azione del lettore e il livello
minimo da usare per l’espressione successiva. Distingue le parentesi,
`se`, `esamina`, `ripeti` e i prefissi. In `-3` il segno appartiene al numero.
In `-lato` il meno introduce un operando di livello minimo 6. Per `non`
il minimo è 3, quindi `non x == y` si legge `non (x == y)`.

All’apertura degli strumenti il lettore invia a `atomi(parola, ruolo, seguito)`
le 1134 terne in [un solo lotto](#come-si-riusa-una-decisione-del-lettore).
La stessa risposta serve tutti i sorgenti della sessione.

| Dato | Significato |
| --- | --- |
| `parola` | Da 1 a 47 per le parole del dizionario di avvio, 48 per `(`, 49 per `-`, 50 per un numero, 51 per un nome, 52 per `.`, 53 per `{`, 0 altrimenti |
| `ruolo` | 0 per un nome libero, 1 per un parametro, 2 per una costante, 3 per un legame locale, 4 per un predicato, 5 per un tipo, 6 per una funzione generica |
| `seguito` | 1 per `(`, 2 per le cifre, 0 altrimenti |

La risposta contiene l’azione e il livello minimo. Il livello vale 6 anche
per `se` dopo `altrimenti`. Fuori dai tre casi `non`, meno unario e `se` vale 0.

| Azione | Come procede il lettore |
| --- | --- |
| 0 | Rifiuta l’inizio dell’espressione |
| 1–5 | Legge rispettivamente una parentesi, `ripeti`, `esamina`, `se` o `non` |
| 6–8 | Applica il meno unario, legge un numero oppure legge un numero negativo |
| 9–12 | Legge un nome, una chiamata, una costante o un legame locale |
| 13–14 | Riconosce `vero` o `falso` |
| 15–17 | Espande un predicato, legge un tipo o riconosce un’istanza generica |
| 18–20 | Segnala la chiamata di una costante o di un legame, oppure un predicato senza argomenti |
| 21–22 | Dopo un tipo, riconosce una variante con `.` o una struttura con `{` |

```sh
printf '49 0 2\n49 0 0\n51 3 1\n' | ./talec compilatore/atomi.tale
```

Il meno seguito da cifre dà `8 0`, quello davanti a un nome dà `6 6`.
La terza riga dà `19 0` perché tenta di chiamare un legame locale.

Per distinguere un nome libero da un parametro o da un legame, il lettore
ha bisogno delle dichiarazioni visibili in quel punto del testo. Python le
consulta e controlla se la parentesi può ancora aprire una chiamata sulla
riga di un legame. [Ruoli](../../compilatore/ruoli.tale) riceve
otto indicatori e restituisce due decisioni. Per esempio, un parametro
nasconde un legame omonimo. Se esiste anche un predicato con lo stesso nome,
un riferimento sceglie il predicato e una nuova dichiarazione riceve l’errore 1.
La prova su [tutte le combinazioni](../../prove/test_ruoli.py) confronta entrambi
i campi anche quando il lettore ne usa uno solo.

[Delimitatori](../../compilatore/delimitatori.tale) decide se consumare la parola
e quale errore segnalare. Se manca un segno facoltativo, la parola resta
disponibile. Se manca un segno obbligatorio, il lettore indica il segno atteso
prima di controllare la riga. Per esempio, se la parola successiva è su
un’altra riga e manca la parentesi obbligatoria, la diagnosi riguarda la
parentesi. Se la parentesi c’è, il lettore segnala lo sconfinamento di riga.
Il [lettore delle firme](../../tale/tipi.py) usa la stessa decisione per i tipi
parametrici e i dati delle varianti. Python conserva il cursore e le diagnosi.

Un altro caso dipende dal tipo appena letto. I dati `52 5 0` e `53 5 0`
descrivono il punto e la graffa che seguono un nome di tipo. Le risposte sono
`21 0` e `22 0`. Se cambi solo il ruolo del nome, la stessa richiesta
per il punto diventa `52 0 0` e il risultato passa a `0 0`.

Python conserva le posizioni nel sorgente, espande i tipi ed esegue
i controlli semantici successivi.

## Da dove vengono i nodi impliciti?

Il lettore usa [impliciti](../../compilatore/impliciti.tale) quando una forma
della lingua richiede operazioni che il programma lascia sottintese.
Invia sette righe di cinque interi `forma a b c d`, una per forma, al primo
avvio del canale. Il primo intero seleziona la regola e gli altri
indicano i figli. TALE restituisce due gruppi di quattro interi
`(codice, sinistro, destro, terzo)` in postordine, prima il figlio e poi
il padre. Lo zero indica una posizione assente e −1 rinvia al primo nodo
della risposta.

```sh
printf '1 0 0 0 0\n5 1 2 3 4\n' | ./talec compilatore/impliciti.tale
```

La prima riga dà `1 0 0 0 61 -1 -1 0`. Per rappresentare `vero` il lettore
confronta il numero zero con se stesso. La seconda dà `61 1 2 0 63 -1 3 4`.
Per un caso intero di `esamina`, il confronto fra soggetto e valore del caso
diventa la condizione del `se` che sceglie fra il ramo 3 e l’alternativa 4.
La forma 2 rende `falso` con `0 != 0`. La 3 sostituisce un requisito assente
con `vero` e la 4 unisce due requisiti con `e`. La 6 costruisce una chiamata
per un passo di `ripeti`. La forma 7 descrive l’implicazione di una garanzia
locale della grammatica storica. Una forma con un figlio mancante, per esempio
`5 1 2 3 0`, restituisce otto zeri.

Il lettore Python decide quanti passi di `ripeti` richiedere e in quale ordine
riunire i casi di `esamina`. Ogni risposta descrive al massimo due nodi.
La [prova di rilettura](../../prove/test_avvio.py) ripete per ciascun nucleo
[i tre confronti con il primo avvio](#come-si-raggruppano-le-espressioni).

## Dove si conservano le espressioni?

Al primo avvio Python legge [richieste](../../compilatore/richieste.tale) e
[arena](../../compilatore/arena.tale) per costruire i due nuclei della rilettura.
Nella compilazione nativa della grammatica moderna su macOS arm64, il primo
prepara i comandi e il secondo assegna sul nastro lo spazio ai nodi e agli
archi. Il lettore raccoglie le espressioni di un sorgente in un lotto.
Se i predicati occupano più di metà del nastro, chiude il lotto dopo la
dichiarazione e prosegue su un nastro nuovo. Le espansioni successive
copiano il corpo sostituendo i parametri.
Durante la specializzazione delle [firme composte](../../tale/composti.py),
anche senza parametri di tipo, ogni espressione ha il suo lettore.

### Come si preparano i comandi?

Python raccoglie gli eventi in postordine, dai figli ai padri. Il codice positivo
indica l’operazione. Il codice 1 identifica un numero, 3 un nome e 61
il confronto di uguaglianza. Per un letterale intero il valore contiene
direttamente il numero con segno. Per nomi e metadati contiene un indice
nella tabella dei simboli di Python.

Il primo nastro contiene una cella iniziale `(0, 0, 0, 0)` seguita da `n`
eventi, da 1 a 65 535 per lotto. Ogni cella contiene quattro interi con segno
a 64 bit ciascuno, in ordine dal byte meno significativo. Un nodo occupa
una cella `(codice, dato, riga, colonna)`. Riga e colonna vanno da 1 a 65 537.
Seguono gli eventi `(indice, 0, 0, 0)`, uno per figlio. L’indice conta solo
i nodi, a partire da 1, e deve indicare un nodo già concluso. Più figli
possono indicare lo stesso nodo.

`richieste` conta i figli di ogni nodo e riscrive il nastro sul posto.
Conserva sei parole di stato e completa un lotto valido in `n + 2` passi.
La posizione vale `riga * 2^32 + colonna`. Per esempio, la colonna 3
della prima riga si codifica con 4 294 967 299.

| Cella | Contenuto dopo il passaggio di `richieste` |
| --- | --- |
| 0 | `(n, 0, 0, 0)` |
| Nodo | `(codice, dato, posizione, arità)` |
| Figlio | `(0, indice, 0, 0)` |

### Come si collegano i nodi?

Python confronta i comandi con gli eventi originali prima di inviarli
ad `arena`. Aggiunge `n` celle vuote. Il secondo nastro comprende così
`2 * n + 1` celle e al limite occupa 4 194 272 byte. I comandi nelle celle
da 1 a `n` restano intatti.

TALE numera separatamente nodi e archi a partire da 1. Con `L = 2 * n + 1`
i nodi crescono dalla fine del nastro verso il centro e gli archi da
`n + 1` verso la fine.

| Cella | Contenuto dopo la costruzione |
| --- | --- |
| `L - i` per il nodo `i` | Codice, valore, posizione, indirizzo del primo arco o zero |
| `n + j` per l’arco `j` | Indirizzo del figlio, indirizzo dell’arco successivo dello stesso padre o zero, indirizzo del padre, ordine del figlio a partire da 1 |
| 0 | Numero di nodi, numero di archi, `n`, zero |

Ripercorri la costruzione di `vero`. Il confronto `0 == 0` usa due volte
lo stesso nodo numerico. Se `vero` inizia alla prima colonna della prima riga,
Python invia quattro eventi dopo l’intestazione.

1. `(1, 0, 1, 1)` crea il numero zero.
2. `(61, 0, 1, 1)` apre il confronto.
3. `(1, 0, 0, 0)` indica il numero come primo figlio.
4. Un secondo `(1, 0, 0, 0)` indica lo stesso numero come secondo figlio.

Se sostituisci l’ultimo evento con `(2, 0, 0, 0)`, `richieste` lo rifiuta
perché il nodo 2 sarebbe il confronto ancora aperto.

Con la sequenza valida entrambi i nodi ereditano la posizione 4 294 967 297.
Le celle da 1 a 4 contengono `(1, 0, 4294967297, 0)`, `(61, 0, 4294967297, 2)`
e due copie di `(0, 1, 0, 0)`. La cella 8 contiene il numero e la 7 il confronto.

Parti dalla cella 7 e segui gli archi. Il primo, in cella 5, vale
`(8, 6, 7, 1)`. Raggiunge il numero in 8 e rimanda al secondo arco in 6.
Il secondo vale `(8, 0, 7, 2)`. Raggiunge di nuovo 8 e chiude la lista
con zero. I due archi conservano l’ordine degli operandi anche quando
coincidono le loro destinazioni. La cella 0 diventa `(2, 2, 4, 0)`.

Durante la lettura le viste possono consultare gli eventi già raccolti.
Python controlla i conteggi, i comandi restituiti, i nodi e ogni collegamento
prima di pubblicare il risultato. Da quel momento la tipizzazione e le prove
leggono per indice le ultime `n` celle immutabili. Queste occupano `n * 32` byte
per lotto, a cui si aggiungono la tabella dei simboli, gli indici e le viste Python.

La [prova del lettore](../../prove/test_arena_lettore.py) usa `sia y = x + 1`
seguito da `y + y`. Controlla che i due operandi accedano alla stessa vista
di `x + 1` e che la posizione del primo `+` resti quella del legame.
Le [prove sul nastro](../../prove/test_arena.py) confrontano
l’intera risposta e controllano il rifiuto di un figlio che indichi il padre
stesso. La [prova di avvio](../../prove/test_avvio.py) confronta la rilettura di
`richieste.tale` e `arena.tale` con il primo avvio anche sugli obblighi e sui
byte prima della firma.

## Come si riusa una decisione del lettore

All’apertura di [strumenti](../../tale/comando.py) il compilatore costruisce
cinque tabelle in parallelo con il lettore. Ogni nucleo supera dimostrazione,
riscontro ARM64, firma e controllo della firma prima di ricevere il lotto.
Il [canale](../../tale/canale.py) antepone quattro byte per il numero di righe.

| Nucleo | Righe | Byte inviati oltre il conteggio | Byte restituiti |
|---|---:|---:|---:|
| [atomi](../../compilatore/atomi.tale) | 54 × 7 × 3 | 27 216 | 18 144 |
| [impliciti](../../compilatore/impliciti.tale) | 7 | 280 | 448 |
| [ruoli](../../compilatore/ruoli.tale) | 256 | 16 384 | 4 096 |
| [delimitatori](../../compilatore/delimitatori.tale) | 96 | 4 608 | 1 536 |
| [fasi](../../compilatore/fasi.tale) | 490 | 15 680 | 7 840 |

La tabella di `atomi` contiene una riga per ogni combinazione di parola,
ruolo e seguito. Per trovare la terna `(p, r, s)` usa la posizione
`(p * 7 + r) * 3 + s`. Cambiare il seguito di un’unità fa avanzare di una
riga. Per passare al ruolo successivo si saltano tre righe.

Nella tabella di `impliciti` ciascuna delle sette forme ammette un numero
preciso di figli. Il lettore usa gli indici locali da 1 fino al numero dei
figli e completa i quattro campi con zeri. Il protocollo generale del
nucleo ammette anche le altre disposizioni previste dal contratto.

[Ruoli](../../tale/ruoli.py) enumera otto indicatori binari in ordine di firma.
Per [delimitatori](../../tale/delimitatori.py) basta conservare l’uguaglianza
fra la parola letta e quella richiesta. Il lettore codifica la prima con 1
se presente e 0 a fine sorgente. La seconda vale 1 se coincide e 2 se
differisce. Il passo incondizionato ignora il confronto. Le tre operazioni
e gli indicatori di fine e di riga completano la chiave. La prova del
[dominio completo](../../prove/test_delimitatori.py) usa anche codici fino a 63.

Prima di usare una risposta il lettore ne controlla la lunghezza esatta
in base al numero di righe attese. Per accedere a una riga deve conoscere
tutti i campi della chiave. Il [lettore](../../tale/lettura.py) confronta
ciascun campo della riga richiesta con il risultato del primo avvio. Il
contratto assegna un solo esito a quella chiave. Perciò cercare la riga di
un lotto equivale a inoltrare una richiesta isolata.

La stessa proprietà si estende all’albero per induzione sul numero di
riduzioni. Se i figli coincidono, la regola costruisce gli stessi genitori.
Il riferimento −1 si risolve nel primo nodo della riduzione corrente.
A ogni modifica il testo aggiornato fornisce righe, colonne e figli.
La [prova su più letture](../../prove/test_equivalenza_espressioni.py) conta un
solo scambio per nucleo durante la sessione e respinge un lotto troncato.

Per verificare l’intero passaggio ripeti la [ricostruzione del lettore](autocompilazione.md).
Per separare la preparazione delle tabelle dal loro uso consulta
le [misure del lettore](misure-lettore.md).
