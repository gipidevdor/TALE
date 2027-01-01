<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dal contratto di residuo all’eseguibile

Sul registro del magazzino hai segnato cinque pezzi in entrata e due in uscita.
Dal [contratto di `residuo`](specifica.md#ingressi-esito-e-controesempio)
deduci che sullo scaffale ne restano tre. Come puoi controllare che anche
il programma installato in magazzino restituisca proprio quel numero?

Segui la coppia `5 2` attraverso il compilatore. Prima incontrerai due
nomi, poi due variabili nelle formule e infine due parole di macchina.
A ogni passaggio prova a scambiare i due dati. Dove te ne accorgeresti?

## Decisioni e notazione

Nella revisione R1 usiamo la [logica classica del primo ordine e la teoria
degli insiemi ZF](teoria.md#logica-e-teoria-degli-insiemi). Il prodotto
cartesiano $I_{64}\times I_{64}$ contiene sia $(5,2)$ sia $(2,5)$.
Per separazione ne ricaviamo l’insieme delle coppie ammesse dalla firma.
La prima vi appartiene. La seconda richiederebbe $5\le 2$. Il controllo
all’ingresso distingue già le due coppie, prima che avvenga la sottrazione.

Quando passi da un capitolo all’altro, tieni a portata di mano questa
notazione.

| Simbolo | Significato in questa revisione |
| --- | --- |
| $B,S_B$ | Base delle operazioni e suo insieme di valori. Su una base limitata ogni operazione può avere un dominio diverso. |
| $S_T(\rho)$ | Supporto del tipo $T$ nell’ambiente dei valori $\rho$. |
| $\Gamma,C$ | Dichiarazioni statiche e condizioni del percorso corrente. |
| $\sigma,\Delta$ | Stato della memoria e risorse disponibili. |
| $D,R(x)$ | Dominio della funzione e insieme dei risultati consentiti per $x$. |
| $\vdash,\models$ | Derivabilità con le regole indicate e validità nelle interpretazioni ammesse. |
| $\rho,\tau$ | Ambiente dei valori e traccia degli eventi osservati. |
| $\equiv,\mathord{<:}$ | Uguaglianza per calcolo e relazione di sottotipo derivabile. |
| $\Downarrow,\to$ | Valutazione fino all’esito e singolo passo del calcolo. |

Le regole del linguaggio fanno parte del manuale. Per ricostruire R1
parti dalla [specifica](specifica.md), forma le [tipologie](tipologia.md) e
applica le [modifiche alla grammatica](grammatica.md#grammatica-differenziale-di-r1)
con le [regole delle basi](algebra.md#conversioni-esplicite-in-r1) e dei
[raffinamenti](tipi.md#raffinamenti-componibili-di-r1). Per giustificare la formazione dei termini, segui
le [derivazioni di tipo](fondamenti.md), le
[famiglie dipendenti](dipendenti.md), la [semantica](semantica.md) e i
[lemmi di correttezza](correttezza.md). Il [piano di migrazione](edizione.md#come-migrare-i-sorgenti)
indica quando attivare ciascuna regola.

## Riscontro con la 0.1.0

**Fonti.** Abbiamo preso come riferimento la revisione Git
`75578ded0e72493ff31fde79096080a415c11de2`.
Per leggere il testo di partenza usa `git show`.
Per consultare la grammatica e le note all’edizione sostituisci
`specifica.md` con `grammatica.md` ed `edizione.md`.

```sh
git show 75578ded0e72493ff31fde79096080a415c11de2:manuale/0.1.0/specifica.md
git show 75578ded0e72493ff31fde79096080a415c11de2:manuale/edizioni.json
```

Il registro locale elenca la sola edizione 0.1.0. Durante questa lettura
il sito pubblico è risultato inaccessibile. Il confronto si basa quindi
sul manuale, sui sorgenti e sui collaudi disponibili alla revisione indicata.

| Fonte e letture a confronto | Caso minimo e conseguenza | Decisione di R1 e collaudo |
| --- | --- | --- |
| [Specifica](specifica.md#valori-e-rappresentazioni-nella-0-1-0), [grammatica](grammatica.md#firme-e-contratti) e [lettore](../../tale/modello.py) | La grammatica ammette `Intero64`. Il lettore scalare richiede `Intero`. Un nuovo significato implicito cambierebbe il dominio. | Scegliere il profilo prima della lettura. Ripetere A e B della [matrice](#matrice-di-tracciabilità). |
| [Algebra](algebra.md#intervalli-uguali-e-operazioni-diverse) e [verificatore](../../tale/dimostra.py) | Il medesimo intervallo consente una somma matematica e impone un limite sulla somma a 64 bit. | Conservare la base a ogni nodo per distinguere le due somme. Caso B. |
| [Firme](grammatica.md#firme-e-contratti) e [tipi](tipi.md) | L’identità intera soddisfa due produzioni. Se si sceglie in base alle altre dichiarazioni, una struttura estranea può cambiare la lettura. | Unificare l’albero delle firme e poi controllare i vincoli. Caso C. |
| [Generici](tipi.md#quali-istanze-controlla-il-compilatore) | Una specializzazione intera riuscita lascia aperta la validità con un parametro astratto. | Provare la definizione usando le sole operazioni dichiarate. Caso G. |
| [Contratti](contratti.md#distinguere-il-contratto-dal-corpo) | Zero rispetta l’intervallo di `residuo`. Un chiamante che suppone la sottrazione esatta perde la prova. | Conservare l’intervallo e aggiungere l’equazione quando serve l’unicità. Caso H. |
| [Prestiti](permessi.md#prova-simbolica-su-65-byte) | Con 65 posizioni l’analisi per enumerazione si ferma anche per indici validi. | Provare simbolicamente la regione. Respingere comunque l’indice 65. Caso L. |
| [Prove](prove.md) e [nucleo](../../tale/nucleo.py) | Un contratto verificato può eccedere le regole di un profilo di prova. | Indicare su quali regole si fonda la prova e ricontrollarla. Caso M. |

## Dal sorgente al processo

**Comportamento osservato.** Le prove seguenti riguardano il compilatore
della revisione indicata, su macOS 27.3.1 arm64, Python 3.9.6 e Z3 5.5.0,
con il [sorgente](../../esempi/residuo.tale) e la
[derivazione](../../esempi/residuo.prova) forniti con questa revisione
del manuale. Esegui i comandi dalla radice del progetto.

```sh
./talec esempi/residuo.tale --verifica
python3 -B -m tale.nucleo esempi/residuo.tale esempi/residuo.prova
printf '5 2\n' | ./talec esempi/residuo.tale --interpreta --lotto -
printf '5 2\n' | ./talec esempi/residuo.tale --compila --lotto -
```

Il primo comando conferma il contratto. Il secondo ricontrolla la derivazione.
Gli altri due stampano entrambi 3. Per seguire il calcolo indica $n$ per
`totale`, $u$ per `usati` e $d=n-u$. Poni $H=(0\le n\le100\land0\le u\le n)$
e considera i due ingressi già decodificati. Nella tabella trovi le cinque
domande che il generatore invia al risolutore. Abbiamo sostituito i nomi
interni con le espressioni che rappresentano.

| Nodo | Quando ci sarebbe un errore? | Che cosa lo esclude? |
| --- | --- | --- |
| Requisiti | Il controllo di un estremo esegue un’operazione fuori limite. | I quattro confronti leggono nomi e costanti. La condizione d’errore si riduce a `false`. |
| Testimone del dominio | La coppia scelta come testimone viola $H$. | Per i due valori scelti vale $H$. Il generatore verifica che, fissati questi valori, $\neg H$ sia impossibile. |
| Sottrazione | $H\land(d < -2^{63}\lor d\ge2^{63})$ | $0\le d\le100$. |
| Intervallo di ritorno | $H\land(d<0\lor d>n)$ | Dal primo caso seguirebbe $u>n$, dal secondo $u<0$. |
| Garanzia esplicita | $H\land d+u\ne n$ | Sostituendo $d$ ottieni $n-u+u=n$. |

Nel secondo controllo il generatore ha già trovato un ingresso che soddisfa
$H$. Lo registra nel file e ne ricontrolla la validità. La coppia scelta
può cambiare da un’esecuzione all’altra.
Nella [derivazione indipendente](#come-leggere-il-certificato) usiamo
sempre la coppia più piccola, `0 0`.

```sh
cartella=$(mktemp -d)
./talec esempi/residuo.tale --obblighi "$cartella/residuo.smt2"
z3 "$cartella/residuo.smt2"
./talec esempi/residuo.tale -o "$cartella/residuo" &&
    "$cartella/residuo" 5 2
"$cartella/residuo" 5 6
echo $?
```

Z3 ha risposto cinque volte `unsat`. Ciascuna risposta esclude un errore
nella formula presentata. Se la risposta fosse `sat`, leggeresti un modello
da ricontrollare con le [ipotesi del chiamante](correttezza.md#quale-prova-accetta-il-nucleo).
Con `unknown` la domanda resta aperta.

L’eseguibile ha stampato 3 quando ha ricevuto `5 2` e ha respinto `5 6`
con codice 65. Per vedere che cosa accade alla prima risposta se l’errore
arriva sulla seconda riga, ripeti il confronto in modalità lotto.

```sh
printf '5 2\n5 6\n' | ./talec esempi/residuo.tale --interpreta --lotto -
printf '5 2\n5 6\n' | ./talec esempi/residuo.tale --compila --lotto -
```

Entrambi i comandi terminano con codice 1. La diagnosi compare sul flusso
di errore e l’uscita ordinaria resta vuota. La prima riga valida permette
quindi di rilevare un eventuale invio prematuro del risultato.

### Come leggere il certificato

Ogni riga `somma` usa le quattro quantità non negative $n,100-n,u,n-u$.
Per dimostrare il limite inferiore di macchina il nucleo sottrae
$1\cdot(n-u)$ dall’obiettivo $n-u+2^{63}$ e ottiene la costante positiva
$2^{63}$. Per il limite superiore toglie $(100-n)+u$ da $2^{63}-1-(n-u)$
e resta $2^{63}-101$. Le due inclusioni sul risultato usano rispettivamente
$n-u$ e $u$. Infine, per l’uguaglianza, entrambi i versi danno il polinomio
zero con tutti i pesi nulli.

Per capire quale passaggio dipende da ciascuna ipotesi, fai due copie della prova.
Nella prima sostituisci il primo `somma 0 0 0 1` con
`somma 0 0 0 0`. Rimane il termine variabile $n-u$, che la regola
non sa chiudere. Il nucleo respinge la somma. Nella seconda copia
cambia `testimone 0 0` in `testimone 0 1`. Il nucleo segnala invece
che il dato viola il dominio. Con `esempi/esito.tale` e la prova originale
si ferma già alla richiesta di una funzione scalare.

### Contare i casi a mano e con Python

Per ciascun totale $n$ ci sono $n+1$ scelte. La somma da 1 a 101 vale
$101\cdot102/2=5151$. La funzione costante zero rispetta l’uguaglianza
solo sulla diagonale $u=n$, che contiene 101 coppie. Restano 5050 violazioni.

```python
ammessi = errori = 0
for totale in range(101):
    for usati in range(totale + 1):
        ammessi += 1
        residuo = totale - usati
        assert 0 <= residuo <= totale and residuo + usati == totale
        if 0 + usati != totale:
            errori += 1
assert (ammessi, errori) == (5151, 5050)
```

Prova a sostituire 100 con $2^{63}-1$. La dimostrazione per disuguaglianze
vale ancora. L’enumerazione richiederebbe $2^{63}(2^{63}+1)/2$ coppie.
Per il limite 100 puoi eseguire il programma su tutte le coppie. Aggiungi
le righe seguenti allo stesso programma Python.

```python
from subprocess import run

coppie = [(n, u) for n in range(101) for u in range(n + 1)]
ingresso = "".join(f"{n} {u}\n" for n, u in coppie)
atteso = "".join(f"{n - u}\n" for n, u in coppie)
for modo in ("--interpreta", "--compila"):
    comando = ["./talec", "esempi/residuo.tale", modo, "--lotto", "-"]
    esito = run(comando, input=ingresso, text=True, capture_output=True, check=True)
    assert esito.stdout == atteso
```

Sia l’interprete sia l’eseguibile hanno restituito il valore atteso per
tutte le 5 151 righe. Abbiamo quindi controllato l’intero dominio di questa firma.
Che cosa manca per estendere la conclusione a tutti i programmi?
Segui la traduzione e individua dove finisce la prova per questo esempio.

## Dalla lettura alla firma

Considera la coppia ammessa `5 2`. Se il lettore scambiasse i due nomi
soltanto nel corpo, la funzione calcolerebbe `usati - totale`. Se il generatore
li scambiasse soltanto nell’eseguibile, il verificatore accetterebbe il sorgente
e il processo calcolerebbe −3. Per localizzare il primo errore,
confronta due rappresentazioni consecutive dello stesso calcolo.


| Passaggio | Proprietà da conservare per `residuo` | Controllo e ipotesi residue |
| --- | --- | --- |
| Byte, parole, nomi | Il nome `totale` nel tipo di `usati` indica il primo parametro. | [Lettore](lettore.md), posizione nel testo iniziale e normalizzazione. Si assume che il lettore associ ogni nome alla dichiarazione giusta. |
| Albero e tipi | La sottrazione ha `totale` a sinistra e `usati` a destra. La sua base è `Intero64`. | [Costruzione](costruzione.md) e [albero tipato](specifica.md#ingressi-esito-e-controesempio). R1 deve conservare anche ogni conversione. |
| Obblighi | La prova copre le operazioni raggiunte, gli intervalli e le garanzie. | [Generazione](obblighi.md), ricerca con Z3 e controllo separato della derivazione. Resta da provare la copertura del generatore per tutti i nodi. |
| Interprete | Su 5 e 2 la prima riduzione legge il totale e la seconda legge il numero usato. Il corpo restituisce 3. | [Valutazione](semantica.md) e [interprete](../../tale/interprete.py). Il modello assume risorse sufficienti. |
| Codice nativo | Gli operandi conservano ordine e valore. La prova dei limiti giustifica la sottrazione sulla parola di macchina. | [Numerazione e registri virtuali](catena.md#come-si-traduce-un-espressione-scalare), [registri e pila](chiamate-arm64.md), riscontro dei byte prima della firma. |
| Processo | Il protocollo trasporta i valori nello stesso ordine e rifiuta il lotto invalido. | [Canali](canali.md) e [lotti](esecuzione.md). Si assumono il caricatore, le chiamate di sistema e l’hardware descritti nel modello. |

Invia `5 2` sul [canale binario scalare](canali.md). Il processo persistente
riceve **venti byte**. I primi quattro indicano una sola riga. Seguono prima
il totale e poi il numero di pezzi usati, ciascuno in una parola di otto
byte, a partire dal byte meno significativo. La risposta è una sola parola
senza conteggio. Le righe di questo riquadro mostrano i campi della richiesta
in esadecimale.

```text
01 00 00 00
05 00 00 00 00 00 00 00
02 00 00 00 00 00 00 00
```

Per ottenere una risposta attendi tutti gli otto byte
`03 00 00 00 00 00 00 00`. Il [programma decimale](esecuzione.md#produrre-ed-eseguire-un-binario-decimale)
scrive invece i due byte `33 0a`. Quando confronti i due canali decodifica
prima ciascuna risposta. Confronta poi il valore 3 e l’esito di ciascun
protocollo. Se cambi il solo conteggio da 1 a 2 e chiudi il canale, mancano
i sedici byte del secondo ingresso. La prima risposta, anche se completa,
non costituisce un lotto riuscito. Sul [decimale R1](edizione.md#come-si-legge-un-intero-di-precisione-arbitraria)
lo stesso principio si verifica aggiungendo una riga fuori dominio.

### Una stessa firma su tre canali

La stessa firma produce interfacce diverse. Conserva nel caso di prova
il modo d’avvio, il canale, i byte di ingresso, quelli d’uscita e lo stato
del processo. Usa soltanto esecuzioni terminate, con trasporto riuscito
e risorse sufficienti.

| Canale di prova | Ingresso osservabile | Risposta attesa |
| --- | --- | --- |
| [Lotto di testo 0.1.0](esecuzione.md) | `5 2\n5 6\n` | `talec` restituisce 1 e trattiene la risposta alla prima riga. |
| [Eseguibile decimale 0.1.0](esecuzione.md#produrre-ed-eseguire-un-binario-decimale) | Argomenti separati `5` e `6` | Il processo termina con codice 65. |
| [Decimale R1](edizione.md#come-si-legge-un-intero-di-precisione-arbitraria) in modalità lotto | `5 2\n5 6\n` | Il processo deve terminare con codice 65 senza pubblicare alcuna risposta. |

### Dove può interrompersi la verifica

Per [ricontrollare una prova](prove.md) scegli il profilo che riconosce
il calcolo. In questa revisione di [`tale.nucleo`](../../tale/nucleo.py)
`aritmetica 1` tratta il calcolo aritmetico su un parametro,
`ordine 1` la scelta fra due interi e `intervalli 1` le inclusioni fra
intervalli. `chiamata 1` e `chiamata 2` aggiungono le forme di chiamata
documentate nei rispettivi esempi. Ogni profilo impone anche condizioni
sulle operazioni e sulla forma della firma.

Chi ripete il controllo di `residuo` con il nucleo si affida a Python,
alla lettura e alla risoluzione dei nomi condivise, alle regole del profilo
e alla loro realizzazione. Chi si affida alle formule inviate a Z3 deve
giustificare come sono state generate e perché si ritiene affidabile la risposta del risolutore.
L’identità dei due contratti all’uscita dai lettori, la ricostruzione delle
ipotesi e la [copertura degli obblighi](correttezza.md#dal-contratto-alle-formule)
restano condizioni da provare per ogni estensione.

### Quale diagnosi dare

**Proposta R1.** Localizza la fase e conserva la causa più precisa.

| Dato o evento | Diagnosi e conseguenza |
| --- | --- |
| Barra isolata oppure graffa finale assente | Errore lessicale nel primo caso, sintattico nel secondo. Indica la posizione. |
| Estremo futuro o ramo logico al posto di un intero | Errore statico di visibilità o di tipo, anche nel ramo escluso. |
| Corpo zero con garanzia esatta | Contratto violato. Ripeti il controesempio sul corpo. Se deriva soltanto da una firma debole, indica l’ipotesi da rafforzare. |
| Nessuna coppia ammessa | Dominio vuoto. Mostra i requisiti incompatibili. |
| Lettura priva di permesso o di inizializzazione | Violazione delle risorse. Indica origine e accesso. |
| Riga esterna `5 6` | Dato invalido. Segnala lotto e riga prima di pubblicare i risultati. |
| Risposta `unknown` o tempo esaurito | Verifica inconclusa. Mantieni aperto l’obbligo. |
| Operazione fuori profilo o troppi percorsi da enumerare | Limite dello strumento. Indica quale capacità manca. |
| Albero interno incoerente o risposta illeggibile | Errore interno o dello strumento esterno. Scarta l’esito e conserva la destinazione precedente. |

## Matrice di tracciabilità

Ogni riga identifica una regola, la fase che la applica e la variazione
che può smentirla. La colonna finale distingue gli esiti riprodotti
sul profilo di `talec` dalle previsioni per R1.

| Caso e fonte | Sorgente o dato | Giudizio e significato | Verifica e collaudo |
| --- | --- | --- | --- |
| A · [Nomi](grammatica.md#intervalli-dipendenti) | `usati` dopo `totale`, poi inverti le dichiarazioni conservando il vincolo | L’estremo deve essere in $\Gamma$. | Osservato con `--verifica` nel [caso anticipa](specifica.md#dalla-firma-ai-dati). Il lettore respinge l’uso anticipato del nome. |
| B · [Aritmetica](algebra.md#conversioni-esplicite-in-r1) | $x=2^{63}-1$, estendi prima o dopo la somma | Ogni operazione deve essere definita sulla propria base. | In R1 si attende $2^{63}$ o il rifiuto. [Due versioni di ritorno](edizione.md#come-migrare-i-sorgenti) distinguono i contesti. |
| C · [Grammatica](grammatica.md#grammatica-differenziale-di-r1) | Identità con e senza `struttura Punto { ascissa: Intero }` | Un solo albero tipato a parità di nomi liberi. | Osservata l’accettazione in entrambi i casi. In R1 [traduci anche le firme](grammatica.md) e confronta gli alberi con e senza `tipologia Punto { struttura { ascissa: Intero64 } }`. |
| D · [Scelta](specifica.md#controllare-anche-il-ramo-escluso) | Nel ramo escluso somma uno al massimo. Poi cambia la guardia. Infine ripristinala e sostituisci la somma con `falso`. | Entrambi i rami hanno lo stesso tipo. Solo quello scelto deve calcolare la somma. | Osservati nell’ordine successo, superamento del limite, errore di tipo. |
| E · [Intervalli](dipendenti.md) | $0\le i<n$ con $n=0$, poi $0\le i\le n$ | Il primo insieme è vuoto, il secondo contiene 0. | In [residuo](../../esempi/residuo.tale) porta il minimo di `usati` a 101. Osservato il rifiuto per dominio vuoto. |
| F · [Nomi dei tipi](tipi.md) | Costruisci un `Costo` dal campo di una `Quota`, poi restituisci direttamente `q` | La dichiarazione determina l’identità nominale. | [Esempi dei tipi](tipi.md#che-cosa-distingue-due-tipi-con-gli-stessi-campi) e [controlli](../../prove/test_tipi.py). |
| G · [Generici](tipi.md#generici-di-r1) | [Identità](../../esempi/lettura.tale) e scambio astratto, poi somma di uno al parametro libero | La specializzazione usa tipi concreti. La derivazione parametrica deve valere usando i soli vincoli dichiarati. | R1 ammette lo scambio e rifiuta la somma senza vincolo. |
| H · [Contratto](specifica.md#che-cosa-ammette-il-solo-intervallo) | `5 2` con `totale - usati`, `0` e `usati - totale` | Sicurezza, intervallo e identità sono obblighi distinti. | Con la garanzia esatta osservi 3 o il rifiuto del corpo costante. L’intervallo da solo esclude già −3. |
| I · [Varianti](tipi.md#raffinamenti-componibili-di-r1) | `Guasto(1)`, poi `Guasto(0)`, quindi `Assente` con zeri, infine esame privo di `Assente` | Il dato attivo soddisfa il raffinamento. L’etichetta sceglie il ramo. | R1 accetta 1 e il caso assente canonico, respinge 0 attivo e l’esame incompleto. Oggi prova [esito](../../esempi/esito.tale). |
| L · [Risorse](permessi.md) | [Viste](../../esempi/viste.tale) su 7, poi lettura senza scrittura, due prestiti esclusivi sovrapposti o vista locale restituita | Servono byte inizializzato, permesso e durata. | Osservato 248. Le prove distinguono i tre rifiuti. [Prestiti](../../prove/test_prestiti.py), [durate](../../prove/test_durate.py) e [65 byte](permessi.md#prova-simbolica-su-65-byte). |
| M · [Nucleo](prove.md) | [Prova di residuo](../../esempi/residuo.prova), peso azzerato, `esempi/esito.tale` | Il profilo stabilisce quali passi il nucleo può ricostruire. | La prova integra passa. Il peso alterato lascia un termine libero. La variante esce dal profilo. |
| N · [Ricorsione](ricorsione.md) | [Trasferisci](../../esempi/trasferisci.tale) su `2 7`, poi misura costante | L’origine scende da 2 a 1 a 0. Una misura costante impedisce di giustificare la chiamata. | Osservati 9 e il rifiuto della misura costante. [Prova della misura](../../prove/test_ricorsione.py). |
| O · [Traduzione](catena.md) | `5 2`, poi aggiungi `5 6` | L’osservazione comprende anche l’assenza di risultati parziali. | [Confronto eseguito](#dal-sorgente-al-processo) e [istruzioni alterate](../../prove/test_riscontro.py). |

### Dalla tipologia alle operazioni

**Criteri di conformità R1.** Scegli una riga e prepara un modulo
con le [dichiarazioni](tipologia.md) necessarie. Conserva l’albero,
i nomi risolti, il dominio e gli obblighi residui. Se il lettore
scarta tutte le istanze sulla prima parola, registra l’assenza del costrutto
nel profilo provato. Per verificare una regola successiva serve una lettura
riuscita sino a quella regola.

| Fase | Caso ammesso | Variazione ed esito atteso |
| --- | --- | --- |
| Lettura | `tipologia Unità { struttura {} }` | Togli `struttura {}`. Manca la rappresentazione. |
| Identità | Costruisci un `Byte` con il campo intero di un altro prodotto. | Passa direttamente il prodotto. Il tipo nominale è diverso. |
| Formazione | `Indice(0)` è ben formato. | `Indice(-1)` viola il dominio del parametro. |
| Costruzione | `Taglio(0) { valore: 0 }` | La costruzione `Indice(0) { valore: 0 }` richiede $0<0$. |
| Generalità | Dall’ordine degli estremi deduci che la differenza è non negativa. | Sostituisci `>=` con `>` nella garanzia esterna. La coppia (3,3) la confuta. |
| Chiamata | Su $[3,8]$ puoi spostare il minimo a 8. | A 9 fallisce la precondizione della funzione. |
| Ritorno | Per $[3,3]$ la cardinalità è uno. | Ometti `+ 1` nel corpo. Il naturale zero è valido e viola la garanzia. |
| Memoria per elementi | Leggi 42 dopo la scrittura in `spazio[Byte](1)`. | Togli la scrittura. La posizione è viva e priva di elemento. |

Esegui il seguente modello Python dalla radice con gli `assert` attivi.
Per gli intervalli esplora una finestra intorno allo zero e poi il confine
della parola con segno. Per [`Opzione[Byte]`](tipologia.md) prova tutti
i codici di nove bit. La codifica del modello usa 0 per l’assenza e
$x+1$ per il byte $x$. L’assenza si decodifica in `None`.

```python
def cardinalità(a, b):
    assert a <= b
    return b - a + 1

def sposta(estremi, minimo):
    a, b = estremi
    assert a <= b and minimo <= b
    return minimo, b

def indice(i, n):
    return 0 <= i < n

def taglio(i, n):
    return 0 <= i <= n

def byte(x):
    return 0 <= x <= 255

def decodifica(codice):
    if codice == 0:
        return None
    if byte(codice - 1):
        return codice - 1
    raise ValueError(codice)

assert [x for x in range(-1, 257) if byte(x)] == list(range(256))
codici = {0} | {1 + x for x in range(256)}
assert decodifica(0) is None
for x in range(256):
    assert decodifica(x + 1) == x
for codice in range(257, 512):
    try:
        decodifica(codice)
    except ValueError as errore:
        assert errore.args == (codice,)
    else:
        raise AssertionError(codice)
assert len(codici) == 257 and max(codici).bit_length() == 9
for n in range(11):
    posizioni = range(-1, n + 2)
    assert sum(indice(i, n) for i in posizioni) == n
    assert sum(taglio(i, n) for i in posizioni) == n + 1
    assert taglio(n, n) and not indice(n, n)

casi = 0
for b in range(-4, 5):
    for a in range(-4, b + 1):
        assert cardinalità(a, b) == len(range(a, b + 1))
        for m in range(-4, b + 1):
            nuovo = sposta((a, b), m)
            assert cardinalità(*nuovo) == cardinalità(a, b) + a - m
            for n in range(-4, b + 1):
                assert sposta(nuovo, n) == sposta((a, b), n)
                casi += 1
assert casi == 2025
assert cardinalità(0, 2**63 - 1) == 2**63
```

Il totale di 2 025 confronti fra composizioni si ottiene sommando i cubi da 1 a 9. Per ciascun massimo
hai lo stesso numero di scelte indipendenti per il minimo e per i due
spostamenti. Se sostituisci `<=` con `<` nel requisito del taglio,
già il caso zero smentisce il conteggio. Se togli l’unità nel calcolo
della cardinalità, il primo intervallo ha un solo elemento e dà zero.

### Come cambiare una sola premessa

Per il caso **H** usa una copia di `residuo.tale`. Sostituisci il corpo
con zero e togli la garanzia esplicita. La verifica riesce. Ripristina la
garanzia e la verifica fallisce. Con la sottrazione invertita conserva
il solo intervallo e calcola a mano la risposta alla coppia `5 2`. Il risultato −3
non soddisfa il minimo dichiarato. Così puoi confrontare anche un rifiuto
che il compilatore attribuisce alla garanzia implicita.

Per il caso **I** esamina i valori di
[`Risposta[Intero64]`](tipi.md#raffinamenti-componibili-di-r1) nel formato binario R1 a parole fisse.
La costruzione di `Guasto(0)` deve fallire nel sorgente. Ricevendo
`1 0 0` dal canale devi invece indicare l’errore nel dato esterno.
La terna `2 0 0` rappresenta `Assente`. Togliendo il caso `Assente`
il programma deve fallire al controllo dei rami, anche se lo provi soltanto
con `1 0 1`.

Per il caso **N** cambia soltanto la riga della misura di `trasferisci`
in `diminuisce { 1 }`. Il passaggio da `2 7` a `1 8` conserva la somma
ma richiede di provare $1<1$. Se la prova passa, il controllore ha usato
la garanzia del figlio prima di dimostrare la discesa o ha perso l’obbligo.
Segui [l’induzione sulle chiamate](chiamate-pure.md) per localizzare il passo.

### Che cosa deve conservare un lettore R1

**Proposta R1.** Costruisci l’albero di `residuo` nella grafia della specifica
e quello ottenuto [migrando l’esempio](edizione.md#come-migrare-i-sorgenti).
Togli dal confronto gli spazi, i commenti e le posizioni nel file. Attribuisci
ai parametri i numeri 0 e 1 nell’ordine della firma. Il nome `risultato`
ha un legame proprio. Confronta i due alberi su questi cinque punti.

| Posizione | Forma che deve sopravvivere alla lettura |
| --- | --- |
| Primo ingresso | Base a 64 bit con estremi costanti 0 e 100. |
| Secondo ingresso | Stessa base, estremo inferiore 0 e superiore riferito al parametro 0. |
| Ritorno | Stessa base, limite da 0 al parametro 0. |
| Corpo | Sottrazione a 64 bit del parametro 1 dal parametro 0. |
| Garanzia | Uguaglianza sugli interi matematici fra la somma del risultato e del parametro 1 e il parametro 0. |

Scambia i figli della sottrazione in un solo albero. Il confronto deve
segnalare per primo l’operando sinistro. Ora scambiali in entrambi. Gli
alberi tornano uguali ma il programma fallisce sul limite inferiore.
L’esperimento spiega perché al confronto strutturale segue la derivazione
degli obblighi.

### Ripetere i collaudi

Esegui ora i programmi richiamati nella tabella. Nella riga di
`esito` il secondo numero indica se il sensore è acceso.

```sh
printf '5 2\n' | ./talec esempi/residuo.tale
printf '0 1\n0 0\n' | ./talec esempi/esito.tale
printf '48\n57\n58\n' | ./talec esempi/lettura.tale
printf '2 7\n' | ./talec esempi/trasferisci.tale
printf '7\n' | ./talec esempi/viste.tale
python3 -B -m unittest prove.test_grammatica prove.test_tipi prove.test_raffinamenti prove.test_ricorsione
python3 -B -m unittest prove.test_prestiti prove.test_durate prove.test_effetti_viste
python3 -B -m unittest prove.test_nucleo prove.test_riscontro prove.test_dimostrazioni
```

Confronta l’uscita di ogni programma con i dati seguenti.

| Programma | Risultati nell’ordine di lettura | Quale aspetto controlli |
| --- | --- | --- |
| `residuo` | `3` | I due parametri conservano l’ordine della firma. |
| `esito` | `0 0`, `1 0` | L’etichetta distingue la misura zero dal sensore spento. |
| `lettura` | `0`, `9`, `-1` | Il codice 58 segue quello del nove e indica un altro carattere. |
| `trasferisci` | `9` | Il passaggio conserva la somma fino al caso base. |
| `viste` | `248` | La scrittura usa il valore letto prima di chiudere il prestito. |

Il [controllo del manuale](sviluppo.md#comporre-il-manuale)
esegue anche le varianti con diagnosi prescritta. I collaudi di R1 restano da eseguire quando sarà disponibile un lettore
per le nuove forme.
