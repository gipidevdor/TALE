<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il compilatore scritto in TALE

**Il traguardo è un compilatore TALE scritto in TALE, capace di compilare
il proprio sorgente e di verificare le proprie trasformazioni.** Il primo
avvio deve riuscire su un Mac senza un compilatore TALE già installato.

Oggi [talec](../talec) avvia un compilatore scritto in Python. Il generatore
scrive istruzioni AArch64 direttamente. È già possibile produrre un programma
autonomo. Il compilatore dipende ancora da Python, Z3 e dagli strumenti
di firma di macOS. Ogni modulo ha un ingresso pubblico e fino a quindici funzioni private.

Questo è il primo dei due traguardi. Un compilatore in TALE può ancora
chiedere aiuto a Z3 per la ricerca delle prove. Il [secondo traguardo](risolutore.md)
sostituisce anche questo strumento con codice TALE. Per evitare un circolo,
il controllore elementare deve poter controllare la prova del risolutore
prima che la nuova generazione lo usi.

## Come parte il nucleo del compilatore

Su macOS arm64, dalla radice del progetto, esegui `make -j4 compilatore`
per verificare i contratti e costruire i programmi in parallelo.
Con `--compila` o `-o`, `talec` ricostruisce [avvio](../compilatore/avvio.tale) in una
cartella temporanea anche quando esistono i file in `build`.

Per osservare come [scorri](../compilatore/scorri.tale) tratta l’ultima
cifra dei due estremi, esegui

```sh
./build/compilatore/scorri -922337203685477580 55
./build/compilatore/scorri -922337203685477580 56
./build/compilatore/scorri -922337203685477580 -56
```

Il byte 55 rappresenta 7 e il byte 56 rappresenta 8. Il primo passo produce
−9223372036854775807. Il secondo restituisce il codice 1 per superamento.
Il terzo riceve la cifra con direzione negativa e produce −9223372036854775808.

### Come parte la compilazione sul Mac

1. Il comando legge [avvio.tale](../compilatore/avvio.tale). Le direttive
   `usa carattere`, `usa scorri`, `usa seleziona` e `usa separa` indicano le quattro funzioni che il
   [lettore dei moduli](../tale/moduli.py) rende private nell’unità di avvio.
   Il lettore e il codificatore di avvio in Python costruiscono il primo programma.
2. Z3 verifica `carattere`, `scorri`, `seleziona` e `separa`, poi il corpo di `avvio` e il ciclo con il suo invariante. Il riscontro controlla l’immagine. Il comando
   firma il programma in una cartella temporanea e lo avvia una volta sola.
3. All’apertura di ciascun file il [lettore dei moduli](../tale/moduli.py)
   invia al nucleo il testo completo. Riceve insieme gli intervalli dei nomi,
   le parole, i segni e i risultati decimali.
   [Le direttive `usa`](../tale/moduli.py), le firme e il corpo conservano
   le coordinate del documento originale. Il
   [generatore](../tale/nativo.py) affida a [operazioni](../compilatore/operazioni.tale)
   la scelta dei [passi scalari](catena.md#come-si-traduce-unespressione-scalare)
   e chiede a `seleziona` la codifica
   della scelta con segno `>` per due registri.
4. Sul [canale privato](../tale/canale.py) una posizione occupa quattro byte.
   La risposta contiene valore, stato e posizione assoluta su 64 bit ciascuno.
   La [descrizione del canale](lingua.md#una-scansione-di-byte) distingue
   caricamento, lettura, costante isolata e scelta dei registri.

Questa parte di TALE gira durante la compilazione. L’eseguibile consegnato
all’utente contiene il proprio calcolo e le sue funzioni. Il lettore degli
argomenti a esecuzione avviata usa ancora il codice macchina di ingresso.
Fuori da macOS arm64 restano disponibili le verifiche con il lettore Python.
Le [prove di avvio](../prove/test_avvio.py) osservano i dati realmente
scambiati e confrontano le immagini prima della firma. Una prova rilegge
anche i sorgenti del nucleo con il suo eseguibile e confronta l’albero,
gli obblighi e i byte del programma ricostruito con quelli del primo avvio.
Le [misure](prestazioni.md#quanto-costa-leggere-gli-identificatori-in-tale) separano
il tempo di lettura dal tempo fino alla firma.

### Dove finisce un identificatore?

Il lettore incontra la prima lettera e chiede a TALE le posizioni iniziale
e finale. Sono indici in byte a partire da zero. L’estremo finale è escluso.
Nel sorgente `x unità_2)` la risposta è `(2, 10)`. La parentesi occupa il byte
10 e sarà letta di nuovo. Se si scrive `à` come `a` e U+0300, la fine sale
a 11. Il nome normalizzato e la colonna della parentesi restano gli stessi.

La [funzione carattere](../compilatore/carattere.tale) riceve il byte e la
distanza dalla base. Il [ciclo](../compilatore/avvio.tale) verifica il primo
byte anche quando il nome occupa un solo carattere. La [prova per induzione](verifica.md#che-cosa-prova-il-lettore-del-compilatore)
distingue il primo byte, le continuazioni e il separatore respinto.
Con il testo ASCII i byte del file sono già la vista richiesta.
Per gli altri sorgenti si usa il [passo Unicode](../compilatore/unicode.tale)
prima di inviare la vista al [nucleo](../compilatore/avvio.tale).

### Chi prepara il testo NFC?

Con `./talec compilatore/unicode.tale --verifica` si controllano la scelta
della decomposizione canonica, la chiave di ordinamento, il blocco delle
fusioni, la classe della testa e il confine del tratto. Per esempio in
`A` U+0305 U+0301 il primo segno impedisce al secondo di unirsi alla base.
La [prova del passo](verifica.md#come-si-collega-la-vista-unicode-al-testo-nfc)
spiega quali proprietà delle tabelle entrano nell’invariante.

Il [decodificatore UTF-8](../compilatore/utf8.tale) riceve finestre di quattro
byte. Un byte ASCII separa sempre le sequenze multibyte. Il ponte invia
ciascun tratto multibyte distinto una volta, in ordine di prima occorrenza,
con uno zero fra tratti. TALE avanza della larghezza riconosciuta e si
ferma sulla testa della prima sequenza errata. Il ponte ricostruisce il
testo ed esprime ogni errore in byte del file. Per un file ASCII le due viste
coincidono con i byte d’ingresso e il comando usa direttamente la scansione.
Il [passo Unicode](../compilatore/unicode.tale) sceglie mappa, classe, testa
e allineamento. Riceve 17 parole per scalare e ne restituisce nove.

I passi sul [nastro](catena.md#come-si-controlla-un-nastro) si compilano
con `./talec compilatore/utf8.tale --nastro -o build/utf8` dopo avere creato
la cartella di destinazione. Ogni funzione pubblica restituisce la prossima
lettura e la scrittura da eseguire. Il comando prepara in parallelo i nuclei
necessari e prima di usarli verifica i contratti, rilegge l’immagine ARM64
e firma ogni eseguibile. Ogni canale dura quanto la compilazione.

1. [Espandi](../compilatore/espandi.tale) segue i rimandi canonici e
   conserva l’indice in byte della prima posizione originale. L’uscita di
   un blocco può continuare nel gruppo canonico del successivo.
2. [Ordina](../compilatore/ordina.tale) concatena le liste dei segni per
   classe crescente. L’ordine di arrivo decide a parità di classe.
3. [Componi](../compilatore/componi.tale) visita la lista ordinata e cerca
   le coppie della banca dati in un albero binario. Quando la coppia è libera
   riscrive la base e lascia intatta la classe dell’ultimo segno separato.

Il [ponte](../tale/unicode.py) fornisce i dati Unicode e le celle di lavoro.
Se le chiavi indicano che i dati sono già decomposti o già ordinati, evita
il passaggio corrispondente. Una sequenza di sole basi senza coppie entranti
e con scomposizione vuota o direttamente invertibile è già in forma canonica.
Il compilatore verifica questo caso con il campo `stabile`. Le immagini
aggiuntive si costruiscono alla prima necessità. Se il tratto è una base
atomica seguita da una seconda foglia e la tabella propone una fusione,
`unicode` decide in un passo e conserva la larghezza originale. Il
[confronto col ciclo completo](verifica.md#quando-basta-un-passo-per-due-scalari)
comprende le posizioni in byte.
Le [misure fino alla firma](prestazioni.md#quanto-costa-il-ciclo-nfc-fino-alla-firma)
includono il costo di preparazione.

Il testo NFC serve per leggere i nomi e le direttive `usa`. La vista ha
la lunghezza del file originale, con una testa per scalare NFC. Per esempio
U+0F43 si espande in U+0F42 e U+0FB7. Il confine fra i due può cadere
all'interno della codifica originale. Il lettore recupera il nome nel testo
composto usando la posizione fornita dal nucleo e il numero di teste
nell'intervallo. L'impronta di compilazione conserva i byte ricevuti.

### In quale punto inizia la diagnosi?

Il compilatore invia gli intervalli e le [coordinate](lingua.md#risposta-con-coordinate)
nella stessa richiesta. Le celle aggiuntive si riferiscono ai byte del documento
originale. TALE avanza anche negli spazi e nei commenti. Il [lettore moderno](../tale/modello.py)
usa i contatori del nucleo per il testo, i vincoli di riga dei legami e le
diagnosi. Anche il [lettore delle direttive](../tale/moduli.py) riceve questi
dati. Escludere la riga di `usa` dal corpo conserva la posizione delle firme
e permette di riaprire lo stesso documento. Ciascun modulo riparte da (1, 1).

Python decodifica l’UTF-8, consulta la banca dati Unicode, conserva gli
intervalli e avvia il primo lettore. Il lettore storico ricostruisce le colonne secondo la
sua grammatica. Le [prove pubbliche](../prove/test_coordinate.py) confrontano
la diagnosi per un nome scritto con l’accento composto o separato. La [prova
del passo](verifica.md#come-si-contano-righe-e-colonne) opera sulla vista ricevuta.

### Chi decide se una barra apre un commento?

La [funzione separa](../compilatore/separa.tale) classifica il primo byte.
La [scansione di avvio](../compilatore/avvio.tale) consuma le spaziature e
riconosce l'eventuale secondo byte del confronto. Dopo una barra ammette
solo un'altra barra, poi tutti i byte fino a LF escluso o alla fine del file.
Il lettore moderno riceve le [unità ordinate](lingua.md#risposta-per-intervalli)
e le usa anche per le direttive `usa`. Non cerca una seconda volta spazi,
commenti o confronti con un'espressione regolare. Il [confronto con il primo
avvio](../prove/test_separazione.py) esige gli stessi testi, le stesse
posizioni e la stessa diagnosi per un segno incompleto. La grammatica
storica conserva il commento con `;` nel lettore Python.

### Chi riconosce le parole chiave?

In [avvio](../compilatore/avvio.tale) il blocco `parole` dichiara le 47 grafie
della grammatica moderna. Ogni byte ammesso da `accetta` aggiorna anche lo
stato del dizionario. Al separatore TALE restituisce il codice della grafia
completa e la posizione iniziale. Il [lettore](../tale/modello.py) riusa la
grafia canonica anche nelle righe Unicode e [legge `usa`](../tale/moduli.py)
dalla stessa risposta del corpo. La corrispondenza tra prefisso consumato e
stato ha una [prova per induzione](verifica.md#quando-il-codice-identifica-esattamente-la-parola).

Il primo avvio legge il dizionario con il lessico Python e controlla che
corrisponda al vocabolario della grammatica. Il lettore moderno distingue
le 21 riservate dalle 26 parole di contesto. Per esempio `struttura` introduce
un tipo e `vero` può essere il nome di un parametro. Il lettore storico
converte il testo in minuscolo e usa il proprio dizionario. Le [prove
differenziali](../prove/test_parole_chiave.py) confrontano alberi e diagnosi
nelle due grammatiche, compresi suffissi e cambi di maiuscole.

Il [canale](../tale/comando.py) raggruppa le letture in una richiesta.
Il nucleo [emette un intervallo](../tale/lotto_nativo.py) per ogni nome libero
o costante e un codice con base per ogni parola del dizionario. Spazi e separatori lasciano fermo il puntatore di
scrittura. L’inizio e l’ultimo byte consumato occupano due campi di 16 bit.
Così `leggi.identificatore(inizio)` restituisce `(base, fine)`, con la fine
esclusa, anche sul byte 65 535. Il lettore usa le origini degli intervalli
per accedere al nome successivo e riparte dallo stesso documento se serve
una lettura interna. Con `-9223372036854775808` una richiesta che salta il
meno deve segnalare il superamento del limite positivo.

Lo [stesso nucleo](../prove/test_avvio.py) rilegge i propri moduli e ricostruisce
albero, obblighi e immagine prima della firma. Le [misure](prestazioni.md#quanto-costa-calcolare-le-coordinate-in-tale)
confrontano anche i byte degli eseguibili firmati sui programmi di prova.

### Quando si legge un altro operatore o un’altra clausola?

Il nucleo [fasi](../compilatore/fasi.tale) riceve quattro interi e restituisce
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
La stessa [riduzione](../tale/fasi.py) serve funzioni scalari e generiche.
Le [prove](../prove/test_fasi.py) coprono tutte le 490 righe del contratto,
incluse quelle fuori dalla grammatica corrente ma ammesse dal dominio.

### Come si raggruppano le espressioni?

Durante la compilazione nativa su macOS arm64 il [compilatore](../tale/comando.py) invia a
[precedenza](../compilatore/precedenza.tale) un unico lotto con tutti gli
operatori infissi della grammatica moderna. Per ciascun operatore invia
i primi due valori scalari Unicode della grafia, con zero al posto del
secondo se manca. Per esempio, `<` produce la coppia `60 0` e `<=` produce
`60 61`. Per `implica` bastano i codici di `im` perché il [lettore Python](../tale/modello.py)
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

Su macOS arm64 la [prova di rilettura](../prove/test_avvio.py) usa la tabella
prodotta da TALE per leggere di nuovo `precedenza.tale`. Confronta l’albero,
gli obblighi di prova e i byte dell’immagine a lotti prima della firma con
quelli del primo avvio. Il confronto riguarda questo nucleo del compilatore.

Per confrontare `<`, `<=`, `implica` e `!` da solo, esegui

```sh
printf '60 0\n60 61\n105 109\n33 0\n' | ./talec compilatore/precedenza.tale
```

Le prime due righe danno `3 4`, la terza `0 0`. L’ultima dà `-1 -1` perché `!` richiede un
secondo carattere per formare `!=`.

### Chi costruisce i nodi degli operatori?

Su macOS arm64, per ogni operatore esplicito di un’espressione moderna,
il lettore nativo consulta [nodi](../compilatore/nodi.tale). A questo punto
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
La [prova di rilettura](../prove/test_avvio.py) usa il nucleo nativo per
leggere di nuovo `nodi.tale`. Confronta l’albero, gli obblighi di prova
e i byte dell’immagine a lotti prima della firma con quelli del primo avvio.

### Dove si chiude il corpo di una funzione generica?

La prima lettura del modulo deve saltare un blocco senza perdere la posizione
da cui specializzare il corpo. Per `{ se vero { 1 } altrimenti { 2 } }` la prima
chiusura appartiene al ramo vero. Il [nastro dei confini](../compilatore/confini.tale)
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
occupa un solo byte. La [prova del limite](../prove/test_confini_lettore.py)
controlla anche il passaggio effettivo sul canale nativo.

L’invariante lega la pila alle aperture del prefisso già visitato. Una graffa
aperta salva la cima precedente e diventa la nuova cima. Una chiusura con
pila non vuota richiede una seconda visita alla sola apertura più interna.
La profondità è già stata diminuita. Si registra l’indice corrente e si
ripristina la madre. Alla fine si svuota la pila senza assegnare chiusure.
Le madri hanno indice strettamente inferiore. Ogni parola viene quindi
visitata una volta e ogni apertura al massimo una volta in più, oltre ai due
passi sull’intestazione. I contratti controllano il singolo passo. La
[verifica della risposta](../tale/confini.py) controlla la pila intera prima
che un corpo sia usato. Le graffe mancanti vengono segnalate al momento della
lettura del blocco interessato, conservando la priorità degli errori.

### Come inizia un’espressione?

Nella compilazione nativa ARM64 della grammatica moderna,
[atomi](../compilatore/atomi.tale) sceglie l’azione del lettore e il livello
minimo da usare per l’espressione successiva. Distingue le parentesi,
`se`, `esamina`, `ripeti` e i prefissi. In `-3` il segno appartiene al numero.
In `-lato` il meno introduce un operando di livello minimo 6. Per `non`
il minimo è 3, quindi `non x == y` si legge `non (x == y)`.

All’apertura degli strumenti il lettore invia a `atomi(parola, ruolo, seguito)`
le 1134 terne in [un solo lotto](catena.md#come-si-riusa-una-decisione-del-lettore).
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
chiamata sulla riga di un legame. [Ruoli](../compilatore/ruoli.tale) riceve
otto indicatori e restituisce due decisioni. Per esempio, un parametro
nasconde un legame omonimo. Se esiste anche un predicato con lo stesso nome,
un riferimento sceglie il predicato e una nuova dichiarazione riceve l’errore 1.
La prova su [tutte le combinazioni](../prove/test_ruoli.py) confronta entrambi
i campi anche quando il lettore ne usa uno solo.

[Delimitatori](../compilatore/delimitatori.tale) decide se consumare la parola
e quale errore segnalare. Se manca un segno facoltativo, la parola resta
disponibile. Se manca un segno obbligatorio, il lettore indica il segno atteso
prima di controllare la riga. Per esempio, se la parola successiva è su
un’altra riga e manca la parentesi obbligatoria, la diagnosi riguarda la
parentesi. Se la parentesi c’è, il lettore segnala lo sconfinamento di riga.
Il [lettore delle firme](../tale/tipi.py) usa la stessa decisione per i tipi
parametrici e i dati delle varianti. Python conserva il cursore e le diagnosi.

Dopo la lettura del tipo,
il nucleo distingue il punto dalla graffa. Con `52 5 0` e `53 5 0` si ottengono
`21 0` e `22 0`. Lo stesso punto senza il ruolo di tipo, `52 0 0`, dà `0 0`.
Python conserva le posizioni nel sorgente, espande i tipi e svolge
i controlli semantici successivi.

### Da dove vengono i nodi impliciti?

Il lettore usa [impliciti](../compilatore/impliciti.tale) quando una forma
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
La [prova di rilettura](../prove/test_avvio.py) confronta per ciascun nucleo
l’albero, gli obblighi e l’immagine prima della firma con quelli del primo avvio.

### Dove si conservano le espressioni?

Al primo avvio Python legge [richieste](../compilatore/richieste.tale) e
[arena](../compilatore/arena.tale) per costruire i due nuclei della rilettura.
Nella compilazione nativa della grammatica moderna su macOS arm64, il primo
prepara i comandi e il secondo assegna sul nastro lo spazio ai nodi e agli
archi. Il lettore raccoglie le espressioni di un sorgente in un lotto.
Se i predicati occupano più di metà del nastro, chiude il lotto dopo la
dichiarazione e prosegue su un nastro nuovo. Le espansioni successive
copiano il corpo sostituendo i parametri.
Durante la specializzazione delle [firme composte](../tale/composti.py),
anche senza parametri di tipo, ogni espressione ha il suo lettore.

#### Come si preparano i comandi?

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

#### Come si collegano i nodi?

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

La [prova del lettore](../prove/test_arena_lettore.py) usa `sia y = x + 1`
seguito da `y + y`. Controlla che i due operandi accedano alla stessa vista
di `x + 1` e che la posizione del primo `+` resti quella del legame.
Le [prove sul nastro](../prove/test_arena.py) confrontano
l’intera risposta e controllano il rifiuto di un figlio che indichi il padre
stesso. La [prova di avvio](../prove/test_avvio.py) confronta la rilettura di
`richieste.tale` e `arena.tale` con il primo avvio anche sugli obblighi e sui
byte prima della firma.

### Dove si decide il limite a 64 bit?

Il lettore riconosce l’inizio di una costante. La [scansione in TALE](../compilatore/avvio.tale)
legge il segno adiacente e decide dove finisce la sequenza ASCII. Se la prima
posizione è una cifra, `inizio` vale `base`. Dopo un segno vale `base + 1`.
La guardia protegge il caricamento e `accetta` lascia il separatore al lessico.
Con `x-1` il lettore distingue il meno binario dal segno della costante e
controlla che il valore positivo sia rappresentabile. Per le cifre Unicode
della forma storica Python normalizza le cifre prima della richiesta isolata.

Su ARM64 x25 punta al documento, x20 conserva la base assoluta, x23 la
lunghezza, x27 il primo byte, x24 la direzione, x26 l’indice, x19 il
prefisso e x21 il byte corrente. Il risultato passa in x0 e lo stato da
x21 a x1. x28 conserva il ritorno della chiamata scalare. La pila riserva
32 byte di controllo e 64 KiB di sorgente. Con le coordinate riserva 1 280 KiB per i risultati, altrimenti 1 MiB, con
16 byte di spazio allineato per il conteggio. Dopo il caricamento x22
punta alla prima posizione libera della risposta. Con una richiesta
singola resta zero. Per il blocco x2 contiene prima il marcatore decimale
e poi l’intervallo compresso. x20 avanza fino alla fine e al termine punta
al conteggio da inviare. x22 diventa la lunghezza da trasferire. Il
[protocollo degli intervalli](lingua.md#risposta-per-intervalli) usa quattro
byte per nome e sedici per costante, compreso il suo valore.
Il [riscontro indipendente](../tale/riscontro.py)
rilegge le espressioni del sorgente e le destinazioni dei salti prima della
firma. La [prova sui byte alterati](../prove/test_riscontro_scansione.py)
cambia anche l’indice del caricamento e la quantità consumata dal passo.

Il codice iniziale è 256 più il primo byte. `scorri` distingue meno (−1),
più (1), cifra da rileggere (2) e candidato a nome (0). Almeno una cifra
deve seguire il segno. Il ciclo applica il segno al codice ASCII.
TALE riconosce le cifre da 48 a 57 e tiene il prefisso
negativo o nullo. Prima di calcolare `prefisso * 10 - cifra` rifiuta i
prefissi minori di −922337203685477580. A parità di prefisso ammette 7
come ultima cifra positiva e 8 come ultima cifra negativa.

La clausola `conserva` tiene l’indice fra la base e la lunghezza e il prefisso
entro il limite del segno. Un prefisso positivo interrompe la lettura.
Il codice 1 indica il superamento e 2 un inizio errato o un segno isolato.
Il blocco `dimostra` del passo confronta la funzione privata con la ricorrenza
matematica `successivo == prefisso * 10 - (byte - 48)` per ogni cifra ammessa.
Per induzione, dopo zero cifre il prefisso vale zero e dopo ogni cifra valida
vale l’opposto del valore decimale dei byte consumati dopo il segno.
La clausola `diminuisce` prova che a ogni iterazione resta un byte in meno.
All’uscita con stato zero l’indice coincide con la lunghezza oppure
`fermato` è vero. Nel secondo caso il byte letto è fuori da 48…57 e
l’indice lo indica ancora. Poiché ogni passo ha consumato esattamente una
cifra, questo è il primo byte libero. Il segno determina il risultato. Le [prove di avvio](../prove/test_avvio.py) alterano
il trattamento dello zero e il limite positivo. Z3 respinge entrambe le versioni.

Per ripetere la verifica e leggere gli obblighi del ciclo, usa

```sh
./talec compilatore/avvio.tale --scansione --verifica
./talec compilatore/avvio.tale --scansione --piano
mkdir -p build
./talec compilatore/avvio.tale --obblighi build/avvio.smt2
z3 -smt2 build/avvio.smt2
```

Per ogni domanda serve una risposta `unsat`. Le [prove di lettura](../prove/test_lettura_coppie.py)
confrontano i valori con il primo avvio, comprese le posizioni degli errori.

[seleziona](../compilatore/seleziona.tale) codifica la singola istruzione
`CSEL x0, xVero, xFalso, GT`. Dopo un confronto con segno la macchina
sceglie il primo registro se il termine sinistro è maggiore del destro.
I registri ammessi vanno da 0 a 30 escluso il 18, riservato alla piattaforma.
La [prova nativa](../prove/test_seleziona.py) confronta la parola con
quella emessa per [massimo](../esempi/massimo.tale) e ripete il confronto
scambiando i parametri nella firma.

## Quale parte si può trasferire adesso?

Il [classificatore ASCII](../esempi/cifre.tale) distingue cifre, segni
e altri caratteri. Il legame `sia cifra = codice - 48` abbrevia l’espressione
usata nel ramo residuale di `esamina`. Per osservare le tre classi, esegui

```sh
printf '45\n48\n65\n' | ./talec esempi/cifre.tale --lotto -
```

Le righe contengono −2, 0 e −1. Ogni ingresso ricomincia da capo.
Nella [vista del sorgente](../prove/test_vista_decimale.py) `-0012)` letto
a partire da zero restituisce −12 e 5. La parentesi occupa il byte 5.
Il nucleo restituisce anche gli [intervalli degli identificatori](../prove/test_identificatori.py)
e il [codice delle parole complete](#chi-riconosce-le-parole-chiave).
TALE riconosce [spazi, commenti e operatori](#chi-decide-se-una-barra-apre-un-commento).
Il nucleo calcola anche le [coordinate](#in-quale-punto-inizia-la-diagnosi).
Il [passo Unicode](#chi-prepara-il-testo-nfc) ricompone i nomi. TALE assegna
la [precedenza e il livello minimo a destra](#come-si-raggruppano-le-espressioni)
agli operatori infissi moderni e determina i [nodi degli operatori espliciti](#chi-costruisce-i-nodi-degli-operatori).
TALE sceglie anche [come leggere gli atomi](#come-inizia-unespressione) e
produce i [nodi impliciti](#da-dove-vengono-i-nodi-impliciti).
[Richieste](#come-si-preparano-i-comandi) calcola le posizioni e le arità.
[Arena](#dove-si-conservano-le-espressioni) dispone sul nastro i nodi e gli archi.
Restano da trasferire la raccolta degli eventi,
il controllo delle risposte, le viste sui nodi, la posizione del lettore,
la gestione dei legami, l’espansione
dei tipi e i controlli semantici successivi.

| Capacità da aggiungere | Parte del compilatore da scrivere in TALE | Confronto che decide il passaggio |
| --- | --- | --- |
| Viste di intervalli e prestiti | Lettura di una vista senza copiare il corpo | Valore e primo byte non consumato, compresi zeri iniziali e ingressi troncati |
| Alternative tipate, strutture, unioni e collezioni | Lettore di espressioni e risoluzione dei nomi | Stesso albero tipato secondo una rappresentazione documentata, con diagnosi nel punto corretto |
| Dipendenze fra moduli su più livelli, ricorsione giustificata e libreria fondamentale | Generazione degli obblighi e controllo delle derivazioni | Stesso enunciato con le stesse ipotesi, rifiuto di una prova riferita a un’altra dichiarazione |
| [Operazioni scalari](catena.md#come-si-traduce-unespressione-scalare) | Trasferire a TALE la visita dell’albero e il calcolo della disponibilità dei parametri che oggi precedono [la scelta in TALE](../compilatore/operazioni.tale) | Stessi passi, ordine dei rami e immagini prima della firma, anche con chiamate annidate |
| Blocchi, salti, disposizioni di memoria e scrittura di byte | Generatore e lettore indipendente dell’immagine nativa | Semantica preservata, codice alterato respinto, esecuzione osservata su macOS |
| File, argomenti ed errori del sistema | Comando completo con pubblicazione atomica | Un solo programma TALE costruisce e verifica il compilatore successivo |

Una parte promossa sostituisce il percorso precedente nel compilatore di
lavoro. Mantieni nella catena iniziale solo ciò che serve a ricostruirlo.
Dichiara le differenze di copertura se una tappa sa elaborare soltanto un
sottoinsieme. Evita una seconda grammatica dedicata al sorgente del compilatore.

## Come si ricostruiscono tre generazioni del lettore?

Su macOS arm64 esegui `make rilettura`. Il [controllo](../tale/generazioni.py)
copia una volta i sorgenti di `compilatore/` in una cartella privata.
Costruisce la prima serie con la grammatica iniziale. La seconda usa il
lettore firmato della prima e affida a `operazioni` della prima la selezione
dei passi scalari, anche per ricostruire `operazioni` stesso. Il nucleo
`seleziona` codifica la scelta fra registri. La terza usa i programmi della seconda.
I canali restano separati. Un solo lavoro alla volta usa il documento attivo
e i registri della generazione precedente.

Per ogni nucleo confrontiamo il materiale sorgente, compresi i moduli
importati, l’albero con le coordinate, il testo degli obblighi, il piano
del riscontro e tutti i byte dell’eseguibile prima della firma. Una differenza
interrompe la costruzione. Ogni immagine passa inoltre per dimostrazione,
riscontro indipendente, firma locale e verifica della firma. L’ingresso
Unicode con accenti fuori ordine attiva anche i nastri facoltativi. Le
sette funzioni ausiliarie vengono compilate anche come programmi separati
e confrontate con l’interprete su una riga ciascuna.

Ogni generazione compila, firma ed esegue anche una funzione nuova che
sceglie il maggiore di due interi. Il controllo registra la richiesta
effettiva al selettore e confronta l’immagine prima della firma. Esegue
entrambi i rami, il caso di uguaglianza e i due estremi a 64 bit. Sostituendo
`>` con `<` pretende una garanzia violata con controesempio. Un esito
inconcluso interrompe anche questa prova negativa.

La [prova negativa](../prove/test_generazioni.py) cambia un’importazione,
un obbligo, una voce del piano e un byte dell’immagine. Controlla anche che
una generazione incompleta venga respinta. Il confronto copre i nuclei del
lettore e la selezione delle operazioni scalari. Python continua a coordinare i passaggi, a generare le formule e
a completare le immagini. Z3 decide gli obblighi.

## Quando possiamo dire che TALE si ricompila?

Siano S i sorgenti completi del compilatore e delle sue librerie, e A il
profilo iniziale necessario per compilarli. Il primo compilatore può essere
più lento e meno sofisticato. Deve però saper compilare tutti i costrutti
di S con la semantica specificata, anche in combinazioni nuove.

| Generazione futura | Costruzione | Cosa si controlla |
| --- | --- | --- |
| C₀ | Costruzione dell’avviatore da sorgenti e dipendenze dichiarate sul Mac pulito | Registro degli strumenti iniziali, licenze, versioni e ipotesi. Nessun eseguibile TALE richiesto in ingresso |
| C₁ | C₀ compila S nel profilo A | Il primo compilatore scritto in TALE compila un caso nuovo, rifiuta una garanzia falsa e sa compilare S |
| C₂ | C₁ compila S e le librerie dalla stessa fotografia dei sorgenti | Prima generazione ottenuta per autocompilazione. Rieseguire i controlli esterni e le prove native |
| C₃ | C₂ ripete la compilazione di S con le stesse regole e opzioni | Confronto byte per byte fra C₂ e C₃ prima della firma, poi verifica delle firme ed esecuzione di entrambe |

Le generazioni usano destinazioni e cartelle separate. Per eseguire un
compilatore su macOS si firma una copia dell’immagine previamente conservata.
Si confronta **l’intera immagine prima della firma**. Sono inclusi i comandi
di caricamento, i dati, le costanti, le librerie incorporate e il riempimento.
Una discrepanza richiede di individuare il primo passaggio divergente. È
vietato scartare byte differenti dopo aver osservato l’esito.

Ripetere da una seconda cartella senza risultati precedenti, poi su un secondo
Mac con lo stesso profilo. Per ogni passaggio registrare impronte di ingressi e
uscite, destinazione, opzioni, ipotesi, versioni e controlli eseguiti. Le
impronte facilitano il confronto fra macchine. Dove sono disponibili i file,
confrontare anche i byte. Una modifica intenzionale del compilatore deve
propagarsi alle generazioni interessate. Questa prova esclude che una copia
preconfezionata sia stata scambiata per una ricompilazione.

## Tre garanzie da tenere separate

**Autocompilazione.** C₁ legge e compila S. Se un programma Python continua
a interpretare una parte delle frasi o a emettere istruzioni per conto di C₁,
annotare precisamente la parte ancora ospitata. Per dichiarare la piena
autonomia, anche la verifica ordinaria deve poter procedere in TALE, con
un nucleo controllabile e nessuna dipendenza obbligatoria dall’ambiente Python.
Gli strumenti di sistema necessari alla firma rimangono nel profilo macOS.

**Riproducibilità.** C₂ e C₃ coincidono e una ricostruzione indipendente
ripete il confronto. Un errore condiviso può riprodursi perfettamente.
Una seconda catena iniziale indipendente permette di confrontare le costruzioni
anche quando il primo avviatore non è considerato affidabile.

**Correttezza del compilatore.** Un controllore separato verifica la prova
che le trasformazioni conservano il significato. Va controllato anche il
legame tra il compilatore provato e quello effettivamente avviato. Pubblicare
la base di fiducia di ogni generazione, compresi gli strumenti di avvio e
il [confine con macOS](catena.md). Questo è il criterio più forte dei tre.

## Esperienze da cui ricaviamo il metodo

- Le [generazioni di compilazione di Rust](https://rustc-dev-guide.rust-lang.org/building/bootstrapping/what-bootstrapping-does.html) mostrano perché occorre ricostruire insieme compilatore e libreria e distinguere la generazione distribuita da quella di controllo.
- [CakeML](https://cakeml.org/) collega la semantica del linguaggio al codice macchina e permette di studiare l’avvio di un compilatore verificato.
- La [definizione di costruzione riproducibile](https://reproducible-builds.org/docs/definition/) impone di specificare ambiente, sorgenti e prodotti confrontati.
- La [doppia compilazione con strumenti diversi](https://dwheeler.com/trusting-trust/) spiega come confrontare sorgente e binario sotto ipotesi di indipendenza da rendere esplicite.
