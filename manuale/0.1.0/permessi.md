<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chi può leggere, scrivere e liberare la memoria?

Parti dal [blocco locale](memoria.md#riservare-scrivere-e-leggere)
e segui il permesso di ogni byte fino al suo ultimo uso. Per una
[funzione che restituisce una vista](viste.md#restituire-una-porzione),
segui lo stesso byte attraverso il parametro e il risultato. Qui vediamo
come il compilatore ricostruisce i percorsi e come Z3 cerca un accesso
illegittimo.

Le regole sui blocchi locali, sulla ricorsione e sulle sequenze descrivono
il compilatore disponibile. La sezione sulle
[interfacce di sistema](#come-estendere-i-prestiti-alle-interfacce-di-sistema)
apre la proposta di estensione.

Puoi riservare uno spazio locale, cederne la proprietà, prestarne una
parte e leggerne i byte inizializzati. Il compilatore ricava le durate dal
corpo della funzione. Il programma restituisce soltanto il valore calcolato.
Il rilascio del blocco è automatico.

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

All’inizio `dati` possiede otto byte. Dopo `sposta`, il proprietario si chiama
`blocco`. Il byte zero conserva il tono. La prima vista copre i byte da 0 a 3
e la seconda quelli da 4 a 7. Sono disgiunte. L’indice zero di `uscita`
corrisponde all’indice quattro di `blocco`.

Nel ramo del nero il prestito esclusivo termina con la scrittura che
precede il bivio. Il proprietario può quindi scrivere di nuovo il byte 4.
Nell’altro ramo il prestito dura fino alla lettura di `uscita[0]`.
Se nel primo ramo sostituisci la lettura finale di `blocco[4]` con
`uscita[0]`, la scrittura che la precede entra in conflitto con quella
vista ancora necessaria. Il compilatore indica la dichiarazione della vista,
l’accesso illegittimo e l’ultimo uso.

### Quali diritti ha un nome?

| Espressione | Diritto o effetto |
| --- | --- |
| `sia dati = spazio(8)` | Proprietà esclusiva. Gli otto byte sono da inizializzare. |
| `sia copia = dati[0]` | Copia un intero. Le scritture successive conservano il valore di `copia`. |
| `sia nuovo = sposta dati` | Trasferisce la proprietà. Consuma il diritto di usare `dati` e richiede la fine dei prestiti ancora necessari. |
| `sia v = osserva dati` | Permette letture condivise. Ogni scrittura sui byte osservati attende l’ultimo uso. |
| `sia v = modifica dati[2, 6]` | Riserva i byte da 2 a 5 in esclusiva. Il proprietario conserva i byte esterni. |
| `sia w = osserva v[1, 3]` | Prende in prestito i byte 3 e 4 di `dati`. L’ultimo uso di `w` prolunga il permesso di `v`. |
| `scrivi v[0] = 42` | Inizializza il primo byte della vista o ne sostituisce il valore. |

Il [controllore dei prestiti](../../tale/prestiti.py) percorre ciascuna traccia
a ritroso per trovare l’ultimo uso di ogni vista e delle sue derivate.
Poi esamina gli accessi in avanti. Più viste di sola lettura possono coesistere.
Un accesso in scrittura esclude altri permessi vivi sullo stesso byte.
Una vista derivata sospende gli usi incompatibili dell’origine sulla porzione
che controlla. Al ritorno da un ramo, i blocchi locali sono rilasciati in ordine
inverso rispetto alla dichiarazione. Se il proprietario è cambiato, il rilascio
spetta solo all’ultimo. Il permesso decade all’ultimo uso, il nome esce dalla
visibilità alla parentesi di chiusura. Un intero letto prima della chiusura
può uscire dal blocco. Un riferimento al blocco scaduto viene respinto.

### Come si deduce la durata oltre una chiamata?

In [viste](../../esempi/viste.tale) `cambia` riceve otto byte, scrive il byte 2
e presta l’intervallo [1, 5) in esclusiva. `parte` osserva [1, 3) di quella
fascia. Nel blocco iniziale il campione copre quindi [2, 4). La chiamata
`leggi(campione)` copia il byte 2 in un intero. Anche la forma
`leggi(parte(cambia(dati, tono)))` conserva la catena delle origini.
A quel punto si può scrivere nello stesso byte. Sposta `leggi(campione)` dopo la scrittura per ottenere
un conflitto con l’ultimo uso.

Il compilatore [specializza la chiamata](../../tale/viste.py) sugli argomenti.
Per ogni percorso risale dai prestiti del risultato al parametro che li ha
generati. Se due parametri osservano gli stessi byte, ciascuno mantiene
la propria identità. Un blocco creato dentro la funzione scade al ritorno
e non può fornire il risultato, neppure passando per un’altra funzione.
Al rientro il chiamante conserva il prestito della sola porzione restituita.
Gli altri argomenti tornano disponibili secondo i loro usi successivi.

### Quali byte restano liberi se la posizione cambia?

In [finestra](../../esempi/finestra.tale) la fascia inizia al byte 1 di un
blocco da quattro. La funzione privata restituisce un byte della fascia.
La posizione 1 sceglie il byte 2 del blocco, la posizione 2 sceglie il byte 3.
Dopo la chiamata puoi scrivere sul byte 1 perché è libero in entrambi i casi.
Se scrivi sul byte 2, il compilatore segnala il conflitto per `posizione = 1`.
Se ammetti anche `posizione = 3`, il byte scelto esce dalla fascia.

Il [lettore degli indici](../../tale/indici.py) ricava dai requisiti un intervallo
per ogni ingresso usato nel calcolo della posizione. Per ciascuna combinazione
TALE rilegge il corpo sugli stessi token e costruisce una traccia con estremi
concreti. Le diramazioni del sorgente moltiplicano i percorsi. La soglia
complessiva è 64. I controlli dei prestiti considerano l’intero intervallo
ricavato, anche quando altre clausole escludono una combinazione.

Z3 verifica che le alternative coprano gli ingressi ammessi dal contratto.
Per ogni percorso dimostra che ciascun indice calcolato coincide con quello
specializzato, che le operazioni intermedie restano in `Intero` e che la
lettura corrisponde all’ultima scrittura. Le [prove sugli indici](../../prove/test_indici_viste.py)
eliminano un caso e alterano un indice fra celle che contengono lo stesso
byte. Entrambe le modifiche impediscono di concludere la prova anche se la
garanzia sul risultato resta vera.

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
   Ogni uso, anche di una derivata, deve precedere la scadenza dell’origine.
   Le [prove sulle durate](../../prove/test_durate.py) scambiano due prestiti
   coincidenti e anticipano una scadenza. Le [prove native](../../prove/test_viste_native.py)
   verificano che il rifiuto preservi l’eseguibile firmato.

Per verificare le formule e confrontare il risultato sul Mac esegui

```sh
./talec esempi/prestito.tale --piano | z3 -in -smt2
printf '0\n17\n255\n' | ./talec esempi/prestito.tale --compila --lotto -
```

Il primo comando deve produrre esclusivamente `unsat`. Il secondo restituisce
255, 238 e 0. Le [prove sul modello](../../prove/test_memoria_locale.py) tolgono
una scrittura o deformano i permessi. Le [prove sui valori](../../prove/test_blocchi.py)
alterano il dato osservato da una vista derivata. Le [prove native](../../prove/test_memoria_locale_nativa.py)
confrontano tutti i 256 valori e il testo ARM64 con il calcolo diretto.

### Quanto costa il rilascio?

Per ciascun percorso il blocco è un insieme di byte logici locali con posizioni note.
Ogni scrittura produce una nuova espressione intera. Un prestito consulta
la stessa cella della dichiarazione iniziale. Il codice finale usa i normali
registri e la pila temporanea del calcolo scalare. Il rilascio elimina il
diritto di accesso dal modello. Il programma generato evita di riservare
e liberare un blocco fisico. In `prestito` il calcolo diretto e quello con
due viste hanno lo stesso testo ARM64. Il riscontro ordinario sul programma
ridotto controlla il flusso e i limiti della pila prima della firma.

Queste regole valgono per i [blocchi locali](memoria.md).
Le garanzie dell’allocatore di sistema, delle sequenze e della ricorsione
usano i modelli descritti di seguito. Il rilascio non garantisce la cancellazione
fisica dei valori dai registri o dalla pila.

## Quanto spazio occupa la ricorsione?

La [ripresa in coda](chiamate-arm64.md#come-si-riparte-senza-aggiungere-una-cornice)
riusa la cornice corrente. Per una [lista dinamica](../../esempi/conta.tale)
la lettura segue l’ordine dei nodi. La funzione possiede il tratto ancora da
leggere. Può copiare il valore della testa nell’espressione del passo e
trasferire una sola volta la coda. La rappresentazione esclude puntatori
ai nodi, riferimenti mutabili e liberazioni. Il programma legge la prossima
testa solo quando la misura è positiva e l’ingresso contiene un’altra parola.

Il [riscontro ARM64](../../tale/riscontro_catene.py) ricava dai byte gli accessi,
il controllo della lunghezza, i salti di ritorno e lo spazio temporaneo
di ogni espressione. Prima della firma Z3 verifica gli intervalli del vettore
degli argomenti, il cursore nei testi, l’area di lettura e stampa e il ripristino
della pila. Il modello assume un ingresso finito, argomenti validi forniti dal
sistema, pila allineata disponibile fino al picco dichiarato e le normali
convenzioni delle chiamate di sistema. In attesa di dati da un canale aperto,
la prova di terminazione del calcolo non promette tempi di risposta del canale.

Per `./talec esempi/conta.tale --piano` il massimo è 64 byte. Di questi,
32 servono al testo. I temporanei appartengono al singolo passo e scadono
prima della lettura successiva. Le [prove sui byte](../../prove/test_riscontro_catene.py)
alterano il contatore, l’indirizzo di lettura e le destinazioni dei salti.
Il limite riguarda la pila del calcolo nativo. Il comando raccoglie i risultati
del lotto prima di stamparli.

### Come si leggono i risultati dei figli?

In [cardinalità](../../esempi/cardinalità.tale) la pila di macchina ha picco
fisso. Le coppie di risultato e numero di nodi occupano una riserva privata
di 16 × (n + 1) byte per n rami interni. Con un albero inclinato a destra si
possono leggere tutte le foglie prima del primo ramo. Per questo serve
anche la cella in più. Il lettore verifica lo spazio prima di una scrittura
e la presenza di due celle inizializzate prima di combinare due risultati.
La combinazione sostituisce le ultime due celle con una sola. Quando finisce
la riga devono restare una radice e zero rami da ridurre.

Z3 controlla la [base e il passo dell’invariante](../../tale/memoria_alberi.py).
Le misure delle celle attive sono non negative. La loro somma più il numero
di rami residui vale n. Ogni cella attiva è inizializzata e allineata.
L’indice della prima libera rimane fra base e limite escluso, estremi inclusi.
La lettura può terminare per errore anche dopo aver ricevuto un prefisso valido.

### Come si conserva un calcolo sospeso?

Per [fibonacci](../../esempi/fibonacci.tale) il massimo riservato è
32 × (n + 1) byte. Ogni cornice allineata conserva il parametro del padre,
il primo risultato e la fase della ripresa. Alla discesa la somma di profondità
e parametro corrente non supera il parametro iniziale. Il primo ritorno
può riusare la stessa cornice per il secondo figlio. Il [modello](../../tale/memoria_sospese.py)
controlla la cima e una cella arbitraria del prefisso, incluse inizializzazione,
conservazione e riduzione della profondità.

In [percorso](../../esempi/percorso.tale) il controllo del dominio pubblico
precede la riserva. Il primo ingresso privato riceve il parametro in x19
senza creare una cornice. Il [riscontro](../../tale/riscontro_sospese.py)
confronta il nome chiamato e l’argomento col sorgente. A parità di requisito,
la [prova nativa](../../prove/test_ingresso_nativo.py) confronta byte per byte
la delega a una privata e la stessa funzione esposta direttamente.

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

Il blocco di ciascun figlio inizia alla fine dei precedenti. La cornice di
`turni` misura 64 byte e quella di `presenza` ne richiede 48. Il gruppo usa
64 byte per livello. Con 7 giorni riserva 512 byte anche se il numero totale
di chiamate supera otto. I fratelli riusano lo stesso livello di profondità.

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
inverte il salto o sposta una scrittura e richiede il rifiuto della firma.

Per i composti somma una parola di fase, tutte le parole dei parametri e
l’intera larghezza di ciascun risultato. Arrotonda al multiplo di 16 byte
superiore o uguale, con un minimo di 32 byte. Le firme ammettono 256
parole di ingresso. Con 256 nodi per funzione e 128 parole per risultato,
il modello copre fino a 33 024 parole di dati più la fase e l’allineamento.
Il [controllo del limite](../../prove/test_riscontro_cornici_grandi.py) verifica
una cornice teorica di 264 208 byte. Il sorgente effettivo deve anche
rispettare la profondità delle espressioni e la portata dei salti ARM64.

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

Per le firme su soli interi con p parametri e m chiamate per passo servono
p parole per gli argomenti, una per la fase e m − 1 per gli esiti precedenti.
L’ultimo risultato può riusare lo spazio della fase. La cornice misura almeno
32 byte e arrotonda 8 × (p + m) al multiplo di 16 superiore o uguale.
Il gruppo usa il massimo delle dimensioni calcolate per ciascuna funzione.
Con tre figli occorrono 32 byte per un parametro e 48 per due. La riserva
contiene μ + 1 cornici, dove μ è il valore di `diminuisce` sulla prima
visita. La fase identifica il chiamante e la posizione del figlio.
Ogni figlio rilegge gli argomenti del padre prima di calcolare i propri.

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

Per un risultato composto, le riprese di uno stesso padre sono contigue.
Alla prima ripresa il lettore ricostruisce la posizione dei parametri. Dopo
ogni deposito controllato rende visibile una sola parola in più. Se ha già
letto `p` parametri e `r` parole di risultato, la prossima scrittura deve
cadere alla parola `p + r + 1` della cornice. La fase è alla parola 0 e
`x20` punta alla parola 1. Per questo il lettore ammette il nuovo dato
alla posizione `p + r` rispetto a `x20`. Al cambio di padre il conteggio
riparte dai suoi parametri, anche a parità di firma. Questa regola evita di ricopiare
la tabella di tutti i fratelli a ogni ritorno. Il codice AArch64 e i registri
usati per il trasferimento restano gli stessi.

I due percorsi escludono una dimensione oltre il massimo degli interi con
segno prima di moltiplicare. Il [riscontro degli alberi](../../tale/riscontro_alberi.py)
e quello delle [riprese](../../tale/riscontro_sospese.py) seguono dal codice i
salti di errore, i controlli di indirizzo, le letture e il rilascio. Il risultato
esce dalla riserva prima di `munmap`. Un errore di riserva, un indirizzo che
ripartirebbe da zero o una forma illeggibile terminano senza stampare risultati.
Se il processo termina prima del rilascio, il sistema recupera l’area privata.
La pila temporanea indicata da `--piano` si aggiunge alla riserva.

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

**Proposta.** Il contratto di un lettore esterno deve collegare i byte
inizializzati alla lunghezza che il lettore dichiara di avere scritto.

I casi seguenti guidano l’estensione ai lettori esterni e agli indici
calcolati durante l’esecuzione. Le regole sui blocchi locali sopra descritte
costituiscono il primo caso già compilabile.

Un lettore riceve uno spazio di 4096 byte e vi scrive al massimo 80 byte.
Se dichiara di averne scritti 17, il decodificatore può leggere i primi 17.
Per autorizzare la lettura, occorre sapere anche chi controlla lo spazio,
se è ancora vivo e quali byte il lettore ha davvero inizializzato.
Una seconda lettura potrebbe sovrascrivere i dati mentre il decodificatore
conserva ancora una vista sulla prima risposta.

## Quali informazioni conservare nei tipi

- **Proprietà.** Associare ogni blocco a un’identità distinta dall’indirizzo.
  Trasferire il proprietario consuma il diritto di usare il vecchio nome.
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

Per intervalli che superano il limite di specializzazione si può introdurre
un’operazione verificata che divide una vista in due a un indice controllato.
Una soluzione più generale richiede di dimostrare la disgiunzione usando
le condizioni del percorso. Una prova inconclusa deve impedire l’accesso.
La diagnosi indica la dichiarazione, la scrittura in conflitto, l’ultimo uso
e i valori degli indici per il caso controllato.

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

La prima tappa copre i blocchi locali scalari in un solo flusso di esecuzione.
Le chiamate private con viste hanno un grafo aciclico e usano indici
con un numero limitato di valori. Quando
un indirizzo diventerà osservabile occorrerà dimostrare la corrispondenza
con gli accessi effettivi anche sulle uscite anticipate.
Restano da modellare allocazione dinamica generale, accessi concorrenti, dispositivi
che scrivono direttamente in memoria e interfacce con altri linguaggi.
