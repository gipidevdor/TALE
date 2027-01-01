<!-- SPDX-License-Identifier: Apache-2.0 -->

# Contribuire a TALE

Per cominciare basta un programma piccolo. Se una promessa falsa passa
la verifica, conserva il sorgente e l’ingresso che la smentisce. Se una
frase è ambigua, mostra due letture che danno risultati diversi.

## Riproduci il comportamento

Dalla radice del progetto usa Python 3.9 o successivo e Z3 nel `PATH`.
Per la compilazione nativa e la suite completa usa macOS su Apple Silicon
con gli strumenti da riga di comando di Xcode.

```sh
python3 --version
z3 --version
./talec esempi/massimo.tale --verifica
```

Il risultato atteso è `Contratto verificato per massimo.` Per vedere
un rifiuto, copia [massimo](esempi/massimo.tale) in una cartella temporanea
e cambia solo `primo > secondo` in `primo < secondo`. Verifica la copia con
`--verifica`. TALE segnala una garanzia violata e termina con codice 1.
Con gli ingressi 3 e 7 il corpo modificato restituisce 3, mentre la seconda
garanzia richiede almeno 7. Z3 può trovare un’altra coppia.

## Scegli la prova

| Modifica | Punto di partenza |
| --- | --- |
| Una parola o una regola di precedenza | [Grammatica](https://gipidevdor.github.io/TALE/0.1.0/grammatica/) e un esempio che distingua le due letture |
| Una garanzia o un lemma | [Verifica](https://gipidevdor.github.io/TALE/0.1.0/obblighi/) e un controesempio minimo |
| Una nuova istruzione ARM64 | [Catena nativa](https://gipidevdor.github.io/TALE/0.1.0/catena/) e una parola macchina alterata che il riscontro deve rifiutare |
| Tempi di compilazione | [Misure](https://gipidevdor.github.io/TALE/0.1.0/prestazioni/) sullo stesso carico prima e dopo |
| Una guida o un esempio | Esegui i comandi citati e controlla i collegamenti |

Scrivi in italiano diagnosi, esempi e documentazione. Prima di introdurre
una nuova forma, confrontala con la [grammatica](https://gipidevdor.github.io/TALE/0.1.0/grammatica/) e descrivi
la proposta con un programma valido e una variante da respingere.

## Proponi la modifica

Apri una pull request con un solo cambiamento osservabile. Includi il
comando per ripeterlo e l’esito atteso. Per il codice esegui `make prova`
e indica eventuali prove saltate. Controlla `git diff --check` e
`git status -sb` per individuare file estranei o generati.

Controlla che gli esempi e le diagnosi condivise usino percorsi relativi
e dati fittizi.

La [guida allo sviluppo](https://gipidevdor.github.io/TALE/0.1.0/sviluppo/) descrive un esperimento completo
su una funzione a gradini e spiega come interpretare gli esiti.

## Licenza e attribuzione

I contributi che invii per l’inclusione in TALE seguono la
[licenza Apache 2.0](LICENSE), salvo tua esplicita indicazione contraria
o un accordo separato (sezione 5). Per l’attribuzione del progetto usa
**TALE Contributors** come in [NOTICE](NOTICE).

Nei nuovi sorgenti del progetto segui la convenzione del file più vicino.
Per esempio, [talec](talec) usa `# SPDX-License-Identifier: Apache-2.0`
dopo la prima riga e [avvio.tale](compilatore/avvio.tale) usa
`// SPDX-License-Identifier: Apache-2.0` in apertura.

Se includi codice di terzi, indica la fonte e la licenza nella pull request,
conserva gli avvisi originali e verifica le [condizioni di ridistribuzione](https://gipidevdor.github.io/TALE/0.1.0/sviluppo/#consegna-e-licenza).
