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

Per 0 la funzione privata restituisce `falso` e la pubblica restituisce 0.
Per 1 i due valori sono `vero` e 1. Se provi `attivo(livello) + 1` il
controllo dei tipi rifiuta l’addizione tra un logico e un intero.

Una firma ordinaria specifica almeno un parametro. Per aggiungerne altri,
separa con virgole le coppie `nome: tipo`. Dopo `restituisce` indica il tipo
dell’unico valore prodotto. Seguono le [clausole del contratto](contratti.md)
e infine il corpo. L’ultima espressione del corpo fornisce il risultato.
Nel corpo ordinario puoi introdurre [nomi locali](espressioni.md) prima
dell’espressione finale.

La firma pubblica scalare accetta interi o [tipi composti](tipi.md) concreti.
Un campo può essere logico. Dopo aver separato i campi, l’ingresso dispone
di 256 parole a 64 bit complessive e il risultato di 128. Per esempio,
due interi occupano due parole. Le funzioni private possono anche restituire
direttamente un `Logico`.

## Ordinare le dichiarazioni

Apri il file con le eventuali direttive `usa`. Seguono le costanti, i tipi,
i predicati, l’eventuale [scansione](scansione.md) e le funzioni.
Scrivi una sola funzione pubblica nel file principale. Puoi collocare
le private sia prima sia dopo la pubblica.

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

Salva la prima funzione in `maggiore.tale`.

```tale
pubblica funzione maggiore(a: Intero, b: Intero) restituisce Intero
    garantisce { risultato >= a e risultato >= b }
    garantisce { risultato == a o risultato == b }
{ se a > b { a } altrimenti { b } }
```

Accanto a quel file salva `minimo_ordine.tale`.

```tale
usa maggiore

pubblica funzione minimo_ordine(pezzi: Intero) restituisce Intero
    garantisce { risultato >= 10 }
    garantisce { risultato == pezzi o risultato == 10 }
{ maggiore(pezzi, 10) }
```

Esegui `./talec minimo_ordine.tale --verifica` dalla cartella del compilatore
se i due file sono lì. In un’altra cartella passa il percorso del principale.
Il compilatore verifica prima `maggiore`, che diventa privata per questa
compilazione, e poi `minimo_ordine`. Con 9, 10 e 11 pezzi gli ordini sono
rispettivamente di 10, 10 e 11 pezzi.

Scrivi una sola direttiva per riga. Dopo `usa` serve un nome semplice.
Con `usa maggiore.tale` il punto rende la direttiva invalida. Il compilatore
aggiunge l’estensione e cerca nella cartella del principale un file ordinario
leggibile, senza seguire collegamenti simbolici. In quel file dichiara una
sola funzione pubblica omonima con la sintassi corrente. Puoi affiancarle
costanti e predicati locali. Elenca tutte le dipendenze una volta sola nel
principale. Un’altra direttiva in un file importato provoca un errore.

Sono ammessi al massimo 15 file esterni. L’intera unità ha un limite di
16 funzioni e [65 536 byte](lessico.md). L’impronta delle prove include
il principale e i file nell’ordine delle direttive, compresi commenti e
fine riga.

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

Con 10 il calcolo passa da 10 a 11, poi a 12 e infine a 13. Il requisito
di `aggiungi` riguarda gli ingressi 10, 11 e 12. Prova a scrivere `x < 12`
al posto di `x < 13`. L’ultimo passo riceve un dato fuori dominio.

Scrivi `ripeti` nel corpo, con un letterale o una costante da 1 a 47.
Il valore dopo `da` avvia il calcolo. Dopo `applica` scrivi il nome della
funzione privata che riceve un intero e restituisce un intero. Il lettore
espande l’espressione in chiamate annidate. Ogni passo richiede una prova
propria. Un parametro ricevuto all’avvio è troppo tardi per fissare il
numero di copie.

Per una quantità di passi che dipende dall’ingresso considera la
[ricorsione](ricorsione.md). In un ciclo di chiamate scalari ogni membro
dichiara una misura intera con `diminuisce`. La misura deve restare
non negativa e scendere strettamente a ogni richiamo. Per percorrere
byte finché vale una guardia usa la [scansione](scansione.md).

## Dimensione dei calcoli

Per funzione sono disponibili 256 nodi di calcolo. Si contano a parte
fino a 256 radici degli argomenti di chiamata. Il lavoro interno a ciascun
argomento consuma il bilancio ordinario. La profondità massima è 48 durante
la lettura, contando anche le parentesi, e nell’albero finale.

Contano anche le forme implicite. Ogni `richiede` dopo il primo aggiunge
una congiunzione. L’assenza di requisiti introduce `0 == 0`. Ogni `caso`
intero duplica il soggetto nel confronto e `ripeti` introduce una chiamata
per passo. Per i composti vale il limite prima della separazione dei campi
e poi per ciascuna espressione scalare ottenuta. Se il lettore segnala
troppi nodi, estrai un calcolo con un proprio contratto. Dare un nome
con `sia` può ancora duplicare l’espressione a ogni uso.
