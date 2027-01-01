<!-- SPDX-License-Identifier: Apache-2.0 -->

# Le scelte di TALE

Chi legge un programma di sistema deve poter prevederne il comportamento
anche nei casi limite. Se il programma legge un numero da un file, per
esempio, ci interessa sapere quali cifre accetta, dove si ferma e che cosa accade
quando il numero supera il massimo rappresentabile. In TALE scriviamo in italiano sia il calcolo sia il contratto
che risponde a queste domande. L’obiettivo è consegnare insieme all’eseguibile
una dimostrazione che chi lo riceve possa controllare in modo indipendente.

La prima piattaforma per i programmi nativi è **macOS su Apple Silicon**. In futuro vogliamo poter descrivere anche
il comportamento di sistemi operativi, dispositivi e servizi distribuiti.

Per vedere come scegliamo il prossimo costrutto, segui la lettura di
`123 + 4`. Il [lettore](lettore.md) deve consegnare a chi prosegue la
scansione sia il numero 123 sia la posizione dello spazio che lo segue.
Se restituisse il valore corretto ma oltrepassasse il segno `+`, cambierebbe
il significato dell’espressione. Un esempio così piccolo ci obbliga a
specificare insieme il risultato, il tratto di memoria che la funzione può
leggere e il punto in cui deve fermarsi.

## Due traguardi di autonomia, in ordine

1. **Compilare TALE con TALE.** Il compilatore e le librerie si ricostruiscono
   dai sorgenti. Per controllare il risultato, usiamo il compilatore appena
   costruito per compilare di nuovo gli stessi sorgenti. Le ultime due
   generazioni devono produrre eseguibili identici byte per byte prima
   dell’apposizione della firma.
   In questa fase può ancora servire Z3 per cercare le dimostrazioni.
2. **[Riscrivere Z3 in TALE](risolutore.md).** La catena completa deve
   ricostruirsi, verificarsi e produrre un programma nuovo senza Z3 esterno.
   La copertura delle teorie generali va misurata a parte.

Vogliamo che chi scrive il suo primo programma possa leggere la firma e
ricostruire il significato della chiamata senza consultare il compilatore.
La [sintassi per le chiamate](sintassi.md) specifica anche
come decidere fra due letture della stessa frase.

## Quali affermazioni si possono fare

| Stato | Significato | Come controllarla |
| --- | --- | --- |
| Disponibile | Puoi riprodurre il comportamento con il comando indicato | Sorgente, comando, esito e caso di rifiuto ripetibili |
| Verificato sul modello | Vale una proprietà precisa per tutti gli ingressi specificati | Enunciato, dominio, ipotesi, versione del modello e controllo riuscito |
| Obiettivo | La proprietà è richiesta per una futura versione | Caso che la rende necessaria e criterio che potrebbe smentirla |

Considera la frase «TALE compila il proprio lettore». Per valutarla,
chiediti quali operazioni servono per ripetere l’esperimento. La
[ricostruzione di tre generazioni](autocompilazione.md#come-si-ricostruiscono-tre-generazioni-del-lettore)
permette di confrontare i file prima della firma. Per stabilire quanto
manca al primo traguardo occorre anche sapere chi prepara i dati e chi
controlla la risposta.

| Fase | Che cosa puoi esaminare | Domanda per valutare l’autonomia |
| --- | --- | --- |
| [Lettura](lettore.md) | Byte, nomi normalizzati e coordinate | Quale componente associa il nome riconosciuto alla sua posizione nel file originale? |
| [Costruzione dell’albero](costruzione.md) | Operatori, operandi e collegamenti | Quale componente riunisce i nodi e controlla i riferimenti tra loro? |
| [Verifica](obblighi.md) | Ipotesi e proprietà da dimostrare | Quali obblighi richiedono ancora un risolutore esterno? |
| [Traduzione](catena.md) | Istruzioni, file eseguibile e firma | Quale componente verifica che ogni istruzione corrisponda al calcolo richiesto? |

Il capitolo sull’[autocompilazione](autocompilazione.md) identifica le
operazioni che richiedono ancora Python. Per controllare le capacità di
un programma ordinario, consulta i [limiti delle firme](esecuzione.md#calcolare-la-dimensione-ammessa),
le [chiamate ricorsive](ricorsione.md) e le [modalità di esecuzione](comando.md).

## Requisiti di arrivo

Per ogni obiettivo la terza colonna indica come stabilire se una nuova
versione ha raggiunto il risultato richiesto.

| Obiettivo | Che cosa deve consentire TALE | Prova di accettazione |
| --- | --- | --- |
| Programmazione di sistema in italiano | Espressioni, funzioni componibili, dati composti, tipi generici, interfacce, moduli, errori, calcolo a basso livello e concorrenza. Per ogni frase la grammatica stabilisce come raggruppare le parole. | Scrivere un lettore, un compilatore e un servizio con gli stessi costrutti. Un nome ambiguo produce una diagnosi localizzata. [Lingua attuale](lingua.md) |
| Sicurezza della memoria garantita per impostazione predefinita | Proprietà, prestiti e durate che escludano comportamenti indefiniti. Per il codice ordinario il compilatore deve risolvere automaticamente gli obblighi di sicurezza. Le operazioni privilegiate richiedono una giustificazione locale. | Una vista resta valida sul percorso ammesso. Il compilatore respinge l’uso di una vista scaduta, due scritture incompatibili e un accesso privo di giustificazione anche nel codice di basso livello. [Memoria](permessi.md) |
| Correttezza funzionale | Contratti per funzioni e tipi, invarianti di rappresentazione, varianti di terminazione, permessi, effetti osservabili e specifiche matematiche riutilizzabili. | Due algoritmi soddisfano la stessa specifica indipendente. Una modifica del calcolo che viola la specifica blocca l’emissione. [Prove](prove.md) |
| Prove controllabili | Teoria dei tipi dipendenti, nucleo ridotto, lemmi, ricerca automatica e dimostrazioni esplicite. Il controllore verifica anche ciò che propongono gli strumenti esterni. | Ricontrollare da zero una prova con il risolutore disattivato. Alterare un termine o importare un assioma non ammesso deve bastare a respingerla. |
| Compilazione verificata | Semantica del sorgente e della rappresentazione intermedia, preservazione di ogni passaggio fino ai byte caricati. Sia il generatore rapido sia quello ottimizzante devono soddisfare lo stesso contratto. | Derivare il comportamento di un eseguibile dal significato della funzione. Giustificare la rimozione di ogni controllo e rifiutare un salto alterato. [Catena nativa](catena.md) |
| Modello eseguibile della macchina | Definire le istruzioni AArch64 utilizzate, il caricamento Mach-O, la pila, le chiamate e gli eventi del processo. Esplicitare le assunzioni sul sistema. | Confrontare le tracce del modello e del Mac per ingresso, risultato, rifiuto ed errore di sistema. Collegare il modello al teorema di compilazione. |
| Autonomia | Scrivere il compilatore e le librerie fondamentali in TALE. Ricostruire la catena da sorgenti con una base iniziale dichiarata e controllabile. | Due generazioni consecutive producono gli stessi byte prima della firma. Una ricostruzione indipendente ripete il controllo delle prove. |
| Prestazioni al crescere del progetto | Tempo di modifica breve, esecuzione competitiva, verifica parallela per dichiarazione e recupero dei soli risultati ancora validi. | Rispettare le [misure concordate](prestazioni.md) a parità di proprietà dimostrate, anche dopo una modifica che invalida un lemma condiviso. |

## Che cosa promette un programma

Per giudicare una garanzia occorre sapere che cosa può osservare chi usa
il programma. In [`restanti`](../../esempi/restanti.tale) il risultato è la differenza
fra la lunghezza e il numero di elementi letti. Il
[certificato di inclusione](prove.md#controllare-le-inclusioni-senza-z3)
permette di controllare gli estremi del risultato. Per una funzione che
presta un intervallo di memoria, il chiamante deve anche sapere da quale
blocco proviene la vista e [quando potrà tornare a scrivere](permessi.md#quando-posso-tornare-a-scrivere).

Il passaggio dal programma al dispositivo richiede due ulteriori verifiche.
La [correttezza della traduzione](correttezza.md) riguarda il comportamento
previsto dal modello. Le [ipotesi sui circuiti](elettronica.md) precisano
in quali condizioni possiamo attribuire quel comportamento alla macchina
fisica.

Per le prossime versioni vogliamo che il compilatore controlli anche gli
accessi alla memoria delle funzioni per cui nessuno ha ancora specificato il
risultato atteso. Chi legge una diagnosi dovrà poter ricostruire il contratto
effettivo della funzione. Il compilatore dovrà indicare quali ipotesi ha dedotto
dalla firma, quali modifiche dello stato sono consentite e quali proprietà
restano da dimostrare.

Distinguiamo il valore restituito, l’assenza di errori, la terminazione e
il consumo di risorse. Una funzione che legge può restare in attesa. Una
funzione totale su dati in memoria deve concludere il calcolo per ogni dato
ammesso. Un contratto sul risultato da solo lascia aperti il tempo di risposta
e l’esaurimento di memoria. Ogni chiamata esterna porta con sé le assunzioni
sulla risposta, sulle modifiche allo stato e sull’eventuale blocco.

Immagina due attività che tentano di scrivere nello stesso spazio di memoria.
Per garantire la sicurezza occorre dimostrare che ogni ordine di esecuzione
ammesso rispetta i permessi di scrittura. Per dimostrare che entrambe le
attività riusciranno prima o poi a scrivere, bisogna anche precisare con
quale criterio il sistema concede loro il tempo di esecuzione.

Quando un programma elabora dati riservati, ci interessa anche ciò che
un osservatore può ricavare dal tempo di esecuzione. Per esempio, una ricerca
che si ferma al primo byte diverso impiega più tempo quando due dati hanno un
prefisso lungo in comune. Prima di dimostrare una proprietà di riservatezza
occorre decidere se l’osservatore è autorizzato a conoscere la lunghezza di
quel prefisso.

Se una prova sul Mac dà il risultato atteso, hai verificato quel caso su
quella macchina. Per estendere la conclusione a tutti gli ingressi ammessi
occorre dimostrare un teorema e indicare con precisione quali regole di
esecuzione e quali ipotesi sul sistema siano state usate.

## Ordine di lavoro

Scegli un caso nella seconda colonna e riproduci il difetto indicato nella
terza. Se il risultato sembra ancora corretto, controlla prima che il contratto
o la prova distinguano le due versioni.
Le righe contrassegnate come disponibili descrivono esperimenti ripetibili oggi.
Le ultime righe indicano come riconosceremo il raggiungimento dei prossimi
traguardi.

| Stato o traguardo | Programma e risultato osservabile | Errore da rilevare |
| --- | --- | --- |
| Disponibile | [Massimo](../../esempi/massimo.tale), [gradino](../../esempi/gradino.tale), [modulo](../../esempi/modulo.tale), [quadrato](../../esempi/quadrato.tale) e [dispari](../../esempi/dispari.tale) compilati con i loro contratti | La funzione a gradini restituisce 7 per l’indice 5, oppure il quadrato supera il limite |
| Disponibile | [Area](../../esempi/area.tale) usa due funzioni nello stesso sorgente. Un calcolo richiama il quadrato e usa la garanzia della funzione chiamata. Si prova il requisito al punto di chiamata. | Il chiamante ammette 3 037 000 500 oppure usa una garanzia assente |
| Disponibile | [Avvio](../../compilatore/avvio.tale) importa quattro funzioni con `usa`. Il compilatore verifica le dipendenze prima di tradurre le chiamate. | Il primo file richiede due volte la stessa funzione oppure il contratto di `avvio` ammette un codice fuori intervallo |
| Disponibile | Con `printf '12 7\n-2 0\n' \| ./talec esempi/sequenza.tale` il programma restituisce 20 e 0, in ordine. | Sostituisci la seconda riga con `501 0`. L’intero lotto viene rifiutato prima di stampare risultati. |
| Disponibile | `printf '3\n0\n' \| ./talec esempi/quadrato.tale` stampa 9 e 0 su due righe senza creare un eseguibile. | Sostituisci lo zero con `-1`. Il comando termina con codice 1 e scarta anche il primo risultato. |
| Disponibile | [Il ciclo TALE](../../compilatore/avvio.tale) legge il sorgente da una posizione assoluta, calcola il valore e lascia disponibile il separatore | La guardia ammette l’indice finale o il passo accetta 2⁶³ positivo |
| Disponibile | TALE restituisce [i confini dei nomi](../../prove/test_identificatori.py) nel sorgente, comprese le direttive `usa` | Perde un accento o consuma il separatore dopo il nome |
| Disponibile | [Il lettore](../../prove/test_separazione.py) riconosce spazi, commenti e operatori | Una barra sola salta il resto della riga o `> =` diventa `>=` |
| Disponibile | [TALE calcola la precedenza e il minimo a destra](../../compilatore/precedenza.tale) per la grammatica moderna | `2 + 3 * 4` vale 20 anziché 14, `8 - 3 - 1` vale 6 anziché 4 oppure `A implica B implica C` si raggruppa da sinistra |
| Disponibile | [TALE determina i nodi](../../compilatore/nodi.tale) di `A implica B` con figli 1 e 2 | `105 109 1 2` produce una risposta diversa da `110 1 0 111 -1 2` oppure `non` accetta due operandi |
| Disponibile | [TALE sceglie come leggere un atomo](../../compilatore/atomi.tale) | `-3` diventa una negazione su un nodo separato oppure `non x == y` si legge `(non x) == y` |
| Disponibile | [TALE costruisce i nodi impliciti](../../compilatore/impliciti.tale) di un caso intero di `esamina` | `5 1 2 3 4` produce una risposta diversa da `61 1 2 0 63 -1 3 4` |
| Disponibile | [Richieste](../../compilatore/richieste.tale) ricava dai due usi dello zero in `vero` un confronto di arità 2 | Il confronto perde un operando oppure accetta se stesso come secondo figlio |
| Disponibile | [Arena](../../compilatore/arena.tale) conserva un solo figlio per i due usi di `y` in `sia y = x + 1` seguito da `y + y` | La [prova del lettore](../../prove/test_arena_lettore.py) trova due viste distinte oppure perde la posizione del primo `+` |
| Disponibile | [Il nucleo calcola riga e colonna](../../prove/test_coordinate.py) | Una lettera decomposta sposta la diagnosi sul carattere successivo |
| Disponibile | [TALE decodifica UTF-8](../../compilatore/utf8.tale) e [ricompone in NFC](../../compilatore/componi.tale) | Un surrogato diventa un nome oppure due accenti della stessa classe si scavalcano |
| Disponibile | Il nucleo ricontrolla la derivazione di [dispari](../../esempi/dispari.tale) e [i due esiti del quadrato](risolutore.md#la-prima-domanda-che-deve-risolvere) senza Z3 | Altera il segno di un lemma, aggiungi un assioma o presenta un valore ammesso il cui quadrato entra in 64 bit come controesempio |
| Disponibile | [Il nucleo genera la prova di massimo](prove.md#come-controllare-il-massimo-di-due-interi-senza-z3) e ricontrolla i controesempi sui due rami senza Z3 | Inverti la guardia oppure elimina solo il caso di parità da una disgiunzione |
| Dati e controllo | Un lettore di numeri con ciclo, invariante sui prefissi e vista presa in prestito riconosce i due estremi degli interi | Una cifra oltre il massimo, un byte non inizializzato o una vista dopo il rilascio |
| Dal calcolo alla macchina | Un compilatore di espressioni produce un Mach-O che stampa quanto stabilito dalla semantica, anche sotto ottimizzazione | Si modifica un indirizzo d’ingresso, una condizione o il codice d’uscita |
| Scala | Lo stesso decodificatore di flussi ha una versione semplice e una vettoriale con uguale specifica, poi una versione concorrente | Un ingresso troncato o una scrittura fuori dalla parte concessa |
| Autocompilazione | Il lettore, il controllo dei tipi, le prove e il generatore compongono il compilatore scritto in TALE | Un modulo non provato viene collegato oppure un codice vecchio viene associato a una nuova prova |
| Risolutore scritto in TALE | Il compilatore, le librerie e il risolutore si ricostruiscono insieme, con ricontrollo indipendente delle prove | Una risposta priva di giustificazione tenta di autorizzare il compilatore successivo |

Per capire quali dimostrazioni restano valide dopo una modifica locale,
parti dalle chiamate che compaiono in `area` e `avvio`. Immagina di sostituire
il corpo di `quadrato` con un calcolo equivalente. Bisogna dimostrare di nuovo che quel corpo rispetta il contratto.
Se la dimostrazione di `area` usa soltanto il contratto di `quadrato` e quel
contratto è rimasto identico, la dimostrazione di `area` dovrebbe poter essere
riutilizzata. Se invece elimini una garanzia su cui si fonda il ragionamento
di `area`, il verificatore deve riesaminare proprio il passaggio che ne faceva
uso.

## Programmare anche senza scrivere una prova a mano

Immagina di scrivere un lettore che deve estrarre il primo byte di una riga.
Il compilatore dovrebbe verificare subito che la memoria sia accessibile e
chiederti che cosa deve accadere se la riga è vuota.

Per una funzione che converte una cifra puoi limitare
il dominio ai byte compresi fra 48 e 57, che sono i codici ASCII delle cifre
da `0` a `9`.
Chi chiama la funzione deve quindi accertarsi che il byte rappresenti una cifra.
A chi scrive la funzione spetta dimostrare che, su ciascuno dei dieci ingressi
ammessi, il numero restituito corrisponde alla cifra letta.

Chi programma dovrebbe poter precisare queste proprietà per gradi.
Per aiutare il verificatore a seguire un ciclo puoi dichiarare
un **invariante**, cioè una proprietà che il ciclo conserva a ogni passo.
Se la stessa proprietà aritmetica ti serve in più punti, puoi dimostrarla
una volta come **lemma** e citarla dove occorre.
La stessa lingua deve permettere sia di scrivere un lettore di file sia di
dimostrare un’identità indipendente dal programma e riusarla in una libreria.

Per portare codice già esistente si studierà un profilo di compatibilità con
un sottoinsieme dichiarato di Rust. La traduzione dovrà spiegare gli effetti
sugli interi, i prestiti e i punti in cui l’esecuzione può arrestarsi.
I sorgenti TALE ordinari mantengono un’unica grammatica italiana. Il primo
caso utile sarà importare un elaboratore di byte e verificarne l’assenza di
accessi fuori limite senza imporre lemmi a chi lo usa. Le ipotesi relative
a codice esterno dovranno comparire nel resoconto di verifica.

## Come cambiano le regole

La [guida alla lingua](lingua.md) e il capitolo sugli [obblighi](obblighi.md)
descrivono le funzionalità che puoi già usare. I requisiti di questa pagina guidano il lavoro successivo.
Una sintassi proposta diventa disponibile quando una modifica coerente
aggiorna semantica, compilatore, casi positivi e negativi e guida pubblica.
Se una prova e la descrizione divergono, conserva il caso che le distingue
e risolvi il conflitto prima di ampliare il profilo. Le proposte tecniche
restano contrassegnate come tali nei capitoli dedicati.
