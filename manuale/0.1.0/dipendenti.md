<!-- SPDX-License-Identifier: Apache-2.0 -->

# Tipi dipendenti e intervalli

Hai letto tre elementi su tre. Il cursore può valere 3 perché ha raggiunto
il confine finale. Usando 3 per leggere un altro elemento andresti oltre
la fine. Un tipo che dipende dalla lunghezza permette di distinguere in
anticipo i dati validi per le due operazioni.

Nella lingua disponibile puoi scrivere estremi inclusivi nelle firme
scalari e aggiungere confronti nei [contratti](contratti.md). Vediamo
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

Per un dato $n$ la **fibra** di una famiglia è il tipo ottenuto fissando
proprio quel dato. Disegna gli spazi fra i byte e conta le due fibre.

```text
tagli     0     1     2     3
          |  A  |  B  |  C  |
indici       0     1     2
```

Per tre byte hai tre modi di leggerne uno e quattro modi di dividere
il blocco. Per zero byte hai ancora un taglio. Puoi prendere due porzioni
vuote dello stesso spazio. Ogni tentativo di leggere il primo byte di una
porzione vuota è fuori limite. Le regole dei [prestiti](memoria.md) usano
già questa distinzione per gli accessi e gli estremi delle viste.

Nelle formule i nomi $\mathrm{Indice}$ e $\mathrm{Taglio}$ servono a parlare
delle due famiglie. Oggi per un taglio scrivi `p: Intero da 0 a lunghezza`.
Per una lettura aggiungi `richiede { p < lunghezza }`. L’espressione
`lunghezza - 1` è un calcolo. La [grammatica](grammatica.md) degli estremi
ammette un numero con segno facoltativo, una costante intera o un parametro
intero precedente. I due vincoli hanno anche effetti diversi sul dominio.
Con una lunghezza massima pari a zero il taglio 0 è ammesso. Aggiungendo
la richiesta di lettura non resta alcuna coppia.

## Tre regole per i raffinamenti disponibili

Sia $I$ l’insieme degli interi da $-2^{63}$ a $2^{63}-1$. Per estremi
$a$ e $b$ valutati nello stesso ambiente poniamo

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
   $a\leq v\land v\leq b$. Anche un singolo calcolo intermedio fuori dai
   64 bit impedisce la conclusione.
3. **Uso.** Da $x:[a,b]$ puoi usare $x$ come intero e assumere
   $a\leq x$ e $x\leq b$. Per passarlo a chi richiede $[c,d]$ dimostra
   che ogni valore possibile soddisfa l’altro vincolo. L’operazione
   conserva i bit del dato.

Questi giudizi espongono il contenuto matematico della traduzione in
requisiti e garanzie usata dal compilatore. Un raffinamento conserva la
rappresentazione di [Intero](tipi.md) e occupa una sola parola.

## Dimostrare un’inclusione

Scriviamo $[a,b]<:[c,d]$ quando ogni valore del primo intervallo è
utilizzabile al posto di un valore del secondo. Con $z$ nuovo la regola è

$$
\frac{\Gamma\models\forall z\in I.\ (a\leq z\land z\leq b)
          \Rightarrow(c\leq z\land z\leq d)}
     {\Gamma\vdash [a,b]<:[c,d]}.
$$

Supponi $a\leq b$. Per provare l’inclusione basta $c\leq a$ e $b\leq d$.
Infatti per ogni $z$ del primo intervallo ottieni
$c\leq a\leq z\leq b\leq d$. Viceversa, se vale l’inclusione, puoi
scegliere come $z$ prima $a$ e poi $b$. Entrambi appartengono al primo
intervallo e devono quindi soddisfare i limiti del secondo. Hai ricavato
le due disuguaglianze necessarie.

Ecco perché l’estremo inferiore è *controvariante* e il superiore
*covariante*. Abbassare il minimo oppure alzare il massimo allarga
l’insieme. Da $[2,5]$ puoi passare a $[1,6]$. Passando in senso opposto
gli interi 1 e 6 forniscono due ragioni distinte per rifiutare l’inclusione.

La premessa $a\leq b$ serve nel verso in cui scegli gli estremi come
testimoni. Immagina che i limiti dipendano da parametri che, su un ingresso,
valgono 4 e 2. La fibra $[4,2]$ è vuota e quindi inclusa in $[7,9]$ anche
se $7\leq4$ è falso. Per una funzione TALE occorre comunque esibire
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
`restituisce Intero da 0 a lunghezza`, con $L=3$ e $p=2$ il chiamante
dovrebbe considerare anche il valore 3. Quel valore è un taglio valido.
Usandolo come indice per leggere il quarto elemento falliresti.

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

La sicurezza del calcolo ha una prova distinta. Nel corpo prova a scrivere
`(lunghezza + 1) - 1 - letti`. Per $L=M$ già la prima somma vale $2^{63}$.
Lo stesso annullamento algebrico che giustifica l’identità della garanzia
lascerebbe inosservato questo superamento. Perciò il profilo `intervalli 1`
controlla ogni operazione del corpo prima di usare la forma semplificata.

## Interpretare una famiglia su dati equivalenti

Da qui in avanti sviluppiamo una **proposta**. Per ogni lunghezza $n$ scegli
un tipo $B(n)$. Nel modello con [insiemi muniti di equivalenza](teoria.md),
i dati $x\approx_A y$ possono avere rappresentazioni distinte. Per confrontare
un dato di $B(x)$ con uno di $B(y)$ occorre quindi un’operazione di trasporto
$\tau_{xy}:B(x)\to B(y)$. Deve rispettare l’equivalenza delle fibre.
Le condizioni di coerenza sono

$$
\tau_{xx}(b)\approx_{B(x)} b,
\qquad
\tau_{yz}(\tau_{xy}(b))\approx_{B(z)}\tau_{xz}(b).
$$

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

Una funzione di tipo $\prod_{x:A}B(x)$ sceglie in modo uniforme un elemento
della fibra sopra ogni argomento. Una scelta di questo genere è detta
*sezione*. Se $t$ dipende da $x$, le regole sono

$$
\frac{\Gamma,x:A\vdash t:B(x)}
     {\Gamma\vdash (\lambda x.\,t):\prod_{x:A}B(x)}
\qquad
\frac{\Gamma\vdash f:\prod_{x:A}B(x)\qquad\Gamma\vdash a:A}
     {\Gamma\vdash f(a):B(a)}.
$$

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
2. Ricevuta l’evidenza di $P(x)$, devi scegliere un valore $y$.
3. Alla scelta alleghi sia una derivazione dell’esecuzione di $F$ con
   esito $y$, sia una prova della garanzia su quello stesso $y$.

Prendi come promessa $0\leq y\leq L$. La scelta costante zero è un
testimone per ogni lunghezza ammessa da `restanti`. Per l’ingresso (3, 0)
il corpo osservato restituisce 3. Senza il termine $\mathrm{Esegue}$ la
coppia con zero proverebbe la realizzabilità del contratto scegliendo un
altro calcolo. Con $\mathrm{Esegue}$ devi giustificare proprio il 3.
Per funzioni con esiti multipli occorre anche quantificare su tutte le
esecuzioni ammesse. La [semantica](semantica.md) precisa il caso deterministico.

## Che cosa conservare dopo la prova

Immagina un indice rappresentato dalla coppia $(i,p)$ con $p$ prova di
$i<n$. Il programma calcola l’indirizzo usando $i$. Una futura cancellazione
delle prove potrà eliminare $p$ se ogni comportamento osservabile si
conserva. Dovrà mantenere $i$ o ricostruirlo con una trasformazione provata.
Per una riga di tre byte sostituire ogni indice con zero conserverebbe la
sicurezza dell’accesso e cambierebbe il risultato di una lettura in posizione 2.

Per collaudare un nucleo dipendente occorrerà controllare un vettore lungo
$n$, una lettura con $i<n$ e il rifiuto della stessa lettura con $i=n$.
Poi si dovrà alterare la lunghezza lasciando invariata la prova, confrontare
sorgente e codice dopo la cancellazione e respingere ogni dipendenza nascosta.
Una derivazione aritmetica accettata oggi dal [nucleo](prove.md) copre gli
obblighi del suo profilo sul programma tipato. Estendere questa conclusione
all’esecuzione richiede la [catena di traduzione](catena.md).
