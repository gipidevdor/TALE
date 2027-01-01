<!-- SPDX-License-Identifier: Apache-2.0 -->

# Scelta delle unità su Apple Silicon

Quale tempo ti interessa? Per una coppia di numeri segui le istruzioni nel
[piano di macchina](obblighi.md). Per un file di coppie indipendenti confronta
prima le risposte del [lotto nativo](canali.md) con quelle del
[lotto interpretato](esecuzione.md).

Misura separatamente il primo invio e gli invii successivi della stessa
dimensione. Per decidere se tenere aperto il processo, confronta il tempo
risparmiato a ogni riuso con il costo di preparazione. Controlla
[quando parte e si ferma il cronometro](#come-leggere-i-tempi-del-lotto).

**Criterio di scelta.** Su un dato Mac, per uno specifico carico, confronta
le alternative che rispettano i limiti di memoria e di energia. Conserva una
versione scalare di riferimento. Ogni ottimizzazione deve dare gli stessi
risultati e riconoscere gli stessi errori. Scegli la variante più veloce
fra quelle che superano il confronto.

Annota il modello del Mac, la versione di macOS, la quantità e la distribuzione
dei dati, il tempo di preparazione, la durata totale e l’incertezza della misura.
Specifica anche l’insieme finito delle alternative e la funzione di costo.
Se devi elaborare un solo lotto, per esempio, il tempo di avvio conta per intero.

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
applica lo stesso calcolo a ingressi indipendenti. Anche quando il programma
riceve una sequenza, il piano conta le istruzioni del singolo corpo scalare.

Con `--compila --lotto -` puoi [confrontare le unità sui dati](#un-lotto-quattro-percorsi-di-calcolo).
Il parallelismo di `make -j4 esempi compilatore` interviene prima. Mentre
prepari gli eseguibili, il Mac può gestire fino a quattro compilazioni distinte
nello stesso momento.

Il compilatore usa anche il parallelismo fra prove indipendenti di uno
stesso sorgente. `--piano` riporta ogni gruppo e il limite dei processi Z3
simultanei. Nel [nucleo di avvio](autocompilazione.md) si verificano prima
`scorri` e `seleziona` insieme, poi `avvio`. Perché attendere prima di verificare
`avvio`? Il suo corpo usa i contratti dei due nuclei. Le prime due prove
sono indipendenti e la terza ha bisogno di entrambe.

Con il vecchio passo a una cifra abbiamo alternato l’ordine delle prove per
otto coppie di esecuzioni su Mac M4 con dieci nuclei logici. La mediana è di
150,5 ms con un solo processo alla volta e di 116,6 ms con i due risolutori
indipendenti. Il cronometro parte a sorgenti letti e si ferma quando `dimostra`
consegna le formule. Gli obblighi prodotti coincidevano byte per byte.
Se misuri l’intero avvio devi aggiungere la generazione del nucleo e la firma.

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

Prendi [campioni](../../esempi/campioni.tale). Per ogni segnale e fondo fra −500 e 500,
la funzione calcola `2 * segnale - fondo + 3` e restituisce il maggiore
fra quel valore e zero. Verifica a mano tre ingressi.

- Con `(0, 4)` il calcolo dà −1, dunque il risultato è `0`.
- Con `(1, 5)` il calcolo arriva esattamente alla soglia e restituisce `0`.
- Con `(500, -500)` raggiungi il massimo ammesso, `1503`.

Prova ora gli stessi dati con la [sequenza](../../esempi/sequenza.tale) e la sua
variante scalare. Esegui i due comandi dalla radice del progetto su macOS arm64.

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

Per Core ML controlla il modulo di ogni coefficiente e di ogni ingresso.
Ciascuno deve essere al massimo 2048. Verifica poi
`|a*x| + |b*y| + |c| ≤ 2048` per ogni coppia. Così FP16 rappresenta
esattamente anche i prodotti e le somme parziali. In `campioni` l’espressione
più grande ammessa è `2 * 500 + 500 + 3`, ossia 1503.

Il piano indica quale dispositivo il sistema preferisce per questo calcolo.
Per attribuire al dispositivo un tempo misurato devi anche osservare su
quale unità il sistema ha eseguito la previsione.

Su macOS arm64 con Z3 e `swiftc` esegui le prove dalla radice del progetto.
Per il controllo neurale del piano occorre macOS 14.4 o successivo. Alla fine
delle prove controlla i motivi di ogni eventuale esclusione.

A ogni invocazione `swiftc -O` compila in una cartella temporanea i programmi
Swift che usano i moduli di sistema. TALE ricava il modello Core ML dai
coefficienti della funzione e lavora per blocchi di 65 536 posizioni.
Se l’ultimo blocco è incompleto, aggiunge zeri fino a riempirlo.

```sh
python3 -B -m unittest -v prove.test_canale prove.test_lotto_nativo
python3 -B -m unittest -v prove.test_grafica prove.test_rete prove.test_neurale
```

## Riutilizzare la scelta fra lotti

Usa `--compila` e ripeti `--lotto` per confrontare più file dello stesso
numero di righe. Sul primo file TALE confronta i candidati e sceglie
il più rapido fra quelli ammessi. Per il secondo tiene aperti i canali e
ripete il controllo scalare sui dati appena letti.

Se ha scelto Core ML, verifica di nuovo che i calcoli sui nuovi valori siano
esatti. Quando trova un disaccordo esclude il candidato e prosegue con
il riferimento scalare.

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

Considera due righe consecutive. In memoria i quattro valori sono
`x₀ y₀ x₁ y₁`. Il caricamento intercalato li separa per parametro.
Nel primo vettore trovi `(x₀, x₁)` e nel secondo `(y₀, y₁)`. Un confronto
con segno produce una maschera per corsia.

Per esempio, scegliendo il massimo fra due numeri, le righe `5 2` e `1 7`
producono i vettori `(5, 1)` e `(2, 7)`. La prima corsia prende 5 dal
primo vettore, la seconda prende 7 dal secondo. In un solo passo si possono
quindi scegliere due rami diversi.

Le istruzioni aritmetiche operano su parole senza segno modulo 2⁶⁴ anche nei
rami scartati. TALE richiede che tutti i passi sul percorso scelto rientrino
nei limiti del tipo.

Per seguire il prodotto dividi ciascun fattore in due metà. Con B = 2³²,
il prodotto di `a + bB` e `c + dB` ha quattro termini. Il termine `bdB²`
è multiplo di 2⁶⁴, quindi il valore modulo 2⁶⁴ si riduce a `ac + (ad + bc)B`.
Quando calcoli la metà alta devi includere anche il riporto da `ac`.

Z3 verifica questa identità con il riporto e la scelta tramite maschera.
Le [prove mirate](../../prove/test_neon.py) alterano le formule, verificano il rifiuto
di una risposta inconclusa e confrontano gli esiti nativi. La prova assume
che Clang traduca correttamente gli intrinseci. Il confronto con la CPU
controlla gli ingressi del lotto.

```sh
python3 -B -m unittest -v prove.test_neon
```

## Come leggere i tempi del lotto

Al primo invio il tempo comprende anche la compilazione e la preparazione
del canale. Per NEON si usa Clang, per Metal e Core ML si usa Swift.
Ogni risposta deve coincidere byte per byte con quella nativa.

A regime il comando esegue cinque giri alternando l’ordine di partenza.
Il cronometro parte al momento dell’invio e comprende il trasferimento
dei dati, il calcolo e la ricezione su un [canale già aperto](canali.md#come-si-trasmette-un-lotto).
Si ferma prima del confronto dei byte. Oltre alla mediana il comando
riporta il minimo e il massimo.

Una differenza anche in una sola posizione o un errore di trasporto esclude
l’acceleratore. Un errore della CPU scalare interrompe il confronto perché
manca il risultato di riferimento.

Il comando sceglie la mediana più bassa. A parità segue l’ordine CPU scalare,
NEON, Metal, Core ML. Prima della stampa controlla il vincitore ancora una
volta. Se a questo punto un acceleratore fallisce, il comando usa la risposta
originale della CPU.

La [prova Metal](../../prove/test_grafica.py) invia un nucleo scritto a mano.
Il comando `--compila --lotto -` confronta il codice generato con il riferimento
CPU sui dati che gli hai fornito.

La [prova neurale](../../prove/test_neurale.py) invia prima 65 539 coppie, poi altre 7.
La seconda richiesta riusa solo una piccola parte del blocco. Se qualche valore
della prima resta visibile fra le posizioni residue, questa prova può rivelarlo.
La coincidenza dei risultati riguarda le richieste osservate. Per dimostrarla
su ogni ingresso ammesso occorrerebbe modellare anche le traduzioni e le
librerie usate.

Per stimare quando convenga cambiare unità, misura sullo stesso Mac lotti di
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
Per tre righe i tempi misurati sui due percorsi della CPU differiscono di pochi
microsecondi. Con altre tre coppie, in un’invocazione separata, la preparazione
iniziale di NEON ha richiesto circa 158 ms. Quando esegui un solo lotto,
al tempo della singola elaborazione devi aggiungere questa spesa e il tempo
necessario per valutare gli altri candidati.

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
Per tre elementi il tempo della CPU varia fra 20,8 e 53,5 µs e quello di NEON
fra 19,0 e 41,9 µs. Gli intervalli si sovrappongono. Prima di attribuire
un vantaggio stabile a una delle due unità, ripeti il confronto. Lo scarto
fra le mediane è di appena 0,3 µs.

```sh
python3 -c 'for i in range(3): print(i % 1001 - 500, (113 * i) % 1001 - 500)' |
    ./talec esempi/sequenza.tale --compila --lotto - > /dev/null
python3 -c 'for i in range(131072): print(i % 1001)' |
    ./talec esempi/traiettoria.tale --compila --lotto - > /dev/null
```

Nell’ultimo caso ciascuno dei 32 passi conserva l’intervallo da 0 a 1000.
Metal impiega circa 1,45 ms a regime. La preparazione con il primo invio
richiede 590,7 ms. Immagina di aver bisogno del risultato una sola volta.
In questo caso il tempo di preparazione supera il risparmio che ottieni
sul calcolo. Questi tempi si riferiscono al Mac e ai carichi dichiarati.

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
