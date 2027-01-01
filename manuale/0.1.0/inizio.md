<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il primo programma

Qual è il maggiore fra 3 e 7? La risposta è 7. Eppure un programma che
promette soltanto di restituire un intero grande almeno quanto i due dati
potrebbe rispondere 100. In questo primo esempio scriverai la condizione
che esclude 100, verificherai il calcolo e proverai a ingannare il verificatore.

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

Apri `esempi/massimo.tale` e cerca il nome `massimo`. La riga in cui
compare è la firma. I nomi `primo` e `secondo` fissano l’ordine dei dati.
Le tre righe successive specificano come riconoscere una risposta corretta.
Il corpo tra graffe calcola la risposta.

Nel file `Intero` indica un intero con segno su 64 bit. Quando passi
alla [specifica](sviluppo.md#dalla-firma-al-file-eseguibile), troverai
il nome `Intero64` per questo intervallo e `Intero` per gli interi matematici.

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

Il primo comando stampa `Contratto verificato per massimo.`. Il secondo
legge tre coppie, una per riga. Le prime due righe scambiano l’ordine degli
ingressi. La terza mette alla prova la parità. Ottieni questi tre valori.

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

Con 3 e 7 la nuova funzione sceglie 3. La seconda garanzia richiede almeno 7. Il verificatore può mostrare un’altra coppia di interi diversi. Il comando termina con codice 1.

Se cambi invece `>` in `>=`, la verifica riesce. Il solo caso in cui cambia il ramo è la parità e allora i due risultati coincidono. Questo confronto distingue la proprietà del risultato dal procedimento scelto per calcolarlo.

## Come leggere questa edizione

Questa edizione descrive il linguaggio riconosciuto da `talec` al momento
della redazione. Per ogni regola chiediti come scrivere il programma, che
valore produce e quali proprietà deve dimostrare il compilatore. Per
esempio, la parola `se` introduce una condizione, la condizione sceglie
un ramo e il valore del ramo deve rispettare tutte le garanzie.

La [specifica](specifica.md) raccoglie i criteri di validità. La
[grammatica](grammatica.md) elenca le forme ammesse. Se cerchi una parola,
parti dall’[indice analitico](indice.md). I limiti numerici sulla grandezza
dei sorgenti e le modalità di esecuzione nativa riguardano il compilatore
di questa edizione.

Per mettere alla prova un’altra ipotesi apri la [sessione](sessione.md). Per precisare quali risultati ammettere passa ai [contratti](contratti.md).

## Percorsi di lettura

| Se vuoi… | Parti da qui | Prova a rispondere |
| --- | --- | --- |
| Scrivere un programma | [Espressioni](espressioni.md), [funzioni](funzioni.md) e [contratti](contratti.md) | Quale promessa esclude un valore estraneo ai due ingressi di `massimo`? |
| Scegliere una rappresentazione | [Tipi](tipi.md), [varianti](varianti.md) e [viste](viste.md) | Come distingui un dato assente da un dato che vale zero? |
| Controllare una prova | [Obblighi](obblighi.md) e [derivazioni](prove.md) | Quali ipotesi servono al chiamante per usare il risultato di una funzione privata? |
| Capire la teoria dei tipi | [Laboratorio sugli interi](laboratorio.md), [giudizi](fondamenti.md) e [dipendenza](dipendenti.md) | Quando due termini di tipo intero possono avere limiti diversi? |
| Leggere una dimostrazione di correttezza | [Assiomi](teoria.md), [passi di esecuzione](semantica.md) e [segnali fisici](elettronica.md) | Che cosa devi assumere per collegare il significato di una scelta al valore letto in uscita? |
| Seguire la compilazione | [Lettore](lettore.md), [albero](costruzione.md) e [codice nativo](catena.md) | Quale controllo può ancora impedire la firma dopo la prova del contratto? |

La [specifica 0.1.0](specifica.md) assegna a `Intero` tutti gli interi
matematici e a `Intero64` quelli compresi fra $-2^{63}$ e $2^{63}-1$.
Segui nell’ordine l’[algebra](algebra.md), le [chiamate pure](chiamate-pure.md),
le [viste](chiamate-viste.md) e la [correttezza della traduzione](correttezza.md).
