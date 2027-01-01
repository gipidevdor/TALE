<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dal sorgente al processo su Apple Silicon

La domanda decisiva è se l’eseguibile calcoli proprio la funzione di cui
abbiamo [verificato il contratto](obblighi.md). Qui distinguiamo i controlli
ripetibili oggi dai traguardi che richiedono ancora una dimostrazione.

Puoi seguire la [scelta fra due valori](espressioni.md) fino alle istruzioni
di `massimo` e controllare il [piano di macchina](obblighi.md).
Per il passaggio dei parametri e la pila vai alle [chiamate ARM64](chiamate-arm64.md).
Per i formati di ingresso e di uscita segui i [canali del processo](canali.md).

## Chi compila il primo programma?

Quando esegui il compilatore, il sistema legge
la prima riga di [talec](../../talec) e cerca `python3` nel percorso dei comandi.
Python esegue il [comando](../../tale/comando.py), che verifica la funzione con Z3.
Con il solo sorgente, l’interprete valuta l’albero tipato. Con `--compila`
o `-o`, il generatore prepara le istruzioni da consegnare al processore.
Nella [funzione massimo](../../esempi/massimo.tale) il confronto fra i due dati
seleziona il valore da restituire. Le tre garanzie sono già state controllate
quando il programma parte. Il programma prodotto non avvia il risolutore.

Su macOS arm64, quando richiedi la compilazione con `--compila` o `-o`, il comando
legge insieme [avvio](../../compilatore/avvio.tale), [scorri](../../compilatore/scorri.tale),
[carattere](../../compilatore/carattere.tale), [separa](../../compilatore/separa.tale) e [seleziona](../../compilatore/seleziona.tale). Verifica il nucleo, lo compila
in una cartella temporanea, lo firma e avvia un processo per la durata della
compilazione. Con `--continuo` lo mantiene attivo fra una modifica e la successiva.
Il lettore gli invia il sorgente per ottenere gli intervalli dei nomi,
i codici di parole e segni e le costanti. Per raggruppare le espressioni
usa la [tabella delle precedenze](costruzione.md#come-si-raggruppano-le-espressioni)
calcolata da un nucleo separato.
Il generatore chiede ad `avvio` la codifica della scelta con segno `>` per due
alternative già nei registri. La richiesta di scelta passa dalla funzione pubblica.
Per le cifre, il riscontro legge anche la guardia e il passo della scansione
e controlla direttamente le chiamate private. La [prova di avvio](../../prove/test_avvio.py)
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

[Il comando](../../tale/comando.py) legge il testo UTF-8. Il verificatore,
[l’interprete](../../tale/interprete.py) e [il generatore nativo](../../tale/nativo.py)
ricevono lo stesso albero tipato.
La compilazione richiede Python e il risolutore Z3. Il generatore codifica
direttamente le istruzioni AArch64 e i comandi di caricamento Mach-O.
Per questa emissione non invoca assemblatore, collegatore o compilatore esterno.

### Come si traduce un’espressione scalare

[Il compilatore](../../tale/intermedio.py) visita i figli da sinistra a destra e
numera ogni occorrenza dopo i figli. Il numero del passo identifica il registro
virtuale che riceve il risultato. In [quadrato](../../esempi/quadrato.tale) i passi
1 e 2 leggono entrambi `lato`. Il passo 3 moltiplica i valori 1 e 2. Poiché
entrambi sono già disponibili in `x19`, l’emettitore usa direttamente quel
registro per i due fattori e controlla la metà alta del prodotto in `x2`.

Nella compilazione nativa [operazioni.tale](../../compilatore/operazioni.tale)
riceve un lotto per espressione. Ogni riga contiene il codice del nodo, la
destinazione, tre campi per gli operandi e due indicatori per la disponibilità
dei parametri e il confronto diretto della guardia. Il nucleo restituisce
l’operazione, la destinazione e i tre campi. Per le chiamate il terzo campo
indica l’arità. Gli argomenti dopo il secondo restano nella tabella locale
insieme ai nomi e alle costanti. Python controlla ogni campo prima di emettere
il corpo. Le stesse regole producono i passi al primo avvio e con `--piano`.

Il postordine numera anche i rami esclusi. Solo il percorso scelto valuta i
relativi passi di `se`, `e` e `o`. In [massimo](../../esempi/massimo.tale) la
guardia confronta due parametri e i due risultati sono già disponibili.
Bastano `CMP` e `CSEL`. Il [riscontro](../../tale/riscontro.py) riparte dall’albero
tipato e [respinge anche passi validi per un altro programma](../../prove/test_riscontro_intermedio.py).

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
- **Controlli locali.** Il [lettore indipendente](../../tale/riscontro.py)
  ricava l’ingresso da `LC_MAIN` e la lunghezza da `__TEXT,__text`.
  [Il comando](../../tale/comando.py) firma una copia temporanea con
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
serve al controllo d’integrità. Le [prove sul formato](../../prove/test_immagine.py) spostano l’ingresso di
quattro byte e deviano i salti nelle stringhe. Le [prove di pubblicazione](../../prove/test_firma.py)
sostituiscono il programma con un altro firmato e controllano che il comando
conservi la destinazione precedente.

```sh
python3 -B -m unittest -v prove.test_immagine prove.test_firma
```

## Quale ingresso deve raggiungere un salto?

Il [riscontro del flusso](../../tale/riscontro.py) legge la sezione completa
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
[cascata](../../prove/test_salti_estesi.py).

Il lettore risale dai byte alla condizione del sorgente e a entrambe le
uscite. Rifiuta qualunque ingresso nella seconda parola della coppia.
La coppia preserva i registri, i flag NZCV, la memoria e il puntatore di pila.
Il percorso più lungo esegue un’istruzione in più e raggiunge lo stesso
blocco. Ogni arco conserva quindi la misura di terminazione e le regioni
di memoria provate per il blocco originale. Le [prove sui salti](../../prove/test_riscontro_salti_estesi.py)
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

Nella [scansione con parole](../../compilatore/avvio.tale) il ritorno pubblico
è già avvenuto quando `x28` riceve lo stato iniziale 255. Per ciascun byte
accettato in `x21`, `ADR` carica in `x2` la base della tabella, `ADD` aggiunge
lo stato spostato di otto bit e `LDRB` carica il nuovo stato in `w28`.
L'indice copre 0…65 535. Il caricamento azzera i bit alti. Le chiamate
private preservano `x28`. Dopo il controllo di stato 3, `x2` compone i due
campi e `x22` avanza di quattro. Il riscontro separa la tabella in coda
al codice e respinge i salti verso i dati. [Z3](../../tale/registri.py)
verifica l'indirizzo e la corrispondenza delle due codifiche a 32 bit.

Lo [stato 4](../../tale/lotto_nativo.py) lascia in `x0` il codice del segno.
`x1` contiene lo stato. `MOVZ` inizializza `x2` a 65 535, poi `BFI` copia
i 16 bit bassi di `w0` nella metà alta di `w2`. Per lo stato 1 `MOVK` inserisce
invece 1. `STR` scrive la cella, avanza `x22` di quattro e il salto raggiunge
il deposito degli estremi in `x20` e `x26`. Solo lo stato zero scrive il valore
su otto byte. La [prova sui registri](../../tale/registri.py) confronta i campi
con i marcatori matematici. Il [riscontro](../../prove/test_riscontro_scansione.py)
rifiuta la perdita del secondo campo e il salto che aggiunge un valore.

### Dove restano le coordinate fra due unità?

Nella [vista con coordinate](../../tale/lotto_nativo.py) la pila aggiunge 64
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
solo la colonna. La coda usa `STP w19, w21, [x22], 8`. Il [riscontro](../../prove/test_riscontro_scansione.py)
rifiuta anche un postindice zero, che perderebbe gli otto byte finali.
I registri del documento e dell’automa mantengono gli stessi ruoli. Non
servono `x18`, una nuova chiamata privata o registri vettoriali.

Il ciclo riserva 16 KiB per il lotto e 64 KiB per il sorgente di avvio.
Con una vista aggiunge 32 byte di controllo, 16 byte allineati per il
conteggio e una risposta da 1 MiB nel profilo ordinario per il caso estremo di 65 536 costanti isolate. Nel
nucleo il salto per lo stato 3 scavalca il marcatore e il deposito del
valore decimale. Un rifiuto iniziale salta tutte le scritture e avanza
di un byte. Il [riscontro](../../prove/test_riscontro_scansione.py) riconosce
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

Le [prove sul flusso](../../prove/test_flusso.py) modificano le parole già
risolte prima della composizione del file. Il caso che salta oltre la guardia
del ciclo conserva la destinazione entro la sezione e perde il controllo
sul byte successivo. Per ripeterlo esegui dalla radice:

```sh
python3 -B -m unittest -v prove.test_flusso prove.test_riscontro_chiamate
```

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

## Dove si estende la fiducia

Il [sistema assiomatico](teoria.md) distingue gli obblighi di interpretazione
e compilazione. Il [profilo elettronico](elettronica.md#assiomi-elettronici)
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
