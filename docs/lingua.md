<!-- SPDX-License-Identifier: Apache-2.0 -->

# La lingua di TALE

Un file `.tale` contiene una funzione pubblica e fino a quindici funzioni
private. La firma presenta i dati, il contratto dice che cosa promette la
funzione e il corpo calcola il valore.
Per ogni intero positivo la funzione seguente restituisce il suo precedente.
Per zero restituisce zero.

```tale
pubblica funzione precedente(numero: Intero) restituisce Intero
    richiede { numero >= 0 }
    garantisce { risultato >= 0 }
    garantisce { risultato <= numero }
    dimostra { numero == 0 o risultato < numero }
{
    se numero == 0 { 0 } altrimenti { numero - 1 }
}
```

Con `numero` uguale a 3 ottieni 2. Con 0 ottieni 0. Il requisito esclude
gli interi negativi. Se calcolassi sempre `numero - 1`, per 0 otterresti
−1 e violeresti la prima garanzia.

## Sessione interattiva

Avvia `./talec` senza argomenti. Dopo `tale>` scrivi un’espressione di tipo
`Intero` o `Logico` e premi Invio. Quando compare `...`, continua sulla riga
successiva. Puoi incollare la funzione `precedente` qui sopra, completa di
contratto. Dopo la verifica puoi chiamare le funzioni scalari della sessione,
anche quelle dichiarate con `pubblica`.

```text
tale> sia numero = precedente(3)
2
tale> precedente(numero)
1
tale> numero == 2
vero
```

Il legame `sia` stampa il valore e lo conserva con un nome immutabile.
Puoi anche dichiarare una `costante` come in un file. Prova `precedente(-1)`:
TALE segnala la violazione del requisito. Puoi ripetere `precedente(numero)`
e ottenere ancora 1. I nomi già accettati restano disponibili dopo un errore.

Con **↑** e **↓** scorri anche le istruzioni delle sessioni precedenti.
Puoi modificare una frase richiamata prima di premere Invio. Ogni blocco
su più righe occupa una sola voce. Il terminale aggiunge le istruzioni a
`~/.talec_cronologia`, un file personale creato con permessi `0600`.
Alla riapertura TALE carica il testo e attende Invio per eseguirlo.
Per ritrovare un legame, richiama la sua dichiarazione e premi Invio.
I dati passati con un tubo o da un file restano fuori dalla cronologia.

Con **Tab** completi i nomi dei legami, delle costanti
e delle funzioni già accettati. Per esempio, dopo `sia numero = 2` scrivi
`num`, premi Tab e aggiungi ` + 1` per ottenere 3.

Con `:aiuto` leggi i comandi, con `:azzera` cancelli le definizioni della
sessione e con `:esci` o Ctrl+D la chiudi.

### Caricare un file nella sessione

Scrivi `:carica` seguito dal percorso del sorgente. Puoi usare un percorso
relativo alla cartella di avvio, un percorso assoluto o `~/`. Se il nome
contiene spazi, puoi racchiuderlo tra virgolette.

```text
tale> :carica esempi/area.tale
Puoi chiamare area(misura), quadrato(lato).
tale> sia lato = 5
5
tale> area(lato)
25
tale> quadrato(lato) + 1
26
```

TALE verifica i contratti dell’intero modulo prima di aggiungere i nomi.
Puoi chiamare sia la funzione pubblica sia le private scalari dichiarate
nel file. Le dipendenze indicate con `usa` si risolvono accanto al sorgente
e restano locali al modulo. Il prompt accetta espressioni scalari. Per i
dati composti e le sequenze usa il [comando con il sorgente](../README.md).

Puoi caricare più file e usare le funzioni in nuove definizioni.
Se un nome è occupato o una prova fallisce, la sessione conserva tutti
i nomi precedenti e scarta l’intero caricamento. Prova `area(101)` e poi
`area(5)`. La prima chiamata viola la precondizione, la seconda restituisce 25.
Per rileggere il file dopo una modifica, usa `:azzera` e ripeti `:carica`.

## Una costante per tutto il file

```tale
costante soglia: Intero = 123
pubblica funzione limita(valore: Intero) restituisce Intero
    garantisce { risultato <= soglia }
    garantisce { risultato == valore o risultato == soglia }
{
    se valore > soglia { soglia } altrimenti { valore }
}
```

Con 124 ottieni 123. Cambiando la dichiarazione in `costante soglia: Intero = -3`
ottieni −3 sullo stesso ingresso. Il compilatore sostituisce ogni uso del nome
con il numero dichiarato, anche nei contratti e nelle etichette `caso`.

Scrivi una dichiarazione per riga dopo le eventuali direttive `usa` e prima
delle funzioni. Serve un solo numero decimale a 64 bit con segno facoltativo.
Il lettore respinge `costante soglia: Intero = 120 + 3` sulla stessa riga.
La costante è immutabile e visibile solo nel proprio file. Scegli un nome
distinto dalle funzioni dell’unità e dalle altre costanti, dai parametri e
dai legami locali del file. Due file possono assegnare valori diversi allo
stesso nome di costante.

## Una frase, una lettura

Scegli un nome che descriva la grandezza, per esempio `lato` nel calcolo
dell’area di un quadrato. Scrivi gli estremi in modo che sia chiaro quale ramo
include il valore di soglia. Nella [funzione a gradini](../esempi/gradino.tale),
`indice < 6` è vero per 5 e falso per 6. Il risultato passa da 0 a 7.

Queste due espressioni differiscono soltanto per le parentesi.

```tale
2 * lato + 1
2 * (lato + 1)
```

Con `lato` uguale a 3 la prima vale 7, la seconda 8. Quando una forma
nuova ammette due letture, scegli un ingresso che le distingua e controlla
il raggruppamento prima di adottarla.

## Come si scrivono le parole

Il sorgente è in UTF-8. Il [lettore](autocompilazione.md#chi-prepara-il-testo-nfc) normalizza il testo in forma NFC e
distingue maiuscole e minuscole. `metà` e `Metà` sono nomi distinti. Un nome
inizia con una lettera e prosegue con lettere, cifre o trattini bassi,
come in `indice_2`. Spazi e a capo separano le parole. Il commento
`//` termina a fine riga.

Nel [lettore di avvio](autocompilazione.md#dove-finisce-un-identificatore)
gli intervalli indicano byte del documento originale. In `x unità_2)` il
nome `unità_2` inizia a 2 e finisce a 10, appena prima della parentesi.
Il [dizionario di avvio](../compilatore/avvio.tale) distingue un nome
completo come `se` da `se2`, `se_` e `Se`. Riconosce anche le parole di
contesto. Ad esempio `vero` può ancora indicare un parametro.

Le parole riservate sono

```text
pubblica  funzione  restituisce  Intero  Logico  costante
richiede  garantisce  dimostra  risultato
se  altrimenti  non  e  o  implica  sia  esamina  caso  ripeti  predicato
```

Alcune parole acquistano significato dalla posizione. `struttura` e
`variante` introducono dichiarazioni di tipo e possono anche dare il nome
a un parametro. Per esempio,
[`usa`](sintassi.md#usare-una-funzione-di-un-altro-file) introduce un modulo
in testa al file. Dopo il numero di ripetizioni, `volte da` introduce il
valore iniziale e `applica` indica la funzione da eseguire a ogni passo.

Il segno `=` introduce il valore di una costante o di un [legame locale](#dare-un-nome-a-un-calcolo).
Per confrontare due interi usa `==`.

## Forma di una funzione

Nella grammatica le virgolette racchiudono il testo da scrivere. Le
parentesi quadre indicano una parte facoltativa, le graffe una ripetizione
anche vuota, la barra verticale una scelta. Le parentesi tonde fuori dalle
virgolette raggruppano le alternative. Una regola continua sulle righe
rientrate. `nome` indica un identificatore libero secondo il lessico qui sopra.

```ebnf
programma = { "usa" nome fine_riga } { costante } { dichiarazione_tipo } { predicato }
            [ scansione ] { privata } "pubblica" ( funzione | mappa ) { privata }
privata   = funzione | funzione_con_vista
costante  = "costante" nome ":" "Intero" "=" [ "+" | "-" ] numero fine_riga
predicato = "predicato" nome "(" parametro [ "," parametro ] ")" blocco
funzione  = "funzione" nome [ variabili ] "(" ingresso { "," ingresso } ")"
            "restituisce" ( tipo | intero_limitato )
            { "richiede" blocco }
            [ "diminuisce" blocco ]
            { "garantisce" blocco }
            { "dimostra" blocco }
            blocco
ingresso  = nome ":" ( tipo | intero_limitato )
intero_limitato = "Intero" "da" estremo "a" estremo
estremo   = [ "+" | "-" ] numero | nome
parametro = nome ":" tipo
blocco    = "{" { "sia" nome "=" espressione fine_riga } espressione "}"
```

La regola [`mappa`](#un-calcolo-per-ogni-elemento) descrive l’ingresso
su sequenze. Per un singolo calcolo puoi scrivere nella firma pubblica
uno o più parametri e un risultato. Ogni ingresso può essere un `Intero` o un
[tipo composto](#campi-alternative-e-parametri-di-tipo) concreto.
Gli ingressi possono occupare insieme fino a 256 parole da 64 bit dopo la
separazione dei campi. Il risultato può occuparne fino a 128.
Un intero occupa una parola.
Un campo può avere tipo `Logico`. La firma pubblica deve determinare tutti
i tipi prima di leggere i dati. Per esempio, puoi restituire `Esito[Intero]`.
Con `Esito[T]` la scelta di `T` resterebbe aperta.

La funzione pubblica è l’ingresso del programma. Le altre sono private.
Puoi dichiararle in qualsiasi ordine. I nomi delle funzioni sono distinti.
Ogni funzione vede i propri parametri, che devono avere nomi distinti.
Quando il file contiene più funzioni, un parametro non può prendere il nome
di una delle funzioni del file, anche se il corpo non la chiama.
Il nome `risultato` indica il valore del corpo e si può usare solo in
`garantisce` e `dimostra`. Il corpo è l'ultimo blocco. Il suo valore è
il valore restituito.

- **Ingresso.** I limiti dei parametri e le clausole `richiede` si uniscono
  con `e` nell’ordine scritto. Almeno un ingresso deve soddisfarli tutti.
  Senza limiti né requisiti espliciti sono ammessi tutti gli ingressi.
- **Promesse.** Per ogni ingresso ammesso il risultato deve rispettare
  ciascuna garanzia. Per promettere B quando vale A, scrivi `A implica B`.
  Per esempio, `garantisce { indice >= 6 o risultato == 0 }` assicura
  che il risultato sia zero per ogni indice minore di 6.
- **Dimostrazione.** Il verificatore prova i passi `dimostra` nell'ordine
  scritto prima di controllare le garanzie. Ogni passo provato diventa
  disponibile per i successivi. La [guida alla verifica](verifica.md)
  spiega come leggere un controesempio.

Il [massimo](../esempi/massimo.tale) accetta due interi senza restrizioni.
La terza garanzia esclude chi restituisce un valore più grande di entrambi.

### Intervalli nella firma

Per indicare le posizioni di una fila scrivi `posizione: Intero da 1 a lunghezza`.
Entrambi gli estremi sono inclusi. Questo parametro aggiunge il requisito
`posizione >= 1 e posizione <= lunghezza`. Sul tipo di ritorno,
`restituisce Intero da 0 a lunghezza` aggiunge la garanzia
`risultato >= 0 e risultato <= lunghezza`. Solo con un intervallo sul risultato
puoi omettere tutte le clausole `garantisce` della funzione ordinaria.

Ogni estremo può essere un numero intero con segno facoltativo, una costante
intera del modulo o un parametro `Intero` già dichiarato. Per il risultato
puoi usare qualsiasi parametro intero della funzione. Questa forma vale
nelle firme scalari ordinarie. Sono escluse le firme con viste, i generici,
i tipi composti e le sequenze.

In [indice](../esempi/indice.tale) la prima posizione corrisponde all’indice
zero. Per una fila di tre elementi la posizione 3 dà 2. La posizione 4
viola il requisito. Alla chiamata di `precedente` il compilatore dimostra
che `posizione` è compresa fra 1 e 1024. La garanzia esplicita distingue
l’indice esatto dagli altri valori ammessi dall’intervallo del risultato.

Prima di valutare i `richiede` scritti, il programma controlla gli intervalli
di ingresso nell’ordine della firma. Con `n: Intero da 0 a 10` puoi quindi
scrivere `richiede { n + 1 <= 10 }` senza rischiare di sommare 1 al massimo
intero. Il limite sul ritorno è un obbligo di prova. Una funzione che promette
`Intero da 0 a n` e restituisce `n + 1` fallisce anche se tutte le altre
garanzie sono vere. Per le regole di inclusione e una derivazione ricontrollabile
vedi [Interi raffinati nelle firme](prove.md#interi-raffinati-nelle-firme).

## Come presto una parte di uno spazio?

Nel corpo di una funzione scalare puoi affidare una parte di un blocco
a un nome locale. In [prestito](../esempi/prestito.tale) il primo intervallo
contiene il tono e il secondo riceve il suo negativo.

```tale
sia dati = spazio(8)
scrivi dati[0] = tono
sia blocco = sposta dati
sia ingresso = osserva blocco[0, 4]
sia uscita = modifica blocco[4, 8]
scrivi uscita[0] = 255 - ingresso[0]
uscita[0]
```

`spazio` crea un proprietario, `sposta` trasferisce la proprietà.
`osserva` offre una lettura condivisa, `modifica` un accesso esclusivo.
Se ometti gli estremi, il prestito copre l’intera origine. Il primo estremo
è incluso, il secondo è escluso. Gli indici partono da zero rispetto
alla vista corrente. Una lettura restituisce una copia del byte come
`Intero`. Un byte scritto deve valere da 0 a 255 su ogni ingresso ammesso.
Nella funzione dell’esempio, `richiede { 0 <= tono e tono <= 255 }` basta
per entrambe le scritture.

Nel corpo e nei rami di `se` la regola del blocco ammette anche queste forme.

```text
blocco_locale = "{" { legame | scrittura } espressione "}"
legame        = "sia" nome "=" ( espressione | risorsa ) fine_riga
risorsa       = "spazio" "(" capienza ")" | "sposta" nome
              | ( "osserva" | "modifica" ) nome [ "[" indice "," indice "]" ]
scrittura     = "scrivi" accesso "=" espressione fine_riga
accesso       = nome "[" indice "]"
capienza      = numero | nome_di_costante_intera
indice        = espressione_intera
```

Ogni blocco contiene da 1 a 4096 byte inizialmente illeggibili. Le viste
possono derivare da altre viste e terminano all’ultimo uso su ogni percorso.
La fine dell’ambito rilascia automaticamente il blocco attraverso il suo
ultimo proprietario. Uno spazio resta locale. Una funzione privata può
restituire una vista derivata da un parametro.
TALE controlla fino a 64 percorsi locali compresi i rami di corto circuito.
Il controllo considera anche i rami sintattici che il contratto potrebbe
escludere. Per il valore del byte usa le condizioni del percorso.
Nelle scritture usa espressioni scalari senza chiamate.
Per questa forma scegli un modulo con funzioni scalari e `se` per i bivi.
Le [regole di memoria](memoria.md) spiegano come leggere la diagnosi.

### Come scelgo una posizione durante l’esecuzione?

In [finestra](../esempi/finestra.tale) il chiamante scrive due byte e poi
sceglie quale leggere. La posizione è relativa all’inizio della fascia.

```tale
funzione scegli(dati: Vista, indice: Intero) restituisce Vista
{
    sia fascia = osserva dati[1, 4]
    osserva fascia[indice, indice + 1]
}
```

Per gli estremi di `osserva` e `modifica`, le letture e le scritture puoi
usare numeri, costanti, parametri interi e legami `sia`. Puoi sommare,
sottrarre, moltiplicare, cambiare segno e raggruppare con le parentesi.
Ogni calcolo intermedio deve rientrare nei 64 bit con segno.

Se l’indice dipende da un ingresso, indica i limiti nella funzione chiamante.
Con `richiede { 1 <= posizione e posizione <= 2 }` il compilatore controlla
i due casi. Riconosce confronti diretti con estremi costanti, anche stretti
o invertiti, ed eguaglianze unite con `e`. Combina i valori dei parametri
che determinano gli indici con i rami del corpo entro i 64 percorsi locali.
La capienza di `spazio` richiede un numero o una costante intera.

### Come passo una vista a una funzione?

Nel modulo di [viste](../esempi/viste.tale) la firma dice chi può scrivere.
Il corpo indica da quali byte deriva il risultato.

```tale
funzione parte(dati: Vista) restituisce Vista
{
    osserva dati[1, 3]
}
```

```text
funzione_con_vista = "funzione" nome "(" parametro_locale { "," parametro_locale } ")"
                     "restituisce" ( "Intero" | tipo_prestito )
                     { "richiede" blocco } { "garantisce" blocco }
                     "{" { legame | scrittura } ( espressione | ritorno_vista ) "}"
parametro_locale   = nome ":" ( tipo_prestito | "Intero" )
tipo_prestito      = "Vista" [ "modificabile" ]
invocazione        = nome "(" argomento { "," argomento } ")"
argomento          = nome | invocazione | espressione_intera
ritorno_vista      = nome | ( "osserva" | "modifica" ) nome [ "[" indice "," indice "]" ]
                   | invocazione
```

Una funzione privata con almeno un parametro di vista può restituire
`Intero`, `Vista` o `Vista modificabile`. Passa uno spazio, una vista o il
risultato di un’altra chiamata con vista. Con `sia campione = parte(fascia)`
dai un nome al risultato. Puoi anche scrivere `leggi(parte(fascia))`.
Gli argomenti si valutano da sinistra a destra. All’ingresso della funzione
si aprono insieme i prestiti dei parametri. Sono ammesse letture condivise.
Una vista modificabile richiede accesso esclusivo alla propria porzione.

L’ultima espressione di una funzione che restituisce una vista ne determina
l’origine. Restituire direttamente il nome di un parametro presta l’intero
intervallo con il permesso dichiarato. Il permesso può restringersi.
Le clausole pure `richiede` e `garantisce` possono leggere i byte, compreso
`risultato[0]` quando il risultato è una vista. Il compilatore verifica
ciascuna chiamata nel suo contesto. Le funzioni con viste devono essere
usate, private nello stesso modulo e prive di richiami ciclici.
La funzione pubblica restituisce il valore scalare.

## Dare un nome a una proprietà

Un predicato associa uno o due interi a una condizione. In
[traiettoria](../esempi/traiettoria.tale) la stessa proprietà esprime
il dominio di ogni passo e il fatto che l'uscita resta nel dominio.

```tale
predicato ammesso(valore: Intero) {
    valore >= 0 e valore <= 1000
}
```

Dichiara i predicati dopo le costanti, prima delle funzioni. Nel corpo
si possono usare parametri, costanti, legami locali e predicati definiti
prima. Ogni definizione deve produrre una condizione. Un predicato resta
locale al file. Il lettore sostituisce simultaneamente i parametri con
i valori indicati nel punto d’uso. Puoi quindi scrivere
`richiede { ammesso(n) }` e `garantisce { ammesso(risultato) }`.
Usa ogni parametro almeno una volta. Passa soltanto nomi interi o numeri. La stessa regola vale in un ramo e
in un passo di prova. Il nome di un predicato deve essere distinto da
quello di una funzione.

Le [prove di sostituzione](../prove/test_predicati.py) confrontano
l’immagine nativa della formula esplicita con quella scritta per nome.
Le operazioni di una formula seguono le regole del blocco che la contiene.
Una proprietà nel corpo o in una precondizione può quindi richiedere
la dimostrazione di assenza di traboccamento.

## Espressioni e precedenze

```ebnf
espressione = disgiunzione [ "implica" espressione ]
disgiunzione = congiunzione { "o" congiunzione }
congiunzione = relazione { "e" relazione }
relazione = somma { confronto somma }
confronto = "==" | "!=" | "<" | ">" | "<=" | ">="
somma     = prodotto { ( "+" | "-" ) prodotto }
prodotto  = atomo { "*" atomo }
atomo     = numero | nome | chiamata | "risultato" | "(" espressione ")"
          | "-" atomo | "non" relazione
          | scelta | esame | ripetizione | "vero" | "falso"
          | costruzione | alternativa | esame_variante | campo
scelta    = "se" espressione blocco "altrimenti" ( blocco | scelta )
esame     = "esamina" espressione "{" caso { caso } "altrimenti" blocco "}"
caso      = "caso" ( [ "-" ] numero | nome_costante ) blocco
nome_costante = nome
ripetizione = "ripeti" ( numero | nome_costante ) "volte" "da" espressione "applica" nome
chiamata  = nome [ tipi ] "(" espressione { "," espressione } ")"
numero    = cifra { cifra }
cifra     = "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
```

Con `implica` esprimi una conseguenza. In [soglia](../esempi/soglia.tale)
`misura < 0 implica risultato == 0` impone lo zero soltanto alle misure
negative. L'implicazione ha precedenza minima. `A implica B implica C` significa
`A implica (B implica C)`. La conseguenza si valuta soltanto se la premessa
è vera. Anche un requisito di chiamata nella conseguenza vale lungo quel percorso.

Dalla precedenza più alta alla più bassa trovi il segno unario `-`,
il prodotto `*`, la somma e la differenza, i confronti, `non`, `e`, `o`, `implica`.
A parità di precedenza le operazioni binarie, salvo `implica`, si raggruppano da sinistra.
Per esempio `10 - 3 - 2` vale 5 e `non x < 0` equivale a `non (x < 0)`.
I confronti prendono due interi. `==` e `!=` accettano anche due valori
logici. Per esempio, `0 < indice == vero` equivale a `(0 < indice) == vero`.
Per delimitare un intervallo scrivi `indice >= 0 e indice <= 120`.
Il lettore respinge `0 <= indice <= 120` perché il secondo `<=` riceve
il valore logico del primo confronto e l’intero 120.

La scelta `se` è un'espressione. Le graffe delimitano i due rami.
Con `x` uguale a 3, `se x >= 0 { x } altrimenti { -x } + 1` vale 4,
mentre `se x >= 0 { x } altrimenti { -x + 1 }` vale 3.
In [gradino](../esempi/gradino.tale) il ramo `altrimenti` contiene una seconda scelta.

## Esaminare un intero

Per distinguere valori precisi puoi usare `esamina`, come nel
[lettore di cifre](../esempi/cifre.tale). Ogni `caso` indica una
costante intera con segno facoltativo. Confronta il valore con le costanti
nell'ordine scritto e calcola soltanto il ramo corrispondente. Serve almeno
un caso. Il ramo finale `altrimenti` copre tutti i valori rimasti.

```tale
pubblica funzione segno(x: Intero) restituisce Intero
    garantisce { se x == 0 { risultato == 0 } altrimenti { risultato != 0 } }
    garantisce { se risultato < 0 { x < 0 } altrimenti { vero } }
    garantisce { esamina x { caso -1 { risultato == -1 } altrimenti { non falso } } }
{
    esamina x {
        caso -1 { -1 }
        caso 0 { 0 }
        altrimenti { se x < 0 { -1 } altrimenti { 1 } }
    }
}
```

Le costanti devono essere distinte per valore. `caso 0` e `caso -0` coincidono.
Tutti i rami producono lo stesso tipo, intero oppure logico. Il lettore
traduce ciascun caso in un confronto di uguaglianza e una scelta `se`.
Ogni confronto conta una copia del soggetto nei limiti di dimensione.
Con più casi il soggetto deve essere privo di chiamate, anche indirette
tramite un legame locale.

`vero` e `falso` sono valori logici quando nessun parametro o legame locale
visibile porta quel nome. In [seleziona](../compilatore/seleziona.tale)
designano invece i due parametri interi. Per esempio `se vero { 1 } altrimenti
{ 0 }` restituisce 1 in assenza di un nome dichiarato e genera un errore
di tipo quando `vero` è un parametro intero.

## Dare un nome a un calcolo

All'inizio di un blocco, anche in un ramo o in una clausola, puoi dare
un nome a un intero, a una condizione o a un valore composto. Scrivi ogni legame su una sola
riga e vai a capo prima del successivo o del valore finale. `fine_riga`
comprende l'eventuale commento finale e il ritorno a capo.

```tale
pubblica funzione riduci(x: Intero) restituisce Intero
    garantisce { risultato <= x }
{
    sia precedente = x - 1
    se x <= 0 { x } altrimenti se x == 1 { 1 } altrimenti { precedente }
}
```

`sia` introduce un'abbreviazione immutabile. Il lettore sostituisce ogni
uso con l'espressione raggruppata nel punto in cui compare il nome.
Perciò a −2⁶³ si sceglie `x` e la sottrazione resta ineseguita.
Se sposti `precedente` nel primo ramo il compilatore segnala il superamento
dei limiti. I limiti di nodi e profondità valgono anche dopo l'espansione.

Il nome vale dalla riga successiva alla fine del blocco. Deve essere usato
e distinto dai parametri, dalle funzioni e dagli altri legami visibili.
Due rami separati possono usare lo stesso nome locale. Un legame definito
in una garanzia termina alla sua graffa di chiusura. Per riusare quel nome
nel corpo devi dichiararlo di nuovo.
Nel passo ricorsivo composto puoi usare più volte lo stesso nome per leggere
i campi dell’esito di una visita. Negli altri profili, se l'espressione contiene
una chiamata, anche tramite un'altra abbreviazione, il nome può comparire una
sola volta per evitare di duplicare la chiamata.

## Campi, alternative e parametri di tipo

Una struttura tiene insieme valori che servono nello stesso momento.
Una variante indica quale fra più casi si è presentato. Per esempio, un punto
ha entrambe le coordinate. La lettura della prima coordinata può invece dare
un valore oppure terminare senza dati. Anche una coordinata uguale a zero
è un valore valido.

```ebnf
dichiarazione_tipo = "struttura" nome [ variabili ] "{" membro { "," membro } "}"
                   | "variante" nome [ variabili ] [ "fino" "a" numero ] "{" opzione { "," opzione } "}"
variabili = "[" nome [ "," nome ] "]"
tipo      = "Intero" | "Logico" | nome [ tipi ]
tipi      = "[" tipo [ "," tipo ] "]"
membro    = nome ":" tipo
opzione   = nome [ "(" tipo ")" ]
costruzione = nome [ tipi ] "{" dato { "," dato } "}"
dato      = nome ":" espressione
campo     = atomo "." nome
alternativa = nome [ tipi ] "." nome [ "(" espressione ")" ]
esame_variante = "esamina" espressione "{" ramo { ramo } "}"
ramo      = "caso" nome [ "(" nome ")" ] blocco
```

```tale
struttura Punto { x: Intero, y: Intero }
variante Esito[T] { Valore(T), Vuoto }

funzione identità[T](dato: T) restituisce T
    garantisce { risultato == dato }
{ dato }

pubblica funzione ascissa(n: Intero) restituisce Intero
    garantisce { risultato == n }
{
    sia p = Punto { x: n, y: 1 }
    sia esito = Esito[Intero].Valore(p.x)
    esamina esito {
        caso Valore(v) { identità[Intero](v) }
        caso Vuoto { 0 }
    }
}
```

Con `n` uguale a 7 il programma restituisce 7. Sostituendo `p.x` con `p.y`
la chiamata restituisce 1 e viola la garanzia. Togliendo `y: 1` dalla
costruzione si ottiene un errore prima della prova. Occorre indicare una
volta ciascun campo, anche se il calcolo ne legge uno solo. Come per `sia`,
si valuta soltanto ciò che serve sul percorso eseguito.

`Esito[Intero].Valore(0)` porta un intero. `Esito[Intero].Vuoto` indica
l’assenza del dato. Per distinguerli anche quando il dato è zero, cambia
il valore del ramo `Vuoto` in `-1`. Il nome `v` vale solo nel ramo `Valore`.
L’esame della variante richiede un ramo per ciascuna alternativa, una sola
volta, con risultati dello stesso tipo. Anche se qui si costruisce sempre
`Valore`, eliminare il ramo `Vuoto` rende incompleto l’esame.

Le parentesi quadre appartengono al sorgente. Nella dichiarazione introducono
uno o due nomi di tipo, per esempio `[T, U]`. All’uso scrivi i tipi concreti
nello stesso ordine. Il compilatore prepara una funzione per ciascuna
combinazione di tipi usata. Una funzione generica senza alcuna istanza
concreta viene respinta. In `identità[Intero](v)` il parametro, il risultato
e i due termini dell’uguaglianza hanno tutti tipo `Intero`.

Una funzione privata può ricevere e restituire anche valori di tipo `Logico`.
Una funzione che restituisce un valore composto può chiamarne altre nel
corpo. Il compilatore controlla le garanzie sul valore nel suo insieme.
Per esempio, se la funzione promette di copiare un punto, scambiare le due
coordinate viola la promessa quando sono diverse.

Nel modulo puoi dichiarare fino a 16 tipi, ciascuno con al massimo 128 campi
o alternative. Un tipo a capienza fissa occupa fino a **128 parole da 64 bit**. Gli
ingressi di una funzione possono occupare insieme fino a 256 parole.
Conta le parole dopo aver sostituito i parametri di tipo. Una struttura somma
le dimensioni dei suoi campi. Una variante aggiunge una parola per l’indice
alla somma delle dimensioni dei dati di tutte le alternative.

### Una lista con capienza dichiarata

Nel [primo elemento di una lista](../esempi/lista.tale), una variante indica
quando fermarsi e una struttura abbina la testa alla coda.

```tale
variante Lista[T] fino a 8 { Fine, Nodo(Passo[T]) }
struttura Passo[T] { testa: T, coda: Lista[T] }
```

`fino a 8` ammette da zero a otto nodi. La capienza va da 1 a 127 e
deve rispettare anche il limite in parole. Una `Lista[Intero]` con capienza
8 occupa 17 parole. Ogni nodo usa un indice e un intero. Dopo l’ottavo
rimane una parola per l’indice finale, che deve valere 0. La prima alternativa
della variante deve essere priva di dati. Soltanto questa alternativa può
chiudere la lista nell’ultima parola. Se la lista finisce prima, tutte le
parole successive devono essere zero.

`esamina` rende disponibile nel caso `Nodo(passo)` la coda `passo.coda`
con la capienza dichiarata. Le posizioni liberate tornano a zero. Per
aggiungere una testa il verificatore deve provare, sul percorso che costruisce
il nodo, che le parole scartate siano nulle e l’indice che diventa terminale
valga zero. Una coda con sette nodi ammette l’ottavo. Con otto nodi,
aggiungerne un altro farebbe perdere un dato. Anche se l’ultima testa è zero,
l’indice del suo nodo vale 1 e impedisce la costruzione.

Questa regola vale per i valori copiati per intero, anche quando più tipi
si richiamano a vicenda. Per consumare un ingresso di lunghezza variabile,
usa una [variante lineare](#una-lista-senza-capienza-dichiarata).

In [anteponi](../esempi/anteponi.tale) la capienza è due. Il secondo
parametro diventa la nuova testa. Passa prima le cinque parole della lista,
poi la testa da aggiungere. La prima riga inserisce 42 nella lista vuota.
La seconda inserisce 7 prima di 42.

```sh
printf '0 0 0 0 0 42\n1 42 0 0 0 7\n' | ./talec esempi/anteponi.tale --lotto -
```

Le risposte sono `1 42 0 0 0` e `1 7 1 42 0`. Se nella clausola
`richiede` sostituisci `passo.coda == Lista[Intero].Fine` con `vero`,
il verificatore trova una lista già piena. Il [controllo della capienza](verifica.md#quando-si-può-aggiungere-un-nodo)
ferma la compilazione prima della firma.

### Come passare un valore composto

Compila [esito](../esempi/esito.tale) su macOS arm64. La struttura
`Misura` contiene prima il dato del sensore e poi la condizione `acceso`.
Il programma restituisce `Esito[Intero]`. Distingue la misura zero
dall’assenza di una misura.

```sh
mkdir -p build
./talec esempi/esito.tale -o build/esito
build/esito 0 1
printf '0 0\n' | build/esito
```

La prima esecuzione scrive `0 0`, cioè `Esito[Intero].Valore(0)`.
La seconda scrive `1 0`, cioè `Esito[Intero].Assente`. Per leggere o scrivere
valori annidati applica queste regole anche ai singoli campi.

| Tipo | Parole nell’ordine della firma |
| --- | --- |
| `Intero` | Un intero decimale con segno a 64 bit |
| `Logico` | Una parola, 0 per `falso` e 1 per `vero` |
| Struttura | I campi nell’ordine della dichiarazione |
| Variante | L’indice dell’alternativa a partire da 0, seguito dai dati di tutte le alternative in ordine di dichiarazione. Ogni parola dei dati inattivi vale 0. Un caso senza dato non aggiunge parole. |

Per esempio `Esito[Punto].Valore(Punto { x: 7, y: -2 })` si trasmette
come `0 7 -2`. Per `Esito[Punto].Vuoto` scrivi `1 0 0`.
Il processo respinge `1 7 0` perché resterebbe un valore in un campo inattivo.

Passa una parola per argomento sulla riga di comando oppure scrivi le
parole su una riga di ingresso, separate da spazi. Il risultato occupa
una riga, con uno spazio fra le parole. In `esito`, `0 2` ha un valore
logico invalido e `101 1` viola il requisito. In entrambi i casi il processo
termina con codice 65 e lascia vuota l’uscita ordinaria.

Per calcolare più risultati, passa a `talec` una riga per ogni chiamata.
Per impostazione predefinita l’interprete valuta tutte le righe. Con
`--compila --lotto -` su Apple Silicon il processo arm64 rimane attivo fra
le richieste e usa la CPU nativa per le firme composte.

```sh
printf '0 1\n0 0\n' | ./talec esempi/esito.tale
```

Il comando stampa prima `0 0` e poi `1 0`. Se nella seconda riga scrivi
`0 2` il comando rifiuta l’intero invio con codice 1, senza stampare nemmeno
la prima risposta. Puoi ripetere `--lotto` per file con lo stesso numero di
righe. Il totale ammette fino a 1 048 576 righe e 16 MiB per direzione
nel formato binario. Per esempio, con 256 parole in ingresso ogni riga
usa 2048 byte, quindi nell’insieme puoi inviare al massimo 8192 righe.
Nel testo, per una firma di `n` parole in ingresso, ogni riga dispone del
maggiore fra 256 e `22 * n` byte, incluso l’eventuale fine riga.

## Una lista senza capienza dichiarata

In [conta](../esempi/conta.tale) la lista termina con `Fine`. Ogni `Nodo`
porta una testa intera e la coda dello stesso tipo. La lunghezza si conosce
all’ingresso, quindi la dichiarazione può omettere `fino a`.

```tale
variante Lista[T] { Fine, Nodo(Passo[T]) }
struttura Passo[T] { testa: T, coda: Lista[T] }
```

Dichiara i due tipi e una sola funzione pubblica nel modulo. Il primo
parametro riceve la lista, il secondo è un eventuale accumulatore `Intero`.
Il risultato è un `Intero`. I nomi dei casi e dei campi sono liberi.
Il primo caso è senza dato. La funzione usa `esamina` sul primo parametro.
Nel caso terminale calcola il risultato. Nell’altro ramo può leggere la
testa durante il calcolo del nuovo accumulatore e deve trasferire la coda
alla chiamata finale. Ripassare la lista intera, usare la coda come intero o
conservarne un riferimento fa fallire la compilazione. `lunghezza(dati)`
indica i nodi ancora da visitare. La misura strutturale è implicita.

Nella riga scrivi l’eventuale accumulatore, la lunghezza e gli elementi
dalla testa alla fine. Il numero di elementi deve coincidere con la lunghezza.
Usa un singolo spazio fra interi. Per [naturale](../esempi/naturale.tale)
il successore contiene direttamente il predecessore. La sola lunghezza
codifica tutti i successori e non seguono altri dati.

```sh
printf '0 0\n42 3 2 7 11\n' | ./talec esempi/conta.tale --lotto -
printf '42 3\n' | ./talec esempi/naturale.tale --lotto -
```

Il primo comando scrive 0 e 45 su righe distinte. Il secondo scrive 45.
La lunghezza è un intero non negativo a 64 bit. I lotti di liste ammettono
insieme fino a 16 MiB di testo e 1 048 576 righe. Con `--compila --lotto -`
ogni riga avvia il programma ARM64 firmato. Con `-o` il binario legge direttamente una riga
o gli argomenti, con lo stesso ordine. Il limite dei lotti riguarda il comando.

## Alberi senza capienza dichiarata

Per l’albero binario dichiara due tipi e una funzione pubblica nel modulo.
Il primo caso della variante termina il percorso. Può essere vuoto o
contenere un `Intero`. Il secondo contiene una struttura con due figli
dello stesso tipo dell’albero e un eventuale `Intero`. Puoi usare tipi
generici con una firma concreta, come in [positivi](../esempi/positivi.tale).
L’ordine di dichiarazione dei due figli distingue il primo dal secondo.

In [cardinalità](../esempi/cardinalità.tale) i due risultati servono
ancora quando le chiamate sono finite. Il compilatore usa il numero dei
rami interni come misura e controlla la precondizione su entrambi i figli.

```tale
variante Albero { Vuoto, Nodo(Ramo) }
struttura Ramo { valore: Intero, sinistro: Albero, destro: Albero }

pubblica funzione cardinalità(dati: Albero) restituisce Intero
    diminuisce { nodi(dati) }
    garantisce { risultato == nodi(dati) }
{
    esamina dati {
        caso Vuoto { 0 }
        caso Nodo(ramo) {
            cardinalità(ramo.sinistro) + cardinalità(ramo.destro) + 1
        }
    }
}
```

La misura strutturale è implicita anche quando ometti la clausola. Se la
scrivi, deve superare la prova aggiuntiva di discesa su entrambi i figli.
La misura della lista si scrive `lunghezza(dati)`, quella dell’albero
`nodi(dati)`. Nel ramo puoi usare anche `nodi(ramo.sinistro)` e
`nodi(ramo.destro)`. I casi si possono invertire nel corpo. Il caso con
figli contiene una singola espressione intera che può combinare i risultati
dei due figli, confrontarli o scegliere con `se`. Sono ammessi solo
richiami sul figlio diretto. La funzione restituisce un `Intero`.

### Come si scrive un albero su una riga?

Scrivi prima il numero dei nodi interni. Scrivi ogni sottoalbero prima
del suo genitore, cominciando dal primo figlio. Usa 0 per il caso terminale,
1 per il ramo. Dopo l’indice scrivi l’eventuale intero del caso scelto.

| Ingresso di cardinalità | Albero | Risultato |
| --- | --- | ---: |
| `0 0` | Vuoto | 0 |
| `1 0 0 1 7` | Un nodo di valore 7 con due figli vuoti | 1 |
| `2 0 0 1 7 0 1 9` | Radice 9 con figlio sinistro 7 | 2 |

```sh
printf '0 0\n1 0 0 1 7\n2 0 0 1 7 0 1 9\n' | ./talec esempi/cardinalità.tale --lotto -
printf '1 0 42 0 -7 1\n' | ./talec esempi/positivi.tale --lotto -
```

La seconda riga di comando conta una foglia positiva. Ogni riga deve
produrre esattamente una radice e consumare il numero di rami dichiarato.
Il lettore respinge dati incompleti, indici sconosciuti e parole in più.
Valgono le stesse regole di lotto delle liste. La [riserva](memoria.md)
dipende dal numero di rami. Il tipo non richiede un massimo per la profondità.

## Chiamate

Fuori dai gruppi ricorsivi il corpo può chiamare funzioni private, anche dentro un argomento o un ramo.
Ogni chiamata fornisce un valore del tipo richiesto per ciascun parametro
nell’ordine della firma e produce il valore del tipo dichiarato. Gli argomenti si valutano da sinistra a destra.
Una funzione con parametri e risultato di tipo `Intero` può richiamarsi.
In [trasferisci](../esempi/trasferisci.tale), dopo i requisiti e prima delle
garanzie, `diminuisce { origine }` indica la misura. Il compilatore dimostra
che è non negativa e cala strettamente a ogni richiamo. Il richiamo in coda
fornisce direttamente il risultato di un ramo.

### Che cosa resta da calcolare dopo la chiamata?

In [somma](../esempi/somma.tale) il ramo ricorsivo è `n + somma(n - 1)`.
Il compilatore può conservare il prefisso in un accumulatore quando ne
dimostra l’equivalenza e la sicurezza a 64 bit. Vale per una sola chiamata
in una somma, in un prodotto o a sinistra di una sottrazione. La forma
`1 + trasferisci(origine - 1, destinazione)` cambia il risultato promesso
da `trasferisci` e fallisce la prova della garanzia.

In [fibonacci](../esempi/fibonacci.tale) si usano entrambi i risultati.

```tale
se n <= 1 { n }
altrimenti { fibonacci(n - 1) + fibonacci(n - 2) }
```

### Come si richiamano più funzioni?

In [andata](../esempi/andata.tale) la funzione pubblica `andata`
chiama `ritorno`, che a sua volta può chiamare `andata`. Ogni membro del
gruppo deve poter raggiungere tutti gli altri seguendo le chiamate.
L’ordine delle dichiarazioni è libero.

Puoi anche riservare la funzione pubblica al contratto d’ingresso.
In [percorso](../esempi/percorso.tale) la pubblica limita il numero di passi,
mentre `andata` e `ritorno` lavorano su tutti gli interi non negativi.

```tale
pubblica funzione percorso(passi: Intero) restituisce Intero
    richiede { passi >= 0 e passi <= 1000000 }
    garantisce { risultato == passi }
{
    andata(passi)
}

funzione andata(n: Intero) restituisce Intero
    richiede { n >= 0 }
    diminuisce { n }
    garantisce { risultato == n }
{
    se n == 0 { 0 }
    altrimenti { 1 - ritorno(n - 1) }
}

funzione ritorno(m: Intero) restituisce Intero
    richiede { m >= 0 }
    diminuisce { m }
    garantisce { risultato == -m }
{
    se m == 0 { 0 }
    altrimenti { -andata(m - 1) - 1 }
}
```

Con soli interi la pubblica riceve da uno a 256 parametri. Per delegare il calcolo usa
come corpo la chiamata alla prima privata. Il numero di argomenti deve
corrispondere alla firma della privata e può differire dal numero degli
ingressi pubblici. Ogni espressione legge i parametri della pubblica, anche
con `se`. Gli argomenti non possono contenere altre chiamate. La pubblica
non dichiara `diminuisce` perché nessun richiamo torna a essa. Il modulo
comprende la pubblica e il gruppo privato, che può anche consistere in
una sola funzione con chiamate sospese.

In [distanza](../esempi/distanza.tale) i due estremi diventano una sola
misura, `fine - inizio`. In [intervallo](../esempi/intervallo.tale) la somma
include entrambi gli estremi. Per sommare da 2 a 5 il primo passo è
`somma(4, 1)`. I quattro termini sono 2, 3, 4 e 5 e il risultato è 14.

```tale
somma(fine - inizio + 1, inizio - 1)
```

Nelle firme su soli interi ogni membro del gruppo riceve da uno a 256 interi e restituisce un `Intero`.
In [bilancio](../esempi/bilancio.tale) `bilancio` riceve cinque parametri
e chiama `residuo(periodi - 1, netto)`. A sua volta `residuo` riparte da
`bilancio(restanti - 1, 0, importo, 0, 0)`. Scrivi gli argomenti nell’ordine
della firma di destinazione. Quando la guardia è locale e un ramo chiude
il calcolo, il passo su interi calcola gli argomenti sui valori originali
del padre. In [cammino](../esempi/cammino.tale) i quattro dati permettono di scegliere
un salto di due unità oppure di una sola per raggiungere la meta.

### Come passo e restituisco un valore composto nella ricorsione?

In [consegna](../esempi/consegna.tale) un pacco contiene il codice e il numero
di passaggi rimasti. Lo stato distingue il pacco in viaggio da quello arrivato.

```tale
struttura Pacco { codice: Intero, passi: Intero }
variante Stato { Arrivato(Intero), InViaggio(Pacco) }
```

La pubblica `consegna` riceve un `Pacco` e restituisce uno `Stato`. La privata
`inoltra` riceve uno `Stato` e restituisce un `Pacco`. Ogni funzione dichiara
`diminuisce` sui propri dati. Puoi usare un campo intero o scegliere la misura
con `esamina`. Nel passo puoi leggere più campi dello stesso richiamo con
`sia`, distinguere i casi del risultato e costruire un valore di altro tipo.

Per i tipi a capienza fissa usa un «se» esterno comune a tutti i campi.
La guardia e ciascun ramo possono contenere richiami. Puoi scegliere le
visite interne con «se» o «esamina». Puoi richiamare la funzione stessa
e altre funzioni del gruppo. La pubblica
può anche restituire direttamente l’esito completo della prima privata ricorsiva.
Il gruppo occupa il modulo. Restano i limiti di 256 parole per i parametri
complessivi e di 128 per un valore. La misura limita le visite simultanee
e può essere molto maggiore del numero di campi.

Con `printf '42 2\n' | ./talec esempi/consegna.tale --compila --lotto -`
ottieni `0 42 0 0`. La prima parola sceglie `Arrivato`, la seconda conserva
il codice e le ultime due azzerano i campi di `InViaggio`.

### Come scelgo la misura di terminazione?

Scrivi in `diminuisce` un’espressione intera dei parametri. Puoi combinare
differenze, somme, prodotti e condizioni. Un parametro può crescere se la
misura scende. In [segmento](../esempi/segmento.tale) crescono sia `inizio`
sia `somma`. La distanza residua cala di uno.

```tale
pubblica funzione segmento(inizio: Intero, fine: Intero, somma: Intero) restituisce Intero
    richiede { 0 <= inizio e inizio <= fine e fine <= 1000000 e somma >= 0 e somma <= 1000000 + inizio }
    diminuisce { fine - inizio }
    garantisce { risultato == somma + 2 * (fine - inizio) }
{
    se inizio == fine { somma }
    altrimenti { 1 + segmento(inizio + 1, fine, somma + 1) }
}
```

Per `segmento(1, 5, 2)` la misura iniziale è 4. Il primo richiamo riceve
`(2, 5, 3)` e la misura diventa 3. Con `segmento(inizio, fine, somma)`
la misura resterebbe 4 e il compilatore darebbe un controesempio.

In una ricorsione reciproca ogni membro dichiara la propria espressione.
Per ogni chiamata TALE verifica la precondizione e confronta la misura del
destinatario sui nuovi dati con quella del padre sui dati originali.
La [prova di terminazione](verifica.md) richiede che entrambe siano intere
e non negative e che la prima sia strettamente minore della seconda.

### Quante chiamate può contenere il passo?

In [tribonacci](../esempi/tribonacci.tale) il ramo ricorsivo somma tre risultati.

```tale
se n <= 2 { n }
altrimenti { tribonacci(n - 1) + tribonacci(n - 2) + tribonacci(n - 3) }
```

In [turni](../esempi/turni.tale) la prima e la terza chiamata restituiscono
la struttura `Turni`. Quella centrale restituisce la variante `Presenza`.
La privata `presenza` può richiamare a sua volta la pubblica.

```tale
sia ieri = turni(giorni - 1)
sia oggi = presenza(giorni - 1, 4)
sia prima = turni(giorni - 2)
sia ore = esamina oggi { caso Riposo { 0 } caso Servizio(n) { n } }
Turni { mattina: ieri.mattina + 1, sera: prima.sera + ore }
```

Ogni chiamata scritta in un punto distinto conta una volta, anche a parità
di nome e di argomenti. Leggere più volte `ieri` riusa lo stesso risultato.
Puoi leggere i campi in un ordine diverso da quello delle chiamate.
Nelle firme composte puoi passare a un figlio i dati del padre e gli esiti
delle visite già concluse. Gli argomenti di una chiamata annidata si calcolano
a partire dalla chiamata più interna.

In 7 giorni le mattine sommano 7 ore. I turni serali richiedono alla squadra
1, 3, 5, 7, 9, 11 e 13 ore di lavoro, in tutto 49. Prova con
`printf '7\n' | ./talec esempi/turni.tale --compila --lotto -`.

La [cornice](memoria.md) contiene i parametri del padre e gli esiti
completi delle visite, comprese le alternative inattive delle varianti.
Può superare 509 parole. Restano i limiti delle espressioni del sorgente
e della dimensione del codice nativo. In `tribonacci`,
rendere raggiungibile il terzo richiamo a `n == 2` fa fallire la prova del
dominio perché il terzo argomento vale −1.

### Come scelgo il richiamo successivo in base al primo risultato?

In [gradini](../esempi/gradini.tale) il primo richiamo produce una struttura.
La funzione legge un campo per scegliere il ramo e lo usa di nuovo per
calcolare il dato della seconda chiamata.

```tale
sia prima = gradini(n - 1)
se prima.livello == 0 { Quota { livello: 1, doppio: 2 } }
altrimenti {
    sia seconda = gradini(prima.livello - 1)
    Quota { livello: seconda.livello + 2, doppio: prima.doppio + 2 }
}
```

Con `n == 1` il primo livello vale zero. La seconda chiamata e la sottrazione
che la prepara si saltano insieme. Con `n == 3` il primo livello vale due e
il secondo richiamo riceve uno. Il risultato contiene 3 e 6.

Con `se` si esegue il ramo scelto. Con `esamina` vale il caso attivo.
Il secondo operando di `e` si valuta quando il primo è vero e quello di
`o` quando il primo è falso. Puoi usare la sintassi
`gradini(gradini(n - 1).livello - 1)` nel ramo che prova `n >= 2`.
Il richiamo interno precede quello esterno. Fra richiami indipendenti
si segue la posizione nel testo. Il compilatore respinge un ciclo nelle
dipendenze delle guardie. I contratti restano privi di chiamate.

### Come richiamo una funzione nella guardia o nel caso base?

Anche con soli interi la decisione può attendere un risultato. Nelle
[prove sulle guardie](../prove/test_induzione_guardie.py) la pubblica
`conta` usa questa espressione.

```tale
se n == 0 o conta(n - 1) == 0 { prepara(n) }
altrimenti { conta(n - 2) + 2 }
```

A zero il primo confronto basta. A uno il richiamo nella guardia restituisce
zero. In entrambi i casi `prepara(n)` riceve lo stesso numero del padre,
ma la sua misura è `2 * n` e quella di `conta` è `2 * n + 1`. Da due in
poi il contratto di `conta(n - 1)` autorizza il passo con `n - 2`.
La visita termina quando il percorso scelto esaurisce i richiami.

Il [piano di memoria](memoria.md) distingue lo spazio fisso dai dati
in attesa di un ritorno. Le chiamate su interi si eseguono sulla CPU ARM64.
Per le chiamate sospese il lotto nativo avvia un processo per riga.

Il controllo comprende anche le funzioni private che nessuno chiama.
Per esempio, aggiungere una funzione privata che chiama `ignota(x)` produce
una diagnosi alla riga e alla colonna della chiamata.

In [area](../esempi/area.tale) il calcolo `quadrato(misura)` richiede che
ogni misura ammessa sia un lato valido. Il verificatore prova questa proprietà
sul percorso che raggiunge la chiamata. Per ragionare sul valore ottenuto usa
le garanzie dichiarate da `quadrato` e già dimostrate.

### Una funzione che risponde a una domanda

Una funzione privata che restituisce `Logico` può dare un nome a una
condizione. In questo esempio la soglia è stretta. Con 0 il risultato
di `attivo` è falso, con 1 è vero.

```tale
pubblica funzione ingresso(livello: Intero) restituisce Intero
    garantisce { risultato == se livello > 0 { 1 } altrimenti { 0 } }
{
    se attivo(livello) { 1 } altrimenti { 0 }
}

funzione attivo(x: Intero) restituisce Logico
    garantisce { risultato == (x > 0) }
{ x > 0 }
```

Il nome `risultato` ha lo stesso tipo del corpo anche nei passi di prova.
La garanzia di `attivo` esprime l'equivalenza fra due condizioni.
Sostituire `x > 0` nel corpo con `x >= 0` viola la garanzia per `x = 0`.
Scrivere `attivo(livello) + 1` genera invece un errore di tipo perché
l'addizione richiede due interi. Per ottenere un intero occorre scegliere
esplicitamente i valori dei due rami.

## Ripetere un passo un numero noto di volte

In [traiettoria](../esempi/traiettoria.tale) ciascun elemento passa per la
stessa funzione 32 volte. Il valore di un passo diventa l’argomento del seguente.
Se `passi` vale 2, `ripeti passi volte da x applica passo` equivale a
`passo(passo(x))`. La costante va dichiarata prima delle funzioni.
Si ammette anche un numero letterale da 1 a 47, entro i limiti complessivi
di nodi e profondità. La forma si usa nel corpo e richiede un solo parametro
intero a ogni passo.

Per la prima chiamata valgono i requisiti iniziali. Per tutte le altre il
verificatore usa le promesse già provate alla posizione precedente. Ogni
chiamata deve superare la verifica. Se manca la garanzia che il valore resti
nell’intervallo richiesto, il compilatore si ferma prima del passo successivo.
Le posizioni di una sequenza rimangono indipendenti fra loro.

## Una scansione di byte

Nel modulo principale si può scrivere una sola `scansione` fra le dichiarazioni
di modulo e la prima funzione. La funzione pubblica opera su due interi e
restituisce un intero. Con `--compila --scansione` il suo ingresso scalare affianca
un ingresso persistente per sequenze non vuote da 1 a 65 536 byte.
L’esecuzione ordinaria conserva l’interfaccia scalare.

Il sorgente segue questa forma. Ogni `blocco` contiene un’espressione TALE.

```ebnf
scansione = "scansione" "{"
            [ "parole" "{" grafia { "," grafia } "}" ]
            [ "coordinate" "{" "riga" blocco "colonna" blocco "}" ]
            "direzione" blocco "inizio" blocco "iniziale" blocco
            "conserva" blocco "diminuisce" blocco "mentre" blocco
            [ "accetta" blocco ]
            "passo" blocco { "dimostra" blocco }
            "valore" blocco "stato" blocco "garantisce" blocco "}"
```

Ciascun campo della scansione ammette fino a 256 nodi. La guardia e
`accetta` condividono il conteggio, così come `passo` e le sue dimostrazioni.

Il blocco facoltativo `parole` richiede `accetta`. Contiene da una a 63
grafie distinte di sole lettere ASCII, comprese le parole riservate.
Ammette al massimo 254 prefissi distinti non vuoti contando anche le
grafie complete. L'ordine assegna codici da 1 in avanti. La scansione li
usa nella [risposta per intervalli](#risposta-per-intervalli) con stato 3.
La prova richiede che in questo caso la lettura parta da `base`.

Con `accetta` si può aggiungere `coordinate`. I due blocchi producono un
`Intero`. Il primo può leggere `riga` e `byte`, il secondo `colonna` e `byte`.
Entrambi i contatori partono da 1. La scansione applica i blocchi in ordine
a ciascun byte superato dal lettore, comprese le parti fra le parole.
Si verifica anche il [contratto del passo](verifica.md#come-si-contano-righe-e-colonne).
Cambiare il ritorno a capo da 10 a 13 soltanto in `riga` viola l'invariante.
Per esempio, dopo `à` seguita da LF la prossima lettera ha posizione (2, 1).
Un cambio di riga riconosciuto solo al byte 13 la lascerebbe sulla prima riga.

Questa scansione somma i byte. Con i due caratteri ASCII `12` restituisce
49 + 50, cioè 99. Il [lettore decimale](../compilatore/avvio.tale) usa
la stessa costruzione e restituisce 12.

```tale
scansione {
    direzione { 1 }
    inizio { 0 }
    iniziale { 0 }
    conserva { indice >= 0 e indice <= lunghezza e prefisso >= 0 e prefisso <= indice * 255 }
    diminuisce { lunghezza - indice }
    mentre { indice < lunghezza }
    passo { prefisso + byte }
    dimostra { successivo == prefisso + byte }
    valore { prefisso }
    stato { 0 }
    garantisce { risultato >= 0 e risultato <= lunghezza * 255 e stato == 0 }
}

pubblica funzione somma(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
```

1. `primo` è il byte iniziale e `lunghezza` è la dimensione totale in byte. Il
   programma calcola una volta `direzione`, poi `inizio` e `iniziale` per
   assegnare `indice` e `prefisso`. La direzione rimane immutabile.
2. Quando `mentre` è vera, `byte` indica il valore senza segno da 0 a 255
   alla posizione `indice`. Con il blocco logico facoltativo `accetta`,
   la posizione di ingresso `base` è assoluta e `primo` è il byte in quella posizione.
   Se `accetta` è falsa il ciclo termina prima del passo e lascia intatto l’indice.
   `byte` è disponibile in `accetta`, `passo` e nelle clausole `dimostra`.
   `successivo` è il nuovo prefisso e compare solo in queste clausole. Dopo il passo l’indice aumenta di uno.
3. Quando la guardia è falsa o il byte viene respinto, il calcolo di `valore` e `stato` osserva
   indice e prefisso finali. La clausola `garantisce` può indicare entrambi
   con `risultato` e `stato`. Con `accetta` può anche usare il logico `fermato`,
   vero esattamente quando un byte ha causato l’arresto prima del passo.
   Tutti i valori di macchina sono interi a 64 bit.

I blocchi `conserva` e `garantisce` richiedono condizioni logiche. La misura
`diminuisce` è un intero matematico non negativo e cala fra due visite
consecutive. Anche le formule di `dimostra` usano interi matematici.
Z3 verifica le condizioni di ingresso, la sicurezza della lettura e delle
operazioni, la conservazione, la discesa e l’uscita. Con `indice <= lunghezza`
nella guardia il compilatore segnala una lettura fuori dai limiti.
Le [prove](../prove/test_invariante.py) cambiano una clausola alla volta.

Il canale riceve una lunghezza in quattro byte seguita dai byte da leggere.
Restituisce `risultato` e `stato` su otto byte ciascuno, in ordine dal meno
significativo. La lunghezza zero introduce due interi a 64 bit da inviare
alla funzione pubblica, col primo strettamente positivo. In questo caso lo
stato vale zero. La chiusura dell’ingresso tra due richieste termina il processo.

Con `accetta` la risposta aggiunge l’indice assoluto finale su otto byte.
Per la chiamata scalare l’indice vale zero. Per iniziare in un punto del
sorgente si invia prima `65536 + lunghezza` seguito dai byte del documento.
Il caricamento non produce risposta. Ogni richiesta `131073 + base` legge
la stessa vista da `0 <= base < lunghezza`. Una richiesta ordinaria la
sostituisce. Le [prove della vista](../prove/test_vista_decimale.py) usano
anche il byte di indice 65 535 e l’uscita a 65 536.

### Risposta con coordinate

Con il campo [`coordinate`](../compilatore/avvio.tale) il comando moderno
invia `262144 + lunghezza` insieme alla vista UTF-8. Il conteggio iniziale
di quattro byte include l’intero corpo della risposta. Dopo ogni record
del [profilo a intervalli](#risposta-per-intervalli) seguono due campi senza
segno di sedici bit, nell'ordine `riga - 1` e `colonna - 1`. I record decimali
con segno adiacente, anche in caso di superamento, hanno una seconda coppia
per la prima cifra. La risposta termina sempre con `riga`, `colonna` della
fine esclusiva a partire da uno, su 32 bit ciascuna. Per esempio 65 536 LF
danno solo la coda (65 537, 1). Resta disponibile il profilo privo di posizioni.

Una colonna misura uno scalare nella forma NFC del testo. La tabulazione
e CR valgono uno ciascuno, LF apre la riga successiva alla colonna 1.
Le due grafie `città` e `citta` seguita da U+0300 occupano sei e sette byte.
In entrambe il segno successivo è alla colonna 6. Le [prove delle diagnosi](../prove/test_coordinate.py)
confrontano anche l'ultima riga vuota e i nomi dei file importati.

### Risposta per intervalli

La richiesta `196608 + lunghezza` introduce il documento e conserva la vista.
Il nucleo indica su quattro byte il numero di byte del corpo della risposta.
Un documento di soli spazi dà zero. Tutti i campi partono dal byte meno
significativo.

| Esito della [scansione di avvio](../compilatore/avvio.tale) | Contenuto della risposta |
| --- | --- |
| Parola completa, stato 3, `base < 65472` | `65535 - codice`, `base` |
| Parola completa, stato 3, `base >= 65472` | `65535`, `1 + 64 × (65535 - base) + codice` |
| Altro nome, stato 3 | Due interi senza segno su 16 bit, `base` e `indice - 1` |
| Costante, stato 0 | Marcatore `65535, 0` su due campi di 16 bit, intervallo come sopra e valore con segno su 64 bit |
| Superamento, stato 1 con `parole` | Marcatore `65535, 1` e intervallo senza valore |
| Segno, stato 4 con `parole` | Marcatore `65535, risultato` e intervallo del segno |
| Nessun byte consumato o altro stato | Nessun intervallo |

La fine inclusa permette di indicare anche il nome di un solo byte in
posizione 65 535. Il lettore aggiunge uno al secondo campo per recuperare la
fine esclusiva 65 536. Il marcatore decimale avrebbe la fine inclusa prima
della base, impossibile per un intervallo valido.

Con `parole`, un segno di un byte ha valore `8192 + primo`. Un confronto
di due byte ha valore `8448 + primo`. I codici da 8 192 a 8 703 sono separati
da quelli delle parole nella coda, che arrivano a 4 096. Il profilo di
[avvio](../compilatore/avvio.tale) salta i byte da 9 a 13 e da 28 a 32
e la classe 193 delle spaziature Unicode. Il salto di riga è LF. La scansione
unisce solo `==`, `!=`, `<=` e `>=`.
Per esempio `x>=7` confronta due interi e dà un valore logico. In `x> =7`
i segni restano distinti e manca l’espressione a destra di `>`.
Una barra isolata arriva alla diagnosi. Due barre aprono un commento
che finisce prima di LF o alla fine della vista. Gli spazi e i commenti
lasciano vuota la risposta. Un numero con segno adiacente occupa un solo
record. Il lettore espone alla grammatica anche il segno, così `a-2` conserva
la sottrazione e il limite inferiore resta rappresentabile.

Per una parola il primo campo supera il secondo. La lunghezza si ricava
dal dizionario. Nelle ultime 64 posizioni, tolto uno dal secondo campo,
il quoziente per 64 è la distanza dall’ultimo byte e il resto è il codice.
Per esempio `se` seguito da uno spazio dà il codice di `se`. Se lo spazio è
sostituito da `2`, il nucleo emette l’intervallo di `se2` come nome libero.

Dopo una lettura il ciclo riparte dalla fine. Se il primo byte è respinto
avanza di uno. La [prova del blocco](verifica.md#quanto-spazio-può-occupare-la-risposta)
limita i byte emessi e mantiene gli intervalli disgiunti. La vista resta
disponibile per una richiesta puntuale. Ad esempio, in `a2_b` la posizione 1
è una cifra interna. Il nucleo la respinge come inizio del nome e sa leggerla
come costante. Le [prove del canale](../prove/test_intervalli.py) confrontano
gli esiti in blocco e quelli puntuali.

## Un passo sul nastro

Con `--nastro` la funzione pubblica riceve nell’ordine lo stato, una cella
di quattro interi e la lunghezza in celle. Il risultato contiene il nuovo
stato, l’indice da leggere, quello da scrivere e la cella da depositare.
Gli indici partono da zero. Il ciclo parte dalla prima cella con lo stato
azzerato. Per esempio, con lettura −1 e scrittura 0 aggiorna la prima cella
e termina. Con lettura 0 e scrittura −1 la rilegge senza modificarla.

Il profilo si sceglie con `--compila`, `-o` o `--piano`. Il
[protocollo](catena.md#come-si-controlla-un-nastro) precisa limiti e ordine
dei byte. Il [lettore UTF-8](../compilatore/utf8.tale) usa una cella per
posizione in byte e avanza della larghezza dello scalare.

## Un calcolo per ogni elemento

La funzione pubblica può ricevere una o due sequenze della stessa lunghezza.
La regola seguente associa a ogni posizione un valore calcolato dalla
funzione privata indicata. L'ordine e il numero degli elementi si conservano.

```ebnf
mappa     = "funzione" nome "(" sorgente [ "," sorgente ] ")"
            "restituisce" sequenza
            "{" "per" "ogni" elenco "in" elenco "calcola" nome elenco "}"
sorgente  = nome ":" sequenza
sequenza  = "Sequenza" "di" "Intero"
elenco    = "(" nome [ "," nome ] ")"
```

Il primo elenco introduce un nome locale distinto per ciascuna sequenza.
Il secondo ripete i nomi degli ingressi nell'ordine della firma. Il terzo
ripete i nomi locali nello stesso ordine. Le parole `per`, `ogni`, `in`,
`calcola`, `Sequenza` e `di` hanno qui una funzione grammaticale specifica.

```tale
pubblica funzione copia(dati: Sequenza di Intero) restituisce Sequenza di Intero
{ per ogni (dato) in (dati) calcola identità(dato) }

funzione identità(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
```

Ogni riga eredita requisiti e garanzie della funzione privata. Il lettore
sostituisce simultaneamente i suoi parametri con i nomi delle sequenze
corrispondenti. Il corpo della mappa ammette soltanto questa chiamata.
La funzione privata deve avere tanti parametri interi quante sono le
sequenze e deve restituire un intero. Le clausole si scrivono sulla funzione privata.

Per esempio, con `(2, 5, 8)` come dati, `copia` associa a ciascuna posizione
il valore iniziale. Per verificare l’esempio salva il blocco in `copia.tale`
ed esegui `./talec copia.tale --verifica`. Vedrai
`Contratto verificato per copia.` La verifica considera un elemento alla
volta. Puoi interpretare il programma così.

```sh
printf '2\n5\n8\n' | ./talec copia.tale
```

Il comando legge il lotto dall’ingresso ordinario. La forma esplicita `--lotto -`
è equivalente. Per due sequenze scrivi due interi
per riga nell’ordine della firma. Il comando stampa un risultato per riga
e con `--compila --lotto -` invia le misure all’uscita di errore. L’eseguibile
generato con `-o` per una sequenza esegue il calcolo sulla CPU e usa il
[protocollo binario dei lotti](prestazioni.md).

Per leggere i valori da un file, usa `./talec esempi/sequenza.tale --lotto dati.txt`.
Ogni riga rappresenta una posizione e ogni colonna un parametro. Per esempio
la prima riga `12 7` fornisce 12 alla prima sequenza e 7 alla seconda.

Le [prove sui legami e sulle sequenze](../prove/test_legami.py) controllano
anche il caso di due ingressi con nomi diversi dai parametri della funzione
privata.

## Riutilizzare la scelta per una serie

Per elaborare più file con la stessa funzione, ripeti l’opzione `--lotto`.
I file devono avere la stessa lunghezza. TALE interpreta le righe nell’ordine
dei file. Con `--compila` su Apple Silicon, il primo lotto serve a scegliere
l’unità di calcolo e TALE verifica la risposta su ogni nuovo ingresso. Vedi la [guida alle misure](prestazioni.md).

## Tipi e limiti

- Il corpo di una funzione scalare deve avere il tipo dichiarato nella firma.
  I confronti producono valori logici.
  Ogni clausola del contratto, ogni passo di prova e ogni condizione di
  `se` richiedono un valore logico. I due rami devono avere lo stesso tipo.
  Si valuta soltanto il ramo scelto.
- `non` nega una condizione. `e` salta il secondo operando quando il primo
  è falso. `o` lo salta quando il primo è vero.
- Le costanti decimali vanno da `-9223372036854775808` a
  `9223372036854775807`. Ogni valore intermedio calcolato nei requisiti
  per qualsiasi ingresso e nel corpo per gli ingressi ammessi deve
  rientrare nello stesso intervallo. Il [modulo](../esempi/modulo.tale)
  esclude l'intero minimo perché il suo opposto supera il massimo.
  Nelle garanzie e nei passi di prova le operazioni lavorano sugli interi
  matematici.
- `talec` legge al massimo 65 536 byte contando anche i sorgenti indicati da `usa`. L’unità di compilazione
  può contenere fino a 16 funzioni compresa quella pubblica. Ogni funzione
  ammette 256 nodi di calcolo. Per passare argomenti alle funzioni si contano
  a parte fino a 256 radici di espressioni in totale. I calcoli interni agli
  argomenti consumano il bilancio ordinario. Per i tipi composti
  si contano i nodi del sorgente prima della separazione dei campi. Ogni singola
  espressione scalare ottenuta deve a sua volta rientrare nei 256 nodi.
  Ogni requisito dopo il primo aggiunge un nodo
  di congiunzione. In assenza di requisiti il lettore inserisce il confronto
  `0 == 0`. La profondità massima è 48 sia durante la lettura, che conta
  anche le parentesi, sia nell'albero finale.

## Come aggiornare un sorgente precedente

Per i nuovi programmi usa la forma di [massimo](../esempi/massimo.tale).
Un file che comincia con `La funzione` può ancora essere compilato da solo.
La prima parola seleziona la grammatica per tutto il file. Per la migrazione
sostituisci per prima la firma, poi trasforma ogni frase del contratto in
una clausola, infine racchiudi il calcolo fra graffe.

| Forma precedente | Forma attuale |
| --- | --- |
| `La funzione quadrato riceve un intero lato.` | `pubblica funzione quadrato(lato: Intero) restituisce Intero` |
| `Richiede che il lato sia almeno 0.` | `richiede { lato >= 0 }` |
| `Garantisce che il risultato sia uguale al lato per il lato.` | `garantisce { risultato == lato * lato }` |
| `Se x è minore di 0, garantisce che il risultato sia uguale a 0.` | `garantisce { x >= 0 o risultato == 0 }` |
| `Dimostra che il risultato sia almeno 0.` | `dimostra { risultato >= 0 }` prima del corpo |
| `Restituisce il lato per il lato.` | `{ lato * lato }` |
| `; una nota` | `// una nota` |

Ricontrolla i nomi dopo la conversione. Nella forma precedente le maiuscole
non distinguevano i nomi. Nella firma attuale `Intero` richiede la maiuscola
e le parole chiave iniziano con la minuscola. Per le chiamate fra funzioni
consulta [l'esempio con contratto](sintassi.md#una-chiamata-con-contratto).
