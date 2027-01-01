<!-- SPDX-License-Identifier: Apache-2.0 -->

# Liste e alberi

Per scegliere la forma dei dati chiediti se devi restituire l’intero
valore oppure consumarlo per ottenere un intero. Nel primo caso dichiara
una capienza. Nel secondo puoi far dipendere la visita dalla lunghezza
dell’ingresso. La scelta determina anche come scrivere le righe di un
[lotto](esecuzione.md).

## Una lista con posti riservati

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
e l’intero valore deve stare in 128 parole da 64 bit. La prima alternativa
è priva di dati. All’esaurimento della profondità rimane solo il suo indice
zero. Ogni ulteriore livello di questa lista richiede due parole, una per
l’indice e una per la testa. Per k livelli servono quindi 2k + 1 parole.
Con una testa intera il massimo effettivo è 63 nodi.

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

L’ultima parola è il valore da inserire. Leggi `1 42 0 0 0` e `1 7 1 42 0`.
Quando estrai la coda, le posizioni liberate tornano a zero. Quando costruisci
un nodo, la [verifica](verifica.md) deve escludere la perdita di una parola
attiva. Sostituisci il requisito con `vero` e considera `1 0 1 0 0 7`.
Entrambe le teste della coda sono zero, ma il secondo indice vale 1. Quel
posto diventerebbe l’indice terminale. La prova della capienza fallisce.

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
il lettore segnala che la misura resta invariata.

`lunghezza(dati)` conta i nodi residui. A zero si restituisce il totale.
Con n positivo il requisito lascia posto a un incremento. La nuova coppia
ha totale aumentato di uno e lunghezza n − 1. La somma rimane invariata.
Se aggiungi `diminuisce { lunghezza(dati) }`, TALE controlla anche la misura
esplicita secondo le regole della [ricorsione](ricorsione.md).

```sh
printf '42 0\n42 3 2 7 11\n' | ./talec esempi/conta.tale
printf '42 3\n' | ./talec esempi/naturale.tale
```

Nella riga l’accumulatore, quando presente, precede la lunghezza. Seguono
gli interi dalla testa alla fine. Le risposte del primo comando sono 42 e
45. La riga `42 3 2 7` manca di una testa. Nel secondo programma la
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

`nodi` conta i rami interni. Una foglia ha misura zero e contribuisce 0 o 1.
Con s e d rami nei figli, il padre ne ha 1 + s + d. Ciascun figlio è più
piccolo e deve rispettare il requisito. Sommando i due limiti superiori
si ottiene s + 1 + d + 1, proprio il limite del padre. Questa induzione
vale anche omettendo la misura strutturale esplicita.

Usa `esamina` sul parametro. Puoi invertire i casi nel corpo. Il ramo
combina i risultati dei figli diretti in un’espressione intera, anche con
confronti e `se`. Puoi leggere `nodi(ramo.primo)` e `nodi(ramo.secondo)`.
Un richiamo su `dati` viene respinto. Per verificare la forza della garanzia
prova a scambiare i due figli nella somma o a leggere due volte il primo.
Solo nel secondo caso i due esiti possono superare il limite del padre su
un albero sbilanciato.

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

Il primo comando scrive 1. Il secondo lascia due foglie in attesa e
segnala «Serve un solo albero completo». Un ramo anticipato richiede
invece due figli già disponibili. Un indice sconosciuto o un numero di
rami diverso dal dichiarato invalida la riga.

## Spazio e confini dell’ingresso

Il riduttore conserva per ciascun sottoalbero il risultato e il numero
di rami. Un terminale aggiunge una cella. Un ramo ne consuma due e ne
produce una. Per n rami interni occorrono al massimo n + 1 celle perché
un albero inclinato a destra può presentare tutte le foglie prima del
primo ramo. La riserva nativa è di 16 × (n + 1) byte. Il limite aritmetico
è 2⁵⁹ − 2 rami, soggetto anche alla memoria disponibile.

Per liste e alberi dinamici separa le parole con un singolo spazio. I
lotti accettano complessivamente 16 MiB di testo e 1 048 576 righe. Basta
una riga incompleta ad annullare tutte le risposte. Il binario autonomo
riceve una singola istanza per invocazione.
