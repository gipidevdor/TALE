<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il processo e i canali binari

Per preparare le righe da terminale parti da [esecuzione, ingressi e lotti](esecuzione.md).
Qui segui i byte dopo la conversione in interi. Per scegliere il protocollo
chiediti quale dato deve ricevere il processo.

- Con un lotto invii più righe e ricevi i risultati nello stesso ordine.
- Con un nastro invii una serie di celle. Ogni passo può riscrivere una cella
  e stabilire quale visitare subito dopo.

Confronta l’ordine delle operazioni con quello della [scansione](scansione.md).

## Come si trasmette un lotto

Con il solo sorgente, `./talec esempi/sequenza.tale` interpreta un lotto di testo
letto dall’ingresso ordinario. La forma esplicita è `--lotto -`. Con `--lotto FILE`
il comando legge soltanto il file indicato. Per includere entrambi, specifica
`--lotto - --lotto FILE` nell’ordine desiderato.

Per la firma di `sequenza` il [lettore](../../tale/lotto.py) accetta fino a
1 048 576 righe complessive di testo, al massimo 256 byte ciascuna
compreso l’eventuale fine riga. Con più di undici parole in ingresso cambia
la soglia per riga. Per le firme larghe conta anche il
[limite di 16 MiB per direzione](esecuzione.md#calcolare-la-dimensione-ammessa).
Per comporre una riga di `sequenza`, scrivi una colonna per parametro
nell’ordine della firma. Per i tipi composti segui la
[traduzione della firma in colonne](esecuzione.md#tradurre-la-firma-in-colonne).
Il comando [controlla l’intero invio](esecuzione.md#rifiutare-l-intero-invio)
prima di pubblicare i risultati. Per seguire gli stessi dati durante il calcolo
consulta il [confronto fra unità](unita.md#un-lotto-quattro-percorsi-di-calcolo).

Con `--compila --lotto -` o `--compila --lotto FILE` il comando genera un
eseguibile arm64 temporaneo, lo firma localmente con `codesign` e
controlla la firma con `--verify --strict`. Solo dopo che la CPU ha verificato
il dominio di tutte le righe il comando invia i dati alle altre unità.

Con `--compila` il file eseguibile prende il nome del sorgente senza
l’estensione `.tale`. Per scegliere la destinazione usa `-o PROGRAMMA`.

Guarda ora la firma. Una funzione scalare legge gli
[argomenti decimali](esecuzione.md#produrre-ed-eseguire-un-binario-decimale).
Se invii una singola riga sull’ingresso ordinario usa un solo spazio fra
le parole. Per esempio, con `5  2` il binario di `massimo` si ferma sul secondo
spazio. Il lettore testuale di `--lotto` accetta la stessa riga.

Per una [funzione su sequenze](../../esempi/sequenza.tale), TALE genera un
programma per CPU capace di ricevere più **richieste binarie** di seguito.
Per inviarne due allo stesso processo, esegui questi comandi dalla radice
del progetto su macOS arm64.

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

Dopo la conferma di compilazione leggi `(0, 1503)` e `(6,)`. La virgola finale
indica che per la seconda richiesta è arrivato un solo risultato.
[Canale](../../tale/canale.py) aggiunge il conteggio a ogni richiesta e raccoglie
la risposta.

Se scrivi il canale a mano, invia ciascun intero iniziando dal byte meno
significativo. Conta due interi di 8 byte in ingresso e un intero di 8 byte
in uscita per ogni coppia. Al limite di 1 048 576 coppie trasferisci 16 MiB
all’andata e 8 MiB al ritorno, oltre al conteggio iniziale.

| Fase | Dati sul canale |
| --- | --- |
| Richiesta | Un conteggio senza segno di 32 bit seguito da altrettante coppie di interi con segno a 64 bit. Con un solo parametro il secondo campo deve valere zero. |
| Risposta | Un intero con segno a 64 bit per coppia, nell’ordine degli ingressi, senza intestazione. |
| Fine | La chiusura dell’ingresso fra due richieste termina normalmente il processo nativo. Una richiesta di zero coppie lo lascia in attesa. |

Il conteggio indica le righe. Per zero righe bastano quattro byte nulli.
Per una riga di due zeri invia il conteggio 1 e sedici byte nulli. Nel primo
caso la risposta è vuota, nel secondo `sequenza` restituisce 3 su otto byte.
Il [limite del canale](../../tale/canale.py) di 1 048 576 righe vale anche
quando passi direttamente le coppie a `Canale.esegui`.

Il [programma nativo](../../tale/lotto_nativo.py) riserva sulla pila un blocco
di 16 KiB, sufficiente per 1024 coppie. Man mano che consuma gli ingressi,
ne riusa lo spazio per depositare i risultati.

Una violazione del contratto o un’interruzione a metà richiesta fa terminare
il processo con codice 65. Immagina di aver inviato 1025 coppie e di ricevere
la risposta alle prime 1024 prima che il processo rifiuti l’ultima. Devi scartare
anche i risultati già ricevuti.

Il riscontro controlla il ciclo binario, compresi i rami che completano un
trasferimento parziale e quelli che riprendono il ciclo al ritorno dal calcolo.
Le [prove native](../../prove/test_lotto_nativo.py) controllano sia le richieste
troncate sia i trasferimenti frammentati.

Gli strumenti Swift ricevono una volta all’avvio le impostazioni precedute
dalla loro lunghezza in byte su 32 bit. Seguono le richieste con le stesse
coppie. Il canale sorveglia insieme ingresso, risultati e diagnosi. Un errore
di trasporto o una scadenza di 30 secondi durante uno scambio chiude il
processo. Le [prove del canale](../../prove/test_canale.py) simulano scritture
concorrenti, risposte incomplete e diagnosi continue.

Nel [lotto composto](../../tale/registri.py) il riscontro distingue due domande.
Dove inizia la riga? Dove finisce la colonna scelta?

Su parole da 64 bit Z3 dimostra l’uguaglianza `x20 = x25` e verifica che
`x20` e `x26` siano allineati e minori di 16 384. Per il secondo controllo
considera una coppia qualsiasi di spostamenti di 14 bit, estesi a 64 bit
aggiungendo zeri a sinistra. Dimostra che ogni colonna ammessa resta nella
propria riga. Si possono quindi sostituire i valori di base reali nella
proprietà così ottenuta.

Il modello comprende anche il passo fra le righe, la separazione dei due
intervalli, la capienza del blocco e la diminuzione delle righe da elaborare.
La [prova del limite](../../prove/test_lotto.py) respinge un limite ridotto
che escluderebbe l’ultima parola utilizzabile.

### In quale momento un risultato diventa utilizzabile?

**Regola per chi implementa il canale.** Fissati $n$ righe e $k$ parole
di uscita per riga, attendi $8nk$ byte di risposta sul canale binario.
Per `sequenza` vale $k=1$. Dopo aver ricevuto $b$ byte, con
$0\le b\le8nk$, mantieni il prefisso ordinato e attendi ancora $8nk-b$
byte. Ogni trasferimento riuscito di $j$ byte soddisfa
$1\le j\le8nk-b$. La quantità residua diminuisce di $j$, quindi bastano al
più $8nk$ trasferimenti riusciti. Per dedurne un tempo finito occorre anche
il [progresso del canale](correttezza.md#quali-esecuzioni-copre-la-prova-quando-interviene-il-sistema-operativo).

Per evitare un’attesa reciproca, il mittente deve leggere le risposte
mentre trasmette le righe. Supponi di aver ricevuto il primo blocco di
risultati per una richiesta lunga. Conservalo in memoria e continua
a svuotare il canale mentre invii il resto. Se entrambi i processi
attendessero di completare le proprie scritture prima di iniziare le letture,
due canali pieni potrebbero arrestare lo scambio.

Prendi $n=2$ e $k=1$. Ricevendo 3 e poi 5 byte si ricostruisce la prima
parola. Il chiamante attende ancora la seconda. Se seguono otto byte validi
può consegnare entrambe le parole. Se invece sopraggiunge la chiusura del
canale, scarta l’intera risposta. Le righe di una richiesta precedente
completata restano valide. Il comando testuale che unisce più richieste
deve inoltre rispettare il vincolo più ampio sull’[intero invio](esecuzione.md#rifiutare-l-intero-invio).

## Come si controlla un nastro?

Con `./talec compilatore/utf8.tale --nastro --piano` si ottengono gli obblighi
sulle istruzioni. Con `-o` al posto di `--piano` e un percorso di uscita si
genera il canale. Il lettore usa questo [profilo binario](../../tale/nastro.py)
per applicare una funzione TALE a celle di quattro interi con segno da 64 bit.
Il primo campo della richiesta è il numero di celle `n` su 32 bit senza segno.
Seguono `32 × n` byte. Ogni numero comincia dal byte meno significativo.
Con zero il processo attende una nuova richiesta. Con 1 ≤ `n` ≤ 131 072
restituisce tutte le celle aggiornate nello stesso ordine, senza prefisso.

All’inizio il processo azzera da 1 a 122 parole di stato e legge la cella zero.
A ogni chiamata passa lo stato, la cella letta e la lunghezza. La funzione
risponde con il nuovo stato, due indici chiamati `leggi` e `scrivi` e il nuovo
contenuto da depositare.

1. Se `scrivi` è negativo, lascia intatto il nastro. In caso contrario
   scrive la cella indicata.
2. Poi esamina `leggi`. Se è negativo termina la richiesta. Altrimenti
   riparte dalla cella indicata.

Per esempio, con `scrivi = 0` e `leggi = -1` il processo aggiorna la cella
iniziale e restituisce il nastro. Invertendo i controlli si perderebbe
proprio l’ultima scrittura.

Prima di ogni accesso il ciclo controlla che l’indice sia minore di `n`.
Il processo termina con codice 65 se la richiesta è troncata, la lunghezza
è eccessiva, un indice supera il limite o il ciclo tenta di superare 2²⁸ passi.

Il ciclo riserva sulla pila 16 KiB più 4 MiB. Fra le chiamate `x23` conserva
la lunghezza e `x24` punta alla prima cella all’indirizzo `SP + 4096`. I blocchi
dei parametri e dei risultati cominciano rispettivamente in `SP` e
`SP + 2048`. Il primo può contenere 127 parole e ha come base `x25`.
Il secondo può contenerne 128 e ha come base `x26`.

Il contatore `x27` diminuisce di uno prima di ogni lettura, compresa la prima.
Durante la lettura `x20` punta alla cella in `x24 + 32 × indice`. Prima di
`BL` riceve il valore di `x25` per passare gli argomenti alla funzione.
In caso di trasferimento parziale `x20` avanza di tanti byte quanti ne sono
passati e `x22` conta i byte che rimangono.

Il [riscontro indipendente](../../tale/riscontro_nastro.py) rilegge istruzioni,
campi, salti e destinazione della chiamata. Assumendo pila disponibile e
ripristinata al ritorno, Z3 controlla su parole di 64 bit la separazione
dei blocchi, gli indirizzi delle celle, i trasferimenti parziali e il
decremento del contatore. Le [prove di alterazione](../../prove/test_riscontro_nastro.py)
controllano anche lo scarto di un salto che eluda la guardia.
Il limite di passi protegge il processo. Per dimostrare che il calcolo
raggiunge da sé il proprio esito occorre anche
una [misura per ogni fase](obblighi.md#come-si-collega-la-vista-unicode-al-testo-nfc).

## Quale codice esegue il lotto nativo?

Il primo calcolo spetta all’immagine Mach-O riscontrata, che applica il
contratto scalare a ogni riga. Per una funzione scalare priva di ricorsione
e lotti di almeno due righe il comando può avviare anche un
[processo NEON](../../tale/neon.py) compilato da Clang. Il processo segue la
convenzione C e ha uno spazio di indirizzi separato. I registri vettoriali
che modifica appartengono a quel processo.

Il [gestore dei lotti](../../tale/lotto.py) confronta tutti i risultati prima
della stampa. Per leggere la prova occorre distinguere i due percorsi.
Il [piano scalare](prestazioni.md) descrive il corpo emesso da TALE.
Il riscontro sulle parole ARM64 copre questo riferimento scalare.
Per il percorso NEON la verifica riguarda i lemmi aritmetici e gli ingressi
osservati. La correttezza del codice prodotto da Clang resta fra le ipotesi
da cui dipende il risultato.

Per i criteri di confronto fra CPU, GPU e Neural Engine vedi
le [unità di calcolo](unita.md). Per le ipotesi sul caricamento e sul
sistema operativo torna al [processo nativo](catena.md).
