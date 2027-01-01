<!-- SPDX-License-Identifier: Apache-2.0 -->

# Sequenze, scansioni e nastri

Per scegliere come leggere i dati chiediti da che cosa dipende il prossimo
calcolo. In una sequenza ogni riga fornisce tutti i dati necessari per un
risultato. In una scansione il calcolo usa anche lo stato accumulato leggendo
i byte precedenti. Su un nastro ogni passo può scrivere una cella e indicare
quale cella leggere al passo successivo. Ciascuna forma ha una propria
interfaccia di ingresso.

## Applicare una funzione a ogni riga

In [una riga di ingresso](esecuzione.md) scrivi un solo intero per
ciascuna sequenza. La funzione seguente copia ogni elemento nella stessa
posizione della sequenza di uscita.

```tale
pubblica funzione copia(dati: Sequenza di Intero) restituisce Sequenza di Intero
{ per ogni (dato) in (dati) calcola identità(dato) }

funzione identità(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
```

Salva il programma in `copia.tale`. Con `printf '2\n5\n8\n' | ./talec copia.tale`
ricevi gli stessi tre valori nello stesso ordine. Alla prima riga `dato` vale 2,
alla seconda 5, alla terza 8. In ciascuna posizione il contratto di `identità`
lega il risultato al valore ricevuto in quella posizione.

Puoi passare una o due sequenze di interi. Per due sequenze scrivi due
colonne per riga. L’operazione privata riceve un intero per colonna e
restituisce un intero. Scrivi i requisiti e le garanzie su questa funzione.
Il compilatore sostituisce simultaneamente i suoi parametri con i nomi
degli ingressi pubblici.

Dopo `ogni` dai un nome locale distinto a ciascun dato della riga. Dopo `in`
elenca le sequenze della firma nello stesso ordine. Dopo `calcola` passa
i nomi locali alla funzione privata rispettando l’ordine delle colonne.

```sh
printf '12 7\n-2 0\n500 -500\n' | ./talec esempi/sequenza.tale
```

La funzione calcola `2 * segnale - fondo + 3` e porta a zero i risultati
negativi. Per la prima riga ottieni `2 * 12 - 7 + 3`, cioè 20. Per la seconda
il calcolo dà −1, quindi leggi 0. Per l’ultima ottieni 1503. Cambia 500 in
501. L’ultima riga viola il requisito e il programma scarta anche i primi
due risultati. Per ripetere una trasformazione sullo stesso elemento usa
[ripeti](funzioni.md).

## Sommare i byte

I caratteri ASCII di `12` hanno codici 49 e 50. Una scansione che somma i byte
parte da zero, passa a 49 dopo il primo carattere e termina con 99.
Salva il modulo in `somma.tale`. La funzione pubblica mantiene disponibile
anche il canale scalare.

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

Scrivi una sola `scansione` nel modulo principale, prima delle funzioni.
La funzione pubblica riceve due interi e ne restituisce uno. Su Apple Silicon
esamina il piano con `./talec somma.tale --scansione --piano`. Per verificare la somma
e produrre l’eseguibile del canale usa una cartella nuova in cui salvare il
binario.

```sh
cartella=$(mktemp -d)
./talec somma.tale --scansione -o "$cartella/somma"
```

## I nomi del ciclo

1. All’ingresso `primo` è il byte iniziale e `lunghezza` il numero di byte.
   Il programma valuta, nell’ordine, `direzione`, `inizio` e `iniziale`.
   La direzione rimane costante. Gli ultimi due valori inizializzano
   rispettivamente `indice` e `prefisso`.
2. Ogni volta che la guardia `mentre` è vera, l’indice deve indicare un byte
   leggibile. Il valore di `byte` è compreso fra 0 e 255. Il blocco facoltativo
   `accetta` può fermare il ciclo prima che consumi quel byte. In questo
   profilo `base` è la posizione di partenza e `primo` è il byte in quella
   posizione.
3. Il blocco `passo` calcola il nuovo prefisso. I blocchi `dimostra` lo
   indicano con `successivo`. L’indice avanza di una posizione.
4. All’uscita, `valore` e `stato` producono i due interi che la garanzia
   chiama `risultato` e `stato`. Con `accetta` puoi distinguere le due cause
   di arresto. Il valore logico `fermato` è vero quando la scansione
   rifiuta il byte, falso quando termina per la guardia.

La proprietà `conserva` deve valere all’inizio e dopo ciascun passo.
In `somma` l’indice conta i byte già letti. Ciascuno contribuisce al più 255,
perciò il prefisso resta fra zero e `indice * 255`. La misura `diminuisce`
conta i byte rimanenti. Deve restare non negativa e diminuire a ogni passo.

Le formule di prova usano interi matematici. I valori che il programma
calcola durante l’esecuzione devono rientrare nei 64 bit. Sostituisci
`<` con `<=` nella guardia. Al termine dei due byte di `12`, l’indice
vale 2. La nuova guardia consentirebbe di leggere un terzo byte e la verifica
fallisce.

Nel calcolo di `somma` indica con $L$ la lunghezza, con $i$ l’indice,
con $p$ il prefisso e con $b$ il byte corrente. Con la lunghezza massima il prefisso è al più
$65\,536\cdot255=16\,711\,680$. Per ogni passo ammesso $i<L$,
$0\le p\le255i$ e $0\le b\le255$ implicano
$0\le p+b\le255(i+1)\le255L$. Hai così anche la prova sui valori intermedi
della somma. La misura $L-i$ cala di uno quando si consuma il byte.
In `somma`, all’uscita la guardia è falsa. Quindi $i\ge L$, che insieme
all’invariante dà $i=L$. In una variante che ammetta il blocco `accetta`
un rifiuto a $i=L-1$ lascia invece un byte disponibile. In quel caso non puoi
usare $i=L$ per giustificare la clausola di uscita.

Ogni campo ammette 256 nodi. La guardia e l’accettazione condividono lo
stesso limite. Anche il passo e le dimostrazioni hanno un limite comune.

## Nomi e coordinate

Con `accetta` puoi dichiarare prima di `direzione` il dizionario `parole`
e poi le `coordinate`. Il dizionario ammette da 1 a 63 grafie distinte
formate da lettere ASCII e fino a 254 prefissi distinti non vuoti.
I codici partono da 1 e seguono l’ordine di dichiarazione. Per restituire
lo stato 3 la lettura deve cominciare da `base`.

I calcoli di `riga` e `colonna` vedono ciascuno il proprio contatore e il byte
corrente. Entrambi i contatori partono da 1 e si aggiornano anche sui
separatori. Il profilo del lettore apre una nuova riga a ogni LF e conta in
colonna gli scalari Unicode del testo in forma NFC. Dopo `à` e LF il
carattere successivo si trova alla riga 2, colonna 1.

## Il canale della scansione

Trasmetti ogni intero a partire dal byte meno significativo. Per una scansione
ordinaria invia la lunghezza su quattro byte, seguita da 1 a 65 536 byte
di dati. La risposta contiene due interi a 64 bit, prima il valore e poi lo
stato. Con `accetta` segue l’indice finale assoluto, anch’esso su 64 bit.

Per chiamare la funzione scalare invia una lunghezza pari a zero seguita da due
interi a 64 bit. Il primo deve essere positivo. La risposta riporta il valore
della funzione, zero per lo stato e zero per l’indice quando previsto.
Per terminare chiudi l’ingresso tra una richiesta e la successiva.

### Due richieste nello stesso processo

Con il binario `somma` appena compilato puoi controllare sia il ciclo
sia l’ingresso scalare. Invia la lunghezza 2 e i byte di `12`, poi la
lunghezza 0 e i parametri 7 e 2.

```sh
python3 -B - "$cartella/somma" <<'PY'
from struct import pack, unpack
from subprocess import run
from sys import argv

ciclo = pack("<I", 2) + b"12"
scalare = pack("<Iqq", 0, 7, 2)
p = run([argv[1]], input=ciclo + scalare, capture_output=True, check=True)
print(unpack("<4q", p.stdout))
PY
```

Ottieni `(99, 0, 7, 0)`. I primi due valori descrivono la somma e lo stato.
La funzione pubblica restituisce il primo parametro e lo stato vale zero.
Riduci i dati del ciclo a `b"1"` mantenendo il conteggio 2 e invia soltanto
`ciclo`. Alla chiusura del tubo manca il secondo byte. Il processo termina
con codice 65 e `check=True` segnala l’errore. Se inviassi anche `scalare`,
il protocollo consumerebbe il suo primo byte per completare il testo.

### Richieste su una vista

Per provare questi prefissi usa `compilatore/avvio.tale` con `--scansione`.
Le letture puntuali richiedono `accetta`. Gli intervalli compatti dipendono
anche dallo stato e dal valore che il profilo attribuisce a ogni grafia.
La lunghezza può variare da 1 a 65 536 byte e la posizione assoluta da
zero a 65 535. Scegli una base interna al documento caricato. Se per esempio hai
caricato 12 byte, la base 11 indica il dodicesimo byte. Con base 12 il lettore
segnala l’errore prima di accedere alla memoria.

| Prefisso del profilo esteso | Operazione |
| --- | --- |
| 65 536 + lunghezza | Conserva il testo allegato senza risposta. |
| 131 073 + base | Leggi dalla posizione indicata nella vista conservata. |
| 196 608 + lunghezza | Consegna un documento e ricevi gli intervalli del lettore. |
| 262 144 + lunghezza | Richiedi anche le coordinate se dichiarate. |

Le ultime due risposte iniziano con la lunghezza in byte del corpo.
Il lettore di avvio usa il formato compatto degli intervalli. Per consultare
la vista conservata scegli una base da zero a `lunghezza - 1`.

Una richiesta ordinaria invalida la vista. Per interrogarla dopo una richiesta
ordinaria devi caricarla di nuovo. Puoi osservare la differenza inviando gli
stessi due byte in due processi distinti.

1. Invia `12` con il prefisso 2. Ricevi `(12, 0, 2)`. Se adesso chiedi di leggere
   dalla base zero con `131073`, il processo termina con codice 65.
2. Avvia un altro processo e invia `12` con il prefisso `65538`, cioè 65 536 + 2.
   Il caricamento conserva i due byte senza produrre una risposta. La richiesta
   `131073` ora restituisce `(12, 0, 2)`.

## Risposta con coordinate

Se dichiari `coordinate`, il [lettore dei sorgenti](lettore.md) invia
`262144 + lunghezza` seguito dalla vista UTF-8. I primi quattro byte della
risposta indicano la lunghezza dell’intero corpo, comprese le coordinate.

Dopo ciascun record del [profilo a intervalli](scansione.md#risposta-per-intervalli)
trovi due interi senza segno di 16 bit. Il primo contiene `riga - 1` e il
secondo `colonna - 1`.

Se il segno è adiacente al numero decimale, una seconda coppia indica la
posizione della prima cifra. La coppia compare anche se il valore supera
l’intervallo rappresentabile.

Alla fine del corpo trovi sempre `riga` e `colonna` della prima posizione
dopo il testo. Questi due campi occupano 32 bit ciascuno e si contano da uno.
Per esempio, una vista con 65 536 LF produce la sola coppia finale (65 537, 1).
Resta disponibile il profilo senza posizioni.

Il lettore conta una colonna per ogni scalare Unicode del testo in forma NFC.
La tabulazione e CR occupano una colonna ciascuno. LF apre la riga successiva
alla colonna 1. La grafia `città` occupa sei byte in UTF-8. La grafia `citta`
seguita da U+0300 ne occupa sette. Dopo la normalizzazione entrambe contano
cinque scalari. Il carattere successivo è quindi alla colonna 6 in entrambi i
casi. Il [conteggio delle posizioni](obblighi.md#come-si-contano-righe-e-colonne)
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
Il compilatore segnala una barra isolata. Due barre aprono un commento
che finisce prima di LF o alla fine della vista. Gli spazi e i commenti
lasciano vuota la risposta. Un numero con segno adiacente occupa un solo
record. Il lettore espone alla grammatica anche il segno, così `a-2` conserva
la sottrazione e il limite inferiore resta rappresentabile.

Per una parola il primo campo supera il secondo. Ricava la lunghezza dal
dizionario. Se la parola inizia in una delle ultime 64 posizioni, sottrai
uno al secondo campo e dividi per 64. Il quoziente indica la distanza
dall’ultimo byte e il resto identifica la parola.

Il dizionario riconosce le parole intere. Con `se` seguito da uno spazio
ottieni il codice di `se`. Sostituisci lo spazio con `2` e ottieni l’intervallo
del nome libero `se2`.

Dopo una lettura il ciclo riparte dalla fine. Se il primo byte è respinto
avanza di uno. La [prova del blocco](obblighi.md#quanto-spazio-può-occupare-la-risposta)
limita i byte emessi e mantiene gli intervalli disgiunti. La vista resta
disponibile per una richiesta puntuale. Ad esempio, in `a2_b` la posizione 1
è una cifra interna. Il nucleo la respinge come inizio del nome e sa leggerla
come costante. Le [prove del canale](../../prove/test_intervalli.py)
confrontano le risposte collettive e quelle puntuali.

## Iterare una transizione

Con `--nastro` segui la visita di una cella alla volta. Il programma parte
dalla cella 0 con lo stato azzerato. Per ogni passo la funzione riceve lo
stato, la cella corrente e il numero di celle. Restituisce il nuovo stato,
gli indici `leggi` e `scrivi` e quattro interi da depositare.

Prova a seguire due passi consecutivi. Se `scrivi` e `leggi` valgono zero,
il primo passo aggiorna la cella 0 e il secondo legge il valore appena scritto.
Con `scrivi = -1` e `leggi = 0` il secondo passo ritrova invece il valore
originale. Con `scrivi = 0` e `leggi = -1` il processo restituisce il nastro
subito dopo la scrittura.

Per preparare la richiesta consulta il [formato del nastro](canali.md#come-si-controlla-un-nastro).
Vi trovi la dimensione dello stato, i limiti sul numero di celle e l’ordine
dei byte.

Una richiesta troncata, un accesso fuori dai limiti o il superamento di
2²⁸ passi producono il codice 65. Per esaminare la transizione di decodifica
esegui `./talec compilatore/utf8.tale --nastro --piano`. Per scegliere la
destinazione vedi il [comando](comando.md).
