<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dal segnale al bit

La [scelta che restituisce 7](semantica.md#una-derivazione-completa) usa
un bit per evitare il ramo dove la somma fallisce. Nella macchina a pila
il bit arriva dall’ambiente e vale esattamente 0 o 1. Se quel bit proviene
dall’uscita di un registro, che cosa permette di leggere 1 proprio quando
il selettore sceglie il ramo?

Segui il segnale dall’uscita della porta logica fino al circuito che sceglie
il ramo. La porta produce una tensione. Il registro interpreta quella tensione
in un preciso intervallo di tempo e una cella conserva il bit fino alla
lettura. In questo percorso un livello elettrico corretto può arrivare troppo
tardi. Viceversa, un segnale che arriva in tempo può avere un’ampiezza che il
ricevitore non sa interpretare. Per distinguere questi casi servono sia soglie
di tensione sia vincoli sui tempi. Alla fine potrai
indicare quale premessa manca se la lettura restituisce il vecchio bit.
Le formule di questo capitolo appartengono alla [proposta assiomatica](teoria.md).
Le tensioni e i tempi usati negli esempi servono a illustrare i calcoli.
Per applicarli a un circuito reale occorre conoscere i valori garantiti
per quel circuito nelle condizioni di impiego considerate.

## Assiomi elettronici

Nel calcolo di C3 una somma ha lo stesso significato su qualsiasi macchina.
La [prova di preservazione](semantica.md#teorema-di-preservazione) usa
soltanto le equazioni astratte. Le ipotesi fisiche entrano quando si vuole
applicare quel risultato alle osservazioni su un dispositivo.

Un **assioma elettronico** è una proposizione ammessa per un modello
fisico dichiarato. Per chi progetta il circuito è un requisito da giustificare
con caratterizzazione, misure o una teoria più fine. Per chi usa il modello è
un’ipotesi esplicita di un teorema condizionale.

Fissiamo un profilo $\Pi$ che indichi il dispositivo, il campo di tensione
di alimentazione, la temperatura, il carico, i tempi di osservazione e i
guasti ammessi. Distinguiamo gli istanti dalle durate e misuriamo
le tensioni in volt rispetto a un riferimento comune. Una somma fra un
istante e una durata è un istante. La differenza fra due istanti è una
durata con segno.

Un segnale ha tipo $v : \mathrm{Istante} \to \mathrm{Tensione}$. Il tipo **Bit**
è la somma disgiunta $1+1$ di due copie del tipo unitario. Per descrivere
quanto si può dedurre da una tensione usiamo la somma $1+\mathrm{Bit}$. La prima alternativa significa
«nessuna garanzia», la seconda contiene il bit garantito. È la costruzione
matematica del tipo opzionale. L’incertezza appartiene alla descrizione
della misura e lascia aperto quale bit leggerà il ricevitore.

Fissate le soglie $L<H$, definiamo la decodifica sul campo operativo

$$
D(u)=\begin{cases}
\mathrm{certo}(0) & u \le L,\\
\mathrm{incerto} & L < u < H,\\
\mathrm{certo}(1) & u \ge H.
\end{cases}
$$

La **stabilità** di un dato al fronte attivo $t$ è il predicato

$$
\mathrm{Stabile}(v,t,b) \iff
\forall s\in[t-t_{su},t+t_h],\quad D(v(s))=\mathrm{certo}(b).
$$

Per leggere la formula, parti dall’istante $t$ in cui il registro campiona
il dato. Arretra del tempo di preparazione $t_{su}$ e avanza del tempo di
mantenimento $t_h$. A ogni istante $s$ della finestra così ottenuta il
ricevitore deve riconoscere lo stesso bit $b$. La tensione può oscillare
all’interno della fascia ammessa per quel bit. Basta però un solo istante
nella zona indeterminata per far venir meno questa ipotesi di stabilità.

In questa formula $D$ decodifica una tensione. Quando compare il pedice
$\rho$, come in $D_\rho(e)$, stiamo invece usando il significato matematico
dell’espressione di programma definito nel capitolo sugli assiomi.

La stabilità è una definizione. L’effetto di un fronte sul registro
richiede un’ipotesi sul circuito. Proponiamo tre schemi per un circuito
sincrono astratto.

| Nome | Ipotesi del profilo | Conclusione assunta |
| --- | --- | --- |
| **E1. Propagazione** | Gli ingressi di una porta restano ai livelli validi $x$ su $[t,t+d_{max}]$. | Al termine il livello d’uscita è valido e codifica la funzione booleana $g(x)$. |
| **E2. Campionamento** | Vale $\mathrm{Stabile}(v,t,b)$, con abilitazione e segnali di controllo validi. | Al tempo $t+t_{cq,max}$ l’uscita del registro codifica $b$, in assenza di un altro aggiornamento. |
| **E3. Ritenzione** | Una cella valida conserva alimentazione e condizioni di mantenimento su $[t,u]$. Il profilo esclude scritture, azzeramenti ed eventi di guasto esterno. | La lettura logica allo stato stabile in $u$ coincide con quella in $t$. |

Qui $d_{max}$ è il ritardo massimo di propagazione, $t_{su}$ e $t_h$
sono i tempi di preparazione e mantenimento, $t_{cq,max}$ è il ritardo
massimo fra fronte attivo e uscita valida. Gli intervalli devono appartenere
al dominio del profilo. Se il dato cambia durante la preparazione, E2
lascia aperto anche il caso in cui venga letto il vecchio bit.
Per dimostrare che il dato arriva in tempo fra due registri servono il ritardo
minimo e quello massimo del cammino, il disallineamento degli orologi e i
margini temporali.

### Leggere una finestra di campionamento

Scegli per esercizio $t=10$ ns, $t_{su}=2$ ns e $t_h=1$ ns. Per concludere
che il dato è stabile a uno, la tensione deve restare almeno pari a $H$
nell’intero intervallo chiuso da 8 a 11 ns. Un campione valido al solo tempo
10 ns lascia scoperti gli istanti precedenti e successivi. Basta una discesa
sotto $H$ a 9 ns per invalidare la premessa di E2. L’esito concreto del
campionamento resta allora da determinare con un modello più preciso.

### Teorema del margine di rumore

Consideriamo una linea a un istante stabile. Usiamo volt e soglie illustrative.
Il trasmettitore garantisce al più 0,2 V per lo zero e almeno 0,8 V per l’uno.
Il ricevitore riconosce zero fino a 0,3 V incluso e uno da 0,7 V incluso.
Assumiamo valida questa decodifica in tutto l’intervallo di tensioni ricevute
considerato. Il canale somma alla tensione $v$ una perturbazione $\eta$.

I **margini di rumore** sono $M_L=V_{IL,max}-V_{OL,max}$ per il livello basso
e $M_H=V_{OH,min}-V_{IH,min}$ per quello alto. Le lettere $I$ e $O$ indicano
ingresso del ricevitore e uscita del trasmettitore. In questo modello, se
$|\eta| \le \min(M_L,M_H)=0{,}1$ V, il livello logico si conserva.

**Dimostrazione.** Quando il trasmettitore invia zero, $v+\eta \le 0{,}2+0{,}1=0{,}3$. Per l’uno,
$v+\eta \ge 0{,}8-0{,}1=0{,}7$. Il margine è ottimale per queste sole ipotesi.
Aumentandolo di un qualunque $\varepsilon>0$, basta prendere $v=0{,}2$ e
$\eta=0{,}1+\varepsilon$ per uscire dalla zona garantita dello zero. Un livello nella zona
indeterminata può ancora essere letto correttamente. Le soglie illustrano un
modello didattico e richiederebbero una caratterizzazione specifica per essere
applicate a un dispositivo Apple.

## Dal segnale al risultato osservabile

Per confrontare un circuito con il programma che esegue usiamo le
[tracce delle esecuzioni massimali](teoria.md#come-si-esegue-un-calcolo).
Nel circuito registriamo le tensioni e gli istanti di campionamento.
Nel registro osserviamo il bit acquisito. Nel programma osserviamo il ramo
scelto e il risultato.

Il livello più concreto $X$ **raffina** il livello astratto $Y$ se ogni
comportamento di $X$, tradotto nelle osservazioni di $Y$, è consentito da $Y$.
Scriviamo $Tr(X)$ per le tracce complete di $X$, comprensive dell’esito, e
$\alpha$ per la proiezione che conserva gli eventi visibili al livello superiore.
L’obbligo è

$$
\alpha(Tr(X))\subseteq Tr(Y).
$$

Qui $\alpha(Tr(X))$ è l’insieme delle proiezioni di tutte le tracce di $X$.
Se il dispositivo continua a compiere passi interni senza consegnare il bit,
la proiezione deve conservare la divergenza. Altrimenti una lettura che
attende per sempre potrebbe apparire come una lettura terminata senza
produrre eventi. Per la stessa ragione conserviamo anche gli errori.

### Quali assiomi elettronici usa una prova?

Consideriamo un dispositivo astratto che prima calcola un bit di confronto,
poi lo campiona e infine lo conserva fino alla selezione di un risultato.
Sia $x$ l’ingresso e sia $g(x)$ il bit atteso. L’obiettivo locale $G$ è
che il selettore riceva proprio $g(x)$ all’istante di lettura $u$.

Supponiamo ingressi validi e stabili a partire da $s$ fino alla fine della
finestra di campionamento. Nel profilo applichiamo E1 alla porta
insieme al canale fino al punto di campionamento. Il canale conserva il
livello logico e la sua latenza è inclusa in $d_{max}$. Al tempo di uscita
valida di E2 la lettura stabile della cella coincide con il bit presentato
in uscita. Questa premessa permette di applicare E3 alla stessa cella.
Consideriamo la lettura del selettore come osservazione diretta del registro.
Il profilo garantisce alimentazione, controlli validi, assenza di scritture,
azzeramenti e guasti esterni dopo l’acquisizione e le due disuguaglianze

$$
s+d_{max} \le t-t_{su},\qquad t+t_{cq,max}\le u.
$$

1. **E1.** Scegli un istante $r$ nella finestra. Per la prima disuguaglianza
   vale $s\le r-d_{max}$. Gli ingressi restano ai livelli previsti su
   $[r-d_{max},r]$. E1 sul cammino completo dà il livello $g(x)$ all’istante
   $r$. Poiché $r$ era arbitrario, il livello vale in tutta la finestra.
2. **E2.** All’istante $t+t_{cq,max}$ il registro presenta il bit acquisito.
   Assumiamo che questo punto di osservazione coincida con la lettura stabile
   della cella a cui applichiamo E3.
3. **E3.** La seconda disuguaglianza permette di estendere la lettura
   da $t+t_{cq,max}$ fino a $u$, in assenza delle interferenze escluse da E3.
   Il selettore riceve quindi $g(x)$.

**Esempio numerico.** In nanosecondi scegli $s=4$, $d_{max}=4$, $t=10$,
$t_{su}=2$, $t_h=1$, $t_{cq,max}=3$ e $u=15$. Il confronto è garantito
all’istante 8, proprio all’inizio della finestra. Per assicurare anche il
livello all’istante 11, E1 usa la stabilità degli ingressi sul tratto
$[7,11]$. Il bit è garantito all’uscita del registro all’istante 13.
E3 copre il tratto $[13,15]$. Portando soltanto $s$ a 5, il limite sul tempo di arrivo diventa
9 e la prova lascia scoperto l’inizio della finestra.

Proviamo a togliere una premessa per volta. Scegliamo $g(x)=1$, un registro
inizialmente a zero e una lettura strettamente successiva al tempo di uscita
valida. Nel modello di questo collegamento si possono costruire tre alternative.

| Premessa omessa | Comportamento compatibile con le altre due | Bit letto |
| --- | --- | --- |
| E1 | La porta mantiene stabile il livello che codifica 0 e il registro memorizza quel valore. | 0 |
| E2 | La porta mantiene stabile il livello che codifica 1. Al fronte attivo il registro è abilitato, ma conserva il precedente valore 0. | 0 |
| E3 | Il registro acquisisce il valore 1. La cella perde il bit prima della lettura, anche se i segnali di controllo restano invariati. | 0 |

Questi modelli dimostrano l’indipendenza relativa dei tre obblighi per
questo collegamento. Il margine di rumore è una possibile giustificazione
della premessa sul canale. I valori numerici di quell’esempio restano fuori
dalla teoria del calcolo.

### Comporre due livelli di osservazione

Supponi di aver verificato il passaggio da un circuito $X$ alle operazioni
di un registro $Y$ mediante $\alpha$, e dal registro alle scelte di un modello
$Z$ mediante $\beta$. La prima proiezione traduce una tensione valida in un
bit. La seconda traduce il bit nel ramo scelto. Per ogni traccia $r$ di $X$,
la prima prova dà $\alpha(r)\in Tr(Y)$. Applicando la seconda a quella
traccia ottieni $\beta(\alpha(r))\in Tr(Z)$. Quindi

$$
(\beta\circ\alpha)(Tr(X))
    \subseteq \beta(Tr(Y))
    \subseteq Tr(Z).
$$

Questo argomento richiede che entrambe le proiezioni usino la stessa
nozione di traccia del registro. Se una lettura incerta può bloccare la
selezione, il blocco deve restare visibile anche dopo la composizione.
Nel [calcolo scalare](semantica.md#una-derivazione-completa) con guardia vera
il selettore riceve 1. Se il registro fornisse 0, il calcolo raggiungerebbe
il ramo della somma fuori limite.
La [regola G4](semantica.md#regole-di-traduzione) genera il codice dei due
rami e i salti che li collegano. Durante l’esecuzione, l’istruzione `seFalso`
usa il bit ricevuto per selezionare il ramo. La prova del collegamento fra
circuito e macchina astratta deve assicurare che quel bit coincida con
l’esito del confronto.

### Quando il confronto non produce un salto?

Sulla macchina a pila osserviamo il ramo per ricostruire la dimostrazione.
Nel [programma massimo](chiamate-arm64.md#come-si-sceglie-fra-due-parametri)
osserviamo invece il valore scelto. L’istruzione `CSEL` può consegnarlo senza
un salto. Per confrontare le tracce fissa quindi il confine dell’osservazione
prima di applicare il criterio di raffinamento. Con ingressi uguali i due
registri offrono lo stesso dato. Cambiare `>` in `>=` conserva quel risultato,
ma cambia il bit interno in caso di parità. È una differenza rilevante per
la prova sul confronto e invisibile a chi riceve soltanto il massimo.

La [relazione di trasferimento](correttezza.md#dal-calcolo-alla-macchina)
richiede in ogni caso accessi sicuri. Se il ramo escluso leggesse un byte
privo di permesso, la coincidenza del risultato visibile lascerebbe aperto
l’obbligo sull’accesso anticipato. La modellazione delle osservazioni
microarchitetturali richiederebbe di precisare anche quali eventi interni
possano essere rilevati dall’esterno.

### Che cosa assumiamo su Apple Silicon?

Indichiamo con $B$ la sequenza di byte dell’eseguibile caricato in memoria.
Fissiamo un insieme $U$ di ingressi e scegliamo un dato $y$ in questo insieme.
Sul Mac possono cambiare l’ordine delle operazioni interne e il tempo necessario a
completarle. Per confrontare due esecuzioni ci interessa sapere quali effetti
diventano visibili al programma. Indichiamo con $\alpha_{arch}$ la proiezione
che trattiene proprio questi effetti.

La formula seguente esprime l’ipotesi che, per ogni ingresso ammesso,
ciascuna esecuzione osservabile del dispositivo rientri fra i comportamenti
previsti dal modello di ARM64 e macOS.

$$
\forall y\in U,\quad
\alpha_{arch}(Tr_{\mathrm{Mac}}(B,y))\subseteq Tr_{\mathrm{ARM64+macOS}}(B,y).
$$

La proiezione conserva gli effetti architetturali confermati e gli eventi
del processo. La prova del compilatore può partire da questa interfaccia.
Per giustificare la premessa sul dispositivo fisico servirebbe un modello
dell’implementazione e una prova che esso realizza l’interfaccia. Un’istruzione
può richiedere più stadi interni e condividere il circuito con altre istruzioni.
Gli schemi E1–E3 riguardano il collegamento astratto appena descritto.

Sul Mac attuale il [riscontro del codice](catena.md#dove-si-estende-la-fiducia)
controlla proprietà dei byte emessi. La conformità del processore alle
istruzioni modellate rimane un’ipotesi architetturale. I tre schemi elettronici
da soli lasciano aperta la correttezza dell’intero processore. Il tempo al
[95º percentile](prestazioni.md) è una statistica su esecuzioni osservate.
Un limite temporale universale richiederebbe altre ipotesi e un’altra prova.
