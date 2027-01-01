<!-- SPDX-License-Identifier: Apache-2.0 -->

# Note all’edizione 0.1.0

Questa edizione raccoglie le regole della 0.1.0 e le modifiche proposte
per [R1](revisione.md). Nei capitoli che introducono un costrutto trovi anche
il programma con cui metterlo alla prova. Se stai aggiornando un vecchio
sorgente, parti
dal [lessico](lessico.md) e confronta le parole che vi compaiono con quelle
della [grammatica storica](grammatica.md#lettura-dei-sorgenti-storici).
Se invece ti interessa un’estensione in discussione, controlla quali ipotesi
richiede e quale esempio dovrebbe diventare accettabile.

## Ambito della specifica

Nella 0.1.0 puoi usare un parametro già dichiarato per limitare
i valori di quello successivo. La tabella mostra perché l’ordine dei nomi
conta anche quando le due firme rispettano la stessa regola grammaticale.
Qui usiamo la [notazione del compilatore](specifica.md#valori-e-rappresentazioni-nella-0-1-0).

| Parametri | Esito | Motivo |
| --- | --- | --- |
| `lunghezza: Intero da 0 a 4, usati: Intero da 0 a lunghezza` | Ammessi | Quando legge il limite di `usati`, il compilatore conosce già `lunghezza`. |
| `usati: Intero da 0 a lunghezza, lunghezza: Intero da 0 a 4` | Respinti | Il nome `lunghezza` compare prima della propria dichiarazione. |

La [grammatica degli intervalli](grammatica.md#intervalli-dipendenti)
precisa quali nomi sono visibili in ogni posizione.

Questa revisione documenta gli [intervalli nelle firme](grammatica.md#intervalli-dipendenti),
la garanzia di ritorno implicita e il [controllo delle inclusioni](verifica.md#seguire-una-prova-con-estremi-dipendenti).
I contratti già scritti con `richiede` e `garantisce` restano validi.
L’esempio di [`residuo`](specifica.md#ingressi-esito-e-controesempio)
mostra la differenza tra un errore nei dati e una violazione del contratto
nel corpo della funzione.

## Come leggere gli approfondimenti

Prendi una regola e chiediti quale controllo puoi ripetere sul tuo Mac.
La domanda cambia a seconda del capitolo.

| Ambito | Esempio | Come interpretarlo |
| --- | --- | --- |
| Regola della lingua | [Estremi dipendenti](grammatica.md#intervalli-dipendenti) | La validità del nome dipende dall’ordine dei parametri. |
| Obbligo sul programma | [Inclusione fra due firme](dipendenti.md) | La prova deve valere per ogni combinazione ammessa. |
| Scelta del compilatore | [Istruzioni e firma](catena.md) | Il controllo riguarda il codice emesso per la destinazione indicata. |
| Modello matematico proposto | [Assiomi](teoria.md) e [semantica operazionale](semantica.md) | Un teorema vale per i costrutti e le macchine definiti nelle sue ipotesi. |
| Obiettivo di progetto | [Autocompilazione](autocompilazione.md) e [risolutore](risolutore.md) | Il capitolo indica quale prova permetterà di dichiarare raggiunto il traguardo. |
| Misura sperimentale | [Tempi dopo una modifica](prestazioni.md) | Il risultato dipende da macchina, sorgente e condizioni della prova. |

Per seguire una garanzia dal sorgente ai byte, ricostruisci prima gli
[obblighi](obblighi.md), poi [ricontrolla la derivazione](prove.md) e
individua i controlli che precedono la [firma](catena.md).
I [traguardi del progetto](progetto.md) indicano quali dipendenze esterne
si prevede di eliminare e in quale ordine.

## Criteri per le revisioni

Quando proponi di cambiare una regola, indica a quali programmi si applica
e descrivi come cambia l’esecuzione. Precisa in quale ordine il programma
valuta i dati, quali risultati può osservare chi lo chiama e quando il
verificatore deve fermarsi.

Se gli esempi pubblicati producono lo stesso risultato con entrambe le
interpretazioni, cerca un dato che permetta di distinguerle. Se il valore
restituito coincide per ogni ingresso, chiediti quale altra informazione
vorresti osservare per capire quale regola è stata applicata.

Riprendi la funzione del [primo programma](inizio.md). Una regola potrebbe
prescrivere di scegliere il primo argomento in caso di uguaglianza, un’altra
di scegliere il secondo. La chiamata `massimo(7, 7)` restituisce 7 in entrambi
i casi.

Se ti interessa sapere anche da quale argomento proviene il valore,
devi rendere osservabile la posizione. La funzione potrebbe restituire una
[struttura](tipi.md) con due campi. Nell’esempio il primo conterrebbe 7, il
secondo indicherebbe la posizione dell’argomento scelto. Chi legge l’uscita
del programma riceverebbe allora due colonne. Le note alla nuova edizione
dovrebbero spiegare come aggiornare i programmi che ne aspettano una sola.

## Come migrare i sorgenti

**Proposta R1.** Prima di tradurre un sorgente identifica il profilo in cui
è stato scritto. Prendi un parametro dichiarato `Intero`. Per `talec` occupa
una parola con segno di 64 bit. Nella specifica
0.1.0 e in R1 può assumere qualsiasi valore intero.

Il profilo si assegna all’intero modulo nel progetto. Leggendo `Intero`
nel parametro di `residuo` sai anche come interpretare ogni altra firma
privata che il modulo potrebbe dichiarare. Se una dipendenza esporta la stessa
grafia con una base diversa, confronta le firme dopo la traduzione. Per una
parola che passa da 64 bit al dominio puro occorre l’inclusione. Per il
verso opposto devi dimostrare la rappresentabilità a ogni chiamata.

### Come tradurre strutture e varianti

Nella 0.1.0 parti da `struttura Punto { x: Intero }`. Se il programma è
scritto per `talec`, in R1 ottieni
`tipologia Punto { struttura { x: Intero64 } }`. L’intervallo dei valori
rimane quello di macchina. Il nome continua a distinguere ogni punto dagli
altri dati con la stessa rappresentazione. Le espressioni `Punto { x: 7 }`
e `p.x` conservano la loro grafia.

Per `variante Presenza[T] { Assente, Presente(T) }` scrivi
`tipologia Presenza[T] { variante { Assente, Presente(T) } }`. Mantieni i nomi,
l’ordine dei casi e la capienza dichiarata. Controlla che l’ordine dei dati
nel [formato esterno](esecuzione.md) sia ancora quello previsto.
Per il programma R1 usa sempre [una sola rappresentazione](tipologia.md).
Le vecchie forme esterne si leggono nel profilo di origine.

Se in una bozza hai usato `tipo Byte = Intero64 da 0 a 255`, decidi come
erano usati i dati. Per mantenere la conversione implicita nella stessa base,
conserva l’alias e dagli un nome distinto, come `Ottetto64`. Per richiedere
la nuova identità `Byte` segui la [costruzione del campo](tipi.md).
Controlla i passaggi in entrambe le direzioni. Ricontrolla soprattutto
la base di ogni operazione sul campo dopo la proiezione.

### Come tradurre un modulo

Registra nel progetto il profilo di ogni file principale e di ogni dipendenza.
Usa `talec-0.1.0` per i sorgenti eseguibili di oggi, `specifica-0.1.0`
per le firme di riferimento e `R1` per i nuovi moduli. La forma
[storica](grammatica.md#lettura-dei-sorgenti-storici) richiede anche il suo
simbolo iniziale. Il nome di un profilo è un dato del progetto.
Un file privo di profilo in un progetto misto richiede una diagnosi che
mostri le due interpretazioni possibili.

1. Leggi nella versione di origine. Risolvi i nomi prima di cambiare
   grafia. Rinomina insieme ogni dichiarazione che entra in conflitto con una nuova
   parola riservata e tutti gli usi legati a quella dichiarazione.
2. Partendo da `talec-0.1.0`, traduci ogni riferimento al tipo predefinito
   `Intero` in `Intero64`, anche nelle costanti, nei campi e negli argomenti
   generici. Conserva i valori matematici delle garanzie e le basi degli
   risultati intermedi del corpo. Partendo da `specifica-0.1.0`, conserva entrambe
   le basi. Esplicita le conversioni dove servono a mantenere la lettura.
3. Scrivi su una copia, conserva le coordinate d’origine e confronta gli
   alberi tenendo conto dei cambi di nome. Confronta anche i domini,
   le garanzie, gli effetti e la codifica di ogni firma esportata. Se la
   nuova regola restringe il dominio, mostra un ingresso che prima era ammesso. Lascia la
   scelta di modificare il contratto a chi ne risponde.
4. Ricontrolla i moduli in ordine di dipendenza. Registra profilo, basi,
   interfaccia e versioni delle regole fra le dipendenze di ogni prova.
   Rigenera gli obblighi che ne dipendono e sostituisci il programma
   precedente solo dopo il riscontro e la firma.

Per mettere alla prova il traduttore, salva la prima funzione in `ritorno.tale`.
Esegui `./talec ritorno.tale --verifica`. Poi ripeti il controllo cambiando
soltanto il corpo come nella seconda versione.

```tale
pubblica funzione ritorno(x: Intero) restituisce Intero
    garantisce { risultato == (x + 1) - 1 }
{ x }
```

```tale rifiuta: Superamento dei 64 bit nel calcolo del risultato
pubblica funzione ritorno(x: Intero) restituisce Intero
    garantisce { risultato == (x + 1) - 1 }
{ (x + 1) - 1 }
```

Prova il primo corpo sul massimo con segno, 9 223 372 036 854 775 807.
L’uguaglianza nella garanzia vale perché la somma appartiene al calcolo
matematico. Nel secondo corpo la macchina dovrebbe produrre quel successivo
prima della sottrazione. Il compilatore accetta la prima versione e rifiuta
la seconda.

Dopo la migrazione devi trovare `Intero64` sia nel parametro sia nel
risultato. Se resta `Intero` per `x`, R1 calcola la somma
in precisione arbitraria e anche la seconda funzione supera il controllo.
Il rifiuto scomparso rivela l’errore di traduzione. Per ampliare davvero
il dominio devi rivedere il contratto con chi usa la funzione.

### Come trattare i letterali durante la traduzione

La nuova base può cambiare anche se hai rinominato tutti i tipi. Supponi
che un legame locale puro contenga solo la somma di due letterali. Nel
profilo storico di `talec` la base eseguibile è quella a 64 bit. Senza
l’annotazione, in R1 la definizione avrebbe base matematica.

Salva sul vecchio albero la base di ogni operazione. Se una foglia
rappresentava un letterale $k$ a 64 bit, puoi renderlo indipendente dal
contesto scrivendo `restringi(estendi(k))`. In questa notazione sostituisci
a `k` le cifre col loro segno. La conversione interna chiede una parola,
quella esterna la ricostruisce. La [regola della base](specifica.md#come-si-sceglie-la-base-in-r1)
consente poi di togliere le coppie ridondanti, a condizione di riottenere
le stesse basi rianalizzando il testo.

Confronta due traduzioni di `1 + 2` senza destinazione. Nella prima scrivi
`restringi(estendi(1)) + 2`. La somma avviene sulla base limitata. Nella
seconda scrivi `restringi(1 + 2)`. La somma è matematica. Con i dati scelti
entrambe producono 3. Sostituisci ora 1 con 9 223 372 036 854 775 807 e
sottrai 2 **prima della conversione finale** nella seconda versione. Il
seguente confronto conserva anche il risultato atteso se il calcolo riesce.

| Forma nella proposta R1 | Primo obbligo a rischio con $M=2^{63}-1$ |
| --- | --- |
| `(restringi(estendi(9223372036854775807)) + 2) - 2` | La somma di base limitata richiede $M+2\in I_{64}$. L’obbligo è falso. |
| `restringi((9223372036854775807 + 2) - 2)` | La restrizione finale richiede $M\in I_{64}$. L’obbligo è vero. |

Quando migri una clausola di prova riproduci invece l’aritmetica della
formula e conserva i punti in cui entrano i dati di macchina. Per i nomi
locali verifica sia il tipo della definizione sia la sicurezza sui percorsi
d’uso. Puoi ora enunciare esattamente il risultato che giustifica questa
procedura per le espressioni pure.

### Perché la migrazione conserva il calcolo

**Lemma per il frammento scalare puro.** Considera un’espressione i cui soli nomi
liberi sono parametri della firma. Ammetti letterali con segno, somma,
sottrazione, prodotto, confronti e scelta. Supponi che il
traduttore conservi i riferimenti, le basi di ogni nodo, i predicati
e i punti di conversione. Interpreta i parametri di partenza e quelli
tradotti mediante la stessa inclusione in $\mathbb Z$. Allora, per
ciascun ingresso ammesso, i due alberi hanno lo stesso valore o incontrano
la stessa prima operazione indefinita nell’ordine del modello.

**Dimostrazione.** Per induzione strutturale, un nome recupera lo stesso
argomento e un letterale conserva segno e valore. Per un’operazione applica
l’ipotesi ai figli nell’ordine di valutazione. Se uno fallisce, il calcolo
si arresta sullo stesso figlio. Altrimenti la stessa operazione riceve gli
stessi valori sulla stessa base e il controllo del dominio dà lo stesso
esito. Per un confronto l’inclusione conserva e riflette l’ordine. La
scelta valuta perciò lo stesso ramo, al quale si applica l’induzione.
Questo conclude la prova. $\square$

Per usare il lemma su un modulo collegato occorre inoltre far corrispondere
le chiamate, i dati esterni e i prestiti. La prova della sottrazione di
[`residuo`](specifica.md#ingressi-esito-e-controesempio) copre già il corpo.
Resta da specificare come arrivano i due numeri.

### Quali dati attraversano il confine

Per `Intero64` conserva la [parola di otto byte](canali.md) e il testo
decimale con segno ammesso dal canale. Nel passaggio da `residuo` storico
alla firma R1 i due campi di ingresso e l’unico campo d’uscita conservano
posizione, larghezza e ordine. Una firma mista richiede un adattatore che
verifichi prima gli estremi e poi i predicati sui valori decodificati.

### Come si legge un intero di precisione arbitraria

**Proposta R1.** Per provare un’interfaccia mista comincia con una riga di
testo per chiamata. Fissa il formato prima di leggere il primo byte. Chiameremo
questo formato **decimale R1**. La firma decide il numero e il tipo dei
campi. Ecco la regola per una firma con
almeno un ingresso intero e un unico risultato intero. Tutti gli altri
ingressi devono essere anch’essi interi.

```text
riga       = campo { " " campo } LF
campo      = "0" | [ "-" ] positivo
positivo   = iniziale { cifra }
iniziale   = "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
cifra      = "0" | iniziale
LF         = ? byte 10 ?
```

Usa i byte ASCII. Fra due campi deve comparire esattamente un byte 32.
Il meno è il byte 45. Leggi ogni cifra di codice $b$ sostituendo
all’accumulatore $a$, inizialmente zero, il valore $10a+(b-48)$ in
$\mathbb Z$. Applica il segno alla fine. Dopo la cifra in posizione $k$,
contando da uno, l’accumulatore vale il numero descritto dalle prime $k$
cifre. La prova per induzione parte dall’accumulatore zero. Per il passo,
moltiplica per dieci il valore del prefisso e aggiungi la cifra appena letta.
Per stampare un intero diverso da zero, dividi per dieci il valore assoluto
e ripeti sul quoziente finché ottieni zero. I resti in ordine inverso
ricostruiscono le cifre per unicità di quoziente e resto. Per un intero
negativo premetti il byte 45. A zero assegna la sola grafia `0`.
Puoi dunque decodificare e ricodificare ciascun campo ammesso ottenendo
esattamente i byte di partenza.

Chi avvia il processo stabilisce se invierà una chiamata o un lotto.
Per una chiamata esigi una sola riga seguita dalla fine del flusso.
Per un lotto ammetti zero o più righe complete. Ogni LF chiude una
chiamata e la fine del flusso chiude l’invio. Il flusso vuoto rappresenta
quindi un lotto vuoto. Un LF da solo è sempre un errore perché manca il
primo campo. In modalità singola controlla l’intera prima riga prima
di cercare altri dati. Se la prima è valida,
il primo byte dopo LF è già in eccesso. Se manca perfino la
prima riga, segnala la fine del flusso alla posizione zero.

Esamina una riga alla volta. Completa ogni fase prima di passare alla
successiva sulla stessa riga. Conta i byte da zero nell’intero invio.
Numera invece righe, campi e clausole a partire da uno.

1. Controlla la grafia. Indica il primo byte che impedisce di completare
   il prefisso secondo la produzione `riga`. Se il flusso termina mentre
   attendi LF indica la lunghezza in byte dell’invio.
2. Confronta il numero dei campi con l’arità. Se sono troppi indica l’inizio
   del primo campo inatteso. Se sono troppo pochi indica la posizione di LF.
3. Decodifica i campi e controlla la rappresentabilità da sinistra a destra.
   Controlla poi gli intervalli e i raffinamenti nell’ordine dei parametri,
   infine i requisiti nell’ordine in cui compaiono nella firma. Quando il
   controllo fallisce indica riga e campo o clausola. Ferma la lettura,
   saltando le condizioni successive e il corpo.

Se i dati violano la regola, il processo decimale R1 lascia vuota l’uscita
ordinaria e termina con codice 65. Se l’invio è ammesso, scrive una riga
per chiamata nell’ordine d’ingresso e termina con codice 0. Ogni risposta
intera occupa un solo campo seguito da LF.

In un lotto trattieni i risultati fino alla convalida dell’intero invio.
Se sopraggiunge un guasto di trasporto durante la pubblicazione, anche un prefisso già
consegnato fa parte dell’osservazione.

| Byte osservati | Tipo o firma | Esito della lettura |
| --- | --- | --- |
| `5 2\n` | `residuo` | Esce `3\n`. |
| `5 6\n` | `residuo` | Fallisce il limite superiore del secondo parametro. |
| `5 2\n5 6\n` in un lotto | `residuo` | Fallisce il secondo campo della seconda riga. Anche il risultato della prima resta in sospeso e l’uscita è vuota. |
| `05 2\n`, `5  2\n` oppure `5 2` senza LF | `residuo` | Falliscono nell’ordine la grafia, la separazione, la chiusura. |
| `-0\n`, `+3\n` | Un intero di qualunque base | Grafia invalida. |
| `9223372036854775808\n` | Prima `Intero64`, poi `Intero` | Valore fuori base nella prima lettura. Nella seconda il valore è esatto e si passa ai requisiti. |

Nella tabella `\n` indica un byte LF. Il processo [decimale della 0.1.0](esecuzione.md#produrre-ed-eseguire-un-binario-decimale)
ammette anche la fine del file dopo l’ultima cifra. Poiché questa possibilità
rende indistinguibili una riga completa e una troncata subito dopo una cifra,
la nuova interfaccia impone il terminatore. Un adattatore dichiarato può
decodificare secondo il vecchio profilo e ricodificare i dati validi in R1.
Per i lotti R1 dichiara come limiti di risorse il numero massimo di righe
e quello di byte in ciascun verso. Una richiesta che li supera esaurisce la
capacità concordata. Il suo intero può ancora appartenere al tipo.
Per il canale binario a parole fisse occorre una prova di rappresentabilità
oppure un protocollo distinto con una versione esplicita.

### Un confronto fra i due lettori

La stessa riga può rappresentare la coppia giusta e avere una grafia
che devi rifiutare. Ripeti il confronto sul profilo di `talec`.

```sh
printf '5 2\n'  | ./talec esempi/residuo.tale --interpreta --lotto -
printf '05 2\n' | ./talec esempi/residuo.tale --interpreta --lotto -
printf '5  2\n' | ./talec esempi/residuo.tale --interpreta --lotto -
printf '5 2'    | ./talec esempi/residuo.tale --interpreta --lotto -
```

**Comportamento osservato.** Nell’[ambiente delle prove](revisione.md#dal-sorgente-al-processo)
tutte e quattro le invocazioni hanno restituito 3. Con il lettore canonico
di R1 soltanto la prima grafia supera il controllo. Nelle altre tre
l’errore cade rispettivamente sul secondo byte, sul secondo spazio e
sulla fine del flusso. Le posizioni sono 1, 2 e 3. Se un lettore separa
subito i campi e converte le cifre, perde la distinzione prima ancora di
applicare il contratto.

Ora invia `5 6\n5 x\n`. Il [lettore di lotti della 0.1.0](../../tale/lotto.py)
controlla la grafia delle due righe prima di applicare i requisiti. In
questa prova segnala la `x` della seconda. Nel decimale R1 prevale la prima
riga, perché la coppia `5 6` è già fuori dal dominio. In modalità singola
prevale lo stesso errore. Se cambi soltanto 6 in 2 la prima riga
diventa valida. La modalità singola segnala allora il byte alla posizione 4
che apre la seconda riga. In modalità lotto l’errore è la `x` in posizione 6.
In entrambi i casi il chiamante riceve zero righe di risultato.

### In quale ordine adeguare gli strumenti

Ogni passaggio presuppone che il precedente abbia superato il proprio
collaudo. Mantieni disponibile il lettore storico per ripetere il confronto.

| Fase | Lavoro previsto | Criterio per passare alla fase seguente |
| --- | --- | --- |
| 1. Manuale, esempi e lettore | Fissa il profilo di partenza e costruisci un solo albero con le [produzioni R1](grammatica.md#grammatica-differenziale-di-r1). | Le due grafie di `residuo`, ciascuna nel proprio profilo, producono la stessa firma risolta. Aggiungere una struttura estranea conserva l’albero dell’identità. Una collisione indica entrambi i nomi. |
| 2. Tipi numerici e interprete | Annota basi e conversioni. Implementa gli interi di precisione arbitraria e distingui l’esaurimento di memoria da un valore fuori dominio. | L’interprete calcola il successivo del massimo sulla base pura. Rifiuta la prima somma fuori limite anche se il valore finale è rappresentabile. |
| 3. Generatore di obblighi, risolutore e nucleo | Ricostruisci i vincoli a ogni nodo e registra le ipotesi di percorso. Controlla testimoni, limiti e garanzie nel profilo dichiarato. | I due corpi di `ritorno` conservano esiti opposti. La [prova alterata](revisione.md#come-leggere-il-certificato) fallisce anche dopo una verifica precedente riuscita. |
| 4. Compilatore e canali | Usa la precisione arbitraria sulle macchine che la supportano. Scegli una parola fissa soltanto con limiti dimostrati su tutti i nodi raggiunti. | Confronta valori, errori ed effetti con l’interprete. Se la macchina non può rappresentare il valore, indica operazione, posizione e tipo richiesto prima di emettere codice. |
| 5. Raffinamenti | Estendi nell’ordine risultati e parametri, campi, dati delle varianti, viste e istanze. Trasferisci i predicati fra costruttori, rami e decodifica. | Accetta un codice attivo valido, respingi lo zero attivo e riconosci lo zero di riempimento del caso assente. Ricontrolla gli invarianti a ogni scrittura. |
| 6. Estensioni | Aggiungi vincoli astratti, effetti e firme dipendenti solo dopo le regole di formazione e le prove di conservazione pertinenti. | Lo scambio parametrico conserva i due tipi. Un’addizione priva di vincolo fallisce già nella definizione. La restituzione di una vista deve rispettare origine e durata. |

La precisione arbitraria richiede spazio per le cifre e tempo per elaborarle.
Il valore matematico resta definito anche se la macchina esaurisce le risorse.
La diagnosi di esaurimento deve riferire l’operazione interrotta. Una
destinazione che supporta soltanto parole da 64 bit può eseguire un calcolo
puro limitato previa [prova di trasferimento](algebra.md#teorema-di-trasferimento).
Per una somma senza limite deve dichiarare che manca la rappresentazione.

## Come citare una regola

Indica il numero dell’edizione, il capitolo e il titolo della sezione.
Per ottenere un collegamento diretto, seleziona la sezione nel sommario
e copia l’indirizzo che compare nel browser.
Verifica che il percorso contenga `/0.1.0/` e che dopo il segno `#` compaia
il nome della sezione. Chi apre il collegamento ritroverà la stessa regola
anche quando la pagina iniziale del manuale presenterà un’altra edizione.
La ricerca riguarda soltanto l’edizione che stai leggendo.

Per una regola proposta aggiungi il profilo R1, la revisione del testo e
il frammento di cui assumi le regole. Gli esempi della stessa edizione
possono avere una grafia diversa quando illustrano il lettore attuale.

Quando citi un limite, indica dove viene stabilito. La [grammatica](grammatica.md)
determina quali forme puoi scrivere nel sorgente. I capitoli sui tipi e sulle
espressioni spiegano come interpretarle. Il capitolo sull’[esecuzione](esecuzione.md)
precisa come fornire i dati e leggere l’esito. Un limite operativo, come il
numero massimo di righe di un lotto, può cambiare anche se il linguaggio
continua ad ammettere esattamente gli stessi programmi.

## Crediti

Il gruppo TALE Contributors pubblica i testi e gli esempi con licenza Apache 2.0.
Il [marchio fra graffe](marchio.md) riprende il frontespizio tipografico
di TALE. Il paesaggio di copertina è un’illustrazione generata per il manuale.
I caratteri Bodoni Moda, Source Serif 4 e Source Sans 3 sono distribuiti
con licenza SIL Open Font License 1.1.
