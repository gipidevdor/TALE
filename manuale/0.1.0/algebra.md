<!-- SPDX-License-Identifier: Apache-2.0 -->

# Algebra di TALE

Aggiungi un’unità a 9 223 372 036 854 775 807. Il risultato matematico è
9 223 372 036 854 775 808. Puoi usarlo in TALE? Per rispondere, guarda il tipo
con cui esegui l’addizione.

La [specifica della 0.1.0](specifica.md#valori-e-rappresentazioni-nella-0-1-0)
distingue il dominio di `Intero` da quello di `Intero64`. Il primo contiene
sia il numero di partenza sia il suo successivo. Il secondo esige che ogni
valore sia strettamente minore di $2^{63}$. La somma vale proprio $2^{63}$ e quindi cade fuori dal secondo dominio.

Seguiremo questa stessa somma nelle [tre firme](#tre-firme-per-il-successivo).
Vedremo quali ipotesi servono in ciascuna firma e come cambia la dimostrazione
quando si restringono gli ingressi oppure il risultato.

## L’algebra di una tipologia

Riprendi i sei ripiani [numerati dal 3 all’8](tipologia.md).
Per descriverli bastano due interi in ordine crescente o uguali. Per
contarli restituisci un naturale. La firma dell’operazione collega quindi
due supporti che il compilatore deve distinguere.

**Definizione.** Fissa un insieme $S$ di tipi. Una **firma algebrica**
assegna a ciascun simbolo di operazione una lista finita di tipi d’ingresso
e un tipo d’uscita, tutti in $S$. Scriviamo $\omega:(A_1,\ldots,A_k)\to B$.
L’interpretazione associa a ciascun tipo $A$ il supporto $|A|$ e a ogni
simbolo puro una funzione

$$
\omega^{\mathcal A}:D_\omega\longrightarrow |B|,\qquad
D_\omega\subseteq |A_1|\times\cdots\times |A_k|.
$$

L’operazione è totale quando il dominio coincide con il prodotto. Altrimenti
è parziale. Se $k=0$ il prodotto contiene la sola tupla vuota. Una costante
totale di tipo $B$ seleziona perciò un elemento di $|B|$. Un’espressione
`Unità {}` fa proprio questa scelta. Per `Vuoto` manca ogni scelta possibile.

**Proposta R1.** La [tipologia](tipologia.md) fornisce l’identità e la
descrizione dei dati. Il costruttore introduce un elemento, la proiezione
o l’esame lo osserva, la funzione associata ne calcola un altro. Il contratto
distingue gli argomenti sui quali deve funzionare e ciò che puoi pretendere
dal risultato. Un predicato totale di arità $k$ si interpreta come una
relazione sul prodotto dei loro supporti, oppure come la sua funzione
caratteristica a valori logici.

Nel caso di `Intervallo`, chiama $I$ l’insieme delle coppie di interi $(a,b)$
con $a\le b$. Identifica ogni istanza con il proprio modello e usa
$a$ per il minimo e $b$ per il massimo. Le due operazioni della
[dichiarazione completa](tipologia.md) danno

$$
\begin{aligned}
c &: I\to\mathbb N, & c(a,b)&=b-a+1,\\
D_s &= \{((a,b),m)\in I\times\mathbb Z\mid m\le b\},&
s((a,b),m)&=(m,b).
\end{aligned}
$$

Qui $c$ è totale su $I$. Per $s$ la coppia restituita appartiene a $I$
esattamente quando $m\le b$. Per $m,n\le b$ valgono le due leggi

$$
s(s((a,b),m),n)=s((a,b),n),\qquad
c(s((a,b),m))=c(a,b)+a-m.
$$

**Dimostrazione.** Il primo spostamento conserva $b$, dunque la seconda
chiamata richiede proprio $n\le b$. Entrambi i membri costruiscono $(n,b)$.
Per la seconda legge, $b-m+1=(b-a+1)+a-m$. L’uguaglianza si calcola in
$\mathbb Z$ dopo aver proiettato il campo `valore`. Se imponi un risultato naturale alla sottrazione
prima di sommare $a$, la sola ipotesi $m\le b$ non basta. Con $a=b=m=3$ avresti
$1-3$ come primo risultato. L’ordine in cui usi una legge cambia gli
obblighi della sua traduzione.

### Compatibilità delle operazioni

Supponi di poter rappresentare lo stesso elemento in più modi.
Chiama $\sim$ l’equivalenza componente per componente sugli ingressi e
$\approx_B$ quella sui risultati. Per pubblicare un’operazione pura $f$
sulle classi devi provare entrambe le condizioni

$$
\begin{aligned}
x\sim y &\ \Longrightarrow\ (x\in D_f\iff y\in D_f),\\
x\sim y\ \land\ x\in D_f &\ \Longrightarrow\ f(x)\approx_B f(y).
\end{aligned}
$$

**Teorema.** Queste condizioni sono necessarie e sufficienti perché esista
un’unica operazione parziale sulle classi con dominio esattamente l’immagine
di $D_f$, che su ogni rappresentante abbia lo stesso dominio di definizione
e il risultato $[f(x)]$ quando definita.

**Dimostrazione.** Per necessità, $x$ e $y$ indicano la stessa classe.
L’appartenenza al dominio e l’unico risultato dipendono da questa classe.
Per sufficienza, considera una classe che incontra $D_f$. La prima
condizione porta tutti i suoi rappresentanti nel dominio. Per la seconda
l’insieme delle classi dei risultati ha un solo elemento. Associa questo
elemento alla classe d’ingresso. La definizione assegna a ogni ingresso
ammesso l’unica uscita richiesta. Non serve scegliere simultaneamente
un rappresentante per tutte le classi.

Prova prima con l’inverso dei [razionali](libreria.md#razionale). Le coppie
$(1,2)$ e $(2,4)$ ammettono entrambe l’inverso e producono rispettivamente
$(2,1)$ e $(4,2)$. Ora cambia soltanto la condizione d’ingresso imponendo
che il numeratore sia dispari. Il primo rappresentante passa e il secondo
fallisce. Il requisito ha già perso il suo significato sui razionali,
anche se la formula del risultato è rimasta la stessa.

### Come verificare una legge in un programma

Fissa le ipotesi $H$ e chiama $D_e$ il dominio di definizione del termine
$e$, inclusi i calcoli intermedi effettivamente richiesti. Per sostituire
un termine puro $e$ con $u$ su tutti gli ingressi ammessi dal contratto
prova che entrambi sono definiti sotto $H$ e che i due risultati sono
uguali nel tipo di arrivo. Per un’identità di funzioni parziali confronta
prima i domini sotto $H$, poi i risultati sul dominio comune.
L’accordo sul solo insieme in cui entrambe le formule riescono lascia
aperta la possibilità che una delle due permetta più ingressi dell’altra.

Prendi `Byte`. La proiezione nel campo intero seguita dalla ricostruzione
restituisce il byte iniziale per l’uguaglianza dei campi. Nell’altro verso
parti da un intero. La costruzione seguita dalla proiezione restituisce
lo stesso intero sul dominio $0\le x\le255$. Con $x=256$ solo l’identità
intera resta definita. Questa differenza interessa chi vuole eliminare
un controllo nel compilatore e chi progetta la
[conversione di libreria](libreria.md#bit-e-byte).

## Il tipo puro Intero

Chiamiamo **supporto** di un tipo l’insieme dei suoi valori. Il supporto di
`Intero` è $\mathbb Z$, l’insieme degli interi matematici. Per descriverne l’algebra indichiamo, accanto all’insieme,
le costanti, le operazioni e la relazione d’ordine che useremo nei calcoli.
Otteniamo così la struttura

$$
\mathcal Z=(\mathbb Z,0,1,+,-,\cdot,\le).
$$

Qui $-$ è l’opposto e $x-y$ abbrevia $x+(-y)$. Per ogni $x,y,z$ del
supporto valgono le leggi seguenti.

| Struttura | Leggi |
| --- | --- |
| Gruppo abeliano additivo | $(x+y)+z=x+(y+z)$, $x+y=y+x$, $x+0=x$, $x+(-x)=0$ |
| Prodotto commutativo con unità | $(xy)z=x(yz)$, $xy=yx$, $x1=x$ |
| Distributività | $x(y+z)=xy+xz$ |
| Ordine totale | Riflessività, antisimmetria, transitività e confrontabilità |
| Compatibilità | Se $x\le y$ allora $x+z\le y+z$. Se inoltre $0\le z$ allora $xz\le yz$. |

Fissiamo $0<1$. Ogni elemento è una somma finita di unità oppure
l’opposto di una tale somma. La somma vuota vale zero. Questa clausola
di generazione esclude, per esempio, il campo ordinato dei razionali.
Con queste leggi ogni interpretazione è isomorfa a $\mathbb Z$.

**Dimostrazione.** Mandiamo $n\ge0$ nella somma di $n$ unità e $-n$
nell’opposto di quella somma. Le due definizioni concordano in zero.
Per induzione sul numero di addendi la mappa conserva la somma sui
naturali. La cancellazione estende l’uguaglianza ai segni misti. La
distributività dà la conservazione del prodotto espandendo il secondo
fattore in unità e usando $x(-y)=-(xy)$, che segue da
$xy+x(-y)=x0=0$. Ogni passo di un’unità cresce strettamente per
compatibilità dell’ordine e cancellazione. La mappa è quindi iniettiva
e riflette l’ordine. La generazione dà la suriettività. Ogni mappa che
conserva zero, unità, somma e opposto deve avere proprio questi valori.
L’isomorfismo è unico. $\square$

Supponi che una [cella](chiamate-viste.md) contenga 17. Leggi il byte e
conservane una copia in una variabile intera. Se qualcuno scrive 25 nella
cella, quanto vale la copia? Vale ancora 17. La lettura dipendeva dal contenuto
della memoria nell’istante dell’accesso. Il numero che hai ottenuto è invece
un **valore puro**. Per confrontarlo con un altro intero basta conoscere
i due numeri.

## Funzioni pure e funzioni applicative

Due funzioni ricevono 7 e restituiscono 8. La prima calcola il successivo.
La seconda calcola lo stesso valore e lo invia a una stampante. Se usiamo
il risultato due volte, possiamo calcolarlo una volta sola? Per rispondere
dobbiamo sapere se il contratto richiede anche due stampe.

### Il confine del calcolo

Chiamiamo **spazio di calcolo** di un’invocazione l’insieme dei valori
ricevuti per copia, dei legami e delle risorse private che la chiamata
può usare e poi abbandonare senza renderli accessibili ad altri. Al ritorno della chiamata il risultato
raggiunge il chiamante attraverso il canale previsto dalla firma.
Una vista che lascia un prestito attivo trasferisce anche un diritto.
Quel diritto fa parte dello stato osservabile dal chiamante.

Fissiamo il sistema di cui parliamo e la sua interfaccia. Oltre al risultato
distinguiamo due sedi degli **effetti osservabili**.

| Sede | Esempio | Che cosa deve conservare il contratto |
| --- | --- | --- |
| Resto del sistema | Aggiornare un byte del chiamante o restituire una vista esclusiva | Contenuto, origine e diritti che il chiamante ritrova |
| Ambiente esterno | Ricevere un dato da un dispositivo o inviare una pagina alla stampante | Interazioni ammesse e loro ordine |

Una chiamata può interessare entrambe le sedi. Se il sistema è il programma,
il suo archivio privato su un dispositivo richiede un’interazione esterna.
Se il sistema comprende anche il dispositivo, la stessa operazione può
essere descritta come un cambiamento interno al sistema. In entrambi i
casi resta fuori dallo spazio privato dell’invocazione. Il contratto fissa
il confine prima di classificare la funzione.

### Definizione di purezza

Fissiamo i supporti $A$ degli argomenti e $B$ dei risultati. Indichiamo con
$\Sigma$ l’insieme degli stati osservabili e con $\sigma$ lo stato corrente.
Sia $E$ l’insieme degli
eventi osservabili. Una traccia è una parola di $E^*$, con parola vuota
$\varepsilon$ e concatenazione in ordine temporale. Registriamo anche le
interazioni di ingresso e le modifiche intermedie osservabili. Le scritture
private scompaiono nella proiezione della [traccia degli accessi](chiamate-viste.md)
sulle osservazioni pubbliche.

Per ogni coppia ammessa $(a,\sigma)$ indichiamo con $\mathcal C_f(a,\sigma)$
l’insieme degli esiti osservabili $(v,\sigma',\tau)$ su tutte le esecuzioni
consentite. Qui $\tau$ è la traccia visibile al chiamante. Nel frammento di
correttezza totale richiediamo almeno un’esecuzione per coppia ammessa e
la terminazione sicura di **ogni** esecuzione. Il contratto indica anche
quali risposte si possono attendere dall’ambiente. Un errore restituito
come dato appartiene al tipo di esito.

Nel frammento di correttezza totale, per ciascun ingresso del dominio
richiediamo almeno uno stato iniziale ammesso. Una **funzione pura**
ammette una funzione matematica $F:D\to B$ sul dominio $D$ degli
argomenti ammessi, tale che per ogni coppia ammessa

$$
\mathcal C_f(a,\sigma)=\{(F(a),\sigma,\varepsilon)\}.
$$

La stessa $F$ deve funzionare per tutti gli stati compatibili con gli
argomenti e i diritti richiesti. La terminazione è essenziale. Se una
scelta dell’ambiente produce un risultato e un’altra genera un’attesa
infinita, il solo insieme dei ritorni finiti nasconde la seconda esecuzione.

L’ammissibilità logica del calcolo puro dipende dai dati espliciti.
Gli eventuali permessi per consegnare quei dati si verificano al confine.
L’unico esito osservabile della chiamata è il valore determinato dai dati.
La funzione può riempire un blocco locale, sommarne i byte e liberarlo.
Occorre provare che nessuna vista del blocco sopravviva e che le operazioni
sul blocco siano sicure. Il tempo e l’occupazione fisica delle risorse
rientrano fra le osservazioni quando il contratto li espone.

Chiamiamo **funzione applicativa** una funzione con effetti. Il suo
contratto deve rendere conto di almeno una dipendenza dallo stato oltre
i dati espliciti, di un cambiamento osservabile o di un’interazione con
l’ambiente. Basta un percorso ammesso che manifesti tale comportamento.
Un permesso di scrittura indica che una modifica è consentita. Per sapere
se quella modifica avvenga serve il comportamento del corpo o una garanzia
che la imponga. Una prova incompleta lascia aperta la classificazione.

Anche una lettura può decidere il caso. Se lo stesso identificatore di
cella dà 3 in uno stato e 5 in un altro, nessuna $F$ sul solo identificatore
può dare entrambi i valori. Se invece il chiamante legge il byte e passa
la copia, la funzione che calcola il successivo della copia è pura.
La lettura appartiene alla valutazione degli argomenti. Questa distinzione
spiega perché si possono avere un corpo puro e un’espressione di chiamata
con effetti.

## Comporre due chiamate

Siano $f$ e $g$ due funzioni con correttezza totale, con lo stesso confine
di osservazione e lo stesso modello di memoria. Indichiamo con $g\circ f$
il calcolo che consegna a $g$ il valore prodotto da $f$. Nel dominio della
composizione includiamo le coppie $(a,\sigma)$ ammesse da $f$ per cui
**ogni** esito $(v,\sigma_1,\tau)$ di $f$ rende ammissibile $(v,\sigma_1)$
per $g$. Le ipotesi sull’ambiente devono valere anche alla ripresa.
Il modello deve registrare nello stato ogni informazione sul passato
necessaria a decidere quali esecuzioni restano possibili. Definiamo

$$
\mathcal C_{g\circ f}(a,\sigma)=
\{(w,\sigma_2,\tau\nu)\mid (v,\sigma_1,\tau)\in\mathcal C_f(a,\sigma),
\ (w,\sigma_2,\nu)\in\mathcal C_g(v,\sigma_1)\}.
$$

**Proposizione.** La composizione è associativa sui percorsi per i quali
le chiamate sono ammesse. L’identità pura ammessa in ogni stato del suo tipo è elemento neutro.
Due funzioni pure componibili danno una funzione pura. Per quest’ultima
tesi supponiamo che l’ammissibilità della seconda dipenda solo dal dato
consegnato e che gli eventuali permessi di consegna siano disponibili in
ciascuno degli stati raggiunti.

**Dimostrazione.** Sviluppando i due raggruppamenti di tre chiamate
si impongono gli stessi requisiti. Il primo deve valere all’ingresso, il
secondo per ogni uscita della prima chiamata e il terzo per ogni uscita
della seconda da ciascuno degli stati raggiunti. In entrambi i casi
si quantifica sulle stesse coppie intermedie di valore e stato, nello
stesso ordine. Per tre tracce $\tau,\nu,\eta$ si ha $(\tau\nu)\eta=\tau(\nu\eta)$ per associatività
della concatenazione. L’identità restituisce il dato, conserva lo stato e
aggiunge la parola vuota, neutra da entrambi i lati. Per due funzioni pure
sostituiamo le rispettive definizioni nella formula. L’unico esito è
$(G(F(a)),\sigma,\varepsilon)$ poiché $\varepsilon\varepsilon=\varepsilon$.
Ogni esecuzione completa consta della prima valutazione e della seconda,
entrambe finite per ipotesi. La funzione composta termina quindi su ogni
percorso ammesso. $\square$

**Corollario di sostituzione.** Per dati già valutati, due chiamate pure
alla stessa funzione sullo stesso argomento ammesso possono condividere il
risultato. Infatti entrambe restituiscono $F(a)$ e lasciano intatti stato
e traccia, anche se fra le due chiamate cambia una cella estranea ai dati.
La regola vale quando le osservazioni ammesse ignorano il tempo risparmiato
e il valore si può riusare con gli stessi diritti. In ogni caso devi
giustificare la valutazione degli argomenti, preservare la durata dei dati
condivisi e rispettare i limiti sulle risorse.

Se la firma di $f$ ammette 0 e 1 sullo stesso ingresso e $g$ richiede
un valore positivo, osservare una volta il risultato 1 lascia aperto il
caso 0. Per giustificare la composizione mediante le sole firme serve una
promessa più precisa di $f$ oppure un ramo che tratti zero prima di chiamare
$g$. Se il corpo di $f$ restituisce sempre 1, puoi dimostrare la promessa
aggiuntiva direttamente sul corpo.

Riprendiamo la stampante. Se ogni invocazione produce l’evento $p$,
due chiamate producono $pp$ e una sola produce $p$. Le lunghezze 2 e 1
sono diverse anche se il valore restituito e lo stato finale del programma
coincidono. La sostituzione è dunque falsa per questa funzione applicativa.
Il [teorema sulle chiamate pure](chiamate-pure.md) giustifica l’esistenza
del risultato per il frammento scalare. Il [teorema sulle viste](chiamate-viste.md)
tratta gli effetti sulla memoria del chiamante. Per un dispositivo serve
inoltre una relazione che ne specifichi le risposte ammesse.

## Sottoinsiemi e inclusioni

Per un predicato totale $P$ su una base $B$ il raffinamento $B[P]$ ha
supporto $\{x\in S_B\mid P(x)\}$. Qui usiamo anche il nome di una base
numerica per il suo supporto quando scriviamo insiemi. Per una larghezza intera $k\ge1$ poniamo

$$
I_k=\{x\in\mathbb Z\mid -2^{k-1}\le x<2^{k-1}\},
\qquad
U_k=\{x\in\mathbb Z\mid 0\le x<2^k\}.
$$

`Intero64` denota $I_{64}$. Le famiglie $I_k,U_k$ permettono di
descrivere altri limiti senza introdurre una parola della lingua per
ciascun sottoinsieme. Per $1\le j<k$ si ha $I_j\subsetneq I_k\subsetneq \mathbb Z$.
Infatti entrambi gli estremi si allargano e $2^{j-1}$ appartiene
a $I_k$ ma è escluso da $I_j$. Analogamente $U_j\subsetneq U_k$.
Per $k=64$ il numero dei valori è $2^{63}-(-2^{63})=2^{64}$.

Puoi ripetere il conteggio a mano con tre bit. L’intervallo con segno
comprende gli otto interi da −4 a 3. L’intervallo senza segno comprende
gli otto interi da 0 a 7. Il numero di valori è lo stesso, ma se devi
rappresentare −1 o 6 la scelta del dominio diventa decisiva.

Un intervallo con base $A$ ed estremi inclusi ha supporto
$A[a,b]=\{x\in A\mid a\le x\le b\}$. Con estremi dipendenti si fissano
prima i valori dei parametri precedenti. Per $n\in\mathbb N$,

$$
\operatorname{Indice}(n)=\mathbb Z[0,n-1],
\qquad
\operatorname{Taglio}(n)=\mathbb Z[0,n].
$$

In un file vuoto puoi ancora posizionare il cursore prima del primo byte.
Puoi quindi indicare il [taglio zero](dipendenti.md#indice-e-taglio).
Se tenti di leggere in quella posizione, però, manca il byte da restituire.
Per escludere un dominio pubblico vuoto occorre un testimone dell’intera
firma. Nel caso del cursore devi scegliere insieme una lunghezza e una
posizione che rispettino tutti i vincoli.

L’inclusione $\iota:I_{64}\hookrightarrow\mathbb Z$ manda $x$ in $x$.
È totale, iniettiva e conserva e riflette l’ordine. La restrizione
$\pi_{64}:\mathbb Z\rightharpoonup I_{64}$ è definita esattamente quando
$x\in I_{64}$ e allora restituisce $x$. Ne seguono le leggi

$$
\pi_{64}(\iota(x))=x,\qquad
\iota(\pi_{64}(z))=z\quad\text{per }z\in I_{64}.
$$

Per restringere un valore in un contesto $\Gamma$ sul percorso $C$
si dimostra $\Gamma,C\models -2^{63}\le z<2^{63}$.
Leggi la formula tenendo conto del percorso. Le ipotesi in $\Gamma$
valgono già prima di prendere una decisione. La condizione $C$ raccoglie
ciò che hai appreso dalle decisioni che ti hanno condotto fino a quel punto.
Per esempio, se la firma ammette tutti gli `Intero64` e la guardia esclude il
massimo, nel ramo selezionato sai che puoi aggiungere un’unità a $x$.

Un intervallo restringe l’insieme dei valori ammessi e conserva la base
aritmetica dichiarata. Se dichiari `Intero da 0 a 9`, gli argomenti possibili
sono le dieci cifre decimali. L’operazione applicata a ciascuna di esse rimane
quella definita per gli interi matematici. Perciò due intervalli che ammettono gli stessi dati
possono imporre controlli diversi durante il calcolo.

## Operazioni e contesto

Indichiamo con $S_B$ il supporto della base numerica scelta e poniamo
$K=S_B$. Quando $K=\mathbb Z$, la funzione $\pi_K$ restituisce sempre
l’intero che riceve. Per $K=I_{64}$ usiamo la restrizione appena definita.
Data un’operazione matematica totale $\omega$ su interi, la corrispondente
operazione eseguibile sulla base scelta è la funzione parziale

$$
\omega_K:K^n\rightharpoonup K,\qquad
\omega_K(x_1,\ldots,x_n)=\pi_K(\omega(x_1,\ldots,x_n)).
$$

Per opposto, somma, differenza e prodotto la base pura garantisce la
totalità. La base limitata richiede la prova di appartenenza a ogni
passo eseguito. Posto $M=2^{63}-1$, abbiamo $M,1\in I_{64}$ e
$M+1\notin I_{64}$. Quindi $I_{64}$ è un sottoinsieme totalmente ordinato di
$\mathbb Z$ e la mancata chiusura della somma esclude che sia un
sottoanello. Anche $-(-2^{63})$ e $2^{62}\cdot 2$ escono dal supporto.

Per capire quale controllo applicare, parti dall’operazione più interna.
Il tipo del parametro che riceverà il risultato finale, da solo, non basta
per stabilire quale addizione venga eseguita dentro le parentesi. La [specifica](specifica.md#valori-e-rappresentazioni-nella-0-1-0) della
0.1.0 distingue già le due basi. Per rendere univoca la scelta nei casi
annidati usiamo qui la **proposta R1**, riassunta in cinque regole.

1. Un nome conserva la base dichiarata. Un letterale privo di contesto
   ha base `Intero`. In un contesto limitato assume la base richiesta
   se il suo valore con segno vi appartiene. Il segno di un letterale
   fa parte del valore considerato per questa prova. Una negazione
   applicata a un nome è invece un’operazione.
2. Una somma, differenza o moltiplicazione fra operandi della stessa base
   usa quella base. L’opposto conserva la base. Un letterale accanto a
   un operando già tipato ne assume la base se vi appartiene. Se il
   letterale è esterno a quella base, ha base pura. Con basi diverse
   si includono i valori nella base pura prima dell’operazione.
3. Se un solo figlio di un’operazione binaria è formato da soli letterali
   e operazioni aritmetiche, riceve il contesto dall’altro figlio già
   tipato. Se entrambi hanno questa forma, ricevono il contesto atteso
   alla radice dell’operazione. I confronti non danno una base numerica
   attesa. Una scelta trasmette la base attesa ai due rami. Il controllo di sicurezza usa
   la guardia del ramo raggiunto. Un legame locale fissa la base della
   propria espressione prima degli usi.
4. Una destinazione più ampia include il risultato già calcolato.
   Una destinazione più stretta richiede la prova della restrizione.
   Nessuna delle due cambia retroattivamente la base di un’operazione
   già determinata dagli operandi.
5. Nei requisiti valutati all’ingresso e nel corpo valgono le regole
   eseguibili. Nelle garanzie, nelle dimostrazioni e nelle misure si
   includono gli operandi interi in $\mathbb Z$ prima di calcolare.
   I confronti usano l’ordine e l’uguaglianza dei valori inclusi.
   In R1 anche nelle formule `restringi(e)` conserva il vincolo esplicito
   $-2^{63}\le v<2^{63}$ sul valore $v$ dell’argomento nel percorso raggiunto.
   Per esempio, con $x$ di base `Intero64` e $x=M$, il membro sinistro di
   `restringi(estendi(x) + 1) == x + 1` manca del valore richiesto. Con
   $x=M-1$ la restrizione è definita e l’uguaglianza è vera.

Per esempio, con $x$ di base `Intero64` e $y$ di base `Intero`, la somma
$x+y$ ha base pura. In $(x+1)+y$ la prima somma richiede $x<M$ anche se
$y=-1$. Per calcolare tutto in $\mathbb Z$ basta chiamare una funzione
il cui parametro abbia base `Intero` e svolgere la somma nel suo corpo.

## Conversioni esplicite in R1

**Proposta R1.** La [regola di scelta della base](specifica.md#come-si-sceglie-la-base-in-r1)
precisa come trattare i casi annidati. Per esempio, con $x$ di base
`Intero64` e $x=M$, in `x + (1 + 1)` la parentesi riceve la base limitata
dal vicino $x$. Calcola 2 in quella base. La somma esterna fallisce. In
`estendi(x) + (1 + 1)` il vicino ha base matematica e il risultato è $M+2$.
Il segno meno prefisso più vicino al numerale conta nel valore del letterale, anche
se il numerale è racchiuso fra parentesi. L’opposto di un parametro richiede
invece la prova di sicurezza dell’operazione.

La [produzione delle conversioni](grammatica.md#grammatica-differenziale-di-r1)
consente anche di fissare il punto in cui cambia. Usiamo $C$ per le
ipotesi del percorso e $\iota$ per l’inclusione. Nelle regole seguenti
il tipo dell’argomento può avere un raffinamento della base indicata.

| Premesse | Tipo e significato | Obbligo |
| --- | --- | --- |
| `e` ha base `Intero64` | `estendi(e)` ha base `Intero` e valore $\iota(v)$ | Giustificare la valutazione di `e` fino a $v$. |
| `e` ha base `Intero` | `restringi(e)` ha base `Intero64` e valore $\pi_{64}(v)$ | Provare inoltre $\Gamma,C\models -2^{63}\le v<2^{63}$. |

La conversione valuta una sola volta l’argomento e conserva la traccia
che esso produce. Il controllore registra le inclusioni implicite fra basi
diverse e le restrizioni alle destinazioni nel medesimo albero tipato.
Un operando logico dà un errore di tipo. Una restrizione smentita indica
il valore e il limite violato. Se la ricerca resta inconclusa, l’obbligo
rimane aperto. Su una base già coincidente il traduttore può omettere il
passaggio implicito. Una conversione esplicita richiede la base sorgente
indicata in tabella.

Con $x$ di base `Intero64` e $x=M$ confronta queste due espressioni.

| Espressione R1 | Primo nodo aritmetico | Esito |
| --- | --- | --- |
| `estendi(x) + 1` | Somma in $\mathbb Z$ | $2^{63}$ |
| `estendi(x + 1)` | Somma in $I_{64}$ | Il calcolo dell’argomento viola il limite. |

Nel secondo caso il contesto della conversione richiede un operando
limitato. Nella prima riga puoi applicare `restringi` al risultato solo
dopo aver escluso $M$ o aver sottratto uno sulla base matematica.

**Come si usa una garanzia.** Alla chiamata lega a nomi nuovi i valori
degli argomenti dopo le conversioni ai tipi dei parametri. Dimostra i
requisiti su quei valori e introduci un nome nuovo $z$ nella base del
ritorno. Sostituisci simultaneamente i nomi degli argomenti ai parametri
formali e $z$ a `risultato` nelle garanzie e negli estremi di uscita.
Nelle garanzie le operazioni aritmetiche si interpretano in $\mathbb Z$.
Per esempio, se la funzione restituisce un `Intero64` e promette
`risultato == x + 1`, l’istanza per $x=M$ imporrebbe insieme
$z\in I_{64}$ e $z=2^{63}$. Nessun corpo può mantenere questa promessa
su tutto $I_{64}$. Escludere $M$ salva la firma e lascia da provare il
corpo. Al ritorno il chiamante conserva la base dichiarata di $z$. La promessa
astratta sul risultato è quindi `z == x + 1` in aritmetica matematica,
mentre l’istruzione successiva `z + 1` nel corpo del chiamante opera
ancora a 64 bit. Con $x=M-1$ il richiamo è ammesso e restituisce $M$,
ma la seconda somma supererebbe il limite.

**Regola per chi espande le chiamate.** Risolvi i nomi senza catture,
conserva le basi e le conversioni alle frontiere della chiamata e valuta
gli argomenti con lo stesso ordine e la stessa frequenza. Per esempio,
l’espansione della funzione pura `successivo`, definita più avanti, con un
argomento limitato deve
produrre `estendi(x) + 1`. Se si sostituisce il nome direttamente con
`x` e si ridetermina la base, si perde proprio il caso $M$. Nel frammento
puro il [teorema di trasferimento](#teorema-di-trasferimento) giustifica
l’espansione quando entrambe le forme sono sicure e hanno lo stesso valore.
In presenza di effetti servono anche le stesse osservazioni e gli stessi
diritti al ritorno.

### Quali leggi sopravvivono alla restrizione

**Controesempio.** Prendi $M,1,-1$. La somma $(M+1)+(-1)$ è indefinita
sui 64 bit, mentre $M+(1+(-1))$ vale $M$. Una legge di associatività che
promettesse la stessa definitezza sui due lati sarebbe falsa. Dove entrambe
le espressioni sono definite, l’inclusione conserva ciascun intermedio
e l’associatività in $\mathbb Z$ prova l’uguaglianza dei valori.
Per una riscrittura su un programma già verificato basta provare sul
percorso la sicurezza della nuova espressione e l’uguaglianza dei risultati.

## Tre firme per il successivo

Consideriamo tre funzioni private dello stesso modulo. La prima fissa il
calcolo puro, la seconda lo usa su un dominio finito e la terza limita anche
il risultato.

```text
funzione successivo(x: Intero) restituisce Intero
    garantisce { risultato == x + 1 }
{ x + 1 }

funzione successivo_esteso(x: Intero64) restituisce Intero
    garantisce { risultato == x + 1 }
{ successivo(x) }

funzione successivo_limitato(x: Intero64) restituisce Intero64
    richiede { x < 9223372036854775807 }
    garantisce { risultato == x + 1 }
{ x + 1 }
```

In `successivo`, $x+1\in\mathbb Z$ per chiusura. In `successivo_esteso`,
l’inclusione avviene al passaggio dell’argomento a `successivo`. Per
$x=M$ entrambe restituiscono $2^{63}$. Se sostituiamo il corpo di
`successivo_esteso` con `{ x + 1 }`, la somma ha base `Intero64` e il dato $M$ impedisce
di dimostrare la sicurezza del corpo.

In `successivo_limitato`, dal requisito e dal fatto che $x$ sia un intero
ricaviamo $x\le M-1$.
Pertanto $-2^{63}<x+1\le M$. Rimuovendo il requisito, $M$ torna ammesso
e confuta l’obbligo di appartenenza. Per `successivo` invece, dato un
qualunque limite proposto $B\in\mathbb Z$, l’ingresso $B$ dà un risultato
più grande. Nessuna larghezza fissa basta a coprire quella firma.

## Intervalli uguali e operazioni diverse

Poniamo $M=2^{63}-1$. Le firme `Intero da 0 a 9223372036854775807` e
`Intero64 da 0 a 9223372036854775807` ammettono gli stessi argomenti.
Per vedere la differenza, esegui a mano il corpo `{ (x + 1) - 1 }` scegliendo
$x=M$. Con la prima firma, l’addizione dà $2^{63}$ e la sottrazione restituisce
$M$. Con la seconda firma il risultato dell’addizione deve già appartenere
a $I_{64}$. La dimostrazione si ferma prima della sottrazione. Per conservare
quel corpo nella seconda firma occorre escludere $M$ dagli ingressi.
Per precisare la differenza usiamo due giudizi distinti.

$$
\begin{aligned}
\Gamma\models A\subseteq B
&\iff \forall\rho\models\Gamma.\ S_A(\rho)\subseteq S_B(\rho),\\
\Gamma\models A\simeq B
&\iff \operatorname{base}(A)=\operatorname{base}(B)
\land(\Gamma\models A\subseteq B)
\land(\Gamma\models B\subseteq A).
\end{aligned}
$$

Qui $A,B$ sono raffinamenti interi con estremi definiti. L’inclusione
riguarda il supporto dei dati. Per passare un valore già ottenuto serve una
[prova di sottotipaggio](fondamenti.md#quando-due-tipi-si-possono-scambiare)
sulla stessa base oppure una conversione giustificata seguita dalla prova
del vincolo di arrivo. L’equivalenza contestuale conserva anche la base delle operazioni.
Per transitività dell’inclusione e dell’uguaglianza delle basi, l’equivalenza
è transitiva. Riflessività e simmetria seguono direttamente dalla definizione.
Per esempio, sotto $n=3$ gli intervalli $[0,n]$ e $[0,3]$ sulla stessa base
sono equivalenti. Per il [giudizio di sottotipaggio](fondamenti.md#quando-due-tipi-si-possono-scambiare)
occorre una derivazione dell’implicazione nel verso richiesto. Per
l’uguaglianza definizionale $\equiv$ confrontiamo le forme ottenute per
calcolo. L’ipotesi $n=3$ da sola lascia $n$ come parametro in quella forma.

## Teorema di trasferimento

**Modello e ipotesi.** Fissiamo un albero puro già tipato con variabili,
letterali, opposto, somma, differenza, prodotto, conversioni fra basi,
confronti interi e scelte. Ogni conversione, anche implicita, occupa un nodo.
Supponiamo che l’ambiente rispetti il contesto, che le risorse bastino
per valutare questo albero finito e che il calcolo di riferimento usi
interi matematici esatti.

Scriviamo $E(e,\rho)$ per il valore ottenuto sostituendo ogni operazione
limitata con l’operazione matematica e ogni conversione con l’identità.
Per un confronto conserviamo il valore logico. Scriviamo $S(e,\rho)$
per la sicurezza delle operazioni raggiunte. Per una foglia del tipo
dichiarato $S$ vale. Per un’operazione con supporto $K$ chiediamo

$$
S(\omega_K(\bar e),\rho)
\iff
\left(\bigwedge_i S(e_i,\rho)\right)
\land \omega(E(e_1,\rho),\ldots,E(e_n,\rho))\in K.
$$

L’estensione richiede soltanto la sicurezza del figlio. La restrizione
richiede anche $E(e_1,\rho)\in I_{64}$. Per un confronto basta la
sicurezza dei due operandi. Per la scelta $s(q,u,v)$ richiediamo
$S(q,\rho)$ e la sicurezza di $u$ se $E(q,\rho)$ è vero, di $v$ altrimenti.

**Teorema.** Su ogni ambiente ben tipato, il calcolo termina con un valore
senza errori se e solo se $S(e,\rho)$. In tal caso il valore incluso nel
dominio matematico coincide con $E(e,\rho)$.

**Dimostrazione.** Per induzione sulla struttura. Le foglie danno i valori
dell’ambiente o le costanti. Se un’operazione termina con successo,
ciascun operando ha avuto successo e l’ultima restrizione è definita.
Per induzione gli operandi hanno i valori matematici e per definizione
della restrizione il risultato appartiene a $K$ e conserva il valore.
Viceversa, da $S$ otteniamo per induzione i valori degli operandi e
dal controllo di appartenenza ricaviamo che la restrizione è definita.
Nelle conversioni, per induzione, il valore di ingresso coincide con il
valore matematico. L’inclusione lo conserva sempre e la restrizione lo
conserva esattamente quando supera il controllo dei limiti. Per un confronto
l’inclusione conserva e riflette l’ordine. Per una scelta l’induzione sulla
guardia determina lo stesso ramo nei due calcoli. Applichiamo l’induzione
soltanto a quel ramo, in entrambi i versi. $\square$

**Corollario di sostituzione.** Per sostituire $e$ con $e'$ dello stesso
tipo su un dominio dove $S(e,\rho)$ è provata, bastano l’uguaglianza
$E(e,\rho)=E(e',\rho)$ e $S(e',\rho)$ su quel dominio. Il teorema applicato
due volte dà l’uguaglianza dei risultati. Per preservare anche gli errori
su ingressi arbitrari occorre confrontare gli esiti completi.

Ad esempio $x=(x+1)-1$ in $\mathbb Z$. Su $I_{64}$ la riscrittura da
sinistra a destra richiede $x<M$. Nell’altro verso la stessa ipotesi
basta. Con $x=M$ il membro sinistro restituisce $M$ e il destro fallisce
al primo passo. Questo controesempio esclude la sostituzione universale.

## Dall’intero alla parola

Una parola a 64 bit appartiene a $B=\{0,1\}^{64}$. Numeriamo i bit da zero
a partire dal meno significativo. Definiamo

$$
u(b)=\sum_{i=0}^{63}b_i2^i,\qquad
d(b)=u(b)-b_{63}2^{64}.
$$

Per $x\in I_{64}$, $c(x)$ è l’espansione binaria su 64 cifre del resto
di $x$ modulo $2^{64}$. Per $x\ge0$ il bit alto è zero e $u(c(x))=x$.
Per $x<0$ il bit alto è uno e $u(c(x))=x+2^{64}$. In entrambi i casi
$d(c(x))=x$. L’unicità dell’espansione binaria dà anche $c(d(b))=b$.

L’addizione fra parole, scartato il riporto finale, realizza la somma
nel quoziente $\mathbb Z/2^{64}\mathbb Z$. Poiché $M+1$ e $-2^{63}$
hanno lo stesso resto, una parola da sola non distingue i due calcoli.
La prova di appartenenza a $I_{64}$ permette di risalire dal resto
all’unico rappresentante con segno corretto. Per rappresentare tutti gli
elementi di `Intero` occorre consentire una dimensione variabile oppure
dimostrare un limite sufficiente sul dominio del programma. Infatti
qualsiasi numero fisso di bit ammette solo un numero finito di parole.

Le [chiamate pure](chiamate-pure.md) applicano il teorema a ogni passo
del corpo. Le [chiamate con viste](chiamate-viste.md) richiedono anche
la stabilità delle letture. Per collegare queste regole alle istruzioni e
alle prove controllate vedi [Correttezza della catena](correttezza.md).
