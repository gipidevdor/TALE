# Nucleo semantico, TALE-0 e RI generale

Vettori candidati delle PNT-0361…0411, tutte in stato **Bozza**.

`fibonacci-10.tale` usa esclusivamente dichiarazioni `funzione`, valori interi,
applicazioni, uguaglianza, alternativa non stretta, somma e sottrazione
controllata. La funzione principale attraversa inoltre una chiamata a due
argomenti, così da verificare che la parte posteriore non dipenda dalla sola
firma ricorsiva unaria. La verifica produce in `build/`:

- `nucleo-fibonacci-55.tale0.json`: significato sorgente tipato e risolto;
- `nucleo-fibonacci-55.rig1.json`: calcolo eseguibile a blocchi;
- `nucleo-fibonacci-55.codice.bin`: istruzioni AArch64;
- `nucleo-fibonacci-55.talo`: oggetto validato;
- `nucleo-fibonacci-55.macho.pre`: eseguibile prima della firma.

`fattoriale-5.tale` aggiunge una riduzione ricorsiva moltiplicativa. Produce gli
artefatti omonimi `nucleo-fattoriale-120.*`, una RIG1 da 253 byte, un TALO da
495 byte e `MUL X0, X1, X0`; l'eseguibile firmato termina con 120.

[`selezione-con-unione.tale`](selezione-con-unione.tale) attraversa entrambi i
rami di una selezione, trasferisce il risultato a un parametro `Intero` del
blocco `unione` e produce 42. La RIG1 misura 245 byte e il TALO 478 byte.

[`prodotto-binario-ri.json`](prodotto-binario-ri.json) è il primo vettore
direttamente espresso nella RI generale: costruisce `(20, 22)`, proietta le due
componenti e produce 42. La RIG1 misura 95 byte e il TALO 316 byte. Non propone
da solo una grafia TALE o una forma TALE-0 per il prodotto.

[`prodotto-binario.tale`](prodotto-binario.tale) riusa invece la coppia
letterale e l'accesso totalizzato di PNT-0323 nel sottoinsieme statico di
PNT-0371. Il confine conserva prodotto, indice e ripiego nella TALE-0 centrale,
quindi specializza l'accesso nella RIG1 da 80 byte e nel TALO da 292 byte; il
Mach-O prodotto termina con 42. Indice dinamico, indice statico fuori dominio e
ripiego non letterale restano fuori da questo profilo ristretto.
PNT-0372 usa inoltre [`../dati/secondo.tale`](../dati/secondo.tale) per provare
lo stesso prodotto interamente nella catena Seed: `T0D1` da 119 byte, `T0Z1`
da 76 byte, RIG1 da 80 byte, TALO da 292 byte e Mach-O con uscita 42.
PNT-0377 produce direttamente la stessa T0Z1 dal sorgente, lasciando T0D1 al
solo oracolo di migrazione byte-identico.
PNT-0373 usa [`../aggregati/accesso-diretto.tale`](../aggregati/accesso-diretto.tale):
il vettore binario nominato attraversa T0A1 da 159 byte, viene normalizzato
nello stesso prodotto T0Z1/RIG1 e termina con 42. Arità uno e tre, indice
calcolato, più legami e uso ripetuto restano fuori dal profilo monouso.
PNT-0376 produce direttamente dal sorgente la stessa T0Z1 da 76 byte: T0A1
resta soltanto nell'oracolo di migrazione byte-identico.
PNT-0374 usa [`../aggregati/riuso-binario.tale`](../aggregati/riuso-binario.tale):
due accessi complementari conservano un legame composto T0Z1 da 130 byte e
producono una RIG1 da 95 byte con una sola costruzione, due proiezioni, TALO da
316 byte e Mach-O con uscita 42. PNT-0375 produce la stessa T0Z1 direttamente
dal sorgente, senza documento T0A1; il percorso migrato resta un oracolo
byte-identico. Indici ripetuti e più di due usi restano fuori.

PNT-0378 usa [`../aggregati/calcolo-binario.tale`](../aggregati/calcolo-binario.tale):
`vettore(40 più 2, 10 per 2)` conserva entrambi i calcoli nella T0Z1 da 108
byte, li valuta in ordine nella RIG1 da 108 byte e produce un TALO da 340 byte.
Il Mach-O termina con 42. Il frontend diretto usa un seedbc transitorio da
43.128 byte dopo la validazione condivisa PNT-0390 e non estende il descrittore
storico T0A1.

PNT-0379 usa [`../aggregati/calcolo-con-legame.tale`](../aggregati/calcolo-con-legame.tale):
il legame `base` è inizializzato una sola volta, quindi il medesimo valore
virtuale alimenta `base più 22` e `base per 1`. Il percorso diretto produce
T0Z1 da 124 byte, RIG1 da 102 byte, TALO da 332 byte e Mach-O con uscita 42;
il seedbc transitorio misura 46.456 byte. Nessun costrutto viene aggiunto a
TALE-Seed.

PNT-0380 usa [`../aggregati/calcolo-con-due-legami.tale`](../aggregati/calcolo-con-due-legami.tale):
`scarto` legge `base` nel proprio inizializzatore e le componenti leggono
entrambi i valori. Il percorso diretto produce T0Z1 da 156 byte, RIG1 da 110
byte, TALO da 348 byte e Mach-O con uscita 42; il seedbc transitorio misura
46.624 byte. I due legami sono annidati e poi eliminati in valori virtuali,
senza aggiungere costrutti a TALE-Seed.

PNT-0381 usa [`../aggregati/calcolo-con-parametro.tale`](../aggregati/calcolo-con-parametro.tale):
`calcola` riceve `base`, inizializza `scarto` una sola volta e usa entrambi nel
vettore prima di restituire la componente selezionata a `principale`. Il
percorso diretto produce T0Z1 da 169 byte, RIG1 da 151 byte, TALO da 420 byte e
Mach-O con uscita 42; il seedbc transitorio misura 63.986 byte dopo la
validazione condivisa PNT-0390.
Parametro e
locale conservano indici distinti e l'arità della chiamata è verificata prima
dell'abbassamento.

PNT-0382 usa [`../aggregati/calcolo-con-due-parametri.tale`](../aggregati/calcolo-con-due-parametri.tale):
`calcola(17, 8)` deriva `totale`, combina `totale più base` con `incremento` e
restituisce 42. Il percorso diretto produce T0Z1 da 191 byte, RIG1 da 159 byte,
TALO da 436 byte e Mach-O con uscita 42; il seedbc transitorio misura 64.137
byte dopo PNT-0390. Le due ricezioni parametriche e i due argomenti restano distinti e
ordinati fino all'ABI.

PNT-0383 usa [`../aggregati/calcolo-composto.tale`](../aggregati/calcolo-composto.tale):
`calcola(17, 7)` produce 41 e `incrementa` riceve esattamente quel risultato,
producendo 42. Il percorso diretto produce T0Z1 da 257 byte, RIG1 da 231 byte,
TALO da 559 byte e Mach-O con uscita 42; il seedbc transitorio misura 64.540
byte dopo PNT-0390. La RIG1 conserva una chiamata binaria seguita dalla chiamata unaria che
usa il valore virtuale appena prodotto.

PNT-0384 usa [`../aggregati/calcolo-composto-nominato.tale`](../aggregati/calcolo-composto-nominato.tale):
`incrementa(calcola(8, 4))` produce 21 una sola volta, inizializza `risultato` e
le due letture del legame producono 42. Il percorso diretto produce T0Z1 da 289
byte, RIG1 da 239 byte, TALO da 575 byte e Mach-O con uscita 42; il seedbc
transitorio misura 64.744 byte dopo PNT-0390. La RIG1 contiene due chiamate, poi una somma i
cui operandi coincidono con il solo valore virtuale della chiamata esterna.

PNT-0385 usa [`../aggregati/due-risultati-calcolati.tale`](../aggregati/due-risultati-calcolati.tale):
`incrementa(9)` e `incrementa(21)` producono 10 e 22, conservati rispettivamente
nelle posizioni zero e uno di `calcola`; l'inversione produrrebbe 54 anziché
42. Il percorso diretto produce T0Z1 da 269 byte, RIG1 da 240 byte, TALO da
567 byte e Mach-O con uscita 42; il seedbc transitorio misura 64.588 byte. La
RIG1 contiene due chiamate unarie distinte seguite dalla chiamata binaria che
usa entrambi i valori virtuali nell'ordine sorgente.

PNT-0386 usa [`../aggregati/due-risultati-calcolati-nominati.tale`](../aggregati/due-risultati-calcolati-nominati.tale):
gli stessi risultati 10 e 22 inizializzano prima i legami distinti `primo` e
`secondo`, poi alimentano `calcola` nello stesso ordine. Il percorso diretto
produce T0Z1 da 301 byte e la stessa RIG1 da 240 byte di PNT-0385, TALO da 567
byte e Mach-O con uscita 42; il seedbc transitorio misura 64.836 byte, con 700
byte di margine sul limite Seed.

PNT-0387 usa [`../aggregati/due-produttori-distinti-nominati.tale`](../aggregati/due-produttori-distinti-nominati.tale):
`incrementa(9)` e `raddoppia(11)` inizializzano i due legami con 10 e 22. I
record delle procedure e le destinazioni uno e due restano separati in T0Z1 da
354 byte e RIG1 da 302 byte; il TALO misura 681 byte e il Mach-O termina con
42. Il seedbc transitorio dedicato misura 55.167 byte, con 10.369 byte di
margine, e non aumenta i prodotti transitori precedenti.

PNT-0388 usa [`../aggregati/riuso-risultato-fra-procedure.tale`](../aggregati/riuso-risultato-fra-procedure.tale):
`incrementa(12)` inizializza `primo`; lo stesso riferimento alimenta
`aumenta(primo)` e `calcola(primo, secondo)`. Il percorso diretto produce T0Z1
da 352 byte, RIG1 da 294 byte e TALO da 671 byte; il Mach-O termina con 42.
Il seedbc transitorio dedicato misura 56.272 byte, con 9.264 byte di margine.

PNT-0389 usa [`../aggregati/ricomposizione-due-consumatori.tale`](../aggregati/ricomposizione-due-consumatori.tale):
`incrementa(8)` inizializza `origine`, che alimenta sia `aumenta` sia
`raddoppia`; i risultati 12 e 18 vengono ricomposti in ordine da `calcola`.
Il percorso diretto produce T0Z1 da 433 byte, RIG1 da 365 byte e TALO da 793
byte; il Mach-O termina con 42. Il seedbc transitorio dedicato misura 57.725
byte, con 7.811 byte di margine.

PNT-0390 usa
[`ventaglio-condizionale-due-consumatori.tale`](ventaglio-condizionale-due-consumatori.tale):
`incrementa(20)` produce 21 e `scegli` lo consegna a uno solo fra `aumenta` e
`raddoppia`; il selettore uno produce 42, quello zero 24. PNT-0391 rende
monostadio il tratto anteriore: il frontend da 52.936 byte riceve il sorgente
e produce direttamente T0Z1 da 337 byte; T0K1 da 620 byte resta soltanto
oracolo storico. La RIG1 misura 438 byte e il TALO 816 byte. I
quattro blocchi della scelta usano due letture locali dell'indice formale zero
e un parametro di unione. La macchina Seed attraversa quattro trasformazioni
separate da 52.936, 14.546, 25.407 e 8.080 byte fino al Mach-O da 20.480 byte
con uscita 42.

PNT-0392 usa
[`risultato-errore-interprocedurale.tale`](risultato-errore-interprocedurale.tale):
`tenta` costruisce `errore(7)`, `inoltra` conserva il risultato composto e
`principale` lo gestisce con `recupera(..., 42)`. Il percorso diretto produce
T0Z1 da 116 byte, RIG1 da 216 byte e TALO da 506 byte; i quattro stadi Seed
misurano 20.667/2.354/31.967/6.840 byte e il Mach-O termina con 42. La variante
`successo(24)` conserva lo stesso dimensionamento dei tre formati e termina con
24. Firme e chiamate mantengono `Somma[Intero,Intero]`; l'ABI usa `X0` per la
variante e `X1` per il contenuto.

PNT-0393 usa
[`risultato-locale-interprocedurale.tale`](risultato-locale-interprocedurale.tale):
`principale` conserva `inoltra()` nel legame immutabile
`esito: RisultatoIntero` e passa il riferimento a `recupera`. La T0Z1 da 132
byte rende osservabili legame, tipo, indice e riferimento; l'abbassamento
associa il nome allo stesso valore virtuale della chiamata e produce la medesima
RIG1/TALO da 216/506 byte di PNT-0392. I quattro stadi Seed misurano
21.359/2.829/31.967/6.840 byte; canone e variante terminano rispettivamente con
42 e 24.

PNT-0394 usa
[`parametro-risultato-interprocedurale.tale`](parametro-risultato-interprocedurale.tale):
`principale` passa il legame risultato a `gestisce(esito:
RisultatoIntero)`. T0Z1/RIG1/TALO misurano 179/272/619 byte; il backend
trasporta variante e contenuto in `X0`/`X1`, li ricompone nel parametro somma
e produce un Mach-O da 20.480 byte con uscite 42 e 24. I quattro stadi Seed
misurano 22.535/3.972/32.198/7.292 byte.

PNT-0395 usa
[`ripiego-parametro-risultato-interprocedurale.tale`](ripiego-parametro-risultato-interprocedurale.tale):
`gestisce` riceve `RisultatoIntero` seguito da `ripiego: Intero` e restituisce
`recupera(esito, ripiego)`. T0Z1/RIG1/TALO misurano 198/280/635 byte; l'ABI
dispone variante, contenuto e ripiego in `X0`/`X1`/`X2`. I quattro stadi Seed
misurano 22.882/4.170/32.230/7.356 byte e le varianti native producono 42, 24
e 37.

PNT-0396 usa
[`ripiego-calcolato-parametro-risultato-interprocedurale.tale`](ripiego-calcolato-parametro-risultato-interprocedurale.tale):
`gestisce` riceve `RisultatoIntero`, `base: Intero` e `incremento: Intero` e
restituisce `recupera(esito, base più incremento)`. T0Z1/RIG1/TALO misurano
233/302/675 byte; l'ABI dispone variante, contenuto, base e incremento in
`X0`/`X1`/`X2`/`X3`. I quattro stadi Seed misurano
23.484/4.596/32.318/7.516 byte e le varianti native producono 42, 24 e 37.

PNT-0397 usa
[`ripiego-locale-calcolato-parametro-risultato-interprocedurale.tale`](ripiego-locale-calcolato-parametro-risultato-interprocedurale.tale):
`gestisce` nomina `base più incremento` in `ripiego: Intero` e passa il
riferimento locale a `recupera`. T0Z1 misura 249 byte e conserva il legame;
RIG1/TALO misurano 302/675 byte e coincidono con PNT-0396 perché il legame puro
e monouso viene eliminato. I quattro stadi Seed misurano
23.869/4.754/32.318/7.516 byte e le varianti native producono 42, 24 e 37.

PNT-0398 usa
[`due-legami-ripiego-calcolato-parametro-risultato-interprocedurale.tale`](due-legami-ripiego-calcolato-parametro-risultato-interprocedurale.tale):
`gestisce` calcola `parziale`, lo inoltra all'alias tipato `ripiego` e usa il
secondo legame in `recupera`. T0Z1 misura 265 byte e conserva i due indici e
la dipendenza; RIG1/TALO restano 302/675 byte perché l'alias puro viene
eliminato. I quattro stadi Seed misurano 24.280/4.924/32.318/7.516 byte e le
varianti native producono 42, 24 e 37.

PNT-0399 usa
[`due-calcoli-ripiego-parametro-risultato-interprocedurale.tale`](due-calcoli-ripiego-parametro-risultato-interprocedurale.tale):
`gestisce` calcola `parziale = base più incremento`, poi
`ripiego = parziale più incremento`. T0Z1 misura 281 byte e conserva due somme
dipendenti; RIG1/TALO misurano 310/691 byte e il secondo valore resta
osservabile nel codice generato. Il criterio di risorsa valida le dodici celle
effettivamente indirizzate, pur con diciotto posizioni riservate. I quattro
stadi Seed misurano 25.676/5.060/32.350/7.580 byte e le varianti native
producono 42, 24 e 37.

PNT-0400 usa
[`riuso-locale-ripiego-parametro-risultato-interprocedurale.tale`](riuso-locale-ripiego-parametro-risultato-interprocedurale.tale):
`gestisce` calcola `parziale`, lo usa per ottenere `avanzato` e lo riusa con
`avanzato` per ottenere `ripiego`. T0Z1/RIG1/TALO misurano 313/318/707 byte;
RIG1 conserva tre somme e il valore virtuale condiviso fra due consumatori.
Il fotogramma riserva venti posizioni e ne indirizza tredici. I quattro stadi
Seed misurano 24.989/5.348/32.382/7.644 byte e le varianti native producono
42, 24 e 37.

PNT-0401 usa
[`riuso-locale-blocchi-dominati-parametro-risultato-interprocedurale.tale`](riuso-locale-blocchi-dominati-parametro-risultato-interprocedurale.tale):
`gestisce` calcola `parziale` prima di un'alternativa, quindi lo riusa nei
blocchi esclusivi `ripiego_vero` e `ripiego_falso`. T0Z1/RIG1/TALO misurano
334/385/771 byte; RIG1 conserva cinque blocchi e accetta `%5` nei due
successori perché definito dal loro dominatore, ma rifiuta riferimenti fra
fratelli. Il fotogramma riserva ventiquattro posizioni e ne indirizza quindici.
I quattro stadi Seed misurano 25.247/5.806/32.650/7.900 byte e le varianti
native producono 42, 24 e 37.

PNT-0402 usa
[`unione-locale-post-ramo-parametro-risultato-interprocedurale.tale`](unione-locale-post-ramo-parametro-risultato-interprocedurale.tale):
`gestisce` nomina in `scelto` il risultato dell'alternativa e lo somma a
`incremento` dopo i rami. T0Z1/RIG1/TALO misurano 366/416/779 byte; RIG1
conserva sei blocchi, due `salta_con` e un parametro `Intero` nel blocco
`unione`. Le definizioni dei rami restano locali e soltanto il parametro
riunito alimenta la continuazione. Il fotogramma riserva ventisei posizioni e
ne indirizza sedici. I quattro stadi Seed misurano
27.635/6.168/32.774/7.932 byte e le varianti native producono 42, 24 e 40.

PNT-0403 usa
[`riuso-locale-continuazione-unione-parametro-risultato-interprocedurale.tale`](riuso-locale-continuazione-unione-parametro-risultato-interprocedurale.tale):
il ramo falso inoltra direttamente `parziale`, mentre il parametro tipato di
`unione` alimenta sia `ripiego` sia `totale`. T0Z1/RIG1/TALO misurano
382/416/779 byte; RIG1 conserva sei blocchi e riusa `%8` in due somme. Il
fotogramma riserva ventisei posizioni e ne indirizza sedici. I quattro stadi
Seed misurano 27.759/6.328/32.774/7.932 byte e le varianti native producono
42, 24 e 70.

PNT-0404 usa
[`due-componenti-unione-parametro-risultato-interprocedurale.tale`](due-componenti-unione-parametro-risultato-interprocedurale.tale):
i due rami inviano a `unione` sia il valore `scelto` sia il `passo`; il blocco
comune li riceve in due parametri `Intero` ordinati e li ricompone in
`ripiego` e `totale`. T0Z1/RIG1/TALO misurano 403/417/779 byte; RIG1 conserva
sei blocchi, due `salta_con` di arità due e undici destinazioni. Il fotogramma
riserva ventisei posizioni e ne indirizza sedici. I quattro stadi Seed
misurano 26.167/6.388/32.778/7.932 byte e le varianti native producono 42, 24
e 30.

PNT-0405 usa
[`risultato-composto-attraverso-unione.tale`](risultato-composto-attraverso-unione.tale):
il ramo vero costruisce `successo(30)`, quello falso chiama `inoltra`, quindi
entrambi inviano un solo `RisultatoIntero` al blocco `unione`. Il parametro
`Somma[Intero,Intero]` conserva variante e contenuto e alimenta
`salta_somma`. T0Z1/RIG1/TALO misurano 160/325/610 byte; RIG1 conserva sei
blocchi, due `salta_con` di arità uno e nove destinazioni. Il fotogramma di
`principale` riserva diciotto posizioni e ne indirizza sedici. I quattro stadi
Seed misurano 22.216/4.077/34.215/7.256 byte e le varianti native producono
42, 24 e 30.

PNT-0406 usa
[`due-risultati-locali-composti.tale`](due-risultati-locali-composti.tale):
`iniziale()` e `alternativo()` producono due `RisultatoIntero` distinti,
conservati nei legami `primo` e `secondo`. Due recuperi annidati scelgono il
primo successo, poi il secondo, infine il ripiego 24. T0Z1/RIG1/TALO misurano
176/330/585 byte; RIG1 conserva cinque blocchi, due chiamate composte e due
`salta_somma` ordinati. Il fotogramma di `principale` riserva quattordici
posizioni e mantiene distinte le celle secondarie di `%0` e `%1`. I quattro
stadi Seed misurano 22.059/3.378/35.665/7.156 byte e le varianti native
producono 42, 30 e 24.

PNT-0407 usa
[`inoltro-due-risultati-composti.tale`](inoltro-due-risultati-composti.tale):
`principale` conserva gli stessi due `RisultatoIntero`, ma li inoltra insieme
a `gestisce(primo, secondo)`. Il consumatore riceve due parametri composti e
applica i recuperi annidati. T0Z1/RIG1/TALO misurano 242/394/730 byte; RIG1
contiene quattro procedure, cinque blocchi nel consumatore e una chiamata con
argomenti `[%0, %1]`. I quattro stadi Seed misurano
23.359/4.232/37.637/7.736 byte e le varianti native producono 42, 30 e 24.

PNT-0408 usa
[`ripiego-scalare-inoltro-due-risultati-composti.tale`](ripiego-scalare-inoltro-due-risultati-composti.tale):
`principale` inoltra gli stessi due `RisultatoIntero` e il ripiego letterale
alla firma `gestisce(primo, secondo, ripiego)`. Le due coppie composte occupano
`X0`/`X1` e `X2`/`X3`; il valore scalare occupa `X4`. T0Z1/RIG1/TALO misurano
261/402/746 byte, i quattro stadi Seed 23.720/4.472/39.421/7.800 byte e le
varianti native producono 42, 30, 24 e 37.

PNT-0409 usa
[`verifiche-parametriche-risultati-inoltrati.tale`](verifiche-parametriche-risultati-inoltrati.tale):
`verificaSintassi` e `verificaTipi` ricevono un codice `Intero`, restituiscono
un successo distinto per zero e `errore(codice)` negli altri casi. I due
`RisultatoIntero` attraversano unione, ritorno, dichiarazioni immutabili e la
chiamata a `gestisce` insieme al ripiego scalare. T0Z1/RIG1/TALO misurano
394/643/1.003 byte, i quattro stadi Seed 24.890/5.940/42.655/8.828 byte; le
varianti native producono 42, 30, 24 e 37 senza aumentare il limite del frame.

PNT-0410 usa
[`verifiche-fase-atteso-osservato-risultati-inoltrati.tale`](verifiche-fase-atteso-osservato-risultati-inoltrati.tale):
`verificaSintassi` e `verificaTipi` ricevono due `Intero`, confrontano
`osservato` con `atteso` e restituiscono `errore(osservato)` quando differiscono.
Le chiamate binarie mantengono distinte misura e riferimento; il risultato
composto conserva la stessa ABI e raggiunge `gestisce` con il ripiego scalare.
T0Z1/RIG1/TALO misurano 436/659/1.035 byte, i quattro stadi Seed
25.694/6.412/45.103/8.956 byte; le varianti native producono 42, 30, 24 e 37.

PNT-0411 usa
[`osservazioni-fase-calcolate-risultati-inoltrati.tale`](osservazioni-fase-calcolate-risultati-inoltrati.tale):
`osservaSintassi` e `osservaTipi` sono funzioni nulle, pure e scalari che
calcolano una somma; le loro chiamate alimentano come secondi argomenti
annidati `verificaSintassi` e `verificaTipi`. Le osservazioni restano distinte
dal valore atteso e raggiungono le stesse unioni composte e lo stesso
consumatore ternario. T0Z1/RIG1/TALO misurano 538/793/1.255 byte, i quattro
stadi Seed 27.268/7.632/48.277/9.836 byte; le varianti native producono 42,
30, 24 e 37. Gli osservatori sono dimostratori aritmetici deterministici, non
le fasi reali di `talec` e non diagnostiche TRD1/TRG1.

[`somma-binaria-ri.json`](somma-binaria-ri.json) inietta ed esegue entrambe le
varianti di `Somma[Intero,Intero]`. Il terminale nomina due blocchi distinti,
ciascuno con un parametro per il contenuto; i risultati 20 e 22 producono 42.
La RIG1 misura 305 byte e il TALO 572 byte. Sintassi TALE, TALE-0 e ABI delle
varianti restano fuori dal profilo.

Il verificatore costruisce inoltre otto RI generali, dieci sorgenti
composte, sette unioni, tre prodotti RI, cinque prodotti nominati e tre somme
ostili; deve rifiutare: formato
sconosciuto, operazione sconosciuta, uso non definito, arco verso un blocco
assente ed effetto non vuoto nel profilo puro.

```text
make verifica-nucleo-semantico-tale
make prova-nucleo-semantico-run  # Apple Silicon
```

L'oracolo non è `talec`. Le verifiche Seed dedicate confrontano separatamente
T0Z1, RIG1, TALO e Mach-O con questi riferimenti.
