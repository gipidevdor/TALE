<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chi può leggere, scrivere e liberare la memoria?

Scegli un byte nel [blocco locale](memoria.md#riservare-scrivere-e-leggere).
Chi lo inizializza? Quali nomi permettono di leggerlo? Da quale riga puoi
tornare a scriverlo? Se una [funzione restituisce una vista](viste.md#restituire-una-porzione),
segui lo stesso byte dall’argomento al risultato e poi fino all’ultima
lettura nel chiamante.

Il compilatore ricostruisce i percorsi a partire dal corpo della funzione.
Per ogni byte controlla l’inizializzazione, il trasferimento della proprietà e
la durata dei permessi. Z3 cerca un accesso che violi queste regole.
Quando il blocco locale esce dal suo ambito, il rilascio è automatico.
Il programma restituisce il valore calcolato.

I primi esempi descrivono i controlli disponibili sui blocchi locali, sulla
ricorsione e sulle sequenze. La sezione sulle
[interfacce di sistema](#come-estendere-i-prestiti-alle-interfacce-di-sistema)
introduce le proposte per estendere queste garanzie.

## Quando posso tornare a scrivere?

In [prestito](../../esempi/prestito.tale) il tono di un pixel varia da 0 a 255.
Il negativo del nero è bianco e quello del bianco è nero. Leggi il corpo
della funzione come una sequenza di passaggi.

```tale frammento
sia dati = spazio(8)
scrivi dati[0] = tono
sia blocco = sposta dati
sia ingresso = osserva blocco[0, 4]
sia uscita = modifica blocco[4, 8]
scrivi uscita[0] = 255 - ingresso[0]
se tono == 0 {
    scrivi blocco[4] = 255
    blocco[4]
} altrimenti {
    uscita[0]
}
```

All’inizio `dati` possiede otto byte. Dopo `sposta` il proprietario si chiama
`blocco`. Il byte zero conserva il tono. La prima vista copre i byte da 0 a 3
e la seconda quelli da 4 a 7. Le due porzioni sono disgiunte. Per individuare
un byte di `uscita` aggiungi quattro al suo indice locale. Per esempio,
`uscita[0]` e `blocco[4]` indicano lo stesso byte.

Segui separatamente i due percorsi che partono dal bivio.

- Se il tono è zero, la scrittura che precede il bivio è l’ultimo uso di
  `uscita`. Il prestito esclusivo finisce lì, perciò il proprietario può
  scrivere di nuovo sul byte 4.
- Per gli altri toni il programma legge `uscita[0]` nel ramo alternativo.
  Lungo questo percorso il prestito resta vivo fino alla lettura.

Ora cambia nel solo primo ramo la lettura finale da `blocco[4]` a `uscita[0]`.
La scrittura precedente tramite il proprietario entra in conflitto con il
prestito perché il nuovo ultimo uso viene dopo la scrittura. Il compilatore
indica la dichiarazione della vista, l’accesso illegittimo e l’ultimo uso.

### Quali diritti ha un nome?

| Espressione | Diritto o effetto |
| --- | --- |
| `sia dati = spazio(8)` | Proprietà esclusiva. Gli otto byte sono da inizializzare. |
| `sia copia = dati[0]` | Se il byte è stato scritto, ne copia il valore in un intero. Le scritture successive conservano il valore di `copia`. |
| `sia nuovo = sposta dati` | Trasferisce la proprietà. Consuma il diritto di usare `dati` e richiede la fine dei prestiti ancora necessari. |
| `sia v = osserva dati` | Permette letture condivise. Ogni scrittura sui byte osservati attende l’ultimo uso. |
| `sia v = modifica dati[2, 6]` | Riserva i byte da 2 a 5 in esclusiva. Il proprietario conserva i byte esterni. |
| `sia w = osserva v[1, 3]` | Prende in prestito i byte 3 e 4 di `dati`. L’ultimo uso di `w` prolunga il permesso di `v`. |
| `scrivi v[0] = 42` | Inizializza il primo byte della vista o ne sostituisce il valore. |

Il [controllore dei prestiti](../../tale/prestiti.py) esamina ogni percorso due
volte. Prima risale dalla fine verso l’inizio per trovare l’ultimo uso di
ciascuna vista e delle viste che ne derivano. Poi ripercorre gli accessi
nell’ordine di esecuzione. Più viste di sola lettura possono condividere
un byte. Per scriverlo serve un permesso esclusivo. Una vista derivata
sospende gli accessi incompatibili dell’origine sulla porzione che controlla.

Dopo l’ultimo uso della vista e delle sue derivate il prestito scade.
Il nome rimane visibile fino alla graffa che chiude il blocco.

All’uscita da un ramo il programma rilascia i blocchi locali nell’ordine
inverso rispetto alle dichiarazioni. Se la proprietà è passata di mano,
il rilascio spetta all’ultimo proprietario. Puoi restituire un intero letto
prima della chiusura. Il compilatore respinge un riferimento al blocco ormai rilasciato.

### Come si deduce la durata oltre una chiamata?

Segui il byte 2 di [viste](../../esempi/viste.tale). La vista restituita da
`cambia` inizia al byte 1 del blocco. Quando `parte` ne osserva la porzione
`[1, 3]`, occorre aggiungere la base 1 a entrambi gli estremi. La vista
risultante copre i byte 2 e 3. La chiamata `leggi(campione)` copia il
byte 2 in un intero.

Nell’esempio `viste` inserisci `scrivi dati[2] = 0` subito prima di
`sia originale = leggi(campione)`. Segui la
[durata del prestito](viste.md#seguire-la-durata-attraverso-una-chiamata)
partendo dall’ultima lettura. Il permesso di lettura deve restare attivo
fino a quella riga, quindi impedisce la scrittura anticipata. La stessa
dipendenza rimane se annidi le chiamate in `leggi(parte(cambia(dati, tono)))`
ed elimini i nomi intermedi.

Il compilatore [specializza la chiamata](../../tale/viste.py) sugli argomenti.
Per ogni percorso risale dai prestiti del risultato al parametro che li ha
generati. Se due parametri osservano gli stessi byte, ciascuno mantiene
la propria identità. Un blocco creato dentro la funzione scade al ritorno
e non può fornire il risultato, neppure passando per un’altra funzione.
Al rientro il chiamante conserva il prestito della sola porzione restituita.
Gli altri argomenti tornano disponibili secondo i loro usi successivi.

### Quali byte restano liberi se la posizione cambia?

In [finestra](../../esempi/finestra.tale) la funzione privata restituisce
una vista di un byte. La [tabella delle posizioni](viste.md#calcolare-un-indice)
mostra i due casi ammessi. La vista copre il byte 2 o il byte 3, quindi
in entrambi i casi puoi scrivere sul byte 1 mentre il prestito è attivo.

Prova due modifiche separate. Scrivi sul byte 2 e vedrai un conflitto per
`posizione = 1`. Ripristina la scrittura iniziale e ammetti anche
`posizione = 3`. Ora il byte richiesto cade oltre la fascia.

Per ogni ingresso che determina una posizione, il [lettore degli indici](../../tale/indici.py)
ricava dai requisiti un intervallo di interi. Per ogni combinazione di valori
il compilatore rilegge il corpo sugli stessi elementi lessicali e ricostruisce
una traccia con estremi concreti. Le diramazioni del sorgente moltiplicano
il numero di percorsi fino al limite complessivo di 64. Il controllo dei
prestiti considera tutto l’intervallo ricavato, anche quando altre clausole
escludono una combinazione.

Z3 deve prima dimostrare che i casi coprono tutti gli ingressi ammessi dal
contratto. Poi, lungo ciascun percorso, verifica che l’indice calcolato
coincida con quello usato nella traccia, che le operazioni intermedie restino
nell’intervallo di [`Intero64`](tipi.md) e che la lettura restituisca il valore
dell’ultima scrittura.

Nelle [prove sugli indici](../../prove/test_indici_viste.py) una modifica elimina
un caso. Un’altra fa leggere la cella sbagliata fra due celle che contengono
lo stesso byte. Il valore finale può ancora rispettare la garanzia in entrambi
gli esperimenti. Il primo fallisce per la copertura degli ingressi, il secondo
per la corrispondenza fra indice e posizione.

### Quali proprietà dimostra Z3?

1. Il dominio deve ammettere un ingresso. Per ogni scrittura, anche quando
   viene subito coperta, il lato destro deve essere sicuro a 64 bit e valere
   da 0 a 255 sul percorso che lo esegue. Senza il limite superiore sul tono
   si ottiene un controesempio.
2. Il [traduttore](../../tale/blocchi.py) sostituisce una lettura con il valore
   visibile in quel punto. Al ricongiungimento dei rami conserva un valore
   condizionale solo per i byte disponibili su entrambe le uscite. Una seconda
   ricostruzione delle origini e degli indici risale lungo la traccia a ogni
   scrittura e cerca una lettura diversa dall’ultima scrittura sul percorso.
3. Il [modello dei permessi](../../tale/memoria_locale.py) sceglie un’identità e
   una posizione arbitrarie. Cerca un accesso oltre i limiti, una lettura prima
   dell’inizializzazione, un conflitto fra prestiti, una perdita o un doppio
   rilascio. Alla fine di ogni percorso il proprietario e i prestiti sono
   consumati. Z3 deve escludere il controesempio. Una risposta inconclusa
   impedisce la firma.
4. Il [modello delle durate](../../tale/durate.py) sceglie un parametro e un
   istante arbitrari. Controlla la discendenza della vista prodotta, l’identità
   del blocco, gli estremi assoluti e il permesso riaperto nel chiamante.
   Ogni uso di una vista, anche attraverso una vista derivata, deve precedere
   la scadenza del prestito di origine.
   Le [prove sulle durate](../../prove/test_durate.py) scambiano due prestiti
   coincidenti e anticipano una scadenza. Le [prove native](../../prove/test_viste_native.py)
   verificano che il rifiuto preservi l’eseguibile firmato.

Per verificare le formule e confrontare il risultato sul Mac esegui

```sh
./talec esempi/prestito.tale --piano | z3 -in -smt2
printf '0\n17\n255\n' | ./talec esempi/prestito.tale --compila --lotto -
```

Con la versione attuale di `prestito` il primo comando produce sedici risposte
`unsat`. Conta le domande del piano con
`./talec esempi/prestito.tale --piano | grep -c '^(check-sat)'`. Se modifichi
il corpo, il numero di domande può cambiare.

Il secondo comando restituisce 255, 238 e 0. Le [prove sul modello](../../prove/test_memoria_locale.py) tolgono
una scrittura o deformano i permessi. Le [prove sui valori](../../prove/test_blocchi.py)
alterano il dato osservato da una vista derivata. Le [prove native](../../prove/test_memoria_locale_nativa.py)
confrontano tutti i 256 valori e il testo ARM64 con il calcolo diretto.

### Quanto costa il rilascio?

Su ciascun percorso il compilatore conosce le posizioni dei byte locali.
Per ogni scrittura conserva una nuova espressione intera. Tutte le viste che
raggiungono la stessa cella consultano il valore di quell’espressione.
Al rilascio il compilatore elimina dal modello il diritto di accesso al blocco.

Per eseguire il calcolo scalare bastano quindi i normali registri e la pila
temporanea. Il programma generato evita di riservare e liberare un blocco
fisico. In `prestito` il calcolo diretto e quello con due viste hanno lo stesso
testo ARM64. Prima della firma il riscontro ordinario sul programma ridotto
controlla il flusso e i limiti della pila.

Queste regole valgono per i [blocchi locali](memoria.md). Quando il compilatore
chiude l’ambito, scade il diritto d’accesso. I valori possono restare fisicamente nei registri o sulla
pila. Per l’allocatore di sistema, le sequenze e la ricorsione occorrono le
ipotesi e le prove descritte nelle sezioni seguenti.

## Quanto spazio occupa la ricorsione?

Il costo descritto qui riguarda l’implementazione ARM64 della 0.1.0.
Una misura naturale garantisce la discesa delle chiamate. Per passare al
programma nativo servono anche limiti sulla pila, sulla riserva privata
e sui calcoli che ne determinano le dimensioni. In R1 un calcolo con base
`Intero` potrebbe usare più parole per dato. I conteggi seguenti valgono per
la [rappresentazione fissa](esecuzione.md) dei programmi eseguibili.

La [ripresa in coda](chiamate-arm64.md#come-si-riparte-senza-aggiungere-una-cornice)
riusa la cornice corrente. Per una [lista dinamica](../../esempi/conta.tale)
la lettura segue l’ordine dei nodi. La funzione possiede il tratto ancora da
leggere. Può copiare il valore della testa nell’espressione del passo e
trasferire una sola volta la coda. La rappresentazione esclude puntatori
ai nodi, riferimenti mutabili e liberazioni. Il programma legge la prossima
testa solo quando la misura è positiva e l’ingresso contiene un’altra parola.

Il [riscontro ARM64](../../tale/riscontro_catene.py) ricava dai byte gli accessi,
il controllo della lunghezza, i salti di ritorno e lo spazio temporaneo di ogni
espressione. Prima della firma Z3 verifica che gli accessi al vettore degli
argomenti, al testo in lettura e all’area di lettura e stampa restino nei
rispettivi intervalli. Controlla anche il ripristino della pila.

Il modello assume che l’ingresso sia finito, che il sistema fornisca argomenti
validi e che il programma disponga di una pila allineata fino al picco dichiarato.
Le chiamate di sistema devono rispettare le convenzioni previste.

Se invii soltanto un prefisso e lasci il canale aperto, il programma può
attendere i dati mancanti. La misura di terminazione riguarda i passi del
calcolo. Il tempo necessario per ricevere i dati dipende dal canale.

Per `./talec esempi/conta.tale --piano` il massimo è 64 byte. Di questi,
32 servono al testo. I temporanei appartengono al singolo passo e scadono
prima della lettura successiva. Le [prove sui byte](../../prove/test_riscontro_catene.py)
alterano il contatore, l’indirizzo di lettura e le destinazioni dei salti.
Il limite riguarda la pila del calcolo nativo. Il comando raccoglie i risultati
del lotto prima di stamparli.

### Come si leggono i risultati dei figli?

In [cardinalità](../../esempi/cardinalità.tale) il picco di occupazione della pila
di macchina è fisso. Per i risultati parziali il programma riserva un’area
privata. Ogni cella contiene una coppia formata dal risultato e dal numero di
nodi. Per n rami interni servono 16 × (n + 1) byte.

Per capire perché occorre una cella in più, considera un albero con un solo
ramo interno.
Il lettore deve conservare entrambe le foglie prima di combinarle. Con un
albero inclinato a destra può arrivare a conservare tutte le n + 1 foglie
prima di ridurre il primo ramo. Prima di ogni scrittura il lettore controlla
lo spazio disponibile. Prima di combinare due risultati controlla che le
ultime due celle siano inizializzate. Le sostituisce poi con una sola cella.
Alla fine della riga deve restare una sola radice e il numero di rami da
ridurre deve essere zero.

Z3 verifica la [base e il passo dell’invariante](../../tale/memoria_alberi.py).
Ogni cella attiva ha una misura non negativa. Sommando tutte le misure e il
numero di rami residui si ottiene n. Ogni cella attiva è inizializzata e
allineata. L’indice della prima cella libera può andare dalla base fino al
limite superiore della riserva, estremi inclusi. Al limite la riserva è piena
e l’indice può indicare il confine, senza autorizzare una scrittura. Un errore
può interrompere la lettura anche dopo un prefisso valido.

### Come si conserva un calcolo sospeso?

In [fibonacci](../../esempi/fibonacci.tale) il programma riserva al massimo
32 × (n + 1) byte. Ogni cornice allineata conserva il parametro del padre,
il primo risultato e la fase da cui ripartire. Durante la discesa, sommando
la profondità raggiunta al parametro corrente si ottiene al più il parametro
iniziale. Quando il primo figlio ritorna, il padre può riusare la stessa
cornice per avviare il secondo figlio.

Il [modello](../../tale/memoria_sospese.py) tiene sotto controllo sia la cima
sia una cella arbitraria del prefisso. Verifica l’inizializzazione, la
conservazione dei dati ancora necessari e la diminuzione della profondità
al ritorno.

In [percorso](../../esempi/percorso.tale) il controllo del dominio pubblico
precede la riserva. Il primo ingresso privato riceve il parametro in x19
senza creare una cornice. Il [riscontro](../../tale/riscontro_sospese.py)
confronta il nome chiamato e l’argomento col sorgente. A parità di requisito,
la [prova nativa](../../prove/test_ingresso_nativo.py) confronta byte per byte
la delega a una funzione privata e la stessa funzione esposta direttamente.

In [intervallo](../../esempi/intervallo.tale) x19 e x21 conservano i due
ingressi pubblici durante il calcolo degli argomenti. Il primo esito attende
in uno spazio di 16 byte allineato sulla pila temporanea. Al termine x19
contiene il numero di termini e x21 il valore che precede il primo. La
riserva dipende dal numero di termini. Per gli estremi 999 999 e 1 000 000
bastano tre cornici di 32 byte, in tutto 96 byte di memoria privata.

Per le [firme ricorsive composte](../../esempi/consegna.tale) la cornice contiene
la fase, i parametri del padre e tutte le parole restituite dai figli.
`consegna` richiede 1 + 2 + 2 parole e `inoltra` ne richiede 1 + 4 + 4.
La cornice comune misura quindi 80 byte dopo l’allineamento a 16.
Con misura iniziale 2 la riserva privata occupa 240 byte.

Il programma usa altri 160 byte fissi sulla pila ARM64, compresi 80 per
l’ingresso e l’uscita. I due blocchi da 32 byte per argomenti ed esiti sono
distinti anche nel caso base. Scrivere l’indice di `Arrivato` lascia leggibile
il codice del pacco. Prima di calcolare il risultato del padre, la ripresa
copia l’intero esito del figlio dopo l’ultimo parametro salvato. Il controllo
degli indirizzi usa la firma associata alla fase di ogni visita.
Le [prove sul codice alterato](../../prove/test_riscontro_ricorsivi_composti.py)
controllano la posizione di ogni parola.

In [turni](../../esempi/turni.tale) la fase occupa il primo posto e il numero
di giorni il secondo. I risultati si aggiungono nell’ordine dei richiami.

| Visita | Parole nella cornice, da zero | Dati conservati |
| --- | --- | --- |
| `turni(giorni - 1)` | 2 e 3 | Mattina e sera fino a ieri |
| `presenza(giorni - 1, 4)` | 4 e 5 | Indice del caso e ore di servizio |
| `turni(giorni - 2)` | 6 e 7 | Mattina e sera fino a due giorni prima |

Disponi i risultati dei figli uno di seguito all’altro. Per conservarli
`turni` richiede una cornice da 64 byte e `presenza` una da 48. Il gruppo usa
quindi 64 byte per livello, il massimo delle due dimensioni.

Con 7 giorni la misura permette otto livelli, compreso quello iniziale.
Il programma riserva 8 × 64 = 512 byte anche se il numero complessivo di
chiamate supera otto. Quando un figlio termina, il fratello che il padre
avvia subito dopo può riusare lo stesso livello di profondità.

In [gradini](../../esempi/gradini.tale) la prima quota resta nella cornice del
padre finché il programma ha calcolato entrambi i campi finali. La seconda
visita usa la parola `livello` della prima. Se vale zero, il programma passa
alla ripresa senza preparare gli argomenti né entrare nel figlio. Scrive due
zeri nel blocco provvisorio per inizializzare le parole della fase saltata.
Il lettore ARM64 verifica il salto e ciascuna scrittura. Il modello considera
anche una visita omessa sull’ultima cornice disponibile. Il passo avanza di
una fase e riusa lo stesso spazio per la visita successiva.

Con ingresso 7 la riserva è di 8 × 48 = 384 byte. La pila ARM64 richiede
al massimo altri 112 byte. La [prova di memoria](../../prove/test_riscontro_percorsi.py)
inverte il salto o sposta una scrittura e verifica che il compilatore
rifiuti la firma in entrambi i casi.

Per dimensionare la cornice di una funzione che usa valori composti, conta
una parola per la fase e aggiungi tutte le parole dei parametri e dei risultati
dei figli. Ogni parola occupa otto byte. Dopo aver convertito il totale in
byte, arrotonda al primo multiplo di 16 che lo raggiunge o lo supera.
La dimensione minima è 32 byte.

Le firme ammettono 256 parole di ingresso. Con 256 nodi per funzione e 128
parole per risultato ottieni 256 + 256 × 128 = 33 024 parole di dati.
Aggiungi la parola della fase e allinea il totale. Il
[controllo del limite](../../prove/test_riscontro_cornici_grandi.py) verifica
una cornice teorica di 264 208 byte. Il sorgente effettivo deve rispettare anche
i limiti di profondità delle espressioni e di portata dei salti ARM64.

Fino a 4080 byte il cursore usa un immediato.
Da 4096 byte la CPU carica la dimensione in `x26` una volta e la riusa
per la riserva, il confronto e i due spostamenti di `x25`. La base dei dati
è `x20`. Dalla parola di indice 4096 lo spostamento in byte occupa
`x0` per la lettura o `x1` per la scrittura. Il lettore ricostruisce anche
la parte alta degli indirizzi oltre 65 535 byte e verifica il registro usato.

Con tre risultati da 128 parole e 129 ingressi si contano 514 parole
compresa la fase, ossia 4112 byte. Le [prove delle cornici](../../prove/test_ricorsione_composta.py)
attraversano il cambio di codifica. Il [riscontro](../../prove/test_riscontro_cornici_grandi.py)
altera gli indirizzi e la dimensione. La misura di ingresso deve consentire
di rappresentare il prodotto fra numero di cornici e byte per cornice.
La stessa disposizione vale per una guardia sospesa o per due rami con
richiami, anche quando ciascun risultato occupa una sola parola.

Per le firme che usano soltanto interi indica con p il numero di parametri e
con m il numero di chiamate per passo. Servono p parole per gli argomenti, una
per la fase e m − 1 per i risultati già ricevuti. L’ultimo risultato può riusare
lo spazio della fase. In totale occorrono quindi p + m parole.

Calcola 8 × (p + m) e, se serve, arrotonda per eccesso al multiplo di 16.
La dimensione minima è 32 byte. Il gruppo adotta la maggiore delle
dimensioni ottenute per le singole funzioni. Con tre figli e un parametro
ottieni 32 byte. Con tre figli e due parametri i 40 byte diventano 48 dopo
l’allineamento.

Chiama μ il valore di `diminuisce` alla prima visita. La riserva contiene μ + 1
cornici. La fase identifica il chiamante e la posizione del figlio. Prima di
calcolare i propri argomenti, ogni figlio rilegge quelli del padre.

Se il numero di parametri cambia o supera quattro, la fase occupa la prima
parola della cornice. Seguono i parametri del padre a partire dal byte 8
e gli esiti a partire dal byte 8 × (p + 1). Alla ripresa la fase determina
quale firma leggere. Il registro x20 indica i dati originali del padre mentre
il programma prepara gli argomenti del figlio in uno spazio temporaneo
distinto, allineato a 16 byte e dimensionato sulla firma più ampia del gruppo.
In [bilancio](../../esempi/bilancio.tale) servono 48 byte per cinque parametri
e un figlio, 32 per due parametri e un figlio. Con cinque periodi la riserva
è 6 × 48 = 288 byte, oltre allo spazio temporaneo.

In [segmento](../../esempi/segmento.tale) gli ingressi 999 998, 1 000 000
e 11 richiedono tre cornici di 32 byte. Il valore della misura è 2 anche
se il primo parametro è vicino a un milione. In [cammino](../../esempi/cammino.tale)
le quattro parole del padre occupano i primi 32 byte. La fase è a 32 e i
risultati intermedi iniziano a 40. Per un solo figlio bastano 48 byte
allineati. Il riscontro controlla gli argomenti in x19, x21, x12 e x13 e
il trasferimento della misura iniziale in x23. Il calcolo temporaneo usa
spazio allineato che viene restituito prima della discesa.
Ogni ritorno intermedio scrive il suo esito prima di avviare il successivo.
Il [lettore ARM64](../../tale/riscontro_sospese.py) ricava dal sorgente
le destinazioni, le posizioni e gli argomenti e controlla i salti effettivi.

Per un risultato composto le riprese di uno stesso padre sono contigue.
Alla prima ripresa il lettore ricostruisce la posizione dei parametri.
Dopo ogni deposito verificato rende visibile una sola parola in più.

Supponi che il lettore abbia già contato `p` parametri e `r` parole di risultato.
La prossima scrittura deve raggiungere la parola `p + r + 1` della cornice.
La parola 0 contiene la fase e `x20` punta alla parola 1. Rispetto a `x20`
lo spostamento è quindi `p + r` parole. Per esempio, con due parametri e
una parola già depositata il dato successivo va alla parola 4 della cornice,
a tre parole di distanza da `x20`.

Quando cambia il padre, il lettore ricomincia a contare a partire dai suoi
parametri anche se la firma è la stessa. Così evita di ricopiare la tabella di
tutti i fratelli a ogni ritorno. Il codice AArch64 e i registri usati per il
trasferimento restano gli stessi.

Prima di moltiplicare il numero di celle per la dimensione di una cella,
entrambi i percorsi controllano che il prodotto rientri fra gli interi con
segno. Il [riscontro degli alberi](../../tale/riscontro_alberi.py) e quello
delle [riprese](../../tale/riscontro_sospese.py) ricostruiscono dalle istruzioni
i salti di errore, i controlli sugli indirizzi, le letture e il rilascio.
Il programma copia il risultato fuori dalla riserva prima di `munmap`.

Il processo termina senza stampare risultati se fallisce la riserva, se il
calcolo di un indirizzo rischia di ripartire da zero o se la struttura ricevuta
risulta illeggibile. Se il processo termina prima del rilascio, il sistema
recupera l’area privata. Al consumo della riserva aggiungi lo spazio per la
pila temporanea indicato da `--piano`.

Assumiamo che il sistema rispetti l’interfaccia di `mmap` e `munmap`, che una
riserva riuscita sia contigua, allineata e distinta da ingresso e pila,
e che i byte richiesti siano disponibili quando vengono usati. La prova
riguarda le discipline di accesso dei due percorsi compilati. Il compilatore
offre viste mutabili sui byte locali. L’allocatore generale resta da realizzare.
L’interprete usa la memoria del processo Python e serve anche a confrontare
gli esiti con quelli dei binari.

## Dove sono i dati di una sequenza?

In [sequenza](../../esempi/sequenza.tale) la prima riga `12 7` fornisce
un segnale e un fondo. Il nome `livello` vale 20 per quella coppia.
Il [contratto](obblighi.md#che-cosa-vale-per-una-sequenza) riguarda il
calcolo su due interi. Il codice di ingresso gestisce gli spazi di memoria.

1. [Il lettore del lotto](../../tale/lotto.py) accetta fino a 1 048 576 righe
   di 256 byte ciascuna al massimo, compreso l’eventuale fine riga.
   Converte i dati in coppie di interi a 64 bit con segno. Per un ingresso
   singolo scrive zero nel secondo campo.
2. Nel [canale nativo](../../tale/lotto_nativo.py) un conteggio di quattro byte
   precede le coppie. Per N posizioni servono 16 × N byte di dati e 8 × N
   byte di risultato. I campi iniziano dal byte meno significativo.
3. Le [prove del canale](../../prove/test_canale.py) e quelle del
   [lotto nativo](../../prove/test_lotto_nativo.py) coprono anche trasferimenti
   parziali e richieste troncate. Il [controllo del contratto](obblighi.md)
   da solo lascia aperti validità degli indirizzi e durata dei blocchi.

### Limiti del percorso NEON

Il [processo vettoriale](../../strumenti/neon.c) tiene separati 2048 interi
di ingresso e 1024 risultati. Per un blocco di `n` righe legge due coppie
solo quando `i + 1 < n`. L’ultimo indice letto è quindi `2*i + 3 < 2*n`
e l’ultimo scritto è `i + 1 < n`. Se resta una riga, il processo duplica
i suoi due campi nelle due corsie e conserva solo il primo risultato.
Un blocco troncato viene rifiutato prima del calcolo. Le [prove di confine](../../prove/test_neon.py)
confrontano i byte anche dopo più richieste sullo stesso canale.

## Come estendere i prestiti alle interfacce di sistema

**Proposta.** I blocchi locali ammettono già indici con un dominio limitato.
Per estendere la verifica ai lettori esterni e agli indici calcolati durante
l’esecuzione, occorre collegare la quantità di dati che il lettore dichiara di
avere scritto ai byte che ha effettivamente inizializzato.

Immagina che un lettore riceva uno spazio di 4096 byte e vi scriva al massimo
80 byte. Se dichiara di averne scritti 17, il decodificatore può leggere i byte
da 0 a 16. Il byte 17 è dentro lo spazio riservato ma fuori dal prefisso che
il lettore ha dichiarato di aver inizializzato.

Per autorizzare la lettura occorre sapere chi controlla lo spazio, per quanto
tempo resta valido e quali byte il lettore ha davvero inizializzato. Se il
lettore riceve una seconda richiesta, potrebbe sovrascrivere i dati mentre il
decodificatore usa ancora una vista sulla prima risposta.

## Contratto di una vista restituita

**Modello.** Considera lo [stato dei prestiti](chiamate-viste.md#stato-celle-e-diritti).
Una vista $V=(h,o,b,e,p)$ ha capacità relativa $n=e-b$. Per lo stato $s$
di questo modello scriviamo $s=\sigma$ come nel [glossario](revisione.md).
Assumiamo $0\le b\le e\le L(o)$ e un’origine ancora viva. Il proprietario
del blocco di origine dispone fisicamente di $L(o)$ byte. La porzione
consegnata a chi chiama può essere più corta. Distingui il limite fisico,
le posizioni inizializzate e la lunghezza del prefisso leggibile.

1. Gli [indici e i tagli](dipendenti.md#indice-e-taglio) dipendono da $n$.
   Gli indici appartengono a $\mathrm{Indice}(n)=\{i\in\mathbb Z\mid 0\le i<n\}$,
   gli estremi a $\mathrm{Taglio}(n)=\{i\in\mathbb Z\mid 0\le i\le n\}$.
2. L’insieme $J_s(V)=\{i\in\mathrm{Indice}(n)\mid m(o,b+i)\ne\bot\}$
   registra le posizioni inizializzate. Una scrittura autorizzata alla
   posizione $i$ lo aggiorna in $J_s(V)\cup\{i\}$.
3. La lunghezza leggibile consecutiva dall’inizio è il massimo taglio $k$
   per cui ogni $i<k$ in $\mathrm{Indice}(n)$ appartiene a $J_s(V)$ e
   ha il [diritto di lettura](chiamate-viste.md#dal-tipo-di-vista-al-diritto-di-accesso).
   Il massimo esiste perché zero è ammesso e i tagli sono finiti.

Con tre celle e la sola scrittura in posizione 2 abbiamo capacità 3,
$J_s(V)=\{2\}$ e prefisso leggibile lungo zero. Possiamo leggere 2 con
un permesso attivo. Con $n=0$ resta il solo taglio 0 e l’insieme degli
indici è vuoto. Nel dominio delle coppie $(n,i)$ con $0\le n\le3$ e
$i\in\mathrm{Indice}(n)$ la fibra a zero è vuota, ma la coppia $(1,0)$
testimonia che il dominio è abitato.
Se si impone anche $n=0$, il dominio intero diventa vuoto.

Per autorizzare il passaggio a un parametro usa l’[inclusione fra
intervalli](dipendenti.md#tre-regole-per-i-raffinamenti-disponibili) sulla
stessa base. Ad esempio, per $n>0$ entrambi gli estremi 0 e $n-1$
appartengono a $\mathrm{Indice}(n)$ e li puoi usare come testimoni.
Per $n=0$ ogni vincolo sul valore di un indice è vacuamente vero.
Per estremi matematici esterni alla base occorre calcolare l’intersezione
con il supporto prima di confrontare gli estremi. Per esempio $[-1,256]$
ristretto alla base dei byte ha estremi effettivi 0 e 255. Un letterale
rifiutato in sede di formazione della firma resta un errore statico.

**Proposta R1.** Descriviamo la firma di una funzione privata che restituisce
la porzione $[1,3)$ mediante un contratto matematico. La notazione permette
di valutare un’estensione delle firme di [TALE 0.1.0](viste.md#restituire-una-porzione).

| Componente | Obbligo |
| --- | --- |
| Ingresso | Il parametro fonte $V$ ammette la lettura condivisa della regione e ha $n\ge3$. Per offrire due byte leggibili richiedi anche $\{1,2\}\subseteq J_s(V)$. |
| Risultato | $V'=(h',o,b+1,b+3,\mathrm{lettura})$ con $h'$ fresco derivato dal prestito del parametro fonte. L’origine resta la stessa anche se un altro parametro indica gli stessi byte. |
| Durata | Su ogni percorso conta come uso di $h'$ anche ogni uso di una vista derivata. Il prestito riaperto nel chiamante deriva dall’argomento effettivo. Il blocco e la catena dei suoi permessi devono sopravvivere fino alla fine di questi usi. |
| Effetti | Il corpo si limita a derivare la vista. Nessuna scrittura, tutti i contenuti conservati. Il chiamante conserva la proprietà se la possedeva e recupera i diritti sospesi alla scadenza, nei limiti degli altri prestiti ancora vivi. |

**Derivazione.** Da $3\le n=e-b$ segue $b\le b+1\le b+3\le e$.
La differenza degli estremi vale 2. Gli indici 0 e 1 leggono rispettivamente
le celle $b+1$ e $b+2$ nell’origine $o$. L’indice 2 fallisce anche se $n=4$.
Se ometti soltanto l’inizializzazione della seconda cella, la lettura a 1
fallisce pur entro i limiti. Una scrittura attraverso $V'$ fallisce già
per il permesso. Due lettori della stessa regione sono compatibili. Per esempio, con
$n=3$ e $J_s(V)=\{1,2\}$ il prefisso leggibile di $V$ ha lunghezza zero
perché manca la cella 0. Il risultato $V'$ può avere prefisso 2. Gli indici
vanno rinumerati con la nuova base, perciò $J_{s'}(V')=\{0,1\}$.
Usare soltanto la lunghezza del prefisso del parametro perderebbe questo caso. Il
proprietario di un blocco più ampio può intanto scrivere a $b+3$ se
autorizzato. Chi restituisce una vista di un blocco nato nel corpo perde
invece la prova di durata al rilascio del blocco.

**Riscontro sul profilo eseguibile.** Le [prove sugli indici](../../prove/test_indici_viste.py)
spostano una vista su un byte privo di valore e poi fanno sovrapporre due
prestiti di un solo byte. Le [prove di durata](../../prove/test_durate.py)
tentano di restituire un riferimento locale. Dalla radice del progetto esegui

```sh
python3 -B -m unittest -v prove.test_indici_viste prove.test_durate
```

Il successo delle due serie richiede il rifiuto delle tre alterazioni, oltre
all’accettazione delle versioni ammesse. Il parametro formale di una firma
storica acquista le informazioni sul blocco alla specializzazione della
chiamata. La [proposta di firma](#contratto-di-una-vista-restituita)
mette a disposizione del chiamante le stesse dipendenze in forma esplicita.

## Prova simbolica su 65 byte

Parti dalla [funzione byte](viste.md#separare-un-indice-illegale-da-un-limite-del-compilatore)
e aumenta lo spazio a 65 byte. Salva il sorgente in `byte.tale`.

```tale
pubblica funzione byte(posizione: Intero da 0 a 63) restituisce Intero
    garantisce { risultato == posizione }
{
    sia dati = spazio(65)
    scrivi dati[posizione] = posizione
    dati[posizione]
}
```

**Modello e dimostrazione.** Chiamiamo $i$ il valore di `posizione`.
Estendiamo il requisito a $0\le i\le64$ per coprire tutte le celle.
Il blocco appena creato ha un unico proprietario e nessun prestito.
Per la vista del proprietario $V$ vale $J_s(V)=\varnothing$. Da $i\le64$
segue $i<65$ e da $0\le i\le64\le255$ segue che il dato è un byte.
Perciò la scrittura è ammessa. La nuova memoria è $m'=m[(o,i)\mapsto i]$,
quindi $J_{s'}(V)=\{i\}$ e $m'(o,i)=i$. Il diritto esclusivo resta attivo e la
lettura consegna $i$. Si conserva la copia, si libera il blocco, si ottiene
la garanzia. Questa derivazione vale per un indice arbitrario ammesso.
Ammettendo anche $i=65$ fallisce già $i<65$ per la prima scrittura.

**Comportamento osservato.** Su Darwin 27.3.0 arm64, revisione `75578de`,
abbiamo eseguito il comando seguente dopo ogni modifica alla sola firma.

```sh
./talec byte.tale --verifica
```

| Estremi di `posizione` nella grafia eseguibile | Esito osservato | Conclusione |
| --- | --- | --- |
| `Intero da 0 a 63` | Codice 0, contratto verificato | 64 valori specializzati |
| `Intero da 0 a 64` | Codice 1, richiesta di un intervallo con almeno 1 e al massimo 64 valori | Limite dell’analisi per un programma sicuro |
| `Intero da 0 a 65` | Codice 1, stessa richiesta | Il limite di analisi precede la ricerca dell’accesso illegale |
| `Intero da 65 a 65` | Codice 1, indice 65 fuori dai limiti di `dati` | Controesempio isolato |

**Proposta R1.** Quando la specializzazione supera il limite, genera un
obbligo simbolico per i limiti, uno per il byte e uno per la lettura dopo
la scrittura. Accetta la seconda riga dopo aver controllato le tre prove,
la proprietà esclusiva e la corrispondenza fra l’indice dimostrato e quello
eseguito. Per la terza riga esigi il controesempio 65. Un obbligo rimasto
aperto impedisce l’accesso e richiede una diagnosi di verifica inconclusa.

## Quali informazioni conservare nei tipi

- **Proprietà.** Associare ogni blocco a un’identità distinta dall’indirizzo.
  Trasferire la proprietà consuma il diritto di usare il vecchio nome.
  Un intero si può copiare. Copiare l’indirizzo di un blocco non deve
  duplicare il diritto di liberarlo. Per i blocchi locali la chiusura
  dell’ambito provoca il rilascio automatico. Per un allocatore generale
  questa regola dovrà coprire anche le uscite anticipate per errore.
- **Prestito.** Una vista identifica il blocco di origine, un intervallo
  di byte, la durata del permesso e il tipo di accesso. Più lettori possono
  condividere gli stessi byte. Uno scrittore deve avere accesso esclusivo
  alla parte modificata. Un prestito derivato sospende i permessi
  incompatibili del prestito da cui proviene. Finché resta una vista
  utilizzabile, il proprietario non può liberare o riallocare il blocco.
- **Inizializzazione.** Separare capacità, parte scrivibile e parte leggibile.
  Il contratto del lettore deve assicurare che ogni byte del prefisso
  restituito sia inizializzato. Occorre specificare cosa resta valido
  dopo una lettura parziale o fallita.
- **Rappresentazione.** Prima di leggere un intero da più byte, verificare
  ampiezza, ordine dei byte, allineamento richiesto e validità del valore.
  Controllare che la posizione sia entro la capacità e che l’ampiezza
  sia al massimo la capacità residua prima di formare l’indirizzo finale.

## Casi da usare per decidere il progetto

| Operazione | Esito da richiedere | Motivo |
| --- | --- | --- |
| Leggere due volte il byte 16 della risposta di 17 byte | Accettare | Entrambi gli accessi sono condivisi e nel prefisso |
| Leggere il byte 17, contando da zero | Rifiutare | La capacità eccede i byte inizializzati |
| Scrivere negli intervalli da 0 a 7 e da 8 a 16 inclusi con due viste simultanee | Accettare | Le regioni sono disgiunte |
| Estendere il primo intervallo fino al byte 8 incluso | Rifiutare | Entrambi gli scrittori controllerebbero il byte 8 |
| Riutilizzare lo spazio dopo l’ultimo uso della vista su ogni percorso | Accettare | Il prestito si è concluso |
| Riutilizzarlo prima di una lettura della vecchia vista in un solo ramo possibile | Rifiutare | Quel percorso conserva un lettore |
| Restituire una vista su un blocco locale liberato all’uscita | Rifiutare | L’origine cessa di esistere |
| Liberare il blocco dal vecchio proprietario dopo averlo ceduto | Rifiutare | Il trasferimento ha consumato il permesso |

Se l’intervallo supera il limite di specializzazione, si potrebbe offrire
un’operazione verificata che divide una vista in due a un indice controllato.
Per una soluzione più generale occorrerebbe dimostrare che le porzioni
sono disgiunte usando le condizioni del percorso. Se la prova restasse
aperta, il compilatore dovrebbe impedire l’accesso. La diagnosi dovrebbe
indicare la dichiarazione, la scrittura in conflitto, l’ultimo uso e i
valori degli indici che hanno provocato il rifiuto.

## Cosa riprendere dalla ricerca

La [proposta Rust sulle durate non lessicali](https://rust-lang.github.io/rfcs/2094-nll.html)
calcola la durata necessaria di un riferimento sul grafo del controllo.
Con [Polonius](https://rust-lang.github.io/polonius/) si può ragionare sui
prestiti che raggiungono un punto attraverso ciascuna origine. Per esempio,
una ricerca può restituire una vista quando trova un elemento e modificare
la raccolta sul percorso in cui la ricerca fallisce. Vale la pena misurare
la precisione su questo caso prima di scegliere l’algoritmo.

La [specifica Rust sul comportamento indefinito](https://doc.rust-lang.org/reference/behavior-considered-undefined.html)
lascia aperti dettagli importanti sulle sovrapposizioni. Per TALE serve
una regola operativa precisa, utilizzabile anche da chi verifica il codice
generato. [RustBelt](https://plv.mpi-sws.org/rustbelt/popl18/) mostra come
giustificare, per un nucleo formalizzato, astrazioni sicure costruite
con operazioni di basso livello. Una libreria che divide una vista dovrebbe
dimostrare che conserva i permessi e che il chiamante può riunirli.

## Dove deve arrivare la prova

Oggi la prima tappa copre i blocchi locali scalari in un solo flusso di
esecuzione. Le chiamate private con viste hanno un grafo aciclico e usano
indici con un numero limitato di valori.

Quando il programma potrà osservare un indirizzo, occorrerà dimostrare che
gli accessi del codice prodotto corrispondono a quelli autorizzati, anche
in caso di uscita anticipata. La prova dovrà estendersi all’allocazione
dinamica generale, agli accessi concorrenti, ai dispositivi che scrivono
direttamente in memoria e alle interfacce con altri linguaggi.
