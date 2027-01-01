<!-- SPDX-License-Identifier: Apache-2.0 -->

# Algebra di TALE

Aggiungi un’unità a 9 223 372 036 854 775 807. Il risultato matematico è
9 223 372 036 854 775 808. Puoi usarlo in TALE? Per rispondere, guarda il tipo
con cui esegui l’addizione.

Nell’edizione 0.1.0, `Intero` comprende tutti gli interi matematici.
`Intero64` comprende quelli rappresentabili con segno su 64 bit.
Il numero da cui siamo partiti è $2^{63}-1$, il massimo di `Intero64`.
Il successivo, $2^{63}$, appartiene a `Intero`. Per dimostrare che appartiene
anche a `Intero64` dovresti dimostrare $2^{63}<2^{63}$, che è falso.

Seguiremo questa stessa somma nelle [tre firme](#tre-firme-per-il-successivo).
Vedremo quali ipotesi servono in ciascuna firma e come cambia la dimostrazione
quando si restringono gli ingressi oppure il risultato.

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

Sia $A$ l’insieme dei dati espliciti, $B$ quello dei risultati e $\Sigma$
lo stato osservabile oltre lo spazio di calcolo. Sia $E$ l’insieme degli
eventi osservabili. Una traccia è una parola di $E^*$, con parola vuota
$\varepsilon$ e concatenazione in ordine temporale. Registriamo anche le
interazioni di ingresso e le modifiche intermedie osservabili. Le scritture
private scompaiono nella proiezione della [traccia degli accessi](chiamate-viste.md)
sulle osservazioni pubbliche.

Per ogni coppia ammessa $(a,s)$ indichiamo con $\mathcal C_f(a,s)$
l’insieme degli esiti osservabili $(v,s',t)$ su tutte le esecuzioni
consentite. Nel frammento di correttezza totale ogni esecuzione deve
terminare in sicurezza e tale insieme deve essere abitato. In presenza
di un ambiente, il contratto esplicita le ipotesi necessarie alla risposta
dell’ambiente. Un errore restituito come dato appartiene al tipo di esito.

Una **funzione pura** ammette una funzione matematica $F:D\to B$ sul
dominio $D$ degli argomenti ammessi, tale che per ogni coppia ammessa

$$
\mathcal C_f(a,s)=\{(F(a),s,\varepsilon)\}.
$$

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

Siano $f$ e $g$ due funzioni. Indichiamo con $g\circ f$ il calcolo che
consegna a $g$ il valore prodotto da $f$. Ogni esito ammesso di $f$ deve
soddisfare il requisito di $g$ nello stato raggiunto. Definiamo

$$
\mathcal C_{g\circ f}(a,s)=
\{(w,s_2,tu)\mid (v,s_1,t)\in\mathcal C_f(a,s),
\ (w,s_2,u)\in\mathcal C_g(v,s_1)\}.
$$

**Proposizione.** La composizione è associativa sui percorsi per i quali
le chiamate sono ammesse. La funzione identità pura è elemento neutro.
Due funzioni pure componibili danno una funzione pura.

**Dimostrazione.** Sviluppando i due raggruppamenti di tre chiamate
si quantifica sulle stesse coppie intermedie di valore e stato, nello
stesso ordine. Per tre tracce $t,u,r$ si ha $(tu)r=t(ur)$ per associatività
della concatenazione. L’identità restituisce il dato, conserva lo stato e
aggiunge la parola vuota, neutra da entrambi i lati. Per due funzioni pure
sostituiamo le rispettive definizioni nella formula. L’unico esito è
$(G(F(a)),s,\varepsilon)$ poiché $\varepsilon\varepsilon=\varepsilon$.
La terminazione segue componendo le due valutazioni finite. $\square$

**Corollario di sostituzione.** Per dati già valutati, due chiamate pure
alla stessa funzione sullo stesso argomento ammesso possono condividere il
risultato. Infatti entrambe restituiscono $F(a)$ e lasciano intatti stato
e traccia, anche se fra le due chiamate cambia una cella estranea ai dati.
Restano da giustificare la valutazione degli argomenti e gli eventuali
vincoli sulle risorse.

Riprendiamo la stampante. Se ogni invocazione produce l’evento $p$,
due chiamate producono $pp$ e una sola produce $p$. Le lunghezze 2 e 1
sono diverse anche se il valore restituito e lo stato finale del programma
coincidono. La sostituzione è dunque falsa per questa funzione applicativa.
Il [teorema sulle chiamate pure](chiamate-pure.md) giustifica l’esistenza
del risultato per il frammento scalare. Il [teorema sulle viste](chiamate-viste.md)
tratta gli effetti sulla memoria del chiamante. Per un dispositivo serve
inoltre una relazione che ne specifichi le risposte ammesse.

## Sottoinsiemi e inclusioni

Per un predicato definito $P$ su un tipo $A$ scriviamo
$A[P]=\{x\in A\mid P(x)\}$. Per una larghezza matematica $k\ge1$ poniamo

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

Quindi $\operatorname{Indice}(0)=\varnothing$ e
$\operatorname{Taglio}(0)=\{0\}$. In un file vuoto puoi ancora posizionare il cursore prima del primo byte.
Se tenti di leggere in quella posizione, però, manca il byte da restituire.
Questo è il motivo per cui l’insieme dei tagli contiene zero anche quando
l’insieme degli indici è vuoto. Per escludere un dominio
pubblico vuoto si esige separatamente un testimone dell’intera firma.

L’inclusione $\iota:I_{64}\hookrightarrow\mathbb Z$ manda $x$ in $x$.
È totale, iniettiva e conserva e riflette l’ordine. La restrizione
$\pi_{64}:\mathbb Z\rightharpoonup I_{64}$ è definita esattamente quando
$x\in I_{64}$ e allora restituisce $x$. Ne seguono le leggi

$$
\pi_{64}(\iota(x))=x,\qquad
\iota(\pi_{64}(z))=z\quad\text{per }z\in I_{64}.
$$

Per restringere un valore in un contesto $\Gamma$ sul percorso $C$
si dimostra $\Gamma\land C\models -2^{63}\le z<2^{63}$.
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

Quando $D=\mathbb Z$, la funzione $\pi_D$ restituisce sempre l’intero che riceve. Per $D=I_{64}$
usiamo la restrizione appena definita. Data un’operazione matematica
$\omega$ su interi, la corrispondente operazione eseguibile sulla base $D$
è la funzione parziale

$$
\omega_D(x_1,\ldots,x_n)=\pi_D(\omega(x_1,\ldots,x_n)).
$$

Per opposto, somma, differenza e prodotto la base pura garantisce la
totalità. La base limitata richiede la prova di appartenenza a ogni
passo eseguito. Posto $M=2^{63}-1$, abbiamo $M,1\in I_{64}$ e
$M+1\notin I_{64}$. Quindi $I_{64}$ è un sottoinsieme totalmente ordinato di
$\mathbb Z$ e la mancata chiusura della somma esclude che sia un
sottoanello. Anche $-(-2^{63})$ e $2^{62}\cdot 2$ escono dal supporto.

Per capire quale controllo applicare, parti dall’operazione più interna.
Il tipo del parametro che riceverà il risultato finale, da solo, non basta
per stabilire quale addizione venga eseguita dentro le parentesi. Le regole
seguenti precisano come ricavare la base aritmetica di ogni operazione nella
specifica 0.1.0.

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
3. Un calcolo formato da soli letterali riceve la base attesa dalla
   dichiarazione o dal risultato, propagata agli operandi. Una scelta
   trasmette la base attesa ai due rami. Il controllo di sicurezza usa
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

Per esempio, con $x$ di base `Intero64` e $y$ di base `Intero`, la somma
$x+y$ ha base pura. In $(x+1)+y$ la prima somma richiede $x<M$ anche se
$y=-1$. Per calcolare tutto in $\mathbb Z$ basta chiamare una funzione
il cui parametro abbia base `Intero` e svolgere la somma nel suo corpo.

## Tre firme per il successivo

Consideriamo tre funzioni private dello stesso modulo. La prima fissa il
calcolo puro, la seconda lo usa su un dominio finito e la terza limita anche
il risultato.

```text
funzione successivo(x: Intero) restituisce Intero
    garantisce { risultato == x + 1 }
{ x + 1 }

funzione estendi(x: Intero64) restituisce Intero
    garantisce { risultato == x + 1 }
{ successivo(x) }

funzione successivo_limitato(x: Intero64) restituisce Intero64
    richiede { x < 9223372036854775807 }
    garantisce { risultato == x + 1 }
{ x + 1 }
```

In `successivo`, $x+1\in\mathbb Z$ per chiusura. In `estendi`,
l’inclusione avviene al passaggio dell’argomento a `successivo`. Per
$x=M$ entrambe restituiscono $2^{63}$. Se sostituiamo il corpo di
`estendi` con `{ x + 1 }`, la somma ha base `Intero64` e il dato $M$ impedisce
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
\Gamma\vdash A\subseteq B
&\iff \forall\rho\models\Gamma.\ \forall x\in A(\rho),\ x\in B(\rho),\\
\Gamma\vdash A\equiv B
&\iff \operatorname{base}(A)=\operatorname{base}(B)
\land\Gamma\vdash A\subseteq B
\land\Gamma\vdash B\subseteq A.
\end{aligned}
$$

Qui $A,B$ sono raffinamenti interi con estremi definiti. L’inclusione
autorizza il passaggio del valore già ottenuto. L’equivalenza conserva
anche la scelta delle operazioni durante la sostituzione del tipo in
un’espressione. Per transitività dell’inclusione e dell’uguaglianza
delle basi, l’equivalenza è transitiva. Riflessività e simmetria seguono
direttamente dalla definizione.

## Teorema di trasferimento

Consideriamo espressioni pure con variabili, letterali, operazioni
aritmetiche, confronti e scelte. Indichiamo con $E(e,\rho)$ il valore
matematico dopo l’inclusione in $\mathbb Z$ e con $S(e,\rho)$ la condizione
che ogni passaggio eseguito sia definito. Per variabili e letterali del
tipo dichiarato $S$ vale. Per un’operazione di base $D$ richiediamo

$$
S(\omega_D(\bar e),\rho)
\iff
\left(\bigwedge_i S(e_i,\rho)\right)
\land \omega(E(e_1,\rho),\ldots,E(e_n,\rho))\in D.
$$

Per un confronto basta la sicurezza degli operandi. Per la scelta $s(q,u,v)$
richiediamo $S(q,\rho)$ e la sicurezza di $u$ se $E(q,\rho)$ è vero,
di $v$ altrimenti.

**Teorema.** Su ogni ambiente ben tipato, il calcolo termina con un valore
senza errori se e solo se $S(e,\rho)$. In tal caso il valore incluso nel
dominio matematico coincide con $E(e,\rho)$.

**Dimostrazione.** Per induzione sulla struttura. Le foglie danno i valori
dell’ambiente o le costanti. Se un’operazione termina con successo,
ciascun operando ha avuto successo e l’ultima restrizione è definita.
Per induzione gli operandi hanno i valori matematici e per definizione
della restrizione il risultato appartiene a $D$ e conserva il valore.
Viceversa, da $S$ otteniamo per induzione i valori degli operandi e
dall’ultima appartenenza la definizione della restrizione. Per un confronto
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

La somma delle parole con riporto finale scartato realizza la somma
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
