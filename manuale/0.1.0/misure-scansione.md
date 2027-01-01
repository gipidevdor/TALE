<!-- SPDX-License-Identifier: Apache-2.0 -->

# Tempi di scansione di nomi e costanti

Quanto costa riconoscere un nome e quanto costa comunicarne la posizione?
Il lettore riceve il sorgente, trova i confini delle parole e restituisce
i risultati. Le prove qui raccolte variano sia il numero dei byte in viaggio
sia il lavoro che il nucleo compie a ogni richiesta.

Prima di confrontare le durate verifica che le versioni accettino gli stessi
testi. Prova gli [estremi di un intero](lettore.md) e confronta le coordinate
dell’errore. Una lettura più rapida che perde la posizione di un segno cambia
il comportamento del compilatore.

Nelle tabelle che confrontano una durata iniziale $a>0$ e una successiva
$b$, la **variazione** in percentuale vale $100(b-a)/a$. Una **riduzione**
usa invece $100(a-b)/a$. Per distinguere i due segni, se passi da 10 a 7 ms
la variazione è −30% e la riduzione è 30%. Quando una cella riporta due
tempi, confronta tra loro le mediane e poi tra loro i percentili. Le
[regole di calcolo](prestazioni.md#quale-numero-confrontare-con-la-soglia)
valgono prima di arrotondare i valori per la stampa.

## Quanto si guadagna inviando solo gli intervalli?

Sul modulo da 1 024 legami la risposta di [avvio](../../compilatore/avvio.tale)
scende da 421 008 a 12 936 byte, **il 96,93% in meno**. Puoi ricostruire la
seconda dimensione dalla risposta. I 3 233 intervalli da quattro byte
occupano 12 932 byte. I quattro byte del conteggio portano il totale a 12 936.

Nella variante con `>=` il nucleo legge sempre gli stessi 26 313 byte.
Anche qui basta una richiesta per l’intero documento. Con `<` la risposta
passa da 420 880 a 12 936 byte. Il [protocollo](scansione.md#risposta-per-intervalli)
descrive i campi, l’estremo finale incluso e il marcatore decimale.

Per controllare il rallentamento originario abbiamo ripetuto a parte la
lettura dei soli nomi con tre lettori sullo stesso Mac. Il [lettore di avvio](../../tale/modello.py)
della versione precedente usa Python per delimitare i nomi. Questo carico è
privo di letterali numerici, quindi quel percorso riproduce il lavoro della
regex anche con il nucleo pronto. Il secondo lettore usa la tabella completa
e il terzo gli intervalli. Abbiamo riscaldato le due varianti di ciascun
lettore, poi eseguito 60 terne scegliendo a rotazione tutti i sei ordini.
Per ogni terna i tre alberi devono coincidere. Le cifre indicano millisecondi.

| Lettura del modulo con 1 024 legami | Mediana | p95 |
| --- | ---: | ---: |
| Nomi delimitati in Python | 6,470 | 6,549 |
| TALE con una cella per byte | 8,797 | 8,925 |
| TALE con un intervallo per nome | **6,233** | **6,331** |

La mediana scende del **29,15%** rispetto alla tabella e del **3,67%**
rispetto al lettore Python. In tutte le 60 terne il percorso con gli
intervalli ha dato il tempo più breve.

Perché il valore di partenza differisce dalla [misura storica](#quanto-costa-leggere-gli-identificatori-in-tale)?
Nel frattempo sono cambiate anche altre parti del compilatore. Per
distinguere l’effetto degli intervalli, abbiamo ripetuto il confronto
usando la stessa versione per tutto il resto.

### Che cosa cambia fino alla firma?

Il confronto completo parte dalla tabella con celle di sedici byte. Abbiamo usato gli
stessi quattro sorgenti e le stesse due varianti di ciascuno, in due copie
isolate su Apple M4 con macOS 27.3.1, Python 3.9.6 e Z3 5.5.0. Le modifiche
concorrenti estranee alla lettura sono comuni alle due copie. Dopo il
riscaldamento abbiamo alternato l’ordine di 20 coppie. Le colonne indicano
**mediana / p95 in millisecondi**. Per calcolare il [p95](misure-lettore.md)
su venti tempi ordinati dal più breve al più lungo prendi il diciannovesimo.

| Carico | Celle per byte | Intervalli | Mediana | p95 |
| --- | ---: | ---: | ---: | ---: |
| Lettura di due costanti | 0,3348 / 0,4152 | 0,2499 / 0,4193 | −25,37% | +0,99% |
| Lettura di 256 costanti lunghe | 3,2698 / 5,9755 | 2,4277 / 3,9183 | −25,75% | −34,43% |
| Lettura di 256 costanti brevi | 2,8023 / 5,8381 | 2,2278 / 3,9406 | −20,50% | −32,50% |
| Lettura di 1 024 legami | 10,4493 / 15,9989 | 7,6967 / 12,3008 | −26,34% | −23,11% |
| Modifica fino alla firma, due costanti | 293,0574 / 297,5712 | 292,1145 / 296,0695 | −0,32% | −0,50% |
| Modifica fino alla firma, 256 costanti | 291,4414 / 296,4240 | 292,4730 / 350,7575 | +0,35% | +18,33% |
| Modifica fino alla firma, 1 024 legami | 509,7266 / 512,5711 | 504,3742 / 514,1329 | −1,05% | +0,30% |

Con il nucleo pronto, il tempo comprende il passaggio dai byte all’albero
tipato. Due controlli fuori dal cronometro confrontano per entrambe le forme
l’albero con il lettore di avvio e il testo macchina prima della firma.
La modifica fino alla firma comprende la scrittura del sorgente, `talec -o`,
le prove, il riscontro e la firma locale. A ogni coppia abbiamo confrontato
anche gli eseguibili firmati e i risultati. Il modulo dei nomi usa `7 3` e
dà 7 con `>=` e 3 con `<`. I moduli con costanti ricevono 1 e scelgono
l’estremo positivo o negativo.

Sulle 20 coppie il tempo di lettura dei nomi diminuisce di 2,75 ms per
modulo. Il dato comprende tre modifiche al [lettore](../../tale/modello.py).
Usa direttamente i confini ASCII, salta i nomi già riconosciuti e conserva
le posizioni in parole immutabili più piccole.

Con 256 costanti lunghe e il confronto `>=`, la risposta scende da 207 888 a
7 260 byte. Il [canale](../../tale/canale.py) include anche il valore della
costante, che il lettore può usare subito senza inviare una nuova richiesta.
Fino alla firma il guadagno dipende dal carico. Il p95 resta sopra i 100 ms.

Su ARM64, per sapere da quale byte riprendere la lettura, occorre aver trovato
la fine dell’unità corrente. I salti decidono se scrivere una parola, aggiungere
il valore o avanzare lasciando intatta la risposta. Ora la CPU scalare registra
un nome con una sola scrittura a 32 bit. Prima un ciclo ripeteva la stessa
cella per ciascun byte.

Con NEON bisognerebbe ricostruire i nomi che attraversano più corsie e
rimettere in ordine risultati di lunghezza variabile. Per moduli fino a
64 KiB peserebbe anche il trasferimento aggiuntivo verso GPU o Neural Engine.

## Quanto costa leggere gli identificatori in TALE?

Il lettore precedente riconosceva i nomi in Python con un’espressione regolare.
Delegava a TALE solo le costanti, chiedendone una alla volta. Oggi [avvio](../../compilatore/avvio.tale)
legge nomi e costanti dallo stesso documento. Una sola richiesta sul
[canale](../../tale/comando.py) restituisce la tabella completa.

In questa prova il cronometro comprende la scansione, il trasferimento dei
dati e il lavoro necessario al lettore per usare la risposta nel lessico.

Abbiamo confrontato due copie isolate su Apple M4, macOS 27.3.1, Python
3.9.6 e Z3 5.5.0. Stesse modifiche concorrenti nelle due copie, riscaldamento
iniziale e 20 coppie in ordine alternato. Ogni cella indica **mediana e p95**
in millisecondi. La lettura va dai byte all’albero con il nucleo pronto.
Il tempo fino alla firma comprende modifica sul disco, avvio di `talec`,
dimostrazioni, generazione, riscontro ARM64 e pubblicazione con `-o`.

| Carico | Prima | Con TALE | Mediana | p95 |
| --- | ---: | ---: | ---: | ---: |
| Lettura di due costanti | 0,1764 / 0,2337 | 0,1834 / 0,2458 | +3,97% | +5,21% |
| Lettura di 256 costanti lunghe | 5,383 / 11,436 | 3,214 / 4,097 | −40,31% | −64,17% |
| Lettura di 256 costanti brevi | 4,458 / 8,035 | 2,881 / 3,399 | −35,37% | −57,70% |
| Lettura di 1 024 legami senza costanti numeriche | 6,758 / 7,108 | 9,149 / 9,407 | +35,39% | +32,34% |
| Modifica fino alla firma, due costanti | 291,680 / 297,506 | 293,345 / 346,149 | +0,57% | +16,35% |
| Modifica fino alla firma, 256 costanti | 291,783 / 339,698 | 291,490 / 341,311 | −0,10% | +0,47% |

Abbiamo ripreso le costanti della [misura precedente](#quanto-costa-leggere-dal-sorgente).
Il carico dedicato ai nomi usa otto funzioni `scegli0`…`scegli7` con due
parametri `testa` e `coda`. Ogni funzione lega `dato0` a `testa` e poi
`dato1`…`dato127` al precedente. La scelta finale alterna `>=` e `<` fra
`dato127` e `coda`. Le due varianti occupano 26 313 e 26 305 byte. Gli
alberi e le immagini prima della firma coincidono fra le versioni. Per
entrambi i carichi compilati abbiamo anche confrontato gli eseguibili
firmati byte per byte e controllato l’uscita con argomento 1 a ogni coppia.

Ridurre il numero di richieste può far crescere la quantità di dati trasferiti.
Con 256 costanti lunghe la tabella evita 257 richieste. Nella variante con
`>=` la risposta cresce da 6 168 a 207 888 byte. Sul carico dedicato ai nomi il
lettore precedente faceva tutto il lavoro in Python. Oggi la variante più
lunga invia 26 317 byte e ne riceve 421 008.

Il costo della tabella si avverte anche nei programmi piccoli. Misurando
fino alla firma, il p95 resta sopra il traguardo dei 100 ms.

La CPU scalare usa un indice e si ferma sul primo separatore. L’uscita per
ogni prefisso influenza la base seguente. Il contratto distingue il primo
byte dalla coda, anche al limite del documento. Prima di scegliere NEON
occorre provare che le corsie successive al primo rifiuto non influiscano
sul risultato. GPU e Neural Engine richiederebbero altri trasferimenti per
moduli di al massimo 64 KiB.

## Quanto costa leggere dal sorgente?

Il confronto parte dal ciclo TALE che riceveva una costante già delimitata.
Il nuovo [lettore](../../compilatore/avvio.tale) riceve il modulo una volta,
poi una posizione per costante. Ogni risposta comprende anche la posizione
del primo byte libero. Per esempio, una lettura che riconosce `12` all’inizio
di `12)` lascia il cursore sulla parentesi. La risposta indica sia il valore
12 sia la posizione 2 da cui riprendere.

Sul Mac il chiamante scrive la posizione senza bloccarsi e usa `select` sui
due canali di uscita. Se riceve solo una parte della risposta, il
[canale](../../tale/canale.py) completa lo scambio entro la scadenza iniziale.
La CPU scalare esamina i prefissi in ordine e può fermarsi al separatore.
Su poche decine di byte la dipendenza fra le cifre e il costo di avviare
il calcolo rendono questo percorso conveniente rispetto a NEON, GPU e
Neural Engine.

Su Apple M4, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0 abbiamo alternato
l’ordine di 20 coppie dopo il riscaldamento. La tabella riporta mediana
e 95º percentile in millisecondi. La lettura comprende la costruzione
dell’albero con il nucleo pronto. La compilazione comprende scrittura,
dimostrazioni, riscontro e firma. A ogni coppia gli eseguibili firmati
coincidono byte per byte e producono il risultato previsto con 1.

| Carico | Costante delimitata | Vista del modulo | Variazione della mediana |
| --- | ---: | ---: | ---: |
| Massimo positivo, 19 cifre isolate | 0,0275 / 0,0657 | 0,0325 / 0,1005 | +18,02% |
| 65 536 zeri isolati | 0,1593 / 0,2182 | 0,2247 / 0,2553 | +41,07% |
| Lettura di due costanti | 0,1634 / 0,2610 | 0,1749 / 0,2696 | +7,02% |
| Lettura di 256 costanti lunghe | 7,6936 / 11,0825 | 6,2281 / 8,3545 | −19,05% |
| Lettura di 256 costanti brevi | 6,2745 / 6,9007 | 4,4892 / 5,1560 | −28,45% |
| Modifica fino alla firma, due costanti | 340,2070 / 348,9260 | 339,3972 / 391,3460 | −0,24% |
| Modifica fino alla firma, 256 costanti | 374,6660 / 540,4151 | 366,9469 / 457,8191 | −2,06% |

Per [lo stesso programma](#quanto-costa-leggere-una-costante-intera) con 256
costanti il canale passa da 257 a 258 richieste. Con `>=` l’invio passa da
6 021 a 14 025 byte e la risposta complessiva da 4 112 a 6 168 byte.
Il messaggio comprende anche nomi, spazi e contratti. Per le costanti brevi
abbiamo scritto 256 righe `costante cN: Intero = D`, con N da 0 a 255 e D
uguale all’ultima cifra di N o di N + 1 a turni alterni. La funzione
`scegli(x: Intero)` restituisce `c0` e garantisce `risultato == c0`.

La lettura di 256 costanti beneficia delle richieste brevi. Il controllo
del separatore si paga su ogni cifra della costante isolata. Con sole due
costanti il caricamento aggiunge circa 11 µs alla mediana della lettura e
il p95 fino alla firma cresce del 12,16%. Con 256 costanti lunghe quel p95
scende del 15,28% e resta sopra il traguardo di 100 ms. Le variazioni
comprendono anche il cambio di attesa sul canale. Ogni serie comprende 20 coppie.

## Quanto costa il ciclo scritto in TALE?

Confronto fra il precedente ciclo di ingresso scritto a mano in ARM64 e il
[ciclo compilato da TALE](../../compilatore/avvio.tale). Stesso Apple M4, macOS
27.3.1, Python 3.9.6 e Z3 5.5.0. Il profilo di firma e il controllo del flusso
sono comuni alle due copie isolate. Abbiamo usato la stessa versione del
lettore per le altre estensioni in sviluppo. La prima copia usa il riscontro
delle istruzioni del vecchio ciclo, la seconda rilegge l’albero delle
espressioni e ripete le prove di equivalenza sui confronti fra registri.

La tabella riporta mediana e 95º percentile in millisecondi. Dopo il
riscaldamento abbiamo alternato l’ordine delle versioni per 20 coppie.
La lettura diretta comprende lo scambio con il processo già in esecuzione.

Per il [carico di compilazione](#quanto-costa-leggere-una-costante-intera) alterna i due confronti.
Con due costanti i file occupano 272 o 271 byte e il lettore invia 3 richieste.
Con 256 costanti i file occupano 12 993 o 12 992 byte e le richieste sono 257.
Per ogni modifica i due lettori producono lo stesso albero. Gli eseguibili
firmati coincidono byte per byte e con ingresso 1 danno il valore atteso.

| Carico | Ciclo precedente, mediana / p95 | Ciclo TALE, mediana / p95 | Variazione della mediana |
| --- | ---: | ---: | ---: |
| Massimo positivo di 19 cifre, nucleo pronto | 0,0363 / 0,0628 | 0,0380 / 0,0575 | +4,6% |
| 65 536 zeri, nucleo pronto | 1,104 / 1,250 | 0,181 / 0,316 | −83,6% |
| Lettura di due costanti | 0,160 / 0,330 | 0,157 / 0,228 | −2,0% |
| Lettura di 256 costanti | 7,261 / 9,403 | 7,336 / 9,058 | +1,0% |
| Modifica fino alla firma, due costanti | 290,029 / 345,424 | 290,718 / 342,080 | +0,2% |
| Modifica fino alla firma, 256 costanti | 291,058 / 295,487 | 290,884 / 296,061 | −0,1% |

Per capire il risultato della riga con 65 536 zeri, segui il prefisso.
Ogni volta che arriva uno zero iniziale il prefisso vale ancora zero.
Il passo può dunque lasciarlo intatto e risparmiare una chiamata privata.
La relazione `dimostra` giustifica anche questo ramo.

Nella compilazione ordinaria le mediane differiscono di meno di un millisecondo.
A ogni avvio si devono dimostrare i contratti e firmare il nucleo. Il p95
resta quindi sopra il traguardo dei 100 ms.

Il prefisso ottenuto dopo una cifra serve a elaborare la successiva. La CPU
scalare procede un passo alla volta e verifica la guardia prima di caricare
il byte, anche se il salto è prevedibile. Per passare a NEON, GPU o Neural
Engine bisognerebbe dimostrare che, combinando più blocchi, si segnala
ancora lo stesso primo errore.

## Quanto costa leggere una costante intera?

Abbiamo confrontato il lettore a coppie e [la scansione in TALE](../../compilatore/scorri.tale)
sullo stesso Apple M4 con macOS 27.3.1, Python 3.9.6 e Z3 5.5.0. Il carico
è descritto [qui sotto](#quanto-costa-leggere-due-cifre-insieme). Con due
costanti il sorgente occupa 272 byte, con 256 ne occupa 12 993. Su venti
campioni per versione riportiamo mediana e 95º percentile in millisecondi.
Abbiamo alternato l’ordine delle compilazioni e confrontato sia gli alberi
con il lettore iniziale sia gli eseguibili firmati delle due versioni.
Ogni eseguibile ha restituito l’estremo previsto con ingresso 1.

| Costanti | Fase | A coppie, mediana / p95 | Intera, mediana / p95 | Variazione della mediana |
| ---: | --- | ---: | ---: | ---: |
| 2 | Lettura a nucleo pronto | 0,312 / 0,578 | 0,163 / 0,207 | −47,7% |
| 2 | Modifica fino alla firma | 234,957 / 248,167 | 240,305 / 316,039 | +2,3% |
| 256 | Lettura a nucleo pronto | 24,229 / 31,699 | 5,858 / 7,015 | −75,8% |
| 256 | Modifica fino alla firma | 256,057 / 284,651 | 243,816 / 253,687 | −4,8% |

Con 256 costanti e lo zero della guardia il numero di richieste passa da
2561 a 257. Il nucleo legge i byte in sequenza sulla CPU scalare. A ogni
cifra usa il prefisso precedente e il segno. Il risparmio viene dagli scambi
in meno fra processi.

Con due costanti si passa da 21 richieste a 3. La lettura risparmia 0,149 ms
di mediana. Se misuri fino alla firma, il tempo complessivo per il programma
piccolo cresce. Ogni avvio richiede infatti anche di verificare, generare e
firmare il nucleo. Il p95 resta sopra l’obiettivo dei 100 ms.

## Quanto costa leggere due cifre insieme?

Su Apple M4 con macOS 27.3.1, Python 3.9.6 e Z3 5.5.0 abbiamo confrontato
il passo a una cifra con [il passo a due cifre](../../compilatore/accoppia.tale).
Ogni riga riporta la mediana e il 95º percentile in millisecondi su 20
esecuzioni per versione. La lettura comprende la costruzione dell’albero con
il nucleo già avviato. La compilazione comprende la scrittura del sorgente,
un nuovo processo `talec`, le prove, il riscontro, la firma e la pubblicazione.

| Costanti di 19 cifre | Fase | Una cifra, mediana / p95 | Due cifre, mediana / p95 | Riduzione della mediana |
| ---: | --- | ---: | ---: | ---: |
| 2 | Lettura | 0,402 / 0,671 | 0,274 / 0,320 | 31,7% |
| 2 | Compilazione | 245,229 / 265,245 | 242,173 / 265,884 | 1,2% |
| 256 | Lettura | 44,906 / 47,639 | 27,425 / 30,492 | 38,9% |
| 256 | Compilazione | 287,014 / 337,441 | 267,971 / 307,854 | 6,6% |

Per ripetere il carico, dichiara coppie di costanti `estremo0`, `estremo1` e
così via. Alla coppia di indice `i` a partire da zero assegna −2⁶³ + i e
2⁶³ − 1 − i. La funzione restituisce `estremo0` se `x >= 0` e `estremo1`
altrimenti e garantisce che il risultato sia uno dei due. Alterna la guardia
con `x < 0`. Dopo un giro di riscaldamento alterna anche l’ordine delle
versioni. Per ogni modifica abbiamo confrontato gli eseguibili firmati
byte per byte ed eseguito entrambi con ingresso 1.

Con 256 costanti le richieste scendono da 4865 a 2561, compreso lo zero
della guardia. Elaborando due cifre insieme, la CPU scalare ARM64 può
comunicare meno spesso con il processo chiamante. Il passo corrente
continua a dipendere dal prefisso precedente e a controllare il superamento
del limite. Per due costanti la differenza di tempo sulla compilazione
completa rientra nelle variazioni osservate.

Per ripetere il confronto sul programma completo usa il [metodo di
misura fino alla firma](prestazioni.md).
