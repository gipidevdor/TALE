<!-- SPDX-License-Identifier: Apache-2.0 -->

# Fondamenti della teoria dei tipi

Quale informazione ti dà il tipo di una somma? Riprendi il
[calcolo del successivo](algebra.md#tre-firme-per-il-successivo).
Per `Intero64` sappiamo quali valori possono avere gli operandi. Per
escludere un errore dobbiamo anche controllare il risultato. Costruiamo
l’albero che assegna un tipo al calcolo e poi cerchiamo nella firma i
vincoli che ne garantiscono la sicurezza.

## Leggere un giudizio

La [teoria degli insiemi](teoria.md#logica-e-teoria-degli-insiemi)
ci serve per interpretare i valori. La teoria dei tipi detta le regole
con cui formiamo le frasi del programma. Per esempio, anche se scegliamo
l’insieme vuoto per rappresentare sia lo zero naturale sia un’etichetta
logica falsa, sommare uno a un valore logico resta un errore di tipo.
Ogni operazione dichiara a quali tipi si applica.

Considera una funzione che restituisce 1 per zero e aumenta di un’unità
ogni ingresso positivo ammesso. Nell’esempio scegliamo la base `Intero64`. La firma ne esclude il massimo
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

### Dati e giudizi della revisione

**Proposta R1.** Il **termine** è un’espressione del linguaggio.
Il **valore** è un dato semantico. Un **tipo** è un oggetto formale.
Le sue regole specificano come dichiararlo e come costruire, usare,
confrontare e convertire i suoi valori. Il **supporto**
$S_T(\rho)$ è l’insieme dei valori di $T$ ammessi in un ambiente $\rho$.
Per il secondo parametro di [residuo](../../esempi/residuo.tale) il supporto
è l’intervallo da zero al valore del primo parametro.
La **base** $B$ fissa il supporto $S_B$ e le operazioni con i rispettivi
domini. Per i tipi nominali si conserva anche l’identità della dichiarazione.
Per le viste si controllano inoltre effetti, permessi e durate.

Una [tipologia](tipologia.md) introduce un tipo nominale o una famiglia
di tipi nominali. Un **elemento** è un valore di un’istanza ben formata.
Fissata un’istanza
$T$, siano $R_T$ i dati validi e $\approx_T$ l’equivalenza fra questi dati.
Il supporto astratto si identifica con $R_T/{\approx_T}$, mantenendo
l’identità di $T$. Un’operazione pura sui rappresentanti induce una funzione
parziale sugli elementi se, per ingressi equivalenti, è definita su entrambi
o su nessuno e nel primo caso produce risultati equivalenti. Infatti, la
prima condizione rende il dominio indipendente dalla scelta del rappresentante
e la seconda rende unica la classe del risultato.

Una **rappresentazione** per una piattaforma o un canale sceglie un insieme
di codici validi $V$, una codifica totale sui valori rappresentabili e
una decodifica definita esattamente su $V$. Chiediamo
$\mathrm{dec}(\mathrm{cod}(v))=v$ e, per ogni $b\in V$,
$\mathrm{cod}(\mathrm{dec}(b))$ uguale al codice canonico di $b$.
Per esempio, nel formato di una parola per un valore logico accettiamo 0 e 1,
decodificati rispettivamente in `falso` e `vero`. La parola 2 è invalida.
Una **risorsa** comprende l’origine, la porzione, il diritto di accesso e
la sua durata. Anche decodificando correttamente un indirizzo resta da
controllare se il prestito autorizzi la lettura nello stato corrente.

| Giudizio | Significato nella proposta |
| --- | --- |
| $\vdash\Gamma\ \mathrm{contesto}$ | L’elenco statico delle dichiarazioni è ben formato. |
| $\Gamma\vdash T\ \mathrm{tipo}$ | $T$ usa soltanto dati visibili e ammessi. |
| $\Gamma\vdash e:T$ | Si deriva il tipo di $e$. Le operazioni parziali lasciano obblighi di sicurezza. |
| $\rho\models\Gamma$ | L’ambiente assegna a ogni nome un valore nel supporto dichiarato, interpretato sui parametri precedenti. |
| $\Gamma,C\models P$ | Per ogni $\rho\models\Gamma$ che soddisfa le ipotesi di percorso $C$ vale $P$. |
| $\Gamma\vdash A\equiv B$ | I tipi coincidono per calcolo. |
| $\Gamma\vdash A<:B$ | Il passaggio da $A$ a $B$ è giustificato dalle regole di sottotipaggio. |
| $\rho\vdash e\Downarrow v$ | La valutazione termina con il valore $v$. |

Il contesto vuoto è ammesso e lo soddisfa l’ambiente vuoto. Le due regole
seguenti estendono rispettivamente le dichiarazioni e l’ambiente. In
entrambe $x$ deve essere un nome nuovo e i nomi liberi di $T$ devono essere già
dichiarati. Estendere l’ambiente presuppone che il contesto esteso sia valido.

$$
\frac{\vdash\Gamma\ \mathrm{contesto}\quad\Gamma\vdash T\ \mathrm{tipo}}
{\vdash\Gamma,x:T\ \mathrm{contesto}}
\qquad
\frac{\rho\models\Gamma\quad v\in S_T(\rho)}
{\rho[x\mapsto v]\models\Gamma,x:T}
$$

Per `residuo` puoi introdurre prima `totale` e poi `usati`. L’ordine inverso
lascia un nome libero nell’estremo superiore. L’assegnazione $(5,2)$
soddisfa il contesto. Con $(5,6)$ il secondo dato supera il limite 5.

Una base dichiarata è un tipo in ogni contesto valido. Per le variabili
usiamo il tipo dichiarato dopo aver controllato il contesto. Per una scelta
controlliamo la guardia come valore logico e i due rami allo stesso tipo
di base. Nel ramo vero estendiamo $C$ con il fatto che la guardia è vera,
in quello falso con la sua negazione. Questo uso della guardia come formula
richiede che sia pura, sicura sul percorso e che la sua traduzione logica
sia fedele. In presenza di effetti registriamo il valore ottenuto al
momento della scelta. Ripetere una lettura può cambiare quel valore.

**Sintesi e controllo.** $\Gamma\vdash e\Rightarrow A$ sintetizza un tipo
dalla forma del termine. Per un nome si legge $\Gamma(x)$, per un letterale
già elaborato si legge la base assegnata al nodo, per una somma si
controlla che entrambi gli operandi abbiano la base assegnata all’operazione.
Il risultato della somma ha la stessa base.
$\Gamma\vdash e\Leftarrow B$ controlla il termine rispetto
a una destinazione nota. Nel frammento con sottotipaggio usiamo

$$
\frac{\Gamma\vdash e\Rightarrow A\qquad\Gamma\vdash A<:B}
{\Gamma\vdash e\Leftarrow B}.
$$

Un termine che supera il controllo ha il tipo atteso. Per una destinazione
raffinata è disponibile anche l’introduzione seguente. Poniamo
$S_{B[P]}(\rho)=\{v\in S_B\mid P(\rho,v)\}$, con $P$ puro, totale e
invariante per l’uguaglianza della base. Per formare $B[P]$ occorrono
$\Gamma\vdash B\ \mathrm{tipo}$ e una formula ben formata in $\Gamma,v:B$.
Un estremo che usa un parametro dichiarato più avanti viola questa regola.
Un raffinamento può avere supporto vuoto. L’esistenza di un ingresso si verifica sulla firma intera.

Per le formule usiamo $\vdash_{\mathrm{prova}}$ quando il verificatore ha
controllato una derivazione dalle premesse indicate. Per i giudizi sotto ipotesi di percorso usiamo $\Gamma;C\vdash$,
dove $\Gamma$ raccoglie le dichiarazioni e $C$ i fatti appresi sul ramo.
La validità nel modello si scrive $\Gamma,C\models P$. Per introdurre il raffinamento usiamo

$$
\frac{\Gamma\vdash e\Rightarrow B\qquad
\Gamma,z:B;C,H_e(z)\vdash_{\mathrm{prova}} P(z)}
{\Gamma;C\vdash e\Leftarrow B[P]}.
$$

Qui $z$ è un nome nuovo per il risultato. La regola richiede che ogni
valutazione di $e$ conclusa con successo produca un dato che soddisfa $H_e$, come
nella [derivazione sul contratto](#dalla-firma-agli-obblighi-del-contratto).
Si deve provare separatamente che il calcolo riesce. Da due cifre decimali
puoi ottenere $9+9=18$ sulla base intera. Il controllo per una nuova cifra
respinge 18. Con gli operandi 9 e 0 accetta 9.

Per gli errori scriviamo $\rho\vdash e\Downarrow\mathrm{errore}(k)$.
Per calcoli con effetti usiamo
$\rho,\sigma\vdash e\Downarrow(r,\sigma',\tau)$ con esito $r$, stato
finale $\sigma'$ e traccia $\tau$. Il contesto statico delle risorse $\Delta$
indica i diritti richiesti. Il giudizio $\sigma,\rho\models\Delta$ ne
controlla la realizzazione, compresi i prestiti ancora attivi. Per una derivazione
con risorse finali $\Delta'$ e osservazioni ammesse $O$ occorre provare
per ogni ingresso valido e ogni ritorno con valore $v$ che
$v\in S_T(\rho)$, $\sigma',\rho[z\mapsto v]\models\Delta'$ e
$(v,\sigma',\tau)\in O(\rho,\sigma)$. La [disciplina dei prestiti](permessi.md)
aggiunge la validità dei passi intermedi. La correttezza totale esige
anche che ogni esecuzione termini con un valore ammesso.

### Quando due tipi si possono scambiare

**Proposta R1.** Per decidere $\Gamma\vdash A\equiv B$ espandi
gli alias trasparenti aciclici, rinomina coerentemente i nomi legati e
valuta le somme, le differenze e i prodotti fra interi che compaiono
negli estremi e che non contengono variabili libere. Usa gli interi
matematici. Per una famiglia [elabora gli indici](tipologia.md) prima
del confronto. Sostituisci le costanti, costruisci i parametri nominali
dai numerali e dalle costanti intere ammesse, poi confronta i valori
così ottenuti. Un indice libero conserva il proprio legame.
Le due forme ottenute devono coincidere in ogni nodo, inclusi
i riferimenti alle dichiarazioni nominali. In questo frammento la procedura
termina perché il grafo delle espansioni è finito e aciclico e ogni calcolo
elimina un nodo di operazione.
L’uguaglianza così ottenuta autorizza la conversione in entrambi i versi.
Due strutture dichiarate separatamente come `Quota` e `Costo` restano
distinte anche quando hanno gli stessi byte. La ricostruzione esplicita
richiede il controllo dei campi della destinazione.

Il sottotipaggio comprende riflessività, transività, conversione
definizionale e l’eliminazione $B[P]<:B$. Sulla stessa base usiamo

$$
\frac{\Gamma,v:B\vdash_{\mathrm{prova}} P(v)\Rightarrow Q(v)}
     {\Gamma\vdash B[P]<:B[Q]}.
$$

Nel ramo con ipotesi $C$ si aggiunge $C$ alle premesse logiche e si scrive
$\Gamma;C\vdash B[P]<:B[Q]$. Il giudizio è utilizzabile solo dove valgono
ancora quelle ipotesi. La validità richiesta è
$\Gamma,C\models\forall v\in S_B\,(P(v)\Rightarrow Q(v))$.

**Teorema di inclusione.** Supponiamo corrette le prove delle implicazioni
e l’espansione degli alias. In ogni ambiente ammesso il sottotipaggio
appena definito preserva il valore.

**Dimostrazione.** Per induzione sulla derivazione, la riflessività e la
conversione conservano lo stesso supporto. Per eliminazione basta la
definizione per separazione. Nel caso della regola fra predicati, prendi
$v$ nel supporto di partenza. Appartiene già alla base e soddisfa $P$.
L’implicazione dà $Q$ sul medesimo $v$, dunque $v$ appartiene al supporto
di arrivo. La transitività compone due inclusioni.

Con $n:[3,3]$ si ha $n=3$. Per ogni intero $v$, le condizioni
$0\le v\le n$ e $0\le v\le3$ si implicano a vicenda. La doppia inclusione
dà per estensionalità l’uguaglianza dei supporti e l’equivalenza contestuale
dei raffinamenti sulla stessa base. Il verificatore può usare ciascun verso
dopo averne controllato la prova nel contesto. Con $n=2$ il valore 3
esclude il verso da $[0,3]$ a $[0,n]$. Una ricerca inconclusa lascia aperta
la derivazione anche quando l’inclusione è vera.

L’uguaglianza fra due valori si interpreta nell’equivalenza del tipo.
Con un confronto eseguibile corretto si può ricavarla dall’esito vero.
L’uguaglianza dei supporti da sola lascia aperta l’identità nominale e
la scelta delle operazioni. L’[identità proposizionale](#identità-e-trasporto)
proposta permette un trasporto esplicito quando due indici sono provati
uguali. Soltanto la conversione definizionale permette di cambiare il tipo
per puro calcolo.

Il [tutorial di Jhala e Vazou](https://arxiv.org/abs/2010.07763) inquadra
il passaggio dai raffinamenti agli obblighi logici. Le regole appena date
sono scelte della revisione di TALE.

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

### Dalla firma agli obblighi del contratto

**Definizione.** Un raffinamento $\{x:A\mid P(x)\}$ ha per supporto
il sottoinsieme dei valori di $A$ che soddisfano $P$. Se due valori sono
equivalenti, $P$ deve avere lo stesso valore di verità su entrambi.
Per gli intervalli usiamo l’uguaglianza degli interi e il predicato
$\ell\le x\land x\le h$.

Indichiamo con $C$ le ipotesi del percorso e scegliamo un nome nuovo $z$
per il risultato. Scriviamo $\Gamma;C\vdash e:A\mid W(z)$ quando abbiamo
derivato il tipo di base, la sicurezza e la proprietà $W$ del risultato
per un’espressione pura che termina. Nel frammento di questo esempio
i letterali rappresentabili e le variabili dichiarate di tipo $I$
introducono rispettivamente $z=c$ e $z=x$. Per la somma usiamo nuovi nomi
$a,b$ per i risultati degli operandi. Una regola sufficiente è

$$
\frac{
\begin{gathered}
\Gamma;C\vdash u:I\mid U(a) \qquad
\Gamma;C\vdash v:I\mid V(b)\\
C,U(a),V(b)\vdash_{\mathrm{arit}} -2^{63}\le a+b\le M
\end{gathered}}
{\Gamma;C\vdash u+v:I\mid
\exists a,b\in I\,(U(a)\land V(b)\land z=a+b)}.
$$

Qui $\vdash_{\mathrm{arit}}$ chiede una derivazione aritmetica sui valori
del contesto e sui due risultati. $I$ sotto il quantificatore indica
il supporto del tipo. Usiamo la [somma matematica](algebra.md) nella
formula. Per la scelta occorre prima derivare la sicurezza della guardia
e collegarne il valore vero a una formula $\Phi$ e il falso a $\neg \Phi$.
Le premesse per i rami aggiungono rispettivamente $\Phi$ e $\neg \Phi$ a $C$.
Se le conclusioni dei rami sono $W_1(z)$ e $W_2(z)$ allo stesso tipo,
otteniamo $(\Phi\land W_1(z))\lor(\neg \Phi\land W_2(z))$.

**Lemma di correttezza per questo frammento.** Date premesse aritmetiche
valide, la valutazione in un ambiente ammesso da $\Gamma,C$ produce un
valore del tipo di base che soddisfa la proprietà derivata.

**Dimostrazione.** Procedi per induzione sulla derivazione. Per le foglie
le equazioni C1 e C2 dei [valori scalari](teoria.md#assiomi-equazionali-del-calcolo-scalare)
forniscono esattamente il testimone richiesto. Per la somma applica
l’ipotesi induttiva prima a $u$ e poi a $v$. I due valori ottenuti
soddisfano $U$ e $V$, quindi la premessa aritmetica esclude
il superamento dei limiti.
C3 restituisce la loro somma e i valori stessi testimoniano i due
esistenziali. Per la scelta l’ipotesi sulla guardia identifica il caso.
C4 valuta proprio il ramo per cui l’ambiente soddisfa le ipotesi estese.
La proprietà del ramo e il valore della guardia rendono vera una delle due
parti della disgiunzione.
La prova copre anche il caso in cui nessun ambiente soddisfi le ipotesi
di un ramo.

Per applicare il lemma ad `aumenta` aggiungi il confronto fra interi.
Su due valori rappresentabili il confronto restituisce vero esattamente
quando il primo supera il secondo. L’ipotesi induttiva sui due operandi basta quindi
a giustificare la formula $\Phi$ scelta qui, $x>0$. Con $C$ dato da
$0\le x\le M-1$ ottieni

$$
(x>0\land z=x+1)\lor(x\le 0\land z=1).
$$

Il calcolo sugli estremi dei due rami prova $1\le z\le M$. Per completare
il controllo di questo contratto occorre anche un ingresso ammesso.
Lo zero è un testimone. Cambiare in $x<0$ la guardia nel solo corpo
mantiene la sicurezza ma smentisce la promessa con $x=1$.

### Correttezza parziale, progresso e sicurezza

**Modello.** Consideriamo esclusivamente le [regole T1–T4](semantica.md#regole-di-inferenza)
per letterali, variabili, somma limitata e scelta. I tipi sono $I$ e $L$.
Assumiamo un ambiente $\rho\models\Gamma$, aritmetica matematica esatta
per il controllo dei limiti e risorse sufficienti per i passi astratti.
Nelle espressioni in corso di valutazione assegniamo a $V(a)$ il tipo
indicato dall’etichetta, purché $a$ appartenga al suo supporto. Ammettiamo l’errore
terminale $E$ come esito eccezionale a ogni tipo. Lo teniamo distinto
da tutti i valori.

**Teorema sul ritorno.** Se $\Gamma\vdash e:T$ e $\rho\vdash e\Downarrow v$,
allora $v\in S_T(\rho)$, anche se la tipizzazione lascia operazioni parziali.

**Dimostrazione.** Procedi per induzione su T1–T4. Il letterale appartiene al
supporto per premessa e il valore della variabile vi appartiene perché
l’ambiente soddisfa il contesto. In T3 la somma restituisce un valore solo se
i due operandi producono interi e il risultato rientra nei limiti.
Le due ipotesi induttive danno gli operandi interi e C3 impone l’appartenenza
della somma a $I$. In T4 la guardia restituisce un valore logico per
induzione. Il ramo scelto ha tipo $T$ per premessa. L’ipotesi induttiva
su quel ramo conclude la prova.

**Lemma di sostituzione per T1–T4.** Da $\Gamma,x:A\vdash e:T$ e
$\Gamma\vdash u:A$ segue $\Gamma\vdash e[u/x]:T$, con $x$ assente da
$\Gamma$. Procedi per induzione sulla prima derivazione. Il letterale resta
lo stesso. Per il nome $x$ usa la seconda premessa e per ogni altro nome
conserva la dichiarazione. Ricostruisci T3 sui due figli sostituiti e T4
sui tre figli sostituiti. I tipi di base di questi figli restano gli
stessi. Il frammento usa solo tipi di base e variabili libere.

**Conservazione del tipo.** Se $\Gamma\vdash p:T$ e
$p\to_\rho p'$, allora $\Gamma\vdash p':T$. Per le riduzioni di foglie
si usano le premesse di T1 e T2 con l’ambiente. La somma produce
un intero rappresentabile oppure $E$. Entrambi gli esiti sono ammessi per $I$.
La riduzione della scelta conserva uno dei termini già tipati a $T$.
Nella propagazione $E$ è ammesso anche al tipo esterno. Per il passo sotto
un contesto di valutazione applica l’induzione sulla derivazione del passo
del figlio e ripristina la regola del padre con la stessa premessa di tipo.

**Progresso.** Ogni stato ben tipato in un ambiente ammesso è un valore,
un errore oppure ammette un passo. Le foglie del sorgente si riducono
direttamente. Nella somma considera il primo operando. Per induzione può
fare un passo, propagare un errore oppure fornire un intero. Soltanto nel
terzo caso applica lo stesso argomento al secondo operando. Con due interi
la somma controllata dà sempre un esito. Nella scelta fai il medesimo
esame sulla guardia. Un valore di tipo logico seleziona uno solo dei due rami.

**Terminazione e sicurezza.** Conta i nodi del sorgente che restano
nell’espressione, comprese le foglie da leggere. Escludi $V(a)$ ed $E$. Ogni
riduzione elementare e ogni propagazione eliminano almeno un nodo. Un passo
nel figlio diminuisce il conteggio anche nel padre. L’induzione ben fondata e il progresso danno
quindi un esito finale. Per escludere $E$ su ogni ingresso ammesso occorre
che ogni somma raggiunta rispetti i limiti. In tal caso la prima comparsa
di $E$ sarebbe impossibile perché solo la riduzione di una somma può
introdurlo. Per esempio $M+1$ progredisce e termina con errore. Nell’aggiungere
chiamate ricorsive occorrerà una misura sulle chiamate e per i prestiti
occorrerà dimostrare la conservazione dei diritti in ogni stato raggiunto.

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

**Obiettivo per il calcolo dipendente.** La [sostituzione scalare](#correttezza-parziale-progresso-e-sicurezza)
è dimostrata sopra. Per il sistema esteso chiediamo la proprietà seguente.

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

Nel calcolo di prova proposto due termini sono *uguali per calcolo* se le regole pubblicate permettono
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

**Proposta futura.** Qui e nelle sezioni su induzione e trasporto
descriviamo regole candidate per un linguaggio di prove. Il programma
`aumenta` si può già controllare grazie ai predicati sugli intervalli.
Per quel controllo basta interpretare ogni intervallo come sottoinsieme
del supporto. Per accettare termini espliciti che quantificano sui tipi
occorrerà invece giustificare la gerarchia e le sue regole di calcolo.

Considera una funzione matematica che, ricevuto un tipo $A$, restituisce
il tipo delle coppie $A\times A$. Per dichiarare quali argomenti accetta
la funzione dobbiamo saper parlare di un insieme di tipi. Chiamiamo
**universo** un tipo i cui elementi sono a loro volta tipi.

Nella proposta gli universi sono predicativi. Quando formiamo un tipo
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

ZF consente di raccogliere in un insieme le espressioni finite costruite
su un alfabeto finito. Su quell’insieme possiamo definire i codici dei tipi
e le derivazioni finite di formazione. Interpretare ogni livello come un
insieme di valori chiuso per tutte le operazioni indicate richiederebbe una
prova ulteriore. Le regole scritte sopra lasciano aperta la costruzione
di tale modello.

### Proposizioni come tipi

**Proposta di Curry–Howard.** Nel frammento costruttivo una proposizione
è rappresentata da un tipo e una sua prova da un termine di quel tipo.
Per dimostrare $P\Rightarrow Q$ occorre una funzione che da una prova
di $P$ costruisce una prova di $Q$. Una congiunzione richiede una coppia,
una disgiunzione una scelta etichettata con la prova del caso scelto.
Per $\exists x:A\,P(x)$ si consegnano un testimone $a:A$ e una prova
di $P(a)$. Per $\forall x:A\,P(x)$ si consegna una funzione che produce
una prova per ciascun argomento.

**Teorema nel frammento dei prodotti e delle funzioni.**
$(P\land Q)\Rightarrow(Q\land P)$ ha una prova chiusa rispetto alle
variabili di termine.

**Dimostrazione.** Fissati i tipi $P,Q$, assumi $p:P\times Q$. Le
proiezioni danno $\pi_2(p):Q$ e $\pi_1(p):P$. La coppia ha quindi tipo
$Q\times P$. Scarica l’ipotesi con l’astrazione
$\lambda p.\,(\pi_2(p),\pi_1(p))$. Applicata a $(a,b)$ la prova si riduce
a $(b,a)$. Duplicando la prima proiezione si otterrebbe $P\times P$,
insufficiente per tipi arbitrari.

La [logica classica](teoria.md#logica-e-teoria-degli-insiemi) ammette
$P\lor\neg P$ per ogni formula $P$. Per produrre la somma disgiunta dei
due tipi di prova serve anche l’indicazione del caso scelto. Quando $P$
è un confronto fra interi si può usare una procedura che decide il confronto
e giustifica entrambe le risposte. Per formule arbitrarie ogni passaggio
dalla logica classica ai termini richiederà una traduzione giustificata
o un principio aggiuntivo dichiarato. Una prova classica di esistenza
da sola lascia aperto il calcolo del testimone.

### Firma dipendente e testimone separato

Per una funzione pura deterministica $F$ con ingressi $A$, requisito $P$,
risultato in $T(x)$ e garanzia $G$, chiediamo due termini distinti.

$$
d:\sum_{x:A} P(x)
\qquad
f:\prod_{x:A}\left(P(x)\to\sum_{y:T(x)}
(\mathrm{Esegue}(F,x,y)\times G(x,y))\right).
$$

$d$ sceglie un ingresso e ne giustifica l’ammissione. $f$ costruisce
con la stessa procedura, per ogni ingresso ammesso, un risultato e le due
dimostrazioni che lo riguardano. Per `residuo` si può scegliere $(0,0)$ come ingresso.
Su $(5,2)$ bisogna produrre 3, derivare la sottrazione riuscita e provare
$3+2=5$. La derivazione deve descrivere l’esecuzione del corpo effettivo di $F$.

Distingui la formula $P(x)$, il sottoinsieme dei valori su cui vale e
la coppia $(x,p)$ con $p:P(x)$. Un elemento del sottoinsieme è il solo dato $x$.
Per usare il medesimo confronto sulla coppia imponiamo che i programmi
possano osservare soltanto $x$, che le prove siano pure e cancellabili e
che ogni uso ammesso rispetti l’equivalenza indotta dalla prima componente.
Se il programma legge un campo computazionale di $p$, occorre conservarlo.

**Lemma di cancellazione per un frammento di letture.** Considera letterali,
variabili, somme, scelte e letture con indice $(i,p)$ su una vista stabile.
Il controllore ha già verificato la prova dei limiti $p$. Il dato $i$ è un
termine eseguibile. Una lettura richiede inoltre blocco vivo, permesso,
inizializzazione e indirizzo valido. Le prove sono prive di effetti e
ignorate dalle regole di esecuzione. Cancellare ogni $p$ conservando le
espressioni degli indici, le guardie e l’ordine di valutazione preserva
esito, memoria e traccia delle letture. Ammettiamo un errore come esito
e assumiamo la stessa memoria iniziale nei due calcoli.

**Dimostrazione.** Per induzione strutturale, letterali e nomi coincidono
e hanno traccia vuota. Per la somma confronta i figli nell’ordine previsto,
fermandoti sullo stesso primo errore. Se riescono entrambi, la medesima
operazione sui medesimi dati produce lo stesso esito. Per la scelta
l’ipotesi sulla guardia dà la stessa traccia e lo stesso errore o lo stesso
ramo da esaminare per induzione. Per la lettura, l’induzione sull’indice
conserva anche gli eventi prodotti per calcolarlo. Se riesce, l’indice
individua lo stesso byte della stessa origine. Le verifiche dinamiche
residue consultano lo stesso stato e producono lo stesso errore oppure la
stessa lettura. Il permesso resta identico e la lettura lascia intatta la
memoria. La concatenazione conserva l’ordine degli eventi.

Sulla sequenza $(10,20,30)$ sostituire 2 con 0 rispetta i limiti ma cambia
sia l’indirizzo osservato sia il risultato. Sulla sequenza $(10,10,10)$
cambia ancora l’indirizzo. La [prova sugli indici](dipendenti.md#che-cosa-conservare-dopo-la-prova)
resta da estendere a scritture, trasporti con contenuto computazionale
e traduzione nel codice di macchina.

## Derivare una legge per induzione

Nel calcolo proposto i naturali hanno due costruttori, $0$ e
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

Nel calcolo proposto la prova $p:\mathrm{Id}_A(x,y)$ autorizza il passaggio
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

### Condizioni per un nucleo intensionale

**Ricerca futura.** Seguiamo la presentazione della
[teoria intuizionista dei tipi di Martin-Löf](https://plato.stanford.edu/entries/type-theory-intuitionistic/).
Per il vuoto si ammette l’eliminazione verso ogni famiglia ben formata,
per l’unità un solo costruttore e l’eliminazione sul suo caso unico.
Per i naturali servono le due equazioni di induzione, per l’identità
la riduzione di $J$ sulla riflessività. In un primo modello insiemistico
interpretiamo vuoto, unità e naturali con $\varnothing$, $\{\varnothing\}$
e $\omega$. Interpretiamo l’identità come un singoletto quando i valori
sono uguali e come insieme vuoto altrimenti. Questo modello trascura la
distinzione fra prove di identità. Per giustificare la proposta completa
restano da interpretare universi e dipendenze, verificare la sostituzione
nel modello e provare la validità di ciascuna regola.

**Obblighi aperti.** Per dimostrare la consistenza occorre escludere
che esista un termine chiuso del tipo vuoto, per esempio mediante un’interpretazione corretta che gli assegni
il supporto vuoto. La canonicità richiede un’analisi dei termini chiusi
normali, compresi gli eventuali assiomi aggiunti. Per la normalizzazione
forte occorre escludere ogni riduzione infinita sui termini di prova
tipati, anche sotto i leganti. Con confluenza e regole effettive questo
permetterebbe di decidere la conversione confrontando forme normali.
La terminazione di `residuo` riguarda invece una valutazione concreta.
Infine controllare una prova finita lascia aperta la ricerca di una prova.
Per dimostrare la completezza di una strategia di ricerca bisognerebbe
provare che la strategia trova in tempo finito una derivazione per ogni
tesi dimostrabile del frammento scelto.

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
