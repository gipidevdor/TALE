<!-- SPDX-License-Identifier: Apache-2.0 -->

# Funzioni e moduli

Una funzione dichiara i dati che riceve, il tipo che restituisce e le
proprietà del calcolo. In un programma con una sola funzione aggiungi
`pubblica` alla firma. Il nome della funzione identifica il punto d’ingresso.

## Firma e corpo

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

Per 0 la funzione privata restituisce `falso` e la funzione pubblica restituisce 0.
Per 1 i due valori sono `vero` e 1. Se provi `attivo(livello) + 1` il
controllo dei tipi rifiuta l’addizione tra un logico e un intero.

Una firma ordinaria specifica almeno un parametro. Per aggiungerne altri,
separa con virgole le coppie `nome: tipo`. Dopo `restituisce` indica il tipo
dell’unico valore prodotto. Seguono le [clausole del contratto](contratti.md)
e infine il corpo. L’ultima espressione del corpo fornisce il risultato.
Nel corpo ordinario puoi introdurre [nomi locali](espressioni.md) prima
dell’espressione finale.

Nel calcolo singolo la firma pubblica accetta interi o [tipi composti](tipi.md)
concreti. Qui `livello` e il risultato occupano una parola ciascuno.
Per applicare i limiti di 256 parole in ingresso e 128 in uscita, segui
il [conteggio dei campi](tipi.md#contare-le-parole-di-una-firma). La privata
`attivo` può restituire direttamente un `Logico`.

## Passare una posizione a una funzione privata

Per una fila di tre elementi la posizione 1 indica il primo elemento,
di indice 0. La posizione 3 indica l’ultimo, di indice 2. In
`esempi/indice.tale` la lunghezza della fila determina le posizioni ammesse.

```tale
pubblica funzione indice(lunghezza: Intero da 1 a 1024, posizione: Intero da 1 a lunghezza)
    restituisce Intero da 0 a lunghezza
    garantisce { risultato == posizione - 1 }
{
    precedente(posizione)
}

funzione precedente(n: Intero da 1 a 1024) restituisce Intero
    garantisce { risultato == n - 1 }
{
    n - 1
}
```

```sh
./talec esempi/indice.tale --verifica
printf '3 1\n3 3\n' | ./talec esempi/indice.tale
```

Ottieni 0 e 2. Prova anche `3 4`. La quarta posizione manca nella fila di
tre elementi. Il comando lo riconosce dalla firma pubblica e respinge
la riga prima di eseguire il calcolo.

Il compilatore deve garantire che la chiamata privata sia lecita per
**ogni** riga ammessa. Segui i [limiti della firma](tipi.md) da destra
a sinistra. La posizione è compresa fra 1 e la lunghezza, che a sua volta
può arrivare a 1024. Perciò `precedente` riceve sempre un valore fra 1 e
1024. Al ritorno, la sua garanzia stabilisce che il risultato vale
`posizione - 1`, proprio quanto promette `indice`.

Su una copia abbassa a 1023 soltanto il massimo di `n`. La coppia
`1024 1024` soddisfa ancora la firma pubblica. La privata ora esclude
l’ultima posizione di quella fila. Basta l’esistenza di questa coppia
perché la [verifica](verifica.md) respinga la chiamata già in compilazione.

## Ordinare le dichiarazioni

Apri il file con le eventuali direttive `usa`. Seguono le costanti, i
[predicati](contratti.md) e l’eventuale [scansione](scansione.md).
Se usi strutture o varianti dichiara il primo tipo prima delle funzioni.
Poi puoi alternare altri tipi e funzioni.
Scrivi una sola funzione pubblica nel file principale. Puoi collocare
le private sia prima sia dopo la funzione pubblica.

I nomi delle funzioni sono distinti nell’unità. I parametri sono distinti
all’interno della firma e visibili nella funzione a cui appartengono.
Con più funzioni scegli per i parametri nomi diversi da tutte le funzioni
del file. Due funzioni distinte possono chiamare `x` il proprio parametro.

## Chiamare una funzione

Scrivi il nome seguito dagli argomenti fra parentesi. Passa un valore
per ogni parametro nell’ordine dichiarato. Gli argomenti si valutano
da sinistra a destra. Nel corpo puoi annidare chiamate negli argomenti
o limitarle a un ramo. Nelle clausole di una funzione scalare usa formule
e [predicati](contratti.md). Una chiamata ordinaria in una garanzia viene
respinta.

Prima di chiamare una funzione devi poter dimostrare i suoi requisiti
con i dati disponibili sul percorso. Dopo la chiamata puoi usare le sue
garanzie. Nell’esempio `attivo` deve specificare che cosa accade anche a
zero. Con la sola garanzia `x > 0 implica risultato`, il contratto consentirebbe
una risposta vera a zero e la prova di `ingresso` fallirebbe.

## Usare una funzione di un altro file

Puoi usare la scelta del maggiore per imporre una soglia di dieci unità.
Prepara [il modulo `fascia`](sintassi.md#usare-una-funzione-di-un-altro-file)
accanto a `massimo.tale`. Compilata da sola, la funzione `massimo` è pubblica.
Nell’unità di `fascia` diventa privata. Il compilatore ne verifica il
contratto prima di quello della funzione che la chiama.

Scrivi una sola direttiva per riga. Dopo `usa` serve un nome semplice.
Con `usa massimo.tale` il punto rende la direttiva invalida. Il compilatore
aggiunge l’estensione e cerca nella cartella del principale un file ordinario
leggibile, senza seguire collegamenti simbolici. In quel file dichiara una
sola funzione pubblica omonima con la sintassi corrente. Puoi affiancarle
costanti e predicati locali. Elenca tutte le dipendenze una volta sola nel
principale. Un’altra direttiva in un file importato provoca un errore.

Sono ammessi al massimo 15 file esterni. L’intera unità ha un limite di
16 funzioni e [65 536 byte](lessico.md). Ogni specializzazione di una
[privata generica](tipi.md) conta una volta. Una funzione che restituisce
più campi conta una volta sola anche se ogni campo ha un calcolo distinto.

Per l’impronta delle prove conta il testo originale, compresi commenti
e fine riga. Senza direttive l’impronta considera soltanto i byte del file
principale. Con `usa`, la sequenza comincia con `ff 54 41 4c 45 01` in
esadecimale. Seguono il principale e i file nell’ordine delle direttive.
Ogni file è preceduto dalla lunghezza in byte su 32 bit a partire dal byte
più significativo. Se cambi anche un solo commento in un modulo, rigenera
gli [obblighi](verifica.md) per collegarli al nuovo testo.

## Ripetere un passo

```tale
costante turni: Intero = 3

pubblica funzione carica(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 10 }
    garantisce { risultato == n + 3 }
{
    ripeti turni volte da n applica aggiungi
}

funzione aggiungi(x: Intero) restituisce Intero
    richiede { x >= 0 e x < 13 }
    garantisce { risultato == x + 1 }
{ x + 1 }
```

Parti da 10. Ciascun risultato diventa l’argomento della chiamata successiva.

| Passo | Argomento di `aggiungi` | Risultato |
| --- | --- | --- |
| Primo | 10 | 11 |
| Secondo | 11 | 12 |
| Terzo | 12 | 13 |

Il requisito `x < 13` vale a ogni chiamata. Il 13 compare solo come
risultato finale. Se restringi il requisito a `x < 12`, il terzo passo
fallisce perché riceve proprio 12.

Scrivi `ripeti` nel corpo, con un letterale o una costante da 1 a 47.
Il valore dopo `da` avvia il calcolo. Dopo `applica` scrivi il nome della
funzione privata che riceve un intero e restituisce un intero. Il lettore
espande l’espressione in chiamate annidate. Ogni passo richiede una prova
propria. Per stabilire quante chiamate costruire, il lettore deve già
conoscere il numero di passi quando legge il sorgente.

Per una quantità di passi che dipende dall’ingresso considera la
[ricorsione](ricorsione.md). In un ciclo di chiamate scalari ogni membro
dichiara una misura intera con `diminuisce`. La misura deve restare
non negativa e scendere strettamente a ogni richiamo. Per percorrere
byte finché vale una guardia usa la [scansione](scansione.md).

## Dimensione dei calcoli

Per ogni funzione puoi usare fino a 256 nodi di calcolo. Le radici degli
argomenti delle chiamate si contano a parte, fino a 256 per funzione.
Le operazioni interne agli argomenti consumano i nodi ordinari. La profondità
massima è 48 sia durante la lettura, parentesi comprese, sia nell’albero finale.

Contano anche le forme implicite. Ogni intervallo nella firma introduce
due confronti e una congiunzione. I requisiti degli ingressi, seguiti dai
`richiede` espliciti, si uniscono con una congiunzione per ogni requisito
dopo il primo. Se mancano entrambi il lettore inserisce `0 == 0`.
Ogni etichetta intera di `esamina` richiede una copia del soggetto, un
confronto e una scelta. `ripeti` introduce una chiamata per passo.
Per i composti vale il limite prima della separazione dei campi
e poi per ciascuna espressione scalare ottenuta. Se il lettore segnala
troppi nodi, estrai un calcolo con un proprio contratto. Dare un nome
con `sia` può ancora duplicare l’espressione a ogni uso.
