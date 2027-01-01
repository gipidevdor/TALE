<!-- SPDX-License-Identifier: Apache-2.0 -->

# Esecuzione, ingressi e lotti

Una riga di testo descrive una chiamata alla funzione pubblica o una
posizione di una sequenza. Scegli chi legge le righe. `talec` raccoglie
un intero invio prima di pubblicare i risultati. Un eseguibile autonomo
segue il protocollo della sua firma.

## Eseguire una serie di chiamate

Dalla radice del progetto prova tre coppie, inclusa la parità.

```sh
printf '5 2\n-8 -3\n7 7\n' | ./talec esempi/massimo.tale
```

Il comando controlla il modulo, interpreta la funzione e stampa 5, −3 e 7
su tre righe. Puoi scrivere anche `./talec esempi/massimo.tale --lotto -`
oppure `./talec esempi/massimo.tale --interpreta --lotto -`. Al terminale
termina i dati con Ctrl+D all’inizio di una riga. Per ottenere una risposta
dopo ogni espressione usa la [sessione](sessione.md).

| Forma dopo il percorso del sorgente | Effetto |
| --- | --- |
| `--verifica` | Verifica i contratti senza leggere dati |
| `--lotto dati.txt` | Interpreta le righe del file |
| `--lotto - --lotto dati.txt` | Legge prima l’ingresso ordinario e poi il file |
| `--compila --lotto -` | Esegue il lotto tramite un programma nativo temporaneo |
| `--compila` | Scrive il programma accanto al sorgente togliendo il suffisso `.tale` |
| `-o build/calcolo` | Pubblica l’eseguibile al percorso scelto |
| `--continuo -o build/calcolo` | Ricompila all’avvio e a ogni Invio fino a Ctrl+D |

Indica fino a 64 lotti, una sola volta `-`. I file devono avere lo stesso
numero di righe. Le risposte seguono l’ordine dei lotti e delle righe, senza
separatori aggiuntivi. L’ingresso vuoto produce zero risposte. Una riga
vuota conta come chiamata incompleta.

## Tradurre la firma in colonne

Una parola contiene un intero con segno a 64 bit. Scrivi cifre decimali
con eventuale meno iniziale, da −9223372036854775808 a 9223372036854775807.
Nel formato a larghezza fissa puoi usare più spazi o tabulazioni fra i
campi. Evita `+`, separatori delle migliaia e nomi dei costruttori.

| Dato | Parole nell’ordine di lettura |
| --- | --- |
| `Intero` | Una parola con il valore |
| `Logico` | `0` per `falso`, `1` per `vero` |
| Struttura | I campi nell’ordine della dichiarazione, anche se il costruttore li elenca diversamente |
| Variante fissa | Indice del caso da zero, poi i dati di tutti i casi in ordine. Ogni parola inattiva vale zero |
| Valore annidato | Ripeti la regola per ogni campo o alternativa |
| `Sequenza di Intero` | Una colonna di interi. La riga riunisce i parametri della stessa posizione |
| Lista o albero dinamico | Usa il formato a lunghezza variabile di [Liste e alberi](alberi.md) |

Il risultato occupa una riga con uno spazio fra le parole. In `esempi/esito.tale`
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

Nella prima risposta lo zero è un dato. Nella seconda azzera il campo
inattivo. `0 2` non rappresenta una misura perché il secondo campo è
logico. `101 1` rappresenta una misura ma viola il requisito. Un controllo
della rappresentazione precede il calcolo sul dominio ammesso.

## Rifiutare l’intero invio

```sh
printf '12 7\n-2 0\n' | ./talec esempi/sequenza.tale
printf '12 7\n501 0\n' | ./talec esempi/sequenza.tale
```

Il primo lotto scrive 20 e 0. Nel secondo la riga 2 supera il limite di
500 per il segnale. `talec` restituisce codice 1, indica lotto e riga sul
flusso di errore e lascia vuota l’uscita ordinaria. Anche il 20 già calcolabile
rimane privato. Questa regola si estende agli altri file dello stesso invio.
Usa `> risultati.txt` per tenere separati i dati dai tempi e dalle diagnosi.
La shell tronca il file di uscita prima di avviare il comando. Per conservare
un risultato precedente scrivi su un percorso nuovo.

## Calcolare la dimensione ammessa

Per una firma fissa conta n parole in ingresso e m parole in uscita.
Un singolo valore occupa fino a 128 parole e tutti i parametri insieme
fino a 256. Ogni riga testuale ammette il maggiore fra 256 e 22 × n byte,
incluso l’eventuale fine riga.

La forma binaria interna usa otto byte per parola. Il percorso scalare
riserva almeno due parole in ingresso anche per un solo parametro. Il
comando provvede da sé allo zero di riempimento. Le firme composte usano
le parole previste dai tipi. Per calcolare quante righe inviare somma
tutti i lotti e applica insieme i tre limiti.

- Al massimo 1 048 576 righe.
- Al massimo 16 MiB di dati binari in ingresso.
- Al massimo 16 MiB di dati binari in uscita.

Con 256 parole per riga servono 2048 byte per chiamata. Il massimo diventa
8192 righe. Con un ingresso e un risultato da 128 parole è l’uscita a limitare
il totale a 16 384 righe. Le varianti dinamiche usano un altro conteggio,
16 MiB complessivi di testo e 1 048 576 righe.

## Produrre ed eseguire un binario decimale

Su macOS con Apple Silicon servono gli strumenti da riga di comando di Xcode
e `/usr/bin/codesign`. Usa una cartella privata e avvia il file appena
generato soltanto se la compilazione è riuscita.

```sh
cartella=$(mktemp -d)
./talec esempi/massimo.tale -o "$cartella/massimo" &&
    "$cartella/massimo" 5 2
```

Ogni parola è un argomento separato. Per la firma decimale puoi anche
omettere tutti gli argomenti e scrivere i dati sull’ingresso ordinario.
Usa un singolo spazio fra le parole e termina la riga con un ritorno a capo.
Per più chiamate nello stesso invio usa `--lotto` sul sorgente.

```sh
printf '5 2\n' | "$cartella/massimo"
```

In entrambi i casi attendi 5. All’eseguibile di `quadrato` passa −1 per
controllare il rifiuto del dominio.

```sh
./talec esempi/quadrato.tale -o "$cartella/quadrato" &&
    "$cartella/quadrato" -1
echo "$?"
```

Dopo un avvio riuscito il processo che rifiuta il dato termina con codice 65.
Anche una parola troncata, un numero fuori limite e un conteggio errato di
argomenti causano il rifiuto. Il comando `talec` in modalità lotto riferisce
il proprio codice di errore 1. Un consumatore deve verificare sia lo stato
del processo sia il numero di risposte ricevute.

La [verifica](verifica.md) precede generazione, riscontro dei byte, firma
locale e controllo della firma. Il programma viene pubblicato solo dopo
questi passaggi. Se ricompili una destinazione già esistente e la nuova
verifica fallisce, il binario precedente può essere ancora eseguibile.

## Scegliere il percorso nativo per un lotto

```sh
printf '12 7\n-2 0\n' | ./talec esempi/sequenza.tale --compila --lotto -
printf '42 2\n' | ./talec esempi/consegna.tale --compila --lotto -
```

Attendi 20 e 0 dal primo, `0 42 0 0` dal secondo. Le note sui tempi
passano sul flusso di errore. La CPU controlla il dominio prima della
selezione di eventuali percorsi paralleli. Per le [sequenze](scansione.md)
ammissibili il comando confronta le unità disponibili sui dati forniti.
Le trasformazioni vettoriali o su acceleratore devono conservare valori,
rami e limiti. Una firma composta usa la CPU. Le liste, gli alberi dinamici
e le [chiamate sospese](ricorsione.md) eseguono un processo per riga.
La riserva privata richiede memoria disponibile anche quando la misura
di terminazione è dimostrata.

## Comunicare con una sequenza compilata

Con `-o` su una sequenza ottieni un processo persistente ARM64. Per inviare
testo continua a usare `talec --compila --lotto -` col percorso del sorgente.
Per pilotare direttamente il processo prepara messaggi binari in ordine
dal byte meno significativo.

1. Invia il numero di righe come intero senza segno a 32 bit. Zero lascia il
   processo in attesa. Chiudi l’ingresso fra richieste per terminare.
2. Scrivi una coppia di interi con segno a 64 bit per riga del profilo
   scalare ordinario. Per una sola colonna scrivi zero nella seconda.
3. Leggi un intero con segno a 64 bit per riga, senza intestazione, nello
   stesso ordine. Completa la lettura prima di riutilizzare i risultati.

Per la prima richiesta dell’esempio il conteggio è 2, le quattro parole sono
12, 7, −2 e 0. Attendi 16 byte di risposta. Per grandi invii gestisci lettura
e scrittura insieme perché il processo può iniziare a rispondere prima di
ricevere l’intero blocco. Un errore successivo invalida anche il prefisso
già ricevuto. Dopo un canale interrotto apri un nuovo processo.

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
