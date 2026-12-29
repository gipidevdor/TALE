<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chi può leggere, scrivere e liberare la memoria?

Oggi una [funzione scalare](lingua.md) riceve uno o due interi e restituisce
un intero. `sia` permette di dare un nome a un’espressione nel suo ambito.
Il nome può comparire solo dove l’espressione è visibile. Il programma
TALE non dispone di indirizzi, prestiti o istruzioni per liberare memoria.

## Quanto spazio occupa la ricorsione?

La [ripresa in coda](catena.md#come-si-riparte-senza-aggiungere-una-cornice)
riusa la cornice corrente. Per una [lista dinamica](../esempi/conta.tale)
la lettura segue l’ordine dei nodi. La funzione possiede il tratto ancora da
leggere. Può copiare il valore della testa nell’espressione del passo e
trasferire una sola volta la coda. La rappresentazione esclude puntatori
ai nodi, riferimenti mutabili e liberazioni. Il programma legge la prossima
testa solo quando la misura è positiva e l’ingresso contiene un’altra parola.

Il [riscontro ARM64](../tale/riscontro_catene.py) ricava dai byte gli accessi,
il controllo della lunghezza, i salti di ritorno e lo spazio temporaneo
di ogni espressione. Prima della firma Z3 verifica gli intervalli del vettore
degli argomenti, il cursore nei testi, l’area di lettura e stampa e il ripristino
della pila. Il modello assume un ingresso finito, argomenti validi forniti dal
sistema, pila allineata disponibile fino al picco dichiarato e le normali
convenzioni delle chiamate di sistema. In attesa di dati da un canale aperto,
la prova di terminazione del calcolo non promette tempi di risposta del canale.

Per `./talec esempi/conta.tale --piano` il massimo è 64 byte. Di questi,
32 servono al testo. I temporanei appartengono al singolo passo e scadono
prima della lettura successiva. Le [prove sui byte](../prove/test_riscontro_catene.py)
alterano il contatore, l’indirizzo di lettura e le destinazioni dei salti.
Il limite riguarda la pila del calcolo nativo. Il comando raccoglie i risultati
del lotto prima di stamparli.

### Come si leggono i risultati dei figli?

In [cardinalità](../esempi/cardinalità.tale) la pila di macchina ha picco
fisso. Le coppie di risultato e numero di nodi occupano una riserva privata
di 16 × (n + 1) byte per n rami interni. Con un albero inclinato a destra si
possono leggere tutte le foglie prima del primo ramo. Per questo serve
anche la cella in più. Il lettore verifica lo spazio prima di una scrittura
e la presenza di due celle inizializzate prima di combinare due risultati.
La combinazione sostituisce le ultime due celle con una sola. Quando finisce
la riga devono restare una radice e zero rami da ridurre.

Z3 controlla la [base e il passo dell’invariante](../tale/memoria_alberi.py).
Le misure delle celle attive sono non negative. La loro somma più il numero
di rami residui vale n. Ogni cella attiva è inizializzata e allineata.
L’indice della prima libera rimane fra base e limite escluso, estremi inclusi.
La lettura può terminare per errore anche dopo aver ricevuto un prefisso valido.

### Come si conserva un calcolo sospeso?

Per [fibonacci](../esempi/fibonacci.tale) il massimo riservato è
32 × (n + 1) byte. Ogni cornice allineata conserva il parametro del padre,
il primo risultato e la fase della ripresa. Alla discesa la somma di profondità
e parametro corrente non supera il parametro iniziale. Il primo ritorno
può riusare la stessa cornice per il secondo figlio. Il [modello](../tale/memoria_sospese.py)
controlla la cima e una cella arbitraria del prefisso, incluse inizializzazione,
conservazione e riduzione della profondità.

I due percorsi escludono una dimensione oltre il massimo degli interi con
segno prima di moltiplicare. Il [riscontro degli alberi](../tale/riscontro_alberi.py)
e quello delle [riprese](../tale/riscontro_sospese.py) seguono dal codice i
salti di errore, i controlli di indirizzo, le letture e il rilascio. Il risultato
esce dalla riserva prima di `munmap`. Un errore di riserva, un indirizzo che
ripartirebbe da zero o una forma illeggibile terminano senza stampare risultati.
Se il processo termina prima del rilascio, il sistema recupera l’area privata.
La pila temporanea indicata da `--piano` si aggiunge alla riserva.

Assumiamo che il sistema rispetti l’interfaccia di `mmap` e `munmap`, che una
riserva riuscita sia contigua, allineata e distinta da ingresso e pila,
e che i byte richiesti siano disponibili quando vengono usati. La prova
riguarda le discipline di accesso dei due percorsi compilati. Il compilatore
non offre ancora un allocatore generale o riferimenti mutabili nel sorgente.
L’interprete usa la memoria del processo Python e serve anche a confrontare
gli esiti con quelli dei binari.

## Dove sono i dati di una sequenza?

In [sequenza](../esempi/sequenza.tale) la prima riga `12 7` fornisce
un segnale e un fondo. Il nome `livello` vale 20 per quella coppia.
Il [contratto](verifica.md#che-cosa-vale-per-una-sequenza) riguarda il
calcolo su due interi. Il codice di ingresso gestisce gli spazi di memoria.

1. [Il lettore del lotto](../tale/lotto.py) accetta fino a 1 048 576 righe
   di 256 byte ciascuna al massimo, compreso l’eventuale fine riga.
   Converte i dati in coppie di interi a 64 bit con segno. Per un ingresso
   singolo scrive zero nel secondo campo.
2. Nel [canale nativo](../tale/lotto_nativo.py) un conteggio di quattro byte
   precede le coppie. Per N posizioni servono 16 × N byte di dati e 8 × N
   byte di risultato. I campi iniziano dal byte meno significativo.
3. Le [prove del canale](../prove/test_canale.py) e quelle del
   [lotto nativo](../prove/test_lotto_nativo.py) coprono anche trasferimenti
   parziali e richieste troncate. Il [controllo del contratto](verifica.md)
   da solo lascia aperti validità degli indirizzi e durata dei blocchi.

I criteri di proprietà e prestito nelle sezioni seguenti sono proposte.
Gli esempi descrivono comportamenti attesi e lasciano aperta la sintassi.

### Limiti del percorso NEON

Il [processo vettoriale](../strumenti/neon.c) tiene separati 2048 interi
di ingresso e 1024 risultati. Per un blocco di `n` righe legge due coppie
solo quando `i + 1 < n`. L’ultimo indice letto è quindi `2*i + 3 < 2*n`
e l’ultimo scritto è `i + 1 < n`. Se resta una riga, il processo duplica
i suoi due campi nelle due corsie e conserva solo il primo risultato.
Un blocco troncato viene rifiutato prima del calcolo. Le [prove di confine](../prove/test_neon.py)
confrontano i byte anche dopo più richieste sullo stesso canale.

## Un primo problema di sistema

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
  duplicare il diritto di liberarlo. Decidere se la fine dell’ambito
  libera automaticamente il blocco o richiede un consumo esplicito su ogni
  uscita, compresi gli errori. Impedire due liberazioni lascia ancora
  aperta la possibilità di una perdita di memoria.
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

Se due intervalli dipendono dall’ingresso, una prima soluzione può offrire
un’operazione verificata che divide una vista in due a un indice controllato.
Una soluzione più generale richiede di dimostrare la disgiunzione usando
le condizioni del percorso. Una prova inconclusa deve impedire l’accesso.
La diagnosi dovrebbe indicare dove nasce il prestito, quale operazione
lo invalida e dove potrebbe essere ancora usato.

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

La prima tappa proposta riguarda un solo flusso di esecuzione e un blocco
di dimensione fissa. Verificare che ogni accesso del programma tradotto
rispetti i permessi del sorgente, anche sulle uscite anticipate. Confrontare
le letture e scritture effettive con quelle ammesse dal modello. Per estendere
la garanzia al codice macchina serve giustificare anche la traduzione degli
indirizzi e dei salti e dichiarare le ipotesi su piattaforma e chiamate esterne.
Restano da modellare allocazione dinamica generale, accessi concorrenti, dispositivi
che scrivono direttamente in memoria e interfacce con altri linguaggi.
