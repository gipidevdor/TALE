<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il comando talec

Avvia `./talec` senza argomenti per aprire la [sessione](sessione.md).
Se indichi un file sorgente, `talec` verifica il contratto e poi interpreta
i dati in ingresso. Puoi anche chiedergli di fermarsi dopo la verifica,
di esportare gli obblighi o di produrre un eseguibile.

## Forme di invocazione

```text
./talec
./talec --aiuto
./talec FILE.tale [modo] [--continuo | --lotto FILE] [--scansione | --nastro]
```

Per aprire la guida puoi usare anche `-h` o `--help`. Se indichi un file,
scegli una sola delle modalità elencate nella tabella. Scrivi per esteso
i nomi delle opzioni.

| Modo | Risultato |
| --- | --- |
| `--interpreta` | Verifica e interpreta. È la scelta implicita con un sorgente. |
| `--verifica` | Controlla il programma e termina prima di leggere dati. |
| `--obblighi FILE` | Salva gli obblighi verificati in SMT-LIB. |
| `--piano` | Stampa il piano di esecuzione e le formule sul codice generato. |
| `--compila` | Produce l’eseguibile accanto al sorgente, oppure esegue un lotto nativo. |
| `-o FILE` | Compila scegliendo la destinazione del binario. |

Il compilatore cerca un [modulo](funzioni.md) a partire dalla cartella del
sorgente che lo importa. Risolve invece i percorsi relativi indicati sulla
riga di comando a partire dalla cartella in cui avvii `talec`.

## Verificare un sorgente, esaminare le formule e creare un eseguibile

```sh
mkdir -p build
./talec esempi/massimo.tale --verifica
./talec esempi/massimo.tale --obblighi build/massimo.smt2
z3 -smt2 build/massimo.smt2
```

Dopo la creazione della cartella `build`, il comando con `--verifica`
controlla il contratto di `massimo`. Con `--obblighi` salvi le formule
in un file che puoi sottoporre di nuovo a Z3 con l’ultimo comando.

Su Apple Silicon puoi controllare anche il piano di macchina, compilare la
funzione e avviare il programma.

```sh
./talec esempi/massimo.tale --piano | z3 -in -smt2
./talec esempi/massimo.tale -o build/massimo &&
    ./build/massimo 3 7
```

L’ultimo comando confronta 3 e 7 e stampa 7. Il capitolo sulla
[verifica](verifica.md) distingue le garanzie logiche, il riscontro
delle istruzioni e la firma locale.

Scegli per l’eseguibile un percorso distinto da quello dei sorgenti.
La shell esegue il comando dopo `&&` soltanto se il compilatore esce con
codice zero. Prima di un avvio separato controlla il codice del compilatore. Se la nuova
compilazione fallisce, sul disco può esserci ancora l’eseguibile precedente.

## Ricompilare dopo una modifica

```sh
mkdir -p build
cp esempi/gradino.tale build/scelta.tale
./talec build/scelta.tale -o build/scelta --continuo
```

La prima compilazione parte subito. Per provare una modifica,
nel primo `se` cambia la soglia da 6 a 5
e salva il file. Premi Invio nel terminale in cui hai avviato `talec`.
Il compilatore rilegge il sorgente e trova un controesempio per l’ingresso 5.

Apri un secondo terminale nella stessa cartella ed esegui `./build/scelta 5`.
Ottieni ancora 0 perché il programma firmato prima della modifica è rimasto
al suo posto. Ripristina la soglia 6, salva, premi Invio nel primo terminale
e chiudi la sessione con Ctrl+D.

Usa `--continuo` con `--compila` oppure `-o`. A ogni nuova compilazione
`talec` riutilizza i processi e i risultati ancora validi. La verifica
da sola, l’interpretazione, l’esportazione e l’esecuzione di lotti richiedono
invocazioni separate.

## Scegliere l’ingresso

Puoi aggiungere `--lotto FILE` quando lasci implicita l’interpretazione,
quando scrivi `--interpreta` oppure quando scegli `--compila`. Puoi fornire
fino a 64 lotti della stessa lunghezza. Per leggere uno dei lotti
dall’ingresso standard scrivi `-` al posto del nome del file, una sola volta.
Il capitolo sull’[esecuzione](esecuzione.md) spiega come preparare le righe
e che cosa succede se una di esse contiene un errore.

I [canali binari](scansione.md) hanno due profili alternativi. Usa
`--scansione` per leggere byte e `--nastro` per elaborare celle. Per produrre
l’eseguibile di uno dei due canali scegli `--compila` o `-o` e ometti i lotti.
Per esaminare il piano usa `--piano`.

Con `--scansione` puoi anche verificare il modulo con `--verifica` oppure
esportarne gli obblighi con `--obblighi FILE`. Con `--nastro` le sole scelte
ammesse sono `--compila`, `-o` e `--piano`.

## Interpretare gli esiti

Prima di riprovare, individua il processo che ha restituito il codice.
In una riga di comando con una sola invocazione puoi leggere il codice
scrivendo `echo "$?"` subito dopo il comando.

| Processo | Codice | Che cosa è successo | Dove intervenire |
| --- | --- | --- | --- |
| `talec` | 0 | L’operazione richiesta è riuscita. | Leggi il valore, il piano o il file prodotto dalla modalità scelta. |
| `talec` | 1 | Le opzioni sono compatibili, ma l’operazione è fallita. | Controlla il percorso del file, la diagnosi sul contratto o i dati del lotto. |
| `talec` | 2 | La riga di comando è incompleta o combina opzioni incompatibili. | Consulta `./talec --aiuto`. |
| Eseguibile autonomo | 65 | I dati violano il formato o il dominio della funzione. | Controlla gli argomenti e gli estremi inclusi nella firma. |

### Distinguere le opzioni dai dati

Prova due invocazioni che falliscono prima di stampare un risultato.

```sh
./talec esempi/massimo.tale --verifica --lotto -
echo "$?"
./talec esempi/massimo.tale --lotto - --lotto -
echo "$?"
```

La prima termina con 2. La verifica da sola si ferma prima di leggere gli
ingressi e quindi esclude un lotto. La seconda termina con 1. La modalità
ammette più lotti, ma il programma trova due volte il nome `-` e rifiuta
la richiesta. Una sola occorrenza permette di eseguire il calcolo.

```sh
printf '3 7\n' | ./talec esempi/massimo.tale --lotto -
```

Ottieni 7 e il comando termina con 0. Su Apple Silicon puoi riprodurre
anche il [codice 65](esecuzione.md) compilando `quadrato` e passando −1
all’eseguibile.

Per distinguere un dominio vuoto da un obbligo rimasto aperto consulta
[la lettura della risposta](verifica.md). Se il messaggio indica una riga di
un lotto, ripeti il calcolo su quella sola riga. Dopo la correzione riprova
l’intero lotto.
