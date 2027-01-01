<!-- SPDX-License-Identifier: Apache-2.0 -->

# La sessione interattiva

Per confrontare due formule bastano tre righe. Avvia `./talec`, scrivi dopo `tale>` e premi Invio. I numeri sotto le espressioni sono le risposte.

```text
tale> sia lato = 3
3
tale> 2 * lato + 1
7
tale> 2 * (lato + 1)
8
```

## Dare un nome al risultato

Il legame `sia` conserva il valore. Scrivendo `sia doppio = 2 * lato` ottieni 6 e puoi valutare `doppio == 6`. La risposta è `vero`. Il nome resta occupato fino all’azzeramento o all’uscita. Una `costante` può anche servire nella dichiarazione di una funzione.

Il prompt `...` indica che la forma iniziata deve continuare. Incolla una funzione completa con [contratto](contratti.md), chiudi l’ultima graffa e inviala. Il nome diventa disponibile dopo la verifica. Un errore lascia disponibili le definizioni già accettate. Invia una sola dichiarazione alla volta. Ogni istruzione può occupare fino a 65 536 byte e la sessione accetta fino a 16 funzioni, comprese le private caricate da file.

## Caricare un modulo

```text
tale> :carica esempi/area.tale
Puoi chiamare area(misura), quadrato(lato).
tale> area(4)
16
tale> quadrato(12)
144
```

Prova `area(101)` e subito dopo `area(5)`. Il requisito respinge la prima chiamata. La seconda restituisce 25. Quando modifichi il sorgente usa `:azzera` e ricaricalo.

Il percorso parte dalla cartella in cui hai avviato il comando. Sono ammessi percorsi assoluti, il prefisso `~/` e le virgolette per nomi con spazi. La sessione controlla l’intero modulo, comprese le dipendenze. Puoi chiamare le funzioni scalari del file, pubbliche e private. I nomi importati con `usa` restano interni. Se un nome è occupato, l’intero caricamento fallisce. Per sequenze e dati composti usa il [lotto](esecuzione.md).

## Comandi e cronologia

| Comando | Effetto |
| --- | --- |
| `:aiuto` | Elenca le operazioni disponibili. |
| `:carica FILE.tale` | Verifica il file e aggiunge le sue funzioni richiamabili. |
| `:azzera` | Libera nomi, costanti e funzioni. |
| `:esci` oppure Ctrl+D | Termina la sessione. |

Con Tab completi il nome in corso. Usa ↑ e ↓ per richiamare e modificare una voce. Il terminale crea `~/.talec_cronologia` con permessi `0600` e vi registra una voce per blocco. Se il file personale è inaccessibile, puoi ancora scorrere i comandi della sessione corrente. Ogni nuova sessione inizia con i nomi liberi. Per ricreare un legame, richiama la dichiarazione e premi Invio.

## Usare un tubo

```sh
printf 'sia lato = 3\nlato * lato\n' | ./talec
```

Ottieni 3 e 9 su righe diverse. Il processo risponde appena un blocco è completo. L’ingresso da tubo o da file resta fuori dalla cronologia. Per applicare la stessa funzione a molte righe, passa invece il percorso del sorgente a [talec](comando.md).
