<!-- SPDX-License-Identifier: Apache-2.0 -->

# Laboratorio di esempi

Un bambino compie sei anni e passa dalla gratuità alla tariffa di 7 euro.
Se il programma chiede 8 euro, perché il verificatore potrebbe accettarlo?
Come puoi fargli riconoscere l’errore? Nei primi due esercizi esamini i cambi di tariffa e
controlli quali prezzi consente davvero il contratto. Negli altri tre
calcoli uno sconto di gruppo, travasi dell’acqua e distingui un pagamento
esatto da uno insufficiente.

## Preparare le prove

Nei file degli esercizi usa `Intero` secondo la
[notazione del compilatore](specifica.md#valori-e-rappresentazioni-nella-0-1-0).
Nell’esercizio sui biglietti il gruppo conta al massimo trenta persone
e il prezzo unitario arriva a 12 euro. Il prodotto più grande è quindi
360. Questo limite ti permette di escludere un errore aritmetico quando
confronterai due formule per lo sconto.

Apri il terminale nella cartella che contiene `talec`. Crea una cartella
per le tue copie e verifica il primo sorgente.

```sh
mkdir -p build/laboratorio &&
    cp -i esempi/gradino.tale build/laboratorio/gradino.tale &&
    ./talec build/laboratorio/gradino.tale --verifica
```

Se la copia esiste già, `cp -i` ti chiede se vuoi sostituirla. Se vuoi
tenere il lavoro precedente scegli una cartella diversa e adatta i percorsi
nei comandi successivi.

Per gli altri esercizi salva ciascun programma nella stessa cartella con
il nome indicato. Lavora su una copia alla volta. Il comando con il solo
sorgente verifica il programma e interpreta le righe che gli invii.
Con `--verifica` puoi controllare una modifica senza fornire dati.

## Provare i confini di una tariffa

La regola per `gradino` ammette età intere da 0 a 120 anni compresi.
Sotto i sei anni si entra gratis. Dai sei anni compiuti ai diciassette
il biglietto costa 7 euro. Dai diciotto costa 12 euro.

A 5 anni il primo confronto deve scegliere il ramo gratuito. A 6 anni
deve imboccare l’altro ramo e controllare se il visitatore ha già compiuto
18 anni. Segui ora la stessa scelta a 17 e a 18. Per verificare anche
il dominio aggiungi l’età minima e quella massima. Conserva una riga per età.

```sh
printf '0\n5\n6\n7\n17\n18\n19\n120\n' | ./talec build/laboratorio/gradino.tale
```

| Età | Prezzo atteso in euro | Che cosa controlli |
| --- | ---: | --- |
| 0 e 5 | 0 | Primo e ultimo ingresso gratuito |
| 6 e 7 | 7 | Inizio e prosecuzione della tariffa ridotta |
| 17 | 7 | Ultimo ingresso a prezzo ridotto |
| 18 e 19 | 12 | Inizio e prosecuzione del prezzo pieno |
| 120 | 12 | Ultimo ingresso ammesso |

**Prova.** Nella copia cambia il primo confronto del corpo da `indice < 6`
a `indice <= 6`. Ripeti la verifica.

**Soluzione.** La diagnosi indica `indice = 6`. La funzione dà zero proprio
quando il contratto richiede un valore positivo. Ripristina `indice < 6`.
Per vedere invece un errore sui dati invia due età di cui la seconda
fuori dominio.

```sh
printf '6\n121\n' | ./talec build/laboratorio/gradino.tale
```

La seconda riga viola il requisito. Il comando rifiuta tutto il lotto.
L’uscita ordinaria resta vuota anche per la prima età.

## Scoprire una garanzia debole

Cambia soltanto il prezzo 7 in 8 nel corpo della copia ripristinata.
Ripeti la verifica e leggi i tre prezzi intorno alla seconda soglia.

```sh
./talec build/laboratorio/gradino.tale --verifica
printf '16\n17\n18\n' | ./talec build/laboratorio/gradino.tale
```

Il verificatore accetta la modifica e il comando stampa 8, 8 e 12.
Leggi le garanzie separatamente fissando l’età a 17 anni. La prima
ammette ogni prezzo intero da 0 a 12. La seconda è soddisfatta già da
`indice >= 6`, che su questo dato è vera. Nella terza, `indice < 6`
è falsa, quindi il prezzo deve essere positivo. Restano dodici importi
diversi, fra i quali 7 e 8.

Ripeti il ragionamento a 18 anni. I tre confronti ammettono ancora gli
stessi dodici importi. Finché il contratto riconosce le stesse risposte
a 17 e a 18 anni, puoi sbagliare il giorno in cui scatta il prezzo pieno
senza violare una promessa.

**Prova.** Scrivi una proprietà che escluda sia 8 a diciassette anni
sia 7 a diciotto. Mantieni il corpo alterato per controllare la proprietà.

**Soluzione.** Salva in `tariffa.tale` questa versione con il calcolo
corretto. Ogni fascia assegna un prezzo esatto. Le tre fasce coprono
tutto il dominio.

```tale
pubblica funzione tariffa(anni: Intero) restituisce Intero
    richiede { 0 <= anni e anni <= 120 }
    garantisce { anni < 6 implica risultato == 0 }
    garantisce { (6 <= anni e anni < 18) implica risultato == 7 }
    garantisce { anni >= 18 implica risultato == 12 }
{
    se anni < 6 {
        0
    } altrimenti {
        se anni < 18 { 7 } altrimenti { 12 }
    }
}
```

```sh
./talec build/laboratorio/tariffa.tale --verifica
printf '5\n6\n17\n18\n' | ./talec build/laboratorio/tariffa.tale
```

Ottieni 0, 7, 7 e 12. Prova a ripristinare il difetto portando a 8
il prezzo ridotto nel solo corpo. Ogni età fra 6 e 17 ora smentisce
la seconda garanzia. Ripristina 7 e cambia l’ultimo confronto del corpo
in `anni <= 18`. Soltanto a 18 anni il calcolo restituisce 7 mentre la
terza garanzia esige 12.

In entrambi i casi hai un [ingresso che smentisce la promessa](contratti.md).
Per interpretare un esito inconcluso consulta la [guida alla verifica](verifica.md).

## Applicare uno sconto a ogni biglietto

Un gruppo acquista biglietti dello stesso prezzo. Ogni biglietto ha
uno sconto di 2 euro. Con tre biglietti da 7 euro ti aspetti 15 euro.
Sottraendo lo sconto una sola volta otterresti 19. Per distinguere le formule bastano già due biglietti al prezzo minimo
di 2 euro. Il prezzo netto è zero, la sottrazione di un unico sconto darebbe
2 euro.

Salva in `gruppo.tale`. I requisiti consentono fino a trenta persone
e impediscono un prezzo scontato negativo.

```tale
pubblica funzione gruppo(persone: Intero, prezzo: Intero) restituisce Intero
    richiede { 1 <= persone e persone <= 30 }
    richiede { 2 <= prezzo e prezzo <= 12 }
    garantisce { risultato >= 0 }
    garantisce { risultato + 2 * persone == persone * prezzo }
{
    persone * (prezzo - 2)
}
```

```sh
printf '1 7\n3 7\n30 2\n30 12\n' | ./talec build/laboratorio/gruppo.tale
```

Ottieni 5, 15, 0 e 300. La terza riga verifica il caso limite in cui lo
sconto copre l’intero prezzo del biglietto. La seconda garanzia ricostruisce il totale a
prezzo intero sommando tutti gli sconti. La prima da sola accetterebbe
anche 19 nel secondo caso.

**Prova.** Togli le parentesi nel solo corpo. Quale riga del lotto nasconde
l’errore? Trova due modi di riscrivere il calcolo corretto.

**Soluzione.** La prima riga nasconde l’errore. Con un solo biglietto da
7 euro entrambe le formule danno 5. Nella seconda riga la formula alterata
calcola `3 * 7 - 2` e dà 19. Il contratto richiede che, sommando 6 al
risultato, si ottenga 21. Ripristina le parentesi oppure scrivi
`persone * prezzo - persone * 2` e verifica di nuovo.

```sh
./talec build/laboratorio/gruppo.tale --verifica
```

## Riempire un contenitore senza perdere il resto

Un contenitore ha una capacità e un livello corrente. Quando versi
più acqua dello spazio disponibile devi sapere quanta raccoglierne
a parte. Usa millilitri per tutti i campi. Salva in `riempi.tale`.

```tale
struttura Recipiente { capacità: Intero, livello: Intero }
struttura Versamento { livello: Intero, avanzo: Intero }

pubblica funzione riempi(acqua: Recipiente, dose: Intero) restituisce Versamento
    richiede { 1 <= acqua.capacità e acqua.capacità <= 1000 }
    richiede { 0 <= acqua.livello e acqua.livello <= acqua.capacità }
    richiede { 0 <= dose e dose <= 1000 }
    garantisce { acqua.livello <= risultato.livello e risultato.livello <= acqua.capacità }
    garantisce { risultato.avanzo >= 0 }
    garantisce { risultato.livello + risultato.avanzo == acqua.livello + dose }
    garantisce { risultato.avanzo > 0 implica risultato.livello == acqua.capacità }
{
    sia totale = acqua.livello + dose
    se totale <= acqua.capacità {
        Versamento { livello: totale, avanzo: 0 }
    } altrimenti {
        Versamento { livello: acqua.capacità, avanzo: totale - acqua.capacità }
    }
}
```

Ogni riga contiene la capacità, il livello e la dose. In uscita trovi
il nuovo livello seguito dall’avanzo. Prova un millilitro in meno del
necessario per riempire il contenitore, la dose esatta e un millilitro
in più.

```sh
printf '500 490 9\n500 490 10\n500 490 11\n' | ./talec build/laboratorio/riempi.tale
```

```text
499 0
500 0
500 1
```

**Prova.** Sostituisci tutto il corpo con
`Versamento { livello: acqua.livello, avanzo: dose }`. Quale garanzia
impedisce di mettere da parte tutta l’acqua appena versata?

**Soluzione.** Considera di nuovo `500 490 9`. Il corpo modificato darebbe
`490 9`. Il livello è ammesso, l’avanzo è positivo e 490 + 9 conserva
la quantità totale. Ma restano ancora dieci millilitri liberi nel contenitore.
La quarta garanzia impone che, quando c’è avanzo, il contenitore sia pieno.
È questa la clausola che esclude il risultato.

Ripristina il corpo e cambia soltanto `<=` in `<` nella scelta. Ora, quando
il totale è esattamente 500, il calcolo passa per il secondo ramo.
Sottraendo la capienza ottieni 500 − 500, quindi l’avanzo resta zero.
La prova riesce anche con il cambio di ramo. Per capire l’ordine dei campi
vedi [Strutture](tipi.md).

## Distinguere il resto zero da un rifiuto

Una macchina vende biglietti. Quando il denaro basta, restituisce il
resto. Quando manca denaro, indica quanto versare ancora. Un pagamento
esatto è un acquisto riuscito. Salva in `cassa.tale`.

```tale
variante Pagamento { Resto(Intero), Mancano(Intero) }

pubblica funzione cassa(prezzo: Intero, versato: Intero) restituisce Pagamento
    richiede { 0 <= prezzo e prezzo <= 12 }
    richiede { 0 <= versato e versato <= 100 }
    garantisce { esamina risultato {
        caso Resto(r) { r >= 0 e prezzo + r == versato }
        caso Mancano(m) { m > 0 e versato + m == prezzo }
    } }
{
    se versato >= prezzo {
        Pagamento.Resto(versato - prezzo)
    } altrimenti {
        Pagamento.Mancano(prezzo - versato)
    }
}
```

```sh
printf '7 6\n7 7\n7 10\n0 0\n' | ./talec build/laboratorio/cassa.tale
```

| Riga ottenuta | Lettura |
| --- | --- |
| `1 0 1` | Manca un euro. |
| `0 0 0` | Sette euro pagati esattamente. |
| `0 3 0` | Tre euro di resto. |
| `0 0 0` | Ingresso gratuito e nessuna moneta versata. |

Per interpretare la prima colonna consulta la [codifica delle varianti](varianti.md).
La seconda e la quarta riga hanno ingressi diversi e producono entrambe
`0 0 0`. Il caso `Resto(0)` indica un pagamento esatto. Puoi ricavare
anche la somma versata da quelle tre parole?

**Prova.** Cambia nel corpo `versato >= prezzo` in `versato > prezzo`.
Poi prova ad allentare `m > 0` in `m >= 0` nella garanzia. Esegui dopo
ciascuna modifica il comando seguente.

```sh
./talec build/laboratorio/cassa.tale --verifica
```

**Soluzione.** Con la prima modifica il pagamento esatto produce
`Mancano(0)`, vietato dalla garanzia. Dopo la seconda modifica la verifica
riesce. Per `7 7` ottieni ora `1 0 0`. La cifra zero è corretta ma il caso
selezionato chiede al cliente di versare altro denaro. Ripristina sia
il confronto nel corpo sia il vincolo stretto sul dato mancante e ripeti
la prova con `7 7`. Il risultato deve tornare a `0 0 0`.
