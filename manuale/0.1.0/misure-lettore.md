<!-- SPDX-License-Identifier: Apache-2.0 -->

# Tempi del lettore e della costruzione delle espressioni

Segui due compilazioni dello stesso programma, una con i nuclei già pronti
e una con i nuclei da preparare. Confronta ogni coppia nelle condizioni
dichiarate nella prova. Il [lettore](lettore.md) prepara il testo e le
coordinate. La [costruzione delle espressioni](costruzione.md) determina
le precedenze e i figli. Le misure arrivano fino alla pubblicazione
dell’immagine quando comprendono l’intero ciclo di compilazione.

## Quanto costa far avanzare il lettore in TALE?

Su Apple M4 abbiamo isolato il passaggio a `ruoli`, `delimitatori`, `confini`
e [fasi](../../compilatore/fasi.tale). La base usa già l’arena e le richieste
native. Un processo nuovo parte con una cartella vuota. I canali pronti
riusano gli strumenti nella stessa sessione. In entrambi i casi il tempo
comprende la scrittura, la verifica del programma, il riscontro e la firma.
I due carichi sono `quadrato` e la funzione `scegli` con 24 casi descritti
nella [misura degli atomi](#quanto-costano-gli-atomi-e-i-nodi-impliciti-fino-alla-firma).
Entrambi percorrono i tre nuovi lotti. Il nastro dei confini si apre alla
prima lettura di un modulo composto.

| Sorgente | Condizione | Mediana prima → dopo (ms) | p95 prima → dopo (ms) |
|---|---|---:|---:|
| quadrato | Processo nuovo | 1 203,45 → 1 338,08 | 1 835,09 → 2 087,09 |
| 24 casi | Processo nuovo | 1 192,51 → 1 356,71 | 1 635,43 → 1 978,71 |
| quadrato | Canali pronti | 68,25 → 69,49 | 115,77 → 117,79 |
| 24 casi | Canali pronti | 69,10 → 74,53 | 76,56 → 104,06 |

Con altre prove in esecuzione, abbiamo alternato venti coppie per riga
dopo cinque coppie di riscaldamento. Il p95 è il diciannovesimo valore
ordinato. In questa serie la mediana al primo avvio sale dell’11,19% e
del 13,77%. Il carico concorrente limita la precisione della stima. Le cento
coppie, incluse quelle di riscaldamento, hanno prodotto file identici per
ciascuna variante. Abbiamo verificato le firme e gli esiti fuori tempo.

Il passo `fasi` usa quattro parole in ingresso e due in uscita. Le 490 righe
occupano 15 680 e 7 840 byte. Il processo di avvio esegue il lotto una volta.
Il codice ARM64 conserva i registri del profilo a lotti e passa i due interi
del risultato nella stessa riga. La scelta del ramo segue la parola corrente
e il livello del chiamante. Il lavoro sui nuclei indipendenti si sovrappone
sulla CPU. I trasferimenti e l’avvio di un secondo esecutore vettoriale
inciderebbero su poche centinaia di decisioni per sessione.

## Quanto si recupera all’avvio con un lotto per nucleo?

Abbiamo cronometrato dalla scrittura del sorgente alla pubblicazione
firmata, sullo stesso Apple M4 con Python 3.9.6. Il confronto usa tre copie
private dello stesso compilatore, tutte con la stessa [arena](../../compilatore/arena.tale).
La prima usa la lettura precedente al trasferimento degli atomi e dei nodi
impliciti. La seconda usa i due nuclei con richieste singole e riuso per
lettura. La terza costruisce le [due tabelle](costruzione.md#come-si-riusa-una-decisione-del-lettore)
e apre in anticipo i canali dei nodi e dell’arena.

| Sorgente | Avvio | Mediana precedente → singole → lotti (ms) | p95 precedente → singole → lotti (ms) |
|---|---|---:|---:|
| quadrato | Processo nuovo | 646,06 → 701,27 → 524,48 | 775,98 → 815,51 → 630,81 |
| 24 casi | Processo nuovo | 649,92 → 793,93 → 556,00 | 770,54 → 897,36 → 688,19 |
| quadrato | Canali pronti | 31,30 → 31,35 → 31,53 | 65,73 → 58,43 → 49,38 |
| 24 casi | Canali pronti | 48,87 → 49,03 → 44,94 | 82,93 → 81,68 → 71,67 |

Con un processo nuovo il p95 migliora del 22,65% e del 23,31% rispetto agli
scambi singoli. Rispetto al lettore precedente al trasferimento il guadagno
è del 18,71% e del 10,69%. Entro ciascuna terna a processo nuovo i lotti
battono le richieste singole 40 volte su 40 e il lettore precedente 38 volte
su 40. A canali pronti la mediana di `quadrato` cresce di 0,18 ms rispetto
agli scambi singoli. I lotti vincono 12 coppie su 20 per `quadrato` e 10 su
20 per i 24 casi. La dispersione impedisce di attribuire alle tabelle un
guadagno sistematico a caldo. I due p95 restano sotto 100 ms.

Abbiamo usato gli stessi due sorgenti descritti nella sezione successiva.
Per ogni riga abbiamo ruotato i sei ordini delle tre versioni, scartato
cinque terne e misurato venti terne. Il p95 è il diciannovesimo valore
ordinato. All’avvio della misura erano in esecuzione altre tre suite di prova.
Il confronto vale entro questa serie. Il processo nuovo ricostruisce tutti
i nuclei in una cartella vuota. A canali pronti si riusa `strumenti()` e si
ripetono le prove del programma a ogni modifica. Fuori dal cronometro, per
tutte le cento terne incluse quelle di riscaldamento, abbiamo controllato
le firme con `codesign --verify --strict`, i risultati e l’identità dei file
firmati a parità di sorgente.

Il comando affianca al lavoro sull’immagine di avvio fino a quattro lavori
per gli altri nuclei. I processi dei due lotti terminano appena hanno
restituito le risposte. Il codice ARM64, gli ingressi in pila, i registri
e le istruzioni per riga coincidono con quelli delle richieste singole.
Le 1134 decisioni occupano 18 144 byte in uscita e i sette schemi 448.
Il ciclo scalare riusa il protocollo su CPU. La piccola tabella e i percorsi
diversi fra ruoli rendono dominante il costo di preparare un altro esecutore
vettoriale o di trasferire i dati a GPU o Neural Engine.

Su 55 sorgenti ammessi le tre versioni hanno dato gli stessi alberi con
coordinate e lo stesso materiale di ingresso. Per i 38 programmi fra esempi
e varianti del carico abbiamo confrontato anche obblighi e immagini prima
della firma. Quattro variazioni di `esamina` hanno dato le stesse diagnosi.
Abbiamo duplicato un caso, superato il limite negativo di 64 bit, lasciato
un segno senza numero e troncato la somma del soggetto.

## Quanto costano gli atomi e i nodi impliciti fino alla firma?

Su Apple M4 abbiamo confrontato due copie isolate di `3de0c9c`. La seconda
aggiunge [atomi](../../compilatore/atomi.tale), [impliciti](../../compilatore/impliciti.tale)
e il collegamento al lettore. Il cronometro parte dalla scrittura del file e
si ferma dopo la pubblicazione firmata. Per ogni riga abbiamo alternato
l’ordine, scartato cinque coppie e misurato venti coppie. Il p95 è il
diciannovesimo tempo in ordine crescente.

| Sorgente | Preparazione | Mediana prima → dopo (ms) | p95 prima → dopo (ms) |
|---|---|---:|---:|
| quadrato | Processo nuovo | 420,75 → 467,14 | 474,16 → 547,28 |
| 24 casi | Processo nuovo | 444,03 → 548,20 | 533,80 → 640,32 |
| quadrato | Canali pronti | 29,14 → 29,07 | 29,74 → 29,97 |
| 24 casi | Canali pronti | 30,89 → 31,07 | 58,40 → 64,45 |

Con `./talec fonte.tale -o fonte` ogni processo ricostruisce, verifica e firma
anche i due nuovi nuclei. Con `strumenti()` aperto ogni modifica ripete prove,
generazione, riscontro e firma del programma. La mediana a canali aperti varia
meno dell’1%. Il costo cresce soprattutto al primo avvio.

In [quadrato](../../esempi/quadrato.tale) si alternano `lato * lato` e
`lato * lato + 0`. La funzione `scegli(indice: Intero)` garantisce un risultato
fra 0 e 24. Un `esamina` restituisce l’indice nei casi da 1 a 24 e zero
altrimenti. Solo il caso 19 alterna `19` e `19 + 0`. Fuori dal tempo misurato
abbiamo verificato le firme, l’identità dei file fra le due copie e gli esiti
per il lato 19 e per gli indici 0, 1, 19, 24 e 25.

Abbiamo poi isolato il costo degli scambi fra lettore e nuclei. Entrambe le
copie di questa seconda serie eseguono i due nuovi nuclei TALE. La prima
li prepara alla prima richiesta, invia ogni decisione e usa il selettore
ordinario per le riduzioni. La seconda anticipa la preparazione di `atomi`,
`impliciti` e `nodi`, usa il [canale breve e il riuso per lettura](costruzione.md#come-si-riusa-una-decisione-del-lettore).
La procedura è la stessa. I tempi di partenza diversi fra le due serie
richiedono di confrontare le copie entro ciascuna serie.

| Sorgente | Preparazione | Mediana diretta → ottimizzata (ms) | p95 diretto → ottimizzato (ms) |
|---|---|---:|---:|
| quadrato | Processo nuovo | 723,33 → 637,09 | 879,07 → 758,79 |
| 24 casi | Processo nuovo | 830,84 → 589,36 | 1 028,00 → 827,08 |
| quadrato | Canali pronti | 48,20 → 50,29 | 94,42 → 99,39 |
| 24 casi | Canali pronti | 33,20 → 31,94 | 64,03 → 50,82 |

Con 24 casi il lettore chiede una sola volta lo schema del confronto e
della scelta. A canali pronti il p95 scende di 13,21 ms su questo programma
e sale di 4,97 ms su `quadrato`. I due percorsi generano le stesse istruzioni
ARM64. Il collegamento dei figli dipende dalle decisioni del lettore e rimane
scalare sulla CPU.

## Quanto costa preparare le precedenze?

Con [quadrato](../../esempi/quadrato.tale) abbiamo misurato la preparazione
del [lotto degli operatori](../../compilatore/precedenza.tale). In sei avvii
strumentati, la mediana della costruzione dell’immagine con riscontro era
1,29 ms. La dimostrazione richiedeva 45,64 ms in parallelo. La pubblicazione
con firma e controllo richiedeva 48,91 ms. L’apertura del canale durava
2,83 ms e lo scambio fino alla prima risposta completa altri 33,78 ms.
Queste durate si sovrappongono a quelle del lettore di avvio.

Ora il compilatore esegue il lotto appena ha verificato e firmato `precedenza`,
mentre prepara il lettore. La lettura del modulo attende la tabella completa.
Anche i nuclei con una sola funzione usano [un processo Z3 con contesti
separati](obblighi.md#quando-due-controlli-possono-condividere-una-risposta).
La stessa scelta vale per la compilazione nativa di una funzione isolata
senza scansione, catena o ricorsione sospesa.
Il comando carica l’interprete e gli strumenti di confronto dei lotti solo
quando l’operazione li richiede.

Su Apple M4 arm64, macOS 27.3.1 e Python 3.9.6 abbiamo confrontato due copie
isolate che differiscono solo in `comando.py` e `dimostra.py`. Entrambe calcolano
in TALE la precedenza e il livello minimo a destra. A ogni scrittura il corpo
alterna `lato * lato` e `lato * lato + 0` con lo stesso contratto. Il tempo
comprende la scrittura e termina alla pubblicazione firmata. Per ogni serie
abbiamo scartato cinque coppie e alternato l’ordine per 30 coppie misurate.
Il p95 è il ventinovesimo valore in ordine crescente.

| Serie | Mediana processo nuovo (ms) | p95 processo nuovo (ms) | Mediana canali pronti (ms) | p95 canali pronti (ms) |
|---|---:|---:|---:|---:|
| 1 | 441,49 → 391,07 | 721,00 → 669,53 | 62,89 → 53,27 | 92,66 → 72,95 |
| 2 | 360,27 → 327,57 | 426,66 → 397,99 | 54,99 → 43,42 | 106,85 → 87,98 |
| 3 | 347,22 → 328,94 | 387,17 → 374,82 | 56,30 → 40,21 | 74,89 → 80,08 |

Con processo nuovo ogni comando ricostruisce anche i nuclei. A canali pronti
ogni processo mantiene aperto `strumenti()` e riusa la tabella delle precedenze.
Il canale di `precedenza` si chiude appena termina lo scambio iniziale.
Ogni modifica ripete lettura, prova, generazione, riscontro e firma.
Fuori dal tempo misurato abbiamo controllato ogni firma
con `codesign --verify --strict` e il risultato 361 per il lato 19. I file
firmati coincidono byte per byte per ogni coppia. Abbiamo confrontato anche
gli alberi e gli obblighi dei moduli del compilatore e delle due versioni di
`quadrato`. Coincidono anche le immagini prima della firma per `quadrato` e
`precedenza`. Le modifiche riguardano il comando e la verifica. Il generatore
usa lo stesso percorso ARM64 e le stesse istruzioni per la stessa variante.

Nella terza serie a canali pronti il p95 aumenta di 5,19 ms. Il peggiore
dei tre p95 scende da 106,85 a 87,98 ms. Il risultato riguarda questa
funzione su una macchina locale. La dispersione fra le serie richiede altre
misure per valutare carichi più ampi e l’obiettivo generale di 100 ms.

## Quanto si risparmia alla prima compilazione Unicode?

Abbiamo ripetuto il [carico di otto funzioni](#quanto-costa-il-ciclo-nfc-fino-alla-firma)
sullo stesso Apple M4 con 20 coppie alternate per grafia e modalità, dopo
una coppia di riscaldamento. Il cronometro include la scrittura del sorgente
e termina alla pubblicazione firmata. Il p95 è il diciannovesimo valore
in ordine crescente. Per ogni avvio nuovo il comando
`./talec scegli.tale -o scegli` ricostruisce, dimostra, riscontra e firma
i nuclei richiesti in una cartella temporanea vuota. La seconda serie tiene
aperti i canali in `strumenti(anticipa_unicode=True)` per tutta la sessione.

| Avvio | Grafia | Mediana prima → dopo (ms) | Guadagno | p95 prima → dopo (ms) | Guadagno |
|---|---|---:|---:|---:|---:|
| Nuovo | ASCII | 630,85 → 415,69 | 34,11% | 699,25 → 468,61 | 32,98% |
| Nuovo | NFC | 937,04 → 591,18 | 36,91% | 1 179,92 → 656,44 | 44,37% |
| Nuovo | NFD | 1 241,95 → 583,92 | 52,98% | 1 373,90 → 641,79 | 53,29% |
| Già avviato | ASCII | 290,52 → 109,47 | 62,32% | 375,13 → 166,72 | 55,56% |
| Già avviato | NFC | 283,01 → 104,13 | 63,21% | 324,78 → 125,11 | 61,48% |
| Già avviato | NFD | 279,00 → 107,26 | 61,55% | 304,94 → 123,44 | 59,52% |

Le copie partono dalla stessa revisione con il ciclo NFC già attivo.
Il confronto isola i cambi a `comando`, `unicode`, `dimostra`, `registri`,
`macchina` e `riscontro` dalle modifiche concorrenti alla lingua. Il carico
ripete sia tratti Unicode sia formule di confronto. L’ASCII misura quanto
incidono le ottimizzazioni comuni. Con processo nuovo la distanza fra NFD e
NFC scende da 304,91 ms a −7,26 ms. Le misure sono troppo disperse per
ordinare con sicurezza le due grafie dopo la modifica. Il p95 incrementale
rimane sopra la soglia di 100 ms.

Il lettore invia al [nastro UTF-8](../../tale/unicode.py) una volta ciascun
tratto multibyte distinto. In NFD, la base e l’accento grave senza ulteriori
segni passano direttamente per il contratto di `unicode`. Un gruppo con
più segni, una base che richiede espansione o un ordine da correggere può
richiedere altre immagini. Le [prove differenziali](../../prove/test_equivalenza_unicode.py)
controllano anche il percorso generale. Su questo carico le celle di quattro
interi occupano 32 byte ciascuna. Ridurre il loro numero elimina trasferimenti
e istruzioni ARM64. Il ciclo dipende dalla posizione appena letta. La CPU
gestisce direttamente le decisioni e i canali, senza trasferire i dati a GPU
o Neural Engine.

La preparazione dei nuclei riutilizza il processo Z3 con contesti indipendenti.
La prova dei campi del lotto Unicode con 17 ingressi e nove uscite richiede
una mediana di 61,3 ms contro 175,3 ms in dieci coppie a processi alternati.
Sul programma di prova si condividono anche le
[domande identiche](obblighi.md#quando-due-controlli-possono-condividere-una-risposta)
fra funzioni. Ogni obbligo rimane nel piano. La nuova lettura, la dimostrazione,
l’emissione dell’immagine, il riscontro e la firma finale si ripetono per
ogni modifica.

A cronometro fermo abbiamo verificato le firme e confrontato tutti i byte
degli eseguibili per la stessa scelta fra versioni e grafie. In tutte le 126
coppie, comprese quelle di riscaldamento, con gli argomenti 7 e 3 i due
confronti hanno restituito rispettivamente 7 e 3. Con compilatore avviato
coincidono anche alberi, piani di prova e immagini prima della firma. I valori
delle serie storiche seguenti provengono da esecuzioni distinte.

## Quanto costa il ciclo NFC fino alla firma?

Su Apple M4, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0 abbiamo confrontato la
vista Unicode precedente con il [decodificatore](../../compilatore/utf8.tale)
e i tre passi di normalizzazione sul nastro. Le due copie isolate differiscono
solo nei sorgenti di questi passi, nel profilo nativo e nella loro integrazione.
Per ogni grafia e modalità abbiamo scartato una coppia di riscaldamento e
alternato l’ordine delle due versioni per 20 coppie. Il p95 è il diciannovesimo
tempo in ordine crescente.

Il sorgente contiene otto funzioni con 24 assegnazioni ciascuna. A ogni giro
cambiano il numero nei commenti e il confronto fra due interi (`>=` o `<`).
In ASCII occupa 36 105 o 35 913 byte. Le 1 176 occorrenze di `à` aggiungono
1 176 byte in NFC e 2 352 in NFD rispetto alla variante con `a`.

| Avvio | Grafia | Mediana prima → dopo (ms) | Variazione | p95 prima → dopo (ms) | Variazione |
|---|---|---:|---:|---:|---:|
| Nuovo | ASCII | 494,39 → 502,86 | +1,71% | 505,60 → 550,39 | +8,86% |
| Nuovo | NFC | 594,34 → 719,37 | +21,04% | 611,87 → 774,89 | +26,64% |
| Nuovo | NFD | 590,93 → 981,35 | +66,07% | 615,66 → 1 021,44 | +65,91% |
| Già avviato | ASCII | 232,07 → 230,12 | −0,84% | 239,80 → 255,54 | +6,56% |
| Già avviato | NFC | 241,18 → 235,66 | −2,29% | 244,52 → 264,90 | +8,33% |
| Già avviato | NFD | 242,90 → 239,05 | −1,58% | 245,33 → 263,89 | +7,56% |

Il cronometro parte dalla scrittura del sorgente e termina dopo la firma.
Ogni processo nuovo esegue `./talec scegli.tale -o scegli`, inclusi i controlli
e le firme dei nuclei necessari. La seconda misura tiene aperti i canali di
`strumenti(anticipa_unicode=True)` in ciascuna versione. Ripete lettura,
dimostrazione, generazione, riscontro e pubblicazione a ogni modifica.
Abbiamo confrontato anche alberi, obblighi e immagini prima della firma in
questa modalità. A cronometro fermo abbiamo controllato le firme, l’identità
dei binari per la stessa scelta fra versioni e grafie e i risultati 7 e 3
con gli argomenti 7 e 3.

Con i nuclei già pronti il risparmio mediano è di 5,52 ms su NFC e 3,85 ms
su NFD. L’aumento del p95 in tutte le serie lascia aperto l’obiettivo di
100 ms. Con un processo nuovo la grafia decomposta richiede anche il nucleo
di composizione. Il costo iniziale si ripete a ogni comando.

## Quanto cambia il tempo fino alla firma con la vista Unicode in TALE?

Su Apple M4, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0 abbiamo isolato due
copie del compilatore. Entrambe partono dalla stessa versione del lettore
con coordinate. La seconda usa il [passo Unicode](../../compilatore/unicode.tale)
e sovrappone i controlli indipendenti. Le modifiche concorrenti alle firme
miste e alla ricorsione restano fuori dalle due copie.

Per ogni grafia abbiamo scartato una coppia di riscaldamento e alternato
l’ordine dei comandi per 20 coppie. Il tempo inizia con la scrittura del
sorgente e termina al ritorno di `./talec scegli.tale -o scegli` in un processo
nuovo. Comprende dimostrazioni, riscontro ARM64, firme dei nuclei necessari
e firma del programma. Dopo ogni coppia abbiamo verificato le firme con
`codesign --verify`, confrontato i byte e provato gli argomenti 7 e 3.
Le due varianti restituiscono rispettivamente 7 e 3. La stessa scelta produce
il medesimo eseguibile firmato in entrambe le versioni e nelle tre grafie.

Otto funzioni con 24 legami ciascuna confrontano `quantità >= limite` oppure
`quantità < limite`. Ogni legame ha un commento. Con `>=` le dimensioni sono
36 105 byte in ASCII, 37 281 in NFC e 38 457 in NFD. Con `<` si risparmiano
192 byte. Per ASCII sostituiamo `à` con `a`. Il p95 è il secondo valore più alto.

| Sorgente | Mediana prima → dopo (ms) | Variazione | p95 prima → dopo (ms) | Variazione |
| --- | ---: | ---: | ---: | ---: |
| ASCII | 551,74 → 464,53 | −15,81% | 559,90 → 500,56 | −10,60% |
| NFC | 553,05 → 541,47 | −2,10% | 565,91 → 556,54 | −1,65% |
| NFD | 551,98 → 542,57 | −1,70% | 561,96 → 561,93 | −0,01% |

Il percorso ASCII evita il nuovo canale, quindi il suo risparmio viene
dalla sovrapposizione delle prove e del riscontro. Su Unicode il secondo
nucleo richiede anche costruzione, firma e trasferimenti. Il beneficio
mediano residuo è di 11,58 ms in NFC e 9,41 ms in NFD. Al p95 in NFD la
differenza di 0,03 ms è trascurabile. L’obiettivo di 100 ms al p95 resta aperto.
Il riscontro dei blocchi, delle chiamate e del lotto usa processi Z3
indipendenti. Il piano conserva l’ordine delle formule. Un esito inconcluso o falso
impedisce la firma.

## Quanto costa calcolare le coordinate in TALE?

Abbiamo confrontato il lettore a intervalli con lo stesso lettore che riceve
anche [riga e colonna](obblighi.md#come-si-contano-righe-e-colonne). Su Apple M4
abbiamo isolato le modifiche alla scansione in due copie del compilatore.
Per ciascun carico abbiamo alternato l'ordine per 20 coppie dopo il riscaldamento.
Otto funzioni con 24 legami ciascuna confrontano `quantità >= limite` oppure
`quantità < limite`. Ogni legame ha un commento. Variamo la grafia di `à`
fra composta (NFC), separata (NFD) e semplice `a` (ASCII). Con `>=` i file
occupano rispettivamente 37 281, 38 457 e 36 105 byte.

La lettura parte dai byte e termina con l'albero tipato a compilatore pronto.
La misura fino alla firma comprende la scrittura, un nuovo processo
`./talec scegli.tale -o scegli`, le dimostrazioni, il riscontro e la firma.
Per ciascuna variante le due versioni hanno prodotto eseguibili firmati
identici. Con gli argomenti 7 e 3 abbiamo verificato anche i risultati 7 e 3.

| Percorso | Grafia | Mediana prima → dopo (ms) | Variazione | 95º percentile prima → dopo (ms) |
| --- | --- | ---: | ---: | ---: |
| Lettura | NFC | 19,23 → 12,88 | −33,03% | 19,88 → 16,42 |
| Lettura | NFD | 19,80 → 14,26 | −27,98% | 21,01 → 21,60 |
| Lettura | ASCII | 10,58 → 11,33 | +7,07% | 10,98 → 15,62 |
| Modifica fino alla firma | NFC | 504,26 → 556,15 | +10,29% | 561,16 → 598,74 |
| Modifica fino alla firma | NFD | 495,98 → 551,21 | +11,14% | 555,59 → 560,52 |
| Modifica fino alla firma | ASCII | 506,05 → 551,75 | +9,03% | 606,67 → 644,71 |

La singola richiesta per 3 665 unità riceve 35 060 byte contro 20 392.
Riutilizzando la risposta, la mediana del solo lessico scende da 8,34 a
1,20 ms in NFC, da 8,45 a 1,28 ms in NFD e da 1,28 a 1,10 ms in ASCII.
Sul testo ASCII il risparmio di 0,18 ms non copre il lavoro aggiuntivo della
scansione e del trasferimento. A ogni nuovo processo si verificano anche le
formule per i contatori e la scrittura dei campi ARM64. Su tutti e tre i
carichi il tempo fino alla firma cresce.

## Quanto si guadagna leggendo spazi, commenti e operatori in TALE?

Su Apple M4 abbiamo isolato due copie del compilatore. La prima usa il
lettore a intervalli con parole chiave e la seconda la [scansione con
separatori](../../compilatore/avvio.tale). Le modifiche concorrenti alla
ricorsione sono escluse da entrambe. Il carico contiene otto funzioni
con 24 legami ciascuna. In una variante ciascuno dei 192 legami usa
`se testa >= coda e testa != coda`, nell’altra sostituiamo `>=` con `<`.
Confrontiamo il sorgente senza commenti e lo stesso testo con un commento
finale per legame. Per esempio `// Ramo 3 nel modulo: se coda <= testa o testa == coda, controlla il prefisso.`

Dopo una coppia di riscaldamento abbiamo alternato l'ordine per 20 coppie
per carico. Il lettore pronto va dai byte all'albero tipato. La modifica fino
alla firma comprende la scrittura, l'avvio di un nuovo `talec`, le dimostrazioni,
la generazione, il riscontro e la firma. I valori sono **mediana / p95 in
millisecondi**. Il p95 è il secondo tempo più alto. L'albero, i byte prima
della firma e i programmi firmati coincidono. Con gli argomenti `7 3`
otteniamo 7 oppure 3 su entrambe le versioni.

| Misura | Intervalli e parole | Separazione TALE | Mediana | p95 |
| --- | ---: | ---: | ---: | ---: |
| Lettura con commenti | 9,570 / 9,740 | 9,056 / 9,440 | −5,37% | −3,08% |
| Lettura senza commenti | 9,447 / 9,829 | 9,109 / 9,503 | −3,57% | −3,32% |
| Modifica fino alla firma con commenti | 541,923 / 595,238 | 553,382 / 609,500 | +2,11% | +2,40% |
| Modifica fino alla firma senza commenti | 545,626 / 578,755 | 543,448 / 588,712 | −0,40% | +1,72% |

Il nucleo pronto risparmia fra 0,34 e 0,51 ms sul passaggio all'albero.
Il p95 fino alla firma aumenta su entrambi i carichi e supera l'obiettivo
di 100 ms. La variante con `>=` riceve ora 20 392 byte in una sola risposta
per entrambi i carichi, compresa l'intestazione. Prima ne riceveva 21 224
con commenti e 8 936 senza. Anche i segni occupano spazio nel canale.
Le due varianti con `>=` inviano rispettivamente 31 969 e 16 497 byte
di sorgente, oltre ai quattro byte di intestazione.

Il [passo](../../compilatore/separa.tale) usa registri interi della CPU.
Il primo confronto decide se leggere un altro byte. Un salto evita la
lettura oltre la fine e il ramo dei commenti valuta solo il confine LF.
La coppia di confronto è lunga al massimo due byte. NEON richiederebbe una
coda scalare e il recupero del primo separatore. Il passo successivo dipende
dal byte rifiutato, quindi distribuire blocchi fra thread, GPU o Neural Engine
richiederebbe ricomporre i commenti, le coppie e i nomi a cavallo dei confini.
La prova dei quattro moduli privati può invece procedere su CPU in parallelo.

## Quanto costa riconoscere una parola durante la lettura del nome?

Su Apple M4 abbiamo confrontato due copie isolate della stessa versione del
compilatore con e senza il [dizionario di TALE](../../compilatore/avvio.tale).
Le modifiche contemporanee alla ricorsione sono escluse da entrambe le copie.
Ogni variante legge lo stesso programma in otto funzioni. Nel primo carico
ciascuna funzione contiene 32 legami del tipo
`sia dato1 = se testa >= coda { dato0 } altrimenti { coda }`. Nel secondo
ciascuna contiene 128 legami fra nomi e una sola scelta finale. A ogni coppia
cambiamo `>=` in `<` o viceversa e invertiamo l'ordine dei compilatori.

Dopo il riscaldamento misuriamo 20 coppie per carico su macOS 27.3.1,
Python 3.9.6 e Z3 5.5.0. La lettura va dai byte del documento all'albero
tipato con il nucleo pronto. La misura fino alla firma parte dalla scrittura
del sorgente, apre un nuovo `talec`, dimostra i contratti, rilegge l'immagine
e firma. A parte controlliamo gli alberi, il testo macchina prima della firma,
l'identità degli eseguibili firmati e i risultati 7 e 3 con gli argomenti
`7 3`. La tabella riporta la mediana e il secondo tempo più alto in millisecondi.

| Carico | Intervalli | Codici TALE | Mediana | p95 |
| --- | ---: | ---: | ---: | ---: |
| Lettura di 256 scelte | 9,816 / 10,642 | 8,761 / 9,258 | −10,75% | −13,00% |
| Lettura di 1 024 legami | 6,119 / 6,256 | 5,131 / 5,346 | −16,14% | −14,55% |
| Modifica fino alla firma, 256 scelte | 497,091 / 543,742 | 541,640 / 559,363 | +8,96% | +2,87% |
| Modifica fino alla firma, 1 024 legami | 460,782 / 502,986 | 494,509 / 503,995 | +7,32% | +0,20% |

Il nucleo già avviato risparmia circa un millisecondo per documento.
Con un nuovo processo il costo delle prove e della costruzione del nucleo
si ripete per ogni compilazione. Il tempo fino alla firma cresce in entrambi
i casi. Il p95 rimane sopra l'obiettivo di 100 ms.

Per i due carichi restano una richiesta e rispettivamente 8 680 e 12 936
byte di risposta, intestazione compresa. Un codice con posizione occupa
quanto i due estremi del nome. Nel lettore ASCII il codice evita di copiare
la grafia e di ricercarla fra le riservate. Il nuovo lettore usa anche
l'indice per byte e consuma direttamente i segni adiacenti ai nomi.
Il confronto misura insieme queste modifiche al lessico.

L'immagine di avvio prima della firma cresce da 32 a 96 KiB. I 64 KiB
aggiuntivi permettono una sola lettura indicizzata per byte consumato.
La riga successiva dipende dalla precedente. Su questo carico scalare una
tabella residente e uno stato in registro evitano il confronto parallelo con
47 grafie di lunghezza diversa. Il separatore decide quando emettere il
codice. Un confronto vettoriale su più byte richiederebbe protezioni di fine
vista e una seconda gestione del separatore. CPU e nucleo comunicano una
sola volta per file, senza trasferire la tabella a GPU o Neural Engine.

Per seguire la quantità di dati scambiati fra il nucleo e il compilatore
passa alle [misure della scansione](misure-scansione.md).
