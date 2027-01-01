<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chiamate, registri e pila su ARM64

La [firma](funzioni.md) stabilisce quali dati si scambiano due funzioni.
Qui puoi seguire i registri che li trasportano e le celle salvate durante
il calcolo. Confronta la [ricorsione](ricorsione.md) di una funzione che
riparte subito con quella che conserva un risultato per il ritorno. Per
un [albero](alberi.md) conta anche lo spazio occupato dai risultati dei figli.

## Come si chiama una funzione privata

In [area](../../esempi/area.tale), il programma controlla all’ingresso che
`misura` sia fra 0 e 100. Il requisito di `quadrato` è già stato
[dimostrato alla chiamata](obblighi.md#quale-contratto-può-usare-chi-chiama).
Il codice passa la misura in `x0`, chiama con `BL` e riceve il risultato in
`x0`. Quando entrambi gli argomenti sono parametri li copia direttamente
in `x0` e `x1`. Per due espressioni generiche conserva il primo valore sulla
pila mentre calcola il secondo, che passa in `x1`.

La convenzione interna mantiene la pila allineata a 16 byte. La funzione
salva `x29`, `x30`, `x19` e `x21`, copia i parametri in `x19` e, se presente,
`x21`, poi ripristina i quattro registri prima di `RET`. Il lettore riscontra
queste istruzioni, il corpo e la destinazione di ciascun `BL`. Accetta come
destinazione solo l’ingresso di una funzione già controllata con il numero
di parametri previsto.

Il [modello della chiamata](../../tale/registri.py) controlla con Z3 anche il
caso in cui entrambi gli argomenti leggono lo stesso registro o li leggono
in ordine inverso. Assume spazio disponibile e un corpo che restituisca
la pila e le celle salvate intatte. Il riscontro somma al consumo della
chiamata i soli dati ancora presenti sulla pila. In [area](../../esempi/area.tale)
la cornice di `quadrato` occupa 32 byte. Nelle [prove di chiamata](../../prove/test_chiamate_native.py)
il primo risultato salvato durante la seconda chiamata porta il massimo a
48 byte. Se quest’ultima ne chiama un’altra si arriva a 80 byte.

### Come si riparte senza aggiungere una cornice

In [trasferisci](../../esempi/trasferisci.tale), dopo la verifica della
precondizione, ogni passo prepara i due argomenti in `x0` e `x1`.
Un argomento può chiamare un’altra funzione privata. Il calcolo legge
ancora i parametri precedenti in `x19` e `x21`. Solo alla fine copia i nuovi
valori in questi registri. L’istruzione `B` riporta il controllo alla prima
istruzione del corpo, dopo il prologo. Il caso base consegna il valore
in `x0` e, per una funzione privata, attraversa l’epilogo una sola volta.

Il lettore indipendente verifica la posizione in coda, i registri delle
copie, il ripristino di `SP` e la destinazione precisa del salto. Z3
controlla [un passo per parametri arbitrari](../../tale/registri.py).
Con una pila allineata e disponibile fino al massimo riscontrato, l’eventuale
deposito di 16 byte conserva il primo valore durante il secondo calcolo,
lascia intatte le parole della cornice e viene liberato prima della ripresa.
Le prove sulle chiamate ausiliarie e sul bilancio di ogni espressione
sostengono queste ipotesi. La [prova della misura](obblighi.md) stabilisce
che i passi sono finiti. Per induzione il picco di pila resta quello di un
passo, anche con più rami ricorsivi.

Le [prove native](../../prove/test_coda_nativa.py) misurano il picco statico
di una funzione privata con scambio e chiamate annidate. Le
[prove di alterazione](../../prove/test_riscontro_coda.py) sostituiscono il salto
con `BL` oppure lo deviano di una parola. Il riscontro deve bloccare la firma.

### Dove si conserva il calcolo ancora da completare

Per [somma](../../esempi/somma.tale) il compilatore
[prova la trasformazione](obblighi.md) e aggiunge al corpo un parametro per
l’accumulatore. Il registro `x21` parte da zero per la somma e la sottrazione,
da uno per il prodotto. L’inizializzazione precede la destinazione di `B`.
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

Per tre o più parole il chiamante riserva un blocco di otto byte per parola,
arrotondato al multiplo di 16 successivo o uguale. Calcola gli argomenti da
sinistra a destra, li deposita in ordine e passa l’indirizzo del blocco in
`x0`. La funzione privata salva `x19` e `x20` al posto di `x19` e `x21`,
copia il puntatore in `x20` e legge la parola di indice `i` a distanza
`8 * i` byte. Il chiamante libera il blocco subito dopo il ritorno.
Per tre parole occorrono quindi 32 byte di argomenti e 32 di cornice,
oltre ai temporanei vivi nel punto della chiamata.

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

La scelta diretta richiede due parametri come operandi del confronto e un
parametro per ciascuna alternativa. Per ottenere il valore logico del solo
confronto, `CSET` scrive 1 o 0. Se un ramo contiene un calcolo, il generatore
conserva i salti. Per esempio, con `se primo > secondo { secondo + 1 }
altrimenti { primo }` e il secondo ingresso al massimo, anticipare la somma
provocherebbe un traboccamento.

Il lettore indipendente controlla registri, condizione e destinazione.
Le [prove di alterazione](../../prove/test_sintassi.py) sostituiscono anche
una scelta con un salto. Il [controllo semantico](../../tale/macchina.py) delle coppie
`CMP` e `CSEL` o `CSET` chiede a Z3 se esista una coppia di interi a 64 bit
per cui gli indicatori della macchina producano una scelta diversa da quella
del sorgente, nella precondizione o nel corpo. La portata di questa prova
si limita alle istruzioni modellate.

Per una verifica su macOS arm64, dalla radice del deposito con Python e Z3
disponibili, eseguire le prove, controllare la firma e osservare i due esiti.

```sh
make prova
make esempi
/usr/bin/codesign --verify --strict build/quadrato
printf '12\n' | build/quadrato
printf '3037000500\n' | build/quadrato
echo "$?"
```

Si attendono prima `144` e poi una diagnosi di precondizione con codice
`65`. Annotare versione di macOS, architettura e prove saltate. Le prove
dell’albero su un’altra piattaforma coprono soltanto parte di questa catena.

L’eseguibile scalare accetta un argomento decimale per parametro, nell’ordine della
firma. In assenza di argomenti legge dall’ingresso ordinario. Per due interi
accetta un solo spazio fra le cifre dei due numeri oppure un fine riga
fra i valori. Il secondo valore termina al fine riga o alla fine del file.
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

Il processo riserva sulla pila 32 byte per la conversione, poi un blocco per
gli ingressi e uno per i risultati, allineati separatamente a 16 byte.
Durante la lettura `x22` avanza fra gli argomenti, `x21` conta le parole
rimanenti e `x23` indica la prossima destinazione. Al termine `x20` punta
al primo dato. Il calcolo deposita ogni risultato prima di iniziare la stampa,
così l’uscita resta vuota se un componente fallisce. Con 256 ingressi e 128
uscite la riserva è di 3104 byte oltre alla pila delle espressioni e delle
chiamate. Il riscontro controlla i due cicli, gli indirizzi dei componenti
e il ripristino della riserva prima della ripetizione.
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

Il caso vuoto controlla che resti spazio e deposita una coppia. Una riduzione
richiede un nodo residuo in `x24` e almeno due celle vive. Legge i risultati
sinistro e destro in `x19` e `x21`, le rispettive misure in `x12` e `x13`.
Il dato eventuale si trova in `x10`. Calcola la misura del padre in `x14`
e riusa la prima delle due celle per la nuova coppia. A fine riga occorrono
zero nodi residui e una sola cella. Il programma legge la radice e chiama
`munmap` prima di stampare. Su errore il processo termina e il sistema
recupera le eventuali aree ancora riservate.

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
