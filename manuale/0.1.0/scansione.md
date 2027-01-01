<!-- SPDX-License-Identifier: Apache-2.0 -->

# Sequenze, scansioni e nastri

Per trasformare ogni dato senza consultare i vicini usa una sequenza. Per leggere byte in ordine conservando un risultato parziale usa una scansione. Per decidere quale cella visitare dopo una scrittura usa un nastro. Queste tre forme hanno interfacce di ingresso diverse.

## Applicare una funzione a ogni riga

```tale
pubblica funzione copia(dati: Sequenza di Intero) restituisce Sequenza di Intero
{ per ogni (dato) in (dati) calcola identità(dato) }

funzione identità(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
```

Salva in `copia.tale`. Con `printf '2\n5\n8\n' | ./talec copia.tale` ricevi gli stessi tre valori nello stesso ordine. Il contratto della funzione privata si applica separatamente a ciascuna posizione. I parametri vengono sostituiti insieme con i nomi degli ingressi pubblici.

Puoi passare una o due sequenze di interi. Per due sequenze scrivi due colonne per riga. I nomi locali dopo `ogni` sono distinti, quelli dopo `in` ripetono gli ingressi della firma, gli argomenti dopo `calcola` ripetono i nomi locali nello stesso ordine. L’operazione privata riceve un intero per colonna e restituisce un intero. Metti le clausole sulla funzione privata.

```sh
printf '12 7\n-2 0\n500 -500\n' | ./talec esempi/sequenza.tale
```

La funzione calcola `2 * segnale - fondo + 3` e porta a zero i risultati negativi. Leggi 20, 0 e 1503. Cambia 500 in 501: l’ultima riga viola il requisito e l’intero lotto resta senza uscita. Per ripetere una trasformazione sullo stesso elemento usa [ripeti](funzioni.md).

## Sommare i byte

Per i caratteri ASCII di `12` la somma è 49 + 50 = 99. Una scansione tiene il totale dei byte già consumati. Salva il modulo in `somma.tale`. La funzione pubblica mantiene disponibile anche il canale scalare.

```tale
scansione {
    direzione { 1 }
    inizio { 0 }
    iniziale { 0 }
    conserva { indice >= 0 e indice <= lunghezza e prefisso >= 0 e prefisso <= indice * 255 }
    diminuisce { lunghezza - indice }
    mentre { indice < lunghezza }
    passo { prefisso + byte }
    dimostra { successivo == prefisso + byte }
    valore { prefisso }
    stato { 0 }
    garantisce { risultato >= 0 e risultato <= lunghezza * 255 e stato == 0 }
}

pubblica funzione somma(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
```

Scrivi una sola `scansione` nel modulo principale prima delle funzioni. L’ingresso pubblico ha due interi e restituisce un intero. Su Apple Silicon usa `./talec somma.tale --scansione --piano` per ispezionare il piano e `./talec somma.tale --scansione -o build/somma` per produrre il canale dopo aver creato `build`.

## I nomi del ciclo

1. `primo` è il byte iniziale, `lunghezza` il numero di byte. Si valutano nell’ordine `direzione`, `inizio` e `iniziale`. Gli ultimi due valori inizializzano `indice` e `prefisso`. La direzione rimane costante.
2. Quando `mentre` è vera, la lettura di `byte` deve essere valida. Il valore è compreso fra 0 e 255. Il blocco opzionale `accetta` può arrestare il ciclo prima di consumarlo. In quel profilo `base` è il punto di partenza e `primo` indica il byte in quella posizione.
3. `passo` calcola il nuovo prefisso. I blocchi `dimostra` vedono il suo valore in `successivo`. L’indice avanza di uno.
4. All’uscita, `valore` e `stato` producono i due interi indicati nella garanzia da `risultato` e `stato`. Con `accetta`, il logico `fermato` distingue il rifiuto di un byte dalla fine ordinaria.

`conserva` deve valere all’inizio e dopo ciascun passo. La misura matematica `diminuisce` rimane non negativa e cala a ogni passo. Le formule di prova usano interi matematici. I dati eseguiti devono rientrare nei 64 bit. Sostituire `<` con `<=` nella guardia consente di leggere alla posizione di fine esclusiva e fa fallire la verifica. Ciascun campo ammette 256 nodi. Guardia e accettazione ne condividono il conteggio, come passo e dimostrazioni.

## Nomi e coordinate

Con `accetta` puoi anteporre a `direzione` il dizionario `parole` e poi le `coordinate`. Il dizionario ammette da 1 a 63 grafie distinte di lettere ASCII e fino a 254 prefissi distinti non vuoti. I codici partono da 1 in ordine di dichiarazione. Lo stato 3 richiede che la lettura cominci da `base`.

I due calcoli `riga` e `colonna` vedono il proprio contatore e il byte. Partono da 1 e si applicano anche ai separatori. Il profilo del lettore incrementa la riga a LF e conta in colonna gli scalari Unicode del testo NFC. Dopo `à` e LF il prossimo carattere è in riga 2, colonna 1.

## Il canale della scansione

Gli interi iniziano dal byte meno significativo. Invia la lunghezza su quattro byte, poi da 1 a 65 536 byte di dati. Leggi due interi a 64 bit, valore e stato. Con `accetta` segue l’indice finale assoluto a 64 bit. La lunghezza zero introduce due interi a 64 bit per la funzione scalare, il primo positivo. Stato e indice scalari valgono zero. Chiudi l’ingresso fra richieste per terminare.

| Prefisso del profilo esteso | Operazione |
| --- | --- |
| 65 536 + lunghezza | Conserva il testo allegato senza risposta. |
| 131 073 + base | Leggi dalla posizione indicata nella vista conservata. |
| 196 608 + lunghezza | Consegna un documento e ricevi gli intervalli del lettore. |
| 262 144 + lunghezza | Richiedi anche le coordinate se dichiarate. |

Le ultime due risposte iniziano con la lunghezza in byte del corpo. Il formato compatto degli intervalli appartiene al lettore di avvio. Per consultare una vista richiedi una base fra zero incluso e la lunghezza esclusa. Una nuova richiesta ordinaria sostituisce la vista.

## Risposta con coordinate

Con il campo `coordinate` il lettore [dei sorgenti](lettore.md)
invia `262144 + lunghezza` insieme alla vista UTF-8. Il conteggio iniziale
di quattro byte include l’intero corpo della risposta. Dopo ogni record
del [profilo a intervalli](scansione.md#risposta-per-intervalli) seguono due campi senza
segno di sedici bit, nell’ordine `riga - 1` e `colonna - 1`. I record decimali
con segno adiacente, anche in caso di superamento, hanno una seconda coppia
per la prima cifra. La risposta termina sempre con `riga`, `colonna` della
fine esclusiva a partire da uno, su 32 bit ciascuna. Per esempio 65 536 LF
danno solo la coda (65 537, 1). Resta disponibile il profilo privo di posizioni.

Una colonna misura uno scalare nella forma NFC del testo. La tabulazione
e CR valgono uno ciascuno, LF apre la riga successiva alla colonna 1.
Le due grafie `città` e `citta` seguita da U+0300 occupano sei e sette byte.
In entrambe il segno successivo è alla colonna 6. Il [conteggio delle posizioni](obblighi.md#come-si-contano-righe-e-colonne)
comprende anche l’ultima riga vuota.

## Risposta per intervalli

La richiesta `196608 + lunghezza` introduce il documento e conserva la vista.
Il nucleo antepone al corpo la sua lunghezza in byte su 32 bit senza segno.
Un documento di soli spazi dà zero. Tutti i campi partono dal byte meno
significativo.

| Esito della scansione di avvio | Contenuto della risposta |
| --- | --- |
| Parola completa, stato 3, `base < 65472` | `65535 - codice`, `base` |
| Parola completa, stato 3, `base >= 65472` | `65535`, `1 + 64 × (65535 - base) + codice` |
| Altro nome, stato 3 | Due interi senza segno su 16 bit, `base` e `indice - 1` |
| Costante, stato 0 | Marcatore `65535, 0` su due campi di 16 bit, intervallo come sopra e valore con segno su 64 bit |
| Superamento, stato 1 con `parole` | Marcatore `65535, 1` e intervallo senza valore |
| Segno, stato 4 con `parole` | Marcatore `65535, risultato` e intervallo del segno |
| Nessun byte consumato o altro stato | Nessun intervallo |

La fine inclusa permette di indicare anche il nome di un solo byte in
posizione 65 535. Il lettore aggiunge uno al secondo campo per recuperare la
fine esclusiva 65 536. Il marcatore decimale avrebbe la fine inclusa prima
della base, impossibile per un intervallo valido.

Con `parole`, un segno di un byte ha valore `8192 + primo`. Un confronto
di due byte ha valore `8448 + primo`. I codici da 8 192 a 8 703 sono separati
da quelli delle parole nella coda, che arrivano a 4 096. Il profilo di
avvio salta i byte da 9 a 13 e da 28 a 32
e la classe 193 delle spaziature Unicode. Il salto di riga è LF. La scansione
unisce solo `==`, `!=`, `<=` e `>=`.
Per esempio `x>=7` confronta due interi e dà un valore logico. In `x> =7`
i segni restano distinti e manca l’espressione a destra di `>`.
Una barra isolata arriva alla diagnosi. Due barre aprono un commento
che finisce prima di LF o alla fine della vista. Gli spazi e i commenti
lasciano vuota la risposta. Un numero con segno adiacente occupa un solo
record. Il lettore espone alla grammatica anche il segno, così `a-2` conserva
la sottrazione e il limite inferiore resta rappresentabile.

Per una parola il primo campo supera il secondo. La lunghezza si ricava
dal dizionario. Nelle ultime 64 posizioni, tolto uno dal secondo campo,
il quoziente per 64 è la distanza dall’ultimo byte e il resto è il codice.
Per esempio `se` seguito da uno spazio dà il codice di `se`. Se lo spazio è
sostituito da `2`, il nucleo emette l’intervallo di `se2` come nome libero.

Dopo una lettura il ciclo riparte dalla fine. Se il primo byte è respinto
avanza di uno. La [prova del blocco](obblighi.md#quanto-spazio-può-occupare-la-risposta)
limita i byte emessi e mantiene gli intervalli disgiunti. La vista resta
disponibile per una richiesta puntuale. Ad esempio, in `a2_b` la posizione 1
è una cifra interna. Il nucleo la respinge come inizio del nome e sa leggerla
come costante. Le [prove del canale](../../prove/test_intervalli.py)
confrontano le risposte collettive e quelle puntuali.

## Iterare una transizione

Con `--nastro` ogni cella contiene quattro interi a 64 bit. La funzione riceve stato, cella e lunghezza in celle. Restituisce nuovo stato, indice di lettura, indice di scrittura e cella da depositare. Lo stato iniziale comprende da 1 a 122 parole a zero. Il primo passo legge la cella 0.

Il canale riceve il numero di celle su quattro byte senza segno, poi 32 byte per cella, a partire dal byte meno significativo. Zero fa attendere un’altra richiesta. Da 1 a 131 072 celle si riceve il nastro aggiornato senza prefisso. La scrittura precede la scelta della lettura successiva. Con scrittura negativa salti il deposito. Con lettura negativa termini dopo l’eventuale deposito. Una lettura pari a zero torna alla prima cella.

Una richiesta troncata, un accesso fuori limite o più di 2²⁸ passi producono il codice 65. Per esaminare la transizione di decodifica esegui `./talec compilatore/utf8.tale --nastro --piano`. Per scegliere la destinazione vedi il [comando](comando.md).
