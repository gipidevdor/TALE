<!-- SPDX-License-Identifier: Apache-2.0 -->

# Esecuzione, ingressi e lotti

Una riga di testo descrive una chiamata alla funzione pubblica oppure una
posizione di una sequenza. Se affidi le righe a `talec`, il comando raccoglie
i risultati dell’intero invio prima di pubblicarli. Se avvii direttamente
l’eseguibile, il formato dei dati e il momento in cui puoi leggere la risposta
dipendono dalla firma della funzione.

## Eseguire una serie di chiamate

Dalla radice del progetto prova tre coppie, inclusa la parità.

```sh
printf '5 2\n-8 -3\n7 7\n' | ./talec esempi/massimo.tale
```

Il comando controlla il modulo, interpreta la funzione e stampa 5, −3 e 7 su
tre righe. Le forme `./talec esempi/massimo.tale --lotto -` e
`./talec esempi/massimo.tale --interpreta --lotto -` leggono gli stessi dati.
Se li digiti al terminale, premi Ctrl+D all’inizio di una riga per segnalare
la fine dell’invio. Per ottenere una risposta dopo ogni espressione usa la
[sessione](sessione.md).

| Forma dopo il percorso del sorgente | Effetto |
| --- | --- |
| `--verifica` | Verifica i contratti senza leggere dati |
| `--lotto dati.txt` | Interpreta le righe del file |
| `--lotto - --lotto dati.txt` | Legge prima l’ingresso ordinario e poi il file |
| `--compila --lotto -` | Esegue il lotto tramite un programma nativo temporaneo |
| `--compila` | Scrive il programma accanto al sorgente togliendo il suffisso `.tale` |
| `-o build/calcolo` | Pubblica l’eseguibile al percorso scelto |
| `--continuo -o build/calcolo` | Ricompila all’avvio e a ogni Invio fino a Ctrl+D |

Puoi indicare fino a 64 lotti con lo stesso numero di righe. Usa `-` una sola
volta per leggere un lotto dall’ingresso ordinario. I risultati del primo
lotto precedono quelli del secondo e così via. All’interno di ciascun lotto
le righe mantengono il proprio ordine. Fra due lotti non compaiono separatori
aggiuntivi.

Un file di zero byte contiene zero chiamate e produce zero risposte. Un file
che contiene soltanto un carattere di fine riga presenta invece una riga
vuota, quindi una chiamata incompleta.

## Tradurre la firma in colonne

**Implementazione documentata.** Qui descriviamo il canale della 0.1.0.
La [codifica di R1](edizione.md#come-si-legge-un-intero-di-precisione-arbitraria)
è una proposta per un canale distinto. Sull’ingresso a 64 bit la parola
`9223372036854775808` viene rifiutata ancora prima del contratto.

Leggi la tabella con la [notazione del compilatore](specifica.md#valori-e-rappresentazioni-nella-0-1-0).
Per vedere come un valore composto diventa una riga di testo, tieni aperto
il sorgente di [`esito`](../../esempi/esito.tale).

Ogni parola rappresenta un intero con segno a 64 bit. Scrivilo in cifre
decimali, precedute dal segno meno se il valore è negativo. Gli estremi
ammessi sono −9223372036854775808 e 9223372036854775807. Nel formato a
larghezza fissa puoi separare i campi con uno o più spazi o tabulazioni.
Ometti il segno `+`, i separatori delle migliaia e i nomi dei costruttori.

| Dato | Parole nell’ordine di lettura |
| --- | --- |
| `Intero` | Una parola con il valore |
| `Logico` | `0` per `falso`, `1` per `vero` |
| Struttura | I campi nell’ordine della dichiarazione, anche se il costruttore li elenca diversamente |
| Variante fissa | Indice del caso da zero, poi i dati di tutti i casi in ordine. Ogni parola inattiva vale zero |
| Valore annidato | Ripeti la regola per ogni campo o alternativa |
| `Sequenza di Intero` | Una colonna di interi. La riga riunisce i parametri della stessa posizione |
| Lista o albero dinamico | Usa il formato a lunghezza variabile di [Liste e alberi](alberi.md) |

Il risultato occupa una riga con uno spazio fra le parole. In `esito`
un sensore misura un intero fra −100 e 100 e dichiara con un logico se è acceso.
Il risultato distingue `Valore(Intero)` da `Assente`.

```sh
printf '0 1\n0 0\n-3 1\n' | ./talec esempi/esito.tale
```

```text
0 0
1 0
0 -3
```

Nella prima risposta `0 0` il primo zero seleziona `Valore` e il secondo è il
dato misurato. Nella seconda risposta `1 0` il primo campo seleziona `Assente`.
In questo caso il campo di `Valore` è inattivo e deve contenere zero.

Il controllo della rappresentazione precede quello del dominio. Con `0 2`
il secondo campo non codifica un valore logico. Con `101 1` i campi hanno
entrambi un formato valido, ma 101 supera il massimo ammesso per la misura.

## Rifiutare l’intero invio

```sh
printf '12 7\n-2 0\n' | ./talec esempi/sequenza.tale
printf '12 7\n501 0\n' | ./talec esempi/sequenza.tale
```

Il primo lotto produce 20 e 0. Nel secondo la riga 2 supera il limite di
500 per il segnale. `talec` termina con codice 1, indica lotto e riga sul
flusso di errore e lascia vuota l’uscita ordinaria. Trattiene anche il
risultato 20 della prima riga e i risultati degli eventuali altri file
dello stesso invio.

Con `> risultati.txt` separi i dati dai tempi e dalle diagnosi. La shell
svuota il file di destinazione prima di avviare il comando. Se vuoi conservare
i risultati dell’invio precedente, scegli un nuovo percorso.

## Calcolare la dimensione ammessa

Se la firma ha larghezza fissa, conta le parole necessarie per una chiamata.
Indica con `n` quelle in ingresso e con `m` quelle in uscita. Un singolo valore
occupa fino a 128 parole e tutti i parametri insieme fino a 256. Ogni riga
di testo può contenere fino a `max(256, 22 × n)` byte, compreso l’eventuale
carattere di fine riga.

Per il trasferimento interno conta otto byte per parola. Il percorso scalare
riserva almeno due parole in ingresso. Se c’è un solo parametro, il comando
aggiunge da sé lo zero di riempimento. Le firme composte occupano le parole
previste dai tipi.

Somma le righe di tutti i lotti. L’invio deve rispettare contemporaneamente
i tre limiti seguenti.

- Al massimo 1 048 576 righe.
- Al massimo 16 MiB di dati binari in ingresso.
- Al massimo 16 MiB di dati binari in uscita.

Per $m$ parole di uscita e $n$ parole di ingresso a larghezza fissa, con
$n,m>0$ il limite complessivo di righe è dunque

$$
\min\left(2^{20},
\left\lfloor\frac{2^{24}}{8\max(2,n)}\right\rfloor,
\left\lfloor\frac{2^{24}}{8m}\right\rfloor\right).
$$

Per un ingresso e un’uscita scalari si raggiunge il massimo di righe.
Con la riga successiva si supera di 16 byte anche il limite di ingresso.
Con 256 parole in ingresso per riga servono 256 × 8 = 2048 byte per chiamata.
Dividendo 16 MiB per 2048 ottieni al massimo 8192 righe. Con una sola parola
in ingresso e 128 in uscita è il risultato a fissare il limite. Ogni risposta
occupa 1024 byte, quindi puoi inviare fino a 16 384 righe.

Per le varianti dinamiche il limite si applica al testo. I lotti insieme
possono occupare fino a 16 MiB di testo e contenere fino a 1 048 576 righe.

## Produrre ed eseguire un binario decimale

Su macOS con Apple Silicon servono gli strumenti da riga di comando di Xcode
e `/usr/bin/codesign`. Usa una cartella privata e avvia il file appena
generato soltanto se la compilazione è riuscita.

```sh
cartella=$(mktemp -d)
./talec esempi/massimo.tale -o "$cartella/massimo" &&
    "$cartella/massimo" 5 2
```

Sulla riga di comando passa ogni parola come argomento separato. Per la firma
decimale puoi anche omettere tutti gli argomenti e fornire una riga di dati
sull’ingresso ordinario. In questo caso separa le parole con un solo spazio
e termina la riga andando a capo. Per più chiamate nello stesso invio usa
`--lotto` sul sorgente. Il programma decimale `massimo` legge una sola
coppia e termina. Se gli passi due righe `5 2` e `6 4`, vedrai solo 5.
Puoi anche terminare la seconda parola con la fine del file.

```sh
printf '5 2\n' | "$cartella/massimo"
```

Entrambi i modi di eseguire `massimo` restituiscono 5. Per vedere come
l’eseguibile rifiuta un ingresso fuori dominio passa −1 a `quadrato`.

```sh
./talec esempi/quadrato.tale -o "$cartella/quadrato" &&
    "$cartella/quadrato" -1
echo "$?"
```

Dopo il rifiuto leggi la diagnosi sul flusso di errore e `65` dopo `echo`.
Puoi ripetere l’esperimento con 3037000499 e 3037000500. Il primo valore
produce 9223372030926249001. Il secondo viola il requisito di `quadrato`
prima della moltiplicazione.
Questo codice vale anche per una parola troncata, un numero fuori limite o
un numero errato di argomenti. Quando esegui il lotto tramite `talec`, il comando
segnala il rifiuto con il proprio codice 1. Se la compilazione fallisce
prima dell’avvio, `echo "$?"` mostra il codice di `talec`. Prima di usare i risultati
controlla sia il codice di uscita del processo sia il numero di risposte
ricevute.

La [verifica](verifica.md) precede generazione, riscontro dei byte, firma
locale e controllo della firma. Il programma viene pubblicato solo dopo
questi passaggi. Se ricompili una destinazione già esistente e la nuova
verifica fallisce, il binario precedente può essere ancora eseguibile.

## Scegliere il percorso nativo per un lotto

```sh
printf '12 7\n-2 0\n' | ./talec esempi/sequenza.tale --compila --lotto -
printf '42 2\n' | ./talec esempi/consegna.tale --compila --lotto -
```

Il primo comando restituisce 20 e 0, il secondo `0 42 0 0`. I tempi compaiono
sul flusso di errore. La CPU controlla che i dati rientrino nel dominio prima
di scegliere un eventuale percorso parallelo. Per le [sequenze](scansione.md)
che lo consentono, il comando confronta le unità disponibili sui dati forniti.
Ogni trasformazione vettoriale o affidata a un acceleratore deve conservare
i valori, le scelte dei rami e i limiti.

Le firme composte usano la CPU. Per le liste, gli alberi dinamici e le
[chiamate sospese](ricorsione.md) il comando avvia un processo per riga.
La misura di terminazione garantisce che il calcolo avanzi verso la fine.
Per ottenere anche la riserva privata occorre memoria disponibile.

### Una riga, tre lettori

Se vuoi parlare con un processo persistente, parti dal [canale dei
lotti](canali.md) e usa il formato binario della firma. Per interpretare
l’esempio seguente con il comando, resta invece sul canale di testo.

```sh
printf '5\t2\n' | ./talec esempi/residuo.tale --interpreta --lotto -
printf '5 2' | ./talec esempi/residuo.tale --interpreta --lotto -
```

Entrambi i comandi stampano 3. Nel primo il lettore di lotti accetta una
tabulazione fra i campi. Nel secondo riconosce l’ultima parola alla fine
del file. Ripeti i due invii sull’ingresso ordinario del binario decimale
della 0.1.0. Il primo fallisce per la tabulazione, il secondo restituisce 3.
Il [decimale R1](edizione.md#come-si-legge-un-intero-di-precisione-arbitraria)
richiede sia lo spazio singolo sia LF e respinge entrambe le grafie.
Scrivi `5 2` con un solo spazio e aggiungi LF. Ora la stessa riga vale
su tutti e tre i percorsi.

## Comunicare con una sequenza compilata

Con `-o` ottieni un eseguibile ARM64 che può elaborare più richieste nello
stesso processo. Per continuare a inviare testo usa `talec --compila --lotto -`
indicando il percorso del sorgente. Se avvii l’eseguibile direttamente, usa
il [canale binario del lotto](canali.md#come-si-trasmette-un-lotto).
Scrivi ciascun intero a partire dal byte meno significativo.

1. Invia il numero di righe come intero senza segno a 32 bit. Zero lascia il
   processo in attesa. Chiudi l’ingresso fra richieste per terminare.
2. Scrivi una coppia di interi con segno a 64 bit per riga del profilo
   scalare ordinario. Per una sola colonna scrivi zero nella seconda.
3. Leggi un intero con segno a 64 bit per riga, senza intestazione, nello
   stesso ordine. Completa la lettura prima di riutilizzare i risultati.

Per la prima richiesta dell’esempio invia 2 come conteggio e poi le quattro
parole 12, 7, −2 e 0. La risposta occupa 16 byte, otto per ciascun risultato.

Per grandi invii gestisci la lettura e la scrittura insieme. Il processo può
iniziare a rispondere mentre sta ancora ricevendo i dati. Un errore successivo
invalida anche le risposte già ricevute per quella richiesta. Se il canale si
interrompe avvia un nuovo processo.

Prova un messaggio breve con Python. Il prefisso `<` seleziona l’ordine dei
byte, `I` il conteggio e `q` una parola con segno. La conclusione dell’invio
chiude l’ingresso e permette di controllare l’esito del processo.

```sh
./talec esempi/sequenza.tale -o "$cartella/sequenza" &&
python3 -B - "$cartella/sequenza" <<'PY'
import struct
import subprocess
import sys

richiesta = struct.pack("<I4q", 2, 12, 7, -2, 0)
processo = subprocess.run([sys.argv[1]], input=richiesta, capture_output=True, check=True)
print(struct.unpack("<2q", processo.stdout))
PY
```

La risposta è `(20, 0)`. I profili [scansione e nastro](scansione.md)
usano protocolli propri. Consulta il [riferimento del comando](comando.md)
per le combinazioni ammesse.
