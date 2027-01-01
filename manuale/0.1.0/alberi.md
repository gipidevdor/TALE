<!-- SPDX-License-Identifier: Apache-2.0 -->

# Liste e alberi

Per scegliere la forma dei dati chiediti se devi restituire l’intero
valore oppure consumarlo per ottenere un intero. Nel primo caso dichiara
una capienza. Nel secondo puoi far dipendere la visita dalla lunghezza
dell’ingresso. La scelta determina anche come scrivere le righe di un
[lotto](esecuzione.md).

## Una lista con posti riservati

Segui lo spostamento delle parole quando `anteponi` aggiunge una testa alla
[variante con capienza](varianti.md#fissare-una-capienza).

```tale
variante Lista[T] fino a 2 { Fine, Nodo(Passo[T]) }
struttura Passo[T] { testa: T, coda: Lista[T] }

pubblica funzione anteponi(coda: Lista[Intero], valore: Intero) restituisce Lista[Intero]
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

`fino a 2` consente zero, uno o due nodi. La capienza ammessa va da 1 a 127
e l’intero valore deve stare in 128 parole da 64 bit. Alla profondità zero
resta soltanto l’indice di `Fine`, che vale zero. Ogni ulteriore livello
di questa lista richiede due parole, una per l’indice e una per la testa.
Per k livelli servono quindi 2k + 1 parole.
Con una testa intera il massimo effettivo è 63 nodi. Infatti
$2\cdot63+1=127$ mentre $2\cdot64+1=129$. Il primo vincolo riguarda
la profondità che puoi dichiarare per la variante, il secondo riguarda
il numero di parole richiesto dal tipo dopo aver scelto `T`.

| Valore | Parole di `Lista[Intero] fino a 2` |
| --- | --- |
| Lista vuota | `0 0 0 0 0` |
| Un elemento di valore zero | `1 0 0 0 0` |
| Due elementi, 7 e 42 | `1 7 1 42 0` |

L’indice distingue la presenza di uno zero dalla fine. Un caso inattivo ha
tutte le parole a zero. La riga `0 0 0 42 0` viene respinta prima del corpo.

```sh
printf '0 0 0 0 0 42\n1 42 0 0 0 7\n' | ./talec esempi/anteponi.tale
```

Il comando stampa `1 42 0 0 0` e `1 7 1 42 0`. Dal primo risultato al secondo,
il nuovo nodo occupa le prime due parole. Le altre tre contengono la parte
attiva della lista precedente. Quando estrai la coda, il compilatore completa
con zeri le due posizioni liberate. Per aggiungere un nodo, la [verifica](verifica.md)
deve provare che le parole da scartare siano tutte nulle. Confronta la
[lista piena](varianti.md#fissare-una-capienza) con `1 42 0 0 0`. Quale delle
ultime due parole andrebbe persa?

La capienza di una variante ramificata limita ogni percorso. Per esempio
`variante Forma fino a 2 { Vuota, Coppia(Figli) }` con
`struttura Figli { primo: Forma, secondo: Forma }` richiede una parola alla
profondità zero, tre a profondità uno e sette a profondità due. Entrambi
i figli occupano spazio anche nel caso vuoto. Una struttura ciclica priva di
un caso di arresto impedisce il calcolo della dimensione.

## Una lista da leggere una volta

Per contare gli elementi di un flusso basta sapere quanti ne restano.
Il modulo seguente contiene i due tipi e una sola funzione pubblica.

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

Il primo parametro è la lista, il secondo è un accumulatore facoltativo di
tipo `Intero`. La funzione restituisce un `Intero`. La testa è disponibile
nel passo per aggiornare l’accumulatore. Il caso ricorsivo deve terminare
con il passaggio della coda diretta. Sostituendo `passo.coda` con `dati`
il compilatore rifiuta la visita perché la misura resta invariata.

`lunghezza(dati)` conta i nodi residui. A zero si restituisce il totale.
Con n positivo il requisito lascia posto a un incremento. La nuova coppia
ha totale aumentato di uno e lunghezza n − 1. La somma rimane invariata. In particolare, per $M=2^{63}-1$ e $n=1$
basta un accumulatore iniziale $M-1$. Su $M$ fallisce il requisito
prima dell’incremento. Con l’accumulatore minimo $-2^{63}$ il primo
incremento vale $-2^{63}+1$ e rimane rappresentabile.
Se aggiungi `diminuisce { lunghezza(dati) }`, TALE controlla anche la misura
esplicita secondo le regole della [ricorsione](ricorsione.md).

```sh
printf '42 0\n42 3 2 7 11\n' | ./talec esempi/conta.tale
printf '42 3\n' | ./talec esempi/naturale.tale
```

Nella riga l’accumulatore, quando presente, precede la lunghezza. Seguono
gli interi dalla testa alla fine. Le risposte del primo comando sono 42 e
45. Alla riga `42 3 2 7` manca una testa. Nel secondo programma la
dichiarazione `variante Naturale { Zero, Successore(Naturale) }` descrive
solo il predecessore. La lunghezza 3 codifica tutti i successori e basta
a ottenere 45. La lunghezza deve appartenere a 0…2⁶³ − 1. La visita in
coda riusa lo spazio del passo indipendentemente dal numero di nodi.

## Combinare due figli

Per un albero senza capienza dichiara la variante terminale e ricorsiva,
la struttura dei figli e una sola funzione pubblica da albero a `Intero`.
Il caso terminale ammette un intero facoltativo. Il ramo contiene due
figli nell’ordine dei campi e può contenere un intero aggiuntivo.

```tale
variante Albero[T] { Foglia(T), Bivio(Figli[T]) }
struttura Figli[T] { primo: Albero[T], secondo: Albero[T] }

pubblica funzione positivi(dati: Albero[Intero]) restituisce Intero
    diminuisce { nodi(dati) }
    garantisce { risultato >= 0 e risultato <= nodi(dati) + 1 }
{
    esamina dati {
        caso Foglia(valore) { se valore > 0 { 1 } altrimenti { 0 } }
        caso Bivio(ramo) { positivi(ramo.primo) + positivi(ramo.secondo) }
    }
}
```

Perché il limite superiore contiene `+ 1`? Disegna prima una foglia.
`nodi` conta solo i rami interni, quindi qui vale zero. La foglia può
comunque contenere un intero positivo e contribuire 1 al risultato.

Aggiungi un ramo che unisce due sottoalberi. Se il primo contiene `s` rami
e il secondo `d`, il padre ne contiene `1 + s + d`. Entrambi i figli hanno
misura strettamente minore del padre e devono soddisfare i requisiti.
Puoi quindi usare le rispettive garanzie. Il primo contribuisce al più
`s + 1`, il secondo al più `d + 1`. La somma arriva a `s + d + 2`, cioè
al numero di rami del padre più uno. I due contributi sono inoltre non
negativi. Per completare l’induzione devi giustificare la somma nel
corpo. Il [limite d’ingresso](#spazio-e-confini-dell-ingresso) impone
$n=1+s+d\le 2^{59}-2$. Quindi $s+d+2=n+1\le 2^{59}-1$.
La somma è rappresentabile anche con tutte le foglie positive.
La formula `nodi(dati) + 1` nella garanzia usa gli interi matematici.
Hai così giustificato entrambi i limiti e il calcolo. La stessa prova
vale se ometti la misura strutturale esplicita.

Usa `esamina` sul parametro. Puoi invertire i casi nel corpo. Il ramo
combina i risultati dei figli diretti in un’espressione intera, anche con
confronti e `se`. Puoi leggere `nodi(ramo.primo)` e `nodi(ramo.secondo)`.
Un richiamo su `dati` viene respinto. Per verificare la forza della garanzia
prova a scambiare i due figli nella somma o a leggere due volte il primo.
Per vedere la differenza, disegna un primo figlio con due foglie positive
e un secondo figlio formato da una sola foglia negativa. Il padre ha due
rami interni, quindi il limite è 3. Scambiando gli addendi ottieni ancora
`0 + 2`. Se conti due volte il primo figlio ottieni `2 + 2`, che supera 3.

Puoi riprodurre questo albero con la riga `2 0 42 0 11 1 0 -7 1`.
Le due foglie del primo figlio contengono 42 e 11. Il primo indice 1
le riunisce. La foglia −7 è il secondo figlio. L’ultimo 1 chiude la radice.
La funzione originale restituisce 2.

## Leggere l’albero in ordine postfisso

Scrivi il numero di rami interni. Per ogni ramo scrivi prima il primo
sottoalbero, poi il secondo e infine il ramo. L’indice 0 rappresenta il
terminale e 1 il ramo. A ogni indice segue l’eventuale intero del caso.

| Programma | Riga | Lettura | Risposta |
| --- | --- | --- | ---: |
| `positivi` | `0 0 -7` | Una foglia negativa | 0 |
| `positivi` | `1 0 42 0 -7 1` | Due foglie, 42 e −7, unite da un ramo | 1 |
| `cardinalità` | `0 0` | Vuoto senza dato | 0 |
| `cardinalità` | `2 0 0 1 7 0 1 9` | Primo ramo con valore 7, altro figlio vuoto, radice 9 | 2 |

```sh
printf '1 0 42 0 -7 1\n' | ./talec esempi/positivi.tale
printf '1 0 42 0 -7\n' | ./talec esempi/positivi.tale
```

Segui la prima riga del comando. L’1 iniziale annuncia un ramo interno.
Con `0 42` completi una foglia e metti da parte il risultato 1. Con `0 -7`
completi un’altra foglia e metti da parte 0. L’ultimo 1 unisce i due
risultati. Resta un solo albero con risposta 1.

Al secondo comando manca l’ultimo 1. Restano due foglie in attesa e
compare «Serve un solo albero completo». Se invece anticipi il ramo
prima della seconda foglia, manca un figlio da combinare. Anche un indice
sconosciuto o un numero di rami diverso da quello dichiarato invalida la riga.

## Spazio e confini dell’ingresso

Dopo aver letto $f$ foglie e $r$ rami, il lettore deve avere
$k=f-r$ celle vive. All’inizio i tre contatori valgono zero.
La foglia aumenta $f$ e $k$ di uno. La combinazione di due figli
aumenta $r$ di uno e riduce $k$ di uno. Il controllo richiede due celle
prima di combinare e spazio per una cella prima di accettare una foglia.
Al termine di una riga valida $k=1$ e $r=n$, da cui $f=n+1$.

Il riduttore conserva per ciascun sottoalbero il risultato e il numero
di rami. Un terminale aggiunge una cella. Un ramo ne consuma due e ne
produce una. Per n rami interni occorrono al massimo n + 1 celle perché
un albero inclinato a destra può presentare tutte le foglie prima del
primo ramo. La riserva nativa è di 16 × (n + 1) byte. Il limite aritmetico
è $2^{59}-2$ rami. Infatti il prodotto $16(n+1)$ deve essere al più
$2^{63}-1$. Al primo valore escluso $n=2^{59}-1$ servirebbero
$2^{63}$ byte. Già prima contano la memoria disponibile e, per l’ingresso
in lotto, la dimensione della riga. L’albero a destra raggiunge il massimo
di celle vive. Un albero altrettanto profondo che cresce a sinistra può
invece combinare le foglie a coppie appena lette e richiedere soltanto
due celle vive, a parità di riserva iniziale. Per tre rami confronta gli
ordini `0 0 0 0 1 1 1` e `0 0 1 0 1 0 1` in un albero senza dati associati
ai due casi. Nel primo il picco è 4, nel secondo è 2.

Per $n=0$ la riserva è di 16 byte e basta una foglia. Se dichiari un
ramo, la riga `1 0 42 0 11` per `positivi` riempie la riserva di 32 byte
senza completare la radice. Il lettore deve respingerla pur avendo rispettato
la capienza. Aggiungendo il marcatore finale 1 completi l’albero con esito 2.

Per liste e alberi dinamici separa le parole con un singolo spazio. I
lotti accettano complessivamente 16 MiB di testo e 1 048 576 righe. Basta
una riga incompleta ad annullare tutte le risposte. Il binario autonomo
riceve una singola istanza per invocazione.
