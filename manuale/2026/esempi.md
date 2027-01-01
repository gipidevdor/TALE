<!-- SPDX-License-Identifier: Apache-2.0 -->

# Laboratorio di esempi

A sei anni il biglietto comincia a costare 7 euro. Come fai a scoprire che
il programma ne chiede 8, anche quando il verificatore accetta il calcolo?
Nei primi due esercizi separi il controllo degli ingressi dalla scelta delle
garanzie. Negli altri tre calcoli una spesa, riempi un contenitore e distingui
un resto pari a zero da un pagamento rifiutato.

## Preparare le prove

Apri il terminale nella cartella che contiene `talec`. Crea una cartella
per le tue copie e verifica il primo sorgente.

```sh
mkdir -p build/laboratorio
cp esempi/gradino.tale build/laboratorio/gradino.tale
./talec build/laboratorio/gradino.tale --verifica
```

Per gli altri esercizi salva ciascun programma nella stessa cartella con
il nome indicato. Lavora su una copia alla volta. Il comando con il solo
sorgente verifica il programma e interpreta le righe che gli invii.
Con `--verifica` puoi controllare una modifica senza fornire dati.

## Provare i confini di una tariffa

La regola per `gradino` ammette età intere da 0 a 120 anni compresi.
Sotto i sei anni si entra gratis. Dai sei anni compiuti ai diciassette
il biglietto costa 7 euro. Dai diciotto costa 12 euro.

Prima di eseguire scegli una riga per ciascun lato di una soglia.
Aggiungi i due estremi del dominio.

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

Il contratto passa e ottieni 8, 8 e 12. Leggi le garanzie originali
pensando a un visitatore di 17 anni. La prima ammette ogni prezzo da
0 a 12. Nella seconda basta che l’età raggiunga 6. La terza chiede un
prezzo positivo. Restano ammissibili dodici prezzi interi diversi.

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

Ottieni 0, 7, 7 e 12. Riprova con 8 nel solo corpo. Qualunque età fra
6 e 17 è un controesempio. Ripristina 7 e cambia l’ultimo confronto
del corpo in `anni <= 18`. Stavolta soltanto 18 viola una garanzia.
Per distinguere una [garanzia falsa](contratti.md) da una prova
inconclusa consulta la [guida alla verifica](verifica.md).

## Applicare uno sconto a ogni biglietto

Un gruppo acquista biglietti dello stesso prezzo. Ogni biglietto ha
uno sconto di 2 euro. Con tre biglietti da 7 euro ti aspetti 15 euro.
Sottraendo lo sconto una sola volta otterresti 19. Il dato permette
di scegliere dove mettere le parentesi.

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

Ottieni 5, 15, 0 e 300. La seconda garanzia ricostruisce il totale a
prezzo intero sommando tutti gli sconti. La prima da sola accetterebbe
anche 19 nel secondo caso.

**Prova.** Togli le parentesi nel solo corpo. Quale riga del lotto nasconde
l’errore? Trova due modi di riscrivere il calcolo corretto.

**Soluzione.** Per una persona i due calcoli danno 5. Con due o più persone
la garanzia sul totale fallisce. Ripristina le parentesi oppure scrivi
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

**Soluzione.** Le prime tre garanzie conservano l’acqua e i limiti.
La quarta richiede che il contenitore sia pieno quando avanza dell’acqua.
Per `500 490 9` il corpo alterato darebbe `490 9` con dieci millilitri
ancora liberi. Ripristina il corpo e cambia solo `<=` in `<` nella scelta.
Ora il caso esatto passa per il secondo ramo. L’avanzo vale ancora zero
e la prova riesce. Per capire l’ordine dei campi vedi [Strutture](tipi.md).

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

La prima parola sceglie il caso. Seguono il posto del resto e quello del
denaro mancante. Il posto inattivo vale zero. Per questa codifica vedi
[Varianti](varianti.md).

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
