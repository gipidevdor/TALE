<!-- SPDX-License-Identifier: Apache-2.0 -->

# Sistema assiomatico di TALE

Quanto vale `se vero { 7 } altrimenti { 9223372036854775807 + 1 }` se la somma
ha tipo `Intero64`? Per rispondere dobbiamo stabilire quando TALE valuta il
secondo ramo.

L’equazione C4 stabilisce che si valuta soltanto il ramo selezionato.
La guardia è vera, quindi otteniamo 7. La seconda somma supererebbe il
limite di `Intero64` se venisse eseguita.

Immagina che l’interprete e il codice compilato eseguano per errore entrambi
i rami. Tutti e due segnalerebbero un superamento del limite. Confrontando
i loro esiti osserveresti un accordo perfetto. Confrontando ciascun esito con
la regola C4 scopriresti l’errore che hanno in comune.

La [specifica della lingua](specifica.md) descrive i programmi ammessi.
Qui costruiamo un modello matematico per motivare alcune delle
sue regole. C1–C4 determinano il significato delle espressioni del primo
frammento. La [semantica operazionale](semantica.md) prova la concordanza
fra tre modi di calcolarlo. Per la memoria, i circuiti e l’esecuzione su
Apple Silicon elenchiamo le premesse aggiuntive e le conclusioni che
consentono di trarre.

Il capitolo segue tre domande che puoi incontrare verificando un programma.

- Per capire perché il primo esempio restituisce 7, applica le [quattro equazioni](#assiomi-equazionali-del-calcolo-scalare) seguendo il [calcolo a mano](#calcolare-una-scelta-a-mano).
- Per stabilire quando puoi modificare un byte, parti dalla [definizione di tipo](#che-cos-è-un-tipo) e segui la suddivisione di una vista in [due porzioni disgiunte](#il-teorema-di-bipartizione).
- Per collegare un risultato al dispositivo fisico, segui il percorso [dal segnale al bit](elettronica.md) e individua l’ipotesi usata a ogni passaggio.

## Leggere i simboli

| Simbolo | Domanda |
| --- | --- |
| $\Gamma \vdash e:A$ | Con queste dichiarazioni, che tipo ha il calcolo? |
| $\rho \models \Gamma$ | Ogni nome ha ricevuto un dato del tipo dichiarato? |
| $D_\rho(e)$ | Quale valore o errore denota l’espressione su quei dati? |
| $D_\rho(e)=\mathrm{val}(v)$ | Il calcolo riesce proprio con il valore $v$? |
| $H \models_T G$ | La garanzia vale in tutti i modelli delle ipotesi nella teoria scelta? |

Prova a leggere le prime quattro righe per `x + 1`. Nella prima scrivi
che `x` ha tipo `Intero64`. Nella seconda scegli un valore per `x`, per esempio
6, e controlli che appartenga al tipo dichiarato. La terza chiede quale sia
l’esito della somma e la quarta ti permette di scrivere che tale esito è il
valore 7. Se ripeti il calcolo assegnando a `x` il massimo di `Intero64`, la prima
riga resta valida e la terza descrive un errore aritmetico. Per escludere
l’errore su un dominio intero devi usare l’ultima riga e precisare quali
vincoli imponi a `x`. La distinzione fra regola, giudizio
e derivazione è sviluppata nei [fondamenti](fondamenti.md).

## Quali assiomi servono?

La domanda «per ogni intero esiste il successivo?» ha due letture.
Nella logica del contratto occorre precisare il dominio dei quantificatori.
Nel programma occorre inoltre dire come calcolare il testimone. Per
$\mathbb Z$ basta sommare uno. Nell’intervallo degli interi di macchina il
massimo smentisce l’enunciato. La distinzione si può fare prima di scrivere
il programma.

### Logica e teoria degli insiemi

**Decisione della revisione.** Qui fissiamo la metateoria per la proposta.
I richiami alla 0.1.0 descrivono le regole della versione pubblicata. Un
frammento di codice come `x + 1` appartiene al linguaggio TALE. La frase
$\forall x\in\mathbb Z\,(x<x+1)$ appartiene al linguaggio matematico con
cui lo studiamo.

**Base assiomatica.** Usiamo la logica classica del primo ordine con
uguaglianza e la teoria degli insiemi di Zermelo e Fraenkel (ZF). Nel
linguaggio di ZF l’unico simbolo di relazione primitivo oltre all’uguaglianza
è $\in$. Una quantificazione limitata $\forall x\in A\,P(x)$ abbrevia
$\forall x\,(x\in A\Rightarrow P(x))$. Analogamente $\exists x\in A\,P(x)$
abbrevia $\exists x\,(x\in A\land P(x))$. Da qui seguono i due esiti per il dominio
vuoto. L’universale è vero e l’esistenziale è falso. Il controllo di una
firma chiede separatamente un [ingresso ammesso](specifica.md#come-si-decide-se-un-programma-è-valido).

Assumiamo estensionalità, insieme vuoto, coppia, unione, insieme delle
parti, infinito, fondazione e gli schemi di separazione e rimpiazzamento.
Ogni formula del primo ordine ammessa dallo schema dà un’istanza, anche
con parametri. La separazione seleziona elementi di un insieme già dato.
Il rimpiazzamento raccoglie le immagini dei suoi elementi mediante una
relazione definibile e univoca. L’assioma della scelta resta fuori dalle
premesse. Per i risultati che seguono basta costruire esplicitamente gli
insiemi e le funzioni impiegati.

**Sintassi del primo ordine.** Una firma distingue simboli di costante,
funzione e relazione con arità fissata. Una variabile o una costante è
un termine matematico. Applicare un simbolo di funzione di arità $k$ a
$k$ termini produce un termine. Le formule atomiche sono uguaglianze fra
termini e applicazioni di relazioni ad argomenti della giusta arità.
Negazione, congiunzione e quantificazione esistenziale generano le altre
formule, usando le consuete abbreviazioni classiche. In ZF puro costanti e
funzioni abbreviano costruzioni già definite.

Un’occorrenza di $x$ è libera quando cade fuori dalla portata di un
quantificatore che la lega. Si ottengono le variabili libere di un atomo
riunendo quelle dei suoi termini. La negazione le conserva. Per la
congiunzione si prende l’unione dei due insiemi di variabili libere.
La quantificazione $\exists x$ toglie $x$. Nella formula
$P(i,n)=(0\le i\land i<n)$ fissiamo $n$ come parametro e facciamo variare
$i$. La sostituzione $P[t/i]$ cambia le sole occorrenze libere di $i$,
rinominando prima le variabili legate che catturerebbero nomi liberi di $t$.

**Soddisfacimento.** Un’interpretazione $\mathcal M$ sceglie un dominio
non vuoto, elementi per le costanti, funzioni totali per i simboli di
funzione e relazioni di arità assegnata. Un’assegnazione $\rho$ dà un
elemento a ogni variabile libera. Si valutano i termini per composizione.
Scriviamo $\mathcal M,\rho\models P$ quando $P$ è vera con questi dati.
Per un atomo, la tupla dei valori deve appartenere alla relazione interpretata.
Per un’uguaglianza i termini devono denotare lo stesso elemento. Una
negazione scambia vero e falso, la congiunzione richiede entrambi i membri,
$\exists x\,Q$ richiede un elemento $a$ per cui
$\mathcal M,\rho[x\mapsto a]\models Q$. Nel modello degli interi, per
$n=3$ e $i=2$ vale $P(i,n)$. Con lo stesso $i$ e $n=2$ la formula è falsa.

**Estensionalità e separazione.** In ZF vale
$\forall A\,\forall B\,(A=B\leftrightarrow\forall x\,(x\in A\leftrightarrow x\in B))$.
Da sinistra a destra si usa l’uguaglianza. Da destra a sinistra si applica
l’assioma di estensionalità.
Per ogni insieme $D$ e formula $P(x)$ con eventuali parametri scegliamo
un nome $S$ assente dalla formula e dai parametri. Otteniamo

$$
\exists! S\,\forall x\,(x\in S\leftrightarrow(x\in D\land P(x))).
$$

L’esistenza segue dalla separazione e l’unicità dall’estensionalità. Sugli
interi $0\le x\le255$ e $0\le x<256$ sono formule diverse che individuano
lo stesso insieme di byte. Fra 255 e 256 non cade alcun intero.
Per la separazione occorre aver già costruito $D$. Se esistesse l’insieme
di tutti gli insiemi, separando gli $x$ tali che $x\notin x$ otterremmo $S\in S\leftrightarrow S\notin S$.

Una formula può definire una proprietà per cui manca un algoritmo di
decisione. Per esempio, codificando i passi si può esprimere la proprietà
«esiste una traccia finita che porta il programma all’arresto».
Supponi di avere una procedura che decide sempre se un programma
si arresta su un dato ingresso. Costruisci un programma che, ricevuto il
codice di un programma, interroga la procedura su quel codice usato anche
come ingresso. Se la risposta è positiva, esegue un ciclo infinito. Altrimenti
termina. Passandogli il suo stesso codice ottieni una contraddizione in
entrambi i casi. L’argomento presuppone un linguaggio in cui si possa
programmare questa procedura ed eseguire un ciclo infinito.

### Costruzioni usate nelle firme

| Costruzione in ZF | Uso in TALE |
| --- | --- |
| $\varnothing$ è privo di elementi. $A\subseteq B$ significa $\forall x\in A\,(x\in B)$. | Indici di una vista vuota e inclusione fra intervalli. |
| $A\cup B=\bigcup\{A,B\}$ contiene gli elementi di almeno uno dei due insiemi. $A\cap B=\{x\in A\mid x\in B\}$ raccoglie quelli comuni. | L’unione raccoglie gli ingressi dei rami. L’intersezione aggiunge un requisito. |
| $A\setminus B=\{x\in A\mid x\notin B\}$ è il complementare di $B$ relativo ad $A$. | Ingressi che prendono il ramo falso fra quelli ammessi. |
| $(a,b)=\{\{a\},\{a,b\}\}$ e $A\times B=\{(a,b)\mid a\in A,b\in B\}$. | Due campi in ordine fissato. |
| $A+B=(\{0\}\times A)\cup(\{1\}\times B)$. | Due varianti si distinguono anche a parità di dato. |
| $R\subseteq A\times B$ è una relazione. $R[a]=\{b\in B\mid(a,b)\in R\}$. | Una garanzia ammette più risultati sullo stesso ingresso. |
| Nella relazione che descrive una funzione parziale ogni fibra $R[a]$ ha al massimo un elemento. Per una funzione totale ne ha esattamente uno. | Somma limitata e somma su tutti gli interi. |
| Una famiglia $(B_i)_{i\in J}$ è una funzione su $J$ a valori insiemistici. | Intervallo degli indici per ciascuna lunghezza. |
| Un ordine parziale è riflessivo, antisimmetrico e transitivo. Un ordine totale rende confrontabili due elementi qualsiasi. | Inclusione fra supporti e confronto fra interi rispettivamente. |

Il prodotto cartesiano si ottiene per separazione da $\mathcal P(\mathcal P(A\cup B))$,
dove $\mathcal P$ indica l’insieme delle parti. Infatti le due componenti
$\{a\}$ e $\{a,b\}$ della costruzione appartengono entrambe a $\mathcal P(A\cup B)$. Per una relazione di contratto, dopo aver dimostrato
$\forall a\in A\,\exists b\in B\,(a,b)\in R$, occorre ancora costruire un
algoritmo uniforme e provarne il comportamento.

Una relazione $\prec$ su $A$ è **ben fondata** se ogni sottoinsieme
non vuoto di $A$ possiede un elemento senza predecessori nel sottoinsieme.
Da $\forall x\in A\,((\forall y\prec x\,P(y))\Rightarrow P(x))$ segue
$\forall x\in A\,P(x)$, dove $y\prec x$ limita il quantificatore ad $A$.
Infatti, se esistessero controesempi, per separazione formerebbero un insieme
non vuoto. Per un elemento minimale di questo insieme la proprietà $P$ varrebbe
su tutti i predecessori e dunque, per ipotesi, sull’elemento stesso.
Questo contraddice la scelta di un controesempio. La [misura ricorsiva](ricorsione.md) applica
questo argomento a ogni richiamo raggiunto.

La formulazione degli assiomi segue la scheda su
[ZF della Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/entries/set-theory/ZF.html).

**Definizione.** Prendiamo $0=\varnothing$ e $s(n)=n\cup\{n\}$.
Un insieme induttivo contiene zero ed è chiuso per $s$. L’infinito ne dà
uno, $J$. Per separazione formiamo $\omega$ con gli elementi di $J$ che
appartengono a ogni insieme induttivo. Zero vi appartiene e, se vi
appartiene $n$, anche $s(n)$ appartiene a $J$ e a ogni insieme induttivo.
Così $\omega$ è il minimo insieme induttivo. Lo usiamo come $\mathbb N$.

**Teorema di induzione.** Se $P(0)$ e per ogni $n\in\omega$ vale
$P(n)\Rightarrow P(s(n))$, allora $\forall n\in\omega\,P(n)$.

**Dimostrazione.** Per separazione $K=\{n\in\omega\mid P(n)\}$ è un
insieme. La prima ipotesi dà $0\in K$, la seconda assicura la chiusura
per successore. Per minimalità $\omega\subseteq K$ e per costruzione
$K\subseteq\omega$. L’estensionalità dà $K=\omega$. Questo argomento vale
per ciascuna formula $P$ con i suoi parametri.

Costruiamo $\mathbb Z$ come quoziente di $\omega\times\omega$ per
$(a,b)\sim(c,d)$ quando $a+d=b+c$. La classe di $(a,b)$ rappresenta
la differenza. Per ogni coppia la sua classe si ottiene per separazione
e tutte le classi formano un sottoinsieme dell’insieme delle parti del
prodotto. La somma opera per componenti. Infatti, da $a+d=b+c$ ed
$e+h=f+g$ ricaviamo $(a+e)+(d+h)=(b+f)+(c+g)$ per associatività e
commutatività sui naturali. Quindi i rappresentanti equivalenti danno
somme equivalenti. È il controllo da ripetere per ogni operazione su
un [tipo munito di equivalenza](#che-cos-è-un-tipo).

### Dalla firma alle operazioni

In algebra universale una firma assegna a ogni simbolo di operazione una
lista di tipi di ingresso e un tipo di uscita. Un’algebra a più tipi
sceglie i supporti e interpreta ciascun simbolo con una funzione sul
prodotto dei supporti indicati. Un’operazione senza argomenti determina una
costante. Nell’algebra parziale si precisa per ciascuna operazione anche
il sottoinsieme del prodotto su cui la funzione è definita. L’ordine può
essere interpretato come relazione oppure, per il confronto eseguibile,
tramite una funzione a valori logici.

Per esempio, poniamo $I=[-2^{63},2^{63}-1]\cap\mathbb Z$. La somma di
macchina ha dominio $\{(a,b)\in I\times I\mid a+b\in I\}$. In C3
estendiamo questa funzione a tutte le coppie marcando i fallimenti con
un errore. Così ogni espressione chiusa e ben tipata del frammento ha un esito.
La prova di sicurezza esclude l’errore sugli ingressi ammessi.
La [legge di trasferimento](algebra.md#teorema-di-trasferimento) precisa
le condizioni per usare un’identità fra interi in questo calcolo.

### Distinguere le premesse dalle conclusioni

| Statuto | Che cosa autorizza | Esempio |
| --- | --- | --- |
| Definizione | Espandere un nome nella costruzione indicata | Dominio della somma su $I$. |
| Assioma | Usare una premessa della teoria indicata | Infinito in ZF. |
| Ipotesi | Ragionare entro il contesto in cui è stata introdotta | $x<2^{63}-1$ nel ramo che aumenta $x$. |
| Teorema dimostrato | Riutilizzare la conclusione sotto le premesse della derivazione | Induzione in ZF, dimostrata sopra. |
| Proposta futura | Identificare un’estensione e gli obblighi ancora da soddisfare | [Controllore dei termini di prova](fondamenti.md#che-cosa-dovrà-garantire-il-controllore). |

Le dimostrazioni su carta indicano i passaggi da controllare. Per attribuire
una verifica meccanica serve anche la derivazione nel formato ammesso dal
[nucleo](verifica.md#ricontrollare-una-derivazione-con-il-nucleo) e il suo
esito. La teoria usata dal risolutore per una formula aritmetica può essere
molto più ristretta della teoria con cui descriviamo il linguaggio.

Fissiamo la teoria di base $T$, un insieme di ipotesi $H$ e una garanzia $G$.
Supponi che una dimostrazione di $G$ richieda una premessa aggiuntiva $A$.
Per dichiarare la dipendenza di $G$ da $A$ dobbiamo poter indicare il punto
della dimostrazione in cui la usiamo. Per giustificarne la **necessità relativa** chiediamo
due argomenti distinti.

1. **Sufficienza.** Da $T,H,A$ si deriva $G$.
2. **Prova per sottrazione.** Esiste un modello di $T,H$ che viola $G$
   quando si lascia libera la proprietà espressa da $A$.

In tal caso $H$ da solo, nella teoria $T$, lascia aperto un comportamento
che vogliamo escludere. Per sostenere la tesi più forte che ogni realizzazione
di $G$ debba soddisfare proprio $A$, occorre provare anche $T,H \models (G \Rightarrow A)$.
Un’implementazione può per esempio ottenere la stessa affidabilità correggendo
un errore oppure impedendolo alla fonte.

| Livello | Che cosa si fissa | Che cosa si deve dimostrare |
| --- | --- | --- |
| Fondamenti | Logica classica del primo ordine, ZF e [giudizi del linguaggio](fondamenti.md) | Correttezza delle regole rispetto al modello scelto. |
| Calcolo TALE | Equazioni caratteristiche delle espressioni e regole di transizione delle risorse | Determinismo, sicurezza e terminazione nel frammento considerato. |
| Interpretazione | Stati e passi dell’interprete, relazione fra ambiente e valori interni | L’interprete realizza il calcolo del sorgente. |
| Compilazione | Traduzione, convenzione di chiamata e semantica delle istruzioni bersaglio | L’esecuzione del codice prodotto realizza lo stesso calcolo. |
| Esecuzione fisica | Profilo del dispositivo e ipotesi sull’ambiente | Il comportamento osservato è ammesso dal modello della macchina. |

Una legge di libreria, la correttezza dell’interprete e la correttezza del
compilatore sono **teoremi da ottenere**. Assumerli fra le premesse renderebbe
circolare la verifica che ci interessa.

## Primo nucleo di calcolo

Partiamo dalle espressioni pure, finite e senza chiamate. Nel modello
usiamo letterali già tipati. Qui anche il massimo rappresentabile e la
costante 1 hanno entrambi base `Intero64` quando appaiono come addendi.
Prima di leggere l’esempio in [R1](specifica.md#come-si-sceglie-la-base-in-r1)
fissa quindi il contesto della somma a questa base.

Usiamo i naturali e gli interi costruiti in ZF.
Nell’[algebra di TALE](algebra.md) il tipo puro `Intero` ha supporto
$\mathbb Z$. Restringiamo il primo nucleo a `Intero64` e `Logico`.
Il supporto della base numerica scelta si scrive $I_{64}$ nel [modello
aritmetico](algebra.md). Per le riduzioni lo abbreviamo con $\mathbb{I}=[-2^{63},2^{63}-1]\cap\mathbb{Z}$. I valori
logici formano l’insieme $\mathbb{B}=\{\mathrm{vero},\mathrm{falso}\}$. Un **ambiente** $\rho$ è la corrispondenza fra i nomi e i valori che
essi assumono durante una valutazione. A ogni variabile del contesto
assegna un valore del tipo dichiarato. Il giudizio
$\Gamma \vdash e : A$ restringe l’analisi alle espressioni ben tipate. Usiamo la
[definizione di tipo](fondamenti.md) per distinguere un intero da un
valore logico. La firma di questo frammento comprende letterali interi e
logici, variabili, somma di interi e scelta fra rami dello stesso tipo.

### Assiomi equazionali del calcolo scalare

La notazione $D_\rho(e)$ indica la denotazione di $e$ nell’ambiente $\rho$.
Il dominio di una funzione si scrive $D$ senza indice. Per un termine ben
tipato, $\rho\vdash e\Downarrow v$ significa qui $D_\rho(e)=\mathrm{val}(v)$. Per il tipo $A$
l’esito appartiene alla somma disgiunta dei valori di $A$ e degli errori
aritmetici. Scriviamo $\mathrm{val}(v)$ e $\mathrm{errore}(k)$ per le due
iniezioni. Entrambe contrassegnano un esito, in modo che un errore e un
risultato si possano sempre distinguere. Per esempio, restituire zero e
segnalare un errore identificato dal codice zero sarebbero esiti diversi
anche se il numero contenuto nei due casi fosse lo stesso.

Definiamo il concatenamento $r \triangleright f$ per casi. Su
$\mathrm{val}(v)$ dà $f(v)$, su $\mathrm{errore}(k)$ conserva lo stesso errore.

Fissiamo quattro equazioni per il significato di $D$. Qui $c$ è un letterale,
 $x$ un nome dichiarato e $q$ una guardia logica. In C3 gli operandi $u,v$ sono
interi. In C4 i rami $u,v$ hanno lo stesso tipo, intero oppure logico. La
scrittura $\mathrm{scelta}(q,u,v)$ indica il condizionale con guardia $q$.

$$
\begin{aligned}
\text{C1. Costante}\quad & D_\rho(c) = \mathrm{val}(c) \\
\text{C2. Variabile}\quad & D_\rho(x) = \mathrm{val}(\rho(x)) \\
\text{C3. Somma}\quad & D_\rho(u+v) =
  D_\rho(u) \triangleright (a\mapsto D_\rho(v) \triangleright (b\mapsto S(a,b))) \\
\text{C4. Scelta}\quad & D_\rho(\mathrm{scelta}(q,u,v)) =
  D_\rho(q) \triangleright (b\mapsto D_\rho(\mathrm{ramo}(b,u,v))).
\end{aligned}
$$

La [semantica operazionale](semantica.md#regole-di-inferenza) usa una
notazione più breve per derivare i passi. Il tipo $I$ ha supporto
$\mathbb{I}$, il tipo $L$ ha supporto $\mathbb{B}$. Scriviamo $V(c)$ per
$\mathrm{val}(c)$ ed $E$ per $\mathrm{errore}(\mathrm{superamento})$.

Qui $S(a,b)$ restituisce il valore della somma matematica se appartiene
a $\mathbb{I}$ e l’errore di superamento altrimenti. La funzione $\mathrm{ramo}$
seleziona l’espressione $u$ per vero e $v$ per falso **prima** di valutarla.
C3 concatena gli esiti da sinistra a destra. Le regole di passo rendono
esplicito questo ordine anche quando il risultato da solo non lo distingue.
Per C4 il ramo scartato non contribuisce all’esito. Queste equazioni sono assiomi quando
$D$ è un simbolo astratto.
Se si definisce $D$ per ricorsione strutturale, le stesse equazioni diventano
leggi di calcolo derivate dalla definizione.

### Calcolare una scelta a mano

Prendi $M=2^{63}-1$, $e=\mathrm{scelta}(q,x+1,M+1)$ e un ambiente
con $\rho(q)=\mathrm{vero}$ e $\rho(x)=6$. Il simbolo $M+1$ denota
due foglie e un’addizione. Il massimo $M$ da solo è un letterale ammesso.

$$
\begin{aligned}
D_\rho(e)
  &= \mathrm{val}(\mathrm{vero}) \triangleright
     (b\mapsto D_\rho(\mathrm{ramo}(b,x+1,M+1)))\\
  &= D_\rho(x+1)\\
  &= \mathrm{val}(6)\triangleright
     (a\mapsto \mathrm{val}(1)\triangleright (b\mapsto S(a,b)))\\
  &= S(6,1)=\mathrm{val}(7).
\end{aligned}
$$

Cambiando solo il dato di $q$ in falso si ottiene
$S(M,1)=\mathrm{errore}(\mathrm{superamento})$. Cambiando invece solo $x$
in $M$ con guardia vera si ottiene lo stesso errore nel primo ramo.
Per stabilire se l’addizione è sicura servono due informazioni. Il valore
della guardia ci dice quale addizione viene eseguita. Il valore dell’operando
ci dice se quella particolare addizione rientra nei limiti.

Con $x=6$ il ramo selezionato dalla guardia vera produce 7. Con la guardia
falsa si ottiene un errore.
In questo caso l’esito ci dice quale ramo è stato eseguito. Con $x=M$ entrambi
i rami producono invece lo stesso errore. Per ricostruire il percorso seguito
occorre osservare almeno un passaggio intermedio.

La stessa difficoltà si presenta quando cerchiamo di stabilire in quale
ordine sono stati valutati gli operandi di una somma.
Se entrambi producono lo stesso errore, osservare soltanto quell’errore
lascia aperto quale dei due abbia fallito per primo. Le [regole di riduzione](semantica.md#ordine-di-valutazione-e-propagazione)
permettono di ricostruire il percorso. In $(M+1)+x$, per esempio, la macchina
astratta incontra l’errore prima di consultare $x$. In $x+(M+1)$ legge
prima il valore di $x$ e incontra l’errore nel secondo operando.

### Perché bastano quattro equazioni

**Esistenza e unicità.** L’esistenza segue dalla ricorsione sugli alberi
finiti. Per l’unicità prendiamo due interpretazioni che soddisfano C1–C4.
Coincidono sulle foglie per C1 e C2. Se coincidono sui figli di una somma,
C3 applica gli stessi controlli agli stessi valori nello stesso ordine.
Per una scelta, C4 propaga lo stesso errore della guardia oppure seleziona
lo stesso figlio, su cui vale l’ipotesi induttiva. Quindi coincidono su
ogni espressione del frammento.

**Indipendenza relativa.** Per ciascuna riga modifichiamo la sola equazione
indicata e conserviamo le altre mediante ricorsione strutturale. Otteniamo
un modello delle equazioni residue che cambia un risultato osservabile.
Teniamo fissi i tipi dei nodi, gli ambienti, le inclusioni degli esiti e la
somma controllata $S$. Variamo il modo in cui l’interprete tratta un solo
costruttore sintattico. Anche nella prova per C3, $S$ resta la medesima.
L’interpretazione della somma nel programma alternativo evita di applicarla.

| Equazione tolta | Interpretazione alternativa | Espressione che distingue i modelli |
| --- | --- | --- |
| C1 | Il letterale intero 1 denota 0. | Il letterale 1 dà 0. |
| C2 | Ogni variabile intera denota 0. | Con $\rho(x)=1$, $x$ dà 0. |
| C3 | La somma restituisce sempre il primo operando. | $1+1$ dà 1. |
| C4 | Si valuta prima la guardia, poi i due rami da sinistra a destra. Si propaga il primo errore, se presente, altrimenti si restituisce il valore selezionato. | Con guardia vera, ramo sinistro 7 e ramo destro $(2^{63}-1)+1$ si ottiene un errore. |

L’ultima riga distingue C4 dalla particolare variante della tabella con un
errore nel ramo inattivo. Un interprete che anticipasse entrambe le somme
pure e scartasse anche l’errore del ramo inattivo potrebbe ancora soddisfare
C4 sugli esiti. Per escludere un’azione osservabile anticipata, come la
lettura da un dispositivo, occorre precisare anche la traccia.

Le quattro equazioni sono dunque indipendenti rispetto ai simboli e alle
interpretazioni ammesse in questo frammento. Per descrivere il linguaggio completo occorrono regole ulteriori per i
confronti, le chiamate e la ricorsione. Considera per esempio la scelta fra
due operazioni sulla memoria. La semantica dei passi autorizza a eseguire
soltanto il ramo selezionato dalla guardia. Per dimostrare che ogni prestito è valido,
il compilatore deve considerare tutti i rami che un ingresso ammesso potrebbe
raggiungere.

## Come si esegue un calcolo?

Le equazioni C1–C4 fissano il significato di un’espressione. La
[semantica operazionale](semantica.md) permette di seguire il calcolo
nel sorgente, nell’interprete e su una macchina a pila. Nella
[derivazione completa](semantica.md#una-derivazione-completa) puoi
individuare il passo che esclude il ramo pericoloso in ciascuno dei tre
percorsi. Il [teorema di preservazione](semantica.md#teorema-di-preservazione)
estende il confronto a tutte le espressioni ben tipate del nucleo,
anche quando il calcolo termina con un errore aritmetico.

Una funzione può restituire il valore giusto e scrivere sul byte sbagliato.
Come estendere il confronto alle operazioni sulla memoria?

Una **traccia** elenca gli eventi osservabili nell’ordine in cui avvengono.
Per esempio, una chiamata può leggere il byte di un dispositivo e restituirlo.
Chi controlla l’interfaccia del dispositivo può osservare la lettura, mentre
chi riceve soltanto il risultato conosce il valore restituito. Il
[confine del calcolo](algebra.md#il-confine-del-calcolo) determina quali
eventi conservare. Le [chiamate con viste](chiamate-viste.md#conservazione-in-un-passo)
registrano anche gli accessi interni che servono per la prova di sicurezza.

Un’esecuzione è **massimale** quando è infinita oppure arriva a uno stato
da cui non può più avanzare. Per descriverla registriamo la traccia e l’esito. Distinguiamo il ritorno di un valore, l’errore, il blocco
imprevisto e la divergenza. Un programma diverge quando continua a eseguire
passi senza mai concludere il calcolo. Se i passi sono tutti interni,
la traccia visibile è vuota come per la restituzione immediata di una costante.
È l’esito a distinguere i due comportamenti.

Per la sicurezza controlliamo ogni prefisso dell’esecuzione. Per la
terminazione chiediamo che tutti i percorsi ammessi raggiungano un esito
finale consentito.

### Perché interpretazione e compilazione devono concordare?

Siano $S(P,x)$ il comportamento del sorgente, $I(P,x)$ quello
dell’interprete, $C(P)$ la traduzione e $M(B,y)$ l’esecuzione dell’immagine
$B$ sull’ingresso codificato $y$. Per una funzione deterministica ammessa,
con ingresso $x$ nel dominio e risorse sufficienti, chiediamo due teoremi
separati. Le proiezioni $\alpha_I$ e $\alpha_M$ riportano gli esiti e gli eventi al
livello del sorgente.

$$
\begin{aligned}
\text{Adeguatezza dell’interprete}\quad&
 \alpha_I(I(P,x))=S(P,x),\\
\text{Correttezza della compilazione}\quad&
 C(P)=B \implies \alpha_M(M(B,\mathrm{codifica}(x)))=S(P,x).
\end{aligned}
$$

Per un’espressione pura del primo nucleo il riferimento $S$ è l’esito di $D$
con traccia vuota. Per le funzioni totali occorre anche provare che la
compilazione riesca sul profilo promesso e che ogni ingresso ammesso dia un
ritorno. La seconda formula da sola sarebbe vera anche per un compilatore che
rifiutasse ogni programma. Per il frammento C1–C4 la specifica dimostra
l’esistenza della traduzione e la terminazione dei due modelli. Il
[passaggio al codice ARM64](semantica.md#obblighi-di-una-realizzazione)
richiede ulteriori lemmi di rappresentazione e di simulazione.

**Caso decisivo.** Riprendi la scelta che deve restituire 7. Un compilatore
che emettesse un ciclo infinito violerebbe la terminazione, anche se la frase
«quando entrambi terminano i risultati coincidono» restasse vera.
Un’istruzione macchina può anticipare un calcolo soltanto se preserva
la sicurezza e le osservazioni richieste.

L’[interprete](../../tale/interprete.py) opera già su una rappresentazione
elaborata dal compilatore. Un errore comune nella traduzione di una vista
potrebbe quindi far concordare entrambi sul byte sbagliato. La prova deve
partire dal significato della vista nel sorgente, prima della sua riduzione.

Gli ingressi esterni seguono il [contratto del processo](esecuzione.md#produrre-ed-eseguire-un-binario-decimale).
Per il canale scalare decimale una riga fuori dominio deve produrre il
rifiuto con codice 65. L’errore di lettura o di risorse ha una specifica
distinta. Il rifiuto della compilazione precede l’esecuzione del processo.

## Che cos’è un tipo?

La formazione dei tipi precede le equazioni C1–C4. Riportiamo qui il modello
dei valori necessario per interpretarle e le costruzioni che serviranno
per estendere il nucleo alle sequenze e alle risorse.

Distinguiamo il tipo scritto nel programma dalla sua interpretazione.
Il **giudizio di formazione** $\Gamma \vdash A\ \mathrm{tipo}$ stabilisce che $A$ è
un tipo ben formato. $\Gamma \vdash a : A$ è un **giudizio di tipo**.
Dice che, sotto le ipotesi e le dichiarazioni raccolte nel contesto $\Gamma$,
il termine $a$ ha tipo $A$.

Per interpretare un tipo chiuso, ossia privo di variabili libere,
scegliamo come primo modello una coppia

$$
[\![A]\!] = (|A|,\; \approx_A).
$$

- Il **supporto** $|A|$ è l’insieme dei valori ammessi. Per un tipo chiuso
  vale $|A|=S_A(\rho)$ in ogni ambiente $\rho$.
- La **relazione di equivalenza** $\approx_A$ stabilisce quando due valori
  sono uguali per quel tipo. Deve essere riflessiva, simmetrica e transitiva.
- Ogni operazione pura sul tipo deve **rispettare l’equivalenza**.
  Se $x \approx_A y$, una funzione pura e totale $f : A \to B$ deve
  soddisfare $f(x) \approx_B f(y)$.

Per un’operazione parziale anche il dominio deve rispettare l’equivalenza.
Se $x\approx_A y$, l’operazione è definita su entrambi o su nessuno dei due.
Nel primo caso le due immagini devono essere equivalenti. Per più argomenti si
applica il criterio componente per componente. Per esempio, ammettere soltanto le frazioni con denominatore divisibile per
tre separerebbe $(1,2)$ da $(3,6)$, due rappresentazioni dello stesso razionale.

Una coppia di questo genere si chiama *insieme munito di equivalenza*
(*setoid*). Possiamo pensare a due frazioni rappresentate da coppie di interi
con denominatore positivo. Le coppie $(1,2)$ e $(2,4)$ sono distinte.
Come numeri razionali sono equivalenti perché $1\cdot4=2\cdot2$. Leggere il numeratore
grezzo darebbe 1 e 2. Per renderlo un’operazione sui razionali dovremmo prima
scegliere una forma canonica, per esempio la frazione ridotta ai minimi termini.

La [dichiarazione nominale](tipologia.md) fissa inoltre il nome a cui
riferire il giudizio. Se due dichiarazioni presentano lo stesso insieme
munito della stessa equivalenza, puoi costruire un isomorfismo fra i loro
modelli. Per usare un termine della prima nella seconda devi ancora
tradurre il dato con un costruttore e dimostrare i requisiti della seconda.

La **specifica** di un tipo stabilisce come formarlo, come introdurre valori,
come eliminarli per ricavarne informazioni e
quali equazioni seguono dal calcolo. Per un prodotto $A \times B$ la coppia
$(a,b)$ introduce un valore. La prima proiezione lo usa. L’equazione
$\pi_1(a,b)=a$ segue dalla definizione della proiezione.

L’equivalenza matematica, l’uguaglianza per calcolo nel sistema di tipi
e la disponibilità di un confronto eseguibile sono questioni distinte.
Per esempio, un reale è **calcolabile** se un algoritmo totale fornisce per
ogni precisione naturale $p$ un razionale $q_p$ tale che
$|x-q_p| \le 2^{-p}$. La radice di 2 è calcolabile. L’uguaglianza esatta di due
reali calcolabili dati mediante tali algoritmi è in generale indecidibile.

Per i numeri, il [teorema di trasferimento](algebra.md#teorema-di-trasferimento)
indica quando puoi passare da un calcolo in $\mathbb Z$ alle operazioni su
$\mathbb I$. Come per le frazioni, devi prima scegliere quali operazioni
fanno parte dell’interpretazione del tipo.

### Come può un tipo dipendere da un valore?

Considera la [firma di restanti](dipendenti.md#ricavare-una-garanzia-esatta-da-una-relazione).
Se la lunghezza è 3, il numero di elementi già letti è compreso fra 0 e 3.
Se la lunghezza è 0, l’unica possibilità è 0. La stessa firma descrive
entrambe le situazioni.

Un **predicato** $P$ su $A$ è una proprietà di un elemento di $A$.
Un **tipo di raffinamento** raccoglie i valori di $A$ che la soddisfano.
La distinzione permette di passare dalla domanda «questo intero è un indice
valido?» al dato «possiedo un indice valido».

Un **tipo dipendente** si interpreta come una famiglia di tipi indicizzata
da un dato. Le due famiglie [Indice e Taglio](dipendenti.md#indice-e-taglio)
rispondono a domande diverse sulla stessa lunghezza. Puoi usare la posizione
finale per separare due porzioni di una sequenza. Per leggere un elemento
devi dimostrare di essere ancora prima della fine.

Per una sequenza vuota la proposizione «ogni indice valido è pari» è vera
per vacuità. Un contratto eseguibile che richiedesse un indice di quella
sequenza fallirebbe il [controllo del dominio](specifica.md#come-si-decide-se-un-programma-è-valido)
perché mancherebbe un ingresso ammesso.

### Quali costruzioni entrano nella teoria?

| Nome matematico | Notazione | Interpretazione |
| --- | --- | --- |
| Tipo unitario | $1$ | Un solo valore, utile quando conta soltanto la conclusione di un’operazione. |
| Tipo vuoto | $0$ | Nessun valore. Una funzione totale che vi restituisse un valore da un dominio abitato darebbe una contraddizione. |
| Prodotto cartesiano | $A \times B$ | Una coppia con una componente per ogni fattore. |
| Somma disgiunta | $A + B$ | Un valore accompagnato dall’indicazione dell’alternativa scelta. Anche in $A+A$ le due iniezioni sono distinte. |
| Tipo delle funzioni | $A \to B$ | Funzioni pure e totali che rispettano l’equivalenza. Due funzioni sono estensionalmente uguali se danno risultati equivalenti su ogni ingresso. |
| Tipo di raffinamento | $\{x : A \mid P(x)\}$ | Il sottodominio in cui vale il predicato $P$, stabile per equivalenza. |
| Somma dipendente | $\sum_{x:A} B(x)$ | Una coppia in cui il tipo del secondo valore dipende dal primo. |
| Prodotto dipendente | $\prod_{x:A} B(x)$ | Una funzione che per ogni $x$ produce un valore del tipo corrispondente $B(x)$. |

Per rappresentare la sequenza di lettere ABC scegli la coppia formata
dalla lunghezza 3 e dalla funzione che alle posizioni 0, 1 e 2 associa
rispettivamente A, B e C. È un esempio di
[coppia dipendente](dipendenti.md#costruire-e-usare-una-coppia-dipendente).
La definizione lascia aperta la scelta della rappresentazione in memoria.

Per un contesto variabile scriviamo $[\![A]\!]_\rho$ per il tipo
ottenuto assegnando valori $\rho$ alle variabili di $\Gamma$. La sostituzione di un
termine a una variabile deve corrispondere alla sostituzione del suo valore
nell’ambiente. Se $x \approx_A y$, la famiglia $B$ deve specificare un
**trasporto** $\tau_{xy}:B(x)\to B(y)$ che rispetti l’equivalenza. Il trasporto
lungo l’identità è l’identità e quello lungo due passi è la loro composizione,
a meno di equivalenza e indipendentemente da come si è provato $x\approx_A y$.

Le [leggi del trasporto](dipendenti.md#interpretare-una-famiglia-su-dati-equivalenti)
permettono di confrontare le seconde componenti di due coppie nella stessa
fibra. Per una [sezione](dipendenti.md#costruire-e-applicare-una-funzione-dipendente)
il confronto si fa punto per punto.

## Che cosa si può dedurre dagli assiomi?

Ogni **teoria assiomatica** specifica quali simboli si possono usare, quali
proposizioni si possono assumere in partenza e quali passaggi permettono
di dedurre nuove proposizioni. Indichiamo questi tre elementi con una firma di simboli $\Sigma$, assiomi $Ax$ e
regole di inferenza $R$. Scriviamo $T=(\Sigma,Ax,R)$. Una definizione introduce un nome per una
costruzione. Un assioma introduce una premessa ammessa senza derivazione.
Un teorema esige una derivazione. Un lemma è un teorema usato in una prova.

La scrittura $\Gamma \vdash_T P$ indica che $P$ è derivabile nella teoria $T$.
La scrittura $\Gamma \models_T P$ indica che $P$ vale in ogni modello di $T$ che
soddisfa $\Gamma$. Il passaggio dalla prima affermazione alla seconda richiede
un metateorema di **correttezza del sistema deduttivo**. Se il sistema deduttivo è corretto, esibire un modello dei suoi assiomi
basta per dimostrare la coerenza relativa. Infatti, derivando una proposizione
e la sua negazione, entrambe dovrebbero valere nel modello. La logica ordinaria
lo esclude.

### Una legge della libreria

Trasformare prima ciascun elemento e poi l’intera sequenza in un secondo
passaggio può richiedere spazio per i risultati intermedi. Per capire quando
si possono unire i due passaggi, riscriviamo il calcolo in termini delle
funzioni applicate a ciascun elemento.

Definiamo
la trasformazione di $(n,s)$ mediante $f$ come $(n,f\circ s)$. Applicando
prima $f:A\to B$ e poi $g:B\to C$ otteniamo $(n,g\circ(f\circ s))$. Per associatività
della composizione questo valore è uguale a $(n,(g\circ f)\circ s)$. La prova vale
anche per la sequenza vuota. La trasformazione mediante l’identità restituisce
la sequenza iniziale. Queste due leggi fanno della costruzione delle sequenze
un **funtore** sulla categoria dei tipi e delle funzioni pure totali del modello.
Queste leggi permettono di sostituire due trasformazioni successive con
un’unica trasformazione che applica la funzione composta. L’esempio seguente
mostra come passare dalla formula ai valori di una sequenza.

**Esempio puntuale.** Prendi la sequenza di due elementi $s(0)=3$,
$s(1)=5$, con $f(x)=x+1$ e $g(x)=2x$. Il primo attraversamento produce
4 e 6, il secondo 8 e 12. La funzione composta calcola $2(x+1)$ e dà
gli stessi due valori agli stessi indici. La prova generale confronta
$g(f(s(i)))$ con $(g\circ f)(s(i))$ per ogni indice valido. Nel caso
vuoto basta l’uguaglianza delle lunghezze e l’unicità della funzione con
dominio vuoto. Nel codice su interi occorre giustificare in particolare
la somma e il prodotto in entrambi i programmi.

## Dalla funzione pura alla vista

Un byte è un elemento di $\{0,\ldots,255\}$. Due viste possono mostrare gli
stessi byte e avere diritti diversi. Per interpretare una vista usiamo un
**tipo indicizzato dallo stato**. Nello stato $\sigma$ distinguiamo l’identità
delle allocazioni vive, i valori inizializzati e i permessi attivi.

Descriviamo una vista con origine $B$, base $a$, lunghezza $n$, modo
di accesso $m$ e identità del prestito $r$. Il suo indice $i$ individua
la posizione logica $(B,a+i)$. Per usare la vista occorre che il blocco sia
vivo, che l’intervallo resti entro la sua capienza e che il prestito autorizzi
l’operazione in quel punto del percorso. Per leggere un byte occorre inoltre
che il programma lo abbia già inizializzato.

Immagina due blocchi distinti che contengano entrambi il byte 17 in posizione
zero. Leggendo il primo byte di ciascun blocco ottieni lo stesso numero. Se modifichi il primo,
una vista sul secondo continua a leggere 17. Ecco perché, per decidere se due
accessi possono interferire, dobbiamo conoscere l’origine di ciascuna vista,
la posizione nel blocco e i permessi di cui dispone chi la usa.

Per una [funzione applicativa](algebra.md#funzioni-pure-e-funzioni-applicative)
che agisce sulla memoria il contratto mette in relazione stato iniziale,
risultato e stato finale. Il giudizio $\{P\}\ c\ \{v.Q(v)\}$ richiede che
da ogni stato ammesso da $P$ ogni passo sia sicuro e ogni ritorno con valore
$v$ soddisfi $Q(v)$ nello stato finale. La correttezza totale aggiunge
la terminazione. La [logica di separazione](permessi.md)
permette di precisare anche che cosa resta intatto.

### Seguire un taglio concreto

In questo programma il primo byte di uno spazio contiene il tono iniziale
e il secondo riceve il suo negativo. La vista di destra comincia alla base
1. Il suo indice 0 e l’indice 1 del proprietario individuano la stessa cella.

```tale
pubblica funzione taglio(tono: Intero da 0 a 255) restituisce Intero da 0 a 255
    garantisce { risultato == 255 - tono }
{
    sia dati = spazio(3)
    scrivi dati[0] = tono
    sia primo = osserva dati[0, 1]
    sia resto = modifica dati[1, 3]
    scrivi resto[0] = 255 - primo[0]
    dati[1]
}
```

Con tono 17 il secondo byte vale 238. La lettura conclusiva avviene dopo
l’ultimo uso di `resto`. Sposta l’estremo iniziale della seconda vista
da 1 a 0 e mantieni tutte le altre righe. Le viste ora condividono il primo
byte mentre la scrittura deve ancora leggerlo attraverso `primo`.
Il [controllo dei prestiti](viste.md) rifiuta la sovrapposizione.

Per spiegare il rifiuto conta le viste che coprono ogni posizione del
blocco. Nella versione iniziale ciascuna posizione appartiene a una
sola vista. Nella versione modificata la posizione zero appartiene a due
viste, una delle quali richiede accesso esclusivo.

### Il teorema di bipartizione

Siano $n$ la lunghezza di una vista e $p$ il punto di taglio, con
$0 \le p \le n$. Le posizioni sono intere. Indichiamo con $[a,b)$ le posizioni
$i$ tali che $a \le i < b$. La **funzione indicatrice** di un insieme $S$,
scritta $\mathbf{1}_S$, vale uno sui suoi elementi e zero altrove.

Per ogni $i \in \mathbb{Z}$ vale

$$
\mathbf{1}_{[0,n)}(i)
= \mathbf{1}_{[0,p)}(i) + \mathbf{1}_{[p,n)}(i).
$$

**Dimostrazione.** Fuori da $[0,n)$ entrambi gli addendi sono nulli.
Dentro, per la tricotomia dell’ordine, vale esattamente una delle condizioni
$i<p$ e $i\ge p$. Nel primo caso gli addendi valgono 1 e 0, nel secondo 0 e 1.
Questo conclude anche i casi $p=0$, $p=n$ e $n=0$.

**Corollari.** Il supporto della somma dà la copertura. L’assenza del
valore 2 dà la disgiunzione. Sommando su tutti gli indici otteniamo
l’additività della misura di conteggio, $n=p+(n-p)$. La sola uguaglianza
delle lunghezze è più debole. Con $n=2$ le porzioni $[0,1)$ e $[0,1)$ hanno
lunghezza complessiva 2 e lasciano scoperto il secondo byte.

### Dal conteggio ai permessi

Una posizione logica è una coppia $(B,i)$, dove $B$ identifica l’allocazione.
Una vista di origine $B$, base $a$ e lunghezza $n$ manda l’indice locale $i$
in $(B,a+i)$. Questa applicazione è iniettiva. Trasporta quindi la partizione
nelle porzioni disgiunte dello stesso blocco $[a,a+p)$ e $[a+p,a+n)$.
Due porzioni con le stesse lunghezze prese da un altro blocco violerebbero
questa corrispondenza.

Per modellare la scrittura esclusiva, rappresentiamo un permesso con
l’insieme finito delle posizioni che autorizza. Definiamo $P \oplus Q$ come
l’unione quando $P \cap Q = \varnothing$. Negli altri casi l’operazione è indefinita.
È un **monoide commutativo parziale** con unità $\varnothing$. Le due associazioni
di tre insiemi sono definite esattamente quando gli insiemi sono a due a due
disgiunti e danno allora la stessa unione.

Se il chiamante dispone del permesso esclusivo sull’intera porzione,
il teorema giustifica la scomposizione $P=P_1 \oplus P_2$. Il padre sospende
gli accessi incompatibili mentre i due prestiti sono attivi. Per ricomporli
occorre recuperare anche i permessi delle viste derivate. L’inizializzazione
di ogni byte resta quella prodotta dalle scritture. L’unione dei permessi
non inizializza alcun byte.

Il modello distingue il permesso sui byte dal titolo sul blocco e dai
prestiti ancora vivi. Una vista vuota consente zero accessi. Un suo uso
futuro può comunque impedire il trasferimento del proprietario, come nel
[controllore dei prestiti](../../tale/prestiti.py). La lettura condivisa
richiede una regola separata perché più lettori possono osservare la stessa
cella.

L’operazione di divisione dovrà produrre due viste modificabili per ogni
taglio, conservando origine, permessi, inizializzazione e durata.
La prova simbolica dovrà valere anche oltre il limite di 64 percorsi del
[modello corrente](permessi.md). Il compilatore dovrà rifiutare un
estremo che duplica un byte, un’origine sostituita e una scrittura
incompatibile anche attraverso una vista derivata.

**Controllo su tre byte.** Per $n=3$ e $p=1$ le indicatrici, lette sugli
indici $0,1,2$, sono $(1,0,0)$ e $(0,1,1)$. La somma è $(1,1,1)$.
Cambiare la seconda porzione in $[0,2)$ conserva la somma delle lunghezze
ma produce $(2,1,0)$. Il valore 2 segnala due permessi sul primo byte
e lo zero segnala che l’ultimo è andato perso. La prova simbolica distingue
queste due violazioni anche per intervalli della stessa lunghezza.

Il capitolo sugli [assiomi elettronici](elettronica.md) segue il valore dal segnale al risultato osservabile.

## Che cosa dovrà controllare il nucleo?

Chi legge una dimostrazione accettata dal controllore deve poter risalire
alle ipotesi da cui dipende la conclusione. Per esempio, un teorema
sulla divisione di un intervallo in due parti deve restare valido se cambiamo
il modello del registro. Una conclusione sul tempo entro cui il registro
presenta il nuovo bit dipende invece dal profilo elettronico adottato.
Per ogni enunciato elenchiamo perciò le ipotesi necessarie e identifichiamo
i passaggi che le impiegano.

| Enunciato | Dipendenze ammesse nel primo profilo |
| --- | --- |
| Il taglio divide esattamente tutti gli indici. | Ordine degli interi, definizione di intervallo e funzione indicatrice. |
| Le due porzioni hanno permessi di scrittura separati. | Bipartizione, identità dell’allocazione, iniettività della posizione e regola di composizione dei permessi esclusivi. |
| Il registro restituisce il bit del confronto al tempo stabilito. | E1–E3 e le condizioni del collegamento e dei tempi dichiarate in [Dal segnale al bit](elettronica.md). |
| L’interprete a continuazioni conserva l’esito delle espressioni scalari. | C1–C4, tipi delle continuazioni e induzione sulla derivazione di tipo. |
| Il codice a pila conserva l’esito delle espressioni scalari. | C1–C4, rappresentazione dei valori e lemma del seguito per G1–G4. |
| Il processo compilato conserva l’esito di TALE. | Correttezza della traduzione, profilo architetturale, caricamento, risorse e protocollo di ingresso e uscita. |

Ogni teorema esportato dovrà riportare l’enunciato, le definizioni,
la derivazione e tutte le ipotesi da cui dipende, comprese quelle dei lemmi.
La bipartizione aritmetica deve restare dimostrabile anche togliendo tutti
gli assiomi elettronici. Un lemma sul campionamento deve dichiarare E2 o
derivarlo da ipotesi più fini. Aggiungere una dipendenza elettronica nascosta
a una prova aritmetica deve bastare a respingerne l’importazione.

Il [nucleo](verifica.md#ricontrollare-una-derivazione-con-il-nucleo) dovrà essere
esteso per ricontrollare questi giudizi. Per la divisione di una vista
chiediamo una sola prova simbolica dei permessi per tutti i 4097 tagli di
un blocco da 4096 byte, compresi i due casi con una parte vuota.
