<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il primo programma

Qual è il maggiore fra 3 e 7? La risposta è 7. Eppure un programma che
promette soltanto di restituire un intero maggiore o uguale a entrambi i dati
potrebbe rispondere 100. In questo primo esempio scriverai la condizione
che esclude 100. Poi verificherai il calcolo e osserverai che cosa accade
quando il programma viola il contratto.

## Preparare la cartella

Scarica [i sorgenti di TALE](https://github.com/gipidevdor/TALE) e apri il
terminale nella cartella che contiene `talec`. Tutti i percorsi degli esempi
partono da qui.

Servono Python 3.9 o successivo e il risolutore Z3. Su macOS, se usi
Homebrew, puoi installarli con `brew install python z3`. I primi due comandi
qui sotto stampano le versioni e ti permettono di controllare che il
terminale trovi entrambi i programmi nel `PATH`. Il terzo elenca le opzioni
del compilatore.

```sh
python3 --version
z3 --version
./talec --aiuto
```

Per generare un eseguibile ARM64 serve anche un Mac con Apple Silicon e gli strumenti da riga di comando di Xcode. Puoi cominciare con l’interprete.

## Scrivere la scelta

Apri `esempi/massimo.tale` e cerca la dichiarazione della funzione
`massimo`. La prima riga ne specifica la firma. I nomi `primo` e `secondo` fissano l’ordine dei dati.
Le tre righe successive specificano come riconoscere una risposta corretta.
Il corpo tra graffe calcola la risposta.

Per eseguire questo esempio scrivi `Intero`. Il compilatore attuale usa
interi con segno a 64 bit. Quando passi alle formule, consulta la
[corrispondenza fra i tipi della specifica e quelli del compilatore](specifica.md#valori-e-rappresentazioni-nella-0-1-0).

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

Sostituisci `primo` con 3 e `secondo` con 7. Prova a leggere le tre
garanzie una alla volta, mettendo 100 al posto di `risultato`. I confronti
`100 >= 3` e `100 >= 7` sono entrambi veri. La condizione finale richiede
che 100 sia uguale a 3 oppure a 7. Entrambe le uguaglianze sono false.

Restano da confrontare le sole risposte 3 e 7. La seconda disuguaglianza
esclude 3, quindi l’unico risultato ammesso è 7. Se i due dati coincidono,
la terza garanzia ammette un solo valore già da sola.

## Verificare e calcolare

```sh
./talec esempi/massimo.tale --verifica
printf '3 7\n7 3\n5 5\n' | ./talec esempi/massimo.tale
```

Se la verifica riesce, il primo comando stampa `Contratto verificato per massimo.`
Il secondo legge tre coppie, una per riga. Nelle prime due righe trovi gli
stessi numeri in ordine inverso. Nella terza i due argomenti sono uguali. Ottieni questi tre valori.

```text
7
7
5
```

La scelta fra i due rami richiede soltanto un confronto. Puoi quindi
accettare tutte le coppie di interi con segno a 64 bit e omettere la
clausola `richiede`. Nelle tre righe hai osservato entrambi i rami.
Con `--verifica` il compilatore ha controllato le tre promesse su tutte
le coppie ammesse, compresi gli estremi rappresentabili.

## Provocare un rifiuto

Cambia il verso del confronto in una copia. Mantieni le tre garanzie originali.

```sh
mkdir -p build
sed 's/primo > secondo/primo < secondo/' esempi/massimo.tale > build/minore.tale
./talec build/minore.tale --verifica
```

Con 3 e 7 la nuova funzione sceglie 3. La seconda garanzia impone un
risultato maggiore o uguale a 7. Il comando termina con codice 1. Anche
se il verificatore mostra un’altra coppia, puoi controllare a mano quale
garanzia è stata violata sostituendo i due numeri al posto dei parametri.

Riparti dal sorgente originale e sostituisci `>` con `>=`. La verifica
riesce. Il programma sceglie un ramo diverso soltanto quando i due
argomenti sono uguali. In quel caso i due rami restituiscono lo stesso valore.

## Come leggere questa edizione

Se vuoi cambiare la funzione, scegli anzitutto che cosa vuoi ottenere.
Per ammettere altri risultati modifica il [contratto](contratti.md).
Per provare una nuova espressione apri la [sessione](sessione.md).
Se il compilatore si ferma su una parola, cercala nell’[indice](indice.md)
e controlla la forma della frase nella [grammatica](grammatica.md).

Per capire quali regole puoi già provare e quali richiedono ipotesi ulteriori,
consulta le [note all’edizione](edizione.md). Nella [mappa delle regole](specifica.md#come-leggere-una-regola)
puoi risalire da un esempio alla regola che lo giustifica.

### Se vuoi definire i dati

Come distingui il byte 42 dalla posizione 42 in un archivio di 42
elementi? Parti da [una dichiarazione di R1](tipologia.md). Costruisci il
byte, controlla il limite di un indice e osserva che cosa cambia quando
riservi una cella ancora vuota. Per dare una specifica alle operazioni
passa poi all’[algebra](algebra.md) e confronta le
[schede della libreria](libreria.md). Per provare subito il compilatore
segui gli esempi di [strutture](tipi.md) e [varianti](varianti.md)
con l’indicazione «Sorgente per talec».

### Se vuoi scrivere un compilatore

Quando hai finito con `massimo`, prova a contare quanti pezzi rimangono
in magazzino dopo una consegna. Per un totale di cinque pezzi e due già
consegnati si può rispondere con un numero solo. Scopri quale clausola lo
impone nella [specifica di residuo](specifica.md#ingressi-esito-e-controesempio).
Segui poi [la stessa coppia di dati fino all’eseguibile](revisione.md#dal-sorgente-al-processo).

Il manuale è anche la specifica di TALE. Quando costruisci il lettore,
la grammatica ti dice quali frasi riconoscere. Quando scrivi il controllore
dei tipi, segui le regole dei capitoli sui dati. Per confrontare le
esecuzioni usa la semantica e i capitoli sui canali. Nelle
[note all’edizione](edizione.md#come-migrare-i-sorgenti) trovi l’ordine
in cui introdurre le modifiche della revisione proposta, chiamata R1.

## Percorsi di lettura

| Se vuoi… | Parti da qui | Prova a rispondere |
| --- | --- | --- |
| Scrivere un programma | [Espressioni](espressioni.md), [funzioni](funzioni.md) e [contratti](contratti.md) | Quale promessa esclude un valore estraneo ai due ingressi di `massimo`? |
| Scegliere una rappresentazione | [Tipi](tipi.md), [varianti](varianti.md) e [viste](viste.md) | Come distingui un dato assente da un dato che vale zero? |
| Controllare una prova | [Obblighi](obblighi.md) e [derivazioni](prove.md) | Quali ipotesi servono al chiamante per usare il risultato di una funzione privata? |
| Capire la teoria dei tipi | [Laboratorio sugli interi](laboratorio.md), [giudizi](fondamenti.md) e [dipendenza](dipendenti.md) | Quando due termini di tipo intero possono avere limiti diversi? |
| Leggere una dimostrazione di correttezza | [Assiomi](teoria.md), [passi di esecuzione](semantica.md) e [segnali fisici](elettronica.md) | Che cosa devi assumere per collegare il significato di una scelta al valore letto in uscita? |
| Seguire la compilazione | [Lettore](lettore.md), [albero](costruzione.md) e [codice nativo](catena.md) | Quale controllo può ancora impedire la firma dopo la prova del contratto? |
| Seguire una chiamata dal contratto al codice tradotto | [Algebra](algebra.md), [chiamate pure](chiamate-pure.md), [chiamate con viste](chiamate-viste.md) e [correttezza](correttezza.md) | Che cosa può cambiare nella memoria del chiamante? |
