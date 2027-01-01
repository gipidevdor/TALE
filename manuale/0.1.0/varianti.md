<!-- SPDX-License-Identifier: Apache-2.0 -->

# Varianti ed esame dei casi

Una risposta può contenere una misura, segnalare un guasto con un codice
oppure indicare che il sensore è spento. Con una variante scegli un solo
caso e porti con te esattamente i dati che servono per quel caso.

## Dichiarare le alternative

Una dichiarazione inizia con `variante`, il nome e gli eventuali
[parametri di tipo](tipi.md). Fra graffe elenca i casi separati da virgole.
Ogni caso può portare un dato. Per portarne diversi raccoglili in una
struttura. Per costruire un valore indica il tipo concreto, il punto e
il nome del caso. Aggiungi le parentesi soltanto se passi il dato.

```tale
variante Risposta[T] { Misura(T), Guasto(Intero), Spento }

pubblica funzione leggi(dato: Risposta[Intero]) restituisce Intero
    richiede { esamina dato {
        caso Misura(n) { 0 <= n e n <= 100 }
        caso Guasto(codice) { 1 <= codice e codice <= 9 }
        caso Spento { vero }
    } }
    garantisce { risultato >= -9 e risultato <= 100 }
    garantisce { risultato == 0 implica dato == Risposta[Intero].Misura(0) }
{
    esamina dato {
        caso Misura(n) { n }
        caso Guasto(codice) { -codice }
        caso Spento { 100 }
    }
}
```

Qui `Risposta[Intero].Misura(0)` è una lettura valida.
`Risposta[Intero].Guasto(3)` richiede un codice e produce −3.
`Risposta[Intero].Spento` si costruisce senza parentesi. La funzione
assegna 100 sia al sensore spento sia alla misura massima. Per mantenere
distinti anche questi esiti, restituisci la variante stessa oppure riserva
un valore esterno agli intervalli dei due casi con dato.

## Esaminare un valore nel corpo e nel contratto

`esamina` sceglie il ramo corrispondente al caso attivo. Il legame
`codice` è visibile soltanto dentro quel ramo. Ogni caso compare una
volta, tutti i rami hanno lo stesso tipo e solo quello scelto viene
valutato. La copertura è obbligatoria anche per i casi che il requisito
esclude. Per esaminare una variante restituita usa `esamina risultato`
dentro `garantisce` e scrivi una proprietà logica per ogni alternativa.

Salva l’esempio in `leggi.tale`. Modifica il ramo finale del calcolo in
`caso Spento { 0 }`. L’intervallo della prima garanzia resta valido.
La seconda garanzia respinge proprio il sensore spento. Eliminando invece
l’intero ramo il compilatore segnala che manca il caso `Spento` prima
di verificare le garanzie.

## Leggere una riga di dati

Conta i casi da zero nell’ordine della dichiarazione. Dopo l’indice
riserva posto ai dati di **tutti** i casi, ciascuno secondo il proprio
tipo. Metti zero in ogni parola inattiva. Anche quando il caso scelto è
senza dato, la riga deve avere la larghezza dell’intera variante. Per
`Spento` scrivi `2 0 0`. La riga `2` da sola è incompleta.

| Riga per `leggi` | Caso | Risposta |
| --- | --- | ---: |
| `0 0 0` | Misura zero | 0 |
| `0 8 0` | Misura otto | 8 |
| `1 0 3` | Guasto con codice tre | −3 |
| `2 0 0` | Spento | 100 |

```sh
printf '0 0 0\n0 8 0\n1 0 3\n2 0 0\n' | ./talec leggi.tale
```

Parti dalla riga valida `1 0 3`. L’indice 1 seleziona `Guasto`, la seconda
parola riserva il posto della misura e la terza contiene il codice 3.
Il ramo scelto restituisce −3. Cambia ora una parola per volta.

- Con `1 8 3` la posizione della misura contiene 8, benché il caso attivo
  sia `Guasto`. Il lettore respinge la rappresentazione prima di applicare
  il contratto.

- Con `1 0 0` ogni parola è al suo posto. Il requisito di `Guasto` ammette
  però solo codici da 1 a 9, quindi esclude lo zero.

Per vedere che cosa decide il solo indice, confronta `1 3 0` e `0 3 0`.
Il primo ingresso mette 3 nel posto inattivo della misura. Nel secondo,
la stessa coppia di parole rappresenta una misura valida di valore 3.

## Distinguere costanti intere

Su un `Intero`, `esamina` confronta il soggetto con numeri precisi
nell’ordine scritto. Serve almeno un caso e un ultimo ramo `altrimenti`.
I valori devono essere distinti, quindi 0 e −0 contano come lo stesso caso.
I rami devono avere lo stesso tipo. In un calcolo scalare puoi produrre un
intero o un logico. In un modulo con tipi composti puoi anche costruire lo
stesso tipo di struttura o variante in tutti i rami.

```tale
pubblica funzione direzione(codice: Intero) restituisce Intero
    garantisce { risultato == 0 implica codice != -1 e codice != 1 }
{
    esamina codice {
        caso -1 { -1 }
        caso 1 { 1 }
        altrimenti { 0 }
    }
}
```

Per 2 il risultato è 0, anche se il numero è positivo. Conta la coincidenza
esatta con 1. Ogni confronto usa una copia del soggetto. Con più casi evita
chiamate nel soggetto, anche se nascoste dietro un legame locale.

## Fissare una capienza

Usa `fino a` quando vuoi copiare una lista come un solo valore e conoscere
in anticipo quante parole occorrono. La prima alternativa chiude la lista
e deve essere senza dato.

```tale
variante Lista[T] fino a 2 { Fine, Nodo(Passo[T]) }
struttura Passo[T] { testa: T, coda: Lista[T] }

pubblica funzione inserisci(coda: Lista[Intero], valore: Intero) restituisce Lista[Intero]
    richiede { esamina coda {
        caso Fine { vero }
        caso Nodo(passo) { passo.coda == Lista[Intero].Fine }
    } }
    garantisce { esamina risultato {
        caso Fine { falso }
        caso Nodo(passo) { passo.testa == valore e passo.coda == coda }
    } }
{
    Lista[Intero].Nodo(Passo[Intero] { testa: valore, coda: coda })
}
```

Una lista di due interi occupa cinque parole. Ogni nodo ha un indice e
una testa. L’ultima parola deve indicare `Fine`. La riga `1 42 0 0 0 7`
passa una lista di un elemento seguita dalla nuova testa. Ottieni
`1 7 1 42 0`. La coda estratta riacquista la capienza dichiarata con zeri
nelle posizioni liberate. Per aggiungere un nodo occorre provare che
l’indice destinato a diventare terminale e le parole scartate siano zero.
Togli il requisito e prova a inserire nella lista `1 0 1 0 0`. I due indici
1 attestano che è piena anche se entrambe le teste valgono zero.

La capienza dichiarata va da 1 a 127 e il tipo deve rientrare nelle
128 parole. Con teste intere usa la formula `2 * capienza + 1`.
Una capienza di 63 occupa 127 parole, una di 64 ne richiede 129.

## Consumare una lista di lunghezza variabile

Omettere la capienza abilita forme precise di ricorsione strutturale.
Per una lista dichiara la variante terminale e ricorsiva, la struttura
del passo e una sola funzione pubblica. Il primo parametro è la lista,
il secondo è un eventuale accumulatore intero. Il risultato è intero.

```tale
variante Lista[T] { Fine, Nodo(Passo[T]) }
struttura Passo[T] { testa: T, coda: Lista[T] }

pubblica funzione conta(dati: Lista[Intero], totale: Intero) restituisce Intero
    richiede { totale <= 9223372036854775807 - lunghezza(dati) }
    garantisce { risultato == totale + lunghezza(dati) }
{
    esamina dati {
        caso Fine { totale }
        caso Nodo(passo) { conta(passo.coda, totale + 1) }
    }
}
```

Nella riga `42 3 2 7 11`, 42 è il totale iniziale, 3 è il numero di nodi
e 2, 7, 11 sono le teste. A ogni visita il totale cresce di uno. La lista
perde la testa e il totale passa da 42 a 43, poi a 44 e infine a 45.
Cambia le tre teste in zeri. Il conteggio resta 45 perché `conta` usa
soltanto la lunghezza.

Una funzione che somma i dati può invece usare la testa per calcolare
il nuovo accumulatore. In entrambi i programmi la chiamata finale deve
ricevere proprio la coda. Se sostituisci `passo.coda` con `dati` la lunghezza
resta invariata e la prova di discesa fallisce.

Con `variante Naturale { Zero, Successore(Naturale) }` ciascun successore
contiene direttamente il predecessore. Per comunicare il valore 3 bastano
tre passi a partire da zero. Sulla riga scrivi solo l’eventuale accumulatore
e la lunghezza 3.

## Scegliere la rappresentazione ricorsiva

Per una lista a capienza fissa la riga ha sempre la stessa larghezza.
Per `conta` usa un singolo spazio fra interi. La lunghezza è un intero
non negativo a 64 bit. Una riga con lunghezza 3 e due sole teste è incompleta.

Per due discendenti usa una variante con un caso terminale e una struttura
che contenga i due figli. L’ordine dei campi distingue il primo dal secondo.
La misura `nodi(dati)` conta i rami interni. Rispetto alla lista cambia
anche l’ordine dei dati da fornire. Ogni sottoalbero precede il genitore.

Il capitolo [Liste e alberi](alberi.md) mostra come leggere la codifica
del singolo ramo, combinare i risultati dei figli e scegliere la misura
di terminazione.
