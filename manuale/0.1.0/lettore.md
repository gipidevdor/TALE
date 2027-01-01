<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dai byte del sorgente alle parole

Immagina che il compilatore segnali un errore in `unità`. Chi ha scritto il
sorgente potrebbe aver composto l’ultima lettera con due caratteri distinti.
Il lettore deve riconoscere lo stesso nome in entrambi i casi e indicare il
punto esatto nel file ricevuto.

Parti dalle regole del [lessico](lessico.md) e segui le due rappresentazioni,
il testo normalizzato e i byte del file. Il [canale di scansione](scansione.md)
e il [nastro](canali.md) descrivono il formato dei messaggi che il compilatore
scambia con i programmi di lettura.

## Dove finisce un identificatore?

Il lettore individua la prima lettera e chiede a TALE gli estremi del nome.
Si contano i byte a partire da zero e si esclude l’estremo finale.

In `x unità_2)` la risposta è `(2, 10)`. Fra i byte 2 e 9 ci sono sette
caratteri. La `à` occupa due byte. Il lettore riprende dalla parentesi,
alla posizione 10. Se scrivi `à` con `a` e l’accento grave U+0300, i due
caratteri occupano in tutto tre byte. La parentesi passa alla posizione 11.
Il nome normalizzato e la colonna della parentesi restano gli stessi.

La [funzione carattere](../../compilatore/carattere.tale) riceve il byte e la
distanza dalla base. Il [ciclo](../../compilatore/avvio.tale) verifica il primo
byte anche quando il nome occupa un solo carattere. La [prova per induzione](obblighi.md#che-cosa-prova-il-lettore-del-compilatore)
distingue il primo byte, le continuazioni e il separatore respinto.
Con il testo ASCII i byte del file sono già la vista richiesta.
Per gli altri sorgenti si usa il [passo Unicode](../../compilatore/unicode.tale)
prima di inviare la vista al [nucleo](../../compilatore/avvio.tale).

**Regola per chi implementa R1.** Conserva distinti l’intervallo nel file
e la chiave usata per la risoluzione dei nomi. Registra anche il profilo e
la versione dei dati Unicode. Due identificatori che danno la stessa chiave
sono lo stesso nome. Se due dichiarazioni nello stesso ambito richiedono
quel nome libero, localizza entrambe nel testo originale secondo la
[regola lessicale di R1](grammatica.md#grammatica-differenziale-di-r1).

Nel caso iniziale la parentesi si trova alla colonna 10 contando da 1 sul
testo NFC. La sua posizione in byte parte invece da zero. Un controllo
che restituisse sempre la posizione 10 troverebbe la parentesi nella prima
grafia e il carattere `2` nella seconda. La canonizzazione dei nomi da sola
lascerebbe quindi passare un errore nella diagnosi.

## Chi prepara il testo NFC?

Prima di confrontare i nomi il lettore ricompone le sequenze equivalenti
nella forma canonica NFC. Per controllare le regole di scomposizione,
ordinamento e ricomposizione, esegui
`./talec compilatore/unicode.tale --verifica`.

Il controllo riguarda la scomposizione canonica, la chiave di ordinamento,
il blocco delle fusioni, la classe del carattere iniziale e il confine del
tratto. Per esempio, nella sequenza `A` U+0305 U+0301 il primo segno
impedisce al secondo di unirsi alla base.
La [prova del passo](obblighi.md#come-si-collega-la-vista-unicode-al-testo-nfc)
spiega quali proprietà delle tabelle entrano nell’invariante.

Il [decodificatore UTF-8](../../compilatore/utf8.tale) riceve finestre di quattro
byte. Un byte ASCII separa due tratti di caratteri codificati su più byte.
Il ponte raccoglie i tratti distinti nell’ordine della prima occorrenza,
li separa con uno zero e invia ciascuno una volta sola. TALE avanza di tanti
byte quanti ne occupa il carattere appena riconosciuto. Se la sequenza è
errata, si ferma sul primo byte della sequenza. Il ponte ricostruisce il
testo e riporta gli errori alle posizioni in byte del file originale.

Il testo ASCII passa direttamente alla scansione. Per gli altri sorgenti il
[passo Unicode](../../compilatore/unicode.tale) sceglie la mappa, la classe,
la testa e l’allineamento. Riceve 17 parole per scalare e ne restituisce nove.

I passi sul [nastro](canali.md#come-si-controlla-un-nastro) si compilano
con `./talec compilatore/utf8.tale --nastro -o build/utf8` dopo avere creato
la cartella di destinazione. Ogni funzione pubblica restituisce la prossima
lettura e la scrittura da eseguire. Il comando prepara in parallelo i nuclei
necessari e prima di usarli verifica i contratti, rilegge l’immagine ARM64
e firma ogni eseguibile. Ogni canale dura quanto la compilazione.

1. [Espandi](../../compilatore/espandi.tale) segue i rimandi canonici e
   conserva l’indice in byte della prima posizione originale. Un gruppo
   canonico può estendersi oltre la fine di un blocco e proseguire nel
   blocco successivo.
2. [Ordina](../../compilatore/ordina.tale) riunisce i segni in ordine di
   classe crescente. A parità di classe mantiene l’ordine di arrivo.
3. [Componi](../../compilatore/componi.tale) percorre la lista ordinata e
   cerca le coppie della banca dati in un albero binario. Quando è ammessa
   la fusione, riscrive la base e conserva la classe dell’ultimo segno
   rimasto separato.

Il [ponte](../../tale/unicode.py) fornisce i dati Unicode e le celle di lavoro.
Se le chiavi indicano che i dati sono già decomposti o già ordinati, evita
il passaggio corrispondente. Una sequenza di sole basi senza coppie entranti
e con scomposizione vuota o direttamente invertibile è già in forma canonica.
Il compilatore verifica questo caso con il campo `stabile`. Le immagini
aggiuntive si costruiscono alla prima necessità. Se il tratto è una base
atomica seguita da una seconda foglia e la tabella propone una fusione,
`unicode` decide in un passo e conserva la larghezza originale. Il
[confronto col ciclo completo](obblighi.md#quando-basta-un-passo-per-due-scalari)
comprende le posizioni in byte.
Le [misure fino alla firma](misure-lettore.md#quanto-costa-il-ciclo-nfc-fino-alla-firma)
includono il costo di preparazione.

Il lettore usa il testo NFC per riconoscere i nomi e le direttive `usa`.
La vista che associa il testo al file occupa tanti byte quanti il sorgente
originale e conserva una posizione iniziale, detta *testa*, per ogni
scalare NFC.

Per esempio, U+0F43 si espande in U+0F42 e U+0FB7. Il confine fra i due può
cadere all’interno della codifica originale. Per recuperare il nome dal testo
normalizzato, il lettore usa la posizione fornita dal nucleo e conta le
teste nell’intervallo. Per calcolare l’impronta di compilazione conserva
invece i byte ricevuti.

## In quale punto inizia la diagnosi?

Il compilatore chiede gli intervalli e le [coordinate](scansione.md#risposta-con-coordinate)
nello stesso messaggio. Le celle aggiuntive si riferiscono ai byte del
documento originale. TALE aggiorna i contatori anche quando attraversa
spazi o commenti.

Il [lettore moderno](../../tale/modello.py) usa i contatori del nucleo per
localizzare le parole, verificare i fine riga dei legami e indicare dove
è nato un errore. Anche il [lettore delle direttive](../../tale/moduli.py)
riceve le coordinate. Può quindi escludere la riga di `usa` dal corpo
e riaprire lo stesso documento conservando la posizione delle firme.
Ogni modulo riparte da (1, 1).

Python decodifica l’UTF-8, consulta la banca dati Unicode, conserva gli
intervalli e avvia il primo lettore. La grammatica storica segue invece la ricostruzione delle
colonne del lettore Python. Le [prove pubbliche](../../prove/test_coordinate.py) confrontano
la diagnosi per un nome scritto con l’accento composto o separato. La [prova
del passo](obblighi.md#come-si-contano-righe-e-colonne) opera sulla vista ricevuta.

## Chi decide se una barra apre un commento?

La [funzione separa](../../compilatore/separa.tale) classifica il primo byte.
La [scansione di avvio](../../compilatore/avvio.tale) consuma gli spazi e
controlla se un segno di confronto prosegue con un secondo byte.
Dopo una barra esige un’altra barra. Se trova `//`, salta i byte fino
alla fine del file o fino a LF, lasciando LF alla scansione successiva.

Il lettore moderno usa le [unità ordinate](scansione.md#risposta-per-intervalli)
anche per le direttive `usa`. Dispone già di spazi, commenti e confronti
senza doverli cercare di nuovo con un’espressione regolare. Il [confronto con il primo
avvio](../../prove/test_separazione.py) esige gli stessi testi, le stesse
posizioni e la stessa diagnosi per un segno incompleto. La grammatica
storica conserva il commento con `;` nel lettore Python.

## Chi riconosce le parole chiave?

In [avvio](../../compilatore/avvio.tale) il blocco `parole` dichiara le 47 grafie
della grammatica moderna. Ogni byte ammesso da `accetta` aggiorna anche lo
stato del dizionario. Al separatore TALE restituisce il codice della grafia
completa e la posizione iniziale. Il [lettore](../../tale/modello.py) riusa la
grafia canonica anche nelle righe Unicode e [legge `usa`](../../tale/moduli.py)
dalla stessa risposta del corpo. La corrispondenza tra prefisso consumato e
stato ha una [prova per induzione](obblighi.md#quando-il-codice-identifica-esattamente-la-parola).

Il primo avvio legge il dizionario con il lessico Python e controlla che
corrisponda al vocabolario della grammatica. Il lettore moderno distingue
le 21 riservate dalle 26 parole di contesto. Per esempio `struttura` introduce
un tipo e `vero` può essere il nome di un parametro. Il lettore storico
converte il testo in minuscolo e usa il proprio dizionario. Le [prove
differenziali](../../prove/test_parole_chiave.py) confrontano alberi e diagnosi
nelle due grammatiche, compresi suffissi e cambi di maiuscole.

Il [canale](../../tale/comando.py) invia l’intero documento in una sola richiesta.
Il nucleo [emette un intervallo](../../tale/lotto_nativo.py) per ogni nome libero
o costante. Per una parola del dizionario emette un codice e la posizione
iniziale. Un operatore come `>=` occupa un record di segno. Spazi e commenti
lasciano fermo il puntatore di scrittura.

Il canale registra l’inizio e l’ultimo byte consumato in due campi di
16 bit. Quando `leggi.identificatore(inizio)` restituisce `(base, fine)`,
somma uno all’ultima posizione inclusa. Può così indicare una fine esclusa
di 65 536 anche quando l’ultimo byte occupa la posizione 65 535.
Il lettore usa l’inizio di ogni intervallo per trovare il nome successivo
e può riprendere la lettura nello stesso documento. Per esempio, con
`-9223372036854775808` una richiesta che salti il meno deve segnalare
il superamento del limite positivo.

Lo [stesso nucleo](../../prove/test_avvio.py) rilegge i propri moduli e ricostruisce
albero, obblighi e immagine prima della firma. Le [misure](misure-lettore.md#quanto-costa-calcolare-le-coordinate-in-tale)
confrontano anche i byte degli eseguibili firmati sui programmi di prova.

## Dove si decide il limite a 64 bit?

Il lettore riconosce l’inizio di una costante. La [scansione in TALE](../../compilatore/avvio.tale)
legge il segno adiacente e decide dove finisce la sequenza ASCII. Se la prima
posizione è una cifra, `inizio` vale `base`. Dopo un segno vale `base + 1`.
La guardia protegge il caricamento e `accetta` lascia il separatore al lessico.
Con `x-1` il lettore distingue il meno binario dal segno della costante e
controlla che il valore positivo sia rappresentabile. Per le cifre Unicode
della forma storica Python normalizza le cifre prima della richiesta isolata.

Su ARM64 il registro `x25` punta al documento. In `x20` si trova la base
assoluta e in `x23` la lunghezza. Il primo byte passa in `x27`, la direzione
in `x24`, l’indice in `x26`, il prefisso in `x19` e il byte corrente in `x21`.
Il passo consegna il valore in `x0` e copia lo stato da `x21` a `x1`.
Il registro `x28` conserva l’indirizzo di ritorno della chiamata scalare.

La pila riserva 32 byte di controllo e 64 KiB per il sorgente. Per i risultati
servono 1 280 KiB se la richiesta comprende le coordinate e 1 MiB negli altri
casi. Al conteggio spettano altri 16 byte allineati.

Dopo il caricamento `x22` punta alla prima posizione libera della risposta.
Durante la scansione di una sola posizione `x22` resta a zero. Quando si legge un blocco, `x2`
contiene prima il marcatore decimale e poi l’intervallo compresso.
Il registro `x20` avanza fino alla fine, poi punta al conteggio da inviare.
A quel punto `x22` contiene la lunghezza da trasferire. Il
[protocollo degli intervalli](scansione.md#risposta-per-intervalli) usa quattro
byte per nome e sedici per costante rappresentabile, valore compreso.
Queste misure escludono le coordinate. Nel profilo con posizioni per
`12` il corpo occupa 28 byte. Ai sedici della costante si aggiungono
quattro per la prima cifra e otto per la posizione finale (1, 3).
Il conteggio iniziale di quattro byte porta la risposta a 32 byte.
Per `-12` il numero occupa ancora sedici byte ma ci sono due posizioni,
quella del segno e quella della prima cifra. La risposta completa sale
a 36 byte. In entrambi i casi il marcatore `65535, 0` precede l’intervallo.
Il [riscontro indipendente](../../tale/riscontro.py)
rilegge le espressioni del sorgente e le destinazioni dei salti prima della
firma. La [prova sui byte alterati](../../prove/test_riscontro_scansione.py)
cambia anche l’indice del caricamento e la quantità consumata dal passo.

All’inizio il lettore somma 256 al primo byte. In questa fase `scorri`
restituisce −1 per il meno, 1 per il più, 2 se deve rileggere una cifra
e 0 per un possibile nome. Dopo il segno occorre almeno una cifra.

Durante il ciclo il segno si applica al codice ASCII della cifra. TALE
riconosce i codici da 48 a 57 e conserva il prefisso negativo o nullo.
Per esempio, leggendo `12` passa da 0 a −1, poi a −12. Il segno iniziale
stabilisce se alla fine occorre cambiare il segno del valore accumulato.

Prima di calcolare `prefisso * 10 - cifra`, il passo rifiuta i prefissi
minori di −922337203685477580. Quando il prefisso coincide con quel limite,
l’ultima cifra ammessa è 7 per un numero positivo e 8 per uno negativo.

La clausola `conserva` tiene l’indice fra la base e la lunghezza e il prefisso
entro il limite del segno. Un prefisso positivo interrompe la lettura.
Il codice 1 indica il superamento e 2 un inizio errato o un segno isolato.
Il blocco `dimostra` del passo confronta la funzione privata con la ricorrenza
matematica `successivo == prefisso * 10 - (byte - 48)` per ogni cifra ammessa.
Per induzione, dopo zero cifre il prefisso vale zero e dopo ogni cifra valida
vale l’opposto del valore decimale dei byte consumati dopo il segno.
La clausola `diminuisce` prova che a ogni iterazione resta un byte in meno.
Al termine con stato zero, l’indice ha raggiunto la lunghezza del testo
oppure `fermato` è vero. Nel secondo caso il byte letto è fuori da 48…57.
L’indice punta ancora a quel byte. Poiché ogni passo precedente ha consumato
una cifra, il lettore sa esattamente da dove riprendere.

Le [prove di avvio](../../prove/test_avvio.py) alterano il trattamento dello
zero e il limite positivo. Z3 respinge entrambe le versioni.

Per ripetere la verifica e leggere gli obblighi del ciclo, usa

```sh
./talec compilatore/avvio.tale --scansione --verifica
./talec compilatore/avvio.tale --scansione --piano
mkdir -p build
./talec compilatore/avvio.tale --obblighi build/avvio.smt2
z3 -smt2 build/avvio.smt2
```

Per ogni domanda serve una risposta `unsat`. Le [prove di lettura](../../prove/test_lettura_coppie.py)
confrontano i valori con il primo avvio, comprese le posizioni degli errori.

Il lettore consegna parole e coordinate alla fase che [raggruppa le
espressioni](costruzione.md). Per misurare il costo di questo passaggio
confronta il [tempo di scansione](misure-scansione.md) con il tempo
complessivo fino alla firma.
