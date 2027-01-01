<!-- SPDX-License-Identifier: Apache-2.0 -->

# Tipi dipendenti e intervalli

Hai letto tre elementi su tre. Il cursore può valere 3 perché ha raggiunto
il confine finale. Usando 3 per leggere un altro elemento andresti oltre
la fine. Un tipo che dipende dalla lunghezza permette di distinguere in
anticipo i dati validi per le due operazioni.

In TALE puoi scrivere estremi inclusivi nelle firme scalari e aggiungere
confronti nei [contratti](contratti.md). Vediamo
come derivare le regole che usa questo frammento. Per il passaggio a
sequenze di lunghezza arbitraria e a termini di prova useremo la
[teoria dei tipi proposta](fondamenti.md).

## Indice e taglio

Fissata una lunghezza naturale $n$, definisci due famiglie di insiemi.

$$
\begin{aligned}
\mathrm{Indice}(n) &= \{i\in\mathbb Z\mid 0\leq i<n\},\\
\mathrm{Taglio}(n) &= \{p\in\mathbb Z\mid 0\leq p\leq n\}.
\end{aligned}
$$

Il nome della famiglia indica la regola da applicare. Per esempio,
$\mathrm{Indice}$ stabilisce quali posizioni possiamo leggere al variare
della lunghezza. Quando scegli una lunghezza precisa, ottieni un singolo
insieme di posizioni, detto **fibra** della famiglia in quel punto.
Per $n=3$ la fibra degli indici contiene 0, 1 e 2. La fibra dei tagli
contiene anche 3. Nel disegno ogni lettera occupa un byte e ogni barra
verticale indica dove puoi separare due porzioni della sequenza.

```text
tagli     0     1     2     3
          |  A  |  B  |  C  |
indici       0     1     2
```

Per zero byte il diagramma si riduce a una sola barra. Puoi prendere due
porzioni vuote. Ogni tentativo di leggere il primo byte di una delle due è
fuori limite. Le regole dei [prestiti](memoria.md) usano già questa distinzione
per gli accessi e gli estremi delle viste.

Nelle formule i nomi $\mathrm{Indice}$ e $\mathrm{Taglio}$ servono a parlare
delle due famiglie. Per un taglio a 64 bit, nella notazione della
[specifica](specifica.md#valori-e-rappresentazioni-nella-0-1-0) scrivi
`p: Intero64 da 0 a lunghezza`. Nel profilo eseguibile della 0.1.0 usa
`p: Intero da 0 a lunghezza` per il medesimo dominio.
Per una lettura aggiungi `richiede { p < lunghezza }`. L’espressione
`lunghezza - 1` è un calcolo. La [grammatica](grammatica.md) degli estremi
ammette un numero con segno facoltativo, una costante intera o un parametro
intero precedente. I due vincoli hanno anche effetti diversi sul dominio.
Quando la firma ammette come lunghezza solo zero, il taglio 0 è ammesso. Aggiungendo
la richiesta di lettura non resta alcuna coppia.

**Proposta R1.** In [una famiglia nominale](tipologia.md) la lunghezza
`n` ha tipo `Naturale`. I vincoli usano quindi `n.valore` come estremo.
Confronta `Indice(3) { valore: 2 }` e `Taglio(3) { valore: 2 }`.
Entrambe le costruzioni soddisfano i rispettivi vincoli. Per passare da
un indice `i` al taglio corrispondente scrivi `Taglio(3) { valore: i.valore }`
sotto l’ipotesi `i: Indice(3)`. Ponendo $k$ uguale a `i.valore`,
la prova segue da $0\le k<3$, che implica $0\le k\le 3$.
Nel verso opposto serve escludere l’estremo finale. Il taglio 3 confuta la
conversione incondizionata. Confronta lo stesso calcolo sugli
[alias trasparenti](tipi.md#raffinamenti-componibili-di-r1).

## Tre regole per i raffinamenti disponibili

Fissa la [base numerica della firma](specifica.md#valori-e-rappresentazioni-nella-0-1-0).
Per una base $B$ usa $I=S_B$. Nella grafia della specifica ciò dà
$I=I_{64}$ per `Intero64` e $I=\mathbb Z$ per `Intero`.

Per estremi $a,b\in I$ valutati nello stesso ambiente poniamo

$$
[a,b]=\{x\in I\mid a\leq x\land x\leq b\}.
$$

Il [contesto](fondamenti.md) $\Gamma$ raccoglie i nomi e i vincoli
disponibili. Una formula preceduta da $\Gamma\models$ deve valere su
ogni assegnazione ammessa. Consideriamo un’espressione pura $e$ e
indichiamo con $v$ il suo valore nell’ambiente corrente.

1. **Formazione.** Per scrivere $\Gamma\vdash[a,b]\ \mathrm{tipo}$
   controlla la forma degli estremi e la visibilità di ogni nome. Se due
   valori costanti sono invertiti il lettore rifiuta subito la firma.
   Per limiti variabili dovrai considerare gli ingressi che puoi davvero
   ricevere.
2. **Introduzione.** Per ottenere $\Gamma\vdash e:[a,b]$ dimostra che
   $e$ dà in sicurezza un intero $v$ e che in ogni ambiente ammesso vale
   $a\leq v\land v\leq b$. Nel corpo, per ogni operazione su `Intero64`,
   anche un singolo calcolo intermedio fuori dai 64 bit sul percorso
   eseguito impedisce la conclusione. Nei requisiti eseguibili il controllo copre
   ogni ingresso che raggiunge l’operazione. Le garanzie, le misure e i
   passi di prova usano l’aritmetica di `Intero`.
3. **Uso.** Da $x:[a,b]$ puoi usare $x$ come intero e assumere
   $a\leq x$ e $x\leq b$. Per passarlo a chi richiede $[c,d]$ dimostra
   che ogni valore possibile soddisfa l’altro vincolo. Per esempio, quando passi il numero 3 da un intervallo
   che ammette da 2 a 5 a un altro che ammette da 1 a 6, la parola che contiene
   il 3 rimane identica. Cambia la proprietà che il destinatario può usare.

Un raffinamento di `Intero64` conserva la rappresentazione in una parola.
Gli estremi sui parametri danno requisiti e quelli sul risultato
danno garanzie.

## Dimostrare un’inclusione

Scriviamo $[a,b]<:[c,d]$ quando ogni valore del primo intervallo è
utilizzabile al posto di un valore del secondo sulla stessa base. Per il
giudizio algoritmico applichiamo qui la **proposta R1**. Nell’esempio un
controllore d’intervalli può produrre una derivazione con i due estremi. Scegli un nome $z$ che non compaia nel contesto.
Il quantificatore lo usa per indicare un elemento arbitrario della base. La regola è

$$
\frac{\Gamma\vdash_{\mathrm{prova}}\forall z\in I.\ (a\leq z\land z\leq b)
          \Rightarrow(c\leq z\land z\leq d)}
     {\Gamma\vdash [a,b]<:[c,d]}.
$$

Questa regola distingue la validità nel modello dalla possibilità di
ricontrollare una derivazione. La [regola di raffinamento](fondamenti.md#dati-e-giudizi-della-revisione)
chiede la seconda. Se il controllo riesce e il verificatore è corretto,
allora l’implicazione vale per ogni ambiente. La ricerca inconclusa lascia
aperta la questione. Il ragionamento seguente si svolge nel modello.

Supponi $a\leq b$. Per provare l’inclusione è sufficiente dimostrare entrambe le disuguaglianze
$c\leq a$ e $b\leq d$.
Infatti per ogni $z$ del primo intervallo ottieni
$c\leq a\leq z\leq b\leq d$. Viceversa, se vale l’inclusione, puoi
scegliere come $z$ prima $a$ e poi $b$. Entrambi appartengono al primo
intervallo e devono quindi soddisfare i limiti del secondo. Hai ricavato
le due disuguaglianze necessarie.

Ecco perché l’estremo inferiore è *controvariante* e il superiore
*covariante*. Diminuendo il minimo oppure aumentando il massimo,
allarghi l’insieme dei valori ammessi. Un argomento di tipo $[2,5]$ soddisfa quindi i requisiti
di un parametro di tipo $[1,6]$. Per controllare la direzione opposta,
prova prima 1 e poi 6. Il primo valore è inferiore al minimo richiesto,
il secondo supera il massimo.

Perché abbiamo chiesto che il primo intervallo contenga almeno un elemento?
Per dimostrare che le due disuguaglianze sono necessarie abbiamo usato come
esempi gli estremi del primo intervallo. Il ragionamento funziona solo se
entrambi gli estremi appartengono all’intervallo.

Supponi che, per una particolare scelta dei parametri, l’estremo inferiore
valga 4 e quello superiore 2. Non esiste un intero che sia contemporaneamente maggiore o uguale a 4
e minore o uguale a 2. L’intervallo $[4,2]$ è dunque vuoto. È incluso in $[7,9]$ perché
non contiene alcun valore che possa smentire l’inclusione, sebbene
$7\leq4$ sia falso. Per una funzione TALE occorre comunque esibire
almeno un ingresso completo che soddisfi tutti i requisiti.

## Sostituire gli argomenti effettivi

Rileggi [la chiamata di indice](funzioni.md) in `esempi/indice.tale`.
Chiamiamo $L$ la lunghezza e $p$ la posizione. La funzione pubblica
conosce $1\leq L\leq1024$ e $1\leq p\leq L$. Il parametro di
`precedente` ammette l’intervallo $[1,1024]$. Deriva l’obbligo prima
della chiamata.

$$
\frac{1\leq p\qquad
       \dfrac{p\leq L\qquad L\leq1024}{p\leq1024}}
     {p\in[1,1024]}
$$

Al ritorno sostituisci $p$ al parametro $n$ nella promessa privata
$r=n-1$. Per il limite inferiore sottrai uno a $1\leq p$. Per quello
superiore usa $p\leq L$. In conclusione

$$
0\leq r=p-1\leq L-1<L.
$$

Il contratto pubblico esplicita il valore esatto. Se rimanesse soltanto
`restituisce Intero64 da 0 a lunghezza`, con $L=3$ e $p=2$ il chiamante
dovrebbe considerare anche il valore 3. Quel valore è un taglio valido.
Usandolo come indice per leggere il quarto elemento falliresti.

La prova si può ripetere sul taglio superiore della sequenza. Con lunghezza
1 il taglio 1 è ammesso, mentre per accedere all’ultimo elemento devi passare
la posizione 0. Con lunghezza zero il testimone per la sola posizione di
taglio è ancora 0. L’indice di lettura non ha più un testimone. Una prova
di inclusione fra intervalli controlla l’uso di un valore disponibile.
L’esistenza del valore richiede un testimone a parte.

La sostituzione di un’intera funzione segue lo stesso principio. Chi usa
un contratto con dominio $D$ e risultati ammessi $R(x)$ può delegare a una
funzione con firma $D',R'$ quando

$$
D\subseteq D'\qquad\text{e}\qquad
\forall x\in D.\ R'(x)\subseteq R(x).
$$

Per gli argomenti il sostituto deve accettare almeno tutti i dati previsti.
Per ogni argomento originario il suo risultato deve rispettare almeno
le promesse richieste. Queste inclusioni descrivono il confronto dei
contratti per il calcolo puro. La [sintassi delle chiamate](funzioni.md)
lega ciascun nome a una funzione dichiarata.

## Ricavare una garanzia esatta da una relazione

Considera ora `esempi/restanti.tale`. Gli elementi letti $N$ e la lunghezza
$L$ rispettano $0\leq N\leq L\leq M$, dove $M=2^{63}-1$. Per
$R=L-N$ hai $0\leq R\leq L$. Il corpo costante zero rispetterebbe
anche lui i limiti. Per esprimere la conservazione del totale aggiungi
una garanzia. Dalla radice del progetto prepara una cartella nuova
e copiaci la derivazione originale. Se `build/lettura` esiste già,
scegli un altro nome in tutti i comandi.

```sh
mkdir -p build/lettura
cp esempi/restanti.prova build/lettura/restanti.prova
```

Salva questa versione in `build/lettura/restanti.tale`.

```tale
pubblica funzione restanti(lunghezza: Intero da 0 a 9223372036854775807,
                            letti: Intero da 0 a lunghezza)
    restituisce Intero da 0 a lunghezza
    garantisce { risultato + letti == lunghezza }
{
    lunghezza - letti
}
```

Per provare l’effetto dell’uguaglianza sostituisci il corpo con `{ 0 }`.
L’ingresso (3, 0) richiede tre elementi rimanenti. Un ingresso come
(3, 3) nasconde l’errore. Il controllo ordinario con `--verifica` cerca
un caso fra tutte le coppie ammesse.

Puoi anche estendere a mano la [prova per intervalli](prove.md#controllare-le-inclusioni-senza-z3).
Conserva i passi già presenti in `build/lettura/restanti.prova` e aggiungi
queste tre righe in fondo.

```text
tesi risultato letti + lunghezza =
somma 0 0 0 0
somma 0 0 0 0
```

Ripristina il corpo originale e lascia la nuova garanzia.

```sh
./talec build/lettura/restanti.tale --verifica
python3 -B -m tale.nucleo build/lettura/restanti.tale build/lettura/restanti.prova
```

Perché funzionano pesi tutti nulli? Dopo la sostituzione di $R$ le due
direzioni dell’uguaglianza chiedono rispettivamente

$$
(L-N)+N-L\geq0\qquad\text{e}\qquad L-((L-N)+N)\geq0.
$$

In entrambe le forme i coefficienti di $L$ e $N$ si annullano. Resta zero.
Togli una delle due righe `somma` e manca un verso della prova. Il nucleo
deve respingere la derivazione incompleta.

Perché il profilo `intervalli 1` controlla le operazioni del corpo prima di
semplificarle? Scegli la base `Intero64` e prova a scrivere
`(lunghezza + 1) - 1 - letti`. Per $L=M$ la prima somma vale $2^{63}$.
La cancellazione delle due unità nasconderebbe il superamento. Confronta le
[stesse formule su basi diverse](algebra.md#intervalli-uguali-e-operazioni-diverse).

## Interpretare una famiglia su dati equivalenti

Da qui in avanti sviluppiamo una **proposta di ricerca futura**. Per ogni lunghezza $n$ scegli
un tipo $B(n)$. Nel modello con [insiemi muniti di equivalenza](teoria.md#che-cos-è-un-tipo),
i dati $x\approx_A y$ possono avere rappresentazioni distinte. Per confrontare
un dato di $B(x)$ con uno di $B(y)$ occorre quindi un’operazione di trasporto
$\tau_{xy}:B(x)\to B(y)$. Deve rispettare l’equivalenza delle fibre.
Le condizioni di coerenza sono

$$
\tau_{xx}(b)\approx_{B(x)} b,
\qquad
\tau_{yz}(\tau_{xy}(b))\approx_{B(z)}\tau_{xz}(b).
$$

**Conseguenza.** Ogni trasporto ha un inverso a meno di equivalenza.
Per $x\approx_A y$ applica la seconda legge scegliendo come terzo punto $x$.
Si ottiene $\tau_{yx}(\tau_{xy}(v))\approx_{B(x)}\tau_{xx}(v)$, che per la
prima legge equivale a $v$. Scambiando $x,y$ ottieni anche l’altro verso.

In questo modello il trasporto dipende solo dai due valori equivalenti.
Per le lunghezze naturali con l’uguaglianza ordinaria puoi usare l’identità.
Per una frazione presentata come (1, 2) o come (2, 4), la famiglia «insieme
dei multipli del denominatore scritto» cambierebbe passando da una
rappresentazione all’altra. Se vuoi che il trasporto conservi il numero,
il valore 2 ammesso nella prima fibra non è ammesso nella seconda.
Puoi invece usare il denominatore della frazione ridotta. La scelta di
equivalenza sul dato di base condiziona quali famiglie rispettano il modello.

## Costruire e usare una coppia dipendente

Sia $A$ un tipo e sia $B(x)$ una famiglia sopra $A$. Un valore di
$\sum_{x:A} B(x)$ contiene un dato e un secondo dato del tipo fissato
dal primo. Le regole di introduzione e uso si leggono così.

$$
\frac{a:A\qquad b:B(a)}{(a,b):\sum_{x:A}B(x)}
\qquad
\frac{p:\sum_{x:A}B(x)}{\pi_2(p):B(\pi_1(p))}
$$

La prima proiezione ha tipo $A$. Se $p=(a,b)$ la seconda proiezione
restituisce $b$ e il tipo si riduce a $B(a)$. Nel modello, due coppie
$(a,b)$ e $(a',b')$ sono equivalenti quando $a\approx_A a'$ e
$\tau_{aa'}(b)\approx_{B(a')}b'$. Questo confronto ha senso perché
entrambi i dati finali appartengono alla stessa fibra.

Una sequenza finita con elementi in $A$ si descrive con

$$
\mathrm{Seq}(A)=\sum_{n:\mathbb N}(\mathrm{Indice}(n)\to A).
$$

Per la parola di tre byte ABC prendi la coppia $(3,s)$ con $s(0)=65$,
$s(1)=66$ e $s(2)=67$. Per la sequenza vuota il secondo dato è la funzione
dal tipo vuoto ad $A$. Puoi costruirla anche se $A$ è vuoto. La lunghezza
stabilisce su quali posizioni la funzione accetta argomenti. La
[rappresentazione dei dati](esecuzione.md) decide dove conservare i byte.

## Costruire e applicare una funzione dipendente

Considera la famiglia dei tagli. Una funzione che riceve la lunghezza $n$
e restituisce il taglio finale $n$ funziona anche per la sequenza vuota.
Per ogni ingresso, il risultato appartiene alla fibra corrispondente a
quell’ingresso. Invece la regola «restituisci sempre il taglio 1» fallisce
proprio per $n=0$.

In generale, una funzione di tipo $\prod_{x:A}B(x)$ associa a ciascun
argomento $x$ un elemento del tipo $B(x)$. Una scelta uniforme di questo
genere si chiama *sezione*. La prima regola qui sotto descrive come costruire
la funzione a partire da un termine $t$ che dipende da $x$. La seconda
stabilisce il tipo del risultato quando applichi la funzione a un dato $a$.

$$
\frac{\Gamma,x:A\vdash t:B(x)}
     {\Gamma\vdash (\lambda x.\,t):\prod_{x:A}B(x)}
\qquad
\frac{\Gamma\vdash f:\prod_{x:A}B(x)\qquad\Gamma\vdash a:A}
     {\Gamma\vdash f(a):B(a)}.
$$

Per introdurre una sezione si presuppone che $B$ sia una famiglia ben
formata sopra $A$. Nel modello occorre anche rispettare il trasporto.
La regola di calcolo dà $(\lambda x.\,t)(a)\equiv t[a/x]$ con la
[sostituzione](fondamenti.md) che evita la cattura dei nomi. Nel modello
la sezione deve rispettare $\tau_{xy}(f(x))\approx_{B(y)}f(y)$ ogni volta
che $x\approx_A y$. Due sezioni sono equivalenti se lo sono punto per punto.

Per conservare la lunghezza quando trasformi una sequenza, supponi di avere
$f:A\to C$. Per ciascun $n$ puoi costruire

$$
\mathrm{trasforma}_n:
(\mathrm{Indice}(n)\to A)\to (\mathrm{Indice}(n)\to C),
\qquad s\mapsto (\lambda i.\, f(s(i))).
$$

Il calcolo riceve $i:\mathrm{Indice}(n)$ e lo passa alla sequenza della
stessa lunghezza. Se $n=0$ la funzione esiste ancora, senza alcuna posizione
su cui chiamare $f$. Nel linguaggio corrente [il calcolo per ogni elemento](tipi.md)
realizza questa forma per le firme su sequenze ammesse.

## Legare la prova al programma eseguito

Sia $P(x)$ il dominio e sia $G(x,y)$ la garanzia. Una lettura della correttezza
totale di una funzione pura deterministica $F$ è il tipo proposto

$$
\prod_{x:I}\left(P(x)\to\sum_{y:I}
       (\mathrm{Esegue}(F,x,y)\times G(x,y))\right).
$$

1. Il prodotto richiede una costruzione uniforme per tutti gli interi $x$.
2. Quando disponi di una prova che $x$ soddisfa $P$, devi fornire un valore $y$.
3. Alla scelta alleghi sia una derivazione dell’esecuzione di $F$ con
   esito $y$, sia una prova della garanzia su quello stesso $y$.

La formula esprime ciò che deve accadere sugli ingressi ammessi. Se $P$
fosse sempre falsa, da una prova impossibile di $P(x)$ potresti concludere
qualsiasi cosa. La [specifica](specifica.md#come-si-decide-se-un-programma-è-valido)
richiede anche un testimone del dominio. Per un solo parametro serve
quindi un dato di tipo $\sum_{x:I}P(x)$ oltre alla costruzione uniforme
appena descritta. Per `restanti` sostituisci il singolo argomento con la coppia
$(L,N)$. Per esempio $(0,0)$ soddisfa entrambi gli intervalli.

Prendi come promessa $0\leq y\leq L$. La scelta costante zero è un
testimone per ogni lunghezza ammessa da `restanti`. Per l’ingresso (3, 0)
il corpo osservato restituisce 3. Senza il termine $\mathrm{Esegue}$ la
coppia con zero proverebbe la realizzabilità del contratto scegliendo un
altro calcolo. Con $\mathrm{Esegue}$ devi giustificare proprio il 3.
La lettura presuppone che $\mathrm{Esegue}$ descriva un calcolo che termina
con successo. Per funzioni con esiti multipli occorre anche quantificare
su tutte le esecuzioni ammesse ed escludere quelle che divergono o si
bloccano. La [semantica](semantica.md) precisa il caso deterministico.

## Che cosa conservare dopo la prova

Immagina un indice rappresentato dalla coppia $(i,p)$ con $p$ prova di
$i<n$. Qui $i$ è un naturale. Con un intero con segno occorre anche la prova di
$0\leq i$. Il programma calcola l’indirizzo usando $i$. In una futura fase di compilazione, detta **cancellazione delle prove**,
vorremmo eliminare dal codice eseguibile le informazioni che servivano
soltanto a giustificare l’accesso. Prima di eliminare $p$ occorre dimostrare
che tutti gli effetti osservabili rimangono gli stessi. Il codice deve quindi
conservare $i$ o poterlo ricostruire mediante una trasformazione di cui sia
stata provata la correttezza.

Il [lemma sulla cancellazione](fondamenti.md#firma-dipendente-e-testimone-separato)
prova questa proprietà su un frammento di letture stabili.

Prendi i tre byte 10, 20 e 30. L’indice 2 seleziona il valore 30. Se il
compilatore sostituisse l’indice con zero, la lettura rimarrebbe entro i limiti
ma restituirebbe 10. Questo confronto spiega perché possiamo proporre di
eliminare la giustificazione di un accesso soltanto dopo aver stabilito quali
dati servono a riprodurre il risultato.

Per collaudare un nucleo dipendente occorrerà controllare un vettore lungo
$n$, una lettura con $i<n$ e il rifiuto della stessa lettura con $i=n$.
Poi si dovrà alterare la lunghezza lasciando invariata la prova, confrontare
sorgente e codice dopo la cancellazione e respingere ogni dipendenza nascosta.
Nel sistema attuale il [nucleo](prove.md) può accettare una derivazione
aritmetica che giustifica gli obblighi previsti dal suo profilo. La conclusione
riguarda le operazioni del programma tipato. Per estenderla ai byte eseguiti,
occorre ancora giustificare la traduzione. Estendere questa conclusione
all’esecuzione richiede la [catena di traduzione](catena.md).
