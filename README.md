<!-- SPDX-License-Identifier: Apache-2.0 -->

<h1 align="center">
  <img src="docs/identita/logo.svg" width="100%" alt="TALE">
</h1>

<p align="center">
  <strong>Programmare in italiano</strong><br>
  <em>Linguaggio di sistema con interprete, compilatore ARM64 e contratti verificabili</em>
</p>

<p align="center">
  <a href="LICENSE"><img src="docs/identita/licenza.svg" width="202" alt="Licenza Apache 2.0"></a><br>
  <a href="NOTICE">© 2026 TALE Contributors</a> ·
  <a href="#licenza">Uso e distribuzione</a>
</p>

<p align="center">
  <a href="#prima-verifica">Prova TALE</a> ·
  <a href="https://gipidevdor.github.io/TALE/0.1.0/lingua/">Linguaggio</a> ·
  <a href="https://gipidevdor.github.io/TALE/0.1.0/">Manuale</a> ·
  <a href="#esempi">Esempi</a> ·
  <a href="https://gipidevdor.github.io/TALE/0.1.0/progetto/">Progetto</a> ·
  <a href="CONTRIBUTING.md">Contribuisci</a>
</p>

## Dove cambia valore la funzione?

Una funzione a gradini vale `0` per gli interi da 0 a 5, `7` da 6 a 17 e `12`
da 18 a 120. Che cosa succede se anticipi di un’unità il primo salto?

```diff
-    se indice < 6 {
+    se indice < 5 {
```

In TALE scrivi la regola accanto al calcolo. Prima di generare l’eseguibile,
il compilatore usa Z3 per cercare un valore che violi la regola.
Ecco la risposta del compilatore dopo la modifica.

> **Garanzia violata alla riga 4.** Controesempio: `indice = 5`.

### Il contratto della funzione a gradini

In [gradino.tale](esempi/gradino.tale), `richiede` delimita il dominio.
Ogni `garantisce` dichiara una proprietà del risultato.

```tale
pubblica funzione gradino(indice: Intero) restituisce Intero
    richiede { indice >= 0 e indice <= 120 }
    garantisce { risultato >= 0 e risultato <= 12 }
    garantisce { indice >= 6 o risultato == 0 }
    garantisce { indice < 6 o risultato > 0 }
{
    se indice < 6 {
        0
    } altrimenti {
        se indice < 18 { 7 } altrimenti { 12 }
    }
}
```

Per `indice = 5` la condizione `indice >= 6` è falsa. Per rispettare la
[quarta riga](esempi/gradino.tale#L4) il risultato deve quindi essere zero.
Da `indice = 6` in poi la riga successiva impone un risultato positivo.

## Prima verifica

Per verificare e interpretare bastano **Python 3.9 o successivo** e **Z3**
nel `PATH`. Per compilare su un Mac con Apple Silicon installa anche gli
strumenti da riga di comando di Xcode, che includono `codesign` per la firma
locale. Dalla radice del progetto, con Homebrew:

```sh
brew install python z3
./talec esempi/gradino.tale --verifica
```

> **Contratto verificato per gradino.** La prova copre tutti i 121 interi da 0 a 120.

### Riproduci il controesempio

Sposta la soglia da 6 a 5 in una copia del programma.

```sh
mkdir -p build
sed 's/se indice < 6 {/se indice < 5 {/' esempi/gradino.tale > build/errore.tale
./talec build/errore.tale --verifica
```

```text
build/errore.tale: Garanzia violata alla riga 4. Controesempio: indice = 5.
```

Il compilatore termina con codice 1. Per `indice = 5` il programma modificato
restituisce `7`, mentre il contratto richiede `0`.

<details>
<summary><strong>E se il secondo gradino valesse 8?</strong></summary>

Sostituisci `7` con `8` in una copia dell’originale. La verifica riesce.
Per ogni indice da 6 a 120 il contratto ammette qualunque intero da 1 a 12.
Per imporre il valore 7 su tutto il secondo gradino, aggiungi questa garanzia
prima del corpo della funzione.

```tale
garantisce { (indice >= 6 e indice < 18) implica risultato == 7 }
```

La [guida alla verifica](https://gipidevdor.github.io/TALE/0.1.0/obblighi/) spiega come leggere un controesempio,
riconoscere una prova inconclusa e controllare che il dominio ammetta ingressi.

</details>

### Prova un calcolo alla volta

Avvia `./talec` senza argomenti. Al segno `tale>` scrivi un’espressione e
premi Invio. Con `sia` dai un nome al risultato per i calcoli successivi.

```text
tale> sia indice = 5
5
tale> indice < 6
vero
tale> se indice < 6 { 0 } altrimenti { 7 }
0
tale> :esci
```

Per chiamare le funzioni di un file, caricalo dalla sessione. Ad esempio,
dalla radice del progetto puoi provare entrambe le funzioni di
[`area.tale`](esempi/area.tale).

```text
tale> :carica esempi/area.tale
Puoi chiamare area(misura), quadrato(lato).
tale> area(4)
16
tale> quadrato(12)
144
```

Con **↑** e **↓** richiami le istruzioni anche dopo aver riaperto `./talec`.
Con **Tab** completi un nome. La cronologia resta in `~/.talec_cronologia`.
Usa `:aiuto` per vedere i comandi e `:azzera` per ripartire con una
[sessione](https://gipidevdor.github.io/TALE/0.1.0/sessione/) vuota. Puoi uscire anche con Ctrl+D.

### Interpreta il programma

Con il solo sorgente, `talec` verifica il contratto e interpreta la funzione
pubblica in Python. Passa una riga per calcolo sull’ingresso ordinario.
Puoi anche indicare esplicitamente `--interpreta`.

```sh
printf '5\n6\n18\n' | ./talec esempi/gradino.tale
```

Ottieni `0`, `7` e `12` su tre righe. Se aggiungi `121`, il comando segnala
la quarta riga, termina con codice 1 e scarta tutti i risultati.

### Compila ed esegui su Apple Silicon

```sh
mkdir -p build
./talec esempi/gradino.tale -o build/gradino
./build/gradino 5
./build/gradino 6
./build/gradino 18
```

| Indice | 5 | 6 | 18 | 121 |
| :--- | ---: | ---: | ---: | ---: |
| Risultato | 0 | 7 | 12 | Fuori dominio |

L’eseguibile ARM64 è autonomo. Con `121` termina con codice 65.

## Esempi

| Programma | Che cosa puoi provare |
| :--- | :--- |
| [Finestra](esempi/finestra.tale) | Scegliere il byte da prestare con un ingresso limitato da `richiede` |
| [Viste](esempi/viste.tale) | Prestare una fascia di byte fra funzioni e riutilizzare il blocco dopo l’ultima lettura |
| [Prestito](esempi/prestito.tale) | Trasferire uno spazio, osservarne una parte e modificare l’altra fino all’ultimo uso |
| [Cardinalità](esempi/cardinalità.tale) | Contare i nodi interni di un albero binario senza dichiararne la profondità |
| [Positivi](esempi/positivi.tale) | Contare le foglie con valore positivo |
| [Somma](esempi/somma.tale) | Trasformare una chiamata fuori coda in un ciclo con accumulatore |
| [Segmento](esempi/segmento.tale) | Aumentare due dei tre parametri mentre diminuisce la distanza fra gli estremi |
| [Guardie ricorsive](https://gipidevdor.github.io/TALE/0.1.0/ricorsione/#richiami-nella-guardia-e-nel-caso-base) | Decidere con un richiamo e delegare il caso base a una funzione con misura minore |
| [Gradini](esempi/gradini.tale) | Decidere dal primo risultato se fare un secondo richiamo e quale argomento passargli |
| [Turni](esempi/turni.tale) | Dimostrare per ricorsione che la somma dei primi `n` interi dispari positivi vale `n * n` |
| [Consegna](esempi/consegna.tale) | Dimostrare che due funzioni ricorsive conservano il codice mentre il numero di passi scende a zero |
| [Bilancio](esempi/bilancio.tale) | Calcolare il termine di una progressione aritmetica di ragione `entrata - spesa - quota` |
| [Cammino](esempi/cammino.tale) | Calcolare `fondo + premio * (fine - inizio)` con passi di una o due unità |
| [Intervallo](esempi/intervallo.tale) | Calcolare due argomenti e sommare gli interi fra gli estremi inclusi |
| [Distanza](esempi/distanza.tale) | Usare la differenza di due ingressi come misura di una ricorsione reciproca |
| [Percorso](esempi/percorso.tale) | Definire un contratto pubblico per due funzioni private ricorsive |
| [Andata](esempi/andata.tale) | Dimostrare insieme i contratti di due funzioni che si richiamano |
| [Tribonacci](esempi/tribonacci.tale) | Sommare i risultati di tre chiamate per passo |
| [Fibonacci](esempi/fibonacci.tale) | Conservare il primo risultato durante la seconda chiamata |
| [Cifre](esempi/cifre.tale) | Distinguere una cifra da un segno con `sia` ed `esamina` |
| [Area](esempi/area.tale) | Verificare i requisiti di una funzione alla chiamata |
| [Dispari](esempi/dispari.tale) | Dimostrare un’identità per passi con `dimostra` |
| [Coppia](compilatore/coppia.tale) | Leggere due cifre consecutive importando una funzione con `usa` |
| [Sequenza](esempi/sequenza.tale) | Calcolare risultati indipendenti con `per ogni` |
| [Traiettoria](esempi/traiettoria.tale) | Applicare 32 passi allo stesso valore con `ripeti` |

<details>
<summary><strong>Elabora più righe con un solo comando</strong></summary>

L’interprete stampa i risultati in ordine alla fine dell’ingresso.
Per leggere da un file usa `< dati.txt` oppure `--lotto dati.txt`.
Sul terminale del Mac, premi Ctrl+D su una riga nuova per terminare.

Per provare [sequenza](esempi/sequenza.tale), passa
una coppia di numeri per riga. TALE calcola `2 * segnale - fondo + 3`
e sostituisce ogni risultato negativo con zero.

```sh
printf '3 7\n0 4\n500 -500\n' | ./talec esempi/sequenza.tale
```

L’uscita ordinaria contiene `2`, `0` e `1503` su tre righe.
Per [misurare il lotto nativo](https://gipidevdor.github.io/TALE/0.1.0/prestazioni/) su un Mac con Apple
Silicon e Clang, aggiungi `--compila --lotto -`. Il comando compila un
eseguibile temporaneo e invia le misure sul flusso di errore.

Per creare un eseguibile accanto al sorgente usa `./talec esempi/massimo.tale --compila`.
Con `-o build/massimo` scegli la destinazione.

Per lavorare sullo stesso sorgente esegui `./talec esempi/massimo.tale --continuo`.
Il compilatore genera subito il programma. Dopo ogni salvataggio premi Invio
nel terminale per ricompilare. Un errore lascia disponibile l’ultimo eseguibile
firmato. Ctrl+D chiude la sessione. Vedi i [tempi dalla modifica alla firma](https://gipidevdor.github.io/TALE/0.1.0/prestazioni/).

</details>

<details>
<summary><strong>Segui una dimostrazione fino alle istruzioni ARM64</strong></summary>

In [massimo](esempi/massimo.tale) due garanzie stabiliscono che il risultato
è almeno pari a ciascun ingresso. Per 3 e 7 andrebbe bene anche 100.
La terza garanzia obbliga a scegliere uno degli ingressi. Resta solo 7.

```sh
mkdir -p build
./talec esempi/massimo.tale --obblighi build/massimo.smt2
z3 -smt2 build/massimo.smt2
./talec esempi/massimo.tale --piano | z3 -in -smt2
```

Z3 risponde sei volte `unsat` per il contratto e una volta per il piano.
Con gli operandi nei registri, `CMP` confronta i valori e `CSEL` seleziona
il maggiore. La [catena nativa](https://gipidevdor.github.io/TALE/0.1.0/catena/) descrive il riscontro dei byte
prima della firma. La [guida alle prove](https://gipidevdor.github.io/TALE/0.1.0/prove/) spiega quali controlli
dipendono da Z3. Per tutte le opzioni usa `./talec --aiuto`.

</details>

## Quanto di TALE è scritto in TALE?

[![Scritto in TALE](docs/identita/badge.svg)](compilatore/avvio.tale)

Il compilatore principale è in [Python](tale/). Su macOS arm64 il
[nucleo di avvio](compilatore/avvio.tale) usa già TALE per
[leggere le costanti decimali](compilatore/scorri.tale) e
[codificare una scelta fra registri](compilatore/seleziona.tale).

1. **[Compilare TALE con TALE](https://gipidevdor.github.io/TALE/0.1.0/autocompilazione/)** — Il primo traguardo
   è ottenere due generazioni consecutive del compilatore identiche prima della firma.
2. **[Riscrivere Z3 in TALE](https://gipidevdor.github.io/TALE/0.1.0/risolutore/)** — Il secondo è costruire
   e verificare l’intera catena senza un risolutore esterno.

## Sviluppare TALE

| Per iniziare | Letture |
| :--- | :--- |
| Scrivere un programma | [Grammatica](https://gipidevdor.github.io/TALE/0.1.0/grammatica/) · [Chiamate](https://gipidevdor.github.io/TALE/0.1.0/sintassi/) · [Esempi](esempi/) |
| Capire le scelte del linguaggio | [Progetto](https://gipidevdor.github.io/TALE/0.1.0/progetto/) · [Sistema assiomatico](https://gipidevdor.github.io/TALE/0.1.0/teoria/) · [Proprietà, prestiti e durate](https://gipidevdor.github.io/TALE/0.1.0/permessi/) |
| Modificare il compilatore | [Contributi](CONTRIBUTING.md) · [Primo esperimento](https://gipidevdor.github.io/TALE/0.1.0/sviluppo/) · [Prove](prove/) |

Su macOS arm64 usa `make prova` per eseguire le [prove](prove/) e
`make -j4 compilatore` per compilare i sorgenti di avvio. Il
[controllo automatico](.github/workflows/prova.yml) esegue le prove sulle
pull request e sugli aggiornamenti di `main`.

## Licenza

La [licenza Apache 2.0](LICENSE) ti permette di usare, modificare e distribuire
TALE anche in prodotti commerciali. Puoi distribuire una tua versione del
compilatore in formato eseguibile senza pubblicarne i sorgenti.

**Se distribuisci una versione modificata di TALE**, segui la sezione 4
della licenza.

- Consegna a chi la riceve una copia di [LICENSE](LICENSE).
- Indica chiaramente in ogni file modificato che lo hai cambiato.
- Se distribuisci i sorgenti, conserva gli avvisi pertinenti su copyright,
  brevetti, marchi e attribuzioni.
- Riporta i crediti pertinenti di [NOTICE](NOTICE) in forma leggibile.
  Puoi includere il file nel pacchetto o riportarne il testo nella documentazione.

La sezione 3 disciplina i brevetti concessi dai contributori. Per l’uso
del nome e del [marchio di TALE](https://gipidevdor.github.io/TALE/0.1.0/marchio/) consulta la sezione 6.

---

<p align="center">
  <img src="docs/identita/simbolo.svg" width="72" alt="TALE">
</p>

<p align="center">
  <a href="CONTRIBUTORS">TALE Contributors</a> ·
  <a href="LICENSE">Apache 2.0</a> ·
  <a href="NOTICE">Avvisi</a> ·
  <a href="https://gipidevdor.github.io/TALE/0.1.0/marchio/">Marchio e tipografia</a> ·
  <a href="AGENTS.md">Istruzioni per gli agenti</a>
</p>
