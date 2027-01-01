<!-- SPDX-License-Identifier: Apache-2.0 -->

# Contratti e dimostrazioni

Un contratto risponde a due domande. Quali ingressi accetta la funzione?
Che cosa deve valere per il risultato su ciascuno di quegli ingressi?
Per capire se manca una condizione, cerca un calcolo sbagliato che rispetti
tutte le garanzie.

## Descrivere il risultato

```tale
pubblica funzione massimo(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato >= primo }
    garantisce { risultato >= secondo }
    garantisce { risultato == primo o risultato == secondo }
{
    se primo > secondo { primo } altrimenti { secondo }
}
```

Per 3 e 7 le prime due garanzie ammettono anche 100. La terza obbliga a
scegliere uno dei dati e resta soltanto 7. A parità di dati lo stesso
valore soddisfa entrambe le alternative.

Salva l’esempio in `massimo.tale` e lancia `./talec massimo.tale --verifica`.
Per provocare un errore, modifica nel solo corpo `>` in `<`. Il programma
sceglie il minore. Ogni coppia di interi diversi viola almeno una delle
prime due garanzie. La diagnosi indica una clausola e una coppia concreta.
Con due numeri uguali la modifica passerebbe inosservata in una prova
su quel singolo ingresso.

## Ordinare le clausole

Per una funzione scalare scrivi le clausole dopo la firma in questo ordine.
Ciascuna racchiude un blocco fra graffe.

| Clausola | Quante | Significato |
| --- | --- | --- |
| `richiede` | Zero o più | Condizione logica sugli ingressi |
| `diminuisce` | Una per funzione ricorsiva, facoltativa nelle [visite strutturali](alberi.md) | Misura intera di [terminazione](ricorsione.md) |
| `garantisce` | Una o più, facoltative se il risultato ha un intervallo | Proprietà logica dell’esito su tutto il dominio |
| `dimostra` | Zero o più | Passo logico da provare prima delle garanzie |

L’ultimo blocco contiene il calcolo. `risultato` indica il valore di quel
blocco, con il tipo dichiarato dopo `restituisce`. È disponibile in
`garantisce` e `dimostra`. Un uso dentro `richiede` o nel calcolo stesso
produce una diagnosi. Puoi usare [legami locali](espressioni.md) in ciascuna
clausola. Ogni legame termina alla chiusura del proprio blocco.

## Stabilire il dominio

```tale
pubblica funzione successivo(n: Intero) restituisce Intero
    richiede { n >= 0 }
    richiede { n <= 9 }
    garantisce { risultato >= 1 e risultato <= 10 }
    garantisce { risultato == n + 1 }
    dimostra { risultato > n }
{ n + 1 }
```

Leggi i due requisiti come due domande in successione. Con −1 basta il
primo confronto per escludere l’ingresso. Con 10 è il secondo a escluderlo.
Con 9 entrambi riescono e il corpo restituisce 10. Il dominio, cioè
l’insieme degli ingressi ammessi, comprende i dieci interi da 0 a 9.

Prova a sostituire 9 con −1. Nessun intero può essere al tempo stesso
maggiore o uguale a 0 e minore o uguale a −1. In un dominio vuoto perfino
una garanzia falsa per ogni intero supererebbe il controllo, perché
mancherebbe un ingresso su cui smentirla. Per questo il verificatore
richiede almeno un ingresso ammesso, anche per una funzione privata.

Se la firma lascia liberi i parametri e ometti le clausole `richiede`,
il requisito implicito è `0 == 0`. Ogni ingresso rappresentabile del tipo
dichiarato è allora ammesso.

I requisiti devono poter decidere in sicurezza se accettare qualunque
ingresso, compreso quello che verrà escluso. Per proteggere `n + 1`
scrivi prima `richiede { n < 9223372036854775807 }` e poi l’eventuale
requisito che calcola la somma. Il secondo requisito viene valutato
soltanto se il primo è vero.

### Che cosa limita il dominio?

Nella [specifica](algebra.md) il dominio di una funzione di un parametro
di tipo $A$ con requisito $P$ è $D=\{x\in A\mid P(x)\}$. Per esempio,
con il solo requisito $x\ge 0$ ottieni tutti i naturali se scegli come base
l’intero matematico `Intero`. Con `Intero64` ottieni invece i valori da
$0$ a $2^{63}-1$. Per restituire il successivo nello stesso tipo devi
escludere l’ultimo ingresso.

Prova a togliere
il requisito `n <= 9` da `successivo`. Sul massimo rappresentabile la
formula $n+1$ vale $2^{63}$ negli interi matematici. L’addizione nel
corpo esce dall’intervallo prima che tu possa restituire quel valore.
Se limiti `n` a 9223372036854775806, la somma è sicura ma la garanzia
`risultato <= 10` fallisce già per 10. Il requisito iniziale protegge
sia il calcolo sia la promessa sul risultato.

## Leggere il contratto nella firma

In `successivo` puoi spostare i due requisiti e la prima garanzia nella
firma usando gli [intervalli inclusivi](tipi.md). Mantieni l’uguaglianza
e il passo di prova.

```tale
pubblica funzione successivo(n: Intero da 0 a 9) restituisce Intero da 1 a 10
    garantisce { risultato == n + 1 }
    dimostra { risultato > n }
{ n + 1 }
```

TALE controlla gli intervalli dei parametri nell’ordine della firma,
poi le clausole `richiede` nell’ordine scritto. Se aggiungi
`richiede { n + 1 <= 9 }`, il controllo della somma riguarda solo gli
interi da 0 a 9. Il nuovo dominio va da 0 a 8.

L’intervallo di ritorno aggiunge la garanzia
`risultato >= 1 e risultato <= 10`. Con il solo `restituisce Intero` serve
almeno una clausola `garantisce`. Con l’intervallo sul risultato puoi
ometterle tutte. Riparti dall’esempio senza requisiti aggiuntivi, togli il blocco
e cambia il corpo in `{ 10 }`. Anche il passo `risultato > n` resta vero,
ma per 0 ottieni 10 anziché 1.

Un limite può dipendere da un altro parametro. Con `n: Intero` e
`p: Intero da 0 a n` la coppia (0, 0) è un testimone. Per `n = -1`
manca un valore ammesso di `p`. Aggiungendo `richiede { n < 0 }` elimini
tutte le coppie. Sul risultato basta invece un solo ingresso ammesso
con estremi invertiti per smentire la promessa. Per esempio, con
`n: Intero da 0 a 1` e `restituisce Intero da n a 0` nessun calcolo
può soddisfare il contratto per 1.

## Dare un nome a una condizione

```tale
predicato tra_zero_e(n: Intero, limite: Intero) {
    n >= 0 e n <= limite
}

predicato minuto(m: Intero) {
    tra_zero_e(m, 59)
}

pubblica funzione seguente(minuti: Intero) restituisce Intero
    richiede { minuto(minuti) }
    garantisce { minuto(risultato) }
    garantisce { minuti == 59 implica risultato == 0 }
    garantisce { minuti < 59 implica risultato == minuti + 1 }
{
    se minuti == 59 { 0 } altrimenti { minuti + 1 }
}
```

Espandi mentalmente `minuto(minuti)`. Ottieni `tra_zero_e(minuti, 59)`,
cioè `minuti >= 0 e minuti <= 59`. All’uscita, `minuto(risultato)` impone
lo stesso intervallo alla risposta. Questa sola garanzia permetterebbe di
restituire sempre zero.

Segui le altre due garanzie sul confine dell’ora. Per 58 vale la condizione
`minuti < 59`, quindi il risultato deve essere 59. Per 59 vale invece
`minuti == 59` e la risposta deve tornare a zero. Insieme, le due condizioni
coprono tutti i minuti ammessi.

Dichiara i predicati nel file prima delle funzioni. Ciascuno riceve uno
o due interi e produce una condizione. Usa ogni parametro. Puoi riferirti
a costanti del file, ad abbreviazioni locali e a predicati già definiti.
Scegli un nome distinto dalle funzioni, dai parametri del predicato e dai
valori logici. Il predicato resta nel file che lo dichiara.

Il lettore sostituisce simultaneamente i parametri nella formula. Passa
nomi interi o numeri. Se scrivi `minuto(minuti + 1)` la diagnosi chiede
un nome o una costante intera. Nella garanzia puoi usare direttamente
`minuto(risultato)`. Un legame locale si espande prima di questo controllo.
Nella garanzia puoi scrivere `sia dopo = minuti + 1` e sulla riga seguente
`minuti < 59 implica (dopo >= 0 e dopo <= 59)`. Se provi ad abbreviare
i due confronti con `minuto(dopo)`, il lettore ritrova la somma e la respinge.
La formula espansa segue le regole aritmetiche del punto in cui compare.
Una [funzione privata](funzioni.md) che
restituisce `Logico` ha invece un proprio contratto e si chiama nel corpo.

## Seguire la verifica

1. Il verificatore controlla la sicurezza dei requisiti e cerca un ingresso
   che li soddisfi tutti.
2. Sugli ingressi ammessi controlla ogni operazione eseguita nel corpo,
   inclusi gli intermedi. Tiene conto del ramo scelto e degli operandi
   saltati dalle [operazioni logiche](espressioni.md). A ogni chiamata
   verifica gli argomenti e il dominio della funzione chiamata.
3. Prova i passi `dimostra` nell’ordine scritto. Ciascun passo provato
   diventa disponibile per quelli successivi e per le garanzie.
4. Per ogni garanzia, inclusi i limiti del risultato nella firma, cerca un
   ingresso ammesso che la renda falsa. La prova riesce quando ha escluso
   ogni violazione.

Nelle garanzie e nei passi di prova le operazioni lavorano sugli interi
matematici. Per esempio, una garanzia può confrontare i quadrati di due
numeri anche se il prodotto supera i 64 bit. Nei requisiti e nel corpo ogni
intermedio di base `Intero64` deve rientrare nel suo intervallo.
In `successivo` prova a sostituire
il passo con `dimostra { risultato > n + 1 }`. Il passo falso blocca
la verifica anche se le due garanzie sono vere.

## Capire un rifiuto

| Esito | Che cosa controllare |
| --- | --- |
| Errore di lettura o di tipo | Controlla la posizione indicata, l’ordine delle clausole e il tipo dell’espressione. |
| Dominio vuoto | Cerca un dato che soddisfi insieme tutti i requisiti. |
| Controesempio | Sostituisci i dati indicati nella guardia e segui solo il percorso selezionato. |
| Prova inconclusa | L’obbligo resta aperto. Isola la formula e cerca un passo intermedio dimostrabile. |
| Errore dello strumento | Controlla il comando e la disponibilità del risolutore con `z3 -version`. |

Se il controesempio riguarda una chiamata, controlla il contratto della
privata. Chi chiama può usare solo le garanzie pubblicate dalla funzione,
anche se il corpo realizza una proprietà più forte. Ogni esito rimasto
aperto impedisce la firma. Una verifica riuscita copre tutte le promesse
scritte. Per controllarne la precisione, altera una soglia nel calcolo
lasciando fisse le clausole e cerca il primo ingresso su cui la risposta
dovrebbe cambiare.

## Proteggere il controllo all’ingresso

Un contatore deve poter avanzare di una posizione e, dopo l’avanzamento,
essere positivo. Prova con −1, 0 e il massimo rappresentabile
con segno su 64 bit. Il primo e l’ultimo dato devono essere respinti in sicurezza.

```tale
pubblica funzione incremento(n: Intero) restituisce Intero
    richiede { n < 9223372036854775807 }
    richiede { n + 1 > 0 }
    garantisce { risultato > n }
{ n + 1 }
```

Il secondo requisito si valuta per n minore del massimo. Per −1 calcola
0 ed esclude il dato. Per 0 calcola 1 e ammette il dato. Per il massimo
il primo requisito interrompe il controllo prima dell’addizione.

```tale rifiuta: Superamento dei 64 bit nella precondizione
pubblica funzione incremento(n: Intero) restituisce Intero
    richiede { n + 1 > 0 }
    richiede { n < 9223372036854775807 }
    garantisce { risultato > n }
{ n + 1 }
```

Scambiando le righe il dominio matematico rimane da 0 a 9223372036854775806.
Il nuovo programma fallisce sul massimo prima di sapere che va escluso.
Usa un [raffinamento](tipi.md) sul parametro per esprimere il confine
prima di qualunque calcolo nel requisito.

## Distinguere il contratto dal corpo

Per registrare una durata ricevi due istanti in secondi dall’inizio di un
quarto d’ora. Il secondo può coincidere col primo. Il risultato deve
ricostruire il secondo quando lo sommi al primo.

```tale
pubblica funzione durata(prima: Intero da 0 a 900, dopo: Intero da prima a 900)
    restituisce Intero da 0 a 900
    garantisce { risultato + prima == dopo }
{
    intervallo(prima, dopo)
}

funzione intervallo(inizio: Intero da 0 a 900, fine: Intero da inizio a 900)
    restituisce Intero da 0 a 900
    garantisce { risultato == fine - inizio }
{ fine - inizio }
```

Per `60 90` la funzione privata riceve inizio 60 e fine 90. L’intervallo del ritorno
le consente ogni valore da 0 a 900. L’uguaglianza le impone 30. La pubblica
usa questa uguaglianza sostituendo insieme i due argomenti e prova 30 + 60 = 90.

Togli soltanto la garanzia esplicita di `intervallo`. Il corpo restituisce
ancora 30, ma chi chiama deve accettare qualunque esito del contratto ridotto.

```tale rifiuta: Garanzia violata
pubblica funzione durata(prima: Intero da 0 a 900, dopo: Intero da prima a 900)
    restituisce Intero da 0 a 900
    garantisce { risultato + prima == dopo }
{
    intervallo(prima, dopo)
}

funzione intervallo(inizio: Intero da 0 a 900, fine: Intero da inizio a 900)
    restituisce Intero da 0 a 900
{ fine - inizio }
```

Per esempio, a `0 900` la sola garanzia di tipo della privata ammetterebbe
0, insufficiente per la funzione pubblica. Il controesempio riguarda ciò che si può
dedurre dalla chiamata. Per riparare la prova ripristina la relazione fra
l’esito e gli estremi.

## Decidere se tenere un passo di dimostrazione

Per il quadrato di n puoi partire dal quadrato successivo e sottrarre la
differenza fra quadrati consecutivi. Il primo passo espande il quadrato, il
secondo riconosce il risultato calcolato. Il verificatore ricava infine la
promessa eliminando i termini uguali di segno opposto.

```tale
pubblica funzione scarto(n: Intero da 0 a 100) restituisce Intero
    garantisce { risultato == n * n }
    dimostra { (n + 1) * (n + 1) == n * n + 2 * n + 1 }
    dimostra { risultato == (n + 1) * (n + 1) - 2 * n - 1 }
{
    (n + 1) * (n + 1) - (2 * n + 1)
}
```

A n uguale a 3 si ottiene 16 − 7, cioè 9. Nella variante seguente il corpo
e la garanzia sono identici, ma il primo passo vorrebbe 16 uguale a 17.

```tale rifiuta: Passo di prova falso
pubblica funzione scarto(n: Intero da 0 a 100) restituisce Intero
    garantisce { risultato == n * n }
    dimostra { (n + 1) * (n + 1) == n * n + 2 * n + 2 }
    dimostra { risultato == (n + 1) * (n + 1) - 2 * n - 1 }
{
    (n + 1) * (n + 1) - (2 * n + 1)
}
```

La diagnosi precede l’esame della garanzia perché un lemma entra fra le
ipotesi solo dopo la sua prova. Ripeti senza i due passi. Se il risolutore
chiude comunque la domanda, puoi scegliere se mantenere le due righe per
rendere leggibile il ragionamento. Per vedere quali formule vengono escluse
segui gli [obblighi di verifica](verifica.md). Per confrontare l’implicazione
del contratto con le regole della teoria proposta leggi i
[fondamenti](fondamenti.md).
