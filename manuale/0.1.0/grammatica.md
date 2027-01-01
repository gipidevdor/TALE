<!-- SPDX-License-Identifier: Apache-2.0 -->

# Grammatica di riferimento

Questa grammatica descrive come si compone un sorgente. Ogni regola,
detta **produzione**, ha un nome a sinistra del segno `=` e una descrizione
a destra. Se la descrizione occupa più righe, leggila fino all’inizio della
produzione successiva o alla fine del riquadro. Scrivi alla lettera ciò
che trovi fra virgolette. Per ogni nome senza virgolette cerca la regola
corrispondente e applicala nel punto in cui hai incontrato il nome.

Le produzioni descrivono la [specifica 0.1.0](specifica.md). Per leggere
il profilo eseguibile di `talec` sostituisci la produzione `tipo_intero`
con la sola alternativa `"Intero"` e attribuiscile i limiti di `Intero64`.
In una posizione che ammette nomi di tipi dichiarati il lettore dei
composti può leggere `Intero64` come nome utente. La specifica lo riserva
al tipo con segno. Per evitare un conflitto fra i due profili segui il
[lessico](lessico.md).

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

Per scegliere fra le produzioni rispetta queste condizioni di contesto.

| Profilo di `talec` | Produzioni pertinenti | Controllo che distingue le forme |
| --- | --- | --- |
| Interi con eventuali intervalli | `funzione_scalare` | Il lettore riconosce `da` subito dopo la base intera nella firma. |
| Strutture, varianti o generici | `dichiarazione_tipo` e `funzione_tipata` | Tutte le funzioni del modulo seguono la firma tipata. In `tipo` si ammettono nomi con argomenti di tipo. |
| Memoria locale | `blocco_locale` e `funzione_con_vista` | Una risorsa `spazio` introduce gli accessi locali. Le parentesi quadre di una lettura contengono un indice intero. |
| Trasformazione di sequenze | `mappa` e funzione scalare privata | La firma pubblica e gli elenchi hanno una o due posizioni corrispondenti. |

Di conseguenza un file che alterna una struttura e una funzione con
`x: Intero da 0 a 9` supera la lettura astratta di `programma`. Nel profilo
dei composti `parametro` termina al tipo e il lettore si arresta su `da`.
Per limitare il valore in quel profilo scrivi `x: Intero` e poi
`richiede { 0 <= x e x <= 9 }`. Se il limite concerne l’uscita, serve
una clausola `garantisce`. Il [controllo dei contratti](contratti.md)
decide poi se la proprietà vale.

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

In posizione di tipo, `tipo_intero` ha precedenza su `nome`. La specifica
riserva perciò `Intero64` al tipo predefinito ed esclude una dichiarazione
di tipo con quel nome. L’[algebra](algebra.md) descrive il passaggio da una
base all’altra. Prima di copiare la firma in un programma verifica la
[corrispondenza con la grafia di `talec`](specifica.md#valori-e-rappresentazioni-nella-0-1-0).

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

Per stabilire quali valori ammette una firma, interseca l’intervallo con
la base. Nella specifica, `Intero da 0 a 9223372036854775808` comprende
$2^{63}$. Con `Intero64` come base il massimo scende a $2^{63}-1$.

Quando scrivi il sorgente per `talec` devi poter esprimere anche gli estremi.
Il lettore respinge 9223372036854775808 già nella firma. Il massimo che
puoi scrivere è 9223372036854775807. Puoi usare una costante del file o un
parametro intero precedente. Per l’uscita sono visibili tutti i parametri
interi. Il segno esplicito precede solo le cifre.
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

La lista `variabili` introduce nomi distinti e `tipi` fornisce altrettanti
tipi nell’ordine della dichiarazione. La differenza fra un tipo e un valore
si vede in `Coppia[T, U]`. Nella dichiarazione `T` e `U` legano due nomi
locali. Nel tipo di un parametro gli stessi nomi devono essere già visibili.
L’EBNF ammette `Coppia[Intero]` ma, se `Coppia` richiede due argomenti, la
[formazione del tipo](tipi.md#formare-un-tipo-concreto) lo respinge. Il
compilatore può leggere anche un terzo argomento prima di segnalare l’errore
di arità. La produzione descrive le liste utilizzabili.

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
è ammesso. Per i nomi locali vale la [regola di espansione](contratti.md#dare-un-nome-a-una-condizione). Con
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

Una firma con viste è privata e ha almeno un parametro `Vista` o
`Vista modificabile`. Le clausole sono facoltative. Il capitolo sulle
[viste](viste.md) precisa quali letture sono ammesse in ciascuna condizione
e come si controllano le chiamate.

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

## Grammatica differenziale di R1

**Proposta di revisione.** Prendi tutte le produzioni dei riquadri EBNF
di questo capitolo nell’edizione 0.1.0. I nomi sono univoci nell’intero
capitolo. Elimina le produzioni seguenti, poi sostituisci per nome le
regole ridefinite qui sotto e aggiungi le nuove. Ogni altro nome conserva
esattamente la produzione di partenza. I tre simboli iniziali sono
`programma`, `dipendenza` e `storico`. Seleziona l’edizione e l’ingresso
prima della lettura. Per `storico` conserva anche il lessico storico.

```text
funzione_scalare funzione_tipata ingresso uscita corpo
funzione_con_vista parametro_locale condizione_vista corpo_locale uscita_vista
chiamata_con_vista argomento_locale fonte_vista
esame_variante uso_predicato semplice alternativa
tipo_locale contratto nome_parametro caso
struttura variante membro opzione
```

**Lessico R1.** Decodifica UTF-8, riconduci CRLF a LF, normalizza ogni
identificatore in NFC e confrontalo distinguendo maiuscole e minuscole.
Segnala entrambe le posizioni originali di due dichiarazioni coincidenti.
Il commento `//` termina prima di LF. Aggiungi un LF virtuale alla riga
finale incompleta. Consuma il fine riga nelle produzioni che lo richiedono,
altrove trattalo come spazio. Alla [lista di base](lessico.md) aggiungi
`Intero64`, `tipo`, `tipologia`, `dove`, `estendi`, `restringi`, `confrontabile` e
`additivo`. Se un vecchio programma usa una di queste parole come nome,
rinomina la dichiarazione e tutte le sue occorrenze prima di tradurlo.
Le parole contestuali valgono come terminali solo nella posizione prevista.
Riserva `Vista` e `Sequenza` come nomi di tipi predefiniti. Nella posizione
della rappresentazione, `struttura` e `variante` seguite da due punti
sono nomi di campo. Seguite da graffe, o da `fino a` nel caso della
variante, introducono la forma composta.

Leggi a ogni passo l’unità lessicale più lunga. Dunque `confrontabile2`
forma un unico nome e `<=` è un solo confronto. Conserva il fine riga dopo una direttiva,
una costante, un alias, un legame o una scrittura. Il commento finale può
occupare il resto di quella riga. I fine riga successivi valgono come spazi.
Nel programma moderno le cifre dei numerali sono ASCII. Per i nomi di R1
usa una lettera Unicode di categoria Lu, Ll, Lt, Lm o Lo in testa e poi
lettere delle stesse categorie, cifre ASCII o `_`. Verifica questa forma dopo
la normalizzazione del candidato. Durante la scansione includi nel candidato
anche i segni combinanti successivi alla prima lettera. Un segno rimasto
isolato dopo NFC dà errore nella sua posizione originale.

```text
programma = { direttiva } { costante } { predicato } [ scansione ]
            { dichiarazione } "pubblica" ( funzione | mappa ) { dichiarazione }
dichiarazione = dichiarazione_tipo | funzione
dichiarazione_tipo = alias | dichiarazione_tipologia
alias = "tipo" nome [ "(" parametro { "," parametro } ")" ] "=" tipo fine_riga
funzione = "funzione" nome [ variabili ] "(" formale { "," formale } ")"
           "restituisce" destinazione contratto_con_uscita blocco_locale
formale = nome ":" destinazione
destinazione = tipo | "Vista" [ "modificabile" ]
uscita_locale = espressione | prestito
blocco_locale = "{" { riga_locale } uscita_locale "}"
variabili = "[" astratto [ "," astratto ] "]"
astratto = nome [ ":" ( "confrontabile" | "additivo" ) ]
tipo = base [ intervallo | "dove" nome "{" espressione "}" ]
base = tipo_intero | "Logico" | applicazione
estremo = numero_con_segno | nome
```

### Come si legge una tipologia

**Proposta R1.** In `tipologia Byte { valore: Intero da 0 a 255 }` i
due punti introducono il tipo del campo. Sostituisci tutto il campo
con `struttura {}` e ottieni un prodotto senza campi. Con `variante {}`
ottieni una somma senza alternative. Togli ora la rappresentazione.
La dichiarazione che resta, `tipologia Byte {}`, manca della rappresentazione.

```text
dichiarazione_tipologia = "tipologia" nome [ generici ] [ indici_formali ]
                          "{" rappresentazione { costante } { predicato }
                          contratto_esterno { operazione } "}"
generici = "[" nome [ "," nome ] "]"
indici_formali = "(" parametro { "," parametro } ")"
parametro = nome ":" riferimento
rappresentazione = campo | prodotto_nominale | somma_nominale
campo = nome ":" riferimento
prodotto_nominale = "struttura" "{" [ campo { "," campo } ] "}"
somma_nominale = "variante" [ "fino" "a" numero ] "{" [ alternativa { "," alternativa } ] "}"
alternativa = nome [ "(" riferimento ")" ]
riferimento = tipo_intero [ intervallo ] | "Logico" | applicazione
applicazione = nome [ argomenti ] [ indici_effettivi ]
argomenti = "[" riferimento [ "," riferimento ] "]"
indici_effettivi = "(" indice_effettivo { "," indice_effettivo } ")"
indice_effettivo = indice | "+" numero
contratto_esterno = { requisito } { garanzia } { passo_di_prova }
operazione = "funzione" nome [ generici ] "(" parametro { "," parametro } ")"
             "restituisce" riferimento contratto_con_uscita blocco
```

Per ogni nuova [tipologia](tipologia.md) usa un solo nome esterno.
Partendo dalla specifica 0.1.0, per `struttura Punto { x: Intero, y: Intero }` scrivi
`tipologia Punto { struttura { x: Intero, y: Intero } }`. Sposta gli
eventuali parametri generici dopo il nome e conserva la capienza subito
dopo `variante`. Una variante vuota esclude la capienza. Le virgole
separano i campi o le alternative. Un contratto segue la rappresentazione
senza virgola, anche se comincia sulla stessa riga. Una costante interna
conserva il proprio fine riga. I tre scalari primitivi si leggono prima
dei nomi liberi. Un [alias](tipi.md#raffinamenti-componibili-di-r1) con
`tipo` abbrevia un tipo esistente e conserva la sua identità.

In `Vettore[Byte](3)` risolvi prima la famiglia, poi il tipo `Byte`
e infine la lunghezza 3. Confronta le due arità separatamente. Una lista
di lunghezza zero si omette. Un parametro di tipo si usa senza argomenti.
Dopo aver risolto il nome scegli il dominio sintattico degli indici.

- Per una famiglia nominale restringi ogni `indice_effettivo` alla produzione
  `estremo`. Ammetti un numerale con segno facoltativo, una costante o un
  parametro di valore già visibile. Per esempio `Indice(+3)` è ben formato,
  `Indice(1 + 2)` richiede prima di dare un nome alla lunghezza.
- Per un [alias indicizzato](tipi.md#raffinamenti-componibili-di-r1)
  esigi invece la produzione `indice`, con i vincoli del suo frammento
  aritmetico. In questa posizione `1 + 2` è lecito e `+3` è escluso.

Per gli indici formali ammetti interi, loro raffinamenti e tipologie con
il solo campo intero `valore`, eventualmente vincolato. Se il parametro
è `n: Naturale`, in `Indice(3)` costruisci l’indice formale con
`Naturale { valore: 3 }`. Lo stesso vale per una costante intera nella
posizione dell’indice. Verifica prima tutti i vincoli, poi sostituisci.
Nel corpo `n.valore` proietta la componente intera. Un parametro effettivo
già nominale deve avere l’identità richiesta. La costruzione implicita è
limitata ai numerali e alle costanti usati come indici.

Per specificare in un campo un vincolo `dove` usa un alias. La forma
diretta di `riferimento` consente un intervallo soltanto dopo una base
intera.

### Firme di modulo e operazioni associate

La produzione `dipendenza` eredita la nuova `funzione`. Per ogni firma
ordinaria di modulo senza intervallo di ritorno dopo l’espansione degli
alias esigi almeno una garanzia esplicita. Per `operazione` esigi la
garanzia salvo che il risultato riporti direttamente l’intervallo dopo
la base intera. Un intervallo genera la sua garanzia.
Un raffinamento `dove` si controlla sempre e da solo richiede ancora una
garanzia esplicita. Le private con viste possono omettere le clausole,
ammettono solo requisiti e garanzie e usano basi intere eventualmente
raffinate accanto alle viste. La [regola delle sequenze](#sequenze)
mantiene il contratto sulla privata. Riconosci `mappa` dal primo parametro
`Sequenza di`. La scansione conserva tutte le sue fasi e richiede
l’interfaccia numerica descritta [sopra](#scansione-di-byte).
Una modalità di esecuzione su nastro si seleziona fuori dal sorgente
e si controlla contro la firma della scansione.

`Vista modificabile` richiede una vista con facoltà di scrittura. Il
risultato di tipo vista è ammesso solo nella privata che riceve almeno una
vista. In un corpo con ritorno scalare esigi un’espressione conclusiva
del tipo dichiarato. Con ritorno in prestito ammetti il nome di una vista,
una chiamata che la restituisce oppure un prestito diretto. Per esempio
`{ osserva dati[1, 3] }` richiede `dati` nel contesto e il controllo della
[durata](viste.md#restituire-una-porzione) del risultato.

```text
primario = numero | nome | "risultato" | "vero" | "falso"
         | "(" espressione ")" | "-" atomo | "non" relazione
         | scelta | esame | ripetizione | costruzione | chiamata | lettura
         | conversione | caso_qualificato | chiamata_associata
conversione = ( "estendi" | "restringi" ) "(" espressione ")"
costruzione = applicazione "{" [ dato { "," dato } ] "}"
caso_qualificato = applicazione "." nome [ "(" espressione ")" ]
chiamata_associata = applicazione "." nome [ argomenti ]
                     "(" espressione { "," espressione } ")"
esame = "esamina" espressione "{" ramo { ramo } [ "altrimenti" blocco ] "}"
ramo = "caso" ( "-" numero | numero | nome [ "(" nome ")" ] ) blocco
origine_locale = "spazio" "(" quantita ")" | spazio_indicizzato | "sposta" nome | prestito
spazio_indicizzato = "spazio" "[" riferimento "]" "(" quantita ")"
scelta = "se" espressione blocco_locale "altrimenti" ( blocco_locale | scelta )
```

La produzione `spazio_indicizzato` appartiene alla proposta separata
sulla [memoria per elementi](tipologia.md). Se il profilo la esclude,
rimuovi quel ramo da `origine_locale` e la sua produzione. Per esempio
`spazio[Byte](1)` riserva una posizione, `spazio(1)` riserva un byte.
In entrambe le forme occorre inizializzare la posizione prima di leggerla.

**Risoluzione dei conflitti.** In R1 classifica ciascun uso una volta.
Al primo passaggio raccogli i nomi delle dichiarazioni di modulo e il
numero dei loro parametri. Conserva gli intervalli di testo delle firme e
dei corpi. Al secondo passaggio risolvi i nomi nelle firme, poi leggi ogni
corpo con la tabella delle firme già completa. Per un alias usato prima
della dichiarazione, visita la definizione alla prima richiesta. Marca
gli alias in corso di espansione per rilevare i cicli. Ogni ulteriore uso
può ripartire dalla definizione risolta e sostituire i soli argomenti.

Le regole seguenti scelgono la produzione e fissano i nodi dell’albero.
Se resta una doppia lettura, segnala un’ambiguità nella prima posizione
che le distingue. Il risolutore logico riceve soltanto un albero tipato
univoco. Lo stesso testo deve dare lo stesso albero anche con il risolutore
spento, prima della dimostrazione dei vincoli.

1. Rappresenta ogni applicazione di un nome di funzione o predicato con
   un unico nodo di chiamata. La firma decide fra predicato (controlla gli
   argomenti semplici della [regola originale](#espressioni-e-precedenze)),
   privata con vista e funzione ordinaria. Un legame con chiamata riceve
   il tipo dell’uscita.
   Dopo `sia x =` riserva `spazio` seguito da tonde o quadre alla risorsa.
   Una quadra con l’estensione disattivata dà errore in quella posizione.
   `osserva` e `modifica` seguiti da un nome iniziano un prestito, `sposta`
   introduce il trasferimento. Classifica il valore finale con le stesse
   regole. Per `sia x = f(d)` crea un legame anche se `f` restituisce una
   vista. La firma stabilisce il prestito. Limita scritture, prestiti e
   risorse ai corpi locali, con le
   [condizioni sulle viste](viste.md). In una scelta pura `blocco_locale`
   ammette soltanto legami seguiti dall’espressione conclusiva.
2. Risolvi il nome iniziale prima di consumare il suffisso. Una vista
   o un proprietario seguiti da `[i]` richiedono un indice. Una funzione
   generica seguita da `[T]` richiede tipi e poi la chiamata.
   Con testa di famiglia, le quadre forniscono gli argomenti di tipo e le
   tonde gli indici. In `Indice(3) { valore: 2 }` il 3 appartiene al tipo.
   Le graffe aprono la costruzione con tutti e soli i campi dichiarati,
   ciascuno una volta. Con zero campi scrivi ancora le graffe.
   Per `T.c` cerca `c` nella dichiarazione di `T`. Se è un’alternativa,
   esigi le tonde con un’espressione esattamente quando il caso porta
   un dato. Se è una funzione, esigi la chiamata e controlla gli argomenti
   espliciti. Un’operazione e un’alternativa della stessa tipologia
   devono avere nomi diversi.
   In `Opzione[Byte].Nessuno` usa quindi `caso_qualificato`. In
   `Intervallo.cardinalità(i)` usa `chiamata_associata`. Invece in
   `f(i).valore`, con `f` funzione, seleziona un campo del risultato
   della chiamata. Il punto dopo un valore proietta sempre un campo.
   Dopo la guardia o il soggetto di un esame le graffe aprono il blocco
   se il nome denota un valore. Quando il nome denota una tipologia,
   consuma prima la costruzione intera. Per esempio, leggi
   `se Byte { valore: 1 }.valore == 1 {`. La coppia di graffe delimita
   il dato. La graffa successiva apre il ramo.
   Rifiuta le collisioni fra nomi di tipi e di valori.
3. Il tipo del soggetto seleziona i casi. Su interi esigi costanti distinte
   e `altrimenti`. Su varianti esigi tutti i casi una volta, con il dato
   previsto e senza `altrimenti`. In entrambi i casi controlla tutti i rami.
   Occorre almeno un ramo. Per una variante vuota prova l’impossibilità
   del percorso. La scrittura `esamina v {}` è esclusa anche se conosci
   il tipo atteso del risultato.
4. Applica la priorità più alta alla proiezione, poi al meno prefisso,
   al prodotto, alla somma, ai confronti, a `non`, `e`, `o`, `implica`.
   Dopo `-` consuma il solo atomo con tutte le proiezioni. Dopo `non`
   consuma l’intera relazione fino al primo connettivo esterno. Così
   `-x.dato` calcola l’opposto del campo e `non x < 0` nega la relazione.
   Raggruppa
   gli operatori di pari precedenza da sinistra, salvo `implica` che associa
   a destra. `8 - 3 - 1` dà 4. In
   `falso implica vero implica falso` ottieni vero, mentre con le prime
   due proposizioni raggruppate ottieni falso. Un confronto di ordine con
   un logico fallisce al controllo dei tipi.
5. Registra le [conversioni](algebra.md#conversioni-esplicite-in-r1) come
   nodi nell’albero tipato. In posizione di estremo, un segno davanti alle
   cifre appartiene al numero con segno. Anche nelle espressioni determina
   prima il valore del letterale con il suo segno e poi la sua base.
   Distingui `-9223372036854775808` dall’opposto di un parametro che già
   vale $-2^{63}$. L’opposto di quel parametro supera `Intero64` quando
   il calcolo avviene sulla base limitata. In una garanzia l’inclusione
   negli interi matematici precede il cambio di segno.
   Un nome dopo `da` e dopo `a` si risolve nella costante o nel parametro
   precedente. Due risoluzioni concorrenti danno errore di nome ambiguo.
   Per il frammento storico conserva la precedenza delle produzioni storiche.

**Nomi in R1.** Nello stesso file tipi, alias, costanti, predicati e funzioni
usano nomi distinti. Rifiuta una dichiarazione che nasconde un nome già
visibile, anche dopo la normalizzazione. `vero` e `falso` sono sempre
letterali in R1. Quando traduci un [parametro omonimo](lessico.md) dagli
esempi attuali, rinominalo insieme ai suoi usi prima di leggere la nuova
forma. I campi e le etichette appartengono alla rispettiva dichiarazione
e si risolvono in base al tipo del proprietario. In `caso Guasto(c)`
la variante dichiara `Guasto` e il ramo introduce `c`. In `caso scarto`
con soggetto intero, `scarto` deve essere una costante del file.

**Nomi interni.** Leggi i parametri della tipologia da sinistra a
destra, poi la rappresentazione. Rifiuta ripetizioni nello stesso gruppo
di campi o di alternative. Nella variante riserva `valore` all’elemento
completo durante il contratto esterno. Rifiuta collisioni con un parametro
di famiglia o un nome visibile nello stesso contratto. In un prodotto
`valore` resta un possibile nome di campo. Costanti e predicati interni diventano visibili
alle dichiarazioni successive del corpo. Un predicato interno vede anche
i parametri della famiglia
e lega esplicitamente i propri argomenti. Il contratto esterno vede i campi, oppure `valore`
per la variante completa. In una funzione associata accedi agli elementi
tramite parametri espliciti. I nomi dei campi restano proiezioni.
Limita `risultato` alle garanzie e alle prove della singola funzione e
`diminuisce` al suo contratto. Raccogli insieme le firme delle operazioni
prima di controllarne i corpi. Per la validità dei contratti e le prove
vedi [la dichiarazione di una tipologia](tipologia.md).

Con `Famiglia[A](n).f[B](x)` controlla separatamente i parametri
di `Famiglia` e quelli di `f`. Fornisci tutti gli argomenti di tipo di
ciascun gruppo dichiarato. Per `f` con un parametro di tipo rifiuta
`Famiglia[A](n).f(x)` anche se il tipo di `x` determina un’unica soluzione.
Se l’operazione è priva di parametri generici ometti le sue quadre.
Un’alternativa priva di dato si scrive senza tonde, una funzione associata
richiede almeno un argomento.

**Moduli.** Una sola funzione pubblica concreta per file. Le operazioni
associate appartengono alla rispettiva tipologia. Completa il programma
con un ingresso pubblico, come nella [funzione `conta`](tipologia.md). Le firme private
sono visibili nell’intero file, compresi gruppi ricorsivi provati insieme.
Un parametro di funzione diventa visibile dopo la formazione del proprio
tipo, fino alla fine della funzione. I parametri di tipo valgono per la dichiarazione
che li introduce. Gli alias possono richiamare altri alias purché il grafo
delle espansioni sia aciclico. Un predicato di modulo può usare solo
costanti, i propri parametri, legami locali e predicati precedenti nello stesso file.
Un legame entra nel contesto dopo il fine riga e termina alla chiusura del
blocco. Il nome di ramo resta locale. `risultato` è visibile nelle garanzie
e nei passi di prova. Costanti e predicati di modulo precedono le dichiarazioni.
Una costante deve appartenere alla sua base. Il predicato è puro, logico
e privo di ricorsione. Una dipendenza esporta la sola
funzione omonima con firma scalare chiusa e contratto completo. Sono esclusi
tipi dichiarati, alias, firme generiche, viste e ulteriori importazioni
nella dipendenza. Valgono i [limiti di caricamento](funzioni.md) correnti.
Rifiuta collisioni e versioni discordi prima di verificare le chiamate.

Il caricatore cerca il nome di `usa` nella cartella del file principale
e controlla separatamente ogni dipendenza. Importa anche la base numerica
di ogni nodo del contratto esportato. Se due moduli usano `soglia` come
costante privata, la formula esportata conserva il riferimento al modulo
di origine. Aggiungere una costante omonima nel chiamante lascia invariato
il contratto già risolto. Sostituire il valore nel file della dipendenza
richiede invece di verificare di nuovo i suoi chiamanti.

**Controllo della sovrapposizione.** La frase
`funzione identita(x: Intero64) restituisce Intero64 garantisce { risultato == x } { x }`
ammette sia `funzione_scalare` sia `funzione_tipata` nella 0.1.0. In R1
segue solo `funzione` e il corpo è il riferimento al parametro intero.
Aggiungi in testa `tipologia Punto { struttura { ascissa: Intero64 } }`. L’unico nome
nuovo non ricorre nella funzione, quindi risoluzione, tipi e obblighi della
funzione coincidono. Invece in `talec` la presenza del composto seleziona
un altro lettore per tutto il modulo. Per osservare la differenza usa
`Intero` e aggiungi `da 0 a 9` al parametro. Nella 0.1.0 ometti l’involucro
`tipologia Punto { … }` e scrivi il nome dopo `struttura`.

**Comportamento osservato.** In una cartella temporanea salva il sorgente
seguente in `identita.tale`. Esegui dalla radice `./talec PERCORSO/identita.tale --verifica`
sostituendo `PERCORSO` con la cartella.

```tale
pubblica funzione identita(x: Intero da 0 a 9) restituisce Intero garantisce { risultato == x } { x }
```

```tale rifiuta: qui mi aspetto «)»
struttura Punto { ascissa: Intero }
pubblica funzione identita(x: Intero da 0 a 9) restituisce Intero garantisce { risultato == x } { x }
```

Le due prove danno rispettivamente codice 0 e 1, con arresto sul `da`
alla colonna 38 della seconda riga. Togliendo l’intervallo in entrambe,
il comando verifica entrambe le versioni. Il limite viene dal
[lettore di modulo](../../tale/modello.py) che sceglie la
[lettura delle firme](../../tale/tipi.py) prima di entrare nella funzione.

**Verifica della grammatica.** Partendo dai tre ingressi marca a ogni passo
i nomi letti a destra delle produzioni già raggiunte. I terminali e le
descrizioni lessicali sono foglie. Il controllo dei riferimenti conclude
quando l’insieme smette di crescere. Il controllo eseguito sulle dipendenze
delle regole raggiunge le 105 produzioni originarie, le 104 di R1 e
le 105 di R1 con memoria per elementi. Una produzione mancante o irraggiungibile
invalida la composizione. Il controllo dei conflitti sopra riguarda le forme
elencate. Rimane da provare l’unicità per tutte le combinazioni di profili
mediante un lettore R1 e il confronto degli alberi risolti.

### Come ripetere il controllo delle produzioni

Per provare una modifica alla grammatica, salva questo programma Python
in una cartella temporanea ed eseguilo dalla radice del progetto. Legge
l’EBNF della 0.1.0, applica le sostituzioni di R1 e percorre i rimandi
a partire dai tre simboli iniziali. Si ferma sul primo nome mancante
o ripetuto e segnala le produzioni rimaste fuori dalla visita.

```python
from pathlib import Path
import re

testo = Path("manuale/0.1.0/grammatica.md").read_text(encoding="utf-8")
base, revisione = testo.split("## Grammatica differenziale di R1", 1)
blocchi = re.findall(r"```text\n(.*?)\n```", revisione, re.S)

def produzioni(blocchi):
    regole = {}
    for blocco in blocchi:
        frasi = re.split(r"^(\w+)\s*=", blocco, flags=re.M)
        assert not frasi[0].strip()
        for nome, corpo in zip(frasi[1::2], frasi[2::2]):
            assert nome not in regole, nome
            rinvii = re.sub(r'"[^"]*"|\?[^?]*\?', "", corpo)
            regole[nome] = set(re.findall(r"\b\w+\b", rinvii))
    return regole

def visita(regole):
    visti = set()
    da_leggere = {"programma", "dipendenza", "storico"}
    while da_leggere:
        nome = da_leggere.pop()
        visti.add(nome)
        da_leggere.update(regole[nome] - visti)
    assert visti == set(regole), set(regole) - visti
    return len(visti)

regole = produzioni(re.findall(r"```ebnf\n(.*?)\n```", base, re.S))
print(visita(regole))
for nome in blocchi[0].split():
    del regole[nome]
modifiche = produzioni(blocchi[1:])
sostituite = {
    "programma", "dichiarazione", "dichiarazione_tipo", "funzione",
    "blocco_locale", "variabili", "parametro", "tipo", "estremo", "primario",
    "costruzione", "esame", "ramo", "origine_locale", "scelta",
}
assert modifiche.keys() & regole.keys() == sostituite
regole.update(modifiche)
senza_spazi_tipati = regole.copy()
del senza_spazi_tipati["spazio_indicizzato"]
senza_spazi_tipati["origine_locale"] = regole["origine_locale"] - {"spazio_indicizzato"}
print(visita(senza_spazi_tipati))
print(visita(regole))
```

Le tre righe attese sono `105`, `104` e `105`. Il programma controlla anche
che una nuova produzione per una tipologia non sostituisca per sbaglio una
regola delle espressioni. Per esempio, chiamare `somma` la produzione
`somma_nominale` cancellerebbe l’addizione. Per mettere alla prova il controllo
cambia `conversione` in `conversone` soltanto dove la regola di
`primario` la richiama. Lavora su una copia della grammatica e indica
il suo percorso all’inizio del programma. La visita cerca
`conversone` e fallisce anche se il numero delle dichiarazioni è identico.
L’unicità di lettura richiede un controllo ulteriore sulle frasi. Riprendi
l’esempio di `identita` e confronta i nodi che restano dopo la risoluzione.
