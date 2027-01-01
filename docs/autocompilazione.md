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
3. Il [lettore](../tale/modello.py) invia il modulo al primo nome. Riceve
   insieme gli intervalli dei nomi, le parole, i segni e i risultati decimali.
   [Le direttive `usa`](../tale/moduli.py), le firme e il corpo conservano
   le coordinate del documento originale. Il
   [generatore](../tale/nativo.py) chiede anche a `seleziona` la codifica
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
e si chiude appena riceve la tabella. Prima di leggere il sorgente
il compilatore attende che siano pronti anche i nuclei di lettura.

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
la posizione dell’operatore e applica i limiti dell’espressione. Gestisce
anche la memoria dell’albero, la lettura degli atomi e i nodi impliciti.
La [prova di rilettura](../prove/test_avvio.py) usa il nucleo nativo per
leggere di nuovo `nodi.tale`. Confronta l’albero, gli obblighi di prova
e i byte dell’immagine a lotti prima della firma con quelli del primo avvio.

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
Restano da trasferire gli atomi, i nodi impliciti e la memoria dell’albero.

| Capacità da aggiungere | Parte del compilatore da scrivere in TALE | Confronto che decide il passaggio |
| --- | --- | --- |
| Viste di intervalli e prestiti | Lettura di una vista senza copiare il corpo | Valore e primo byte non consumato, compresi zeri iniziali e ingressi troncati |
| Alternative tipate, strutture, unioni e collezioni | Lettore di espressioni e risoluzione dei nomi | Stesso albero tipato secondo una rappresentazione documentata, con diagnosi nel punto corretto |
| Dipendenze fra moduli su più livelli, ricorsione giustificata e libreria fondamentale | Generazione degli obblighi e controllo delle derivazioni | Stesso enunciato con le stesse ipotesi, rifiuto di una prova riferita a un’altra dichiarazione |
| Blocchi, salti, disposizioni di memoria e scrittura di byte | Generatore e lettore indipendente dell’immagine nativa | Semantica preservata, codice alterato respinto, esecuzione osservata su macOS |
| File, argomenti ed errori del sistema | Comando completo con pubblicazione atomica | Un solo programma TALE costruisce e verifica il compilatore successivo |

Una parte promossa sostituisce il percorso precedente nel compilatore di
lavoro. Mantieni nella catena iniziale solo ciò che serve a ricostruirlo.
Dichiara le differenze di copertura se una tappa sa elaborare soltanto un
sottoinsieme. Evita una seconda grammatica dedicata al sorgente del compilatore.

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
