# Nucleo semantico, TALE-0 e RI generale

Vettori candidati delle PNT-0361…0426 e PNT-0443…0479, tutte in stato **Bozza**.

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

PNT-0444 aggiunge
[`risultato-composto-parametrico.tale`](risultato-composto-parametrico.tale):
`fallisce` e `propaga` sostituiscono i nomi incorporati del vettore PNT-0405.
La parte anteriore legge entrambe le dichiarazioni, risolve le chiamate e
deriva T0Z1/RIG1 da 163/328 byte, conservando i simboli; ramo vero e inoltro
dell'errore terminano con 33/40. Un riferimento assente e una seconda
dichiarazione duplicata producono `NOME-001`/`NOME-002` senza uscita parziale.
Il vettore storico resta byte-identico a 160/325 byte.

PNT-0445 aggiunge
[`osservazioni-fase-nomi-parametrici.tale`](osservazioni-fase-nomi-parametrici.tale):
`sondaSintassi` e `sondaTipi` sostituiscono i due osservatori incorporati del
vettore PNT-0411. La parte anteriore risolve entrambe le chiamate, usa un solo
costruttore T0Z1 per le somme e deriva T0Z1/RIG1 da 534/789 byte. Le impronte
SHA-256 sono rispettivamente
`5452337f36c245076e92a3d9155e87dd260d67375a3a31cf700fae3838fd8890` e
`9c33a0f8f803726ee5f972e4a4fa0b7ebd4a4f1b31c6c98c616d91ede97100e1`;
il Mach-O termina con 42. Un riferimento assente e una dichiarazione duplicata
producono `NOME-001`/`NOME-002`; il vettore storico resta byte-identico a
538/793 byte.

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

PNT-0447 aggiunge
[`due-risultati-locali-nomi-parametrici.tale`](due-risultati-locali-nomi-parametrici.tale):
`primaProva()` e `secondaProva()` esercitano la tabella nominale condivisa
anche sulla classe PNT-0406. La parte anteriore conserva entrambi i simboli e
deriva T0Z1/RIG1 da 179/333 byte, con SHA-256 rispettivamente
`d140ffde8b285d0cc05799245db2d12c2b22b1a9e5386b7a9fa13a4fa5673847` e
`3e3be040033144b82458dedd301a21ba5e0f992beb9613f25fe6e4cc5da805c4`;
il Mach-O termina con 42. Un riferimento assente, una dichiarazione duplicata
e il riuso di `principale` producono `NOME-001`/`NOME-002`. Il vettore storico
conserva byte-identici i 176/330 byte di T0Z1/RIG1.

PNT-0448 riusa lo stesso vettore positivo e separa la raccolta delle tre
testate dalla lettura dei corpi PNT-0406. Il primo passaggio Seed produce una
tabella interna da 24 byte con nomi e intervalli ordinati; il secondo legge ogni
corpo soltanto entro il proprio limite. Un corpo iniziale malformato produce la
diagnostica sintattica, mentre la stessa mutazione seguita da una dichiarazione
duplicata produce deterministicamente `NOME-002`, senza uscita parziale. T0Z1
e RIG1 restano da 179/333 byte con le impronte PNT-0447; il vettore storico
resta byte-identico a 176/330 byte.

PNT-0449 aggiunge
[`osservazioni-fase-espressioni-aritmetiche.tale`](osservazioni-fase-espressioni-aritmetiche.tale):
i due osservatori PNT-0411 usano l'analizzatore sintattico e il costruttore comuni per una
catena di `più`/`per` e una sottrazione controllata. T0Z1/RIG1/TALO misurano
567/818/1.300 byte, con SHA-256 T0Z1/RIG1
`5b14ce968c2f4daf3478517258fced5e5a51e5942321c372dda5aac1a0214bfb` e
`e48479fe04c8f2e51e408ab605ce0621a8437e3c1ff29efd529b09ae838780f3`;
l'eseguibile termina con 42. Chiamate, sottrazione negativa e operando
mancante restano fuori classe; nodi T0Z1 sconosciuti e usi RIG1 futuri sono
rifiutati. I tre vettori PNT-0411/0445/0446 restano byte-identici.

PNT-0450 aggiunge
[`osservazioni-fase-legami-locali.tale`](osservazioni-fase-legami-locali.tale):
ciascun osservatore antepone un legame `Intero` immutabile al corpo
aritmetico. `base` è valutato una volta e letto due volte; `scarto` è restituito
direttamente. T0Z1/RIG1/TALO misurano 599/812/1.292 byte, con SHA-256 T0Z1/RIG1
`7971fcc37e83d48c8ae98e3fe31bb9282c841ef5c1f84f67fd7860bc86a3bdb0` e
`552818408db923bc11acec8c474ff1d61be10f3c6ca3043e94d976a77e6ebdb2`;
l'eseguibile termina con 42. Locale inutilizzato, autoreferenziale, secondo
locale, nome fuori ambito e tipo errato producono TFD1; indici T0Z1 non
canonici e una definizione RIG1 morta sono rifiutati.

PNT-0451 aggiunge
[`osservazioni-fase-due-legami-dipendenti.tale`](osservazioni-fase-due-legami-dipendenti.tale):
ciascun osservatore può dichiarare due legami `Intero` ordinati. Il secondo
inizializzatore vede e usa il primo, mentre il corpo vede entrambi e usa il
secondo. T0Z1/RIG1/TALO misurano 647/826/1.316 byte, con SHA-256 T0Z1/RIG1
`bd90ae1793bd41905606a575fa6e7cb8a62905260c1ebfc598a9588f8ae945e5` e
`f14e2c3b3886c1bc6a5efd8e46ae69f080be7c22b20672cfbd98f20b02f4b70c`;
l'eseguibile termina con 42. Secondo legame indipendente o autoreferenziale,
duplicato, ultimo locale inutilizzato, terzo locale e riferimento in avanti
producono TFD1; indici e dipendenze T0Z1 non canonici sono rifiutati.

PNT-0452 aggiunge
[`osservazioni-fase-parametriche.tale`](osservazioni-fase-parametriche.tale):
ciascun osservatore riceve un parametro `Intero`, lo usa nel primo dei due
legami dipendenti e viene invocato da `principale` con un letterale. Il
parametro ha un ambiente distinto dai locali ed è caricato una volta nel DAG;
il letterale 2 già materializzato come valore atteso viene riusato anche come
argomento. T0Z1/RIG1/TALO misurano 679/836/1.340 byte, con SHA-256 T0Z1/RIG1
`683414f6a09a07db350bf505c02eb1b41d0ea2f7e9d903d46aa9ee155be7eafd` e
`4bdc1edb9609c9d84cca2c445d6e56240c9974b894a771542aaf60dd15a7d064`;
l'eseguibile termina con 42. Tipo o arità errati, parametro inutilizzato e
nome locale duplicato producono TFD1; indici parametro T0Z1/RIG1 fuori dominio
sono rifiutati.

PNT-0453 aggiunge
[`osservazioni-fase-misure-calcolate.tale`](osservazioni-fase-misure-calcolate.tale):
la prima chiamata passa `4 meno 2` anziché un letterale. La parte anteriore
Seed valuta la misura chiusa nel dominio `0…65535` e produce lo stesso T0Z1
che si otterrebbe sostituendola con `2`; l'abbassatore RIG1 resta invariato.
T0Z1/RIG1/TALO misurano 679/836/1.340 byte, con SHA-256
`751819cc1681db68a9c9d0d6767ea45cb543b266d28db5b7c363622ac3f55de2`,
`110cd99ce023715c4c4ffc6aca4269d4744ee87ab54564c192f01c9c2eb94773` e
`92fbfb8a7be4caa7aee25451ddcd8fca0edc87cf66ce1b674b6e094bb42e578f`;
l'eseguibile termina con 42. Overflow, underflow e nome libero nella misura
producono TFD1 senza uscita parziale.

PNT-0454 aggiunge
[`osservazioni-fase-misura-locale.tale`](osservazioni-fase-misura-locale.tale):
`principale` conserva `1 più 1` nel locale `Intero` di indice 0 e passa lo
stesso riferimento ai due osservatori; i risultati composti occupano gli
indici 1 e 2. RIG1 calcola la somma una sola volta e ne riusa la destinazione
SSA in entrambe le chiamate, riusando inoltre primo operando e somma come
valori attesi per restare nel limite di risorse vigente. T0Z1/RIG1/TALO
misurano 711/838/1.348 byte, con SHA-256
`7e6c11f04a09b7e836df2c62258db168c866f17bb937f032477b3fea8dc64bd9`,
`3fdeb6a4d83583c6caf18beee42bf1b75b620bf6782ebcfc79afecb168991242` e
`7a0e780badedbb585e8e752df84785a90b499e5230a78723961af29f6182edd3`;
l'eseguibile termina con 42. Operatore, valore atteso, nome o riferimento
incoerenti producono TFD1; riferimenti T0Z1 o usi SSA RIG1 corrotti sono
rifiutati prima della generazione del codice.

PNT-0455 aggiunge
[`osservazioni-fase-misura-dipendente.tale`](osservazioni-fase-misura-dipendente.tale):
`principale` definisce prima `base = 1`, poi `misura = base più base`; i due
risultati composti occupano gli indici locali 2 e 3. T0Z1 conserva i riferimenti
`0/0` della somma e i due riferimenti all'indice 1. RIG1 emette una sola
costante, la riusa come entrambi gli operandi e inoltra l'unica somma ai due
osservatori. T0Z1/RIG1/TALO misurano 727/832/1.340 byte, con SHA-256
`8c3de43e3aa4b0e1efd5b0f934630295a0e978461c996d09bb78d9f00945bd51`,
`a7197664efb851c08ecda4c4dc2e2c3a60e6afff446f15f663b0a37be7a5eb60` e
`0b0a28856d9fa8b869f633fd8533977af8417615531207f97f4003ce3ef7ccf7`;
l'eseguibile termina con 42. Operatore, dipendenza, nome, valore atteso,
argomento e overflow incoerenti producono TFD1; indici T0Z1 e usi SSA corrotti
sono rifiutati.

PNT-0456 aggiunge
[`osservazioni-fase-misura-parametro-chiamante.tale`](osservazioni-fase-misura-parametro-chiamante.tale):
la funzione unaria `coordina` riceve `base`, definisce `misura = base più base`
e conserva i risultati agli indici locali 1 e 2; `principale` resta nullaria e
chiama `coordina(1)`. T0Z1/RIG1/TALO misurano 757/888/1.437 byte, con SHA-256
`58ecd20802299c55d563e1d016782ab717e78d6b46b72974765135960681894a`,
`8f2c60538a2d0b6cf6cf799dc9c2b5425f5946a02b2ffd389aa33cddf30e0780` e
`775c58ce85f53f4e661a7baed02223f34664be33cdb7dabe4a77bfd8095686b6`;
l'eseguibile termina con 42. Firma, misura, valori attesi, argomenti e involucro
incoerenti producono TFD1; riferimenti T0Z1 e usi SSA RIG1 corrotti sono
rifiutati.

PNT-0457 aggiunge
[`osservazioni-fase-coordinatrice-nominale.tale`](osservazioni-fase-coordinatrice-nominale.tale):
la stessa struttura usa `coordinaFasi`, `ingressoFase`, `dimensione`,
`esitoSintassi` ed `esitoTipi`. La parte anteriore risolve dichiarazioni e usi,
T0Z1 conserva nome della coordinatrice e del parametro e RIG1 conserva il nome
della procedura senza aggiungere metadati per i locali. T0Z1/RIG1/TALO misurano
769/892/1.441 byte, con SHA-256
`a7b57e8575b47edb41958ff313205b0ec4fc6f9b870e9574d3d9e0be8950af2b`,
`8fb08007a5cff76cad93cefc2937c2cbe3cb4bc7a6eb567a39c5472f7c6bca58` e
`7bcea935fd1ec887a7414212edfdc799163383154b90b18ae9c1594531c05253`;
l'eseguibile termina con 42. Collisioni procedurali o locali, nomi vuoti nei
record e riferimenti incoerenti sono rifiutati.

PNT-0458 aggiunge
[`osservazioni-fase-coordinatrice-diretta.tale`](osservazioni-fase-coordinatrice-diretta.tale):
la sequenza scalare della coordinatrice contiene zero locali e parametro,
valori attesi e osservazioni condividono lo stesso riferimento. I due risultati
occupano gli indici locali `0/1`; la forma PNT-0457 con misura conserva invece
`0/1/2`. T0Z1/RIG1/TALO misurano 740/887/1.428 byte, con SHA-256
`22094213e50ba813e750a2bc13fed685748b700bb282fd074754f64c6b4cf7d2`,
`83d06ade2082f19602ab11247959353386d19e4763ca665aaf7a8fad402d710e` e
`f3ffaf54d84c16b929d5f4b0602affa352b4feacdf72d07b539e2d0c9d027758`;
l'eseguibile termina con 42. Nomi futuri, liberi o duplicati e indici T0Z1/RIG1
incoerenti sono rifiutati.

PNT-0459 aggiunge
[`osservazioni-fase-coordinatrice-ingresso-strutturato.tale`](osservazioni-fase-coordinatrice-ingresso-strutturato.tale):
`principale` ricava l'argomento di `coordinaDiretta` mediante
`elemento(sequenza(1, 2), 0, 0)`. T0Z1 conserva il nodo totalizzato da 32 byte;
RIG1 materializza vettore, indice, accesso e chiamata prima del rientro.
T0Z1/RIG1/TALO misurano 768/909/1.484 byte, con SHA-256
`e586aba8b6c292b1ca9cd3b4dbe2599656ab81d1c70dc68d6dfb52aa309bfcbf`,
`89c5267817ab72bfe484cf1a4943f3f2ef1dde030d28986c662658feb5f09a78` e
`f186a4f3c83b10b46cbd2fc1aaaf2970f86559e8a0d6a8beae4818d8a5b7ab01`;
l'eseguibile termina con 42. Descrittori, indici, ripieghi e operazioni corrotti
sono rifiutati; la forma PNT-0458 resta byte-identica.

PNT-0460 aggiunge
[`osservazioni-fase-coordinatrice-ingresso-prodotto.tale`](osservazioni-fase-coordinatrice-ingresso-prodotto.tale):
`principale` applica prima `sondaTipi` all'accesso totalizzato e inoltra il
risultato a `coordinaDiretta`. T0Z1 conserva un argomento di chiamata annidato
da 44 byte; RIG1 emette vettore, indice, accesso e due chiamate prima del
rientro. T0Z1/RIG1/TALO misurano 780/918/1.500 byte, con SHA-256
`230c6bc92283c3d13f1470bad6554b80ad630afd13372fd184403019f0481a56`,
`6f67e403f101705c3e1a610fcdf33cc07f8fbc1f542890ade8c8011b45d0b3e6` e
`c510feac22342be40cdb5acf501a696655a00fc4dd1a76398ad90cb96a68de40`;
l'eseguibile termina con 42. Produttore errato, annidamento ulteriore,
argomento scalare, indici di procedura e usi SSA corrotti sono rifiutati; la
forma PNT-0459 resta byte-identica.

PNT-0461 aggiunge
[`osservazioni-fase-coordinatrice-selezione-nominale.tale`](osservazioni-fase-coordinatrice-selezione-nominale.tale):
`principale` seleziona il primo osservatore per nome, applica
`sondaSintassi` all'accesso totalizzato e inoltra il valore trasformato da `1`
a `7` alla coordinatrice. Le dimensioni T0Z1/RIG1/TALO restano
780/918/1.500 byte; le impronte diventano
`5eaf3d06df1e766336acf67959ffb071abf1a4504da8c116e23a0aa49f104bbe`,
`06973a5b46ddaa071c3d1f29792951bda63eed56760d18323c3b83ba08297527` e
`b9160598e553709a73c8336bd58986796a6c3f9a2fccdac467a93715040cb4f8`.
L'eseguibile termina con 42; indici oltre i due produttori, verificatori,
annidamenti ulteriori e argomenti scalari sono rifiutati. PNT-0460 resta
byte-identica.

PNT-0462 aggiunge
[`osservazioni-fase-produttrice-distinta.tale`](osservazioni-fase-produttrice-distinta.tale):
`preparaFase` è una terza funzione aritmetica unaria, distinta dai due
osservatori, raccolta dopo `combina` e prima di `coordinaDiretta`. T0Z1 e RIG1
contengono otto procedure: la fase occupa l'indice `5` e sposta la
coordinatrice all'indice `6`. T0Z1/RIG1/TALO misurano 837/982/1.608 byte, con
SHA-256
`d9c56750a5c8e62118a36f1944adb903e993e6d51d65618eac3bdc401dc89e22`,
`c2813b07e6cf4b41c6125119708753840411a2f34cc799056eef85b0fd1e6772` e
`fed7c1cbf75c5d8c58e689ec5a582fd5768122293db3a5ba01d2066c5f2e4d6c`.
L'eseguibile termina con 42; nomi duplicati, firma nulla, fase inutilizzata,
produttore sostituito e corruzioni di record o indici sono rifiutati. Le forme
a sette procedure restano byte-identiche.

PNT-0463 aggiunge
[`osservazioni-fase-uscita-strutturata.tale`](osservazioni-fase-uscita-strutturata.tale):
`preparaFase` restituisce il vettore binario non compatto `(semeFase,
semeFase più 6)`, rappresentato come `Prodotto[Intero,Intero]` in T0Z1 e
RIG1. `coordinaStrutturata` riceve il prodotto per valore, ne proietta la
seconda componente una volta e conserva il flusso di verifica PNT-0411.
T0Z1/RIG1/TALO misurano 894/1.001/1.636 byte, con SHA-256
`679d185f236c4d4b13a8ae2fda82d3039fa2ce7c687b6ed4d32485258126f8e8`,
`20b20eb28777efb22d20a927e157324706440a2ddbc1d146f98b09351df73fbe` e
`e5c0980eee0ee2029cd33220e61b01431db76caa9ea550c7dfa26d0d223b3b6c`.
L'eseguibile termina con 42; firme scalari, ritorni non strutturati, componenti
indipendenti dal parametro, cardinalità diverse da due, indici fuori dominio e
corruzioni di costruzione o proiezione sono rifiutati. Le
forme PNT-0449…0462 restano byte-identiche.

PNT-0464 aggiunge
[`osservazioni-fase-due-componenti.tale`](osservazioni-fase-due-componenti.tale):
`coordinaComponenti` proietta in ordine entrambe le componenti del prodotto
ricevuto. La prima alimenta la verifica sintattica e il ripiego, la seconda la
verifica dei tipi; il prodotto viene caricato una sola volta. T0Z1/RIG1/TALO
misurano 931/1.001/1.635 byte, con SHA-256
`951223879bee2a1c9dba495d3f7ae810ef1dc43aa7819782807141895f36fc77`,
`9fd2425c915ae3157679fe95c36eb82d8ccb6ec65d67bb3d2ff0b5823d8346dd` e
`68caf96cee006062b5316447bb2999a1fd00096b96ab4c37453bb1d951b905e8`.
L'eseguibile termina con 42; indici invertiti o duplicati, cammini incrociati,
ripiego tratto dalla seconda componente e corruzioni dei riferimenti sono
rifiutati. Le forme PNT-0449…0463 restano byte-identiche.

PNT-0465 aggiunge
[`osservazioni-fase-esito-diagnostico.tale`](osservazioni-fase-esito-diagnostico.tale):
`coordinaDiagnostica` sceglie fra i due `RisultatoIntero` e restituisce ancora
l'esito composto; `principale` lo recupera poi con ripiego zero. RIG1 usa i
blocchi `ingresso`, `esito_sintassi`, `esito_tipi` e `unione` e conserva il
risultato nell'ABI a due registri. T0Z1/RIG1/TALO misurano
953/1.136/1.748 byte, con SHA-256
`e178a8d8e520c34ee11ce9c238e27e0a3f7c33ff472de4c1600978b90406bc38`,
`03998f6d82d6463d7a91f074271b1d359e9449813b813c02b494800269711e52` e
`2631fc602cb299b1e56fb7d4b3969723a58c4ef222e67af0ca9f66c42aa61785`.
L'eseguibile termina con 42; firma scalare, confronto o rami invertiti,
ripiego non zero e artefatti corrotti sono rifiutati. Le forme
PNT-0449…0464 restano byte-identiche.

PNT-0466 aggiunge
[`osservazioni-fase-totalizzatore-distinto.tale`](osservazioni-fase-totalizzatore-distinto.tale):
`principale` inoltra l'esito di `coordinaDiagnostica` al consumatore storico
`combina`, con `errore(0)` e ripiego zero espliciti. Il risultato composto
attraversa così una seconda chiamata prima della totalizzazione, senza una nona
procedura o nuove codifiche. T0Z1/RIG1/TALO misurano 976/1.110/1.756 byte, con
SHA-256
`63253050f78e06a303b231fb54935c196fcb331b8d96713f4be14935cdaf6710`,
`c3f6f16b74b25f8f7cf074ab0864082f8bf0d55ccc8412c5390da9ffdf02258e` e
`b50fa2c8e402d224a36ca0e2bc4fe29b45aab7d759e1753fcf6c6aca1f267e48`.
L'eseguibile termina con 42; consumatore diverso, variante o carico neutro
alterati, ripiego non zero e indici corrotti sono rifiutati. Le forme
PNT-0449…0465 restano byte-identiche.

PNT-0467 aggiunge
[`osservazioni-fase-carico-diagnostico-calcolato.tale`](osservazioni-fase-carico-diagnostico-calcolato.tale):
il secondo esito passato a `combina` è `errore(sondaSintassi(1))`. La chiamata
unaria produce il carico 7 una sola volta, prima della costruzione composta;
il primo esito resta `successo(42)`. T0Z1/RIG1/TALO misurano
988/1.119/1.764 byte, con SHA-256
`f35d3fa8688252eee8aed36b2426c98f44317df0f8d057d7e889718b97656913`,
`35360ecc621ddc5f61465dd55128b183ed62c9b231af7c281c2d8e60c30f11b6` e
`9201d4f48e808025bf4fb0c93021e33f3950fb2ede219fdac9f832dfce74850a`.
L'eseguibile termina con 42; nome, variante, argomento, riferimenti o indici
alterati sono rifiutati. Le forme PNT-0449…0466 restano byte-identiche.

PNT-0468 aggiunge
[`osservazioni-fase-ripiego-finale-calcolato.tale`](osservazioni-fase-ripiego-finale-calcolato.tale):
anche il terzo argomento di `combina` è prodotto da una chiamata unaria,
`sondaTipi(1)`. Carico diagnostico e ripiego finale attraversano due chiamate
distinte e ordinate; RIG1 riusa la stessa definizione SSA del letterale uno.
T0Z1/RIG1/TALO misurano 1.000/1.122/1.772 byte, con SHA-256
`642bfac9d3af4717496ec975279158bdb192523513272fd1011db8c419994f67`,
`dbba76798741e5c9bbdf105081e21a8345eda859ad8bc25ee323baf1736120c7` e
`ade768bb3b2221abcca6724c936a796173cceeaa9b25c243988185c7eecd9ed9`.
L'eseguibile termina con 42; nome, valore, arità, composizione, riferimenti o
indici alterati sono rifiutati. Le forme PNT-0449…0467 restano byte-identiche.

PNT-0469 aggiunge
[`osservazioni-fase-esito-secondario-verificato.tale`](osservazioni-fase-esito-secondario-verificato.tale):
il secondo argomento di `combina` è ora prodotto da
`controllaSintassi(0, sondaSintassi(1))`. La chiamata scalare alimenta una
chiamata binaria nominata, il cui `RisultatoIntero` attraversa la
totalizzazione senza costruzione diretta sostitutiva. T0Z1/RIG1/TALO misurano
1.014/1.126/1.772 byte, con SHA-256
`b77a12b306e09c09c4e468428ffdb24597baf4a864c48f4278ebdf268938a501`,
`1b6df3fc73da6fbdca185d7dcbda9a7ca9b995254b328b4c3cc65c430f5d04bb` e
`d52209a936c19aade78e6d995b487a39269f9c085e12426ca397bc431675b05e`.
L'eseguibile termina con 42; verificatore, valore atteso, produttore annidato,
arità, riferimenti o indici alterati sono rifiutati. Le forme PNT-0449…0468
restano byte-identiche.

PNT-0470 aggiunge
[`osservazioni-fase-ripiego-verificato.tale`](osservazioni-fase-ripiego-verificato.tale):
il terzo argomento di `combina` diventa
`recupera(controllaTipi(0, sondaTipi(1)), 1)`. La seconda sonda alimenta il
secondo verificatore binario; RIG1 totalizza il `RisultatoIntero` con
`salta_somma`, due bracci e un blocco di unione parametrico prima della
chiamata ternaria. T0Z1/RIG1/TALO misurano 1.049/1.218/1.844 byte, con SHA-256
`6834d37be995cc8b6a4b8b4c586bafbc0ec36f07568231a3c032b6236633d73c`,
`c6db03cc97f072291a1cdd640d5134ca8cf67e8c7c4b72de11afc7cdb9be8178` e
`c2401ebee8d5ab0d767a3ec3b97a8d92320c57b7eb92cc5ca6a33992038324e6`.
L'eseguibile termina con 42; verificatore, valore atteso, produttore, ripiego,
archi e parametro d'unione alterati sono rifiutati. Le forme PNT-0449…0469
restano byte-identiche.

PNT-0471 aggiunge
[`osservazioni-fase-legame-ripiego-verificato.tale`](osservazioni-fase-legame-ripiego-verificato.tale):
il `RisultatoIntero` prodotto da `controllaTipi(0, sondaTipi(1))` viene
conservato una volta nel legame locale stabile `r`; `recupera(r, 1)` usa il
riferimento locale risolto come indice zero. T0Z1/RIG1/TALO misurano
1.065/1.218/1.844 byte, con SHA-256
`711c9a44371ae633a81744e68a95d8a0114496af9919e23039f05bd5057dda5d`,
`d54b6f783b3b3ce3f82afc762ebd1875fa9340fedec0112f027cf4693df77bc2` e
`3126a5cf0522ece7d198f4ae2a4181354f00dc7110faf7fb25efc00f472d4c56`.
L'eseguibile termina con 42; tipo, inizializzatore, nome, riferimento, indice
locale, ordine SSA o archi alterati sono rifiutati. Le forme PNT-0449…0470
restano byte-identiche.

PNT-0472 aggiunge
[`osservazioni-fase-riuso-risultato-locale.tale`](osservazioni-fase-riuso-risultato-locale.tale):
il locale `r: RisultatoIntero` alimenta sia il secondo argomento strutturato
di `combina` sia `recupera(r, 1)`. T0Z1 conserva due riferimenti risolti verso
il locale zero; RIG1 usa una sola definizione SSA nella chiamata e nel salto
su somma. T0Z1/RIG1/TALO misurano 1.032/1.198/1.812 byte, con SHA-256
`e03abdacb2904e42242fd6279aecb1008bbe645c27d80e661c0c89374a7ec8e6`,
`f5feee0efb3789586623d2682ad3a4fb6c2b048c6cfcc0b2f586c9f90dc145b4` e
`31cc51495a09bf2c6a95f44c2298c6a72f15cab6b9b29f8fc23c99aee5b96813`.
L'eseguibile termina con 42; inizializzatore, nome, tipo, indice, numero o
posizione degli usi alterati sono rifiutati. Le forme PNT-0449…0471 restano
byte-identiche.

PNT-0473 aggiunge
[`osservazioni-fase-inoltro-risultato-locale.tale`](osservazioni-fase-inoltro-risultato-locale.tale):
una procedura identità `RisultatoIntero → RisultatoIntero` riceve `r`, lo
restituisce senza ricostruirlo e alimenta il secondo argomento di `combina`;
lo stesso locale resta lo scrutinio di `recupera`. T0Z1/RIG1/TALO misurano
1.089/1.264/1.943 byte, con SHA-256
`5d1035569cff52d6d2f0e42755f650423d9fd2466a1d30690f9be3ed4c307a8b`,
`be98422cc59b22492fb2484af6e76b207cdd53fa4aed986da37cd69f7a894677` e
`5953fe59093cec844943948d3b28b6d18d6d2d0894f47f380ca10478fa8e9e61`.
L'eseguibile termina con 42; nome, firma, corpo, indice della chiamata e usi
locali alterati sono rifiutati. Le forme PNT-0449…0472 restano byte-identiche.

PNT-0474 aggiunge
[`osservazioni-fase-due-risultati-locali.tale`](osservazioni-fase-due-risultati-locali.tale):
`principale` conserva due risultati distinti, `r` prodotto dalla verifica dei
tipi e `s` prodotto dalla verifica sintattica. Soltanto `s` attraversa
`inoltraDiagnostica`; soltanto `r` alimenta il recupero. T0Z1/RIG1/TALO
misurano 1.138/1.284/1.975 byte, con SHA-256
`52a7ad4812bc9b686f8a7cee320dc33a2722314c2badae0de525e5a6788d8e28`,
`727559cead430017798067b34df333e6269f002eabd1e522a41dea33d0e1725a` e
`fc4d95c74bbc002331bd92c4697497e4c4b1465d1970505245592b7c5affad71`.
L'eseguibile termina con 42; duplicazione del nome o scambio dei due usi sono
rifiutati insieme alle mutazioni mirate T0Z1/RIG1. Le forme PNT-0449…0473
restano byte-identiche.

PNT-0475 aggiunge
[`osservazioni-fase-politica-risultati.tale`](osservazioni-fase-politica-risultati.tale):
`combina` riceve ora tre `RisultatoIntero`, rispettivamente dalla coordinatrice,
dall'inoltro di `s` e dal locale `r`, e applica i recuperi annidati soltanto nel
confine finale. T0Z1/RIG1/TALO misurano 1.136/1.297/2.023 byte, con SHA-256
`f011ccc0ef4180988bfd2e3a3fae64492b31cd817203532699f66bb87468e4e5`,
`b5a0ba87cf1b99bac537154496565b2c02110e57919979aba4b21e19e4800d92` e
`2029cdc8965db03002c34da2e29df00c77c908c6ead473b523403b59d9a89b18`.
La politica occupa sette blocchi RIG1 e l'eseguibile termina con 42; firma,
recuperi e ordine alterati sono rifiutati. Le forme PNT-0449…0474 restano
accettate e deterministiche.

PNT-0407 usa
[`inoltro-due-risultati-composti.tale`](inoltro-due-risultati-composti.tale):
`principale` conserva gli stessi due `RisultatoIntero`, ma li inoltra insieme
a `gestisce(primo, secondo)`. Il consumatore riceve due parametri composti e
applica i recuperi annidati. T0Z1/RIG1/TALO misurano 242/394/730 byte; RIG1
contiene quattro procedure, cinque blocchi nel consumatore e una chiamata con
argomenti `[%0, %1]`. I quattro stadi Seed misurano
23.359/4.232/37.637/7.736 byte e le varianti native producono 42, 30 e 24.
PNT-0476 rende lo stesso vettore raggiungibile dal comando unificato: il
candidato esterno misura 20.138 byte, emette la medesima T0Z1 e il
trasformatore comune produce la medesima RIG1. Il Mach-O pre-firma misura
20.480 byte e quello firmato termina con 42; tre sorgenti, quattro T0Z1 e
quattro RIG1 ostili sono rifiutati.

PNT-0408 usa
[`ripiego-scalare-inoltro-due-risultati-composti.tale`](ripiego-scalare-inoltro-due-risultati-composti.tale):
`principale` inoltra gli stessi due `RisultatoIntero` e il ripiego letterale
alla firma `gestisce(primo, secondo, ripiego)`. Le due coppie composte occupano
`X0`/`X1` e `X2`/`X3`; il valore scalare occupa `X4`. T0Z1/RIG1/TALO misurano
261/402/746 byte, i quattro stadi Seed 23.720/4.472/39.421/7.800 byte e le
varianti native producono 42, 30, 24 e 37.
PNT-0477 rende lo stesso vettore raggiungibile dal comando unificato: il
candidato esterno misura 20.404 byte, emette la medesima T0Z1 e l'involucro
comune da 57.221 byte produce la medesima RIG1. Il ripiego resta nel quinto
argomento ABI `X4`, il Mach-O pre-firma misura 20.480 byte e quello firmato
termina con 42; tre sorgenti e cinque T0Z1 ostili sono rifiutati.

PNT-0409 usa
[`verifiche-parametriche-risultati-inoltrati.tale`](verifiche-parametriche-risultati-inoltrati.tale):
`verificaSintassi` e `verificaTipi` ricevono un codice `Intero`, restituiscono
un successo distinto per zero e `errore(codice)` negli altri casi. I due
`RisultatoIntero` attraversano unione, ritorno, dichiarazioni immutabili e la
chiamata a `gestisce` insieme al ripiego scalare. T0Z1/RIG1/TALO misurano
394/643/1.003 byte, i quattro stadi Seed 24.890/5.940/42.655/8.828 byte; le
varianti native producono 42, 30, 24 e 37 senza aumentare il limite del frame.
PNT-0478 rende lo stesso vettore raggiungibile dal comando unificato: il
candidato esterno misura 21.297 byte, emette la medesima T0Z1 e l'involucro
comune da 60.000 byte produce la medesima RIG1. Parametri, quattro blocchi per
verificatore, destinazioni e `X4` restano distinti; il Mach-O firmato termina
con 42, tre sorgenti e otto T0Z1 ostili sono rifiutati.

PNT-0410 usa
[`verifiche-fase-atteso-osservato-risultati-inoltrati.tale`](verifiche-fase-atteso-osservato-risultati-inoltrati.tale):
`verificaSintassi` e `verificaTipi` ricevono due `Intero`, confrontano
`osservato` con `atteso` e restituiscono `errore(osservato)` quando differiscono.
Le chiamate binarie mantengono distinte misura e riferimento; il risultato
composto conserva la stessa ABI e raggiunge `gestisce` con il ripiego scalare.
T0Z1/RIG1/TALO misurano 436/659/1.035 byte, i quattro stadi Seed
25.694/6.412/45.103/8.956 byte; le varianti native producono 42, 30, 24 e 37.
PNT-0479 rende lo stesso vettore raggiungibile dal comando unificato: il
candidato esterno misura 21.813 byte, emette la medesima T0Z1 e l'involucro
comune corrente da 62.735 byte produce la medesima RIG1. Firme binarie,
confronto `%1`/`%0`, contenuto d'errore `%1`, destinazioni e ripiego restano
distinti; il Mach-O firmato termina con 42, tre sorgenti e dieci T0Z1 ostili
sono rifiutati.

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

PNT-0415 usa lo stesso vettore come primo ingresso semanticamente composto del
comando pubblico; dopo PNT-0443 la parte anteriore materializza T0Z1 da 538
byte, poi il trasformatore comune produce RIG1 da 793 byte, TALO da 1.255 byte
e Mach-O nativo con uscita 42. Dopo PNT-0445 la parte anteriore Seed condivisa
accetta anche i nomi parametrici dei due osservatori. Dopo PNT-0446 misura
35.613 byte e il vettore
[`osservazioni-fase-tutti-nomi-parametrici.tale`](osservazioni-fase-tutti-nomi-parametrici.tale)
estende la proprietà ai due verificatori e al consumatore: T0Z1/RIG1 misurano
535/790 byte e l'eseguibile nativo termina con 42. Dopo PNT-0447 il prodotto
riconosce anche la classe PNT-0406 con tabella nominale condivisa. Dopo
PNT-0448 raccoglie per quella classe testate e intervalli prima dei corpi.
Dopo PNT-0475 misura 65.121 byte e la classe PNT-0411 accetta corpi aritmetici
puri con fino a due legami `Intero` dipendenti e zero o un parametro `Intero`,
costruiti e abbassati dai percorsi T0Z1/RIG1 comuni; parametro e locali
conservano una singola valutazione nel grafo ad assegnazione singola statica
(SSA). Le chiamate unarie accettano inoltre misure aritmetiche chiuse,
normalizzate nel letterale T0Z1 equivalente, oppure una somma conservata in un
locale del chiamante e riusata dai due osservatori, anche quando dipende da una
base locale precedente. Non viene assegnato alcun numero di profilo.
PNT-0476 lascia tale prodotto byte-identico e affianca il candidato Seed
PNT-0407 soltanto nell'orchestrazione pubblica.
PNT-0477 lo lascia ancora byte-identico e affianca nello stesso modo il
candidato PNT-0408 con ripiego scalare.
PNT-0478 conserva ancora i prodotti e affianca il candidato PNT-0409 con due
verificatori unari parametrici.
PNT-0479 conserva ancora i prodotti e affianca il candidato PNT-0410 con due
verificatori binari su coppie atteso/osservato.
La forma più recente può inoltre spostare base e misura in una coordinatrice
unaria, lasciando `principale` nullaria come involucro esplicito, e risolverne
per ambito il nome, il parametro e i tre legami locali. L'involucro da 2.048
byte misura 64.118 byte dopo la materializzazione a blocchi fino a
512 byte, la codifica reversibile adattiva dei lessemi, la materializzazione
senza perdita delle code uniformi e il riuso degli slot nominali fuori vita,
lasciando 1.418 byte di margine sul limite
interno di 65.536
byte. La
coordinatrice accetta inoltre zero o una misura scalare e deriva di conseguenza
indici locali, destinazioni SSA e impiego di quindici o sedici componenti;
l'involucro può derivarne l'argomento da un accesso totalizzato a vettore
compatto e applicarvi uno dei due osservatori risolto nominalmente prima della
coordinatrice, oppure una procedura produttrice distinta conservata come ottavo
record. Quest'ultima può ora inoltrare un prodotto binario costruito una sola
volta: la coordinatrice ne proietta entrambe le componenti e le instrada in
cammini osservatore distinti. Può infine scegliere uno dei due esiti composti,
restituirlo attraverso una unione RIG1 e rinviarne il recupero a `principale`.
La forma più recente passa infine quell'esito al consumatore ternario storico,
insieme a un errore il cui carico è prodotto da una chiamata scalare valutata
una volta; PNT-0468 calcola con una seconda chiamata anche il ripiego finale e
PNT-0469 produce l'esito secondario mediante il verificatore binario nominato
`controllaSintassi`, prima di demandare la totalizzazione al secondo confine.
PNT-0470 fa attraversare anche al ripiego il verificatore `controllaTipi` e un
recupero esplicito prima della stessa chiamata ternaria.
PNT-0471 conserva quell'esito in `r: RisultatoIntero` prima del recupero e
abbassa il riferimento locale nel medesimo valore SSA, senza rivalutazioni.
PNT-0472 inoltra lo stesso `r` anche come secondo argomento strutturato di
`combina`: due riferimenti T0Z1 al locale zero diventano una sola definizione
SSA usata sia dalla chiamata sia dal salto su somma.
PNT-0473 interpone `inoltraDiagnostica`, una procedura identità tipata: il
valore SSA attraversa un'ulteriore chiamata e resta poi disponibile allo
scrutinio del recupero, senza nuovi opcode o ricostruzioni.
PNT-0474 conserva inoltre `s: RisultatoIntero`, prodotto dalla verifica
sintattica e inoltrato dalla procedura identità, mentre `r` resta il valore
distinto scrutinato dal recupero; le due produzioni SSA non vengono fuse.

PNT-0416 aggiunge inizialmente la parte anteriore scalare parametrica; dopo
PNT-0426 lo stadio T0Z1 corrente misura 49.191 byte e accetta al massimo 485
byte di sorgente, mentre il trasformatore RIG1 separato misura ora 17.306 byte.
Letterali e sorgente incorporato sono compattati in parole `u64`; l'ingresso
scalare al limite produce un involucro da 49.805 byte. I
vettori [`grafo-scalare-binario.tale`](grafo-scalare-binario.tale),
[`grafo-scalare-annidato.tale`](grafo-scalare-annidato.tale) e
[`ventaglio-condizionale-due-consumatori.tale`](ventaglio-condizionale-due-consumatori.tale)
producono rispettivamente RIG1 da 121, 199 e 438 byte e terminano nativamente
con 42. T0Z1 viene costruita dallo stadio scalare e consumata
byte-identica dal trasformatore Seed separato. Il
vettore [`risultato-composto-attraverso-unione.tale`](risultato-composto-attraverso-unione.tale)
attraversa la parte componibile, produce RIG1 da 325 byte e termina con 42; la
variante che inverte il confronto esercita l'altro ramo e termina con 30.

PNT-0417 estende la stessa grammatica con i legami scalari immutabili. Il
vettore [`grafo-scalare-con-legami.tale`](grafo-scalare-con-legami.tale) usa
due parametri, due legami dipendenti e una chiamata: produce T0Z1 da 158 byte,
RIG1 da 144 byte e termina nativamente con 42. La parte anteriore corrente
conserva lo stesso percorso; il duplicato
[`grafo-scalare-legame-duplicato.tale`](../negativi/tale/grafo-scalare-legame-duplicato.tale)
produce TFD1 e nessuna uscita.

PNT-0418 estende ancora quella grammatica senza un profilo nuovo. Il vettore
[`grafo-scalare-con-iterazione.tale`](grafo-scalare-con-iterazione.tale)
calcola `21 + somma(0…6)`: produce T0Z1 da 87 byte, RIG1 da 230 byte con
blocchi `ingresso`, `intestazione`, `corpo`, `uscita`, TALO da 444 byte e
Mach-O nativo con uscita 42. La variante con intervallo vuoto termina con 21;
dimensione, indice di parametro, arità e destinazione corrotte sono rifiutate.

PNT-0419 porta nello stesso percorso la coppia letterale e l'accesso
totalizzato PNT-0323. Il vettore
[`grafo-scalare-visita-coppia.tale`](grafo-scalare-visita-coppia.tale) usa
`lunghezza(coppia(19, 42))` come limite e l'indice del ciclo per selezionare il
membro corrente. Produce T0Z1 da 108 byte, RIG1 da 234 byte con il codice `19`,
TALO da 460 byte e Mach-O con uscita 42. Le varianti di indice zero, uno e
fuori limite producono 19, 42 e il ripiego 7; tipo, valore virtuale e
troncamento corrotti sono rifiutati con TRG1.

PNT-0420 porta nello stesso percorso il vettore binario nominato PNT-0324. Il
vettore
[`grafo-scalare-vettore-nominato.tale`](grafo-scalare-vettore-nominato.tale)
dichiara `dati`, ne seleziona staticamente il secondo membro e produce T0Z1 da
76 byte, RIG1 da 80 byte, TALO da 292 byte e Mach-O con uscita 42. Il nome è
risolto nella parte anteriore Seed; T0A1 resta interno e non viene aggiunto un
profilo. Nel solo perimetro di PNT-0420 il caso da quattro membri era fuori
forma; PNT-0424 lo distingue ora come proprietario di frame. Il negativo
corrente usa cinque membri e produce TFD1 senza uscita.

PNT-0421 fonde finalmente quelle due capacità invece di aggiungere un altro
percorso. Il vettore
[`grafo-scalare-visita-vettore-nominato.tale`](grafo-scalare-visita-vettore-nominato.tale)
costruisce `dati` una sola volta prima del ciclo; il corpo lo usa mediante il
valore virtuale prodotto e l'indice corrente. Produce T0Z1 da 124 byte, RIG1
da 209 byte con il codice `20`, TALO da 452 byte e Mach-O con uscita 42 nella
prima attuazione candidata. Quelle misure restano evidenza storica di PNT-0421;
il prodotto corrente usa la fusione PNT-0422 descritta di seguito.

PNT-0422 sostituisce quel limite attuativo con il descrittore compatto già
definito da PNT-0324. I vettori
[`grafo-scalare-visita-vettore-unitario.tale`](grafo-scalare-visita-vettore-unitario.tale),
[`grafo-scalare-visita-vettore-nominato.tale`](grafo-scalare-visita-vettore-nominato.tale)
e [`grafo-scalare-visita-vettore-ternario.tale`](grafo-scalare-visita-vettore-ternario.tale)
conservano rispettivamente uno, due e tre membri in un solo valore `u64`.
Ognuno produce T0Z1/RIG1/TALO da 115/201/444 byte e un Mach-O con uscita 42;
la RIG1 usa `costante_vettore_compatto` ed
`elemento_vettore_totalizzato`. Il caso da quattro elementi resta escluso dal
tipo compatto `5` ma PNT-0424 lo accoglie come tipo posseduto `6`; descrittori
non canonici o riferimenti tipati in modo errato producono TRG1.
Nessun profilo è stato aggiunto.

PNT-0423 porta lo stesso descrittore oltre una chiamata. Il sorgente
[`../passaggio-aggregati/accesso-parametro.tale`](../passaggio-aggregati/accesso-parametro.tale)
costruisce `(10, 11, 42)`, lo passa per valore a `ultimo` e legge l'indice due
con accesso totalizzato. Sorgente/T0Z1/RIG1/TALO misurano 202/127/135/411
byte e il Mach-O termina con 42. T0P1 resta un oracolo di migrazione interno;
la RIG1 comune usa tipo `5`, `chiama`, `parametro` e il normale ABI `X0`.
Cinque corruzioni di firma, parametro, riferimento, descrittore e destinazione
producono TRG1 nel backend Seed.

PNT-0424 fonde quindi il vettore posseduto PNT-0326 nella stessa catena senza
aggiungere un profilo. I sorgenti
[`../memoria-posseduta/accesso-quarto.tale`](../memoria-posseduta/accesso-quarto.tale)
e [`../memoria-posseduta/lunghezza-frame.tale`](../memoria-posseduta/lunghezza-frame.tale)
producono T0Z1/RIG1 da 83/81 e 77/85 byte. Il tipo RIG1 `6` identifica la
cella proprietaria da sedici byte, le operazioni `23`/`24` inizializzano e
accedono la parola `u64`, e il backend produce TALO da 316/300 byte e Mach-O
con uscita 42. T0M1 è soltanto oracolo di migrazione. Cinque corruzioni di
tipo, troncamento, proprietario, indice e chiamata producono TRG1; cinque
membri e cessione producono TFD1.

PNT-0425 fonde il prestito immutabile PNT-0327 senza aggiungere un profilo. I
sorgenti
[`../prestiti/accesso-prestato.tale`](../prestiti/accesso-prestato.tale),
[`../prestiti/lunghezza-prestata.tale`](../prestiti/lunghezza-prestata.tale) e
[`../prestiti/due-proprietari.tale`](../prestiti/due-proprietari.tale)
producono T0Z1/RIG1/TALO da 127/135/419, 121/134/387 e 148/146/434 byte. Il
tipo `6` resta il proprietario nel chiamante, il tipo `7` esiste soltanto nel
parametro del chiamato e il backend materializza l'indirizzo solo nell'arco di
chiamata. T0R1 resta oracolo di migrazione; omissione di `presta`, descrittore
compatto e cinque corruzioni RIG1 sono rifiutati. I tre Mach-O terminano con
42.

PNT-0426 fonde nello stesso percorso anche i due prestiti simultanei PNT-0328.
[`../doppio-prestito/somma-estremi.tale`](../doppio-prestito/somma-estremi.tale)
e
[`../doppio-prestito/ordine-argomenti.tale`](../doppio-prestito/ordine-argomenti.tale)
producono T0Z1/RIG1/TALO da 215/185/529 e 213/183/527 byte. I proprietari
devono essere distinti, l'ordine è conservato e gli indirizzi esistono
soltanto nell'ABI `X0`/`X1`; T0B1 resta oracolo storico. Tre negativi di
sorgente e cinque corruzioni RIG1 provano omissione, tipo, non alias e posizione
dei parametri. Entrambi i Mach-O terminano con 42.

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
