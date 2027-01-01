<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dai byte del sorgente alle parole

Quando il compilatore segnala un identificatore con un accento, il lettore
deve riconoscere il nome normalizzato e indicare la posizione esatta nel
file originale. Parti dalle regole del [lessico](lessico.md) e segui le due
rappresentazioni del testo finché la diagnosi torna alla riga del sorgente.
Per il formato delle richieste consulta il [canale di scansione](scansione.md)
e il [nastro](canali.md).

## Dove finisce un identificatore?

Il lettore incontra la prima lettera e chiede a TALE le posizioni iniziale
e finale. Sono indici in byte a partire da zero. L’estremo finale è escluso.
Nel sorgente `x unità_2)` la risposta è `(2, 10)`. La parentesi occupa il byte
10 e sarà letta di nuovo. Se si scrive `à` come `a` e U+0300, la fine sale
a 11. Il nome normalizzato e la colonna della parentesi restano gli stessi.

La [funzione carattere](../../compilatore/carattere.tale) riceve il byte e la
distanza dalla base. Il [ciclo](../../compilatore/avvio.tale) verifica il primo
byte anche quando il nome occupa un solo carattere. La [prova per induzione](obblighi.md#che-cosa-prova-il-lettore-del-compilatore)
distingue il primo byte, le continuazioni e il separatore respinto.
Con il testo ASCII i byte del file sono già la vista richiesta.
Per gli altri sorgenti si usa il [passo Unicode](../../compilatore/unicode.tale)
prima di inviare la vista al [nucleo](../../compilatore/avvio.tale).

## Chi prepara il testo NFC?

Con `./talec compilatore/unicode.tale --verifica` si controllano la scelta
della decomposizione canonica, la chiave di ordinamento, il blocco delle
fusioni, la classe della testa e il confine del tratto. Per esempio in
`A` U+0305 U+0301 il primo segno impedisce al secondo di unirsi alla base.
La [prova del passo](obblighi.md#come-si-collega-la-vista-unicode-al-testo-nfc)
spiega quali proprietà delle tabelle entrano nell’invariante.

Il [decodificatore UTF-8](../../compilatore/utf8.tale) riceve finestre di quattro
byte. Un byte ASCII separa sempre le sequenze multibyte. Il ponte invia
ciascun tratto multibyte distinto una volta, in ordine di prima occorrenza,
con uno zero fra tratti. TALE avanza della larghezza riconosciuta e si
ferma sulla testa della prima sequenza errata. Il ponte ricostruisce il
testo ed esprime ogni errore in byte del file. Per un file ASCII le due viste
coincidono con i byte d’ingresso e il comando usa direttamente la scansione.
Il [passo Unicode](../../compilatore/unicode.tale) sceglie mappa, classe, testa
e allineamento. Riceve 17 parole per scalare e ne restituisce nove.

I passi sul [nastro](canali.md#come-si-controlla-un-nastro) si compilano
con `./talec compilatore/utf8.tale --nastro -o build/utf8` dopo avere creato
la cartella di destinazione. Ogni funzione pubblica restituisce la prossima
lettura e la scrittura da eseguire. Il comando prepara in parallelo i nuclei
necessari e prima di usarli verifica i contratti, rilegge l’immagine ARM64
e firma ogni eseguibile. Ogni canale dura quanto la compilazione.

1. [Espandi](../../compilatore/espandi.tale) segue i rimandi canonici e
   conserva l’indice in byte della prima posizione originale. L’uscita di
   un blocco può continuare nel gruppo canonico del successivo.
2. [Ordina](../../compilatore/ordina.tale) concatena le liste dei segni per
   classe crescente. L’ordine di arrivo decide a parità di classe.
3. [Componi](../../compilatore/componi.tale) visita la lista ordinata e cerca
   le coppie della banca dati in un albero binario. Quando la coppia è libera
   riscrive la base e lascia intatta la classe dell’ultimo segno separato.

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

Il testo NFC serve per leggere i nomi e le direttive `usa`. La vista ha
la lunghezza del file originale, con una testa per scalare NFC. Per esempio
U+0F43 si espande in U+0F42 e U+0FB7. Il confine fra i due può cadere
all'interno della codifica originale. Il lettore recupera il nome nel testo
composto usando la posizione fornita dal nucleo e il numero di teste
nell'intervallo. L'impronta di compilazione conserva i byte ricevuti.

## In quale punto inizia la diagnosi?

Il compilatore invia gli intervalli e le [coordinate](scansione.md#risposta-con-coordinate)
nella stessa richiesta. Le celle aggiuntive si riferiscono ai byte del documento
originale. TALE avanza anche negli spazi e nei commenti. Il [lettore moderno](../../tale/modello.py)
usa i contatori del nucleo per il testo, i vincoli di riga dei legami e le
diagnosi. Anche il [lettore delle direttive](../../tale/moduli.py) riceve questi
dati. Escludere la riga di `usa` dal corpo conserva la posizione delle firme
e permette di riaprire lo stesso documento. Ciascun modulo riparte da (1, 1).

Python decodifica l’UTF-8, consulta la banca dati Unicode, conserva gli
intervalli e avvia il primo lettore. Il lettore storico ricostruisce le colonne secondo la
sua grammatica. Le [prove pubbliche](../../prove/test_coordinate.py) confrontano
la diagnosi per un nome scritto con l’accento composto o separato. La [prova
del passo](obblighi.md#come-si-contano-righe-e-colonne) opera sulla vista ricevuta.

## Chi decide se una barra apre un commento?

La [funzione separa](../../compilatore/separa.tale) classifica il primo byte.
La [scansione di avvio](../../compilatore/avvio.tale) consuma le spaziature e
riconosce l'eventuale secondo byte del confronto. Dopo una barra ammette
solo un'altra barra, poi tutti i byte fino a LF escluso o alla fine del file.
Il lettore moderno riceve le [unità ordinate](scansione.md#risposta-per-intervalli)
e le usa anche per le direttive `usa`. Non cerca una seconda volta spazi,
commenti o confronti con un'espressione regolare. Il [confronto con il primo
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

Il [canale](../../tale/comando.py) raggruppa le letture in una richiesta.
Il nucleo [emette un intervallo](../../tale/lotto_nativo.py) per ogni nome libero
o costante e un codice con base per ogni parola del dizionario. Spazi e separatori lasciano fermo il puntatore di
scrittura. L’inizio e l’ultimo byte consumato occupano due campi di 16 bit.
Così `leggi.identificatore(inizio)` restituisce `(base, fine)`, con la fine
esclusa, anche sul byte 65 535. Il lettore usa le origini degli intervalli
per accedere al nome successivo e riparte dallo stesso documento se serve
una lettura interna. Con `-9223372036854775808` una richiesta che salta il
meno deve segnalare il superamento del limite positivo.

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
[protocollo degli intervalli](scansione.md#risposta-per-intervalli) usa quattro
byte per nome e sedici per costante, compreso il suo valore.
Il [riscontro indipendente](../../tale/riscontro.py)
rilegge le espressioni del sorgente e le destinazioni dei salti prima della
firma. La [prova sui byte alterati](../../prove/test_riscontro_scansione.py)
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
cifra, questo è il primo byte libero. Il segno determina il risultato. Le [prove di avvio](../../prove/test_avvio.py) alterano
il trattamento dello zero e il limite positivo. Z3 respinge entrambe le versioni.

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
