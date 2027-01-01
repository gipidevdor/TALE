<!-- SPDX-License-Identifier: Apache-2.0 -->

# Quanto passa fra una modifica e il programma?

Per chi scrive una funzione la misura decisiva è il tempo tra il salvataggio
e il momento in cui può eseguire il programma aggiornato. In TALE quel tempo
comprende le dimostrazioni necessarie, il controllo dei byte e la firma locale.
Una diagnosi veloce è utile anche quando la dimostrazione completa richiede più tempo.

Per ripetere una misura, scegli prima il tratto da cronometrare. La
[compilazione continua](comando.md) conserva i processi fra due modifiche.
Un avvio da una cartella vuota comprende anche il lavoro per ricostruirli.
Per il dettaglio delle fasi puoi seguire la [scansione dei byte](misure-scansione.md)
e la [costruzione dell’albero](misure-lettore.md). Per misurare l’esecuzione
di un lotto consulta la [scelta delle unità](unita.md).

## Obiettivi e metodo di confronto

Sono requisiti di progetto. Ogni confronto deve conservare il significato,
l’architettura, gli ingressi, la versione degli strumenti e le proprietà richieste.

| Situazione | Soglia da raggiungere | Come stabilirlo |
| --- | --- | --- |
| Modifica locale con processo già pronto | Meno di **100 ms** al 95º percentile fino al nuovo eseguibile verificato e firmato | Modificare davvero il calcolo di una funzione, con dipendenze disponibili. Cronometrare anche la sostituzione del file. |
| Compilazione completa di sviluppo | **Dieci volte più rapida di Rust** in modalità di sviluppo sui carichi concordati | Media geometrica dei rapporti fra tempi Rust e TALE su programmi equivalenti, senza prodotti precedenti e con generazione di codice e firma comparabili. Pubblicare i singoli rapporti. |
| Esecuzione nativa ottimizzata | Competere con il codice prodotto da LLVM al livello `-O3` su arm64 | Obiettivo iniziale per l’insieme dei carichi: durata media geometrica al massimo 1,10 volte quella del riferimento. Pubblicare anche i casi peggiori e lo spazio occupato. |
| Controllo di una grande libreria di prove | Riesaminare solo le dichiarazioni interessate con lavoro parallelo ripetibile | Per una modifica privata con interfaccia invariata, zero nuove verifiche dei soli chiamanti opachi. Confrontare anche il controllo completo da zero. |

Il confronto con Rust misura l’esperienza di sviluppo. Va dichiarato
esattamente quali proprietà dimostra ciascuna catena. Il confronto con LLVM
riguarda le prestazioni degli eseguibili. I due confronti richiedono programmi
di dimensioni e struttura paragonabili. Sono traguardi ancora da misurare.

## Quando si scende sotto 100 ms dalla modifica alla firma?

Su Apple M4, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0, apri un processo
con `./talec fonte.tale --continuo`. Il primo avvio prepara e firma anche
i nuclei di lettura. La prima risposta arriva dopo 390 ms per la guardia e
429 ms per la tavola. Dopo ogni salvataggio un Invio chiede una nuova firma.
Il processo conserva i canali dei nuclei e le [risposte alle formule identiche](obblighi.md#quando-due-controlli-possono-condividere-una-risposta).
La sessione finisce quando chiudi l’ingresso ordinario.

Prima della modifica, riaprendo il processo per ogni commento, il p95 era
318,1 ms sulla guardia e 349,8 ms sulla tavola. Con i soli canali aperti,
per la tavola una lettura richiedeva circa 6 ms, le prove del sorgente
42–53 ms, la produzione con riscontro 28–29 ms e la pubblicazione circa
18 ms. Il profilo continuo riutilizza le risposte sugli obblighi rimasti
uguali. La CPU confronta le formule esatte e distribuisce le nuove domande
su un massimo di quattro processi Z3. Ogni eseguibile passa dal riscontro
dei salti, dalla verifica della memoria e dalla firma locale.

| Modifica | Guardia, mediana / p95 | Cornice da 4112 byte, mediana / p95 |
| --- | ---: | ---: |
| Commento | 30,8 / 31,5 ms | 44,6 / 46,1 ms |
| Calcolo equivalente | 37,1 / 38,1 ms | 60,9 / 61,6 ms |
| Risultato diverso | 37,6 / 37,9 ms | 60,8 / 63,3 ms |

Per ripetere la misura usa [INTERI](../../prove/test_induzione_guardie.py) con
argomento 10 e [larga(128)](../../prove/test_ricorsione_composta.py) con
profondità 1 e campi da 0 a 127. Per ciascun programma esegui le tre serie
in tabella nello stesso processo. In ogni serie varia i da 0 a 22 aggiungendo
un commento con il numero di revisione. Nella seconda serie aggiungi
`+ i - i` al calcolo di `conta(n - 2) + 2` o al valore di `c127`.
Nella terza, per la guardia, aggiungi i al contratto sul risultato di
`conta` e al valore ricevuto da `prepara(n)`, confronta il figlio con i
e sottrai i da `conta(k - 1)` nel corpo della privata. Il risultato atteso
è 10 + i. Per la tavola scrivi direttamente 127 + i nell’ultimo campo.
Sostituisci sempre i con la cifra o le cifre corrispondenti.

Cronometra da prima della scrittura fino alla lettura della conferma di
pubblicazione. Fuori dal tempo controlla ogni eseguibile con
`codesign --verify --strict` e confronta tutte le parole prodotte.
Scarta i primi tre tempi di ciascuna serie e prendi il diciannovesimo
dei venti ordinati per il p95. Una seconda serie con altre prove sul Mac
ha dato un p95 di 54,4 e 80,1 ms per la modifica del risultato.

### Che cosa cambia con le cornici più grandi?

Il [gruppo di 16 funzioni](../../prove/test_salti_estesi.py) supera il bersaglio.
Cambiare la prima sottrazione di 52 in una sottrazione di 53 seguita
da una somma di 1 ha richiesto 2420 ms in una singola ricompilazione.
Su due revisioni profilate la lettura a canali pronti impiega 160 ms,
la prova del sorgente 612 ms e la generazione con riscontro 1607 ms.
Per queste dimensioni la ricostruzione dell’intera immagine domina il costo.

Su questo ingresso due domande superano il milione di caratteri e una terza
ne contiene 96 222. Tutte superavano il precedente limite di 65 536 caratteri
per domanda. La [tabella incrementale](obblighi.md#quando-due-controlli-possono-condividere-una-risposta)
ora limita lo spazio complessivo. Il generatore e il lettore indipendente
aggiungono le posizioni dei risultati di ciascun figlio una volta sola.
Nel gruppo di prova i figli di un padre restituiscono 54 × 128 = 6 912 parole.
Ricostruire il prefisso a ogni ripresa richiedeva 128 × (1 + … + 54) = 190 080
nomi per padre anche nel solo calcolo delle posizioni dopo i ritorni.
Adesso bastano 6 912 aggiunte per ciascuna delle due letture.

Abbiamo alternato due copie isolate con gli stessi nuclei. Per ciascuna coppia
abbiamo invertito l’ordine delle versioni e modificato il commento di revisione.
Sul gruppo di 16 funzioni abbiamo alternato anche `- 52` e `- 53 + 1` nella
prima funzione. Su [quadrato](../../esempi/quadrato.tale) abbiamo aggiunto e tolto
`+ 0` nel corpo. Per la guardia è cambiato soltanto il commento. Ogni sessione
ha scartato tre coppie, poi ha misurato venti coppie da prima della scrittura
alla conferma di pubblicazione. Il p95 è il diciannovesimo tempo ordinato.

| Programma | Mediana prima → dopo (ms) | p95 prima → dopo (ms) |
|---|---:|---:|
| 16 funzioni | 3 163,69 → 1 162,67 | 3 942,77 → 1 495,22 |
| Quadrato, prima serie | 29,39 → 27,74 | 31,83 → 59,50 |
| Quadrato, seconda serie | 31,45 → 28,56 | 50,58 → 54,26 |
| Quadrato, terza serie | 36,19 → 33,63 | 56,83 → 43,70 |
| Guardia, prima serie | 28,74 → 29,17 | 55,22 → 36,34 |
| Guardia, seconda serie | 29,98 → 30,08 | 49,81 → 38,72 |
| Guardia, terza serie | 31,38 → 31,21 | 69,06 → 65,40 |

Con `codesign --verify --strict` abbiamo controllato ogni firma fuori dal tempo
misurato e confrontato i file byte per byte fra versioni. Il quadrato di 3
ha dato 9, la guardia su 10 ha dato 10 e il gruppo su 1 ha restituito 2 e
127 zeri. Il p95 del gruppo è sceso del 62,1% e resta sopra 100 ms. Sul
quadrato la mediana diminuisce in tutte le serie ma il p95 sale in due
serie su tre. Le richieste di un modello concreto continuano a raggiungere
Z3 a ogni revisione.

### Quanto incide la lettura delle istruzioni ARM64?

Il lettore ora confronta le istruzioni nella stessa vista a parole di 32 bit
usata per i salti. Controlla il confine del corpo prima di ogni confronto.
Se una parola è diversa da quella attesa, indica la posizione della parola
errata prima di avanzare. Il generatore usa gli stessi registri di prima.

Abbiamo ripetuto il confronto a coppie per il quadrato e per le 16 funzioni
con le correzioni alla sessione continua e al lettore. Su venti revisioni
dopo tre di avvio, dal salvataggio alla conferma della firma, il quadrato
passa da 27,36 a 27,16 ms di mediana e da 32,82 a 30,10 ms al p95.
Le 16 funzioni passano da 950,94 a 936,80 ms di mediana e da 1 116,37 a
1 068,61 ms al p95. Ogni coppia ha prodotto file identici con firma valida
e gli stessi risultati. I tempi comprendono l’intera compilazione.

## Quanto costa firmare una guardia ricorsiva o una cornice estesa?

Su Apple Silicon abbiamo cambiato un commento, avviato `./talec fonte.tale -o eseguibile`
e fermato il cronometro al ritorno del comando. Dopo una prima esecuzione
di avvio, per ciascun sorgente abbiamo ordinato venti tempi. Il p95 è il
diciannovesimo. Dopo ogni misura abbiamo verificato la firma ed eseguito
il programma. Altre prove giravano sullo stesso Mac durante la serie.

| Sorgente | Mediana | p95 | Immagine firmata |
| --- | ---: | ---: | ---: |
| [Interi con guardia e delega](../../prove/test_induzione_guardie.py), ingresso 10 | 362,4 ms | 423,4 ms | 33 104 byte |
| [Tre risultati da 128 parole](../../prove/test_ricorsione_composta.py), profondità iniziale 1 | 384,9 ms | 438,6 ms | 33 104 byte |

In queste misure con avvio separato la CPU esegue le visite
in ordine perché ciascuna decisione può leggere gli esiti precedenti.
Per la [cornice estesa](permessi.md) il caricamento del passo in `x26`
avviene una sola volta. I confronti e gli spostamenti conservano una
istruzione ciascuno. Oltre l’indice 4095 ogni accesso richiede anche
una o due istruzioni per costruire lo spostamento in byte.

## Prima misura e confronto dopo la modifica alla firma

Abbiamo alternato due calcoli equivalenti del [quadrato](../../esempi/quadrato.tale).
Ogni esecuzione avvia un nuovo processo con lo stesso percorso sorgente.
La seconda espressione aggiunge zero, quindi cambia realmente il calcolo da
verificare. Sono comprese apertura del processo, lettura, prove e chiusura.
Il tempo parte subito dopo la scrittura del sorgente. Per la produzione nativa
comprende anche emissione, riscontro, firma, controllo della firma e pubblicazione.

Su un Mac Apple M4 arm64, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0, in una
sessione di lavoro locale, abbiamo ottenuto questi valori.

| Operazione | Mediana | 95º percentile | Minimo e massimo |
| --- | ---: | ---: | ---: |
| `--verifica` | 121,3 ms | 128,1 ms | 119,2–132,4 ms |
| Eseguibile firmato | 140,3 ms | 146,8 ms | 137,1–175,5 ms |

Il sorgente di riferimento dichiara `pubblica funzione quadrato(lato: Intero) restituisce Intero`.
Il confronto usa lo stesso contratto con due calcoli equivalenti. L’esperimento
è stato ripetuto dopo l’introduzione delle firme con parametri tipati.

Sono misure storiche su un singolo file e un solo Mac. Per confrontarle con
il compilatore attuale ripeti entrambe le serie. Solo la serie con `--compila`
include il nucleo di avvio.
Ogni invocazione riparte dal sorgente. La differenza fra mediane comprende più operazioni e rumore di sistema.
Per attribuire il costo alla firma occorre cronometrare direttamente la firma.
Per il profilo incrementale usa la [misura a sessione aperta](#quando-si-scende-sotto-100-ms-dalla-modifica-alla-firma).

Dalla radice del progetto si può ripetere l’esperimento. La cartella è
temporanea e il sorgente originale rimane disponibile per il confronto.

```sh
python3 -B - <<'PY'
from pathlib import Path
from statistics import median
from subprocess import check_output, run, DEVNULL
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from hashlib import sha256
import platform

for comando in (["sw_vers", "-productVersion"], ["sysctl", "-n", "machdep.cpu.brand_string"],
                ["python3", "--version"], ["z3", "--version"]):
    print(check_output(comando, text=True).strip())
print(platform.machine())
fonte = Path("esempi/quadrato.tale").read_bytes()
print("Impronta del sorgente", sha256(fonte).hexdigest())
corpo = "    lato * lato"
testo = fonte.decode("utf-8")
assert testo.count(corpo) == 1
with TemporaryDirectory() as cartella:
    file = Path(cartella) / "quadrato.tale"
    for modo in ("verifica", "compilazione"):
        comando = ["./talec", file]
        comando.append("--verifica" if modo == "verifica" else "--compila")
        tempi = []
        for i in range(35):
            variante = corpo + " + 0" if i % 2 else corpo
            file.write_text(testo.replace(corpo, variante), encoding="utf-8")
            prima = perf_counter_ns()
            run(comando, check=True, stdout=DEVNULL)
            tempi.append((perf_counter_ns() - prima) / 1_000_000)
        misure = sorted(tempi[5:])
        print(modo, "in millisecondi, mediana, p95, minimo, massimo")
        print(median(misure), misure[28], misure[0], misure[-1])
PY
```

Per ciascuna serie si scartano cinque avviamenti e si ordinano trenta durate.
Il 95º percentile è la ventinovesima durata. Una prova fallita interrompe
la serie. Un rifiuto rapido si misura a parte. Prima di dichiarare raggiunta
una soglia ripetere in tre sessioni a macchina scarica, specificando alimentazione,
versioni, impronta delle fonti e carico concorrente. Per la soglia dei 100 ms
usare il peggiore dei tre percentili. Registrare anche la durata con strumenti
già avviati e senza risultati riutilizzabili, per distinguere i due benefici.

## Come accorciare il ciclo

Il [verificatore](../../tale/dimostra.py) riusa un processo Z3 per ciascun
nucleo di avvio e per la compilazione nativa di una funzione isolata senza
scansione, catena o ricorsione sospesa. Prima di ogni domanda invia `reset`.
Con più funzioni distribuisce le domande indipendenti fra processi separati.
In [modalità continua](obblighi.md#quando-due-controlli-possono-condividere-una-risposta)
una risposta già controllata può evitare un nuovo avvio di Z3.

Per valutare una sessione con `push` e `pop`, confrontala a parità di sorgente
con i contesti azzerati. Prepara un caso con un lemma vero seguito da uno
falso e due funzioni con parametri omonimi. Se una premessa resta visibile
nella domanda successiva, scartare l’ottimizzazione.

Per estendere il riuso dalle singole risposte alle dipendenze fra funzioni
il progetto prevede questa suddivisione del lavoro.

1. Associare ogni modifica a una versione immutabile del testo. Il lettore
   conserva le posizioni per le diagnosi e produce una forma tipata stabile.
   Un commento aggiorna righe e impronta del sorgente, anche se la formula è identica.
2. Registrare quali definizioni ha letto ogni domanda. Una funzione visibile
   solo tramite il contratto dipende dalla promessa dimostrata. Se la prova
   espande il corpo, dipende anche dal corpo. Ogni risultato riporta le ipotesi
   usate, comprese quelle ereditate.
3. Separare le chiavi. Per la logica servono enunciato, regole, tipi, ipotesi,
   dipendenze, versione e opzioni degli strumenti. Per il codice servono anche
   rappresentazione, architettura, convenzioni di chiamata e ottimizzazioni.
   Il controllo di una firma riguarda proprio il file consegnato.
4. Appena il risultato pubblico di una dichiarazione resta uguale dopo il
   ricalcolo, ferma la propagazione alle dipendenze che vedono solo quel risultato.
   Avvia in parallelo i controlli indipendenti. Mantieni l’ordine dei lemmi che
   si citano e presenta gli errori secondo la posizione nel sorgente.
5. Se arriva un testo più recente, annulla le richieste superate. Controlla la
   versione immediatamente prima di pubblicare il file. Un prodotto di un’altra
   revisione non può soddisfare la richiesta corrente.
6. Conserva localmente solo esiti controllabili e completi. Rifiuta dati
   corrotti, ipotesi cambiate e versioni sconosciute. Una risposta inconclusa
   resta inconclusa. Per un risultato esterno ricontrolla la prova in isolamento.

**Primo esperimento.** Due funzioni, una chiamata e la stessa promessa.
Cambia soltanto un commento, poi il calcolo del chiamato e infine il suo
contratto. Registra quante dichiarazioni si ricontrollano. Ripeti senza
riuso. Gli esiti devono coincidere in tutti e tre i casi. Una correzione che
sposta una riga deve spostare anche la diagnosi. Prima di memorizzare prove
su disco è sufficiente un confronto fra due letture in memoria.

## Come confrontare il costo dei prestiti

Prendi lo stesso calcolo e riscrivilo prima con [uno spazio locale](permessi.md),
poi con [viste fra funzioni](viste.md). Controlla il codice eseguibile e
cronometra anche la dimostrazione necessaria a produrlo. I tre esperimenti
seguenti distinguono il prestito locale, il ritorno di una vista e la
scelta di un byte in base a un ingresso.

## Quanto costa prendere in prestito otto byte?

In [prestito](../../esempi/prestito.tale) i due intervalli sono disgiunti.
La prima vista autorizza la lettura del tono e la seconda riceve il negativo.
Il compilatore verifica [accessi, durate e rilascio](permessi.md) prima di
emettere il calcolo scalare. Il sorgente diretto di confronto ha lo stesso
contratto e restituisce `se tono == 0 { 255 } altrimenti { 255 - tono }`.

Sul Mac Apple Silicon le [prove native](../../prove/test_memoria_locale_nativa.py)
confrontano i byte riscontrati delle immagini firmate sullo stesso percorso.
Le due versioni hanno 744 byte di testo ARM64 su 33 104 byte di immagine.
Il corpo usa 16 istruzioni, due salti condizionati, una selezione, nessuna
chiamata e quattro accessi alla pila. Il picco temporaneo di 16 byte è comune.
Il controllo usa `x0`, `x1`, `x19`, SP e NZCV. Proprietari e viste non richiedono
registri aggiuntivi. La CPU combina un confronto e una sottrazione su un solo
tono. L’esempio elabora un solo byte per ingresso e non propone un calcolo vettoriale autonomo.
La [prova nativa](../../prove/test_memoria_locale_nativa.py) confronta anche
i risultati su tutti i 256 valori con quelli dell’interprete.

Per ciascuna variante apri `./talec prestito.tale --continuo` su una copia
privata. Cambia il massimo nella precondizione da 232 a 254, di uno alla volta.
Cronometra da prima della scrittura alla risposta dopo Invio. Verifica
fuori tempo la firma e il risultato all’estremo appena ammesso. Scarta
le prime tre modifiche e prendi il diciannovesimo dei venti tempi ordinati.

| Variante | Mediana | p95 |
| --- | ---: | ---: |
| Calcolo diretto | 33,6 ms | 66,7 ms |
| Blocco con trasferimento, prestiti e due uscite | 31,3 ms | 50,0 ms |

Durante la misura erano attive altre prove sulla stessa macchina. Le domande sui permessi
rimangono identiche cambiando il limite, quelle sul dominio e sui valori dei
byte vengono ricostruite. Il p95 osservato resta sotto 100 ms per entrambe.
L’uguaglianza del codice eseguibile permette di attribuire la differenza dei
tempi di compilazione alla preparazione, alle prove e alla variabilità del Mac.
Per confrontare il costo di un accesso nativo l’esempio diretto e quello con
viste compiono le stesse operazioni.

## Qual è il costo di restituire una vista?

In [viste](../../esempi/viste.tale) il compilatore specializza tre funzioni
private sullo stesso blocco. La [prova nativa](../../prove/test_viste_native.py)
confronta il testo ARM64 delle due immagini firmate sul medesimo percorso.
Con il solo calcolo `255 - tono` e con i prestiti si ottengono gli stessi byte.
Il corpo ha sei istruzioni, un salto condizionato, due accessi alla pila e
zero chiamate. Il picco è 16 byte. Il piano riporta letture di NZCV, SP,
`x0`, `x1`, `x19` e scritture di NZCV, SP, `x0`, `x1`. Il programma calcola
un solo valore intero per ingresso. La CPU esegue il calcolo scalare e il
compilatore risolve origini e durate prima di generare le istruzioni.

Con `--continuo` ho ripetuto le modifiche della soglia da 232 a 254 con
il metodo descritto sopra. Per ogni modifica ho verificato la firma e
il valore al limite superiore fuori dal tempo misurato. Ogni serie comprende
venti misure dopo tre modifiche di avvio.

| Ordine delle serie | p95 diretto | p95 con viste |
| --- | ---: | ---: |
| Prima il calcolo diretto | 58,0 ms | 32,1 ms |
| Prima il calcolo con viste | 30,4 ms | 31,9 ms |

La prima serie diretta mostra la variabilità del Mac. Le modifiche cambiano
il dominio di ingresso e conservano le formule sulle durate. I tempi
descrivono il riuso delle prove in questo caso specifico.

## Quanto costa scegliere il byte durante l’esecuzione?

In [finestra](../../esempi/finestra.tale) i due valori ammessi di `posizione`
producono una selezione ARM64. Il compilatore usa la CPU scalare. La scelta
fra due interi richiede una sola selezione e i byte locali diventano valori
scalari prima dell’emissione. La [prova nativa](../../prove/test_finestra_nativa.py)
confronta il testo eseguibile con quello di
`se posizione < 2 { tono } altrimenti { 255 - tono }` a parità di firma sorgente
e contratto. I byte coincidono. Il corpo di 16 istruzioni contiene due salti
condizionati, una selezione, zero chiamate e quattro accessi alla pila.
Usa al massimo 16 byte di pila. Legge NZCV, SP, `x0`, `x1`, `x19`, `x21`
e scrive NZCV, SP, `x0`, `x1`. I 512 ingressi del contratto sono verificati
anche con `--compila --lotto -` e `--interpreta --lotto -`.

In una prima misura con altre suite attive ho usato `--continuo`, cambiando
il limite di `tono` da 232 a 254. Ho escluso tre avvii e verificato fuori tempo
firma ed esito per entrambe le posizioni dopo ogni modifica. Sui venti tempi
utili il calcolo diretto ha richiesto 84,5 ms di mediana e 162,5 ms al p95.
Con le viste ho misurato 96,4 ms e 174,6 ms. In queste condizioni entrambi
superano il traguardo dei 100 ms al p95. Per isolare il costo della prova
degli indici occorre ripetere la misura a macchina libera.

## Come misurare i programmi nativi

Comincia con calcoli in serie, lettura di interi e copia di intervalli quando
la lingua li renderà esprimibili. Poi passa a una decodifica, un calcolo
numerico vettoriale e alla costruzione dello stesso compilatore. Verifica
prima l’uguaglianza dei risultati per il carico scelto. Misura tempo di avvio,
elaborazione a regime, occupazione massima e dimensione del codice.

Confronta programmi che leggono gli stessi dati, con identica gestione degli
errori. Fai consumare il risultato a un osservatore esterno. Per attribuire
il tempo al calcolo riduci il peso dell’avvio eseguendo molte operazioni per
processo. Mantieni anche il dato complessivo percepito dall’utente. Una misura
che include una prova omessa, un errore ignorato o un risultato diverso
non è confrontabile.

## Risultati da cui partire

- [Compilazione incrementale di Rust](https://rustc-dev-guide.rust-lang.org/queries/incremental-compilation-in-detail.html). Se un risultato ricalcolato resta uguale, alcune dipendenze possono rimanere valide. È il motivo per distinguere interfaccia e corpo.
- [Architettura di rust-analyzer](https://github.com/rust-lang/rust-analyzer/blob/master/docs/book/src/contributing/architecture.md). Separare la posizione del testo dal significato aiuta a riusare i risultati dopo un cambiamento editoriale.
- [Valutazione incrementale in Bazel](https://bazel.build/reference/skyframe). Registrare anche le letture indirette è necessario per conoscere tutte le dipendenze.
- [Controllo dei costi di verifica in Dafny](https://dafny.org/v4.8.1/VerificationOptimization/VerificationOptimization). Isolare gli obblighi permette di individuare una proprietà costosa e di provare formulazioni equivalenti.
- [Misure del compilatore Rust](https://github.com/rust-lang/rustc-perf) e [raccolta di prove LLVM](https://llvm.org/docs/TestSuiteGuide.html). Riprendiamo la distinzione tra tipo di modifica, costo di compilazione ed esecuzione dei programmi prodotti.
