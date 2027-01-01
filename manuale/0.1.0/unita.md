<!-- SPDX-License-Identifier: Apache-2.0 -->

# Scelta delle unità su Apple Silicon

Per seguire una scelta su un dato singolo leggi il
[piano di macchina](obblighi.md). Per più righe di ingresso confronta
i risultati del [lotto nativo](canali.md) con quelli del [lotto interpretato](esecuzione.md).
La prima esecuzione comprende la preparazione. Il riuso del
processo permette di misurare separatamente il costo degli scambi successivi.

**Requisito fondamentale.** Per ogni calcolo scegli la variante più veloce
fra quelle equivalenti sul Mac di destinazione, entro i vincoli di memoria e
di energia del carico. Conserva una variante scalare di riferimento.
Registra modello, versione di macOS, dimensioni, distribuzione degli ingressi,
costi di preparazione, tempo totale e incertezza della misura. Ogni nuova
ottimizzazione deve superare il confronto sui risultati e sugli errori.
Una pretesa di ottimalità richiede un insieme finito di alternative dichiarate
e una funzione di costo esplicita.

| Calcolo | Decisione da verificare |
| --- | --- |
| Singola scelta fra interi già disponibili | Usa la CPU e preferisci `CMP` con `CSEL` o `CSET`. Conserva il salto se anticipare un ramo può cambiare un errore o un effetto. |
| Sequenze contigue e indipendenti | Confronta il ciclo scalare con i vettori NEON. Dimostra limiti, assenza di sovrapposizioni dannose e correttezza degli ultimi elementi. |
| Blocchi indipendenti | Ripartisci il lavoro fra i nuclei mediante [Dispatch](https://developer.apple.com/documentation/dispatch/dispatchqueue/concurrentperform(iterations:execute:)). Considera creazione dei lavori, sincronizzazione, ordine degli errori e ripetibilità delle riduzioni. |
| Molti elementi con la stessa operazione | Valuta la GPU con [Metal](https://developer.apple.com/documentation/metal/calculating-threadgroup-and-grid-sizes). Misura preparazione, accessi, invio, sincronizzazione e recupero dei dati. Verifica ampiezza degli interi e valori di confine. |
| Operazioni su tensori compatibili con Core ML | Valuta il Neural Engine con [le unità ammesse](https://developer.apple.com/documentation/coreml/mlcomputeunits) e consulta il [piano di calcolo](https://developer.apple.com/documentation/coreml/mlcomputeplan). Core ML decide la collocazione. Verifica la precisione richiesta e registra l’esecuzione osservata. |

## Dal dispositivo disponibile alla scelta per funzione

`make unita` chiede a macOS quali dispositivi espone tramite
[Swift](../../strumenti/unita.swift). Per leggere la scelta del generatore
esegui `./talec esempi/area.tale --piano`. Per ogni funzione il piano indica
la CPU scalare e conta nel codice i salti condizionali, le chiamate, le
selezioni e gli accessi alla pila. Un salto presente in un ramo mai percorso
conta comunque una volta. Per sapere quante volte viene eseguito e quanto
costa occorre misurare il programma con ingressi dichiarati.

Il piano descrive il calcolo di **una posizione**. La [regola `per ogni`](scansione.md#applicare-una-funzione-a-ogni-riga)
permette di applicarlo a ingressi indipendenti. Anche per una sequenza il
conteggio delle istruzioni del corpo resta scalare. Usa `--compila --lotto -` per
[confrontare le unità sui dati](#un-lotto-quattro-percorsi-di-calcolo).
Con `make -j4 esempi compilatore` si parallelizzano invece fino a quattro
compilazioni distinte.

Il compilatore usa anche il parallelismo fra prove indipendenti di uno
stesso sorgente. `--piano` riporta ogni gruppo e il limite dei processi Z3
simultanei. Nel [nucleo di avvio](autocompilazione.md) si verificano prima
`scorri` e `seleziona` insieme, poi `avvio`. Con il precedente passo
a una cifra, sul Mac M4 con dieci nuclei
logici, otto coppie di esecuzioni in ordine alternato hanno dato mediane di
150,5 ms con un solo processo alla volta e 116,6 ms con i due risolutori
indipendenti. La misura inizia a sorgenti letti e finisce alla consegna delle
formule da `dimostra`. Gli obblighi prodotti coincidevano byte per byte.
L’avvio completo comprende anche la generazione del nucleo e la firma.

Il [piano](../../tale/unita.py) elenca le letture e le scritture esplicite
del corpo, compresi gli indicatori e la pila. Ogni istruzione deve avere
un modello. Il generatore blocca la pubblicazione se un’istruzione sfugge
al modello o se il corpo scrive un registro protetto. L’elenco riguarda
le istruzioni locali. Il piano della funzione chiamata descrive il suo
calcolo e [la convenzione interna](chiamate-arm64.md#come-si-chiama-una-funzione-privata)
copre ingresso e ritorno. Il riscontro calcola la pila massima dalla
precondizione pubblica, inclusi i salvataggi delle funzioni private raggiunte.
I 32 byte del lettore d’ingresso sono separati.

In [area](../../esempi/area.tale) il prodotto usa direttamente due volte
`x19`, lascia la metà alta in `x2` e la bassa in `x0`. La verifica del segno
rimane attiva. Il corpo di `quadrato` scende da otto a quattro istruzioni e
da due a zero accessi alla pila. Le chiamate con due parametri già nei
registri richiedono due copie e un salto con collegamento. Il caso generale
conserva il primo argomento sulla pila mentre calcola il secondo.

Nella [ricorsione in coda](chiamate-arm64.md#come-si-riparte-senza-aggiungere-una-cornice)
ogni ripresa usa un salto diretto e una o due copie dei parametri. Il piano
conta i punti di ripresa nel codice. In [trasferisci](../../esempi/trasferisci.tale)
la pila del calcolo raggiunge 32 byte indipendentemente dal numero di passi.
Con `--compila --lotto -` basta una funzione ricorsiva anche privata per usare il solo
percorso scalare ARM64. Le selezioni vettoriali valutano entrambi i rami
e continuerebbero a calcolare il passo ricorsivo anche nel caso base.

In [turni](../../esempi/turni.tale) i tre richiami si eseguono in ordine sulla
CPU ARM64. Il padre copia prima due parole, poi l’indice e il dato della
variante e infine altre due parole. Per ogni parola la copia usa una lettura
e una scrittura a spostamento costante. Il codice evita un ciclo sui campi
e un salto per parola. Il [riscontro](../../tale/riscontro_sospese.py) ricava
gli spostamenti dalle firme. La fase successiva dipende da quella corrente
e il numero di visite varia con i dati. Il calcolo del lotto resta sulla CPU
scalare. La pila occupa spazio proporzionale alla profondità, mentre il numero
di visite può crescere molto più rapidamente.

In [somma](../../esempi/somma.tale) il sorgente contiene un’addizione dopo
la chiamata ricorsiva. La [trasformazione con accumulatore](chiamate-arm64.md#dove-si-conserva-il-calcolo-ancora-da-completare)
usa `x21` per la somma parziale. Con `./talec esempi/somma.tale --piano`
si contano una ripresa, zero chiamate con collegamento e un massimo di
32 byte di pila per il calcolo. Il modello include i temporanei liberati
prima del salto. Gli accessi contati nel corpo sono statici e il costo
di esecuzione varia con il numero di passi.

## Un lotto, quattro percorsi di calcolo

Prendi [campioni](../../esempi/campioni.tale). Per ogni segnale e fondo fra
−500 e 500, il risultato è il maggiore fra zero e `2 * segnale - fondo + 3`.
Con le coppie `(0, 4)`, `(1, 5)` e `(500, -500)` si ottengono, in ordine,
`0`, `0` e `1503`. I tre casi coprono il ramo negativo, la soglia e il
massimo ammesso. Dalla radice del progetto, su macOS arm64, prova
la [sequenza](../../esempi/sequenza.tale) e la sua variante scalare.

```sh
printf '0 4\n1 5\n500 -500\n' | ./talec esempi/sequenza.tale --compila --lotto -
printf '0 4\n1 5\n500 -500\n' | ./talec esempi/campioni.tale --compila --lotto -
```

Entrambe le invocazioni emettono un valore per riga. L’uscita di errore
riporta le misure e i motivi di esclusione. Prova anche
`printf '1 5\n501 0\n' | ./talec esempi/campioni.tale --compila --lotto -`.
La seconda coppia viola il requisito. Il [comando](../../tale/comando.py)
trattiene tutti i risultati e termina con codice 1.

Il [confronto](../../tale/lotto.py) usa come riferimento l’intera risposta
nativa. Un lotto vuoto evita l’avvio delle unità di calcolo. Una sola riga
passa per la CPU una volta. Con almeno due righe la CPU controlla prima
il dominio di tutte le coppie. Solo dopo si preparano gli altri candidati.

| Percorso | Preparazione e limiti |
| --- | --- |
| [CPU arm64](../../tale/lotto_nativo.py) | Un processo riusa il calcolo scalare. Verifica la precondizione di ogni coppia e scrive i risultati a blocchi di 1024 elementi al massimo. |
| [CPU NEON](../../tale/neon.py) | Due corsie da 64 bit per istruzione. Il [generatore vettoriale](../../strumenti/neon.c) tratta anche la coda dispari. Z3 controlla i lemmi sul prodotto e sulla selezione. |
| [Metal](../../tale/grafica.py) | Il generatore traduce il corpo e le funzioni private. Il [programma Swift](../../strumenti/grafica.swift) compila una volta il nucleo e assegna una posizione della griglia a ogni coppia. Il chiamante deve avere già controllato il dominio. |
| [Core ML](../../tale/rete.py) | Il traduttore riconosce `max(0, a*x + b*y + c)` in una funzione isolata o applicata direttamente a una sequenza. Il [programma Swift](../../strumenti/neurale.swift) accetta il modello solo se il piano preferisce il Neural Engine per lo strato affine. |

Per Core ML, i coefficienti e gli ingressi devono avere modulo al massimo
2048. Inoltre `|a*x| + |b*y| + |c| ≤ 2048` per ogni coppia. Il vincolo
mantiene rappresentabili esattamente in FP16 anche prodotti e somme parziali.
Nel caso di `campioni` la somma arriva a 1503. Il piano descrive una preferenza
del sistema. Per attribuire un tempo al dispositivo occorre osservare dove
è stata eseguita la previsione.

Su macOS arm64 con Z3 e `swiftc` esegui le prove dalla radice. Il controllo
neurale del piano richiede macOS 14.4 o successivo. I programmi Swift usano
i moduli di sistema. `swiftc -O` li compila in una cartella temporanea a ogni
invocazione. Il modello Core ML nasce dai coefficienti della funzione e
lavora a blocchi di 65 536 posizioni, completando l’ultimo con zeri. Leggi anche i motivi
delle eventuali prove saltate.

```sh
python3 -B -m unittest -v prove.test_canale prove.test_lotto_nativo
python3 -B -m unittest -v prove.test_grafica prove.test_rete prove.test_neurale
```

## Riutilizzare la scelta fra lotti

Per misurare più file della stessa lunghezza, usa `--compila` e ripeti `--lotto`. Il primo lotto
serve per confrontare i candidati. Per i successivi TALE tiene aperti i canali
e ripete il controllo scalare sui nuovi valori. Una scelta precedente per
Core ML richiede un nuovo controllo di esattezza. Un disaccordo esclude il
candidato e il comando prosegue con il riferimento scalare.

```sh
mkdir -p build
printf '0 0\n5 1\n-1 0\n' > build/secondo.txt
printf '3 7\n0 4\n500 -500\n' | ./talec esempi/sequenza.tale --compila --lotto - --lotto build/secondo.txt
```

Si leggono `2`, `0`, `1503` e poi `3`, `12`, `1`, un risultato per riga.
Se togli l’ultima riga da `secondo.txt`, TALE indica il secondo file,
le tre righe attese e le due lette. Si ferma prima di aprire il file
successivo e lascia vuota l’uscita ordinaria.

Il comando accetta al massimo 64 lotti, una sola occorrenza di `-` e
1 048 576 righe complessive. Se il primo lotto contiene una sola coppia,
il comando usa il percorso scalare per tutta la serie.

## Due risultati per vettore

Su macOS arm64, [TALE](../../tale/neon.py) traduce l’albero tipato in funzioni
C con intrinseche NEON. Il generatore assegna nomi propri a registri logici
e funzioni. `/usr/bin/clang` compila il sorgente in una cartella temporanea
e `codesign` verifica la firma prima dell’avvio. Se manca lo strumento
o un controllo fallisce, il confronto prosegue senza questo candidato.

Una coppia di righe contiene `x₀ y₀ x₁ y₁`. Il caricamento intercalato
forma i vettori `(x₀, x₁)` e `(y₀, y₁)`. Un confronto con segno produce
una maschera per corsia. Così la prima riga può scegliere il ramo vero
e la seconda il falso. Le operazioni aritmetiche usano parole senza segno
modulo 2⁶⁴ anche nei rami scartati. TALE richiede la rappresentabilità dei
passi sul percorso effettivamente scelto.

Il prodotto usa due metà per operando. Ponendo B = 2³², il prodotto di
`a + bB` e `c + dB` vale `ac + (ad + bc)B` modulo 2⁶⁴. Z3 controlla
l’identità con il riporto e la selezione con maschera. Le [prove mirate](../../prove/test_neon.py)
alterano le formule, verificano il rifiuto di un esito inconcluso e confrontano
le risposte native. Questi controlli assumono la corretta traduzione degli
intrinseci da parte di Clang. Il confronto con la CPU copre i dati del lotto.

```sh
python3 -B -m unittest -v prove.test_neon
```

## Come leggere i tempi del lotto

La prima esecuzione di ciascun acceleratore comprende la preparazione, la
compilazione con Clang per NEON o con Swift per Metal e Core ML e il primo scambio. Ogni risposta deve coincidere byte per
byte con quella nativa. Il confronto a regime comprende cinque giri con
ordine di partenza alternato. Ogni durata include l’invio dei dati, il
calcolo e la ricezione su un [canale già aperto](canali.md#come-si-trasmette-un-lotto).
Il cronometro si ferma prima del confronto dei byte. Il comando riporta
anche il minimo e il massimo. Una differenza in una sola posizione o un errore
di trasporto esclude l’acceleratore. Un errore della CPU scalare ferma il confronto.
La mediana più bassa decide la scelta. A parità prevale il primo candidato
nell’ordine CPU scalare, NEON, Metal, Core ML. Il comando esegue un ultimo controllo sul
vincitore. Se un acceleratore fallisce in questo passaggio usa la risposta
originale della CPU.

La [prova Metal](../../prove/test_grafica.py) invia un nucleo scritto a mano.
Il comando `--compila --lotto -` confronta invece il nucleo generato con la CPU sui dati
forniti. La [prova neurale](../../prove/test_neurale.py) esercita due lotti
successivi di 65 539 e 7 coppie. Il secondo permette di individuare risultati
residui nel blocco parzialmente riempito. La coincidenza su questi dati
vale per le richieste osservate. Una dimostrazione per ogni ingresso ammesso
richiederebbe un modello anche delle traduzioni e delle librerie usate.

Per stimare quando convenga cambiare unità misura sullo stesso Mac lotti di
1, 1024, 1025, 65 536 e 65 539 coppie. Registra separatamente la durata totale
del comando, che comprende anche l’avvio e le dimostrazioni. Per ripetere
molte volte un unico calcolo conta soprattutto il tempo a regime. Per una
sola richiesta è decisivo il costo complessivo.

## Riscontro su una sequenza dispari

Ripeti una singola coppia per isolare il costo di trasporto e del calcolo.
Per controllare anche la posizione finale usa il caso da 65 539 righe.

```sh
python3 -c 'print("3 7\n" * 65539, end="")' | ./talec esempi/sequenza.tale --compila --lotto - | sort | uniq -c
```

L’unica riga finale deve indicare 65 539 occorrenze di `2`. Una sessione
locale su Apple Silicon ha dato le seguenti mediane in microsecondi per lotto.
Ciascuna riga riporta cinque invii dopo la preparazione.

| Righe | ARM64 scalare | NEON | Metal | Core ML |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 24,0 | 20,2 | 360,1 | 304,0 |
| 65 536 | 988,2 | 206,6 | 833,8 | 1 103,4 |
| 65 539 | 915,7 | 192,0 | 1 103,8 | 1 336,0 |

Per tre righe lo scarto fra i due percorsi sulla CPU è di pochi microsecondi.
La prima preparazione di NEON ha richiesto circa 158 ms in un’altra invocazione
su tre coppie diverse. Chi esegue un lotto una volta sola deve contare anche
questa spesa e la valutazione degli altri candidati.

## Quando il calcolo ripaga il trasferimento

Su un Mac Apple M4 abbiamo eseguito il comando una volta per ciascun carico.
La tabella riporta la mediana dei cinque invii a processi già avviati,
in microsecondi per l’intero lotto. In grassetto compare la scelta del comando.

| Calcolo | Elementi | CPU arm64 | CPU NEON | GPU Metal | Core ML con preferenza Neural Engine |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Sequenza](../../esempi/sequenza.tale) | 3 | 23,5 | **23,2** | 367,7 | 320,6 |
| Sequenza | 65 536 | 778,4 | **237,4** | 845,0 | 1052,1 |
| [Traiettoria](../../esempi/traiettoria.tale) | 131 072 | 9648,7 | 3720,5 | **1454,0** | Escluso |

Per ripetere il confronto dalla radice, cambia il numero di righe della
prima prova da 3 a 65 536. L’ordine delle scelte può cambiare a ogni lancio.
Per tre elementi l'intervallo osservato della CPU era 20,8–53,5 µs e quello
di NEON 19,0–41,9 µs. Una differenza di 0,3 µs fra le mediane richiede
ulteriori ripetizioni per stabilire se sia stabile.

```sh
python3 -c 'for i in range(3): print(i % 1001 - 500, (113 * i) % 1001 - 500)' |
    ./talec esempi/sequenza.tale --compila --lotto - > /dev/null
python3 -c 'for i in range(131072): print(i % 1001)' |
    ./talec esempi/traiettoria.tale --compila --lotto - > /dev/null
```

Nell’ultimo caso ciascuno dei 32 passi conserva l’intervallo da 0 a 1000.
Metal ha impiegato circa 1,45 ms a regime. La preparazione con il primo
invio ha richiesto 590,7 ms. Questo costo supera il risparmio di un solo
invio. Le misure riguardano il Mac e i carichi dichiarati.

In una seconda esecuzione abbiamo riusato il processo vincitore per due file
di 131 072 righe. Il primo contiene `i % 1001`, il secondo `(9 * i + 12) % 1001`
per indici da zero. La mediana a regime del primo lotto era 9,89 ms per
ARM64, 3,70 ms per NEON e 1,35 ms per Metal. Il comando ha scelto la GPU
anche per il secondo invio. Tutti i 262 144 risultati coincidevano sia con
la CPU sia con l’applicazione diretta della regola 32 volte in Python.

## Stato della macchina e criterio di ammissione

Il modello deve associare a ogni istruzione letture, scritture, larghezze,
valori ancora necessari, effetti sulla memoria e possibili uscite. Per ogni
variante ricava il massimo numero di valori contemporaneamente vivi, i
trasferimenti sulla pila, le dipendenze fra istruzioni e i salti. Scarta
un’assegnazione che distrugge un valore vivo. Conta il costo di salvare e
ripristinare i registri attraverso le chiamate. Rispetta le [convenzioni Apple
arm64](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms)
e la [convenzione AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst).

- Considera `x0…x30` con gli alias `w` che azzerano la metà alta alla scrittura.
  Tieni conto degli usi temporanei di `x16` e `x17`, escludi `x18`, proteggi
  `x29` e `x30`. Interpreta il codice 31 secondo l’istruzione come zero o pila.
- Traccia `PC`, allineamento di `SP`, indicatori `NZCV`, registri vettoriali
  `v0…v31` e relative viste, stato e controllo in virgola mobile. Ogni estensione
  deve dichiarare i registri aggiuntivi prima di poterli usare.
- Dimostra l’equivalenza con Z3 dove esiste una semantica formalizzata.
  Un controesempio, un errore o un esito inconcluso fermano la produzione
  del codice ottimizzato. Confronta le durate sul dispositivo.

La prima applicazione copre le **coppie dirette** nella precondizione e
nel corpo. Il [riscontro](../../tale/riscontro.py) vincola i registri e gli
effetti ammessi. Il [modello a 64 bit](../../tale/macchina.py) ricava dai byte
gli operandi e la condizione, ricostruisce gli indicatori della sottrazione
e cerca una discordanza con il confronto con segno. Per `massimo` restano
vivi i due ingressi in `x19` e `x21` fino a `CSEL`. Tra le due parole sono
vivi anche gli indicatori necessari alla scelta. Il risultato va in `x0`.
Il corpo richiede due istruzioni, zero salti e zero accessi alla pila.

Per le chiamate private il lettore riscontra parola per parola le istruzioni
di ingresso e di ritorno. Un teorema generale controllato con Z3 descrive il
salvataggio e il ripristino di `x29`, `x30`, `x19` e `x21`. Con una pila
inizialmente allineata a 16 byte, le due coppie occupano 32 byte e conservano
l’allineamento. Il corpo deve restituire la pila alla base della sua cornice
e preservare i dati salvati. L’allocazione generale dei registri rimane da sviluppare.

```sh
./talec esempi/massimo.tale --piano
./talec esempi/massimo.tale --piano | z3 -in -smt2
./talec esempi/area.tale --piano | z3 -in -smt2
```

Per ogni domanda il risultato atteso è `unsat`. Esclude una discordanza
nel modello considerato. Le [prove della macchina](../../prove/test_macchina.py)
invertono una condizione per esigere un controesempio.
