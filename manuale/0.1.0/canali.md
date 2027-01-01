<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il processo e i canali binari

Per preparare le righe da terminale parti da [esecuzione, ingressi e lotti](esecuzione.md).
Qui segui i byte dopo la conversione in interi. Nel lotto il programma
elabora più righe in una richiesta. Sul nastro una transizione può anche
riscrivere una cella e indicare quale visitare al passo successivo.
Confronta l’ordine delle operazioni con quello della [scansione](scansione.md).

## Come si trasmette un lotto

Con il solo sorgente, `./talec esempi/sequenza.tale` interpreta un lotto di testo
letto dall’ingresso ordinario. La forma esplicita è `--lotto -`. Con `--lotto FILE`
il comando legge soltanto il file indicato. Per includere entrambi, specifica
`--lotto - --lotto FILE` nell’ordine desiderato.

Il [lettore](../../tale/lotto.py) accetta fino a 1 048 576 righe
di testo, al massimo 256 byte ciascuna compreso l’eventuale fine riga.
Usa una colonna per parametro, nell’ordine della firma. Ogni campo contiene
cifre decimali con un eventuale meno iniziale, entro i limiti dell’intero
con segno a 64 bit. Gli spazi ripetuti e le tabulazioni separano i campi.
Un ingresso vuoto produce zero risultati. Una riga vuota è un errore.
TALE stampa i risultati soltanto dopo aver controllato l’intero lotto. Vedi [come confronta le unità](unita.md#un-lotto-quattro-percorsi-di-calcolo).

Con `--compila --lotto -` o `--compila --lotto FILE` il comando genera un
eseguibile arm64 temporaneo, lo firma localmente con `codesign` e
controlla la firma con `--verify --strict`. Solo dopo che la CPU ha verificato
il dominio di tutte le righe il comando invia i dati alle altre unità.

Per generare l’eseguibile usa `--compila` (nome del sorgente senza `.tale`)
oppure `-o PROGRAMMA` (destinazione esplicita). Il tipo decide il protocollo. Una funzione scalare
accetta i numeri decimali descritti sopra. Una [funzione su sequenze](../../esempi/sequenza.tale)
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
[Canale](../../tale/canale.py) aggiunge il conteggio e raccoglie la risposta.
Chi implementa il protocollo direttamente usa sempre l’ordine dal byte
meno significativo al più significativo. Al limite di 1 048 576 coppie
circolano 16 MiB di ingressi e 8 MiB di risultati per invio, oltre al conteggio.

| Fase | Dati sul canale |
| --- | --- |
| Richiesta | Un conteggio senza segno di 32 bit seguito da altrettante coppie di interi con segno a 64 bit. Con un solo parametro il secondo campo deve valere zero. |
| Risposta | Un intero con segno a 64 bit per coppia, nell’ordine degli ingressi, senza intestazione. |
| Fine | La chiusura dell’ingresso fra due richieste termina normalmente il processo nativo. Una richiesta di zero coppie lo lascia in attesa. |

Il [programma nativo](../../tale/lotto_nativo.py) usa una pagina di 16 KiB sulla
pila per leggere fino a 1024 coppie. Riusa la parte già consumata per i
risultati. Se un dato viola il contratto o il flusso è troncato il processo
termina con codice 65. Scarta l’intera richiesta anche se hai già ricevuto
blocchi precedenti. Il riscontro copre anche il ciclo binario, compresi
i rami per trasferimenti parziali e i ritorni dal calcolo. Le [prove native](../../prove/test_lotto_nativo.py)
controllano protocolli troncati e trasferimenti frammentati.

Gli strumenti Swift ricevono una volta all’avvio le impostazioni precedute
dalla loro lunghezza in byte su 32 bit. Seguono le richieste con le stesse
coppie. Il canale sorveglia insieme ingresso, risultati e diagnosi. Un errore
di trasporto o una scadenza di 30 secondi durante uno scambio chiude il
processo. Le [prove del canale](../../prove/test_canale.py) simulano scritture
concorrenti, risposte incomplete e diagnosi continue.

Per il [lotto composto](../../tale/registri.py) il riscontro separa il calcolo
delle basi dalla selezione di una colonna. Z3 dimostra su parole da 64 bit
che `x20 = x25` e che `x20` e `x26` sono allineati e inferiori a 16 384.
Per ogni coppia di scostamenti di 14 bit estesi con zeri a 64, dimostra
che l’accesso a una colonna ammessa resta nella sua riga. La sostituzione
delle basi reali è quindi lecita. Restano nel modello il passo fra righe,
la separazione dei due intervalli, la capienza del blocco e la diminuzione
del numero di righe residue. La [prova del limite](../../prove/test_lotto.py)
esclude di abbassare l’estremo fino a perdere l’ultima parola utilizzabile.

## Come si controlla un nastro?

Con `./talec compilatore/utf8.tale --nastro --piano` si ottengono gli obblighi
sulle istruzioni. Con `-o` al posto di `--piano` e un percorso di uscita si
genera il canale. Il lettore usa questo [profilo binario](../../tale/nastro.py)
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

Il [riscontro indipendente](../../tale/riscontro_nastro.py) rilegge istruzioni,
campi, salti e destinazione della chiamata. Assumendo pila disponibile e
ripristinata al ritorno, Z3 controlla su parole di 64 bit la separazione
dei blocchi, gli indirizzi delle celle, i trasferimenti parziali e il
decremento del contatore. Le [prove di alterazione](../../prove/test_riscontro_nastro.py)
controllano anche lo scarto di un salto che eluda la guardia.
Il limite di passi protegge il processo. La terminazione del calcolo richiede
una [misura per ogni fase](obblighi.md#come-si-collega-la-vista-unicode-al-testo-nfc).

## Quale codice esegue il lotto nativo?

L’immagine Mach-O riscontrata esegue per prima il contratto scalare su ogni
riga. Per i lotti con almeno due righe, il comando può avviare anche un
[processo NEON](../../tale/neon.py) compilato da Clang. Questo processo usa la
convenzione C in uno spazio di indirizzi separato. I registri vettoriali
che modifica appartengono a quel processo. L’uscita passa per il confronto
integrale del [gestore dei lotti](../../tale/lotto.py) prima della stampa.
Il [piano scalare](prestazioni.md) descrive il corpo emesso da TALE.
La convalida del percorso NEON copre i lemmi aritmetici e gli ingressi
osservati. Il riscontro delle parole ARM64 di TALE riguarda il riferimento
scalare e lascia il codice prodotto da Clang nella base di fiducia.

Per i criteri di confronto fra CPU, GPU e Neural Engine vedi
le [unità di calcolo](unita.md). Per le ipotesi sul caricamento e sul
sistema operativo torna al [processo nativo](catena.md).
