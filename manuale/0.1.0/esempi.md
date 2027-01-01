<!-- SPDX-License-Identifier: Apache-2.0 -->

# Laboratorio di esempi

Una coda contiene 17 richieste. Il sistema dovrebbe avviarne 7 in parallelo,
ma il programma ne avvia 8 e la verifica riesce. Quale informazione manca
nel contratto?

Nei primi due esercizi ricavi la risposta confrontando due versioni della
stessa funzione. Poi calcoli quanti byte di un lotto appartengono ai dati,
scrivi in un blocco di capacità limitata e distingui una lettura completa
da una richiesta che supera i byte disponibili.

## Preparare le prove

Apri il terminale nella cartella che contiene `talec`. Crea una copia
della [funzione a gradini](../../esempi/gradino.tale) e verificane il contratto.

```sh
mkdir -p build/laboratorio &&
    cp -i esempi/gradino.tale build/laboratorio/gradino.tale &&
    ./talec build/laboratorio/gradino.tale --verifica
```

Se la copia esiste già, `cp -i` ti chiede se vuoi sostituirla. Per conservare
il lavoro precedente scegli un’altra cartella e adatta i percorsi dei comandi.

Salva i programmi successivi nella stessa cartella con il nome indicato.
Usa `Intero` secondo la [grafia di talec](specifica.md#valori-e-rappresentazioni-nella-0-1-0).
Con `--verifica` controlli il programma senza fornire dati. Se ometti
l’opzione, il comando verifica il programma e interpreta le righe in ingresso.

## Provare le soglie di una coda

In `gradino` il parametro `indice` conta le richieste in attesa. Il sistema
ammette da 0 a 120 richieste. Con meno di 6 aspetta il prossimo ciclo.
Da 6 a 17 avvia 7 unità di calcolo. Da 18 in poi ne avvia 12.
Se ci sono 6 richieste, una delle 7 unità avviate resta libera.

Per ciascuna soglia prova il valore precedente, il valore di soglia e il
successivo. Aggiungi i due estremi del dominio.

```sh
printf '0\n5\n6\n7\n17\n18\n19\n120\n' | ./talec build/laboratorio/gradino.tale
```

| Richieste in attesa | Unità da avviare | Che cosa controlli |
| --- | ---: | --- |
| 0 e 5 | 0 | Coda vuota e ultimo caso di attesa |
| 6 e 7 | 7 | Prima soglia e valore successivo |
| 17 | 7 | Ultimo caso prima della seconda soglia |
| 18 e 19 | 12 | Seconda soglia e valore successivo |
| 120 | 12 | Coda alla capacità massima |

**Prova.** Nella copia cambia il primo confronto del corpo da `indice < 6`
a `indice <= 6`. Ripeti la verifica.

**Soluzione.** La diagnosi indica `indice = 6`. La funzione restituisce zero
proprio quando il contratto richiede un valore positivo. Ripristina
`indice < 6`. Ora prova a superare la capacità nella seconda riga.

```sh
printf '6\n121\n' | ./talec build/laboratorio/gradino.tale
```

La seconda riga viola il requisito. Il comando respinge l’intero lotto
e lascia vuota l’uscita ordinaria.

## Scoprire una garanzia debole

Nel corpo di `gradino` sostituisci `{ 7 }` con `{ 8 }`. Lascia intatte
le garanzie e ripeti il controllo.

```sh
./talec build/laboratorio/gradino.tale --verifica
printf '16\n17\n18\n' | ./talec build/laboratorio/gradino.tale
```

Il verificatore accetta la modifica. Leggi i tre risultati in ordine.
Ottieni 8, 8 e 12. Per capire perché 8 è ammesso, sostituisci 17 a `indice`
in ogni garanzia.

| Garanzia | Che cosa resta da provare |
| --- | --- |
| `risultato >= 0 e risultato <= 12` | Il risultato è un intero fra 0 e 12. |
| `indice >= 6 o risultato == 0` | Il primo termine è vero per 17. La clausola ammette qualunque risultato. |
| `indice < 6 o risultato > 0` | Il primo termine è falso per 17. Serve un risultato positivo. |

Intersecando i tre insiemi ottieni gli interi da 1 a 12. Sostituisci ora
18 a 17. I due confronti con 6 conservano il loro valore logico, quindi
il contratto ammette gli stessi dodici risultati sui due lati della soglia.

**Prova.** Come puoi escludere sia 8 con 17 richieste sia 7 con 18?
Scrivi la proprietà prima di correggere il corpo.

**Soluzione.** Salva in `avvii.tale` la funzione seguente. Ogni ingresso
ammesso soddisfa esattamente una delle tre condizioni. Ciascuna condizione
determina un solo risultato.

```tale
pubblica funzione avvii(attese: Intero) restituisce Intero
    richiede { 0 <= attese e attese <= 120 }
    garantisce { attese < 6 implica risultato == 0 }
    garantisce { (6 <= attese e attese < 18) implica risultato == 7 }
    garantisce { attese >= 18 implica risultato == 12 }
{
    se attese < 6 {
        0
    } altrimenti {
        se attese < 18 { 7 } altrimenti { 12 }
    }
}
```

```sh
./talec build/laboratorio/avvii.tale --verifica
printf '5\n6\n17\n18\n' | ./talec build/laboratorio/avvii.tale
```

Ottieni 0, 7, 7 e 12. Porta di nuovo a 8 il risultato del ramo centrale.
Questa volta ogni ingresso fra 6 e 17 confuta la seconda garanzia.
Ripristina 7 e cambia l’ultimo confronto del corpo in `attese <= 18`.
Il solo ingresso 18 confuta la terza garanzia.

In entrambi i casi hai un [controesempio](contratti.md). Per interpretare
un esito inconcluso consulta la [guida alla verifica](verifica.md).

## Sottrarre l’intestazione di ogni record

Un lotto contiene record della stessa lunghezza. I primi due byte di
ciascun record contengono l’intestazione. Se ricevi tre record da sette
byte, quanti byte di dati hai a disposizione? Dai 21 byte del lotto devi
sottrarre sei byte di intestazioni. Se ne togli solo due ottieni 19 anziché 15.

Salva in `carico.tale`. Il record minimo contiene soltanto l’intestazione.
Con trenta record di dodici byte il lotto occupa al massimo 360 byte.
Anche il prodotto intermedio entra quindi in una parola con segno.

```tale
pubblica funzione carico(quantità: Intero, lunghezza: Intero) restituisce Intero
    richiede { 1 <= quantità e quantità <= 30 }
    richiede { 2 <= lunghezza e lunghezza <= 12 }
    garantisce { risultato >= 0 }
    garantisce { risultato + 2 * quantità == quantità * lunghezza }
{
    quantità * (lunghezza - 2)
}
```

```sh
printf '1 7\n3 7\n30 2\n30 12\n' | ./talec build/laboratorio/carico.tale
```

Ottieni 5, 15, 0 e 300. Alla terza riga tutti i byte appartengono alle
intestazioni. La seconda garanzia ricostruisce la lunghezza del lotto
sommando ai dati tutte le intestazioni.

**Prova.** Togli le parentesi nel corpo. Quale riga nasconde l’errore?
Qual è il lotto più piccolo che lo rivela?

**Soluzione.** Con un solo record le due formule coincidono. Con due record
da due byte, `2 * 2 - 2` dà 2 mentre `2 * (2 - 2)` dà zero. Ripristina le
parentesi oppure applica la distributività e scrivi
`quantità * lunghezza - quantità * 2`. Ripeti la verifica.

```sh
./talec build/laboratorio/carico.tale --verifica
```

## Scrivere fino al limite di un blocco

Un blocco di 500 byte ne contiene già 490. Ne arrivano altri 11. Quanti
puoi scriverne e quanti devi conservare per il blocco seguente?
Salva in `accoda.tale`.

```tale
struttura Blocco { capacità: Intero, usati: Intero }
struttura Scrittura { usati: Intero, residui: Intero }

pubblica funzione accoda(blocco: Blocco, arrivi: Intero) restituisce Scrittura
    richiede { 1 <= blocco.capacità e blocco.capacità <= 1000 }
    richiede { 0 <= blocco.usati e blocco.usati <= blocco.capacità }
    richiede { 0 <= arrivi e arrivi <= 1000 }
    garantisce { blocco.usati <= risultato.usati e risultato.usati <= blocco.capacità }
    garantisce { risultato.residui >= 0 }
    garantisce { risultato.usati + risultato.residui == blocco.usati + arrivi }
    garantisce { risultato.residui > 0 implica risultato.usati == blocco.capacità }
{
    sia totale = blocco.usati + arrivi
    se totale <= blocco.capacità {
        Scrittura { usati: totale, residui: 0 }
    } altrimenti {
        Scrittura { usati: blocco.capacità, residui: totale - blocco.capacità }
    }
}
```

Ogni riga indica capacità, byte già presenti e byte in arrivo. In uscita
leggi l’occupazione finale e il numero di byte rimasti da scrivere.

```sh
printf '500 490 9\n500 490 10\n500 490 11\n' | ./talec build/laboratorio/accoda.tale
```

```text
499 0
500 0
500 1
```

**Prova.** Sostituisci il corpo con
`Scrittura { usati: blocco.usati, residui: arrivi }`. Quale clausola
impedisce di rinviare la scrittura di tutti i byte?

**Soluzione.** Con `500 490 9` il corpo modificato darebbe `490 9`.
Il conteggio totale resta corretto, ma ci sono ancora dieci posti liberi.
La quarta garanzia impone di riempire il blocco prima di rinviare anche
un solo byte.

Ripristina il corpo e sostituisci `<=` con `<` nella scelta. Quando il
totale è esattamente 500, il calcolo passa al secondo ramo. La differenza
$500-500$ dà ancora zero byte residui. La prova riesce anche cambiando
ramo. Per interpretare l’ordine dei campi vedi [Strutture](tipi.md).

## Distinguere una lettura completa da una incompleta

Devi leggere sette byte. Se ne trovi sette, la lettura riesce e lascia
zero byte disponibili. Se ne trovi sei, ti serve un altro byte per completare
la lettura. Salva in `leggi.tale`.

```tale
variante Lettura { Completa(Intero), Mancano(Intero) }

pubblica funzione leggi(richiesti: Intero, disponibili: Intero) restituisce Lettura
    richiede { 0 <= richiesti e richiesti <= 12 }
    richiede { 0 <= disponibili e disponibili <= 100 }
    garantisce { esamina risultato {
        caso Completa(r) { r >= 0 e richiesti + r == disponibili }
        caso Mancano(m) { m > 0 e disponibili + m == richiesti }
    } }
{
    se disponibili >= richiesti {
        Lettura.Completa(disponibili - richiesti)
    } altrimenti {
        Lettura.Mancano(richiesti - disponibili)
    }
}
```

```sh
printf '7 6\n7 7\n7 10\n0 0\n' | ./talec build/laboratorio/leggi.tale
```

| Riga ottenuta | Interpretazione |
| --- | --- |
| `1 0 1` | Manca un byte. |
| `0 0 0` | La lettura consuma tutti e sette i byte. |
| `0 3 0` | Dopo la lettura restano tre byte. |
| `0 0 0` | La richiesta di zero byte riesce anche sul blocco vuoto. |

Per interpretare la prima colonna consulta la [codifica delle varianti](varianti.md).
La seconda e la quarta riga restituiscono entrambe `Completa(0)`. Puoi
risalire da queste tre parole al numero iniziale di byte disponibili?

**Prova.** Nel corpo sostituisci `disponibili >= richiesti` con
`disponibili > richiesti`. Esegui il controllo. Poi cambia anche `m > 0`
in `m >= 0` nella garanzia e ripetilo.

```sh
./talec build/laboratorio/leggi.tale --verifica
```

**Soluzione.** La prima modifica produce `Mancano(0)` quando i due numeri
coincidono. La garanzia lo esclude. Con la seconda modifica il verificatore
accetta il programma e per `7 7` ottieni `1 0 0`. Il chiamante attende altri
dati benché la lettura sia già completa. Ripristina entrambi i confronti e
ricontrolla `7 7`. Il risultato deve tornare a `0 0 0`.

Rileggi ora i cinque contratti. In `gradino` mancava il valore esatto,
in `accoda` contava anche quando potevi lasciare dati in sospeso. In
`leggi` la prova deve fissare persino l’etichetta del caso. Ogni volta
la modifica del corpo ti ha mostrato quale informazione serve al chiamante.
