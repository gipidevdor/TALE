<!-- SPDX-License-Identifier: Apache-2.0 -->

# Espressioni e scelte

Un’espressione dà un valore. In `2 * lato + 1` con `lato` uguale a 3
il prodotto vale 6 e la somma vale 7. Le parentesi in `2 * (lato + 1)`
anticipano la somma e danno 8. Usa un dato che distingua le due letture
quando controlli una formula.

## Tipi e precedenze

La specifica 0.1.0 distingue l’intero matematico `Intero` dal suo
[sottoinsieme con segno a 64 bit](tipi.md), `Intero64`. Un `Logico` vale
`vero` oppure `falso`. Per trasformare una condizione in un numero scegli
i due valori esplicitamente, per esempio `se x > 0 { 1 } altrimenti { 0 }`.
Per i campi e gli altri valori composti vedi [Tipi](tipi.md).

La prima riga della tabella lega più strettamente delle successive.

| Operatore | Operandi | Valore |
| --- | --- | --- |
| `-` davanti a un valore | Un intero | Opposto |
| `*` | Due interi | Prodotto |
| `+`, `-` | Due interi | Somma, differenza |
| `<`, `<=`, `>`, `>=`, `==`, `!=` | Due interi. Per `==` e `!=` anche due logici o due [valori composti](tipi.md) dello stesso tipo | Condizione |
| `non` | Una condizione | Negazione |
| `e` | Due condizioni | Entrambe vere |
| `o` | Due condizioni | Almeno una vera |
| `implica` | Due condizioni | Premessa falsa o conseguenza vera |

A parità di precedenza si raggruppa da sinistra. Per esempio,
`10 - 3 - 2` vale 5. Fa eccezione `A implica B implica C`, che si legge
`A implica (B implica C)`. La formula `non x < 0` equivale a `non (x < 0)`.

Per capire un errore di tipo, raggruppa prima le operazioni e scrivi il tipo
di ogni risultato intermedio. In `0 < indice == vero` il primo confronto
produce un `Logico`. Anche `vero` è un `Logico`, quindi puoi confrontarli
con `==`. Per chiedere se l’indice è positivo basta scrivere `0 < indice`.

Prova ora con `0 <= indice <= 120`. Il secondo `<=` riceve a sinistra la
risposta al primo confronto e a destra il numero 120. Gli servono due
interi. Scrivi `0 <= indice e indice <= 120` per fare entrambi i confronti
sull’indice e combinare le risposte. Per l’uguaglianza usa `==`. Il segno
singolo `=` introduce un valore in una dichiarazione, in un legame o in
una scrittura.

## Percorsi e limiti degli interi

Il secondo operando di `e` si valuta solo se il primo è vero. Quello di
`o` si valuta solo se il primo è falso. In `A implica B` si valuta `B`
solo quando `A` è vera. Questa regola permette di proteggere un calcolo
che su alcuni dati uscirebbe dall’intervallo di [Intero64](lessico.md).

```tale
pubblica funzione avanza(x: Intero) restituisce Intero
    richiede { x < 9223372036854775807 e x + 1 > 0 }
    garantisce { risultato == x + 1 }
{ x + 1 }
```

Segui la decisione per tre ingressi. Il comando esegue il corpo solo se
il requisito è soddisfatto.

| Valore di `x` | `x < 9223372036854775807` | `x + 1 > 0` | Esito |
| --- | --- | --- | --- |
| −1 | Vero | Falso, perché 0 non è positivo | Ingresso respinto |
| 0 | Vero | Vero | Il risultato è 1 |
| 9 223 372 036 854 775 807 | Falso | Il confronto viene saltato | Ingresso respinto |

Inverti i confronti. Sul massimo di `Intero64` ora occorre sommare 1 per
decidere se accettare il dato. La somma supera il limite e la verifica
fallisce già nel requisito. Anche in `(x + 1) - 1` nel corpo ogni operazione
su `Intero64` deve rispettare i limiti sul percorso eseguito.

Nella specifica, per garanzie, misure e passi di prova vale l’aritmetica di
`Intero`. Per $x=2^{63}-1$ la formula $x+1=2^{63}$ è vera. Per restituire
quella somma come `Intero64` occorre invece provare $x<2^{63}-1$.

## Scegliere fra due valori

La guardia di `se` deve essere logica. I due rami hanno lo stesso tipo.
Si calcola solo il ramo scelto. Dopo `altrimenti` si può scrivere
direttamente un altro `se`. Le graffe stabiliscono dove finisce la scelta.

```tale
pubblica funzione distanza(x: Intero) restituisce Intero
    richiede { x >= -100 e x <= 100 }
    garantisce { risultato >= 1 }
{
    se x >= 0 { x } altrimenti { -x } + 1
}
```

Con 3 e −3 si ottiene 4 in entrambe le direzioni. Spostando il `+ 1`
dentro l’ultimo ramo si ottiene 3 per l’ingresso 3. La garanzia fallisce
a zero. Un ramo `{ falso }` al posto di `{ -x }` produce già un errore
di tipo.

Confronta anche i due esiti a 100. Il calcolo originale restituisce 101
e quello con la somma nel solo ramo finale restituisce 100. Entrambi
rispettano il solo limite inferiore su questo ingresso. Per precisare
la distanza aggiungi `garantisce { x >= 0 implica risultato == x + 1 }`
e `garantisce { x < 0 implica risultato == 1 - x }` prima del corpo.

## Distinguere più casi

```tale
costante festivo: Intero = 7
pubblica funzione ore(giorno: Intero) restituisce Intero
    richiede { giorno >= 1 e giorno <= 7 }
    garantisce { giorno == 7 implica risultato == 0 }
    garantisce { risultato >= 0 e risultato <= 8 }
{
    esamina giorno {
        caso 6 { 4 }
        caso festivo { 0 }
        altrimenti { 8 }
    }
}
```

Con 5, 6 e 7 si ottengono rispettivamente 8, 4 e 0. Scrivi almeno un
`caso` e chiudi con `altrimenti`. Ogni etichetta è un numero intero
eventualmente negativo o una costante del file. Il valore deve essere
unico. Aggiungere `caso 7` ripeterebbe `festivo`. Anche `0` e `-0` coincidono.

Il lettore traduce ogni caso intero in una scelta con un confronto di
uguaglianza. Prova le etichette in ordine e calcola solo il ramo scelto.
Ogni confronto conta una copia del soggetto. Con più casi un soggetto
che contiene una chiamata, anche tramite un nome locale, viene respinto.
Se devi distinguere soltanto lo zero dagli altri numeri puoi usare
`esamina x { caso 0 { vero } altrimenti { falso } }` come condizione.
Tutti i rami devono restituire lo stesso tipo. Per distinguere le alternative
di una [variante](varianti.md) scrivi invece un ramo per ogni caso dichiarato.

## Dare un nome a un’espressione

```tale
pubblica funzione riduci(x: Intero) restituisce Intero
    garantisce { risultato <= x }
{
    sia precedente = x - 1
    se x <= 0 { x } altrimenti se x == 1 { 1 } altrimenti { precedente }
}
```

Con −2, 0 e 1 la funzione restituisce il dato ricevuto. Con 2 e 3 dà
rispettivamente 1 e 2. Per capire quando si esegue la sottrazione, leggi
`sia` come una definizione. Il lettore sostituisce ogni uso di `precedente`
con `(x - 1)`. In questo esempio l’unico uso si trova nell’ultimo ramo,
dove sai già che `x` è maggiore di 1.

Che cosa succede con il minimo intero? Il primo ramo restituisce `x`.
Sostituisci quel valore con `precedente` e ripeti la verifica. Ora
il primo ramo deve sottrarre 1 anche al minimo intero. La
[prova del percorso](obblighi.md) individua il rischio nel ramo in cui
usi il nome.

Scrivi i legami all’inizio di un blocco, anche in un ramo o in una clausola,
uno per riga. Vai a capo prima dell’espressione finale. Ogni nome dev’essere
usato. Vale dalla riga successiva alla graffa di chiusura. Scegli un nome
distinto dai parametri, dalle costanti, dalle funzioni e dagli altri legami
visibili. Due rami separati possono usare lo stesso nome.

Se un legame contiene una chiamata, anche attraverso altri nomi, usalo
una volta sola per evitare di duplicare il calcolo. La [ricorsione](ricorsione.md)
su risultati composti consente di leggere più campi dello stesso esito.
Le espressioni espanse contano nei [limiti della funzione](funzioni.md).
