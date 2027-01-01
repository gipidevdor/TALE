<!-- SPDX-License-Identifier: Apache-2.0 -->

# Lessico e nomi

TALE legge un sorgente in UTF-8. Prima di riconoscere i nomi normalizza
il testo in forma Unicode NFC. Puoi quindi scrivere `metà` con una lettera
accentata o con una `a` seguita dall’accento grave combinante. Le due
grafie indicano lo stesso nome. `Metà` con la maiuscola indica un altro nome.

## Separare le parole

Uno spazio o un ritorno a capo separa due parole. Un commento inizia con
`//` e termina a fine riga. Anche una riga di solo commento è ammessa.
Le graffe delimitano i blocchi. Il rientro aiuta a leggere i rami.

```tale
costante soglia: Intero = 6 // Primo indice della seconda fascia
pubblica funzione fascia(indice_2: Intero) restituisce Intero
    garantisce { risultato == 1 o risultato == 2 }
{
    se indice_2 < soglia { 1 } altrimenti { 2 }
}
```

Con 5 si ottiene 1, con 6 si ottiene 2. `indice_2<soglia` ha lo stesso
significato. Tieni uniti i due caratteri di `<=`, `>=`, `==` e `!=`.
Una barra isolata genera un errore lessicale. Nelle dichiarazioni
`usa`, `costante` e nei legami `sia` il fine riga chiude la frase.

## Identificatori

Comincia con una lettera. Prosegui con lettere, cifre o trattini bassi.
Per esempio, `età`, `lato2` e `costo_netto` sono nomi ammessi.
`_lato` e `2lati` violano la regola iniziale. `costo-netto` si legge
come una sottrazione fra due nomi.

Queste parole sono riservate nella grammatica corrente.

```text riservate
pubblica  funzione  restituisce  Intero  Logico  costante
richiede  garantisce  dimostra  risultato  predicato
se  altrimenti  non  e  o  implica  sia  esamina  caso  ripeti
```

Il lettore considera la parola intera. Puoi chiamare un dato `se_2` o
`Se`. Altre parole hanno una funzione precisa solo in certe posizioni.
Per esempio, `struttura` e `variante` aprono dichiarazioni di tipo, ma
puoi usare le stesse parole come nomi di parametri. `usa` apre una direttiva
in testa al file e `applica` introduce il nome del passo in una ripetizione.
`vero` e `falso` indicano
valori logici se nessun parametro o legame visibile porta quel nome.
Se dichiari `vero: Intero`, la guardia `se vero` riceve un intero e il
controllo dei tipi la rifiuta.

## Numeri e costanti

Scrivi le cifre decimali di seguito, senza separatori. Un `Intero` occupa
64 bit con segno e va da `-9223372036854775808` a `9223372036854775807`
inclusi. Il minimo è un letterale valido. Cambiarne il segno durante
il calcolo richiederebbe un intero maggiore del massimo.

Per fissare una quantità nel file, scrivi `costante`, il nome, `: Intero`,
`=` e un numero con eventuale segno. Scrivi una dichiarazione per riga
dopo le direttive `usa` e prima dei tipi e delle funzioni. Con
`costante soglia: Intero = 3 + 3` il lettore segnala il testo oltre il
numero. Scrivi direttamente `6`.

Il compilatore sostituisce il numero anche nei contratti, nelle etichette
`caso` e nel conteggio di `ripeti`. La costante è immutabile. Distingui
il nome dalle funzioni dell’unità e dalle altre costanti, dai parametri
e dai legami locali dello stesso file. Due file possono assegnare numeri
diversi allo stesso nome. Per abbreviare un calcolo dentro un blocco
usa invece [un legame locale](espressioni.md).

## Posizioni e limiti del sorgente

Le righe e le colonne delle diagnosi iniziano da 1. Per un errore
di codifica controlla il byte indicato nel file originale. Un carattere
come `à` occupa due byte in UTF-8 nella forma composta e una colonna
nel testo normalizzato.

I file di una stessa [unità di compilazione](funzioni.md) possono occupare
insieme fino a 65 536 byte, compresi commenti e ritorni a capo. Per
controllare un sorgente singolo usa `wc -c fascia.tale`. Se usi altre
funzioni su disco, includi nel conteggio anche i loro file.

## Leggere un programma storico

La prima parola seleziona la grammatica del file. La forma che comincia
con `La funzione` resta leggibile da sola. Per aggiornarla, converti
l’intero file in una volta sola. Per esempio, a `La funzione quadrato
riceve un intero lato.` corrisponde la firma `pubblica funzione
quadrato(lato: Intero) restituisce Intero`. Controlla le maiuscole,
trasforma le frasi del contratto in [clausole](contratti.md), racchiudi
il calcolo tra graffe e apri i commenti con `//`.
