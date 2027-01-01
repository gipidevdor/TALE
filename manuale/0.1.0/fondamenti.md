<!-- SPDX-License-Identifier: Apache-2.0 -->

# Fondamenti della teoria dei tipi

Che cosa hai dimostrato quando assegni il tipo `Intero` a una somma?
Sai quali valori richiede l’operazione e quale tipo avrà il valore prodotto.
Per sapere se la somma riesce devi ancora controllare i limiti degli operandi.

Partiamo da un programma accettato oggi. Costruiamo poi le regole matematiche
che permetterebbero di spiegare e controllare una derivazione di tipo.
Le formule di questo capitolo appartengono alla **teoria proposta**. La
[grammatica](grammatica.md) descrive le forme che puoi già scrivere in TALE.

## Leggere un giudizio

Salva in `aumenta.tale` una funzione che somma un’unità soltanto ai valori
positivi. La firma esclude il massimo intero e promette un intero positivo.

```tale
pubblica funzione aumenta(x: Intero da 0 a 9223372036854775806)
    restituisce Intero da 1 a 9223372036854775807
    garantisce { risultato == se x > 0 { x + 1 } altrimenti { 1 } }
{
    se x > 0 { x + 1 } altrimenti { 1 }
}
```

```sh
./talec aumenta.tale --verifica
printf '0\n1\n9223372036854775806\n' | ./talec aumenta.tale
```

Ottieni 1, 2 e 9223372036854775807. Cambia nello stesso file solo il
massimo di ingresso in 9223372036854775807. L’addizione viene ancora letta
come somma di interi. Per il nuovo massimo supera i 64 bit.

Un **giudizio** è un’affermazione fatta secondo le regole di una teoria.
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

Una linea orizzontale separa le premesse sopra dalla conclusione sotto.
Una regola senza premesse introduce una foglia. Per esempio, un letterale
intero rappresentabile ha tipo $I$ in ogni contesto valido. La regola
della variabile recupera il tipo dalla dichiarazione.

$$
\frac{x:A\ \in\Gamma}{\Gamma\vdash x:A}
\qquad
\frac{\Gamma\vdash u:I\qquad\Gamma\vdash v:I}
     {\Gamma\vdash u+v:I}
$$

Per il tipo di base nel corpo di `aumenta` prendi $\Gamma=(x:I)$. La stessa variabile serve per
la guardia e per la somma. Le due derivazioni sono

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

Il primo figlio deve dare un logico. Gli altri due devono avere lo stesso
tipo. Sostituisci l’ultimo 1 del corpo con `falso`. La terza premessa fallisce
anche se restringi il parametro a valori strettamente positivi. Il controllo
dei tipi esamina entrambi i rami. La [prova di sicurezza](verifica.md)
segue invece la guardia per stabilire quando si calcola la somma.

Nel ramo positivo, chiamato $M$ il massimo intero, hai $1\le x\le M-1$.
Sommando uno ottieni $2\le x+1\le M$. Nel ramo opposto l’unico ingresso
possibile è zero e l’esito vale 1. Entrambi gli esiti rientrano nel tipo
di ritorno. Il primo passaggio usa il tipo ordinario dell’espressione,
il secondo il [raffinamento della firma](dipendenti.md).

## Dalla regola al significato

Il giudizio $\Gamma\vdash t:A$ appartiene alla sintassi della teoria.
La scrittura $\Gamma\models P$ afferma invece che ogni assegnazione
ammessa nel modello soddisfa $P$. Per collegarli occorre provare che
le regole conservano la validità. Per esempio, se un ambiente associa a
$x$ un intero e il confronto denota l’ordine fra interi, $x>0$ produce
un valore del supporto di $L$. Per la somma fra interi di macchina il
modello del calcolo ammette anche l’errore aritmetico. I limiti appena
dedotti escludono quell’esito su questo ramo.

Una specifica di tipo risponde a quattro domande. Per il prodotto, che
modella una [struttura](tipi.md) con due campi, puoi rispondere così.

| Regola | Che cosa autorizza |
| --- | --- |
| Formazione | Da due tipi $A$ e $C$ costruisci il tipo $A\times C$. |
| Introduzione | Da $a:A$ e $c:C$ ottieni $(a,c):A\times C$. |
| Eliminazione | Da $p:A\times C$ ricavi $\pi_1(p):A$ e $\pi_2(p):C$. |
| Calcolo | $\pi_1(a,c)\equiv a$ e $\pi_2(a,c)\equiv c$. |

Il tipo unitario $\mathbf{1}$ ha un solo valore. Il tipo vuoto $\mathbf{0}$
non ha costruttori. Un termine di $\mathbf{0}$ in un contesto autorizza una
conclusione di qualsiasi tipo ben formato in quel contesto, perché manca
un caso da trattare. Per una somma disgiunta $A+C$ devi invece coprire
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

Distingui questa regola da un’uguaglianza da dimostrare. Nella teoria
proposta scegli per i naturali una somma che riduce sul secondo argomento.
Allora $n+0\equiv n$ e $n+\mathrm{succ}(m)\equiv\mathrm{succ}(n+m)$.
Con $n$ libero, $0+n$ attende di sapere se $n$ sia zero o un successore.
Per provare $0+n=n$ usa l’induzione. Queste equazioni riguardano i naturali
matematici e la scelta della loro definizione. In TALE `==` è un
[confronto eseguibile](espressioni.md).

## Formare universi e famiglie

La teoria proposta usa universi predicativi. Un universo raccoglie tipi
di un dato livello. Lo stesso universo appartiene al livello successivo.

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
coppia dipendente ha tipo in $\mathcal U_0$. Se al posto di $A$ metti
$\mathcal U_0$ stesso, la quantificazione sui tipi piccoli richiede il
livello 1. Si respinge $\mathcal U_i:\mathcal U_i$.

## Derivare una legge per induzione

Nel nucleo proposto i naturali hanno due costruttori, $0$ e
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
una funzione contenuta nel suo stesso costruttore. L’attuale controllo della
[ricorsione](ricorsione.md) lavora sulle misure ammesse dalla lingua.

## Identità e trasporto

Nel sistema proposto la prova $p:\mathrm{Id}_A(x,y)$ autorizza il passaggio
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

Se la lunghezza di una sequenza passa da $0+n$ a $n$, puoi impiegare
la derivazione per induzione appena costruita. La conversione automatica
segue le equazioni di riduzione. Il trasporto esplicito registra quale
prova hai usato per cambiare l’indice del tipo.

## Che cosa dovrà garantire il controllore

L’elaboratore potrà cercare parametri impliciti e suggerire prove. Il
controllore dovrà ricevere un termine esplicito. In un verso sintetizza
un tipo leggendo il termine. Nell’altro controlla un termine rispetto al
tipo atteso. Per una coppia dipendente il tipo atteso indica quale famiglia
usare sul secondo dato. Un argomento irrisolto o un’ipotesi fuori ambito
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
