<!-- SPDX-License-Identifier: Apache-2.0 -->

# Grammatica di riferimento

Questa grammatica descrive come si compone un sorgente. Ogni regola,
detta **produzione**, ha un nome a sinistra del segno `=` e una descrizione
a destra. Se la descrizione occupa più righe, leggila fino all’inizio della
produzione successiva o alla fine del riquadro. Scrivi alla lettera ciò
che trovi fra virgolette. Per ogni nome senza virgolette cerca la regola
corrispondente e applicala nel punto in cui hai incontrato il nome.

Le produzioni descrivono la [specifica 0.1.0](specifica.md). I due tipi
interi si distinguono già nella produzione `tipo_intero`.

Scegli il punto di partenza in base al testo che stai leggendo. Usa
`programma` per il file principale, `dipendenza` per un file importato con
`usa` e `storico` per un sorgente nella forma precedente. Per riconoscere
un calcolo isolato parti da `espressione`. La tabella riassume i simboli
della notazione EBNF, una forma estesa della notazione di Backus e Naur.

| Notazione EBNF | Lettura |
| --- | --- |
| `A B` | Prima A, poi B |
| `A \| B` | Una delle due forme |
| `( A \| B ) C` | La scelta è seguita da C in entrambi i casi |
| `[ A ]` | Zero o una volta |
| `{ A }` | Zero o più volte |
| `A { "," A }` | Almeno un elemento, con virgole fra gli elementi |
| `? descrizione ?` | Carattere definito dal lessico |

Per esempio, leggi la regola `nome = lettera { lettera | cifra | "_" }`.
Devi iniziare con una lettera. A ogni passo successivo puoi fermarti oppure
aggiungere una lettera, una cifra o il carattere `_`. Perciò `a` e `a_2`
rispettano la regola, mentre `2a` fallisce al primo carattere. Il
[lessico](lessico.md) precisa quali nomi sono riservati.

In `[ tipi ]` le parentesi quadre indicano una parte facoltativa. In
`"[" tipo "]"` le parentesi fanno parte del sorgente. Così, in
`Esito[Intero].Valore(0)` trovi un nome di tipo, un elenco di tipi
concreti, un punto, il nome di un’alternativa e il suo dato fra parentesi.

## Parole e righe

```ebnf
nome        = lettera { lettera | cifra | "_" }
lettera     = ? lettera ammessa in testa a un identificatore NFC ?
lettera_ascii = ? lettera da A a Z o da a a z ?
numero      = cifra { cifra }
numero_con_segno = [ "+" | "-" ] numero
cifra       = "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
grafia      = lettera_ascii { lettera_ascii }
fine_riga   = [ commento ] ritorno
commento    = "//" { carattere_di_riga }
carattere_di_riga = ? carattere del sorgente diverso da LF ?
ritorno     = ? fine riga LF ?
```

Applica il [lessico dei nomi](lessico.md) dopo la normalizzazione NFC.
Escludi dai nomi le parole riservate. Una grafia nella scansione può
coincidere con una parola riservata. Sono ammessi spazi fra le parole,
commenti finali e righe vuote. Dove compare `fine_riga`, inizia su una
riga nuova la frase successiva. Nella grammatica moderna `da` e `a` sono
parole di contesto. Nella firma `copia(da: Intero, a: Intero da da a 9)`
il primo `da` dopo `Intero` apre l’intervallo e il secondo indica il primo
parametro. Scegli nomi come `inizio` e `fine` per distinguere i due usi.

## File principale e dipendenze

```ebnf
programma       = { direttiva } { costante } { predicato } [ scansione ]
                  { dichiarazione } "pubblica" ( funzione | mappa ) { dichiarazione }
direttiva       = "usa" nome fine_riga
dipendenza      = { costante } { predicato } "pubblica" funzione
dichiarazione   = dichiarazione_tipo | funzione | funzione_con_vista
costante        = "costante" nome ":" tipo_intero "=" numero_con_segno fine_riga
predicato       = "predicato" nome "(" parametro_intero [ "," parametro_intero ] ")" blocco
parametro_intero = nome ":" tipo_intero
tipo_intero      = "Intero" | "Intero64"
```

Leggi la produzione `programma` da sinistra a destra. Puoi iniziare con
una o più direttive `usa` oppure passare direttamente alle costanti. Le
graffe permettono di omettere entrambi i gruppi. La parola `pubblica`
compare invece una sola volta e introduce la funzione che si può invocare
dall’esterno. Le dichiarazioni private possono precederla o seguirla.

In un modulo con tipi composti, dopo le costanti e i predicati dichiara
prima una struttura o una variante. Da quel punto puoi alternare tipi e
funzioni. Il lettore riconosce le firme generiche anche quando mancano
dichiarazioni di tipo. In queste firme e nelle dichiarazioni di tipo
scegli nomi diversi da `struttura` e `variante`.

Ogni [direttiva](funzioni.md) individua un file nella stessa cartella.
Per esempio, con `usa massimo` il compilatore cerca il file `massimo.tale`.
Il contenuto deve rispettare la produzione `dipendenza` e la funzione
pubblica deve chiamarsi `massimo`. Il programma principale può richiamarla
con quel nome. Le costanti e i predicati definiti in `massimo.tale` restano
visibili soltanto all’interno di quel file.

## Firme e contratti

```ebnf
funzione    = funzione_scalare | funzione_tipata
funzione_scalare = "funzione" nome "(" ingresso { "," ingresso } ")"
                   "restituisce" uscita corpo
ingresso    = parametro_intero [ intervallo ]
intervallo  = "da" estremo "a" estremo
estremo     = numero_con_segno | nome_costante | nome_parametro
nome_parametro = nome
uscita      = ( tipo_intero | "Logico" ) contratto
            | tipo_intero intervallo contratto_con_uscita
corpo       = blocco | blocco_locale
funzione_tipata = "funzione" nome [ variabili ] "(" parametro { "," parametro } ")"
                  "restituisce" tipo contratto blocco
parametro   = nome ":" tipo
contratto   = { requisito } [ misura ] garanzia { garanzia } { passo_di_prova }
contratto_con_uscita = { requisito } [ misura ] { garanzia } { passo_di_prova }
requisito   = "richiede" blocco
misura      = "diminuisce" blocco
garanzia    = "garantisce" blocco
passo_di_prova = "dimostra" blocco
blocco      = "{" { legame } espressione "}"
legame      = "sia" nome "=" espressione fine_riga
```

Nella specifica 0.1.0 la produzione `tipo_intero` distingue il tipo puro
`Intero`, che comprende tutti gli elementi di $\mathbb Z$, dal sottoinsieme
`Intero64` degli interi rappresentabili con segno su 64 bit.
L’[algebra di TALE](algebra.md) stabilisce quando un valore del primo
tipo può essere usato nel secondo. Il nome predefinito `Intero64` ha
precedenza su `nome` in posizione di tipo. Una dichiarazione di tipo con
quel nome è esclusa per mantenere univoca la lettura delle firme.

Scegli `funzione_scalare` per le firme ordinarie su interi. Per i moduli
con tipi composti e le funzioni generiche usa `funzione_tipata`.
La firma pubblica ordinaria specifica tipi concreti. Un valore logico
pubblico appare in un campo o nel dato di una variante. Le variabili di tipo
di una funzione privata si risolvono nelle istanze usate. I parametri
di una `funzione_scalare` sono interi. Una privata può restituire anche un
logico. Per un parametro privato `attivo: Logico` serve invece una
`funzione_tipata` in un modulo con composti o generici.
Per dimostrare che le [funzioni ricorsive](ricorsione.md) terminano,
il compilatore confronta la misura del problema corrente con quella
del problema affidato alla chiamata successiva.
Per [liste e alberi](alberi.md) si può dedurre la discesa dalla struttura.
La clausola `diminuisce` contiene un blocco che produce un valore intero.
Nelle visite strutturali
`lunghezza(dati)` e `nodi(dati)` hanno la forma di una chiamata e indicano
rispettivamente la lunghezza della lista e il numero di nodi interni
dell’albero. La misura deve essere non negativa e diminuire strettamente
a ogni richiamo.

La produzione `contratto` richiede almeno una clausola `garantisce`.
La produzione `contratto_con_uscita` consente di ometterle tutte perché
il risultato porta già un intervallo da dimostrare.
`risultato` è disponibile nelle garanzie e nei passi di prova.
I [predicati](contratti.md) si espandono anche nelle clausole.
Le chiamate ordinarie si scrivono nel corpo. I corpi con memoria e le
funzioni con viste hanno regole aggiuntive riportate più avanti.

## Intervalli dipendenti

```tale
costante capienza: Intero = 1024
pubblica funzione indice(lunghezza: Intero da 1 a capienza, posizione: Intero da 1 a lunghezza)
    restituisce Intero da 0 a lunghezza
    garantisce { risultato == posizione - 1 }
{ posizione - 1 }
```

Leggi la firma da sinistra a destra. La costante fissa il massimo della
lunghezza. La lunghezza effettiva fissa a sua volta il massimo della posizione.
Per `indice(3, 3)` gli ingressi sono ammessi e il risultato è 2. In
`indice(3, 4)` la posizione supera la lunghezza anche se 4 rientra nell’intervallo
da 1 a 1024 previsto per il primo parametro. Gli estremi sono inclusi.
Per ciascun ingresso `x` di tipo `Intero da basso a alto` il compilatore aggiunge
`richiede { x >= basso e x <= alto }`. Controlla questi requisiti nell’ordine
della firma prima di valutare i requisiti espliciti.

Nella specifica gli estremi si interpretano in $\mathbb Z$. L’intervallo seleziona i valori
del tipo dichiarato compresi fra i due estremi. Per esempio,
`Intero da 0 a 9223372036854775808` include l’estremo superiore.
Con `Intero64` e gli stessi estremi il massimo ammesso è 9223372036854775807,
perché si interseca l’intervallo con il supporto di `Intero64`.

Il lettore respinge il letterale 9223372036854775808 già nella firma.
Il massimo che puoi scrivere come estremo è 9223372036854775807.
Puoi usare anche una costante del file o un parametro intero precedente. Per l’uscita sono
visibili tutti i parametri interi. Il segno esplicito precede solo le cifre.
Sono validi `da -1 a +2` e `da 0 a capienza`. Il lettore rifiuta
`da 0 a -capienza`, `da 0 a lunghezza - 1` e due estremi numerici invertiti,
anche se provengono da costanti. Quando gli estremi dipendono dai dati,
la verifica controlla che il dominio abbia almeno un ingresso ammesso.

L’intervallo di uscita introduce la prima garanzia sul valore di `risultato`.
Solo in questo caso il contratto scalare può passare direttamente ai passi
di prova o al corpo. Le altre garanzie restano da provare tutte.
Togliendo la riga `garantisce` dall’esempio, il corpo `{ posizione }`
rispetterebbe l’intervallo e produrrebbe 3 per l’ultima posizione.
Con la riga presente la verifica lo respinge. Vedi [Contratti](contratti.md).

Gli intervalli si scrivono nelle firme scalari ordinarie, anche private.
Predicati, viste, sequenze, campi, funzioni generiche e firme su tipi
composti usano le loro produzioni senza questo suffisso.

## Tipi e valori composti

```ebnf
dichiarazione_tipo = struttura | variante
struttura     = "struttura" nome [ variabili ] "{" membro { "," membro } "}"
variante      = "variante" nome [ variabili ] [ "fino" "a" numero ]
                "{" opzione { "," opzione } "}"
variabili     = "[" nome [ "," nome ] "]"
tipo          = tipo_intero | "Logico" | nome [ tipi ]
tipi          = "[" tipo [ "," tipo ] "]"
membro        = nome ":" tipo
opzione       = nome [ "(" tipo ")" ]
costruzione   = nome [ tipi ] "{" dato { "," dato } "}"
dato          = nome ":" espressione
alternativa   = nome [ tipi ] "." nome [ "(" espressione ")" ]
```

Nella costruzione di una [struttura](tipi.md) scrivi ogni campo una volta.
Una [variante](varianti.md) porta un dato solo se l’opzione lo dichiara.
`fino a` indica una capienza da 1 a 127. In questa forma il primo caso è
senza dato. Per le istanze generiche conserva l’ordine dei parametri di tipo.
Per esempio, `variante Lista[T] fino a 8 { Fine, Nodo(Passo[T]) }` fissa
il numero massimo di nodi. Omettendo `fino a 8`, la stessa dichiarazione
può descrivere una lista percorsa fino a `Fine` nel profilo strutturale.
Per un albero binario senza capienza, il primo caso può portare un intero
e il secondo racchiude una struttura con due figli dello stesso tipo.

## Espressioni e precedenze

```ebnf
espressione   = disgiunzione [ "implica" espressione ]
disgiunzione  = congiunzione { "o" congiunzione }
congiunzione  = relazione { "e" relazione }
relazione     = somma { confronto somma }
confronto     = "==" | "!=" | "<" | ">" | "<=" | ">="
somma         = prodotto { ( "+" | "-" ) prodotto }
prodotto      = atomo { "*" atomo }
atomo         = primario { proiezione }
proiezione    = "." nome
primario      = numero | nome | "risultato" | "vero" | "falso"
              | "(" espressione ")" | "-" atomo | "non" relazione
              | scelta | esame | esame_variante | ripetizione
              | costruzione | alternativa | chiamata | uso_predicato
              | lettura | chiamata_con_vista
chiamata      = nome [ tipi ] "(" espressione { "," espressione } ")"
uso_predicato = nome "(" semplice [ "," semplice ] ")"
semplice      = nome | "risultato" | [ "-" ] numero
```

Il nome dichiarato distingue un predicato da una funzione. Una formula
passata come argomento a un predicato deve ridursi a un nome intero o a
un numero. `risultato` segue le regole del blocco in cui compare.
Il tipo del valore distingue la lettura di un byte da un argomento di
tipo tra parentesi quadre. Il punto dopo un valore seleziona un campo.
Dopo il nome di una variante introduce invece un’alternativa.

Le parentesi di raggruppamento conservano il valore semplice di un argomento
di predicato. Per esempio, se `positivo` ha un parametro, `positivo((x))`
è ammesso. Un legame locale si espande prima di questo controllo. Con
`sia prossimo = x + 1` la forma `positivo(prossimo)` contiene ancora una
somma. Per questa condizione scrivi direttamente `prossimo > 0`.

Il meno unario precede il prodotto. Il segno `+` si usa fra due termini
o davanti alle cifre di una costante dichiarata o di un estremo.
Per confrontare usa `==`. Il segno `=` introduce il valore di una costante,
di un legame o di una scrittura. Scrivi `0 <= x e x <= 9` per delimitare
un intervallo. Con `0 <= x <= 9` il secondo confronto riceve un logico.

Le ripetizioni nelle regole binarie raggruppano da sinistra. La ricorsione
a destra di `implica` dà a `a implica b implica c` il significato di
`a implica (b implica c)`. In `non x < 0 e pronto` la negazione comprende
il confronto. Per i tipi ammessi e i percorsi valutati vedi
[Espressioni e scelte](espressioni.md).

## Rami e ripetizioni

```ebnf
scelta        = "se" espressione blocco "altrimenti" ( blocco | scelta )
esame         = "esamina" espressione "{" caso { caso } "altrimenti" blocco "}"
caso          = "caso" ( [ "-" ] numero | nome_costante ) blocco
esame_variante = "esamina" espressione "{" ramo { ramo } "}"
ramo          = "caso" nome [ "(" nome ")" ] blocco
ripetizione   = "ripeti" quantita "volte" "da" espressione "applica" nome
quantita      = numero | nome_costante
nome_costante = nome
```

Il tipo del soggetto e la forma dei casi distinguono le due letture di
`esamina`. Su un intero puoi usare il nome di una costante del modulo per
abbreviare un numero. Due etichette che indicano lo stesso numero sono in
conflitto anche quando si scrivono in modo diverso. Il ramo finale
`altrimenti` copre tutti gli interi rimasti.

Su una variante copri tutte le alternative, ciascuna con il proprio ramo.
Scrivi `caso Fine { 0 }` per il caso vuoto e `caso Nodo(passo) { passo.testa }`
per legare il dato. Il nome fra parentesi è visibile nel blocco di quel ramo.

`ripeti` accetta da 1 a 47 passi, ciascuno da intero a intero. Il valore
dopo `da` diventa il primo argomento. Il nome dopo `applica` identifica
la funzione privata da chiamare.

## Spazi e prestiti locali

Quando una funzione scalare utilizza la [memoria locale](memoria.md),
`blocco_locale` prende il posto di `blocco` anche nei rami di `se`.
Ogni riga iniziale può introdurre un nome o scrivere un byte.
L’espressione conclusiva produce il valore del blocco.

```ebnf
blocco_locale = "{" { riga_locale } espressione "}"
riga_locale   = legame | risorsa | scrittura
risorsa       = "sia" nome "=" origine_locale fine_riga
origine_locale = "spazio" "(" quantita ")" | "sposta" nome
               | prestito | chiamata_con_vista
prestito      = ( "osserva" | "modifica" ) nome [ porzione ]
porzione      = "[" indice "," indice "]"
lettura       = ( nome | "risultato" ) posizione
scrittura     = "scrivi" nome posizione "=" espressione fine_riga
posizione     = "[" indice "]"
indice        = termine_indice { ( "+" | "-" ) termine_indice }
termine_indice = base_indice { "*" base_indice }
base_indice   = numero | nome | "-" base_indice | "(" indice ")"
```

`spazio` ammette da 1 a 4096 byte. Gli estremi del prestito includono il
primo indice ed escludono il secondo. Una lettura e una scrittura indicano
un solo byte. L’indice usa interi, costanti, parametri o nomi che si
espandono nelle operazioni indicate. Per usare un byte nell’indice leggilo
prima con `sia`. Il percorso locale ammette `se` per la scelta fra rami.
Ogni scrittura deve depositare un valore da 0 a 255. Il compilatore
controlla al massimo 64 percorsi, comprese le scelte dipendenti dagli indici.
Un indice variabile richiede limiti diretti sui parametri che lo determinano.
Se `posizione` vale 1 o 2, `osserva dati[posizione, posizione + 1]`
presta un solo byte e lo rende leggibile alla posizione zero della vista.

## Viste nelle firme

```ebnf
funzione_con_vista = "funzione" nome "(" parametro_locale { "," parametro_locale } ")"
                     "restituisce" tipo_locale
                     { "richiede" condizione_vista } { "garantisce" condizione_vista }
                     corpo_locale
parametro_locale = nome ":" tipo_locale
tipo_locale      = tipo_intero | "Vista" [ "modificabile" ]
condizione_vista = "{" espressione "}"
corpo_locale     = blocco_locale | "{" { riga_locale } uscita_vista "}"
uscita_vista     = nome | prestito | chiamata_con_vista
chiamata_con_vista = nome "(" argomento_locale { "," argomento_locale } ")"
argomento_locale = espressione | fonte_vista
fonte_vista      = nome | chiamata_con_vista
```

Le [firme con viste](viste.md) sono private e hanno almeno un parametro
`Vista` o `Vista modificabile`. Ogni clausola contiene una sola condizione
pura. Nelle garanzie su una vista restituita puoi leggere `risultato[0]`
se il primo byte è disponibile. Una firma con viste può omettere tutte le
clausole. Il compilatore controlla il corpo per ciascun uso e respinge
le chiamate cicliche.

Puoi calcolare un argomento intero anche con una [chiamata con
viste](viste.md#seguire-la-durata-attraverso-una-chiamata). In questo profilo
l’espressione scalare, dopo l’espansione, deve essere priva di chiamate
ordinarie. La stessa regola vale per il valore scritto da `scrivi`.

Per una vista passa il nome del proprietario, una vista o una chiamata
che restituisce una vista. Per esempio, `leggi(parte(fascia))` presta il
risultato di `parte` fino al ritorno di `leggi`. Una chiamata che restituisce
un intero può comparire nel calcolo scalare. Una vista restituita si può
legare con `sia`, inoltrare o restituire a sua volta. La sua origine deve
risalire a un parametro ancora vivo.

## Sequenze

```ebnf
mappa      = "funzione" nome "(" sorgente [ "," sorgente ] ")"
             "restituisce" sequenza
             "{" "per" "ogni" elenco "in" elenco "calcola" nome elenco "}"
sorgente   = nome ":" sequenza
sequenza   = "Sequenza" "di" tipo_intero
elenco     = "(" nome [ "," nome ] ")"
```

I tre elenchi hanno la stessa lunghezza della lista dei parametri.
Il primo assegna un nome nuovo e distinto all’elemento corrente di ogni
sequenza. Il secondo ripete i parametri della firma e il terzo i nomi del
primo elenco, sempre nello stesso ordine. Il contratto appartiene alla
funzione privata indicata dopo `calcola`.

Supponi di avere due sequenze, `prezzi` e `quantita`. In
`per ogni (p, q) in (prezzi, quantita) calcola costo(p, q)`, alla prima
applicazione `p` indica il primo prezzo e `q` la prima quantità. Alla
seconda applicazione entrambi i nomi si riferiscono alla posizione successiva.
L’ordine degli elenchi stabilisce quale valore riceve ciascun parametro di
`costo`.

## Scansione di byte

```ebnf
scansione  = "scansione" "{"
             [ "parole" "{" grafia { "," grafia } "}" ]
             [ "coordinate" "{" "riga" blocco "colonna" blocco "}" ]
             "direzione" blocco "inizio" blocco "iniziale" blocco
             "conserva" blocco "diminuisce" blocco "mentre" blocco
             [ "accetta" blocco ]
             "passo" blocco { passo_di_prova }
             "valore" blocco "stato" blocco "garantisce" blocco "}"
```

Per leggere la produzione [scansione](scansione.md) segui il percorso di un
byte. Prima di iniziare servono la direzione di lettura, la posizione di
partenza e il valore iniziale dello stato. La condizione `mentre` stabilisce
se eseguire un altro passo. Dopo il passo, il compilatore deve poter
dimostrare che l’invariante dichiarato con `conserva` vale ancora e che la
misura introdotta da `diminuisce` è scesa.

La scansione affianca una funzione pubblica che riceve due interi e
restituisce un intero. Tanto `parole` quanto `coordinate` richiedono
`accetta`. Scrivi da 1 a 63 grafie distinte in `parole`, con al massimo
254 prefissi distinti non vuoti. Le formule `dimostra` descrivono il
passaggio al nuovo valore dopo `passo`.

## Lettura dei sorgenti storici

Il lettore storico riconosce un file autonomo che inizia con `La funzione`.
Ignora la differenza tra maiuscole e minuscole e apre i commenti con
`;`. Le produzioni seguenti servono a leggere quei file per convertirli
alla [forma corrente](lessico.md).

```ebnf
storico    = "la" "funzione" nome "riceve" "un" "intero" nome "."
             "richiede" "che" frase "."
             promessa { promessa }
             "restituisce" frase "." { "dimostra" "che" frase "." }
promessa   = [ "se" frase "," ] "garantisce" "che" frase "."
frase      = unione { "o" [ "che" ] unione }
unione     = confronto_storico { "e" [ "che" ] confronto_storico }
confronto_storico = addizione { ( "sia" | "è" ) paragone addizione }
paragone   = "uguale" ( "a" | "al" | "alla" | "allo" )
           | "diverso" ( "da" | "dal" | "dalla" | "dallo" )
           | ( "minore" | "maggiore" ) ( "di" | "del" | "della" | "dello" )
           | "almeno" | "al" "massimo"
addizione  = moltiplicazione { ( "più" | "meno" ) moltiplicazione }
moltiplicazione = termine { "per" termine }
termine    = numero | [ articolo ] ( nome | "risultato" ) | "(" frase ")"
           | "meno" termine | "non" confronto_storico
           | "se" frase "allora" frase "altrimenti" frase
articolo   = "il" | "la" | "lo" | "l’" | "l'"
```

Nella conversione trasforma `se A, garantisce che B.` in
`garantisce { A implica B }`. Porta i passi `dimostra` fra le garanzie
e il corpo. Racchiudi ogni ramo fra graffe e ricontrolla la grafia dei
nomi, che nella forma corrente distingue le maiuscole.
