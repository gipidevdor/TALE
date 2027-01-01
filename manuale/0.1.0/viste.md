<!-- SPDX-License-Identifier: Apache-2.0 -->

# Viste, indici e durate

Il primo byte di una vista può essere il terzo byte di un blocco.
Per seguire una lettura attraverso più chiamate annota l’origine,
l’intervallo e il permesso di ogni passaggio. Per stabilire quando
puoi riscrivere il byte cerca l’ultima lettura che dipende dal prestito.

## Scegliere la firma privata

| Tipo | Che cosa puoi fare |
| --- | --- |
| `Intero` | Passare un numero o restituire la copia di un byte. |
| `Vista` | Leggere byte inizializzati e ricavare altre viste di lettura. |
| `Vista modificabile` | Leggere, scrivere, prestare in lettura o in modifica. |

Dichiara almeno un parametro di vista. Gli altri possono essere interi
o altre viste. Il risultato ha uno dei tre tipi della tabella. Il punto
di ingresso pubblico mantiene una firma scalare. Crea lì lo [spazio
locale](memoria.md) e passa il nome del proprietario o di una vista alla
funzione privata. Puoi anche passare una chiamata che restituisce una vista.

Salva in `campione.tale`. `prepara` riceve il diritto di scrivere. `ritaglia`
e `leggi` richiedono soltanto quello di leggere.

```tale
pubblica funzione campione(tono: Intero) restituisce Intero
    richiede { 0 <= tono e tono <= 255 }
    garantisce { risultato == 255 - tono }
{
    sia dati = spazio(8)
    sia fascia = prepara(dati, tono)
    sia parte = ritaglia(fascia)
    sia valore = leggi(parte)
    scrivi dati[2] = 255 - valore
    dati[2]
}

funzione prepara(dati: Vista modificabile, n: Intero) restituisce Vista modificabile
    richiede { 0 <= n e n <= 255 }
    garantisce { risultato[1] == n }
{
    scrivi dati[2] = n
    modifica dati[1, 5]
}

funzione ritaglia(fonte: Vista) restituisce Vista
{
    osserva fonte[1, 3]
}

funzione leggi(fonte: Vista) restituisce Intero
    garantisce { risultato == fonte[0] }
{
    fonte[0]
}
```

Per 30 ottieni 225. Segui lo spostamento degli indici a ogni chiamata.

| Nome | Byte assoluti | Dove trovi il tono |
| --- | --- | --- |
| `dati` | da 0 a 7 | `dati[2]` |
| `fascia` | da 1 a 4 | `fascia[1]` |
| `parte` | 2 e 3 | `parte[0]` |
| `valore` | copia intera | `valore` |

La garanzia di `prepara` legge il byte appena scritto attraverso la vista
restituita. Cambiando `risultato[1]` in `risultato[0]` leggi il byte 1 del
blocco, ancora privo di valore. La diagnosi riguarda l’inizializzazione
prima di qualunque confronto tra byte.

## Seguire la durata attraverso una chiamata

1. Il chiamante valuta gli argomenti da sinistra a destra. Calcola prima
   con `sia` gli interi che contengono chiamate. Prima dell’ingresso nel
   corpo si aprono insieme i prestiti dei parametri.
2. Durante la chiamata due parametri di lettura possono indicare gli
   stessi byte. Se uno dei due è modificabile, gli intervalli dello stesso
   blocco devono essere disgiunti anche quando il corpo ignora un parametro.
3. Il compilatore controlla il requisito sui byte in ingresso, poi le
   operazioni e le garanzie nello stato finale. Una vista temporanea resta
   valida anche durante il controllo delle garanzie.
4. Al ritorno scadono i permessi dei parametri. Resta in prestito la zona
   restituita con il permesso indicato dalla firma. Gli usi successivi
   nel chiamante determinano quando torna libera.

In `campione` l’ultima lettura di `parte` conclude anche il prestito di
`fascia`. Sostituisci le tre dichiarazioni dopo `spazio` con
`sia valore = leggi(ritaglia(prepara(dati, tono)))`. Le viste temporanee
hanno la stessa origine e la scrittura successiva resta valida.
Nell’esempio esteso prova invece a scrivere `scrivi dati[2] = 0` subito
prima di `sia valore = leggi(parte)`. La lettura futura mantiene vivo
il prestito e blocca quella scrittura.

## Restituire una porzione

Come ultima espressione puoi indicare un parametro di vista, una vista
derivata, un prestito diretto con `osserva` o `modifica`, oppure un’altra
chiamata con vista. Il compilatore risale fino al parametro di origine,
anche se due parametri coprono gli stessi byte. Puoi ridurre il permesso
di una vista modificabile a sola lettura. Per ottenere una vista modificabile
serve un’origine modificabile a ogni passaggio.

Prova a sostituire il corpo di `ritaglia` con una dichiarazione
`sia locale = spazio(2)` seguita dalla riga `osserva locale`. Lo spazio
scade al ritorno. Il compilatore respinge la vista anche se la passi
attraverso un’altra funzione prima di restituirla.

Le funzioni con viste devono essere private, usate nello stesso modulo e
senza cicli di chiamate. Puoi scrivere `richiede` e `garantisce`. Ogni
clausola contiene una sola condizione pura. Può leggere byte inizializzati
e consultare `risultato[indice]` se il risultato è una vista. Una chiamata
con prestiti nel contratto viene respinta perché potrebbe modificare i dati.
Il controllo avviene nel contesto di ogni chiamata, con le dimensioni e
i permessi degli argomenti effettivi.

## Calcolare un indice

Salva in `finestra.tale`. Il chiamante inizializza due byte e riscrive
un terzo byte mentre il prestito è ancora attivo.

```tale
pubblica funzione finestra(tono: Intero, posizione: Intero) restituisce Intero
    richiede { 0 <= tono e tono <= 255 }
    richiede { 1 <= posizione e posizione <= 2 }
    garantisce { risultato == se posizione == 1 { tono } altrimenti { 255 - tono } }
{
    sia dati = spazio(4)
    scrivi dati[2] = tono
    scrivi dati[3] = 255 - tono
    sia campione = scegli(dati, posizione)
    scrivi dati[1] = 0
    campione[0]
}

funzione scegli(dati: Vista, indice: Intero) restituisce Vista
{
    sia fascia = osserva dati[1, 4]
    osserva fascia[indice, indice + 1]
}
```

```sh
printf '17 1\n17 2\n' | ./talec finestra.tale
```

La fascia ha tre byte. La posizione 1 indica il byte assoluto 2 e restituisce
17. La posizione 2 indica il byte assoluto 3 e restituisce 238. La scrittura
sul byte 1 è libera in entrambi i casi.

Per una lettura o scrittura serve `0 <= indice < lunghezza della vista`.
Per una porzione servono estremi ordinati da zero fino alla lunghezza
compresa. Una vista `[3, 3]` della fascia è vuota e valida. Anche l’indice
zero usato per leggerla risulta fuori limite.

## Delimitare le posizioni nel contratto

Negli indici e negli estremi puoi usare numeri, costanti, parametri interi,
legami locali, parentesi, somma, sottrazione, prodotto e cambio di segno.
Se vuoi usare un byte come indice leggilo prima con `sia`. Ogni passaggio
del calcolo deve rientrare negli [interi con segno a 64 bit](tipi.md).
Anche se il valore finale è zero, `9223372036854775807 + 1 - 1 - 9223372036854775807`
supera il massimo alla prima somma.

Per ogni ingresso che determina un indice indica un intervallo che contenga
da 1 a 64 interi consecutivi. Puoi dichiarare
`posizione: Intero da 1 a 2` nella firma pubblica e togliere il secondo
`richiede` di `finestra`. Anche `0 < posizione e 3 > posizione`
in un requisito ammette 1 e 2. Un’uguaglianza come `posizione == 2` fissa entrambi i limiti.
Il compilatore interseca i confronti collegati da `e` e le clausole
successive. Un confronto fra due parametri, da solo, lascia aperti gli
estremi. Limita entrambi separatamente.

TALE controlla le combinazioni dei valori possibili insieme ai rami
del corpo. Con due indici indipendenti di quattro e otto valori hai 32
combinazioni. Un bivio per ciascuna porta a 64 percorsi, il massimo locale.
Il controllo dei prestiti considera tutto l’intervallo ottenuto dai limiti
diretti, comprese le combinazioni escluse da condizioni più complesse.
La prova successiva verifica che i casi coprano gli ingressi ammessi e
che ogni indice corrisponda al calcolo originale.

## Riprodurre tre errori diversi

Riparti ogni volta da `finestra` e cambia una sola riga.

| Modifica | Ingresso decisivo | Causa |
| --- | --- | --- |
| Alza il massimo di `posizione` a 3 | `17 3` | La porzione richiesta arriva all’estremo 4 in una fascia lunga 3. |
| Dopo la chiamata scrivi su `dati[2]` | `17 1` | Il byte coincide con quello che `campione` deve ancora leggere. |
| Prometti solo `risultato == tono` | `17 2` | La posizione è valida e il permesso è corretto. Il risultato 238 viola la garanzia. |

Per localizzare un errore, traduci prima ogni intervallo in posizioni
del blocco proprietario. Controlla poi le scritture che inizializzano
ciascun byte e segui le viste fino all’ultimo uso. Resta da confrontare
il valore letto con il contratto.
