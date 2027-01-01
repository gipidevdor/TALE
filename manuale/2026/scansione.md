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

## Iterare una transizione

Con `--nastro` ogni cella contiene quattro interi a 64 bit. La funzione riceve stato, cella e lunghezza in celle. Restituisce nuovo stato, indice di lettura, indice di scrittura e cella da depositare. Lo stato iniziale comprende da 1 a 122 parole a zero. Il primo passo legge la cella 0.

Il canale riceve il numero di celle su quattro byte senza segno, poi 32 byte per cella, a partire dal byte meno significativo. Zero fa attendere un’altra richiesta. Da 1 a 131 072 celle si riceve il nastro aggiornato senza prefisso. La scrittura precede la scelta della lettura successiva. Con scrittura negativa salti il deposito. Con lettura negativa termini dopo l’eventuale deposito. Una lettura pari a zero torna alla prima cella.

Una richiesta troncata, un accesso fuori limite o più di 2²⁸ passi producono il codice 65. Per esaminare la transizione di decodifica esegui `./talec compilatore/utf8.tale --nastro --piano`. Per scegliere la destinazione vedi il [comando](comando.md).
