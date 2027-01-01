<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il comando talec

Avvia `./talec` senza argomenti per la [sessione](sessione.md). Passa un sorgente per verificare il contratto e interpretare i dati. Aggiungi un’opzione per scegliere una diversa uscita.

## Forme di invocazione

```text
./talec
./talec --aiuto
./talec FILE.tale [modo] [--continuo | --lotto FILE] [--scansione | --nastro]
```

Puoi scrivere `-h` o `--help` per ottenere la stessa guida. Scegli un solo modo nella tabella. Scrivi i nomi delle opzioni per esteso.

| Modo | Risultato |
| --- | --- |
| `--interpreta` | Verifica e interpreta. È la scelta implicita con un sorgente. |
| `--verifica` | Controlla il programma e termina prima di leggere dati. |
| `--obblighi FILE` | Salva gli obblighi verificati in SMT-LIB. |
| `--piano` | Stampa il piano di esecuzione e le formule sul codice generato. |
| `--compila` | Produce il binario accanto al sorgente, oppure esegue un lotto nativo. |
| `-o FILE` | Compila scegliendo la destinazione del binario. |

Il percorso di un [modulo](funzioni.md) dipende dal sorgente che lo usa. I percorsi passati sulla riga di comando dipendono dalla cartella corrente.

## Tre uscite per lo stesso file

```sh
mkdir -p build
./talec esempi/massimo.tale --verifica
./talec esempi/massimo.tale --obblighi build/massimo.smt2
z3 -smt2 build/massimo.smt2
```

Per ripetere il controllo del piano su Apple Silicon e avviare il programma:

```sh
./talec esempi/massimo.tale --piano | z3 -in -smt2
./talec esempi/massimo.tale -o build/massimo
./build/massimo 3 7
```

La terza riga stampa 7. Leggi nella [verifica](verifica.md) la distinzione tra garanzie logiche, istruzioni ricontrollate e firma locale. Usa un percorso di uscita separato dai sorgenti. Controlla il codice di uscita prima di avviare il file, perché dopo un rifiuto puoi ancora trovare la versione precedente.

## Compilare a ogni salvataggio

```sh
mkdir -p build
cp esempi/gradino.tale build/scelta.tale
./talec build/scelta.tale -o build/scelta --continuo
```

La prima compilazione parte subito. Salva il file con la soglia 5 al posto di 6 nel primo `se` e premi Invio nel terminale. Il controesempio indica l’ingresso 5. Con un altro terminale prova `./build/scelta 5`: la versione firmata prima della modifica restituisce ancora 0. Ripristina la soglia 6, premi Invio e termina con Ctrl+D.

Con `--continuo` puoi usare `--compila` o `-o`. Il compilatore riusa processi e risultati validi fra un invio e l’altro. Le modalità di sola verifica, interpretazione, esportazione e lotto escludono questo ciclo.

## Scegliere l’ingresso

`--lotto FILE` si usa per l’interpretazione implicita, con `--interpreta` o insieme a `--compila`. Scrivi `-` per l’ingresso ordinario una sola volta. Puoi indicare fino a 64 lotti della stessa lunghezza. L’[esecuzione](esecuzione.md) precisa il formato di ogni riga e il comportamento su errore.

`--scansione` e `--nastro` sono alternativi. Per generare un canale scegli `--compila` o `-o` e ometti i lotti. Usa `--piano` per ispezionarlo. Con `--scansione` puoi anche scegliere `--verifica` o `--obblighi FILE` per controllare un modulo che dichiara una scansione. Con `--nastro` sono ammessi solo `--compila`, `-o` e `--piano`. I due profili usano i [canali binari](scansione.md) per leggere byte o celle.

## Interpretare gli esiti

| Codice | Dove guardare |
| --- | --- |
| 0 | Controlla il risultato o il file richiesto dal modo scelto. |
| 1 | Leggi la diagnosi del comando, il punto del sorgente e l’eventuale controesempio. |
| 2 | Controlla la combinazione delle opzioni e la presenza del sorgente. |
| 65 | Nell’eseguibile autonomo controlla forma dei dati, limiti e dominio. |

Per distinguere un dominio vuoto da un obbligo inconcluso consulta [la lettura della risposta](verifica.md). Se il messaggio indica una riga di un lotto ripeti solo quella riga, poi riprova il lotto intero.
