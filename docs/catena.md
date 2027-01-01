<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dal sorgente al processo su Apple Silicon

La domanda decisiva è se l’eseguibile calcoli proprio la funzione di cui
abbiamo [verificato il contratto](verifica.md). Qui distinguiamo i controlli
ripetibili oggi dai traguardi che richiedono ancora una dimostrazione.

## Chi compila il primo programma?

Quando esegui il compilatore, il sistema legge
la prima riga di [talec](../talec) e cerca `python3` nel percorso dei comandi.
Python esegue il [comando](../tale/comando.py), che verifica la funzione con Z3.
Con il solo sorgente, l’interprete valuta l’albero tipato. Con `--compila`
o `-o`, il generatore prepara le istruzioni da consegnare al processore.
Nella [funzione massimo](../esempi/massimo.tale) il confronto fra i due dati
seleziona il valore da restituire. Le tre garanzie sono già state controllate
quando il programma parte. Il programma prodotto non avvia il risolutore.

Su macOS arm64, quando richiedi la compilazione con `--compila` o `-o`, il comando
legge insieme [avvio](../compilatore/avvio.tale), [scorri](../compilatore/scorri.tale),
[carattere](../compilatore/carattere.tale), [separa](../compilatore/separa.tale) e [seleziona](../compilatore/seleziona.tale). Verifica il nucleo, lo compila
in una cartella temporanea, lo firma e avvia un processo per la durata della
compilazione. Con `--continuo` lo mantiene attivo fra una modifica e la successiva.
Il lettore gli invia il sorgente per ottenere gli intervalli dei nomi,
i codici di parole e segni e le costanti. Per raggruppare le espressioni
usa la [tabella delle precedenze](autocompilazione.md#come-si-raggruppano-le-espressioni)
calcolata da un nucleo separato.
Il generatore chiede ad `avvio` la codifica della scelta con segno `>` per due
alternative già nei registri. La richiesta di scelta passa dalla funzione pubblica.
Per le cifre, il riscontro legge anche la guardia e il passo della scansione
e controlla direttamente le chiamate private. La [prova di avvio](../prove/test_avvio.py)
registra entrambe le richieste e confronta le immagini prima della firma.

```sh
mkdir -p build
./talec esempi/massimo.tale -o build/massimo
file build/massimo
./build/massimo -7 -2
```

Il comando `file` riconosce un eseguibile Mach-O arm64. Il processo stampa
`-2`. Per trasferire nel tempo il lavoro di Python a TALE segui il percorso
di [autocompilazione](autocompilazione.md).

## Che cosa produce oggi talec

[Il comando](../tale/comando.py) legge il testo UTF-8. Il verificatore,
[l’interprete](../tale/interprete.py) e [il generatore nativo](../tale/nativo.py)
ricevono lo stesso albero tipato.
La compilazione richiede Python e il risolutore Z3. Il generatore codifica
direttamente le istruzioni AArch64 e i comandi di caricamento Mach-O.
Per questa emissione non invoca assemblatore, collegatore o compilatore esterno.

### Come si traduce un’espressione scalare

[Il compilatore](../tale/intermedio.py) visita i figli da sinistra a destra e
numera ogni occorrenza dopo i figli. Il numero del passo identifica il registro
virtuale che riceve il risultato. In [quadrato](../esempi/quadrato.tale) i passi
1 e 2 leggono entrambi `lato`. Il passo 3 moltiplica i valori 1 e 2. Poiché
entrambi sono già disponibili in `x19`, l’emettitore usa direttamente quel
registro per i due fattori e controlla la metà alta del prodotto in `x2`.

Nella compilazione nativa [operazioni.tale](../compilatore/operazioni.tale)
riceve un lotto per espressione. Ogni riga contiene il codice del nodo, la
destinazione, tre campi per gli operandi e due indicatori per la disponibilità
dei parametri e il confronto diretto della guardia. Il nucleo restituisce
l’operazione, la destinazione e i tre campi. Per le chiamate il terzo campo
indica l’arità. Gli argomenti dopo il secondo restano nella tabella locale
insieme ai nomi e alle costanti. Python controlla ogni campo prima di emettere
il corpo. Le stesse regole producono i passi al primo avvio e con `--piano`.

Il postordine numera anche i rami esclusi. Solo il percorso scelto valuta i
relativi passi di `se`, `e` e `o`. In [massimo](../esempi/massimo.tale) la
guardia confronta due parametri e i due risultati sono già disponibili.
Bastano `CMP` e `CSEL`. Il [riscontro](../tale/riscontro.py) riparte dall’albero
tipato e [respinge anche passi validi per un altro programma](../prove/test_riscontro_intermedio.py).

### Come si costruisce l’immagine

- **Macchina.** Nel percorso scalare il primo parametro resta in `x19`, il secondo in `x21`.
  La lettura usa `x10` come accumulatore, `x20` per il carattere successivo e
  `x22` per conservare il puntatore al secondo argomento. Il valore di ogni
  espressione finisce in `x0`. La pila cresce a passi di 16 byte. Somma, differenza e
  negazione controllano l’indicatore di traboccamento. Per il prodotto la metà
  alta deve ripetere il segno della metà bassa. I salti evitano i rami esclusi.
- **Formato.** L’immagine arm64 contiene una pagina iniziale di 16 KiB.
  `LC_MAIN` indica l’inizio del codice in `__TEXT,__text`.
  Il file dichiara macOS 11 come destinazione minima, richiede il caricatore
  dinamico e dichiara `libSystem`. La versione minima effettivamente collaudata
  va registrata separatamente. [Definizioni Mach-O di Apple](https://github.com/apple-oss-distributions/xnu/blob/main/EXTERNAL_HEADERS/mach-o/loader.h)
- **Sistema.** L’eseguibile usa direttamente `svc 0x80` con il numero in
  `x16` per leggere, scrivere e terminare. Questa convenzione dipende dal
  nucleo di macOS. L’ABI delle funzioni descrive invece il passaggio degli
  argomenti, i registri e la pila alle chiamate. Il generatore non consulta
  intestazioni o librerie del kit di sviluppo (SDK) durante l’emissione.
  Una nuova versione del nucleo richiede di riprovare l’interfaccia diretta.
  [ABI Apple arm64](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms) · [Gestione delle chiamate nel nucleo](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/dev/arm/systemcalls.c)
- **Controlli locali.** Il [lettore indipendente](../tale/riscontro.py)
  ricava l’ingresso da `LC_MAIN` e la lunghezza da `__TEXT,__text`.
  [Il comando](../tale/comando.py) firma una copia temporanea con
  `codesign --sign -`, verifica la firma con `--verify --strict` e rilegge
  il file. La destinazione viene sostituita solo se i controlli riescono.

### Che cosa può cambiare durante la firma?

Il lettore riconosce il profilo specifico degli eseguibili emessi da TALE.
Controlla architettura, segmenti, permessi, allineamento, caricatore, libreria
e versione di destinazione. L’ingresso deve coincidere con il primo byte della
sezione. Il lettore esclude dal testo il riempimento finale di pagina.
Una dimensione arbitraria letta dal file non può estendere la sezione oltre
il segmento o aggiungere un comando sconosciuto.

Prima della firma il testo letto deve coincidere con i byte emessi.
Sul percorso decimale il lettore distingue i quattro gestori dai rispettivi
messaggi tramite `ADR`, la lunghezza in `x2` e la sequenza di scrittura
e uscita. Verifica che i salti diretti `B`, `BL` e `B.cond` restino nella
sezione e fuori dalle stringhe. Il controllo vale anche per i programmi
persistenti, che non contengono queste quattro diagnosi. Il riscontro
delle espressioni controlla separatamente i registri e i bersagli attesi.

La firma aggiunge un comando `LC_CODE_SIGNATURE` e occupa lo spazio dichiarato
da `__LINKEDIT`. TALE ricontrolla il profilo firmato e confronta l’intero
testo con la copia in memoria, comprese le diagnosi. Una firma valida di
un programma diverso fallisce questo confronto. La firma locale ad hoc
serve al controllo d’integrità. Le [prove sul formato](../prove/test_immagine.py) spostano l’ingresso di
quattro byte e deviano i salti nelle stringhe. Le [prove di pubblicazione](../prove/test_firma.py)
sostituiscono il programma con un altro firmato e controllano che il comando
conservi la destinazione precedente.

```sh
python3 -B -m unittest -v prove.test_immagine prove.test_firma
```

## Quale ingresso deve raggiungere un salto?

Il [riscontro del flusso](../tale/riscontro.py) legge la sezione completa
dal punto di ingresso. Per ogni ramo ricava dai byte la condizione e la
destinazione. Confronta la posizione con l’inizio del blocco che ha riconosciuto
nell’immagine. Un indirizzo può ricadere nel codice e raggiungere il percorso
sbagliato. Per esempio, un argomento mancante e una precondizione falsa
terminano entrambi con 65, ma devono stampare diagnosi diverse. Il lettore
riconosce i quattro gestori in ordine e controlla che il ramo di rifiuto
raggiunga il secondo, anche se il generatore ha scambiato le proprie etichette.

| Percorso | Collegamento che il lettore esige |
| --- | --- |
| Argomenti e ingresso ordinario | La fine del numero raggiunge il controllo delle cifre. Ogni altro dato riparte dalla preparazione del lettore. |
| Stampa | La divisione riprende dalla cifra successiva finché il quoziente è diverso da zero. Nel modo ripetuto il programma restituisce alla pila i 32 byte di lavoro e gli eventuali blocchi dei dati prima di ripartire. |
| Lotto binario | Una lettura incompleta riprende il trasferimento. La chiamata di ogni coppia raggiunge il salvataggio del ritorno. |
| Nastro | Ogni ritorno al passo attraversa il controllo del contatore. La scrittura precede la scelta della prossima lettura. |
| Avvio | Il passo incrementa l’indice e torna alla guardia prima di leggere un altro byte. La scelta fra due registri passa direttamente alla risposta. |

### Come raggiungo una ripresa oltre un MiB?

Un salto condizionato ARM64 raggiunge da −262 144 a 262 143 istruzioni
rispetto alla propria posizione. Nella ricorsione con chiamate sospese,
se la destinazione supera questo intervallo, TALE emette la condizione
opposta con uno spostamento di otto byte, poi un salto diretto `B`.
Quando la condizione originale vale, il secondo salto parte dal proprio
indirizzo. Altrimenti la prima istruzione lo scavalca. Il salto diretto
ammette ovunque da −33 554 432 a 33 554 431 parole di quattro byte.
Una destinazione ancora fuori portata blocca la generazione.

Ogni parola inserita può allontanare altre destinazioni. Il generatore
ricalcola le distanze finché l’insieme dei salti da estendere resta uguale.
Nessuna distanza diminuisce in valore assoluto. Ogni giro che cambia il
piano aggiunge almeno un salto all’insieme finito dei rami condizionati.
Questo dimostra che il calcolo delle posizioni termina anche in
[cascata](../prove/test_salti_estesi.py).

Il lettore risale dai byte alla condizione del sorgente e a entrambe le
uscite. Rifiuta qualunque ingresso nella seconda parola della coppia.
La coppia preserva i registri, i flag NZCV, la memoria e il puntatore di pila.
Il percorso più lungo esegue un’istruzione in più e raggiunge lo stesso
blocco. Ogni arco conserva quindi la misura di terminazione e le regioni
di memoria provate per il blocco originale. Le [prove sui salti](../prove/test_riscontro_salti_estesi.py)
esaminano 14 condizioni per ciascuna delle 16 combinazioni di flag.
La selezione delle visite resta sulla CPU. L’estensione usa il controllo
di flusso diretto senza occupare un registro per l’indirizzo.

### Da dove viene l’indirizzo di ritorno?

Nel lotto, nel nastro e nell’avvio il primo salto scavalca il calcolo e raggiunge la
riserva di pila del ciclo. La chiamata pubblica con `BL` scrive in `x30`
l’indirizzo dell’istruzione successiva. Il destinatario lo copia in `x28`
prima di eseguire il calcolo, così una chiamata privata può riusare `x30`.
Il lettore pretende `RET x28` alla fine del corpo pubblico e `RET x30` dopo
il ripristino della cornice privata. Respinge anche un `BR x28` che raggiungerebbe
lo stesso indirizzo con una diversa istruzione.

Nella [scansione con parole](../compilatore/avvio.tale) il ritorno pubblico
è già avvenuto quando `x28` riceve lo stato iniziale 255. Per ciascun byte
accettato in `x21`, `ADR` carica in `x2` la base della tabella, `ADD` aggiunge
lo stato spostato di otto bit e `LDRB` carica il nuovo stato in `w28`.
L'indice copre 0…65 535. Il caricamento azzera i bit alti. Le chiamate
private preservano `x28`. Dopo il controllo di stato 3, `x2` compone i due
campi e `x22` avanza di quattro. Il riscontro separa la tabella in coda
al codice e respinge i salti verso i dati. [Z3](../tale/registri.py)
verifica l'indirizzo e la corrispondenza delle due codifiche a 32 bit.

Lo [stato 4](../tale/lotto_nativo.py) lascia in `x0` il codice del segno.
`x1` contiene lo stato. `MOVZ` inizializza `x2` a 65 535, poi `BFI` copia
i 16 bit bassi di `w0` nella metà alta di `w2`. Per lo stato 1 `MOVK` inserisce
invece 1. `STR` scrive la cella, avanza `x22` di quattro e il salto raggiunge
il deposito degli estremi in `x20` e `x26`. Solo lo stato zero scrive il valore
su otto byte. La [prova sui registri](../tale/registri.py) confronta i campi
con i marcatori matematici. Il [riscontro](../prove/test_riscontro_scansione.py)
rifiuta la perdita del secondo campo e il salto che aggiunge un valore.

### Dove restano le coordinate fra due unità?

Nella [vista con coordinate](../tale/lotto_nativo.py) la pila aggiunge 64
pagine da 4 KiB al blocco della risposta. `x25` punta alla vista, `x23`
conserva la lunghezza, `x26` la fine esclusiva e `x22` la posizione di scrittura.
`x3` ricorda il puntatore prima del record. Se il puntatore non cambia, anche
lo spazio o il commento partecipa al conteggio. Dopo il calcolo dello stato,
`LDP` riprende la riga in `x19` e la colonna in `x21` da `sp+8`. `x20` attraversa
il tratto consumato e `LDRB` carica la classe in `w24`. Le due espressioni
TALE restituiscono a turno il nuovo contatore in `x0`. La pila resta allineata
e `STP` conserva la coppia per la prossima unità. Il byte rifiutato si legge
soltanto nel passo seguente. Il piano riporta la pila delle chiamate a parte.

`x2` e `x3` riuniscono i due campi ridotti di uno. La scrittura di `w2`
avanza `x22` di quattro. Per lo stato decimale 0 o 1 in `x1`, con un segno in
`x27` e almeno due byte consumati, l'aggiunta di 65 536 in `w2` aggiorna
solo la colonna. La coda usa `STP w19, w21, [x22], 8`. Il [riscontro](../prove/test_riscontro_scansione.py)
rifiuta anche un postindice zero, che perderebbe gli otto byte finali.
I registri del documento e dell’automa mantengono gli stessi ruoli. Non
servono `x18`, una nuova chiamata privata o registri vettoriali.

Il ciclo riserva 16 KiB per il lotto e 64 KiB per il sorgente di avvio.
Con una vista aggiunge 32 byte di controllo, 16 byte allineati per il
conteggio e una risposta da 1 MiB nel profilo ordinario per il caso estremo di 65 536 costanti isolate. Nel
nucleo il salto per lo stato 3 scavalca il marcatore e il deposito del
valore decimale. Un rifiuto iniziale salta tutte le scritture e avanza
di un byte. Il [riscontro](../prove/test_riscontro_scansione.py) riconosce
le istruzioni che sottraggono uno dalla fine, uniscono i due campi,
aggiornano il cursore e inviano il numero di byte prodotti. Cambiare
l’ampiezza di una scrittura o perdere i 16 byte di riserva blocca la firma. Il ritorno alla
richiesta successiva conserva questa riserva. La voce `Pila massima` di
`--piano` si riferisce alla funzione pubblica e alle sue chiamate private.
Il piano usa il profilo decimale anche per la funzione di una sequenza. Quando si dimensiona la pila del processo
occorre aggiungere lo spazio del percorso esterno. Il caso di avvio usa
anche le cornici delle chiamate private dal ciclo. La verifica con Z3
della convenzione privata riguarda `x30`. Per `x28` il controllo è strutturale.
Il riscontro impone la copia in ingresso, esclude scritture intermedie a
`x28` nel corpo e pretende il ritorno attraverso lo stesso registro.

Le [prove sul flusso](../prove/test_flusso.py) modificano le parole già
risolte prima della composizione del file. Il caso che salta oltre la guardia
del ciclo conserva la destinazione entro la sezione e perde il controllo
sul byte successivo. Per ripeterlo esegui dalla radice:

```sh
python3 -B -m unittest -v prove.test_flusso prove.test_riscontro_chiamate
```

## Come si chiama una funzione privata

In [area](../esempi/area.tale), il programma controlla all’ingresso che
`misura` sia fra 0 e 100. Il requisito di `quadrato` è già stato
[dimostrato alla chiamata](verifica.md#quale-contratto-può-usare-chi-chiama).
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

Il [modello della chiamata](../tale/registri.py) controlla con Z3 anche il
caso in cui entrambi gli argomenti leggono lo stesso registro o li leggono
in ordine inverso. Assume spazio disponibile e un corpo che restituisca
la pila e le celle salvate intatte. Il riscontro somma al consumo della
chiamata i soli dati ancora presenti sulla pila. In [area](../esempi/area.tale)
la cornice di `quadrato` occupa 32 byte. Nelle [prove di chiamata](../prove/test_chiamate_native.py)
il primo risultato salvato durante la seconda chiamata porta il massimo a
48 byte. Se quest’ultima ne chiama un’altra si arriva a 80 byte.

### Come si riparte senza aggiungere una cornice

In [trasferisci](../esempi/trasferisci.tale), dopo la verifica della
precondizione, ogni passo prepara i due argomenti in `x0` e `x1`.
Un argomento può chiamare un’altra funzione privata. Il calcolo legge
ancora i parametri precedenti in `x19` e `x21`. Solo alla fine copia i nuovi
valori in questi registri. L’istruzione `B` riporta il controllo alla prima
istruzione del corpo, dopo il prologo. Il caso base consegna il valore
in `x0` e, per una funzione privata, attraversa l’epilogo una sola volta.

Il lettore indipendente verifica la posizione in coda, i registri delle
copie, il ripristino di `SP` e la destinazione precisa del salto. Z3
controlla [un passo per parametri arbitrari](../tale/registri.py).
Con una pila allineata e disponibile fino al massimo riscontrato, l’eventuale
deposito di 16 byte conserva il primo valore durante il secondo calcolo,
lascia intatte le parole della cornice e viene liberato prima della ripresa.
Le prove sulle chiamate ausiliarie e sul bilancio di ogni espressione
sostengono queste ipotesi. La [prova della misura](verifica.md) stabilisce
che i passi sono finiti. Per induzione il picco di pila resta quello di un
passo, anche con più rami ricorsivi.

Le [prove native](../prove/test_coda_nativa.py) misurano il picco statico
di una funzione privata con scambio e chiamate annidate. Le
[prove di alterazione](../prove/test_riscontro_coda.py) sostituiscono il salto
con `BL` oppure lo deviano di una parola. Il riscontro deve bloccare la firma.

### Dove si conserva il calcolo ancora da completare

Per [somma](../esempi/somma.tale) il compilatore
[prova la trasformazione](verifica.md) e aggiunge al corpo un parametro per
l’accumulatore. Il registro `x21` parte da zero per la somma e la sottrazione,
da uno per il prodotto. L’inizializzazione precede la destinazione di `B`.
Rientrare una parola prima perderebbe tutto il lavoro dei passi precedenti.
La pila del calcolo di `somma` raggiunge 32 byte.

Con due parametri il valore supplementare occupa `x22`. Una funzione privata
lo salva all’ingresso insieme a `xzr` e lo ripristina al ritorno. La cornice
passa da 32 a 48 byte. Al passo, il codice salva i primi due argomenti in due
celle allineate da 16 byte, calcola l’accumulatore in `x0`, lo trasferisce
in `x2` e recupera i parametri in `x1` e `x0`. Solo allora aggiorna `x19`, `x21`
e `x22`. Il [riscontro](../tale/riscontro.py) confronta il calcolo trasformato
con il sorgente e con le istruzioni. Il [modello della pila](../tale/registri.py)
controlla la separazione fra i depositi temporanei e il valore da ripristinare.
Le [prove della funzione privata](../prove/test_accumulazione_nativa.py)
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
Il [modello dei registri](../tale/registri.py) considera una parola arbitraria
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
Le [prove di alterazione](../prove/test_sintassi.py) sostituiscono anche
una scelta con un salto. Il [controllo semantico](../tale/macchina.py) delle coppie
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

Il [riscontro](../tale/riscontro.py) controlla anche il numero di argomenti,
il caricamento dei puntatori e l’assegnazione ai registri dei parametri.
Presuppone che la conversione di ciascuna sequenza di cifre in `x10` sia corretta.
Le [prove sui due ingressi](../prove/test_sintassi.py) alterano i registri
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

Per [consegna](../esempi/consegna.tale) il processo legge due parole e ne
stampa quattro. Le visite condividono un blocco per i parametri e uno per
l’esito. Ogni ripresa salva i campi del figlio nella [cornice del padre](memoria.md)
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
Le [prove sul riscontro dei composti](../prove/test_riscontro_composti.py)
alterano singole istruzioni prima della firma, fra cui il deposito di una
parola e il passo del contatore.

### Dove si conservano i risultati dei figli

Per [cardinalità](../esempi/cardinalità.tale) il
[generatore](../tale/albero_nativo.py) legge i figli prima del padre. Con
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

Il [riscontro](../tale/riscontro_alberi.py) impone le guardie prima degli
accessi. Z3 verifica [il passo sulla memoria](../tale/memoria_alberi.py)
assumendo che il sistema fornisca l’area richiesta, allineata e separata
dagli ingressi e dalla pila. Le [prove native](../prove/test_alberi_nativi.py)
eseguono entrambe le forme estreme con 10 001 nodi. Tutti i risultati
di un lotto restano in attesa fino alla convalida dell’ultima riga.

## Come si riusa una decisione del lettore

All’apertura di [strumenti](../tale/comando.py) il compilatore costruisce
cinque tabelle in parallelo con il lettore. Ogni nucleo supera dimostrazione,
riscontro ARM64, firma e controllo della firma prima di ricevere il lotto.
Il [canale](../tale/canale.py) antepone quattro byte per il numero di righe.

| Nucleo | Righe | Byte inviati oltre il conteggio | Byte restituiti |
|---|---:|---:|---:|
| [atomi](../compilatore/atomi.tale) | 54 × 7 × 3 | 27 216 | 18 144 |
| [impliciti](../compilatore/impliciti.tale) | 7 | 280 | 448 |
| [ruoli](../compilatore/ruoli.tale) | 256 | 16 384 | 4 096 |
| [delimitatori](../compilatore/delimitatori.tale) | 96 | 4 608 | 1 536 |
| [fasi](../compilatore/fasi.tale) | 490 | 15 680 | 7 840 |

Il primo lotto enumera il prodotto cartesiano dei codici, dei ruoli e dei
seguiti. La riga `(p * 7 + r) * 3 + s` corrisponde a una sola terna
`(p, r, s)`. Per la seconda tabella il lettore passa sempre gli indici locali
da 1 al numero di figli, seguiti da zeri fino a quattro. Ciascuna delle sette
forme ha una sola arità. Le altre disposizioni restano ammesse dal protocollo
generale del nucleo secondo il suo contratto.

[Ruoli](../tale/ruoli.py) enumera otto indicatori binari in ordine di firma.
Per [delimitatori](../tale/delimitatori.py) basta conservare l’uguaglianza
fra la parola letta e quella richiesta. Il lettore codifica la prima con 1
se presente e 0 a fine sorgente. La seconda vale 1 se coincide e 2 se
differisce. Il passo incondizionato ignora il confronto. Le tre operazioni
e gli indicatori di fine e di riga completano la chiave. La prova del
[dominio completo](../prove/test_delimitatori.py) usa anche codici fino a 63.

Il lettore conosce il conteggio e controlla la lunghezza esatta della risposta
prima di consultarla. Ogni accesso richiede la chiave completa. Il
[lettore](../tale/lettura.py) confronta tutti i campi della riga richiesta
con il primo avvio. Il contratto determina un solo risultato
per quella chiave, perciò l’esecuzione in lotto equivale a una richiesta
isolata. Per induzione sul numero di riduzioni, gli stessi figli producono
gli stessi genitori. Il riferimento −1 si risolve nel primo nodo della
riduzione corrente. Righe, colonne e figli provengono sempre dal nuovo testo.
La [prova su più letture](../prove/test_equivalenza_espressioni.py) conta un
solo scambio per nucleo durante la sessione e respinge un lotto troncato.

## Come si trasmette un lotto

Con il solo sorgente, `./talec esempi/sequenza.tale` interpreta un lotto di testo
letto dall’ingresso ordinario. La forma esplicita è `--lotto -`. Con `--lotto FILE`
il comando legge soltanto il file indicato. Per includere entrambi, specifica
`--lotto - --lotto FILE` nell’ordine desiderato.

Il [lettore](../tale/lotto.py) accetta fino a 1 048 576 righe
di testo, al massimo 256 byte ciascuna compreso l’eventuale fine riga.
Usa una colonna per parametro, nell’ordine della firma. Ogni campo contiene
cifre decimali con un eventuale meno iniziale, entro i limiti dell’intero
con segno a 64 bit. Gli spazi ripetuti e le tabulazioni separano i campi.
Un ingresso vuoto produce zero risultati. Una riga vuota è un errore.
TALE stampa i risultati soltanto dopo aver controllato l’intero lotto. Vedi [come confronta le unità](prestazioni.md#un-lotto-quattro-percorsi-di-calcolo).

Con `--compila --lotto -` o `--compila --lotto FILE` il comando genera un
eseguibile arm64 temporaneo, lo firma localmente con `codesign` e
controlla la firma con `--verify --strict`. Solo dopo che la CPU ha verificato
il dominio di tutte le righe il comando invia i dati alle altre unità.

Per generare l’eseguibile usa `--compila` (nome del sorgente senza `.tale`)
oppure `-o PROGRAMMA` (destinazione esplicita). Il tipo decide il protocollo. Una funzione scalare
accetta i numeri decimali descritti sopra. Una [funzione su sequenze](../esempi/sequenza.tale)
produce un programma CPU che riceve **richieste binarie** successive.
Per inviarne due nello stesso processo, dalla radice su macOS arm64, esegui

```sh
python3 -B - <<'PYTHON'
from pathlib import Path
from struct import pack, unpack
from subprocess import run
from tempfile import TemporaryDirectory
from tale.canale import Canale

with TemporaryDirectory() as cartella:
    binario = Path(cartella) / "sequenza"
    run(["./talec", "esempi/sequenza.tale", "-o", binario], check=True)
    with Canale(binario) as canale:
        print(unpack("<qq", canale.esegui(pack("<qqqq", 0, 4, 500, -500))))
        print(unpack("<q", canale.esegui(pack("<qq", 2, 1))))
PYTHON
```

Dopo la conferma di compilazione si leggono `(0, 1503)` e `(6,)`.
[Canale](../tale/canale.py) aggiunge il conteggio e raccoglie la risposta.
Chi implementa il protocollo direttamente usa sempre l’ordine dal byte
meno significativo al più significativo. Al limite di 1 048 576 coppie
circolano 16 MiB di ingressi e 8 MiB di risultati per invio, oltre al conteggio.

| Fase | Dati sul canale |
| --- | --- |
| Richiesta | Un conteggio senza segno di 32 bit seguito da altrettante coppie di interi con segno a 64 bit. Con un solo parametro il secondo campo deve valere zero. |
| Risposta | Un intero con segno a 64 bit per coppia, nell’ordine degli ingressi, senza intestazione. |
| Fine | La chiusura dell’ingresso fra due richieste termina normalmente il processo nativo. Una richiesta di zero coppie lo lascia in attesa. |

Il [programma nativo](../tale/lotto_nativo.py) usa una pagina di 16 KiB sulla
pila per leggere fino a 1024 coppie. Riusa la parte già consumata per i
risultati. Se un dato viola il contratto o il flusso è troncato il processo
termina con codice 65. Scarta l’intera richiesta anche se hai già ricevuto
blocchi precedenti. Il riscontro copre anche il ciclo binario, compresi
i rami per trasferimenti parziali e i ritorni dal calcolo. Le [prove native](../prove/test_lotto_nativo.py)
controllano protocolli troncati e trasferimenti frammentati.

Gli strumenti Swift ricevono una volta all’avvio le impostazioni precedute
dalla loro lunghezza in byte su 32 bit. Seguono le richieste con le stesse
coppie. Il canale sorveglia insieme ingresso, risultati e diagnosi. Un errore
di trasporto o una scadenza di 30 secondi durante uno scambio chiude il
processo. Le [prove del canale](../prove/test_canale.py) simulano scritture
concorrenti, risposte incomplete e diagnosi continue.

Per il [lotto composto](../tale/registri.py) il riscontro separa il calcolo
delle basi dalla selezione di una colonna. Z3 dimostra su parole da 64 bit
che `x20 = x25` e che `x20` e `x26` sono allineati e inferiori a 16 384.
Per ogni coppia di scostamenti di 14 bit estesi con zeri a 64, dimostra
che l’accesso a una colonna ammessa resta nella sua riga. La sostituzione
delle basi reali è quindi lecita. Restano nel modello il passo fra righe,
la separazione dei due intervalli, la capienza del blocco e la diminuzione
del numero di righe residue. La [prova del limite](../prove/test_lotto.py)
esclude di abbassare l’estremo fino a perdere l’ultima parola utilizzabile.

## Come si controlla un nastro?

Con `./talec compilatore/utf8.tale --nastro --piano` si ottengono gli obblighi
sulle istruzioni. Con `-o` al posto di `--piano` e un percorso di uscita si
genera il canale. Il lettore usa questo [profilo binario](../tale/nastro.py)
per applicare una funzione TALE a celle di quattro interi con segno da 64 bit.
Il primo campo della richiesta è il numero di celle `n` su 32 bit senza segno.
Seguono `32 × n` byte. Ogni numero comincia dal byte meno significativo.
Con zero il processo attende una nuova richiesta. Con 1 ≤ `n` ≤ 131 072
restituisce tutte le celle aggiornate nello stesso ordine, senza prefisso.

Lo stato iniziale comprende da 1 a 122 parole azzerate. Il primo passo legge
la cella zero. Ogni chiamata riceve stato, cella e lunghezza. Restituisce
lo stato successivo, gli indici `leggi` e `scrivi` e la nuova cella.
Un indice `scrivi` negativo lascia intatto il nastro. Dopo l’eventuale
scrittura, un `leggi` negativo termina la richiesta. L’ultimo passo può
quindi ancora scrivere. Prima di ogni accesso il ciclo pretende un indice
minore di `n`. Una richiesta troncata, una lunghezza eccessiva, un indice
fuori limite o il tentativo di superare 2²⁸ passi causano l’uscita 65.

La pila riserva 16 KiB più 4 MiB. Fra le chiamate `x23` conserva la lunghezza,
`x24` punta alla prima cella a `SP + 4096`, `x25` ai parametri a `SP` e
`x26` ai risultati a `SP + 2048`. I due blocchi contengono al massimo 127
e 128 parole. `x27` scala di uno prima di ogni lettura, compresa la prima.
`x20` passa dall’indirizzo della cella `x24 + 32 × indice` a `x25` prima
di `BL`. Nei trasferimenti parziali `x20` avanza dei byte trasferiti e
`x22` conta quelli residui.

Il [riscontro indipendente](../tale/riscontro_nastro.py) rilegge istruzioni,
campi, salti e destinazione della chiamata. Assumendo pila disponibile e
ripristinata al ritorno, Z3 controlla su parole di 64 bit la separazione
dei blocchi, gli indirizzi delle celle, i trasferimenti parziali e il
decremento del contatore. Le [prove di alterazione](../prove/test_riscontro_nastro.py)
controllano anche lo scarto di un salto che eluda la guardia.
Il limite di passi protegge il processo. La terminazione del calcolo richiede
una [misura per ogni fase](verifica.md#come-si-collega-la-vista-unicode-al-testo-nfc).

## Obiettivo di preservazione semantica

Per il programma scalare con ingresso decimale, dati un sorgente accettato
e un ingresso finito secondo il protocollo, assumendo caricamento riuscito,
risorse sufficienti e operazioni di ingresso e uscita riuscite, il processo
deve terminare con gli stessi effetti osservabili della specifica.

1. Per ogni ingresso ammesso, scrivere in decimale il valore della funzione
   seguito da un solo fine riga e terminare con codice `0`.
2. Per una riga malformata, un valore fuori dai limiti o una precondizione
   falsa, emettere la diagnosi sul canale degli errori, lasciare vuota
   l’uscita ordinaria e terminare con codice `65`.
3. Conservare per ogni espressione i parametri e il livello della pila.
   Provare che i confronti seguano l’ordine con segno e che ogni ramo
   valutato rispetti i limiti, compresi i risultati intermedi.

Per dimostrarlo occorre collegare la semantica dell’albero ai byte caricati.
Il controllo strutturale fissa il bersaglio di ogni ramo riconosciuto e
il registro di ogni ritorno. La garanzia dinamica dipende anche dalla
conservazione delle celle salvate, dalla disponibilità della pila e dal
comportamento del sistema operativo. Resta da dimostrare la corrispondenza
fra i byte letti o stampati e i valori TALE, anche in caso di interruzioni,
errori di sistema e scritture parziali.

## Quale codice esegue il lotto nativo?

L’immagine Mach-O riscontrata esegue per prima il contratto scalare su ogni
riga. Per i lotti con almeno due righe, il comando può avviare anche un
[processo NEON](../tale/neon.py) compilato da Clang. Questo processo usa la
convenzione C in uno spazio di indirizzi separato. I registri vettoriali
che modifica appartengono a quel processo. L’uscita passa per il confronto
integrale del [gestore dei lotti](../tale/lotto.py) prima della stampa.
Il [piano scalare](prestazioni.md) descrive il corpo emesso da TALE.
La convalida del percorso NEON copre i lemmi aritmetici e gli ingressi
osservati. Il riscontro delle parole ARM64 di TALE riguarda il riferimento
scalare e lascia il codice prodotto da Clang nella base di fiducia.

## Dove si estende la fiducia

Il [sistema assiomatico](teoria.md) distingue gli obblighi di interpretazione
e compilazione. Il [profilo elettronico](teoria.md#assiomi-elettronici)
descrive le ipotesi di un circuito sincrono astratto. Il collegamento
alla semantica ARM64 richiede una prova di raffinamento separata.

Oggi ci si affida al lettore, alla traduzione logica, a Z3, al riscontro e
agli strumenti che li eseguono. La corrispondenza tra le istruzioni modellate
e il processore, il caricatore, il nucleo e la firma resta un’ipotesi.
Un futuro controllore autonomo dovrà poter ricontrollare i certificati
delle prove e il file emesso senza eseguire il compilatore che li ha prodotti.

La [ricostruzione per generazioni](autocompilazione.md) distingue stabilità
dei byte, autocompilazione e correttezza. Anche dopo aver [riscritto Z3](risolutore.md)
bisognerà controllare l’enunciato che una prova giustifica, gli assiomi e
le ipotesi relative al sistema operativo.
