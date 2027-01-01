<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dalle parole all’albero delle espressioni

Confronta `x + 1 * y` e `(x + 1) * y`. Per `x = 2` e `y = 3` ottieni 5 e 9
secondo le [precedenze](espressioni.md). Qui puoi seguire
la scelta degli operatori e ritrovare figli, genitori e coordinate nel
[nastro del compilatore](canali.md). Per risalire dai nodi alle parole usa
il [lettore del sorgente](lettore.md).

## Quando si legge un altro operatore o un’altra clausola?

Il nucleo [fasi](../../compilatore/fasi.tale) riceve quattro interi e restituisce
un’azione e la fase successiva. Nella fase zero il simbolo è il livello del
prossimo operatore, oppure −1 in sua assenza. Il minimo varia da 0 a 6.
L’ultimo ingresso vale 1 oltre la riga di un legame locale. Il lettore
consuma l’operatore soltanto con azione 1. Un arresto lascia intatti sia
l’operatore di livello inferiore sia l’inizio della riga successiva.

```sh
printf '0 4 5 0\n0 4 4 0\n0 4 4 1\n2 4 0 0\n' | ./talec compilatore/fasi.tale
```

Le prime tre righe danno `0 0`, `1 0`, `0 0`. La quarta dà `6 2` perché
dopo la misura serve la prima garanzia. Per il contratto il lettore usa
i codici 1, 2, 3 e 4 per `richiede`, `diminuisce`, `garantisce` e `dimostra`.
Il codice 0 rappresenta ogni altra parola, compresa la fine del testo.

| Fase | richiede | diminuisce | garantisce | dimostra | Altro |
|---|---|---|---|---|---|
| 1 · inizio | 2 → 1 | 3 → 2 | 4 → 3 | errore | errore |
| 2 · misura letta | errore | errore | 4 → 3 | errore | errore |
| 3 · garanzie | corpo | corpo | 4 → 3 | 5 → 4 | corpo |
| 4 · passi di prova | corpo | corpo | corpo | 5 → 4 | corpo |

Ogni coppia indica l’azione e lo stato dopo il blocco. L’azione 0 restituisce
il controllo al lettore del corpo, che esige la graffa aperta. L’azione 6
segnala la garanzia mancante. In entrambi i casi la parola resta disponibile
per la diagnosi. Una misura compare al massimo una volta perché da 2 si può
solo terminare con errore o passare a 3. Ogni cammino ammesso verso il corpo
attraversa 3 consumando una garanzia. Ogni altro passo consuma una parola
e un blocco, quindi la lettura termina anche se si ripete una clausola.
La stessa [riduzione](../../tale/fasi.py) serve funzioni scalari e generiche.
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
Per un operatore associativo a sinistra di livello `n` il minimo a destra è `n + 1`. Perciò in
`8 - 3 - 1` il secondo meno resta fuori dall’operando destro e il risultato
è 4. Per `implica` TALE restituisce `0 0`. Il lettore ammette a destra
un’altra implicazione e legge `A implica B implica C` come `A implica (B implica C)`.

Prima di usare la tabella, Python confronta entrambi i valori di ogni operatore
con quelli del primo avvio. Una sola differenza interrompe la compilazione.
Il lettore usa la precedenza per decidere se consumare l’operatore e il
secondo valore per leggere l’espressione alla sua destra.
Il primo avvio e la grammatica storica usano ancora le
rispettive tabelle Python.

Su macOS arm64 la [prova di rilettura](../../prove/test_avvio.py) usa la tabella
prodotta da TALE per leggere di nuovo `precedenza.tale`. Confronta l’albero,
gli obblighi di prova e i byte dell’immagine a lotti prima della firma con
quelli del primo avvio. Il confronto riguarda questo nucleo del compilatore.

Per confrontare `<`, `<=`, `implica` e `!` da solo, esegui

```sh
printf '60 0\n60 61\n105 109\n33 0\n' | ./talec compilatore/precedenza.tale
```

Le prime due righe danno `3 4`, la terza `0 0`. L’ultima dà `-1 -1` perché `!` richiede un
secondo carattere per formare `!=`.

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

Di norma la seconda terna contiene tre zeri. Per `A implica B` con figli
1 e 2, TALE produce `110 1 0 111 -1 2`. La prima terna costruisce `non A`.
Nella seconda, −1 indica il nodo appena costruito, che diventa il figlio
sinistro di `o`. Si ottiene così `(non A) o B`. Una grafia sconosciuta o un
numero errato di operandi produce sei zeri.

```sh
printf '105 109 1 2\n110 111 1 0\n110 111 1 2\n' | ./talec compilatore/nodi.tale
```

La seconda riga restituisce `110 1 0 0 0 0`. La terza rifiuta il secondo
operando di `non` con sei zeri.

Il lettore confronta la risposta con quella del primo avvio prima di
costruire i nodi. Una differenza ferma la compilazione. Python conserva
la posizione dell’operatore e applica i limiti dell’espressione.
La [prova di rilettura](../../prove/test_avvio.py) usa il nucleo nativo per
leggere di nuovo `nodi.tale`. Confronta l’albero, gli obblighi di prova
e i byte dell’immagine a lotti prima della firma con quelli del primo avvio.

## Dove si chiude il corpo di una funzione generica?

La prima lettura del modulo deve saltare un blocco senza perdere la posizione
da cui specializzare il corpo. Per `{ se vero { 1 } altrimenti { 2 } }` la prima
chiusura appartiene al ramo vero. Il [nastro dei confini](../../compilatore/confini.tale)
collega l’apertura esterna all’ultima chiusura. Una cella di 32 byte contiene
quattro interi. La cella zero dichiara il numero di parole senza la sentinella
finale. Ogni altra cella porta 1 per una graffa aperta, 2 per una chiusa e
0 per ogni altra parola. Un segno nel commento non entra nel nastro.

Il primo e il secondo campo della risposta indicano la profondità prima
e dopo la parola. Il terzo indica, a partire da uno, la chiusura promessa
all’apertura. Lo zero segnala un’apertura rimasta senza compagna. Il quarto
campo collega temporaneamente ogni apertura alla madre e torna a zero
prima della consegna. L’intestazione finale conserva la profondità residua.
Il nastro ammette 65 536 parole più l’intestazione, anche se ogni parola
occupa un solo byte. La [prova del limite](../../prove/test_confini_lettore.py)
controlla anche il passaggio effettivo sul canale nativo.

L’invariante lega la pila alle aperture del prefisso già visitato. Una graffa
aperta salva la cima precedente e diventa la nuova cima. Una chiusura con
pila non vuota richiede una seconda visita alla sola apertura più interna.
La profondità è già stata diminuita. Si registra l’indice corrente e si
ripristina la madre. Alla fine si svuota la pila senza assegnare chiusure.
Le madri hanno indice strettamente inferiore. Ogni parola viene quindi
visitata una volta e ogni apertura al massimo una volta in più, oltre ai due
passi sull’intestazione. I contratti controllano il singolo passo. La
[verifica della risposta](../../tale/confini.py) controlla la pila intera prima
che un corpo sia usato. Le graffe mancanti vengono segnalate al momento della
lettura del blocco interessato, conservando la priorità degli errori.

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
La scelta dell’azione richiede un ambiente già preparato. Python cerca il nome
nelle dichiarazioni visibili e decide se la parentesi può ancora aprire una
chiamata sulla riga di un legame. [Ruoli](../../compilatore/ruoli.tale) riceve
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

Dopo la lettura del tipo,
il nucleo distingue il punto dalla graffa. Con `52 5 0` e `53 5 0` si ottengono
`21 0` e `22 0`. Lo stesso punto senza il ruolo di tipo, `52 0 0`, dà `0 0`.
Python conserva le posizioni nel sorgente, espande i tipi e svolge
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
La [prova di rilettura](../../prove/test_avvio.py) confronta per ciascun nucleo
l’albero, gli obblighi e l’immagine prima della firma con quelli del primo avvio.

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

Per esempio, la forma implicita di `vero` usa due volte lo stesso zero
nel confronto `0 == 0`. Se `vero` inizia alla prima colonna della prima riga,
Python invia `(1, 0, 1, 1)`, `(61, 0, 1, 1)` e due volte `(1, 0, 0, 0)` dopo
la cella iniziale. Se l’ultimo evento diventa `(2, 0, 0, 0)`, `richieste`
rifiuta il riferimento al confronto ancora aperto. Con i quattro eventi
validi entrambi i nodi ereditano la posizione 4 294 967 297. Le celle
da 1 a 4 contengono `(1, 0, 4294967297, 0)`, `(61, 0, 4294967297, 2)` e due volte
`(0, 1, 0, 0)`. La cella 8 contiene il numero e la 7 il confronto. Il primo
arco in cella 5 vale `(8, 6, 7, 1)` e il secondo in cella 6 vale
`(8, 0, 7, 2)`. Entrambi raggiungono il numero e conservano l’ordine
degli operandi. La cella 0 diventa `(2, 2, 4, 0)`.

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

Il primo lotto enumera il prodotto cartesiano dei codici, dei ruoli e dei
seguiti. La riga `(p * 7 + r) * 3 + s` corrisponde a una sola terna
`(p, r, s)`. Per la seconda tabella il lettore passa sempre gli indici locali
da 1 al numero di figli, seguiti da zeri fino a quattro. Ciascuna delle sette
forme ha una sola arità. Le altre disposizioni restano ammesse dal protocollo
generale del nucleo secondo il suo contratto.

[Ruoli](../../tale/ruoli.py) enumera otto indicatori binari in ordine di firma.
Per [delimitatori](../../tale/delimitatori.py) basta conservare l’uguaglianza
fra la parola letta e quella richiesta. Il lettore codifica la prima con 1
se presente e 0 a fine sorgente. La seconda vale 1 se coincide e 2 se
differisce. Il passo incondizionato ignora il confronto. Le tre operazioni
e gli indicatori di fine e di riga completano la chiave. La prova del
[dominio completo](../../prove/test_delimitatori.py) usa anche codici fino a 63.

Il lettore conosce il conteggio e controlla la lunghezza esatta della risposta
prima di consultarla. Ogni accesso richiede la chiave completa. Il
[lettore](../../tale/lettura.py) confronta tutti i campi della riga richiesta
con il primo avvio. Il contratto determina un solo risultato
per quella chiave, perciò l’esecuzione in lotto equivale a una richiesta
isolata. Per induzione sul numero di riduzioni, gli stessi figli producono
gli stessi genitori. Il riferimento −1 si risolve nel primo nodo della
riduzione corrente. Righe, colonne e figli provengono sempre dal nuovo testo.
La [prova su più letture](../../prove/test_equivalenza_espressioni.py) conta un
solo scambio per nucleo durante la sessione e respinge un lotto troncato.

Per verificare l’intero passaggio ripeti la [ricostruzione del lettore](autocompilazione.md).
Per separare la preparazione delle tabelle dal loro uso consulta
le [misure del lettore](misure-lettore.md).
