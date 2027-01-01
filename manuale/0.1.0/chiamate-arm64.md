<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chiamate, registri e pila su ARM64

La [firma](funzioni.md) stabilisce quali dati si scambiano due funzioni.
Qui puoi seguire i registri che li trasportano e le celle salvate durante
il calcolo. Confronta la [ricorsione](ricorsione.md) di una funzione che
riparte subito con quella che conserva un risultato per il ritorno. Per
un [albero](alberi.md) conta anche lo spazio occupato dai risultati dei figli.

## Come si chiama una funzione privata

Segui una chiamata a `quadrato` in [area](../../esempi/area.tale).
All’ingresso il programma verifica che `misura` sia compresa fra 0 e 100.
Durante la compilazione TALE ha già [dimostrato alla chiamata](obblighi.md#quale-contratto-può-usare-chi-chiama)
che questo intervallo soddisfa il requisito di `quadrato`. Il programma
mette `misura` in `x0`, chiama la funzione con `BL` e ritrova il risultato
in `x0` al ritorno.

Che cosa succede se gli argomenti sono due? Quando sono entrambi parametri,
il chiamante li copia direttamente in `x0` e `x1`. Per due espressioni
generiche deve tenere da parte il primo risultato durante il calcolo del
secondo. Lo salva quindi sulla pila e mette il secondo in `x1`.

La convenzione interna mantiene la pila allineata a 16 byte. La funzione
salva `x29`, `x30`, `x19` e `x21`, copia i parametri in `x19` e, se presente,
`x21`, poi ripristina i quattro registri prima di `RET`. Il lettore riscontra
queste istruzioni, il corpo e la destinazione di ciascun `BL`. Accetta come
destinazione solo l’ingresso di una funzione già controllata con il numero
di parametri previsto.

Il [modello della chiamata](../../tale/registri.py) chiede a Z3 di verificare
anche due casi facili da sbagliare. Gli argomenti potrebbero leggere lo
stesso registro oppure richiedere i registri in ordine inverso. La prova
assume spazio sufficiente e un corpo che restituisca la pila e le celle
salvate intatte.

Per ricavare il massimo, somma allo spazio della chiamata i soli valori
ancora sulla pila quando la chiamata parte. In [area](../../esempi/area.tale) la
cornice di `quadrato` occupa 32 byte. Nelle [prove di chiamata](../../prove/test_chiamate_native.py)
occorre conservare il primo risultato in uno spazio allineato di 16 byte
durante la seconda chiamata. Il massimo sale a 48 byte. Se la seconda
funzione ne chiama una terza, occorrono altri 32 byte e si arriva a 80 byte.

### Come si riparte senza aggiungere una cornice

In [trasferisci](../../esempi/trasferisci.tale), dopo la verifica della
precondizione, ogni passo prepara i due argomenti in `x0` e `x1`.
Immagina che il secondo dipenda ancora dal vecchio valore del primo.
Se il codice aggiornasse subito `x19`, il secondo calcolo leggerebbe
il parametro del passo successivo.

Per questo il corpo continua a leggere i vecchi valori in `x19` e `x21`
anche quando uno degli argomenti richiede una chiamata privata. Trasferisce
i nuovi valori solo alla fine. L’istruzione `B` riprende dalla prima
istruzione del corpo, a prologo già eseguito. Il caso base consegna il
valore in `x0`. Una funzione privata esegue l’epilogo una sola volta.

Il lettore indipendente verifica la posizione in coda, i registri delle
copie, il ripristino di `SP` e la destinazione precisa del salto. Z3
controlla [un passo per parametri arbitrari](../../tale/registri.py).
La prova presuppone che la pila sia allineata e disponibile fino al massimo
calcolato dal riscontro. Quando serve conservare il primo valore durante
il secondo calcolo, il generatore riserva 16 byte separati dalle parole
della cornice e li libera prima del salto.

Le prove sulle chiamate ausiliarie e sul bilancio di pila delle espressioni
giustificano queste ipotesi. La [prova della misura](obblighi.md) stabilisce
che il numero dei passi è finito. Poiché ogni passo restituisce la pila
al livello iniziale, per induzione basta lo spazio di un passo anche
quando la funzione ha più rami ricorsivi.

Le [prove native](../../prove/test_coda_nativa.py) misurano il picco statico
di una funzione privata con scambio e chiamate annidate. Le
[prove di alterazione](../../prove/test_riscontro_coda.py) sostituiscono il salto
con `BL` oppure lo deviano di una parola. Il riscontro deve bloccare la firma.

### Dove si conserva il calcolo ancora da completare

Per [somma](../../esempi/somma.tale) il compilatore
[dimostra che può raccogliere i termini in un accumulatore](obblighi.md#come-si-verifica-un-calcolo-rimasto-in-sospeso).
L’accumulatore diventa un parametro aggiuntivo del corpo.
Il registro `x21` parte da zero per la somma e la sottrazione, da uno per
il prodotto. L’inizializzazione precede la destinazione di `B`.
Rientrare una parola prima perderebbe tutto il lavoro dei passi precedenti.
La pila del calcolo di `somma` raggiunge 32 byte.

Con due parametri il valore supplementare occupa `x22`. Una funzione privata
lo salva all’ingresso insieme a `xzr` e lo ripristina al ritorno. La cornice
passa da 32 a 48 byte. Al passo, il codice salva i primi due argomenti in due
celle allineate da 16 byte, calcola l’accumulatore in `x0`, lo trasferisce
in `x2` e recupera i parametri in `x1` e `x0`. Solo allora aggiorna `x19`, `x21`
e `x22`. Il [riscontro](../../tale/riscontro.py) confronta il calcolo trasformato
con il sorgente e con le istruzioni. Il [modello della pila](../../tale/registri.py)
controlla la separazione fra i depositi temporanei e il valore da ripristinare.
Le [prove della funzione privata](../../prove/test_accumulazione_nativa.py)
eseguono un milione di passi e controllano il risultato dopo il ritorno.

### Quando i parametri occupano più di due parole

Con tre o più parole, il chiamante prepara un blocco di argomenti sulla
pila. Conta otto byte per parola e arrotonda la dimensione per eccesso
a un multiplo di 16. Calcola gli argomenti da sinistra a destra, li deposita
nell’ordine della firma e passa in `x0` il puntatore al blocco.

La funzione privata salva la coppia `x19`, `x20` al posto di `x19`, `x21`.
Copia il puntatore in `x20` e raggiunge la parola di indice `i` aggiungendo
`8 * i` byte alla base. Al ritorno il chiamante libera subito il blocco.

Per tre parole i valori occupano 24 byte. L’allineamento porta il blocco a
32 byte. Alla chiamata occorrono altri 32 byte di cornice, oltre ai risultati
temporanei che attendono ancora sulla pila.

Il riscontro controlla gli spostamenti di ciascun deposito e di ciascun
caricamento, la destinazione della chiamata e il ripristino della pila.
Il [modello dei registri](../../tale/registri.py) considera una parola arbitraria
fra le 3 e le 32 ammesse. Assume pila allineata e disponibile e integrità
delle celle salvate durante il corpo. La cornice conserva anche `x29` e `x30`.

## Come si sceglie fra due parametri

Il corpo di `massimo` occupa due istruzioni AArch64 (8 byte).
`CMP x19, x21` confronta gli ingressi con segno. `CSEL x0, x19, x21, GT`
copia il primo in `x0` se è maggiore, altrimenti copia il secondo.
La traduzione precedente occupava 11 istruzioni (44 byte), contando entrambi
i rami. Il conteggio esclude lettura, precondizione e stampa. I tempi di
esecuzione richiedono [misure separate](prestazioni.md).

### Perché serve il confronto con segno?

**Derivazione nel modello ARM64.** Indichiamo con $a,b$ i due valori con
segno e con $d$ il rappresentante con segno della parola ottenuta sottraendo
$b$ da $a$ modulo $2^{64}$. Chiamiamo $N$ il bit di segno di $d$, $Z$ il
test $d=0$ e $V$ l’indicatore che la differenza matematica esce da
$I_{64}$. Per `GT` il modello richiede $Z=0$ e $N=V$.

Quando la differenza è rappresentabile, $V=0$ e la condizione richiede
esattamente una differenza positiva. Se $a-b>2^{63}-1$, sottrarre $2^{64}$
dà un numero strettamente negativo, quindi $N=V=1$ e $Z=0$. Se $a-b<-2^{63}$,
aggiungere $2^{64}$ dà un numero strettamente positivo, quindi $N=0$ e $V=1$.
I tre casi sono esaustivi. Infatti la differenza appartiene all’intervallo
$[-(2^{64}-1),2^{64}-1]$. Di conseguenza `GT` vale esattamente quando $a>b$.

Prova $a=2^{63}-1$ e $b=-1$. La differenza matematica vale $2^{63}$.
Il segno della parola suggerirebbe di scegliere il secondo parametro.
Il bit $V$ corregge la scelta e `massimo` restituisce il primo. L’operazione
serve qui a fissare gli indicatori del confronto. Se scrivessi nel corpo
TALE la sottrazione a 64 bit con gli stessi argomenti, avresti l’obbligo
ulteriore di giustificare la rappresentabilità del suo risultato.

**Riscontro sul Mac.** Dopo il [collaudo della compilazione](catena.md#chi-compila-il-primo-programma)
mantieni aperta la stessa sessione di comandi e inverti l’ordine dei soli
ingressi.

```sh
"$cartella/massimo" 9223372036854775807 -1
"$cartella/massimo" -1 9223372036854775807
```

Su Darwin 27.3.0 arm64, revisione `75578de`, entrambe le chiamate hanno
stampato `9223372036854775807`. Solo la prima differenza supera il massimo.
Con l’ordine invertito la differenza è proprio $-2^{63}$ e $V=0$.

### Quando si possono usare due valori già pronti?

La scelta diretta è possibile quando il confronto usa due parametri e
ognuna delle alternative restituisce un parametro. Per il solo valore
logico del confronto basta `CSET`, che scrive 1 o 0.

Se uno dei rami contiene un calcolo, il generatore mantiene i salti.
Prendi `se primo > secondo { secondo + 1 } altrimenti { primo }` e assegna
a `secondo` il massimo di [`Intero64`](tipi.md), scritto `Intero` nella firma
per `talec`. Nessun valore di `primo` può superarlo.
Si deve quindi restituire `primo`. Anticipare la somma produrrebbe un
traboccamento su un ramo che il sorgente esclude.

Il lettore indipendente controlla registri, condizione e destinazione.
Le [prove di alterazione](../../prove/test_sintassi.py) sostituiscono anche
una scelta con un salto. Il [controllo semantico](../../tale/macchina.py) delle coppie
`CMP` e `CSEL` o `CSET` chiede a Z3 se esista una coppia di interi a 64 bit
per cui gli indicatori della macchina producano una scelta diversa da quella
del sorgente, nella precondizione o nel corpo. La portata di questa prova
si limita alle istruzioni modellate.

Per ripetere la verifica su macOS arm64, rendi disponibili Python e Z3.
Dalla radice del progetto esegui le prove, controlla la firma e confronta
i risultati delle due chiamate.

```sh
make prova &&
    make esempi &&
    /usr/bin/codesign --verify --strict build/quadrato &&
    printf '12\n' | build/quadrato &&
    printf '3037000500\n' | build/quadrato
echo "$?"
```

Dopo il successo di `codesign` attendi prima `144`, poi una diagnosi di precondizione con codice
`65`. Annota la versione di macOS, l’architettura e le prove saltate. Le prove
dell’albero su un’altra piattaforma coprono soltanto parte di questa catena.

L’eseguibile scalare accetta un argomento decimale per parametro, nell’ordine della
firma. In assenza di argomenti legge dall’ingresso ordinario. Per due interi
accetta un solo spazio fra le cifre dei due numeri oppure un fine riga
fra i valori. Il secondo valore termina al fine riga o alla fine del file. Il processo
emette una sola risposta. Con `printf '5 2\\n6 4\\n' | build/massimo` la
prima riga dà 5 e il processo si chiude prima della seconda.
Il meno è facoltativo e precede almeno una cifra. Il segno più, gli spazi
aggiuntivi e un numero errato di argomenti provocano il rifiuto. Il processo
controlla la precondizione dopo aver convertito tutti i dati e prima del calcolo.

Il [riscontro](../../tale/riscontro.py) controlla anche il numero di argomenti,
il caricamento dei puntatori e l’assegnazione ai registri dei parametri.
Presuppone che la conversione di ciascuna sequenza di cifre in `x10` sia corretta.
Le [prove sui due ingressi](../../prove/test_sintassi.py) alterano i registri
per controllare che il lettore respinga lo scambio dei due valori.

### Come entrano ed escono i dati composti

Per un ingresso o un risultato composto l’eseguibile decimale scambia una
parola di 64 bit per ciascun intero o valore logico. I campi seguono l’ordine
della dichiarazione, anche quando il costruttore li scrive in ordine diverso.
Una variante inizia con il numero del caso, a partire da zero. Seguono i dati
di tutti i casi, con zeri nelle posizioni inattive. I valori logici valgono
0 o 1. La precondizione controlla il dominio prima del calcolo.

Passa ogni parola come argomento distinto oppure separa le parole in ingresso
con uno spazio o un fine riga. L’uscita usa uno spazio tra due parole e termina
la riga dopo l’ultima. Un numero errato di argomenti, una cifra non valida o
un valore fuori intervallo causano l’uscita con codice 65. In modalità ripetuta
ogni gruppo completo di ingressi produce una riga di risposta.

Per [consegna](../../esempi/consegna.tale) il processo legge due parole e ne
stampa quattro. Le visite condividono un blocco per i parametri e uno per
l’esito. Ogni ripresa salva i campi del figlio nella [cornice del padre](permessi.md)
prima di riusare il blocco degli esiti. Il lotto ricorsivo avvia lo stesso
eseguibile decimale per ciascuna riga.

Prima della conversione il processo riserva sulla pila 32 byte di lavoro,
poi un blocco per gli ingressi e uno per i risultati. Allinea ciascun
blocco separatamente a 16 byte. Con 256 ingressi e 128 uscite calcola
`32 + 256 * 8 + 128 * 8`. Sono 3 104 byte a cui si aggiunge la pila delle
espressioni e delle chiamate.

Segui il percorso di un dato. Durante la lettura `x22` passa da un argomento
al successivo, `x21` conta le parole che mancano e `x23` indica la prossima
destinazione. A lettura conclusa `x20` punta al primo dato.

Il programma deposita tutti i risultati prima di iniziare la stampa. In
questo modo l’uscita rimane vuota anche se fallisce l’ultimo componente.
Il riscontro controlla i due cicli, gli indirizzi dei componenti e il rilascio
della riserva prima di elaborare il gruppo successivo.
Le [prove sul riscontro dei composti](../../prove/test_riscontro_composti.py)
alterano singole istruzioni prima della firma, fra cui il deposito di una
parola e il passo del contatore.

### Dove si conservano i risultati dei figli

Per [cardinalità](../../esempi/cardinalità.tale) il
[generatore](../../tale/albero_nativo.py) legge i figli prima del padre. Con
`n` nodi interni chiede a `mmap` una zona privata in lettura e scrittura
di `16 × (n + 1)` byte. Rifiuta una misura fuori dominio, una riserva fallita
o un indirizzo finale che trabocca. `x27` indica la base e `x28` il limite
escluso. La prima cella libera è in `x25`. Ogni cella contiene il risultato
di un sottoalbero e il numero dei suoi nodi.

La lettura di un caso vuoto controlla che resti spazio e deposita una
coppia. Quando arriva il padre, il lettore deve poter sostituire le due
coppie dei figli con una sola. Per esempio, con un unico nodo interno
trova due casi vuoti. Le loro misure sono zero. La coppia del padre ha
misura uno e occupa il posto del primo figlio.

In generale la riduzione richiede che resti almeno un nodo in `x24` e
che siano disponibili due celle. Legge i risultati sinistro e destro in
`x19` e `x21` e le rispettive misure in `x12` e `x13`. L’eventuale dato
si trova in `x10`. Calcola la misura del padre in `x14` e riusa la prima
delle due celle per la nuova coppia.

Alla fine della riga devono restare una sola cella e zero nodi da elaborare.
Il programma legge la radice e chiama `munmap` prima di stampare. Se rileva
un errore, il processo termina e il sistema recupera le aree ancora riservate.

Il [riscontro](../../tale/riscontro_alberi.py) impone le guardie prima degli
accessi. Z3 verifica [il passo sulla memoria](../../tale/memoria_alberi.py)
assumendo che il sistema fornisca l’area richiesta, allineata e separata
dagli ingressi e dalla pila. Le [prove native](../../prove/test_alberi_nativi.py)
eseguono entrambe le forme estreme con 10 001 nodi. Tutti i risultati
di un lotto restano in attesa fino alla convalida dell’ultima riga.

Il [controllo dei salti](catena.md) verifica dove riprende il calcolo.
Il [piano di macchina](obblighi.md) rende visibili gli obblighi sui registri.
Il [confronto fra unità](unita.md) usa questi stessi costi per valutare
le alternative di esecuzione.
