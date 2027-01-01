<!-- SPDX-License-Identifier: Apache-2.0 -->

# Note all’edizione 0.1.0

L’edizione 0.1.0 è il testo di riferimento per la specifica del linguaggio TALE in italiano. La lettura dei vecchi sorgenti è trattata nel [lessico](lessico.md). Per le decisioni ancora aperte si applica il criterio illustrato nell’archivio delle edizioni.

## Criteri per le revisioni

Una modifica alla specifica deve indicare a quale programma si applica, in quale ordine valuta i dati, quale risultato è osservabile e in quali casi la verifica si ferma. Se due interpretazioni coincidono sugli esempi pubblicati, serve almeno un nuovo ingresso che le distingua.

Per esempio, nel [primo programma](inizio.md) passare da `>` a `>=` cambia il percorso alla parità e preserva il risultato. Una specifica che chiedesse anche l’identità dell’argomento scelto dovrebbe rendere osservabile la posizione. Si potrebbe restituire una [struttura](tipi.md) con due campi, valore e posizione. La modifica della firma richiederebbe una regola di migrazione per chi legge le due colonne.

## Come citare una regola

Indica il numero dell’edizione, il capitolo e il titolo della sezione. Usa l’indirizzo sotto `/0.1.0/` e il frammento che compare quando selezioni il titolo. La ricerca è circoscritta all’edizione che stai leggendo.

La [grammatica](grammatica.md) definisce l’ordine delle parole. I capitoli sui tipi e sulle espressioni descrivono il significato dei costrutti. I capitoli sull’esecuzione descrivono l’interfaccia attuale. Un limite operativo, come il numero massimo di righe di un lotto, può cambiare senza introdurre nuove parole nella lingua.

## Crediti

Testi ed esempi di TALE Contributors, licenza Apache 2.0. Il marchio fra graffe riprende il frontespizio tipografico di TALE. Il paesaggio del frontespizio è un’illustrazione generata per il manuale. Bodoni Moda, Source Serif 4 e Source Sans 3 sono distribuiti con licenza SIL Open Font License 1.1.
