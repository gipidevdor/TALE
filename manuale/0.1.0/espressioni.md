<!-- SPDX-License-Identifier: Apache-2.0 -->

# Espressioni e scelte

Un’espressione dà un valore. In `2 * lato + 1` con `lato` uguale a 3
il prodotto vale 6 e la somma vale 7. Le parentesi in `2 * (lato + 1)`
anticipano la somma e danno 8. Usa un dato che distingua le due letture
quando controlli una formula.

## Tipi e precedenze

Un `Intero` rappresenta un numero con segno a 64 bit. Un `Logico` vale
`vero` oppure `falso`. Per trasformare una condizione in un numero scegli
i due valori esplicitamente, per esempio `se x > 0 { 1 } altrimenti { 0 }`.
Per i campi e gli altri valori composti vedi [Tipi](tipi.md).

La prima riga della tabella lega più strettamente delle successive.

| Operatore | Operandi | Valore |
| --- | --- | --- |
| `-` davanti a un valore | Un intero | Opposto |
| `*` | Due interi | Prodotto |
| `+`, `-` | Due interi | Somma, differenza |
| `<`, `<=`, `>`, `>=`, `==`, `!=` | Due interi, anche due logici per uguaglianza e disuguaglianza | Condizione |
| `non` | Una condizione | Negazione |
| `e` | Due condizioni | Entrambe vere |
| `o` | Due condizioni | Almeno una vera |
| `implica` | Due condizioni | Premessa falsa o conseguenza vera |

A parità di precedenza si raggruppa da sinistra. Per esempio,
`10 - 3 - 2` vale 5. Fa eccezione `A implica B implica C`, che si legge
`A implica (B implica C)`. La formula `non x < 0` equivale a `non (x < 0)`.

Il confronto `0 < indice == vero` confronta due logici dopo aver calcolato
`0 < indice`. Invece `0 <= indice <= 120` passa un logico al secondo
`<=`, che richiede due interi. Scrivi `0 <= indice e indice <= 120`.
Per l’uguaglianza usa `==`. Il segno singolo `=` introduce un valore
in una dichiarazione.

## Percorsi e limiti degli interi

Il secondo operando di `e` si valuta solo se il primo è vero. Quello di
`o` si valuta solo se il primo è falso. In `A implica B` si valuta `B`
solo quando `A` è vera. Questa regola permette di proteggere un calcolo
che su alcuni dati uscirebbe dall’intervallo di [Intero](lessico.md).

```tale
pubblica funzione avanza(x: Intero) restituisce Intero
    richiede { x < 9223372036854775807 e x + 1 > 0 }
    garantisce { risultato == x + 1 }
{ x + 1 }
```

All’estremo superiore il primo confronto è falso e il secondo viene
saltato. Inverti i confronti e la verifica segnala che `x + 1` può superare
il massimo già nel requisito. Anche un’espressione come `(x + 1) - 1`
deve rispettare il limite a ogni operazione. Nelle garanzie e nei passi
di prova valgono gli interi matematici.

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

Con −2 il risultato vale −2. Con 0 e 1 conserva il dato. A 2 e 3 dà
rispettivamente 1 e 2. `sia` introduce un’abbreviazione immutabile.
Il lettore sostituisce a ogni uso del nome l’espressione fra parentesi.
Con il minimo intero si sceglie `x` e la sottrazione resta ineseguita.
Sostituendo la sola espressione del primo ramo con `precedente`, la
sottrazione scende sotto il minimo. La [prova del percorso](obblighi.md)
controlla dove compare il legame espanso.

Scrivi i legami all’inizio di un blocco, anche in un ramo o in una clausola,
uno per riga. Vai a capo prima dell’espressione finale. Ogni nome dev’essere
usato. Vale dalla riga successiva alla graffa di chiusura. Scegli un nome
distinto dai parametri, dalle costanti, dalle funzioni e dagli altri legami
visibili. Due rami separati possono usare lo stesso nome.

Se un legame contiene una chiamata, anche attraverso altri nomi, usalo
una volta sola per evitare di duplicare il calcolo. La [ricorsione](ricorsione.md)
su risultati composti consente di leggere più campi dello stesso esito.
Le espressioni espanse contano nei [limiti della funzione](funzioni.md).
