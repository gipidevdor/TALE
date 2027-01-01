<!-- SPDX-License-Identifier: Apache-2.0 -->

# Semantica operazionale e preservazione del significato

**Proposta di specifica per il nucleo scalare di TALE.** Consideriamo una
scelta fra la somma di un parametro con 1 e la somma del massimo intero con 1.
Quando la condizione è vera e il parametro vale 6, il risultato è 7. La seconda
somma è ben tipata, ma eseguirla produrrebbe un errore. Come si dimostra che
la scelta evita quell’errore anche dopo la traduzione?

I [quattro assiomi C1–C4](teoria.md#assiomi-equazionali-del-calcolo-scalare)
fissano la denotazione $D_\rho(e)$. Costruiamo tre relazioni di passo distinte
e dimostriamo che ciascuna raggiunge quell’esito. La prova riguarda le
macchine matematiche qui definite. La sezione finale elenca gli obblighi
per collegarle agli strumenti attuali.

| Oggetto | Domanda | Metodo di prova |
| --- | --- | --- |
| Espressione sorgente | Quale sottoespressione si riduce adesso? | Riduzione deterministica e induzione sulla derivazione di tipo. |
| Interprete astratto | Che cosa resta da fare dopo aver ottenuto un valore? | Lemma per ogni continuazione ben tipata. |
| Codice bersaglio astratto | Dove riprende il controllo e che cosa rimane sulla pila? | Lemma per ogni pila iniziale e ogni seguito del codice. |

## Dal programma all’espressione

Prova la funzione seguente in `successivo.tale`. La firma vincola l’ingresso
e il risultato. La scelta nel corpo è interamente traducibile nel frammento
di questo capitolo.

```tale
pubblica funzione successivo(x: Intero da 0 a 6) restituisce Intero da 1 a 7
    garantisce { risultato == x + 1 }
{
    se vero { x + 1 } altrimenti { 9223372036854775807 + 1 }
}
```

```sh
./talec successivo.tale --verifica
printf '0\n6\n' | ./talec successivo.tale
```

Ottieni 1 e 7. Sostituisci solo `vero` con `falso` e ripeti la verifica.
Il compilatore segnala «Superamento dei 64 bit nel calcolo del risultato».
Nella [specifica](specifica.md) trovi una versione in cui la guardia è un
confronto. Qui fissiamo quel valore logico nell’ambiente. Possiamo così
studiare separatamente le due scelte senza aggiungere una regola per
i confronti. In un programma ammesso la verifica esclude il percorso
pericoloso. La derivazione matematica studia anche cosa accadrebbe se
la guardia lo selezionasse.

Riprendi la notazione dei [fondamenti](fondamenti.md). Scriviamo $s(q,u,v)$
per $\mathrm{scelta}(q,u,v)$ del capitolo sugli [assiomi](teoria.md).

## Regole di inferenza

La forma dei termini è data dalla seguente grammatica astratta.
$e ::= c \mid x \mid (e+e) \mid s(e,e,e)$. Nel termine $s(q,u,v)$ l’ordine
dei figli è guardia, ramo vero, ramo falso. L’albero è già disambiguato.

L’ambiente dei tipi $\Gamma$ associa nomi distinti a tipi. I tipi di base sono
$I$ per `Intero` a 64 bit con segno e $L$ per `Logico`. Un ambiente
di valori $\rho$ soddisfa $\Gamma$, scritto $\rho \models \Gamma$, quando assegna a ogni nome del
contesto un valore del tipo dichiarato. $c$ è un letterale, $x$ una variabile.
Le lettere sono metavariabili della specifica.
I valori di `Intero` e `Logico` sono distinti anche quando
la macchina li rappresenta con gli stessi bit.

Il primo passo della specifica è distinguere i due giudizi.
$\Gamma \vdash e:A$ chiede se un termine abbia il tipo $A$ nel contesto dato. La riduzione chiederà
che cosa accade quando gli si assegnano dati concreti.

La barra separa le premesse, sopra, dalla conclusione, sotto. Il giudizio
$\Gamma \vdash e : A$ è generato dalle sole regole seguenti. In T1, $|A|$ è il supporto
del tipo e il letterale porta l’indicazione del proprio tipo di base.

$$
\frac{c\in |A|}{\Gamma \vdash c:A}\;(\mathrm{T1})
\qquad
\frac{\Gamma(x)=A}{\Gamma \vdash x:A}\;(\mathrm{T2})
$$

$$
\frac{\Gamma \vdash u:I \qquad \Gamma \vdash v:I}{\Gamma \vdash u+v:I}\;(\mathrm{T3})
$$

$$
\frac{\Gamma \vdash q:L \qquad \Gamma \vdash u:A \qquad \Gamma \vdash v:A}
     {\Gamma \vdash s(q,u,v):A}\;(\mathrm{T4})
$$

Useremo $V(a)$ per $\mathrm{val}(a)$, $E$ per l’errore aritmetico e $S$
per la somma controllata di C3. In particolare $V$ e $E$ corrispondono rispettivamente a
$\mathrm{val}$ e $\mathrm{errore}(\mathrm{superamento})$.
Le frecce con asterisco indicano in ogni modello una successione finita di zero o più passi.

**Inversione.** Una derivazione per una somma termina necessariamente con T3.
Possiamo quindi ricavarne le due premesse. Lo stesso vale per ciascuna delle
altre forme, perché le quattro conclusioni hanno costruttori distinti. Ne
segue per induzione l’unicità del tipo. In T4 la scelta può restituire anche
un valore logico. Cambiare il solo secondo ramo da un intero a un valore
logico rende impossibile concludere T4, anche sotto una guardia costante vera.

**Sicurezza aritmetica.** Con $m=-2^{63}$ e $M=2^{63}-1$ poniamo

$$
S(a,b)=
\begin{cases}
V(a+b) & m\le a+b\le M,\\
E      & \text{altrimenti}.
\end{cases}
$$

Qui la somma a destra è calcolata in $\mathbb Z$. T3 da sola non esclude $E$.
La sicurezza aritmetica sotto la precondizione $P$ richiede separatamente
che esista un ambiente ammesso e che per ogni $\rho \models \Gamma$ con $P(\rho)$ esista
un valore $a$ per cui $D_\rho(e)=V(a)$. L’assenza di un errore aritmetico si
dimostra sulle operazioni raggiunte dalla valutazione.

## Semantica del sorgente a piccoli passi

Durante il calcolo estendiamo gli alberi con foglie di risultato $V(a)$ ed
$E$. Un letterale è ancora un’espressione da leggere, $V(a)$ è il valore
già ottenuto. L’ambiente resta fisso. Non ci sono scritture né eventi esterni
in questo nucleo. Scriviamo $p \to_{\rho} p'$ per un singolo passo interno e $\to_{\rho}^*$
per zero o più passi in numero finito.

### Riduzioni elementari

Le regole senza premesse sono scritte direttamente come transizioni.
Nelle regole seguenti $a,b$ indicano valori del tipo previsto e
$\mathrm{ramo}(\mathrm{vero},u,v)=u$,
$\mathrm{ramo}(\mathrm{falso},u,v)=v$.

$$
\begin{aligned}
\mathrm{R1}\quad & c \to_{\rho} V(c)\\
\mathrm{R2}\quad & x \to_{\rho} V(\rho(x))\\
\mathrm{R3}\quad & V(a)+V(b) \to_{\rho} S(a,b)\\
\mathrm{R4}\quad & s(V(b),u,v) \to_{\rho} \mathrm{ramo}(b,u,v)
\end{aligned}
$$

### Ordine di valutazione e propagazione

Un **contesto di valutazione elementare** $F$ è un’espressione con un solo
posto libero $\square$. Le tre forme ammesse sono $\square +v$, $V(a)+\square$ e $s(\square,u,v)$.
La notazione $F[p]$ inserisce $p$ nel posto libero. La relazione di passo è
la minima chiusa per R1–R4 e per le due regole seguenti.

$$
\frac{p \to_{\rho} p'}{F[p] \to_{\rho} F[p']}\;(\mathrm{Contesto})
\qquad
\frac{}{F[E] \to_{\rho} E}\;(\mathrm{Propagazione})
$$

Nella somma il secondo operando diventa accessibile solo dopo il successo del primo.
La scelta offre un posto alla guardia. R4 rimuove il ramo escluso prima
che questo possa compiere un passo. Un esito finale da solo non distingue
tutti gli ordini di valutazione. Per esempio, con un unico genere di errore,
scambiare due operandi puri che falliscono entrambi dà ancora $E$.

### Vedere l’errore che risale

Fissa $w=M+1$ come albero. Nella somma esterna $w+x$ il lettore incontra
la variabile $x$, ma la riduzione del termine si ferma prima di consultarla.

$$
\begin{aligned}
(M+1)+x &\to_\rho (V(M)+1)+x\\
        &\to_\rho (V(M)+V(1))+x\\
        &\to_\rho E+x\\
        &\to_\rho E .
\end{aligned}
$$

Le prime tre frecce usano la cornice $\square+x$. L’ultima la elimina.
La forma $s(q,u,\square)$ con un posto libero nel ramo falso
non è una cornice di valutazione ammessa. Prima si deve decidere la guardia.

### Teorema 1. Adeguatezza del sorgente

Per $\Gamma \vdash e:A$ e $\rho \models \Gamma$ vale

$$
e \to_{\rho}^* r \quad\Longleftrightarrow\quad D_\rho(e)=r
\qquad (r=V(a)\ \text{oppure}\ r=E).
$$

**Prova.** Ogni passo conserva il tipo, assegnando a $V(a)$ il tipo del
valore e permettendo a $E$ il tipo atteso. Per R2 si usa $\rho \models \Gamma$, per R3
la definizione di $S$, per R4 l’uguaglianza dei tipi dei rami. La regola
di contesto ricostruisce il tipo intorno al figlio. La propagazione conserva
il tipo atteso dall’intero contesto.

Ogni termine ben tipato raggiungibile è finale oppure ammette esattamente
un passo. Sulle foglie decidono R1 e R2. Nella somma si distingue se il
primo operando deve fare un passo, è un errore oppure è un valore. Solo
nell’ultimo caso si ripete la distinzione sul secondo. Nella scelta si esamina
solo la guardia, che se ha successo è necessariamente un valore logico.
Le alternative sono disgiunte ed esaustive per induzione sui figli.

Ogni passo riduce il numero di costruttori del sorgente ancora presenti.
Contiamo uno per letterale, variabile, somma e scelta, zero per un esito.
R4 elimina almeno la scelta, la propagazione almeno la cornice che contiene
l’errore. La misura naturale impedisce una riduzione infinita.

Infine estendiamo $D$ agli esiti ponendo $D_\rho(r)=r$. R1–R4 ne conservano il
valore per C1–C4. Il concatenamento propaga l’errore e rispetta l’uguaglianza
del calcolo inserito nel posto libero. Anche le due regole contestuali
conservano quindi $D$. Per induzione sulla lunghezza della riduzione,
ogni esito raggiunto coincide con $D_\rho(e)$. Progresso e terminazione assicurano
che un tale esito esista. Questo prova entrambi i versi.

**Regola derivata per la scelta vera.** Definiamo il giudizio a grandi passi
$\rho\vdash e\Downarrow r$ come abbreviazione di $e\to_\rho^*r$ con $r$ finale.
Otteniamo così, senza aggiungere assiomi,

$$
\frac{\rho\vdash q\Downarrow V(\mathrm{vero})\qquad \rho\vdash u\Downarrow r}
     {\rho\vdash s(q,u,v)\Downarrow r}.
$$

Infatti, la regola di contesto solleva ogni passo della prima premessa
dentro la guardia. R4 espone $u$. La seconda premessa conclude il calcolo.
T4 chiede il tipo di $v$, mentre la derivazione del risultato può ignorarlo.

## Interprete a continuazioni

Una **continuazione** è una pila di operazioni in attesa. La cima è a sinistra.
Scriviamo $K:A\Rightarrow B$ quando la continuazione attende un valore di tipo $A$ e,
in caso di successo, conclude con un valore di tipo $B$. Teniamo fissi $\Gamma$
e $\rho$. La pila vuota $\varepsilon$ ha tipo $A\Rightarrow A$ per ogni $A$. Le altre regole sono

$$
\frac{\Gamma \vdash v:I \quad K:I\Rightarrow B}
     {\mathrm{destra}(v)::K:I\Rightarrow B}
\qquad
\frac{a\in |I| \quad K:I\Rightarrow B}
     {\mathrm{somma}(a)::K:I\Rightarrow B}
$$

$$
\frac{\Gamma \vdash u:A \quad \Gamma \vdash v:A \quad K:A\Rightarrow B}
     {\mathrm{scegli}(u,v)::K:L\Rightarrow B}.
$$

L’interprete ha tre forme di stato. $\mathsf{L}(e,K)$ legge un’espressione,
$\mathsf{R}(a,K)$ riporta un valore alla continuazione, $X$ arresta il calcolo per
superamento. L’ambiente $\rho$ è immutabile e resta implicito. Usiamo $\rightsquigarrow$
per i passi interni dell’interprete. La relazione è generata da queste regole.

$$
\begin{aligned}
\mathsf{L}(c,K)&\rightsquigarrow \mathsf{R}(c,K)\\
\mathsf{L}(x,K)&\rightsquigarrow \mathsf{R}(\rho(x),K)\\
\mathsf{L}(u+v,K)&\rightsquigarrow \mathsf{L}(u,\mathrm{destra}(v)::K)\\
\mathsf{R}(a,\mathrm{destra}(v)::K)&\rightsquigarrow \mathsf{L}(v,\mathrm{somma}(a)::K)\\
\mathsf{L}(s(q,u,v),K)&\rightsquigarrow \mathsf{L}(q,\mathrm{scegli}(u,v)::K)\\
\mathsf{R}(b,\mathrm{scegli}(u,v)::K)&\rightsquigarrow \mathsf{L}(\mathrm{ramo}(b,u,v),K).
\end{aligned}
$$

Il ritorno dal secondo operando distingue la somma rappresentabile
dall’errore. La continuazione viene abbandonata se il controllo fallisce.

$$
\frac{m\le a+b\le M}
     {\mathsf{R}(b,\mathrm{somma}(a)::K)\rightsquigarrow \mathsf{R}(a+b,K)}
\qquad
\frac{a+b\notin |I|}
     {\mathsf{R}(b,\mathrm{somma}(a)::K)\rightsquigarrow X}
$$

Gli stati finali sono $\mathsf{R}(a,\varepsilon)$ e $X$. Le regole sono deterministiche.
La forma dell’espressione decide il passo in lettura. La cima della pila
e le due condizioni aritmetiche complementari decidono il passo al ritorno.

La tipatura degli stati si ricava dalla pila. $\mathsf{L}(e,K)$ attende di leggere
un termine $\Gamma \vdash e:A$ con $K:A\Rightarrow B$. In $\mathsf{R}(a,K)$ occorre $a\in |A|$ con la
stessa ipotesi su $K$. $X$ è finale per qualunque tipo di uscita $B$.

### Leggere una pila non vuota

Considera $(x+1)+2$ con $\rho(x)=6$. Mentre valuti $x$, la pila contiene
$\mathrm{destra}(1)::\mathrm{destra}(2)::\varepsilon$.
Quando torna 6, la cima diventa $\mathrm{somma}(6)$ e il controllo legge 1.
Al ritorno di 1 la somma produce 7. Ti trovi allora nello stato
$\mathsf{R}(7,\mathrm{destra}(2)::\varepsilon)$. È il punto esatto in cui
termina il segmento relativo a $x+1$. Consumando la cornice ancora presente
otterrai 9. Il lemma seguente formalizza perché puoi fermare la prova a 7
e riutilizzarla qualunque sia il lavoro sospeso.

### Teorema 2. Adeguatezza dell’interprete

**Lemma della continuazione.** Per ogni $\Gamma \vdash e:A$, $\rho \models \Gamma$ e $K:A\Rightarrow B$,

$$
\begin{aligned}
D_\rho(e)=V(a)&\implies \mathsf{L}(e,K)\rightsquigarrow^*\mathsf{R}(a,K),\\
D_\rho(e)=E&\implies \mathsf{L}(e,K)\rightsquigarrow^*X.
\end{aligned}
$$

Nel primo caso il segmento termina **prima** che l’interprete consumi $K$.
Se chiedessimo il lemma soltanto per $\varepsilon$, non potremmo applicarlo al primo
operando di una somma, che ha già qualcosa in attesa.

**Dimostrazione per induzione sulla derivazione di tipo.**

- **T1 e T2.** Una transizione restituisce rispettivamente il letterale e
  il valore associato al nome. Sono esattamente C1 e C2.
- **T3.** Apriamo $\mathrm{destra}(v)::K$. L’ipotesi su $u$ porta a $X$ se
  il primo calcolo fallisce. In tal caso anche C3 propaga l’errore. Se riesce
  con $a$, il passo di ritorno apre $\mathrm{somma}(a)::K$. L’ipotesi su $v$
  con questa nuova pila porta a $X$ oppure restituisce $b$. In quest’ultimo
  caso le due regole aritmetiche danno proprio $S(a,b)$ come in C3.
- **T4.** Apriamo $\mathrm{scegli}(u,v)::K$. La guardia restituisce un bit
  logico $b$. La transizione seguente ripristina $K$ e legge il ramo determinato
  da $b$. L’ipotesi su quel figlio dà il valore o l’errore richiesto da C4.
  In questo nucleo una guardia ben tipata termina sempre con un valore logico.
  Lo si prova simultaneamente per induzione. Le sole forme di tipo $L$ sono
  letterali, nomi e scelte con entrambi i rami logici.

Le regole dei tipi delle continuazioni giustificano tutte le applicazioni
induttive. Ogni segmento è una concatenazione finita di passi e segmenti dei
figli. Con $K=\varepsilon$ otteniamo un esito finale. Poiché il passo è deterministico,
nessun’altra esecuzione dallo stesso stato può divergere, bloccarsi o dare un
esito diverso. Identificando $\mathsf{R}(a,\varepsilon)$ con $V(a)$ e $X$ con $E$, l’interprete
realizza $D$.

## Compilazione verso una macchina a pila

Scegliamo un bersaglio matematico con istruzioni di lunghezza unitaria,
una pila di dati e un ambiente di ingresso immutabile. Il controllo è dato
dal **codice residuo**, cioè la lista di istruzioni ancora da eseguire.
Una configurazione è $\langle P,\pi\rangle_R$, dove $R$ è la tabella degli
ingressi e $\pi$ la pila, con la cima a sinistra. Scriviamo $P\cdot Q$ per la
concatenazione e $|P|$ per il numero di istruzioni. Una singola istruzione
in una concatenazione indica la lista che la contiene.

### Rappresentazione dei valori

Una parola è un naturale minore di $2^{64}$. Per un intero $a$ poniamo
$\widehat a=a\bmod 2^{64}$. La lettura con segno $d(w)$ restituisce $w$
se $w<2^{63}$ e $w-2^{64}$ altrimenti. Per i logici fissiamo
$\widehat{\mathrm{falso}}=0$ e $\widehat{\mathrm{vero}}=1$.
La decodifica usa il tipo atteso. Gli interi 0 e 1 condividono la codifica
con i due logici, ma T3 e T4 stabiliscono quale operazione è ammessa.

Sia $\ell$ una mappa iniettiva dai nomi dichiarati alle posizioni di ingresso.
Chiediamo $R(\ell(x))=\widehat{\rho(x)}$ per ogni $x$ del contesto. La compilazione
dipende da $\ell$, mentre i valori effettivi saranno disponibili all’esecuzione.

### Verificare la decodifica ai confini

Per $0\le a\le M$ il resto è
$a$ e il bit alto vale zero. Per $m\le a<0$ il resto è $2^{64}+a$ e il bit
alto vale uno. In questo secondo caso $d$ sottrae esattamente il modulo.
Al minimo la parola è $2^{63}$ e la decodifica dà $-2^{63}$.
Per $-1$ la parola è $2^{64}-1$. Per i valori logici basta esaminare le due
parole ammesse. Una parola con valore 2 al posto della guardia impedirebbe
alla macchina di scegliere il passo successivo.

### Regole della macchina bersaglio

Ogni freccia $\mapsto$ consuma un’istruzione. Omettiamo $R$ perché i passi lo
conservano. Con $P$ codice residuo e $w$ parola, valgono le regole

$$
\begin{aligned}
\langle \mathrm{metti}(w)\cdot P,\pi\rangle &\mapsto
  \langle P,w::\pi\rangle,\\
\langle \mathrm{leggi}(j)\cdot P,\pi\rangle &\mapsto
  \langle P,R(j)::\pi\rangle \quad(j\in\mathrm{dom}(R)),\\
\langle \mathrm{ferma},w::\pi\rangle &\mapsto \mathrm{fine}(w).
\end{aligned}
$$

Per sommare le due parole in cima poniamo $z=d(w_1)+d(w_2)$ negli interi
matematici. La macchina legge $w_2$ in cima perché l’operando destro
è stato depositato per ultimo.

$$
\frac{z\in |I|}{
\langle \mathrm{somma}\cdot P,w_2::w_1::\pi\rangle
\mapsto \langle P,\widehat z::\pi\rangle}
\qquad
\frac{z\notin |I|}{
\langle \mathrm{somma}\cdot P,w_2::w_1::\pi\rangle \mapsto X_M}
$$

$X_M$ è un arresto per superamento. Un salto di ampiezza $k$ scarta le
successive $k$ istruzioni, contando dalla prima che segue il salto.
Nelle regole sotto $|U|=k$. La decisione consuma la guardia in entrambi i casi.

$$
\begin{aligned}
\langle \mathrm{seFalso}(k)\cdot P,1::\pi\rangle &\mapsto \langle P,\pi\rangle,\\
\langle \mathrm{seFalso}(k)\cdot U\cdot P,0::\pi\rangle &\mapsto \langle P,\pi\rangle,\\
\langle \mathrm{salta}(k)\cdot U\cdot P,\pi\rangle &\mapsto \langle P,\pi\rangle.
\end{aligned}
$$

Gli unici stati finali sono $\mathrm{fine}(w)$ e $X_M$. Una configurazione
priva di passo e non finale è bloccata. Ne sono esempi una somma con una
sola parola e una scelta con guardia 2. La prova deve escluderli.

### Regole di traduzione

Scriviamo $\Gamma;\ell \vdash e \leadsto P$ quando il codice $P$ traduce $e$. Le regole valgono
per espressioni già tipate. $\ell$ assegna posizioni a tutte le variabili di $\Gamma$.

$$
\frac{}{\Gamma;\ell \vdash c \leadsto \mathrm{metti}(\widehat c)}\;(\mathrm{G1})
\qquad
\frac{\ell(x)=j}{\Gamma;\ell \vdash x \leadsto \mathrm{leggi}(j)}\;(\mathrm{G2})
$$

$$
\frac{\Gamma;\ell \vdash u \leadsto U \quad \Gamma;\ell \vdash v \leadsto W}
     {\Gamma;\ell \vdash u+v \leadsto U\cdot W\cdot \mathrm{somma}}\;(\mathrm{G3})
$$

$$
\frac{\Gamma;\ell \vdash q \leadsto Q \quad \Gamma;\ell \vdash u \leadsto U \quad \Gamma;\ell \vdash v \leadsto W}
{\Gamma;\ell \vdash s(q,u,v) \leadsto
 Q\cdot \mathrm{seFalso}(|U|+1)\cdot U\cdot \mathrm{salta}(|W|)\cdot W}\;(\mathrm{G4})
$$

L’unità aggiunta in G4 conta l’istruzione che scavalca il ramo falso.
La traduzione costruisce entrambi i rami. Il controllo ne percorre uno solo.
Per induzione sulle regole T1–T4 esiste una sola traduzione per ogni termine
ben tipato e disposizione $\ell$ fissata. Le foglie producono un’istruzione e
ogni altra regola concatena in modo univoco liste finite già costruite.
Qui la macchina astratta ammette salti di ogni lunghezza naturale.

### Perché quantificare sulla pila intera

Prendi ancora $(x+1)+2$, ponendo $U$ uguale al codice di $x+1$ e
$H=\mathrm{metti}(2)\cdot\mathrm{somma}\cdot\mathrm{ferma}$. Con $x=6$
e una pila contenente già la parola 42, il segmento di $U$ termina su
$[7,42]$ all’ingresso di $H$. Eseguendo il resto si raggiunge $[9,42]$
prima dell’arresto. Un generatore che svuotasse la pila prima di depositare
il 7 potrebbe superare la prova su pila vuota e perdere la parola 42.
Nel caso $2+(x+1)$ una parola già presente rappresenta il primo operando.
Perderla renderebbe impossibile la somma finale.

### Teorema 3. Correttezza della compilazione

**Lemma del seguito.** Siano $\Gamma \vdash e:A$, $\rho \models \Gamma$, $\Gamma;\ell \vdash e \leadsto P$ e $R$ una
tabella che rappresenta $\rho$ secondo $\ell$. Per ogni pila di parole $\pi$ e ogni
seguito di istruzioni $H$,

$$
\begin{aligned}
D_\rho(e)=V(a)&\implies
  \langle P\cdot H,\pi\rangle_R \mapsto^* \langle H,\widehat a::\pi\rangle_R,\\
D_\rho(e)=E&\implies
  \langle P\cdot H,\pi\rangle_R \mapsto^* X_M.
\end{aligned}
$$

Il segmento non esegue alcuna istruzione di $H$. Nel caso di successo
aggiunge esattamente una parola e conserva l’intera pila sottostante.
Non richiediamo che $H$ sia corretto. La prova termina alla sua entrata.

**Dimostrazione per induzione sulla derivazione di traduzione.**

- **G1.** Il passo di deposito mette $\widehat c$ sulla pila. C1 dà $V(c)$.
- **G2.** Il passo di lettura mette $R(\ell(x))$ sulla pila. Per l’ipotesi di
  rappresentazione questa parola è $\widehat{\rho(x)}$, come richiesto da C2.
- **G3.** Applichiamo l’ipotesi su $U$ con seguito $W\cdot \mathrm{somma}\cdot H$.
  Se fallisce, otteniamo $X_M$ senza eseguire $W$. Se riesce con $a$,
  applichiamo l’ipotesi su $W$ con pila $\widehat a::\pi$ e seguito
  $\mathrm{somma}\cdot H$. Se fallisce, l’errore è ancora quello di C3.
  Se riesce con $b$, raggiungiamo la pila $\widehat b::\widehat a::\pi$.
  Per ogni $a\in |I|$ vale $d(\widehat a)=a$, per definizione del resto
  e distinzione dei due segni. Dunque $z=a+b$. Le due regole di somma
  producono la codifica del risultato di $S$ oppure l’arresto $X_M$.
- **G4.** L’ipotesi su $Q$ lascia il bit della guardia in cima alla pila e
  il controllo davanti alla decisione. L’istruzione consuma il bit. Se è 1,
  l’ipotesi su $U$ usa come seguito $\mathrm{salta}(|W|)\cdot W\cdot H$.
  In caso di successo il salto supera esattamente $W$ lasciando intatta
  la pila risultante. Se il bit è 0, la decisione supera $U$ e il salto
  incondizionato. Restano $W\cdot H$ e la pila iniziale $\pi$. L’ipotesi su $W$
  porta al punto voluto. In entrambi i casi l’eventuale errore del ramo
  scelto arresta la macchina prima di $H$. È esattamente C4.

Ogni segmento è finito per induzione e ogni passo è univoco. Scegliendo
la pila vuota e $H=\mathrm{ferma}$, il passo finale rende osservabile
la parola di ritorno in caso di successo. In caso di errore il segmento
è già terminato. La traduzione esiste per ogni termine del frammento,
quindi il teorema esclude anche il rifiuto sistematico della traduzione.

## Teorema di preservazione

Le due funzioni di osservazione si definiscono sugli stati finali.
Indicando con $d_A$ la decodifica per il tipo $A$, valgono

$$
\begin{aligned}
\mathrm{oss}_I(\mathsf{R}(a,\varepsilon)) &= V(a), &
\mathrm{oss}_I(X) &= E,\\
\mathrm{oss}_M^A(\mathrm{fine}(w)) &= V(d_A(w)), &
\mathrm{oss}_M^A(X_M) &= E.
\end{aligned}
$$

Per gli interi $d_I=d$. Per i logici $d_L$ è definita soltanto su 0 e 1,
che decodifica come falso e vero. Il lemma del seguito garantisce che ogni
parola restituita sia nel dominio della decodifica del tipo atteso.
Chiamiamo $\mathrm{interpreta}(e,\rho)$ lo stato finale da
$\mathsf{L}(e,\varepsilon)$ e $\mathrm{esegui}(B,R)$ quello da
$\langle B,[]\rangle_R$.

Per una qualunque espressione $\Gamma \vdash e:A$, un ambiente $\rho \models \Gamma$, la sua
rappresentazione $R$ e la traduzione $\Gamma;\ell \vdash e \leadsto P$, abbiamo

$$
\begin{aligned}
 e \to_{\rho}^* r
 &\iff D_\rho(e)=r\\
 &\iff \mathrm{oss}_I(\mathrm{interpreta}(e,\rho))=r\\
 &\iff \mathrm{oss}_M^A(\mathrm{esegui}(P\cdot \mathrm{ferma},R))=r.
\end{aligned}
$$

**Dimostrazione.** Il teorema 1 identifica l’esito del sorgente. Il teorema
2 con continuazione vuota e il teorema 3 con la sola istruzione finale
producono entrambi quell’esito. Per ogni espressione ben tipata ciascuna esecuzione esiste,
è unica e termina. Le implicazioni inverse seguono dall’unicità degli esiti e
dalla decodifica corretta. Per transitività interprete e codice tradotto
concordano. Nessuno dei due è stato usato come definizione del sorgente.

**Corollario sui contratti.** Se la precondizione esclude $E$ e il valore
di $D$ soddisfa la garanzia, entrambi gli esiti osservati soddisfano la
garanzia. La sola garanzia può lasciare aperto quale valore restituire.
Sull’ingresso 6, sia 7 sia 8 soddisfano «risultato maggiore di 6».
La preservazione richiede lo stesso valore.

Il teorema riguarda gli esiti osservabili del calcolo. Le tre relazioni possono
richiedere numeri diversi di passi interni.

### Che cosa significa conservare il significato in un contesto?

Il lemma del seguito permette anche una sostituzione locale. Siano $u$ e $v$
due termini dello stesso tipo con $D_\rho(u)=D_\rho(v)$ per ogni ambiente
ammesso. Se l’esito è un valore, le due traduzioni raggiungono lo stesso
seguito con la stessa parola sopra la stessa pila. Se l’esito è un errore,
entrambe si arrestano prima di eseguire il seguito. È la proprietà che
permette di sostituire un operando dentro un calcolo più grande, dopo aver
ricalcolato le distanze dei salti che lo attraversano.

L’uguaglianza richiede attenzione all’intervallo. Prendiamo $M$ massimo
rappresentabile. La riscrittura per associatività da $(M+1)+(-1)$ a
$M+(1+(-1))$ cambia $E$ in $V(M)$. L’uguaglianza delle due somme in $\mathbb Z$
non conserva il significato di C3. Per applicare la legge basta provare
che in entrambe le forme tutti gli intermedi valutati restano in $I$.

### Una derivazione completa

Siano $\Gamma=\{q:L,x:I\}$, $\rho(q)=\mathrm{vero}$, $\rho(x)=6$ e $w=M+1$.
Qui $w$ abbrevia l’albero di una somma, mentre $M$ è il letterale del massimo
intero. Poniamo $e=s(q,x+1,w)$. Per T2 la guardia ha tipo $L$, per T1–T3
entrambi i rami hanno tipo $I$ e per T4 l’intera scelta ha tipo $I$.

**Denotazione.** C2 dà la guardia vera. C4 sceglie $x+1$. Per C2 e C1
gli operandi valgono 6 e 1. C3 restituisce $V(7)$.

**Sorgente.** Omettiamo l’ambiente costante sulle frecce.

$$
\begin{aligned}
s(q,x+1,w)&\to s(V(\mathrm{vero}),x+1,w) &&\text{R2 e contesto}\\
&\to x+1 &&\text{R4}\\
&\to V(6)+1 &&\text{R2 e contesto}\\
&\to V(6)+V(1) &&\text{R1 e contesto}\\
&\to V(7) &&\text{R3}.
\end{aligned}
$$

**Interprete.** Abbreviamo le continuazioni
$K_q=\mathrm{scegli}(x+1,w)::\varepsilon$, $K_x=\mathrm{destra}(1)::\varepsilon$ e
$K_1=\mathrm{somma}(6)::\varepsilon$.

$$
\begin{aligned}
\mathsf{L}(e,\varepsilon)&\rightsquigarrow \mathsf{L}(q,K_q)\rightsquigarrow \mathsf{R}(\mathrm{vero},K_q)\rightsquigarrow \mathsf{L}(x+1,\varepsilon)\\
&\rightsquigarrow \mathsf{L}(x,K_x)\rightsquigarrow \mathsf{R}(6,K_x)\rightsquigarrow \mathsf{L}(1,K_1)\rightsquigarrow \mathsf{R}(1,K_1)\rightsquigarrow \mathsf{R}(7,\varepsilon).
\end{aligned}
$$

**Bersaglio.** Ogni somma occupa tre istruzioni. Le posizioni qui sotto
numerano le istruzioni da zero. La pila indicata è quella che si ha **dopo**
il passo. Le righe 6–8 descrivono il codice che rimane fuori dal percorso.

| Posizione | Istruzione | Pila con guardia vera | Prossima posizione |
| ---: | --- | --- | --- |
| 0 | $\mathrm{leggi}(\ell(q))$ | $[1]$ | 1 |
| 1 | $\mathrm{seFalso}(4)$ | $[]$ | 2 |
| 2 | $\mathrm{leggi}(\ell(x))$ | $[6]$ | 3 |
| 3 | $\mathrm{metti}(1)$ | $[1,6]$ | 4 |
| 4 | $\mathrm{somma}$ | $[7]$ | 5 |
| 5 | $\mathrm{salta}(3)$ | $[7]$ | 9 |
| 6 | $\mathrm{metti}(\widehat M)$ | Ramo escluso | |
| 7 | $\mathrm{metti}(1)$ | Ramo escluso | |
| 8 | $\mathrm{somma}$ | Ramo escluso | |
| 9 | $\mathrm{ferma}$ | Esito $\mathrm{fine}(7)$ | Arresto |

**Due variazioni che decidono la prova.** Ponendo $\rho(q)=\mathrm{falso}$,
la posizione 1 porta alla 6, perché $1+1+4=6$. La posizione 8 causa
$X_M$. Il sorgente riduce $w$ a $E$ e l’interprete arriva a $X$. Questo
ingresso rende impossibile dimostrare la sicurezza aritmetica sotto un
contratto che lo ammetta. Il teorema di preservazione continua a valere.

Alteriamo ora solo il salto alla posizione 1 riducendone l’ampiezza da 4 a 3.
Con guardia falsa la macchina raggiunge la posizione 5, salta alla 9 con
pila vuota e si blocca. Il sorgente dà un errore aritmetico ben determinato.
La mutazione viola il lemma del seguito e mostra perché occorre distinguere
un arresto previsto da uno stato senza regola applicabile.

### Controllare i tre percorsi

| Variante | Sorgente | Interprete | Bersaglio | Proprietà che decide il caso |
| --- | --- | --- | --- | --- |
| Guardia vera, $x=6$ | $V(7)$ | $\mathsf{R}(7,\varepsilon)$ | $\mathrm{fine}(7)$ | Preservazione e sicurezza |
| Guardia falsa, salto corretto | $E$ | $X$ | $X_M$ | Preservazione dell’errore |
| Guardia falsa, salto accorciato | $E$ | $X$ | Pila vuota su $\mathrm{ferma}$ | Violazione del lemma del seguito |

La terza riga serve a controllare l’ipotesi di traduzione. Il codice alterato
non ha una derivazione G4. Perciò è possibile ottenere un blocco anche
partendo dallo stesso albero ben tipato. Nel confronto scegli sempre lo stesso
ambiente e decodifica il valore con il tipo della radice.

## Confine con il compilatore disponibile

Il risultato dimostrato qui riguarda un frammento senza chiamate, effetti,
allocazioni o ricorsione, con risorse astratte sufficienti. I segmenti
costruiti nelle prove sono finiti. Tutti gli eventi interni sono invisibili.
Non occorre alcun assioma elettronico per i tre teoremi.

Per estendere la conclusione agli strumenti correnti rimangono i seguenti
obblighi di specifica.

| Collegamento | Proprietà richiesta |
| --- | --- |
| Testo → albero tipato | Dimostrare che lettura, risoluzione dei nomi e precedenze producono proprio il termine del giudizio di tipo. |
| Albero tipato → albero elaborato | Per ogni trasformazione conservare la relazione con il sorgente, compresa la selezione del ramo. |
| Albero elaborato → [interprete attuale](../../tale/interprete.py) | Collegare le chiamate ricorsive dell’interprete alle continuazioni e gli interi dell’ospite ai valori di $I$ sui percorsi verificati. |
| Albero elaborato → [codice a registri virtuali](catena.md#come-si-traduce-un-espressione-scalare) | Provare il corrispondente del lemma del seguito con registri vivi, posizioni temporanee e bersagli di salto. |
| Codice a registri → ARM64 | Giustificare la codifica, il contatore di programma, le condizioni NZCV, i registri preservati, l’allineamento e i limiti della pila. |
| Immagine → esecuzione | Applicare le [ipotesi del profilo](elettronica.md#dal-segnale-al-risultato-osservabile) al caricamento, alla macchina fisica e al protocollo del processo. |

L’[interprete scalare](../../tale/interprete.py) usa l’addizione dell’ambiente
ospite, che può rappresentare anche somme oltre 64 bit. Per collegarlo a C3
sul dominio verificato serve la prova di sicurezza degli intermedi. Sullo
stesso dominio si dovrà giustificare ogni controllo omesso nel codice nativo.
Il superamento esplicito introdotto nel modello serve a formulare questa
obbligazione anche sui casi che la verifica deve respingere.

Il bersaglio a pila è una specifica ausiliaria. Un generatore a registri
può dimostrare direttamente il proprio lemma sul sorgente oppure stabilire
una simulazione con la macchina a pila. In entrambi i casi è necessario
collegare la posizione del codice ai dati ancora vivi e dimostrare progresso.
Il [riscontro del codice emesso](catena.md#obiettivo-di-preservazione-semantica)
e il confronto fra esecuzioni forniscono oggi controlli parziali di tale
corrispondenza.
