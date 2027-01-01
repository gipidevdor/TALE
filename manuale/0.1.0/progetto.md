<!-- SPDX-License-Identifier: Apache-2.0 -->

# Le scelte di TALE

TALE deve permettere di scrivere in italiano un programma di sistema,
dichiararne il comportamento e consegnare insieme all’eseguibile una
dimostrazione controllabile. Vogliamo che la persona che legge il contratto
possa dire quali comportamenti ammette il programma e di quali ipotesi ha bisogno.

La prima destinazione è **un processo macOS su Apple Silicon**. Il linguaggio
deve poter descrivere anche un sistema operativo, un dispositivo o un servizio
distribuito. Per ora scegliamo ogni estensione in base a un programma che
possiamo compilare e osservare su questo Mac.

Il programma che guida lo sviluppo è il [compilatore stesso](autocompilazione.md).
Per una regola nuova chiediamo quale sua parte diventi scrivibile in TALE.
Il [lettore decimale](../../compilatore/scorri.tale) riconosce il segno,
controlla ogni cifra e rifiuta i valori fuori dai limiti a 64 bit.
Su macOS arm64 [avvio](../../compilatore/avvio.tale) riceve una richiesta per
modulo e offre anche la [codifica di una scelta](../../compilatore/seleziona.tale).
La [scansione](../../compilatore/avvio.tale) descrive in TALE anche il ciclo,
l’invariante e la misura decrescente. Restituisce il valore e la posizione
del primo byte libero nel sorgente. Per gli [identificatori](../../compilatore/carattere.tale) restituisce
l’inizio e la fine esclusiva in byte. Il [dizionario di avvio](../../compilatore/avvio.tale)
riconosce anche le parole chiave complete durante la stessa lettura. La [classe del primo byte](../../compilatore/separa.tale)
guida anche la lettura di spazi, commenti e operatori. Il [passo delle coordinate](../../compilatore/avvio.tale)
fornisce anche riga e colonna NFC per le diagnosi. Il [passo Unicode](../../compilatore/unicode.tale)
prepara la vista. TALE [decodifica i byte](../../compilatore/utf8.tale),
[espande](../../compilatore/espandi.tale), [ordina](../../compilatore/ordina.tale)
e [ricompone](../../compilatore/componi.tale) i nomi in forma NFC.
Su macOS arm64 TALE calcola la [precedenza e il livello minimo a destra](costruzione.md#come-si-raggruppano-le-espressioni)
di ogni operatore infisso moderno. Sceglie [come leggere gli atomi](costruzione.md#come-inizia-un-espressione)
e determina i [nodi degli operatori espliciti](costruzione.md#chi-costruisce-i-nodi-degli-operatori)
e i [nodi impliciti](costruzione.md#da-dove-vengono-i-nodi-impliciti).
Python raccoglie nomi, dati, coordinate e indici dei figli.
[Richieste](costruzione.md#come-si-preparano-i-comandi) calcola l’arità
e riunisce riga e colonna in un intero. Python controlla i comandi prima
di inviarli ad [arena](costruzione.md#dove-si-conservano-le-espressioni)
e verifica ogni collegamento sul nastro restituito. Le viste Python permettono
di leggere i nodi per indice durante la tipizzazione e le prove. Ciascun lotto
ammette fino a 65 535 comandi, contando insieme nodi e archi. Dopo il controllo
ogni nodo e ogni arco occupano 32 byte ciascuno, oltre allo spazio per i
simboli, gli indici e le viste. Python gestisce ancora il primo avvio,
la raccolta dei legami, l’espansione dei tipi e i controlli semantici.
[Ruoli](../../compilatore/ruoli.tale) distingue i riferimenti e le dichiarazioni
in base ai nomi visibili. [Delimitatori](../../compilatore/delimitatori.tale)
decide quando avanzare e quale errore ha precedenza.
[Fasi](../../compilatore/fasi.tale) decide quando fermare un’espressione e
quale clausola leggere dopo la firma di una funzione. [Confini](../../compilatore/confini.tale)
collega le graffe dei blocchi durante la raccolta delle firme.

Su Apple Silicon `make rilettura` ricostruisce [tre generazioni del lettore](autocompilazione.md#come-si-ricostruiscono-tre-generazioni-del-lettore)
e confronta i file completi prima della firma. Ogni generazione compila ed
esegue anche una funzione nuova e rifiuta la versione con il confronto invertito.

## Due traguardi di autonomia, in ordine

1. **Compilare TALE con TALE.** Il compilatore e le librerie si ricostruiscono
   dai sorgenti. Le ultime due generazioni coincidono prima della firma.
   In questa fase può ancora servire Z3 per cercare le dimostrazioni.
2. **[Riscrivere Z3 in TALE](risolutore.md).** La catena completa deve
   ricostruirsi, verificarsi e produrre un programma nuovo senza Z3 esterno.
   La copertura delle teorie generali va misurata a parte.

La lingua deve essere semplice da leggere già nel primo passo.
La [sintassi per le chiamate](sintassi.md) specifica anche
come decidere fra due letture della stessa frase.

## Quali affermazioni si possono fare

| Stato | Significato | Evidenza necessaria |
| --- | --- | --- |
| Disponibile | Un utente può esercitare la capacità dal comando pubblico | Sorgente, comando, esito e caso di rifiuto ripetibili |
| Verificato sul modello | Vale una proprietà precisa per tutti gli ingressi specificati | Enunciato, dominio, ipotesi, versione del modello e controllo riuscito |
| Obiettivo | La proprietà è richiesta per una futura versione | Caso che la rende necessaria e criterio che potrebbe smentirla |

**Profilo attuale.** Un ingresso pubblico e fino a quindici funzioni private.
La funzione pubblica può ricevere da uno a 256 interi e restituire un
valore di tipo concreto. In [segmento](../../esempi/segmento.tale) la distanza
fra gli estremi determina la riserva. In [cammino](../../esempi/cammino.tale)
la privata riceve quattro argomenti e sceglie di quanto avanzare. Le firme
con tipi composti ammettono fino a 256 parole complessive in ingresso. In [esito](../../esempi/esito.tale) riceve una struttura e
restituisce una variante parametrizzata con un intero. I [valori composti](esecuzione.md#tradurre-la-firma-in-colonne)
occupano fino a 128 parole ciascuno, anche quando si annidano. In
[lista](../../esempi/lista.tale) la capienza esplicita consente otto nodi
e una parola terminale. La [variante lineare](../../esempi/conta.tale) può invece consumare
un nodo alla volta senza capienza dichiarata. La [ricorsione in coda](../../esempi/trasferisci.tale)
richiede la [prova di terminazione](obblighi.md) e riusa lo spazio del passo.
Per gli [alberi binari](../../esempi/cardinalità.tale) la misura conta i nodi
interni e cala su entrambi i figli. Fuori coda, [somma](../../esempi/somma.tale)
usa un accumulatore e [fibonacci](../../esempi/fibonacci.tale) conserva le chiamate
in una [pila verificata](permessi.md).
Con [consegna](../../esempi/consegna.tale) strutture e varianti di dimensioni
diverse attraversano la ricorsione diretta e reciproca. In [turni](../../esempi/turni.tale)
tre chiamate nello stesso passo producono due strutture e una variante.
La verifica tratta insieme i campi di ogni visita e prova la discesa su ogni arco.
In [gradini](../../esempi/gradini.tale) un campo del primo risultato determina
sia la scelta del ramo sia l’argomento della seconda visita. La prova copre
anche il caso in cui nessun argomento di quella visita viene calcolato.
La [ricorsione reciproca](../../esempi/andata.tale) permette di alternare
più funzioni. In [bilancio](../../esempi/bilancio.tale) si passa da cinque
parametri a due e viceversa. Ogni funzione dichiara la propria misura. Il passo può conservare
[tre o più risultati](../../esempi/tribonacci.tale) prima di riprendere il calcolo.
Su macOS arm64 `--compila --lotto FILE` usa il programma nativo
anche per le firme composte, con un risultato completo per riga. L’ordine dei campi, l’indice
dell’alternativa e i dati inattivi a zero rendono controllabile lo scambio
tra il programma e chi lo invoca. Il compilatore specializza le funzioni
private per i tipi richiesti alle chiamate. [Massimo](../../esempi/massimo.tale) accetta
tutte le coppie di valori. Nel corpo, `sia` dà un nome locale a un calcolo.
Con `usa` il sorgente principale può richiamare una funzione dichiarata
in un altro file della stessa cartella.

L’ingresso pubblico può anche ricevere una o due sequenze di interi. In
[sequenza](../../esempi/sequenza.tale), `per ogni` abbina un segnale e un
fondo alla stessa posizione e applica il contratto di `intensità`.
Il [comando per i lotti](prestazioni.md) riceve una riga di testo per
posizione e conserva l’ordine dei risultati.

Con il solo sorgente o con `--interpreta`, `talec` verifica i contratti con Z3
ed esegue in Python la funzione pubblica su ogni riga dell’ingresso ordinario.
Con `--lotto FILE` interpreta le righe del file. Entrambe le forme accettano
valori composti e sequenze. Per ottenere il canale di scansione dei byte
usa `--compila --scansione` oppure `-o PROGRAMMA --scansione`.

Con `--compila` o `-o PROGRAMMA`, il comando scrive direttamente codice AArch64 e un’immagine Mach-O, rilegge
le istruzioni delle espressioni e firma localmente il file. Le garanzie sul
risultato si ottengono per gli ingressi ammessi. La [verifica](obblighi.md)
precisa come trattare anche gli ingressi rifiutati.

## Requisiti di arrivo

| Capacità richiesta | Cosa deve riuscire | Prova di accettazione |
| --- | --- | --- |
| Italiano preciso e lingua di sistema | Espressioni, funzioni componibili, dati composti, tipi generici, interfacce, moduli, errori, calcolo a basso livello e concorrenza. Ogni frase ha una lettura determinata. | Un lettore, un compilatore e un servizio composti con gli stessi costrutti. Un nome ambiguo produce una diagnosi localizzata. [Lingua attuale](lingua.md) |
| Sicurezza della memoria predefinita | Proprietà, prestiti, durate e assenza di comportamento indefinito. Per il codice ordinario il compilatore deve risolvere automaticamente gli obblighi di sicurezza. Le operazioni privilegiate richiedono una giustificazione locale. | Una vista resta valida sul percorso ammesso. Si respingono una vista scaduta, un conflitto fra scrittori e un accesso privo di prova anche nel codice di basso livello. [Memoria](permessi.md) |
| Correttezza funzionale | Contratti per funzioni e tipi, invarianti di rappresentazione, varianti di terminazione, permessi, effetti osservabili e specifiche matematiche riutilizzabili. | Due algoritmi soddisfano la stessa specifica indipendente. Una modifica del calcolo che viola la specifica blocca l’emissione. [Prove](prove.md) |
| Prove controllabili | Teoria dei tipi dipendenti, nucleo ridotto, lemmi, ricerca automatica e dimostrazioni esplicite. Il controllore verifica anche ciò che propongono gli strumenti esterni. | Ricontrollare da zero una prova con il risolutore disattivato. Alterare un termine o importare un assioma non ammesso deve bastare a respingerla. |
| Compilazione verificata | Semantica del sorgente e della rappresentazione intermedia, preservazione di ogni passaggio fino ai byte caricati. Sia il generatore rapido sia quello ottimizzante devono soddisfare lo stesso contratto. | Derivare il comportamento di un eseguibile dal significato della funzione. Giustificare la rimozione di ogni controllo e rifiutare un salto alterato. [Catena nativa](catena.md) |
| Modello eseguibile della macchina | Definire le istruzioni AArch64 utilizzate, il caricamento Mach-O, la pila, le chiamate e gli eventi del processo. Esplicitare le assunzioni sul sistema. | Confrontare le tracce del modello e del Mac per ingresso, risultato, rifiuto ed errore di sistema. Collegare il modello al teorema di compilazione. |
| Autonomia | Scrivere il compilatore e le librerie fondamentali in TALE. Ricostruire la catena da sorgenti con una base iniziale dichiarata e controllabile. | Due generazioni consecutive producono gli stessi byte prima della firma. Una ricostruzione indipendente ripete il controllo delle prove. |
| Velocità e scala | Tempo di modifica breve, esecuzione competitiva, verifica parallela per dichiarazione e recupero dei soli risultati ancora validi. | Rispettare le [misure concordate](prestazioni.md) a parità di proprietà dimostrate, anche dopo una modifica che invalida un lemma condiviso. |

## Che cosa promette un programma

Il [sistema assiomatico di TALE](teoria.md) propone un significato del
calcolo indipendente dal modo in cui lo si esegue. Interprete e compilatore
devono dimostrare separatamente la corrispondenza con quel significato.
Il profilo elettronico entra quando colleghiamo il modello della macchina
al dispositivo fisico.

Nelle firme scalari il [tipo di un intero](grammatica.md#intervalli-dipendenti)
può dipendere dai parametri precedenti. In [restanti](../../esempi/restanti.tale)
il numero di elementi letti è al massimo la lunghezza ricevuta.
Il [certificato di inclusione](prove.md#controllare-le-inclusioni-senza-z3)
giustifica sia la sottrazione a 64 bit sia i due estremi del risultato.
La [teoria generale dei tipi dipendenti](prove.md#un-nucleo-per-i-tipi-dipendenti)
resta un obiettivo di progetto.

Nei [blocchi locali](permessi.md#quando-posso-tornare-a-scrivere) TALE
controlla il trasferimento della proprietà, la durata dei prestiti per
intervallo e il rilascio su ciascuna uscita. In [prestito](../../esempi/prestito.tale)
l’origine si può riscrivere soltanto quando il ramo non richiede più la vista.
Le prove precedono la firma anche se il valore scritto viene eliminato.
In [viste](../../esempi/viste.tale) il compilatore deduce il parametro da cui
deriva la porzione restituita da ogni funzione privata e ne verifica la durata.
In [finestra](../../esempi/finestra.tale) l’ingresso sceglie il byte prestato.
La prova copre le chiamate acicliche nello stesso modulo e fino a 64 percorsi
locali, contando le posizioni ammesse insieme ai bivi.

Nel profilo futuro la sicurezza di memoria vale anche per le funzioni prive
di una promessa funzionale scritta a mano. Oggi il lettore esige almeno una clausola
`garantisce`. Se manca `richiede`, ogni ingresso rappresentabile è ammesso. Per estendere il profilo senza sorprendere
chi legge, il compilatore dovrà mostrare il contratto effettivo, comprese
ipotesi implicite, effetti ammessi e proprietà ancora da dimostrare.

Distinguiamo il valore restituito, l’assenza di errori, la terminazione e
il consumo di risorse. Una funzione che legge può restare in attesa. Una
funzione totale su dati in memoria deve concludere il calcolo per ogni dato
ammesso. Un contratto sul risultato da solo lascia aperti il tempo di risposta
e l’esaurimento di memoria. Ogni chiamata esterna porta con sé le assunzioni
sulla risposta, sulle modifiche allo stato e sull’eventuale blocco.

L’obiettivo per un programma concorrente è la sicurezza per ogni pianificazione
ammessa. Il progresso richiede ipotesi separate. Per dati riservati occorrerà
specificare quali osservazioni, incluse eventualmente le durate, siano ammesse.
Un’esecuzione locale corretta dà evidenza sul caso eseguito. Il teorema è
sempre relativo alla semantica e alle ipotesi dichiarate.

## Ordine di lavoro

Una modifica può avanzare su più fronti. Il criterio per scegliere è il primo
programma utile che diventa verificabile. Il criterio per concludere è il
tentativo concreto di smentire la nuova proprietà.

| Passo | Programma e risultato osservabile | Variante che deve fallire |
| --- | --- | --- |
| Adesso | [Massimo](../../esempi/massimo.tale), [gradino](../../esempi/gradino.tale), [modulo](../../esempi/modulo.tale), [quadrato](../../esempi/quadrato.tale) e [dispari](../../esempi/dispari.tale) compilati con i loro contratti | La funzione a gradini restituisce 7 per l’indice 5, oppure il quadrato supera il limite |
| Disponibile | [Area](../../esempi/area.tale) usa due funzioni nello stesso sorgente. Un calcolo richiama il quadrato e usa la garanzia del chiamato. Si prova il requisito al punto di chiamata. | Il chiamante ammette 3 037 000 500 oppure usa una garanzia assente |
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

Le chiamate di `area` e `avvio` offrono anche un banco di prova per lo sviluppo incrementale.
Se un calcolo cambia e mantiene la propria interfaccia dimostrata, il chiamante
dovrebbe conservare la sua dimostrazione. Se cambia la promessa che usa,
il verificatore deve riesaminare proprio quel passaggio.

## Programmare anche senza scrivere una prova a mano

Un autore dovrebbe poter iniziare con un calcolo ordinario e ricevere subito
controlli di tipi e memoria. Il livello seguente aggiunge promesse sul valore.
Gli invarianti e i lemmi entrano quando l’automazione ha bisogno di aiuto.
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

La [lingua](lingua.md) e la [verifica](obblighi.md) descrivono il profilo
eseguibile. I requisiti di questa pagina guidano il lavoro successivo.
Una sintassi proposta diventa disponibile quando una modifica coerente
aggiorna semantica, compilatore, casi positivi e negativi e guida pubblica.
Se una prova e la descrizione divergono, conserva il caso che le distingue
e risolvi il conflitto prima di ampliare il profilo. Le proposte tecniche
restano nei documenti di materia fino a quel momento.
