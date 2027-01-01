<!-- SPDX-License-Identifier: Apache-2.0 -->

# Note all’edizione 0.1.0

Queste note ti aiutano a capire quali regole puoi applicare ai programmi
scritti per l’edizione 0.1.0. Se stai aggiornando un vecchio sorgente, parti
dal [lessico](lessico.md) e confronta le parole che vi compaiono con quelle
della [grammatica storica](grammatica.md#lettura-dei-sorgenti-storici).
Se invece ti interessa un’estensione in discussione, controlla quali ipotesi
richiede e quale esempio dovrebbe diventare accettabile.

## Ambito della specifica

La [grammatica](grammatica.md) stabilisce come si scrive una frase.
La [specifica](specifica.md) riunisce le condizioni per accettarla e descrive
che cosa puoi osservare quando la esegui.

Prima di provare una firma, controlla il significato di `Intero` nel testo
che stai leggendo. Nella specifica 0.1.0, `Intero` denota gli interi matematici
e `Intero64` indica quelli rappresentabili con segno su 64 bit. Il compilatore
attuale usa ancora la parola `Intero` per il calcolo a 64 bit. Il capitolo sullo
[sviluppo](sviluppo.md#dalla-firma-al-file-eseguibile) spiega come riconoscere
la notazione adatta a un sorgente da eseguire.

Confronta ora due firme che differiscono soltanto per l’ordine dei parametri.
Entrambe usano la grafia del compilatore attuale. Per gli intervalli da 0 a 4
che compaiono nella tabella, le due basi aritmetiche ammettono gli stessi
valori.

| Parametri | Esito | Motivo |
| --- | --- | --- |
| `lunghezza: Intero da 0 a 4, usati: Intero da 0 a lunghezza` | Ammessi | Quando legge il limite di `usati`, il compilatore conosce già `lunghezza`. |
| `usati: Intero da 0 a lunghezza, lunghezza: Intero da 0 a 4` | Respinti | Il nome `lunghezza` compare prima della propria dichiarazione. |

Entrambe le firme rispettano la produzione `intervallo`. Per decidere quale
accettare serve anche la regola di [visibilità degli estremi](grammatica.md#intervalli-dipendenti).

Questa revisione documenta gli [intervalli nelle firme](grammatica.md#intervalli-dipendenti),
la garanzia di ritorno implicita e il [controllo delle inclusioni](verifica.md#seguire-una-prova-con-estremi-dipendenti).
I contratti già scritti con `richiede` e `garantisce` restano validi.
Per esempio, con `restituisce Intero da 0 a lunghezza` chi chiama la funzione
può dedurre che il risultato è compreso fra zero e la lunghezza, estremi
inclusi. Al compilatore spetta dimostrare entrambi i limiti anche quando il
sorgente omette le corrispondenti clausole `garantisce`.
I casi di [accettazione e rifiuto](specifica.md#ingressi-esito-e-controesempio)
permettono di distinguere una garanzia sul risultato da un controllo sui dati.

## Come leggere gli approfondimenti

Prendi una regola e chiediti quale controllo puoi ripetere sul tuo Mac.
La domanda cambia a seconda del capitolo.

| Ambito | Esempio | Come interpretarlo |
| --- | --- | --- |
| Regola della lingua | [Estremi dipendenti](grammatica.md#intervalli-dipendenti) | La validità del nome dipende dall’ordine dei parametri. |
| Obbligo sul programma | [Inclusione fra due firme](dipendenti.md) | La prova deve valere per ogni combinazione ammessa. |
| Scelta del compilatore | [Istruzioni e firma](catena.md) | Il controllo riguarda il codice emesso per la destinazione indicata. |
| Modello matematico proposto | [Assiomi](teoria.md) e [semantica operazionale](semantica.md) | Un teorema vale per i costrutti e le macchine definiti nelle sue ipotesi. |
| Obiettivo di progetto | [Autocompilazione](autocompilazione.md) e [risolutore](risolutore.md) | Il capitolo indica quale prova permetterà di dichiarare raggiunto il traguardo. |
| Misura sperimentale | [Tempi dopo una modifica](prestazioni.md) | Il risultato dipende da macchina, sorgente e condizioni della prova. |

Per seguire una garanzia dal sorgente ai byte, ricostruisci prima gli
[obblighi](obblighi.md), poi [ricontrolla la derivazione](prove.md) e
individua i controlli che precedono la [firma](catena.md).
Il [progetto](progetto.md) elenca le dipendenze ancora necessarie.

## Criteri per le revisioni

Quando proponi di cambiare una regola, indica a quali programmi si applica
e descrivi come cambia l’esecuzione. Precisa in quale ordine il programma
valuta i dati, quali risultati può osservare chi lo chiama e quando il
verificatore deve fermarsi.

Se gli esempi pubblicati producono lo stesso risultato con entrambe le
interpretazioni, cerca un dato che permetta di distinguerle. Se il valore
restituito coincide per ogni ingresso, chiediti quale altra informazione
vorresti osservare per capire quale regola è stata applicata.

Nel [primo programma](inizio.md) prova a chiamare `massimo(7, 7)`. Con
`primo > secondo` la funzione sceglie il secondo argomento. Con
`primo >= secondo` sceglie il primo. In entrambi i casi chi ha chiamato la
funzione riceve 7. Osservando soltanto quel numero è impossibile risalire al
ramo percorso.

Se ti interessa sapere anche da quale argomento proviene il valore,
devi rendere osservabile la posizione. La funzione potrebbe restituire una
[struttura](tipi.md) con due campi. Nell’esempio il primo conterrebbe 7, il
secondo indicherebbe la posizione dell’argomento scelto. Chi legge l’uscita
del programma riceverebbe allora due colonne. Le note alla nuova edizione
dovrebbero spiegare come aggiornare i programmi che ne aspettano una sola.

## Come citare una regola

Indica il numero dell’edizione, il capitolo e il titolo della sezione.
Per ottenere un collegamento diretto, seleziona il titolo della sezione e
copia l’indirizzo dalla barra del browser.
Verifica che il percorso contenga `/0.1.0/` e che dopo il segno `#` compaia
il nome della sezione. Chi apre il collegamento ritroverà la stessa regola
anche quando la pagina iniziale del manuale presenterà un’altra edizione.
La ricerca riguarda soltanto l’edizione che stai leggendo.

Quando citi un limite, indica dove viene stabilito. La [grammatica](grammatica.md)
determina quali forme puoi scrivere nel sorgente. I capitoli sui tipi e sulle
espressioni spiegano come interpretarle. Il capitolo sull’[esecuzione](esecuzione.md)
precisa come fornire i dati e leggere l’esito. Un limite operativo, come il
numero massimo di righe di un lotto, può cambiare anche se il linguaggio
continua ad ammettere esattamente gli stessi programmi.

## Crediti

TALE Contributors pubblica i testi e gli esempi con licenza Apache 2.0.
Il [marchio fra graffe](marchio.md) riprende il frontespizio tipografico
di TALE. Il paesaggio di copertina è un’illustrazione generata per il manuale.
I caratteri Bodoni Moda, Source Serif 4 e Source Sans 3 sono distribuiti
con licenza SIL Open Font License 1.1.
