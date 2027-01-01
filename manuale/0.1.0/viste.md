<!-- SPDX-License-Identifier: Apache-2.0 -->

# Viste, indici e durate

Il primo byte di una vista può essere il terzo byte di un blocco.
Per seguire una lettura attraverso più chiamate annota l’origine,
l’intervallo e il permesso di ogni passaggio. Per stabilire quando
puoi riscrivere il byte cerca l’ultima lettura che dipende dal prestito.

## Scegliere la firma privata

Una vista conserva il collegamento ai byte dello [spazio locale](memoria.md).
Per decidere quale tipo restituire, chiediti se il chiamante dovrà conservare
il valore letto oppure continuare a lavorare sugli stessi byte.

| Tipo | Che cosa puoi fare |
| --- | --- |
| `Intero` | Passare un numero o restituire la copia di un byte. |
| `Vista` | Leggere byte inizializzati e ricavare altre viste di lettura. |
| `Vista modificabile` | Leggere, scrivere, prestare in lettura o in modifica. |

Dichiara almeno un parametro di vista. Gli altri possono essere interi
o altre viste. Il risultato ha uno dei tre tipi della tabella. Il punto
di ingresso pubblico mantiene una firma scalare. Riserva lì il blocco e
passa alla funzione privata il nome del proprietario, una vista o il risultato
di una chiamata che restituisce una vista.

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

1. Il chiamante valuta gli argomenti da sinistra a destra. Una chiamata
   con viste che restituisce un intero può produrre un argomento scalare.
   All’ingresso nel corpo si aprono insieme i prestiti dei parametri.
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

### In quale ordine cambiano i byte?

Immagina che il primo byte di `dati` valga 2. La funzione privata
`avanza` legge il byte, vi somma un passo e restituisce il valore che ha letto.
Il chiamante passa a `unisci` due di questi risultati. Leggi nel [programma di prova](../../prove/test_effetti_viste.py)
come sono definiti i due corpi.

```tale frammento
unisci(dati, avanza(dati, 1), avanza(dati, 2))
```

All’inizio il primo argomento indica il blocco. La chiamata con passo 1
legge 2 e scrive 3. La seconda legge 3 e scrive 5. All’ingresso di
`unisci` il parametro di lettura vede 5. Con la formula
`100 * primo + 10 * secondo + d[0]` ottieni 235. Invertendo le due chiamate,
gli interi consegnati sono 2 e 4 mentre il byte vale ancora 5. Il risultato
diventa 245. La prova distingue i due ordini senza esporre indirizzi.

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

Salva in `finestra.tale`. Il chiamante inizializza i byte 2 e 3, ottiene
in prestito uno di questi e scrive sul byte 1 prima di leggere la risposta.
Per accettare la scrittura, il compilatore deve poter escludere che la
vista restituita contenga il byte 1.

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

La fascia comincia dal byte 1 di `dati` e termina prima del byte 4. Per
risalire all’indice assoluto aggiungi 1 all’indice nella fascia.

| Posizione | Porzione della fascia | Byte di `dati` letto con `campione[0]` | Valore |
| --- | --- | --- | --- |
| 1 | `[1, 2]` | 2 | 17 |
| 2 | `[2, 3]` | 3 | 238 |

Il byte 1 di `dati` corrisponde a `fascia[0]`. Il requisito di `finestra` limita
l’argomento che riceve `scegli` a 1 o 2. In entrambi i casi il chiamante può
scrivere sul byte 1 mentre il campione è ancora in uso.

Per leggere o scrivere, l’indice deve essere almeno zero e strettamente
minore della lunghezza della vista. Per ricavare una porzione puoi invece
far coincidere l’estremo finale con la lunghezza. La fascia contiene tre
byte. La porzione `[3, 3]` comincia e finisce subito dopo il terzo byte.
È una vista valida di lunghezza zero. Anche leggere il suo primo byte
con l’indice 0 sarebbe un accesso fuori limite.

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

Usa l’intervallo nella firma pubblica. Il lettore delle firme con viste
riconosce soltanto `Intero` per i parametri scalari. Sostituisci
`indice: Intero` in `scegli` con `indice: Intero da 1 a 2` e verifica di nuovo.
La diagnosi indica `da` perché il lettore attende già una parentesi di chiusura.

Calcola quanti casi deve seguire il compilatore. Due indici indipendenti
con quattro e otto valori ammettono 4 × 8 = 32 coppie. Con due rami per
coppia arrivi al [massimo di 64 percorsi locali](memoria.md#controllare-i-percorsi).

Il controllo dei prestiti considera tutti i valori fra gli estremi diretti,
anche quando una relazione più complessa esclude alcune coppie. La prova
successiva stabilisce che i casi coprono il dominio e che ciascun indice
corrisponde al calcolo di partenza.

Segui la [ricostruzione delle posizioni assolute](permessi.md#quali-byte-restano-liberi-se-la-posizione-cambia)
per vedere come si controllano la copertura degli ingressi, la precisione degli
indici e l’ultima scrittura. La [prova della durata](permessi.md#come-si-deduce-la-durata-oltre-una-chiamata)
risale al parametro d’origine anche quando due viste indicano gli stessi byte.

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

## Scambiare due byte senza confondere le origini

Nel blocco con i byte 12 e 90, lo scambio deve lasciare 90 nella prima
posizione e 12 nella seconda. La pubblica legge la differenza attraverso
il risultato della privata. Salva il modulo come `differenza.tale`.

```tale
pubblica funzione differenza(a: Intero da 0 a 255, b: Intero da 0 a 255) restituisce Intero
    garantisce { risultato == b - a }
{
    sia dati = spazio(2)
    scrivi dati[0] = a
    scrivi dati[1] = b
    sia primo = modifica dati[0, 1]
    sia secondo = modifica dati[1, 2]
    scambia(primo, secondo)
}

funzione scambia(x: Vista modificabile, y: Vista modificabile) restituisce Intero
{
    sia prima = x[0]
    scrivi x[0] = y[0]
    scrivi y[0] = prima
    x[0] - y[0]
}
```

```sh
printf '12 90\n90 12\n7 7\n' | ./talec differenza.tale
```

Attendi 78, −78 e 0. La tabella usa gli indici assoluti del blocco.
Nel corpo di `scambia` entrambi gli indici locali valgono zero.

| Passo | Byte 0 | Byte 1 | Copia `prima` |
| --- | ---: | ---: | ---: |
| Ingresso nella funzione privata | 12 | 90 | |
| Lettura di `x[0]` | 12 | 90 | 12 |
| Scrittura su `x[0]` | 90 | 90 | 12 |
| Scrittura su `y[0]` | 90 | 12 | 12 |

Il confine 1 appartiene alla seconda porzione. Le due scritture riguardano
byte distinti. Togli la riga `sia prima = x[0]` e cambia l’ultima scrittura
in `scrivi y[0] = x[0]`. Entrambi i byte valgono 90 e ottieni 0. Con due ingressi uguali questo
difetto resta invisibile. Il contratto richiede anche il caso 12 e 90.

Nella variante seguente il chiamante ripete il primo argomento. I due
parametri concederebbero accesso esclusivo alla stessa posizione.

```tale rifiuta: si sovrappongono
pubblica funzione differenza(a: Intero da 0 a 255, b: Intero da 0 a 255) restituisce Intero
    garantisce { risultato == b - a }
{
    sia dati = spazio(2)
    scrivi dati[0] = a
    scrivi dati[1] = b
    sia primo = modifica dati[0, 1]
    scambia(primo, primo)
}

funzione scambia(x: Vista modificabile, y: Vista modificabile) restituisce Intero
{
    sia prima = x[0]
    scrivi x[0] = y[0]
    scrivi y[0] = prima
    x[0] - y[0]
}
```

La diagnosi riguarda la chiamata e precede la prova della differenza.
Con `a == b` le due copie avrebbero lo stesso valore. Anche in quel caso
è necessario distinguere i [permessi](permessi.md) dalle uguaglianze
sui valori.

## Separare un indice illegale da un limite del compilatore

A volte basta inizializzare il solo byte che leggerai. Usa lo stesso nome
per la posizione nella scrittura e nella lettura.

```tale
pubblica funzione byte(posizione: Intero da 0 a 3) restituisce Intero
    garantisce { risultato == posizione }
{
    sia dati = spazio(4)
    scrivi dati[posizione] = posizione
    dati[posizione]
}
```

Rispetto alla funzione `finestra` cambia la sorgente della prova di
inizializzazione. In `byte` il verificatore ritrova una sola scrittura
precedente in ciascuno dei quattro percorsi. A posizione 3 il byte 0 resta
illeggibile ma il byte 3 è inizializzato.

```tale rifiuta: indice 4 fuori dai limiti
pubblica funzione byte(posizione: Intero da 0 a 4) restituisce Intero
    garantisce { risultato == posizione }
{
    sia dati = spazio(4)
    scrivi dati[posizione] = posizione
    dati[posizione]
}
```

L’estremo 4 si può usare come fine di una porzione. Per leggere o scrivere
il byte 4 occorre aumentare la capienza a 5. Con 65 byte e posizioni da
0 a 64 ogni accesso resterebbe entro i limiti, ma le 65 scelte supererebbero
il numero dei [percorsi disponibili](#delimitare-le-posizioni-nel-contratto).
Come raggiungi l’ultimo byte di un [blocco da 4096 byte](memoria.md)? Usa
l’indice costante 4095 oppure scegli fra le quattro posizioni ammesse da
`Intero da 4092 a 4095`.

La [semantica delle operazioni](semantica.md) e il modello dei prestiti
pongono due domande diverse. Per dimostrare quale valore si legge serve
conoscere la scrittura che lo precede. Per autorizzare l’accesso serve anche
stabilire chi conserva il diritto di leggere quel byte e fino a quando.
