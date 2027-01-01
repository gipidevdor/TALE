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

Con `sia lato = 3` scegli il nome `lato` per il valore 3. Nella stessa sessione
scrivi `sia doppio = 2 * lato`. Compare 6. Il segno `=` introduce il calcolo
associato a `doppio`. Per chiedere se il dato è proprio 6, scrivi
`doppio == 6`. Il segno `==` confronta i due valori e la risposta è `vero`.

Prova ora `sia lato = 4`. La sessione conserva la prima dichiarazione.
Il nome rimane occupato finché azzeri la sessione o esci.

Quando compare `...` il lettore aspetta il resto del testo. Puoi incollare
una funzione completa di [contratto](contratti.md). Dopo la graffa finale
premi Invio. Se la verifica riesce, puoi chiamarla subito. Se fallisce,
ritrovi ancora i nomi già accettati. Per fissare un numero da usare anche
nella dichiarazione di una funzione, dichiaralo con `costante`.

Invia una dichiarazione alla volta. Ogni istruzione può occupare fino a
65 536 byte. Puoi conservare nella sessione fino a 16 funzioni, comprese
le private caricate da file.

## Caricare un modulo

```text
tale> :carica esempi/area.tale
Puoi chiamare area(misura), quadrato(lato).
tale> area(4)
16
tale> quadrato(12)
144
```

Perché puoi chiamare `quadrato(12)` se nel file la funzione è privata?
La sessione ti permette di provare singolarmente le funzioni scalari del
file, pubbliche e private. I nomi che il file importa con `usa` rimangono
invece interni al modulo. Per sequenze e dati composti usa il
[lotto](esecuzione.md).

Prova `area(101)` e subito dopo `area(5)`. La prima chiamata viola il
requisito sulla misura. La seconda restituisce 25. Ora ripeti
`:carica esempi/area.tale`. I nomi sono già occupati e TALE rifiuta
l’intero caricamento. La versione che puoi ancora chiamare è quella
già verificata. Per provare un sorgente aggiornato usa `:azzera` e
ricaricalo.

Il percorso parte dalla cartella in cui hai avviato il comando. Puoi
indicare un percorso assoluto, usare il prefisso `~/` e racchiudere fra
virgolette i nomi con spazi. Prima di registrare le nuove funzioni la
sessione controlla il modulo e tutte le sue dipendenze.

## Comandi e cronologia

| Comando | Effetto |
| --- | --- |
| `:aiuto` | Elenca le operazioni disponibili. |
| `:carica FILE.tale` | Verifica il file e aggiunge le sue funzioni richiamabili. |
| `:azzera` | Libera nomi, costanti e funzioni. |
| `:esci` oppure Ctrl+D | Termina la sessione. |

Con Tab completi il nome che stai scrivendo. Con ↑ e ↓ richiami le
istruzioni precedenti e puoi modificarle prima di premere Invio. Un blocco
su più righe occupa una sola voce nella cronologia.

Il terminale crea il file personale `~/.talec_cronologia` con permessi
`0600`. Solo il proprietario può leggerlo e scriverlo. Se il file è
inaccessibile puoi ancora scorrere i comandi della sessione corrente.
Alla riapertura ritrovi il testo delle vecchie dichiarazioni e i nomi
tornano liberi. Per ricreare un legame richiama la dichiarazione e premi Invio.

## Usare un tubo

```sh
printf 'sia lato = 3\nlato * lato\n' | ./talec
```

Leggi 3 e 9 su due righe. Il primo dato conferma il legame, il secondo è il
quadrato del lato. Il processo risponde appena un blocco è completo. Le
istruzioni lette da un tubo o da un file restano fuori dalla cronologia.

Per applicare la stessa funzione a molte righe, passa invece il percorso
del sorgente a [talec](comando.md). Il comando interpreta ogni riga come
una nuova serie di argomenti per la funzione pubblica.
