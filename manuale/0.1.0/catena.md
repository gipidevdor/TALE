<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dal sorgente al processo su Apple Silicon

Il compilatore ha [verificato il contratto](obblighi.md) di una funzione.
Come controlli che l’eseguibile calcoli proprio quella funzione? Parti da
`massimo` e segui la [scelta fra due valori](espressioni.md) fino alle
istruzioni del [piano di macchina](obblighi.md). Per le istruzioni già
emesse puoi ripetere il riscontro sui byte. Per collegare l’intera
esecuzione al contratto restano da dimostrare le proprietà descritte
alla fine del capitolo.

Per il passaggio dei parametri e l’uso della pila segui le
[chiamate ARM64](chiamate-arm64.md). Per l’ingresso e l’uscita dei dati
consulta i [canali del processo](canali.md).

## Chi compila il primo programma?

Il sistema legge la prima riga di [talec](../../talec) e cerca `python3`
nel percorso dei comandi. Python esegue il [comando](../../tale/comando.py),
che verifica la funzione con Z3. Con il solo sorgente, l’interprete valuta
l’albero tipato. Con `--compila` o `-o`, il generatore prepara le istruzioni
per il processore. Per esempio, quando esegui la [funzione massimo](../../esempi/massimo.tale),
il programma confronta i due dati e restituisce il maggiore. Le tre garanzie
sono già state controllate durante la compilazione. L’eseguibile funziona
senza avviare il risolutore.

Su macOS arm64 il comando [costruisce e firma il nucleo di avvio](autocompilazione.md#come-parte-la-compilazione-sul-mac)
in una cartella temporanea. [Avvio](../../compilatore/avvio.tale) riunisce
[scorri](../../compilatore/scorri.tale), [carattere](../../compilatore/carattere.tale),
[separa](../../compilatore/separa.tale) e [seleziona](../../compilatore/seleziona.tale).
Il lettore e il generatore si rivolgono allo stesso processo per tutta la
compilazione. Con `--continuo` il processo resta attivo fra due modifiche.

- Il lettore invia il sorgente e riceve gli intervalli dei nomi, i codici
  di parole e segni e le costanti. Per raggruppare le espressioni usa la
  [tabella delle precedenze](costruzione.md#come-si-raggruppano-le-espressioni)
  che calcola un nucleo separato. Per le cifre, il riscontro legge anche la
  guardia e il passo della scansione e controlla direttamente le chiamate private.
- Se le due alternative sono già nei registri, il generatore chiede ad
  `avvio` di codificare la scelta che segue il confronto con segno `>`.
  La richiesta passa per la funzione pubblica.

La [prova di avvio](../../prove/test_avvio.py) registra le richieste di lettura e di scelta
e confronta le immagini prima della firma.

```sh
cartella=$(mktemp -d)
./talec esempi/massimo.tale -o "$cartella/massimo" &&
    file "$cartella/massimo" &&
    "$cartella/massimo" -7 -2
```

Il comando `file` riconosce un eseguibile Mach-O arm64. Il processo stampa
`-2`. Per trasferire nel tempo il lavoro di Python a TALE segui il percorso
di [autocompilazione](autocompilazione.md).

## Che cosa produce oggi talec

[Il comando](../../tale/comando.py) legge il testo UTF-8. Il verificatore,
[l’interprete](../../tale/interprete.py) e [il generatore nativo](../../tale/nativo.py)
ricevono lo stesso albero tipato.
Il generatore codifica direttamente le istruzioni AArch64 e i comandi
di caricamento Mach-O, senza ricorrere a un assemblatore, a un collegatore
o a un compilatore esterno.

### Come si traduce un’espressione scalare

[Il compilatore](../../tale/intermedio.py) visita i figli da sinistra a destra
e assegna un numero al padre dopo aver numerato tutti i figli. Ogni passo
ha un registro virtuale che porta il suo stesso numero.

In [quadrato](../../esempi/quadrato.tale) le due occorrenze di `lato` ricevono
i numeri 1 e 2. Il passo 3 moltiplica i valori associati ai passi 1 e 2.
Per seguire il calcolo sulla macchina, cerca dove si trova il parametro.
Entrambe le letture trovano `lato` in `x19`, quindi per il prodotto basta
usare `x19` come primo e secondo fattore. Il generatore controlla la metà
alta del prodotto in `x2`.

Nella compilazione nativa [operazioni.tale](../../compilatore/operazioni.tale)
riceve un lotto per espressione. Ogni riga contiene il codice del nodo, la
destinazione, tre campi per gli operandi e due indicatori per la disponibilità
dei parametri e il confronto diretto della guardia. Il nucleo restituisce
l’operazione, la destinazione e i tre campi. Per le chiamate il terzo campo
indica l’arità. Gli argomenti dopo il secondo restano nella tabella locale
insieme ai nomi e alle costanti. Python controlla ogni campo prima di emettere
il corpo. Le stesse regole producono i passi al primo avvio e con `--piano`.

Numera anche i nodi dei rami che la macchina potrebbe saltare. Nei costrutti
`se`, `e` e `o` il percorso effettivamente scelto stabilisce quali passi
eseguire. In [massimo](../../esempi/massimo.tale) la guardia confronta due
parametri già pronti. La macchina esegue `CMP` per confrontarli e `CSEL`
per scegliere il risultato.

Il [riscontro](../../tale/riscontro.py) riparte dall’albero tipato. Ogni passo
deve corrispondere proprio al nodo da tradurre. Così il controllo
[respinge anche passi validi per un altro programma](../../prove/test_riscontro_intermedio.py).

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

Prima della firma il testo riletto deve coincidere con i byte emessi.
Sul percorso decimale il lettore associa ciascuno dei quattro gestori
al proprio messaggio. Controlla l’indirizzo ricavato da `ADR`, la lunghezza
in `x2` e la sequenza che scrive il messaggio e termina il processo.

Il lettore verifica poi che i salti diretti `B`, `BL` e `B.cond` restino nella
sezione e che nessuno finisca dentro una stringa. Lo stesso controllo sui
salti vale per i programmi persistenti, che omettono le quattro diagnosi.
Per le espressioni il riscontro verifica anche registri e destinazioni attese.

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

Un salto può finire dentro la sezione di codice e raggiungere comunque
il punto sbagliato. Considera due rifiuti. Quando manca un argomento o
quando la precondizione è falsa, il processo termina con codice 65. Il
messaggio deve però distinguere i due casi.

Il [riscontro del flusso](../../tale/riscontro.py) legge tutta la sezione a partire
dall’ingresso. Per ogni ramo ricava dai byte la condizione e la destinazione.
Poi confronta l’indirizzo con l’inizio del blocco riconosciuto nell’immagine.
Per decidere se il ramo di rifiuto arriva al secondo dei quattro gestori,
il lettore li identifica in ordine. Scambiare le etichette nel generatore
lascia quindi visibile l’errore.

| Percorso | Collegamento che il lettore esige |
| --- | --- |
| Argomenti e ingresso ordinario | La fine del numero raggiunge il controllo delle cifre. Ogni altro dato riparte dalla preparazione del lettore. |
| Stampa | La divisione riprende dalla cifra successiva finché il quoziente è diverso da zero. Nel modo ripetuto il programma restituisce alla pila i 32 byte di lavoro e gli eventuali blocchi dei dati prima di ripartire. |
| Lotto binario | Una lettura incompleta riprende il trasferimento. La chiamata di ogni coppia raggiunge il salvataggio del ritorno. |
| Nastro | Ogni ritorno al passo attraversa il controllo del contatore. La scrittura precede la scelta della prossima lettura. |
| Avvio | Il passo incrementa l’indice e torna alla guardia prima di leggere un altro byte. La scelta fra due registri passa direttamente alla risposta. |

### Come raggiungo una ripresa oltre un MiB?

Un salto condizionato ARM64 raggiunge da −262 144 a 262 143 istruzioni
rispetto alla propria posizione. Nella ricorsione con chiamate sospese
la ripresa può trovarsi oltre questo intervallo. In tal caso TALE sostituisce
il salto con due istruzioni.

1. Un salto sulla condizione opposta avanza di otto byte. Quando la condizione
   originale è falsa, scavalca l’istruzione successiva e riprende il calcolo.
2. Quando la condizione originale è vera, la macchina esegue il salto diretto
   `B`. Lo spostamento parte dall’indirizzo di questa seconda istruzione e
   ammette da −33 554 432 a 33 554 431 parole di quattro byte.

Se neppure il salto diretto raggiunge la destinazione, il generatore si ferma.

Ogni parola inserita può allontanare altre destinazioni. Il generatore
ricalcola le distanze finché l’insieme dei salti da estendere resta uguale.
Nessuna distanza diminuisce in valore assoluto. Ogni giro che cambia il
piano aggiunge almeno un salto all’insieme finito dei rami condizionati.
Questo dimostra che il calcolo delle posizioni termina anche in
[cascata](../../prove/test_salti_estesi.py).

Il lettore ricostruisce dai byte la condizione del sorgente e le due uscite.
Respinge ogni altro salto che entri direttamente nella seconda parola della
coppia. Il percorso più lungo esegue un’istruzione in più e arriva allo stesso
blocco. Entrambi i percorsi conservano i registri, gli indicatori NZCV, la
memoria e il puntatore di pila. Continuano quindi a valere la misura di
terminazione e i limiti di memoria dimostrati per il blocco originale.

Le [prove sui salti](../../prove/test_riscontro_salti_estesi.py) esaminano
14 condizioni per ciascuna delle 16 combinazioni di indicatori. La CPU
sceglie quale visita eseguire. Il salto diretto esteso raggiunge il bersaglio
senza riservare un registro per l’indirizzo.

### Da dove viene l’indirizzo di ritorno?

Nel lotto, nel nastro e nell’avvio, il primo salto scavalca il calcolo e
raggiunge il punto in cui il ciclo riserva lo spazio sulla pila. La chiamata
pubblica `BL` lascia in `x30` l’indirizzo dell’istruzione che la segue.
Il destinatario lo copia in `x28`. Se il corpo chiama una funzione privata,
il nuovo `BL` può quindi scrivere in `x30` senza perdere l’indirizzo di ritorno
al ciclo.

Il lettore richiede `RET x28` alla fine del corpo pubblico e `RET x30` dopo il
ripristino della cornice privata. Per esempio, un `BR x28` raggiungerebbe lo
stesso indirizzo con un’istruzione diversa e il lettore lo respinge.

Nella [scansione con parole](../../compilatore/avvio.tale) il registro `x28`
cambia compito dopo il ritorno pubblico. Riceve lo stato iniziale 255.
Per ogni byte accettato in `x21`, `ADR` carica in `x2` la base della tabella,
`ADD` vi somma lo stato spostato di otto bit e `LDRB` legge il nuovo stato
in `w28`. I bit alti si azzerano e l’indice resta fra 0 e 65 535.
Le chiamate private conservano `x28`.

Dopo il controllo dello stato 3, `x2` riunisce i due campi e `x22` avanza di
quattro byte. Il riscontro separa la tabella in fondo al codice e respinge
i salti verso i dati. [Z3](../../tale/registri.py) verifica l’indirizzo e la
corrispondenza delle due codifiche a 32 bit.

Lo [stato 4](../../tale/lotto_nativo.py) lascia in `x0` il codice del segno.
`x1` contiene lo stato. `MOVZ` inizializza `x2` a 65 535, poi `BFI` copia
i 16 bit bassi di `w0` nella metà alta di `w2`. Per lo stato 1 `MOVK` inserisce
invece 1. `STR` scrive la cella, avanza `x22` di quattro e il salto raggiunge
il deposito degli estremi in `x20` e `x26`. Solo lo stato zero scrive il valore
su otto byte. La [prova sui registri](../../tale/registri.py) confronta i campi
con i marcatori matematici. Il [riscontro](../../prove/test_riscontro_scansione.py)
rifiuta la perdita del secondo campo e il salto che aggiunge un valore.

### Dove restano le coordinate fra due unità?

Nella [vista con coordinate](../../tale/lotto_nativo.py) la pila aggiunge
64 pagine da 4 KiB al blocco della risposta. Il registro `x25` punta alla
vista, `x23` conserva la lunghezza e `x26` la posizione finale esclusa.

Come si contano i byte di un commento, che non produce una voce in uscita?
Il ciclo conserva in `x3` il valore di `x22` prima di scrivere la voce. Può
così contare anche il tratto consumato quando il puntatore di scrittura
`x22` resta fermo, per esempio dopo uno spazio o un commento.

Dopo il calcolo dello stato, `LDP` recupera da `sp+8` la riga in `x19` e
la colonna in `x21`. Il registro `x20` percorre il tratto consumato e `LDRB`
carica la classe in `w24`. Le due espressioni TALE restituiscono a turno il
nuovo contatore in `x0`. La pila resta allineata e `STP` salva la coppia per
l’unità successiva. Il ciclo rilegge il byte rifiutato solo al passo seguente.
Il piano indica a parte la pila delle chiamate.

`x2` e `x3` riuniscono i due campi ridotti di uno. La scrittura di `w2`
avanza `x22` di quattro. Per lo stato decimale 0 o 1 in `x1`, con un segno in
`x27` e almeno due byte consumati, l'aggiunta di 65 536 in `w2` aggiorna
solo la colonna. La coda usa `STP w19, w21, [x22], 8`. Il [riscontro](../../prove/test_riscontro_scansione.py)
rifiuta anche un postindice zero, che perderebbe gli otto byte finali.
I registri del documento e dell’automa mantengono gli stessi ruoli. Non
servono `x18`, una nuova chiamata privata o registri vettoriali.

Per il lotto il ciclo riserva 16 KiB, per il sorgente di avvio 64 KiB.
Quando riceve una vista, aggiunge 32 byte di controllo e 16 byte allineati
per il conteggio. Nel profilo ordinario riserva 1 MiB per la risposta.
La capienza copre il caso limite di 65 536 costanti isolate.

Lo stato 3 salta il marcatore e il deposito del valore decimale. Un rifiuto
iniziale salta tutte le scritture e fa avanzare il lettore di un byte.
Il [riscontro](../../prove/test_riscontro_scansione.py) riconosce le istruzioni
che sottraggono uno dalla fine, uniscono i due campi, aggiornano il cursore
e inviano il conteggio dei byte prodotti. Cambiare l’ampiezza di una scrittura
o perdere i 16 byte di riserva impedisce la firma.

La riserva rimane disponibile per la richiesta successiva. Nel comando
`--piano`, la voce `Pila massima` comprende la funzione pubblica e le sue
chiamate private. Il piano adotta il profilo decimale anche per la funzione
di una sequenza. Per calcolare lo spazio necessario all’intero processo
aggiungi lo spazio del percorso esterno. Per l’avvio conta anche le cornici
delle chiamate private che partono dal ciclo.

Z3 verifica la convenzione privata per `x30`. Per `x28` il controllo è
strutturale. Il lettore esige la copia all’ingresso, verifica che il corpo
non sovrascriva `x28` e richiede il ritorno attraverso lo stesso registro.

Le [prove sul flusso](../../prove/test_flusso.py) modificano le parole già
risolte prima della composizione del file. Il caso che salta oltre la guardia
del ciclo conserva la destinazione entro la sezione e perde il controllo
sul byte successivo. Per ripeterlo esegui dalla radice:

```sh
python3 -B -m unittest -v prove.test_flusso prove.test_riscontro_chiamate
```

## Obiettivo di preservazione semantica

Prendi un programma scalare accettato e un ingresso decimale finito
conforme al protocollo. Supponi che il caricamento riesca, che le risorse
bastino e che le operazioni di ingresso e uscita vadano a buon fine.
In queste condizioni il processo deve terminare con gli stessi effetti
osservabili che la specifica attribuisce al sorgente.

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
il registro di ogni ritorno. Durante l’esecuzione occorre anche garantire
che le celle salvate restino intatte, che la pila basti e che il sistema
operativo rispetti il protocollo.

Resta da provare che i byte letti o stampati corrispondano ai valori TALE.
La prova dovrà coprire anche le interruzioni, gli errori di sistema e le
scritture parziali.

### Dalla firma alla prima istruzione

**Obbligo R1.** Per collegare il [modello di macchina](correttezza.md#dal-calcolo-alla-macchina)
al processo, indica nel profilo quali ingressi fornisce il caricatore,
quali regioni risultano leggibili, scrivibili o eseguibili e dove comincia
la pila disponibile. Per un’immagine rilocata con scostamento $d$,
associa alla posizione di codice $p$ l’indirizzo $p+d$. Dimostra per
ciascun indirizzo raggiungibile che il calcolo resta rappresentabile,
che l’istruzione si trova nella regione eseguibile e che i dati conservano
il loro contenuto iniziale. Il caricatore, la firma e le risorse sono
[ipotesi del profilo](elettronica.md) finché manca la prova corrispondente.

**Lemma locale.** Se il salto e la sua meta subiscono lo stesso spostamento,
la distanza relativa si conserva. Per origine $p$ e meta $q$ vale infatti
$(q+d)-(p+d)=q-p$. Un ramo da 100 a 112 avanza di tre istruzioni da quattro
byte. Spostando entrambi gli estremi di 16 si ottiene ancora tre. Spostando
soltanto la destinazione di quattro byte si ottiene quattro. Il controllo
dell’appartenenza alla sezione potrebbe accettare entrambe le distanze.
La [verifica del bersaglio](#quale-ingresso-deve-raggiungere-un-salto)
deve distinguere la ripresa corretta dalla destinazione adiacente.

## Collaudo del profilo scalare su Apple Silicon

**Regola R1.** Per dichiarare la conformità di un compilatore al profilo
scalare, fissa l’edizione del sorgente, la base numerica, la destinazione
e il [protocollo del processo](esecuzione.md). Per una richiesta testuale
completa registra i byte su ciascuno dei due canali di uscita e il codice
di terminazione. Confronta ciascun percorso con la regola del suo canale.
Per confrontare fra loro strumenti diversi, riconduci poi le diagnosi
alla causa comune e conserva l’ordine dei valori prodotti.

**Collaudo osservato.** Su Darwin 27.3.0 arm64, revisione `75578de`,
abbiamo compilato [massimo](../../esempi/massimo.tale) e inviato una riga
per processo. Per ripetere il confronto usa la [cartella temporanea](#chi-compila-il-primo-programma)
con l’immagine appena firmata. Sostituisci `2 x` con ciascuna riga della
tabella ed esegui le due prove separatamente.

```sh
printf '%s\n' '2 x' | ./talec esempi/massimo.tale
echo $?
printf '%s\n' '2 x' | "$cartella/massimo"
echo $?
```

| Riga | Uscita ordinaria di entrambi | Codici di talec e del processo | Che cosa si controlla |
| --- | --- | --- | --- |
| `-7 -2` | `-2` e fine riga | 0 e 0 | Confronto di due negativi |
| `-7 2` | `2` e fine riga | 0 e 0 | Confronto con segno |
| `2 -7` | `2` e fine riga | 0 e 0 | Selezione del primo parametro |
| `2 2` | `2` e fine riga | 0 e 0 | Parità |
| `-9223372036854775808 9223372036854775807` | `9223372036854775807` e fine riga | 0 e 0 | Estremi e conversione decimale |
| `2 x` | Vuota | 1 e 65 | Rifiuto del secondo dato |

Nell’ultima riga `talec` localizza la seconda parola nel lotto. Il processo
nativo richiede due interi. Entrambi scrivono la diagnosi sul canale degli
errori. Per le righe valide quel canale resta vuoto. Un confronto senza
segno fallirebbe su `-7 2`, anche se superasse la prima e la quarta riga.
Per provare direttamente il controllo prima della firma, la
[prova sul confronto invertito](../../prove/test_riscontro.py) altera
l’istruzione e richiede il rifiuto dell’immagine.

**Obiettivo di prestazione.** Prima di confrontare due generatori conserva
gli stessi obblighi, ripeti il collaudo e controlla i
[registri vivi](chiamate-arm64.md). Poi applica il [protocollo delle misure](prestazioni.md#obiettivi-e-metodo-di-confronto)
sullo stesso Mac. Registra modello del chip, sistema, opzioni, carico e
tempi individuali. A processo pronto una modifica reale deve produrre
l’immagine verificata, firmata e installata in meno di 100 ms al 95º percentile
per raggiungere il traguardo incrementale. Il tempo dei programmi nativi
richiede una [misura distinta](prestazioni.md#come-misurare-i-programmi-nativi).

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
