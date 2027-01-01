<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il primo programma

Fra due numeri, scegli il maggiore. Se i numeri sono uguali, puoi restituire l’uno o l’altro. Come si scrive una garanzia che escluda anche la risposta 100 quando gli ingressi sono 3 e 7?

## Preparare la cartella

Scarica [i sorgenti di TALE](https://github.com/gipidevdor/TALE) e apri la cartella del progetto. Usa il compilatore con Python 3.9 o successivo e il comando `z3` nel `PATH`. Su macOS con Homebrew puoi installarli con `brew install python z3`. Apri il terminale nella radice di TALE. Tutti i percorsi degli esempi partono da qui.

```sh
python3 --version
z3 --version
./talec --aiuto
```

Per generare un eseguibile ARM64 serve anche un Mac con Apple Silicon e gli strumenti da riga di comando di Xcode. Puoi cominciare con l’interprete.

## Scrivere la scelta

Apri `esempi/massimo.tale`. La prima riga stabilisce l’ordine dei due ingressi e il tipo del valore restituito. Le tre righe successive specificano come riconoscere una risposta corretta. Il corpo tra graffe calcola la risposta.

```tale
pubblica funzione massimo(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato >= primo }
    garantisce { risultato >= secondo }
    garantisce { risultato == primo o risultato == secondo }
{
    se primo > secondo {
        primo
    } altrimenti {
        secondo
    }
}
```

Le prime due disuguaglianze ammettono 100. La terza condizione impone che la risposta sia uno dei due ingressi. Insieme individuano un valore unico, anche a parità di ingressi.

## Verificare e calcolare

```sh
./talec esempi/massimo.tale --verifica
printf '3 7\n7 3\n5 5\n' | ./talec esempi/massimo.tale
```

La prima invocazione stampa `Contratto verificato per massimo.` La seconda legge tre coppie, una per riga. L’uscita è:

```text
7
7
5
```

Qui manca una clausola `richiede` perché la funzione può confrontare qualunque coppia di interi con segno a 64 bit. La prova copre anche il minimo e il massimo rappresentabili.

## Provocare un rifiuto

Cambia il verso del confronto in una copia. Mantieni le tre garanzie originali.

```sh
mkdir -p build
sed 's/primo > secondo/primo < secondo/' esempi/massimo.tale > build/minore.tale
./talec build/minore.tale --verifica
```

Con 3 e 7 la nuova funzione sceglie 3. La seconda garanzia richiede almeno 7. Il verificatore può mostrare un’altra coppia di interi diversi. Il comando termina con codice 1.

Se cambi invece `>` in `>=`, la verifica riesce. Il solo caso in cui cambia il ramo è la parità e allora i due risultati coincidono. Questo confronto distingue la proprietà del risultato dal procedimento scelto per calcolarlo.

## Come leggere questa edizione

L’edizione 0.1.0 della specifica descrive il linguaggio riconosciuto da `talec` al momento della redazione. Per ogni regola distingui la forma ammessa, il valore prodotto e gli obblighi che il compilatore deve dimostrare. Le restrizioni quantitative e i profili nativi riguardano questa implementazione. La [specifica](specifica.md) raccoglie i criteri di validità. La [grammatica](grammatica.md) riunisce le produzioni e l’[indice analitico](indice.md) conduce alle regole di dettaglio.

Per mettere alla prova un’altra ipotesi apri la [sessione](sessione.md). Per precisare quali risultati ammettere passa ai [contratti](contratti.md).
