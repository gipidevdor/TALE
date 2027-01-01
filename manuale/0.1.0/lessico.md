<!-- SPDX-License-Identifier: Apache-2.0 -->

# Lessico e nomi

Salva il sorgente in UTF-8. Il lettore riconosce lo stesso nome sia che tu
scriva `metà` con la lettera finale `à`, sia che scriva `meta` seguita
dall’accento grave combinante U+0300. Prima di confrontare i nomi TALE
porta entrambe le grafie alla stessa forma Unicode, chiamata NFC.
La distinzione tra maiuscole e minuscole rimane. `Metà` indica un altro nome.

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

Queste parole sono riservate nella grammatica di base.

```text riservate
pubblica  funzione  restituisce  Intero  Logico  costante
richiede  garantisce  dimostra  risultato  predicato
se  altrimenti  non  e  o  implica  sia  esamina  caso  ripeti
```

Nella [grammatica di riferimento](grammatica.md#firme-e-contratti), `Intero64`
è un nome predefinito in posizione di tipo. Per scrivere il programma con
`talec` segui la [grafia accettata dal compilatore](specifica.md#valori-e-rappresentazioni-nella-0-1-0).

La parola riservata `se` introduce una scelta. Basta aggiungere un carattere
per ottenere un nome come `se2` o `se_`. Anche `Se` è un nome valido.

Alcune parole acquistano un significato preciso per la posizione in cui
le scrivi. `struttura` e `variante` introducono dichiarazioni di tipo.
Puoi usarle come nomi di parametri in un file di sole funzioni scalari.
Il lettore delle [dichiarazioni tipate](grammatica.md) le riserva anche
nelle firme e nei campi. Per esempio, un parametro `struttura: Intero`
accettato in un calcolo scalare viene respinto se anteponi al programma
`struttura Punto { x: Intero }`. Preferisci un nome che indichi il dato.

`usa` introduce una direttiva all’inizio del file. In una ripetizione,
`applica` precede il nome della funzione che esegue il passo. In una
[firma con intervalli](tipi.md) le parole `da` e `a` delimitano gli estremi.

Quando leggi `se vero { 1 } altrimenti { 0 }`, cerca nella firma un parametro
chiamato `vero` e nel blocco un legame locale con quel nome. In assenza
di entrambi, `vero` indica il valore logico e la scelta restituisce 1.
Con `vero: Intero` il compilatore si ferma sul tipo della guardia, che ora
riceve un intero. La stessa regola vale per `falso`.

**Proposta R1.** Perché il lettore possa riconoscere `vero` e `falso`
prima di leggere le firme, la [grammatica differenziale](grammatica.md#grammatica-differenziale-di-r1)
li tratta sempre come letterali. In un file da tradurre cambia per esempio
`vero: Intero` in `segnale: Intero64` e sostituisci i riferimenti a quel
parametro. Mantieni `vero` nei punti in cui indicava il valore logico.

Nella stessa revisione `tipologia` è riservata. In
`tipologia Byte { valore: Intero da 0 a 255 }` il lettore riconosce
la parola di dichiarazione, poi il nome `Byte` e il campo `valore`.
Anche `Naturale` e `Indice` sono nomi della [libreria](libreria.md).
Si risolvono fra le dichiarazioni visibili. Nella
[nuova forma](tipologia.md) `struttura` e `variante` specificano la
rappresentazione fra le graffe di `tipologia`.

## Numeri e costanti

Scrivi le cifre decimali di seguito, senza separatori. Il compilatore accetta
come estremi `-9223372036854775808` e `9223372036854775807`. Il primo richiede
il segno meno. Se lo togli, la grandezza supera di una unità il massimo.
Per distinguere il numero matematico dalla sua rappresentazione consulta
i [tipi interi](tipi.md#intero-e-logico).

Per fissare una quantità nel file, scrivi `costante`, il nome, `: Intero`,
`=` e un numero con eventuale segno. Scrivi una dichiarazione per riga
dopo le direttive `usa` e prima dei tipi e delle funzioni. Con
`costante soglia: Intero = 3 + 3` il lettore segnala il testo oltre il
numero. Scrivi direttamente `6`.

Il compilatore sostituisce il numero anche negli estremi di una firma,
nei contratti, nelle etichette `caso` e nel conteggio di `ripeti`.
La costante è immutabile. Il lettore rifiuta `vero`, `falso` e `usa` come
nomi di costanti.
Scegli un nome diverso da quelli delle funzioni dell’unità e da quelli
delle altre costanti, dei parametri e dei legami locali dello stesso file.
Due file possono assegnare numeri diversi allo stesso nome. Per abbreviare
un calcolo dentro un blocco usa invece [un legame locale](espressioni.md).

## Posizioni e limiti del sorgente

Le righe e le colonne delle diagnosi partono da 1. Prendi il testo `metà)`.
La parentesi occupa la quinta colonna. Nel file originale i caratteri
`m`, `e` e `t` usano un byte ciascuno e `à` composta ne usa due. Contando i
byte da zero trovi la parentesi alla posizione 5. Con la grafia scomposta
la trovi alla posizione 6, sempre nella quinta colonna. Se il lettore
segnala un errore di codifica, cerca il byte nel file originale.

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
