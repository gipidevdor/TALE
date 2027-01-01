<!-- SPDX-License-Identifier: Apache-2.0 -->

# Fondamenti della teoria dei tipi

Quale informazione ti dà il tipo di una somma? Riprendi il
[calcolo del successivo](algebra.md#tre-firme-per-il-successivo).
Per `Intero64` sappiamo quali valori possono avere gli operandi. Per
escludere un errore dobbiamo anche controllare il risultato. Costruiamo
l’albero che assegna un tipo al calcolo e poi cerchiamo nella firma i
vincoli che ne garantiscono la sicurezza.

## Leggere un giudizio

Considera una funzione che somma un’unità soltanto ai valori positivi.
Nell’esempio scegliamo la base `Intero64`. La firma ne esclude il massimo
e promette un intero positivo. Per leggere la grafia degli esempi eseguibili
vedi la [specifica](specifica.md#valori-e-rappresentazioni-nella-0-1-0).

```tale
pubblica funzione aumenta(x: Intero da 0 a 9223372036854775806)
    restituisce Intero da 1 a 9223372036854775807
    garantisce { risultato == se x > 0 { x + 1 } altrimenti { 1 } }
{
    se x > 0 { x + 1 } altrimenti { 1 }
}
```

Per 0, 1 e 9223372036854775806 ottieni 1, 2 e 9223372036854775807.
Alza il massimo di ingresso a 9223372036854775807. Per questo nuovo
ingresso la somma ha ancora tipo intero. Il compilatore rifiuta il programma
perché il risultato matematico supera il massimo rappresentabile.

Un **giudizio** è un’affermazione fatta secondo le regole di una teoria.
Pensa alla differenza fra dichiarare `x: Intero64` e osservare che, in
una particolare chiamata, `x` vale 4. La dichiarazione puoi usarla per
controllare il corpo della funzione prima di scegliere un ingresso. Per
eseguire il corpo ti occorre invece un valore concreto.

Il segno $\vdash$ si legge «si deriva». Alla sua sinistra sta il
**contesto** $\Gamma$, che elenca le dichiarazioni disponibili. A destra
trovi ciò che devi stabilire. Usiamo $I$ per il tipo degli interi di
macchina e $L$ per quello dei valori logici.

| Giudizio | Domanda |
| --- | --- |
| $\vdash \Gamma\ \mathrm{contesto}$ | Ogni dichiarazione può essere letta con i nomi già introdotti? |
| $\Gamma \vdash A\ \mathrm{tipo}$ | Il tipo $A$ è ben formato qui? |
| $\Gamma \vdash t : A$ | Il termine $t$ ha tipo $A$ in questo contesto? |
| $\Gamma \vdash t \equiv u : A$ | Le regole di calcolo identificano i due termini al tipo $A$? |
| $\Gamma \vdash A \equiv C\ \mathrm{tipo}$ | I due tipi coincidono per calcolo? |

Un contesto vuoto è valido. Se $A$ è un tipo in $\Gamma$ e il nome $x$
è nuovo, possiamo estendere il contesto con $x:A$. Le dichiarazioni hanno
un ordine. In $n:I,\ p:[0,n]$ il secondo tipo usa il nome introdotto dal
primo. Lo scambio richiederebbe di sapere già che cosa indica $n$.

## Costruire un albero di derivazione

Leggi una regola in due direzioni. Dal basso verso l’alto parti da ciò
che vuoi dimostrare e risali alle condizioni necessarie per applicare la
regola. Dall’alto verso il basso controlli che ciascuna condizione sia
soddisfatta e ricavi la conclusione. La linea orizzontale separa le premesse,
sopra la linea, dalla conclusione, sotto la linea.

Quando applichi questa procedura alla conclusione di un’altra regola ottieni
un albero. Ogni nodo indica un giudizio e i suoi figli indicano le premesse
usate per derivarlo. Una regola priva di premesse chiude un ramo dell’albero
con una foglia. Per esempio, un letterale
intero rappresentabile ha tipo $I$ in ogni contesto valido. La regola
della variabile recupera il tipo dalla dichiarazione.

$$
\frac{x:A\ \in\Gamma}{\Gamma\vdash x:A}
\qquad
\frac{\Gamma\vdash u:I\qquad\Gamma\vdash v:I}
     {\Gamma\vdash u+v:I}
$$

Nel corpo di `aumenta` puoi dimenticare temporaneamente gli estremi e
usare $\Gamma=(x:I)$ per dedurre il tipo di base. La stessa variabile compare
nella guardia e nella somma. Le due derivazioni sono

$$
\frac{\Gamma\vdash x:I\qquad\Gamma\vdash 0:I}
     {\Gamma\vdash x>0:L}
\qquad
\frac{\Gamma\vdash x:I\qquad\Gamma\vdash 1:I}
     {\Gamma\vdash x+1:I}.
$$

Combina le conclusioni con il tipo del valore alternativo.

$$
\frac{\Gamma\vdash x>0:L\qquad\Gamma\vdash x+1:I\qquad\Gamma\vdash 1:I}
     {\Gamma\vdash \mathrm{se}\ (x>0)\ \mathrm{allora}\ (x+1)\ \mathrm{altrimenti}\ 1:I}
$$

La prima premessa stabilisce che il confronto ha tipo `Logico`. La seconda e
la terza assegnano il tipo `Intero64` rispettivamente al ramo vero e al ramo
falso. Sostituisci l’ultimo `1` del corpo con `falso`. La terza premessa viene meno
anche se restringi il dominio ai soli interi positivi. Il controllo
dei tipi esamina entrambi i rami. La [prova di sicurezza](verifica.md)
segue invece la guardia per stabilire quando si calcola la somma.

Indichiamo con $M=2^{63}-1$ il massimo di `Intero64`. Nel ramo che esegue
la somma, la condizione e la firma insieme ci danno $1\le x\le M-1$.
Sommando uno ottieni $2\le x+1\le M$. Nel ramo opposto l’unico ingresso
possibile è zero e la funzione restituisce 1. Entrambi gli esiti rientrano nel tipo
di ritorno.

Puoi ora distinguere due conclusioni. L’albero di derivazione mostra che il
risultato della scelta ha tipo `Intero64`. Il ragionamento sui due intervalli
mostra che il risultato è positivo e rappresentabile. Questa proprietà più
precisa è il [raffinamento della firma](dipendenti.md).

## Dalla regola al significato

Il giudizio $\Gamma\vdash t:A$ appartiene alla sintassi della teoria.
La scrittura $\Gamma\models P$ significa che la proprietà $P$ è vera per
ogni assegnazione ammessa nel modello. Con una sola assegnazione puoi smentire
questa affermazione. Per esempio, nel contesto $x:I$ la scelta $x=0$ basta a
smentire $x>0$. Per stabilire invece che $x+1>0$ per ogni $x$ del ramo positivo
devi usare i limiti ricavati dalla firma e dalla condizione. Per collegarli occorre provare che
le regole conservano la validità. Per esempio, se un ambiente associa a
$x$ un intero e il confronto denota l’ordine fra interi, $x>0$ produce
un valore del supporto di $L$. Per la somma fra interi di macchina il
modello del calcolo ammette anche l’errore aritmetico. I limiti appena
dedotti escludono quell’esito su questo ramo.

Come si introduce un nuovo tipo nella teoria? Prima stabilisci quando il
tipo è ben formato. Poi spieghi come costruire un valore di quel tipo, come
estrarne informazioni e come si semplifica un’osservazione applicata a un
valore appena costruito. La tabella mostra le quattro regole per il prodotto
cartesiano, che rappresenta una [struttura](tipi.md) con due campi.

| Regola | Che cosa autorizza |
| --- | --- |
| Formazione | Da due tipi $A$ e $C$ costruisci il tipo $A\times C$. |
| Introduzione | Da $a:A$ e $c:C$ ottieni $(a,c):A\times C$. |
| Eliminazione | Da $p:A\times C$ ricavi $\pi_1(p):A$ e $\pi_2(p):C$. |
| Calcolo | $\pi_1(a,c)\equiv a$ e $\pi_2(a,c)\equiv c$. |

Una **proiezione** estrae una delle due componenti di una coppia.
Per esempio, nella coppia $(3,4)$ la prima proiezione restituisce 3 e la
seconda restituisce 4.
L’eliminazione ci assicura che il valore estratto ha il tipo previsto per il
primo campo. La regola di calcolo precisa *quale* valore di quel tipo otteniamo.
Se invertissimo le proiezioni dei due campi interi, entrambe le letture
restituirebbero ancora un intero. Per accorgersi dello scambio occorre
confrontare i valori ottenuti con quelli prescritti dalla regola di calcolo.

Il tipo unitario $\mathbf{1}$ ha un solo valore. Il tipo vuoto $\mathbf{0}$
non ha costruttori. Se in un contesto disponi di un termine di
$\mathbf{0}$, puoi derivare qualsiasi conclusione ben formata in quel
contesto. Per capire questa regola, prova a elencare i casi
che una funzione con argomento di tipo vuoto dovrebbe gestire. L’elenco
è vuoto, quindi la funzione è definita su tutto il suo dominio anche senza
fornire un ramo per costruire un risultato concreto.

Per una somma disgiunta $A+C$ devi invece coprire
entrambi i casi. Anche se $A=C$, l’etichetta decide quale ramo eseguire.
Ritrovi questa regola in [esamina](varianti.md).

## Sostituire senza cambiare il significato dei nomi

Se una derivazione usa $x:A$ e disponi di $a:A$, puoi sostituire $a$
a ogni occorrenza libera di $x$. Devi sostituire anche nei tipi o nelle
altre dichiarazioni che dipendono da $x$. Nella forma più breve il lemma è

$$
\frac{\Gamma,x:A\vdash t:C(x)\qquad\Gamma\vdash a:A}
     {\Gamma\vdash t[a/x]:C(a)}.
$$

Leggi $t[a/x]$ come «in $t$ metti $a$ al posto di $x$». Per vedere il rischio
di cattura prendi la funzione matematica $\lambda y.\,x+y$ e sostituisci
a $x$ il nome esterno $y$. Rinomina prima il parametro interno in $z$.
Ottieni $\lambda z.\,y+z$. Con $y=3$ e argomento 4 il risultato è 7.
Una sostituzione testuale produrrebbe $\lambda y.\,y+y$ e darebbe 8.

La dichiarazione che segue $x$ rende visibile il motivo per cui occorre
sostituire anche nei tipi. In $n:I,\ p:[0,n]$ la sostituzione di 3 a $n$
lascia $p:[0,3]$. Una derivazione che conservasse $p:[0,n]$ dopo aver tolto
$n$ dal contesto conterrebbe un estremo senza dichiarazione.

Nel modello la sostituzione deve coincidere con l’estensione dell’ambiente.
Se $\rho$ assegna valori ai nomi di $\Gamma$, il tipo $C(a)$ si interpreta
come $C(x)$ nell’ambiente che associa a $x$ il valore di $a$ in $\rho$.
Questo legame giustifica l’uso degli argomenti effettivi nei
[contratti di chiamata](funzioni.md).

## Decidere una conversione

Due termini sono *uguali per calcolo* se le regole pubblicate permettono
di ridurli a forme che coincidono, a meno dei nomi legati.
Per esempio $\pi_1(3,4)\equiv 3$. La conversione permette di cambiare
il tipo atteso durante il controllo.

$$
\frac{\Gamma\vdash t:A\qquad\Gamma\vdash A\equiv C\ \mathrm{tipo}}
     {\Gamma\vdash t:C}
$$

Distingui questa regola da un’uguaglianza da dimostrare. Qui scegli per i naturali un’addizione definita per ricorsione sul secondo argomento.
Allora $n+0\equiv n$ e $n+\mathrm{succ}(m)\equiv\mathrm{succ}(n+m)$.
Finché $n$ è una variabile libera, nessuna delle due regole stabilisce
come ridurre $0+n$. Per applicare la prima dovresti sapere che $n$ è zero.
Per applicare la seconda dovresti sapere che è il successore di un naturale.
Per provare $0+n=n$ usa l’induzione. Queste equazioni riguardano i naturali
matematici e la scelta della loro definizione. In TALE `==` è un
[confronto eseguibile](espressioni.md).

## Formare universi e famiglie

Considera una funzione matematica che, ricevuto un tipo $A$, restituisce
il tipo delle coppie $A\times A$. Per dichiarare quali argomenti accetta
la funzione dobbiamo saper parlare di un insieme di tipi. Chiamiamo
**universo** un tipo i cui elementi sono a loro volta tipi.

Nella teoria di base gli universi sono predicativi. Quando formiamo un tipo
quantificando su tutti i tipi di un universo, teniamo conto del livello
dell’universo su cui quantifichiamo. L’universo stesso appartiene al livello
successivo nella gerarchia.

$$
\mathcal U_i : \mathcal U_{i+1}
$$

Per un tipo $A:\mathcal U_i$ e una famiglia $B(x):\mathcal U_j$ in un
contesto esteso con $x:A$, si possono formare

$$
\prod_{x:A} B(x) : \mathcal U_{\max(i,j)}
\qquad
\sum_{x:A} B(x) : \mathcal U_{\max(i,j)}.
$$

Il primo tipo raccoglie funzioni con risultato dipendente dall’argomento,
il secondo coppie in cui il primo valore determina il tipo del secondo.
Quando $B$ è costante recuperi la freccia ordinaria e il prodotto di due
tipi. Per esempio, se $A:\mathcal U_0$ e $B(x):\mathcal U_0$, anche la
somma dipendente appartiene a $\mathcal U_0$.

Ora considera la funzione $\lambda X.\,\lambda x.\,x$ che riceve un tipo
piccolo $X$ e restituisce la sua funzione identità. Il suo tipo appartiene
al livello successivo

$$
\prod_{X:\mathcal U_0}(X\to X):\mathcal U_1.
$$

Il dominio è qui $\mathcal U_0$ stesso. Quindi $i=1$, mentre il corpo
$X\to X$ ha livello $j=0$. La regola usa $\max(1,0)=1$. La regola di
formazione degli universi respinge $\mathcal U_i:\mathcal U_i$.

## Derivare una legge per induzione

Nel nucleo i naturali hanno due costruttori, $0$ e
$\mathrm{succ}$. Per una proprietà $P$ dei naturali, il principio di
induzione richiede un valore $b:P(0)$ e un passo $s$ che per ogni $k$
trasformi una prova di $P(k)$ in una di $P(\mathrm{succ}(k))$.

$$
\frac{b:P(0)\qquad s:\prod_{k:\mathbb N}(P(k)\to P(\mathrm{succ}(k)))}
     {\mathrm{ind}(P,b,s):\prod_{n:\mathbb N}P(n)}
$$

A zero l’induzione restituisce $b$. Sul successore di $k$ applica $s$
a $k$ e al risultato dell’induzione su $k$. Per $P(n)$ scegli ora
l’identità fra $0+n$ e $n$ promessa sopra.

1. Per zero la riduzione dà $0+0\equiv 0$. La riflessività fornisce la prova.
2. Supponi provata l’identità per $k$. Applicando il successore ai due lati
   ottieni l’identità fra $\mathrm{succ}(0+k)$ e $\mathrm{succ}(k)$.
3. Per la regola di calcolo della somma puoi sostituire il primo membro
   con $0+\mathrm{succ}(k)$. Hai così il passo per ogni $k$.

Ogni applicazione ricorsiva consuma una parte strutturalmente più piccola.
Il progetto esclude definizioni circolari e tipi induttivi in cui il tipo
da definire compare in posizione negativa, per esempio come argomento di
una funzione contenuta nel suo stesso costruttore. Il controllo della
[ricorsione](ricorsione.md) lavora sulle misure ammesse dalla lingua.

Nella formula $0+n=n$ il segno di uguaglianza indica una proprietà di cui
costruire una prova. Il simbolo $\equiv$ indica invece una riduzione ammessa dalle regole.
Il capitolo [Tipi dipendenti e intervalli](dipendenti.md) usa un’altra
relazione, l’inclusione fra insiemi di valori. Una prova di inclusione
può autorizzare il passaggio a un tipo più ampio lasciando invariato
l’intero che lo rappresenta.

## Identità e trasporto

Nel sistema la prova $p:\mathrm{Id}_A(x,y)$ autorizza il passaggio
da una famiglia sopra $x$ alla stessa famiglia sopra $y$. Per una famiglia
$C$ su $A$ e un dato $u:C(x)$ ottieni

$$
\mathrm{trasporta}(C,p,u):C(y).
$$

Il costruttore $\mathrm{rifl}(x)$ dimostra $\mathrm{Id}_A(x,x)$. Per
$\mathrm{rifl}(x)$ il trasporto si riduce a $u$. Questa regola segue
dall’eliminatore di identità, spesso chiamato $J$. Fissato $x$, per dare
un termine di $D(y,p)$ per ogni $y$ e ogni $p:\mathrm{Id}_A(x,y)$ basta
costruire il caso $D(x,\mathrm{rifl}(x))$. Scegli
$D(y,p)=C(x)\to C(y)$ e nel caso riflessivo usa la funzione identità.
Applicando il termine ottenuto a $u$ ricavi il trasporto.

Se la lunghezza di una sequenza è espressa come $0+n$ e vuoi descriverla con il solo $n$, puoi impiegare
la derivazione per induzione appena costruita. La conversione automatica
segue le equazioni di riduzione. Il trasporto esplicito registra quale
prova hai usato per cambiare l’indice del tipo.

## Che cosa dovrà garantire il controllore

L’elaboratore potrà cercare parametri impliciti e suggerire prove. Il
controllore dovrà ricevere un termine esplicito. In un verso sintetizza
un tipo leggendo il termine. Nell’altro controlla un termine rispetto al
tipo atteso. Per una coppia dipendente il tipo atteso indica quale famiglia usare per il
secondo dato. Se la prima componente è una lunghezza e la seconda un indice a partire da zero,
il controllore legge prima la lunghezza, poi la sostituisce nel tipo
dell’indice. Quando la lunghezza è 3, l’indice 2 supera il controllo e
l’indice 3 viene respinto. Un argomento irrisolto o un’ipotesi fuori ambito
impedisce di concludere.

| Proprietà da dimostrare | Domanda da porre al controllore |
| --- | --- |
| Sostituzione | Inserire un termine ben tipato conserva il giudizio e le dipendenze? |
| Conservazione | Dopo un passo di riduzione il termine ha ancora il tipo dichiarato? |
| Normalizzazione | Ogni termine ben tipato del frammento di prova raggiunge una forma normale? |
| Canonicità | Ogni naturale chiuso in forma normale è zero o un successore? |
| Decidibilità della conversione | Il confronto per calcolo termina e risponde secondo le regole? |
| Correttezza e completezza del controllo | Il controllore accetta esattamente i giudizi derivabili nel frammento esplicito? |

Queste proprietà richiedono derivazioni per il sistema specifico. Un limite
di tempo esaurito lascia il controllo inconcluso. Per un’estensione cubica
occorre anche definire intervallo, facce, composizione e trasporto e ripetere
le prove sulla normalizzazione e sulla conversione.

Il capitolo sui [tipi dipendenti](dipendenti.md) applica questi giudizi a una
firma eseguibile e a una prova locale. Gli [assiomi del calcolo](teoria.md)
fissano quali equazioni usare. La [semantica](semantica.md) spiega quali
obblighi restano per interprete e compilatore.
