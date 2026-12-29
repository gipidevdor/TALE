---
name: programma-tale
description: Scrivi, correggi e verifica programmi .tale in italiano con talec. Usala per esempi, contratti, controesempi e dati in ingresso. Per cambiare il compilatore segui sviluppo-tale.
---

# Programmare in TALE

Nel progetto leggi prima `.agents/skills/sviluppo-tale/SKILL.md` e `AGENTS.md`.
Esegui i comandi dalla radice con Python 3.9 o successivo e Z3 nel PATH.
Se lavori altrove, individua il compilatore con `talec --aiuto` e usa i
percorsi del progetto del richiedente. Per la sola spiegazione di un
programma distingui i risultati dedotti da quelli osservati.

## Dalla richiesta al contratto

- Scegli un ingresso che distingua due letture della richiesta. Per una
  soglia prova il valore precedente, il confine e il successivo. Chiarisci
  con chi programma le ambiguità che cambiano il risultato.
- Parti dalla forma più vicina in `esempi/`. Consulta `docs/lingua.md` per
  tipi e precedenze e `docs/sintassi.md` per le chiamate. Per una direttiva
  `usa` mantieni il modulo accanto al sorgente anche nelle copie di prova.
- Delimita con `richiede` gli ingressi ammessi. Con `garantisce` esprimi
  il risultato osservabile. In `esempi/massimo.tale` le sole disuguaglianze
  ammetterebbero 100 per 3 e 7. La terza garanzia esclude questa risposta.
  Controlla anche i calcoli intermedi ai limiti di Intero.

## Prova il contratto

Esegui `./talec esempi/gradino.tale --verifica` sostituendo il percorso
con quello del programma. Su una copia temporanea cambia un solo calcolo
lasciando fisso il contratto. Se passa, verifica prima quali risultati
ammettono le garanzie. Per esempio, cambiare 7 in 8 nel ramo centrale è ammesso.
Se per ogni indice da 6 a 17 il risultato deve essere 7, aggiungi prima del corpo

```tale
garantisce { (indice >= 6 e indice < 18) implica risultato == 7 }
```

Ripeti su entrambe le versioni. L'originale deve passare e la variante
deve produrre un controesempio con un indice fra 6 e 17. Per dominio vuoto,
prova inconclusa o errore dello strumento consulta `docs/verifica.md`
e riporta la diagnosi effettiva.

## Controlla i risultati su macOS arm64

Per un lotto termina l'ingresso e confronta le righe in ordine.

```sh
printf '5\n6\n18\n' | ./talec esempi/gradino.tale
printf '0 1\n0 0\n' | ./talec esempi/esito.tale
```

Il primo comando stampa 0, 7 e 12. Il secondo distingue il valore zero
(`0 0`) dall'assenza (`1 0`). Con una seconda riga `0 2` il lotto fallisce
con codice 1 e uscita ordinaria vuota. Leggi la diagnosi sul flusso di errore.

Per provare una singola chiamata autonoma usa `-o` con un percorso nuovo
in una cartella temporanea privata. Dopo la compilazione passa gli argomenti
al binario. Per lo stesso ingresso fuori dominio controlla il codice 65.
