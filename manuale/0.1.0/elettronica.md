<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dal segnale al bit

La [scelta che restituisce 7](semantica.md#una-derivazione-completa) usa
un bit per evitare il ramo dove la somma fallisce. Nella macchina a pila
il bit arriva dall’ambiente e vale esattamente 0 o 1. Se quel bit proviene
dall’uscita di un registro, che cosa permette di leggere 1 proprio quando
il selettore sceglie il ramo?

Seguiremo tre passaggi. Una porta produce il confronto, il registro lo
campiona e una cella lo conserva. Useremo una soglia di tensione per il
primo problema e una finestra di tempo per il secondo. Alla fine potrai
indicare quale premessa manca se la lettura restituisce il vecchio bit.
Le formule di questo capitolo appartengono alla [proposta assiomatica](teoria.md).
I valori numerici sono esempi didattici.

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

Qui $D$ decodifica una tensione. Il pedice $\rho$ distingue la denotazione
$D_\rho$ di un’espressione nel capitolo sugli assiomi.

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

**Dimostrazione.** Per lo zero, $v+\eta \le 0{,}2+0{,}1=0{,}3$. Per l’uno,
$v+\eta \ge 0{,}8-0{,}1=0{,}7$. Il margine è ottimale per queste sole ipotesi.
Aumentandolo di un qualunque $\varepsilon>0$, basta prendere $v=0{,}2$ e
$\eta=0{,}1+\varepsilon$ per uscire dalla zona garantita dello zero. Un livello nella zona
indeterminata può ancora essere letto correttamente. Le soglie illustrano un
modello didattico e richiederebbero una caratterizzazione specifica per essere
applicate a un dispositivo Apple.

## Dal segnale al risultato osservabile

Per collegare due livelli chiediamo un **teorema di raffinamento**.
Scriviamo $Tr(X)$ per le tracce massimali ammesse dal modello $X$, comprensive
dell’esito, e $\alpha$ per la funzione che traduce una traccia concreta negli
eventi visibili al livello superiore. L’obbligo è $\alpha(Tr(X)) \subseteq Tr(Y)$.
Qui $\alpha(Tr(X))$ indica l’immagine di tutto l’insieme delle tracce
sotto $\alpha$. La proiezione deve conservare anche la divergenza silenziosa
e gli errori.
Per giustificarla occorre escludere un’esecuzione infinita di soli passi
interni quando il calcolo astratto deve terminare.

### Quali assiomi elettronici usa una prova?

Consideriamo un dispositivo astratto che prima calcola un bit di confronto,
poi lo campiona e infine lo conserva fino alla selezione di un risultato.
Sia $x$ l’ingresso e sia $g(x)$ il bit atteso. L’obiettivo locale $G$ è
che il selettore riceva proprio $g(x)$ all’istante di lettura $u$.

Supponiamo ingressi validi e stabili a partire da $s$ fino alla fine della
finestra di campionamento. La porta e il registro sono collegati da un canale
che conserva il livello logico. La sua latenza è inclusa in $d_{max}$.
Il profilo garantisce alimentazione, controlli validi, assenza di aggiornamenti
successivi e le due disuguaglianze

$$
s+d_{max} \le t-t_{su},\qquad t+t_{cq,max}\le u.
$$

1. **E1** applicato a ogni istante della finestra, risalendo di $d_{max}$,
   assicura il livello $g(x)$ sull’ingresso del registro per tutta la finestra.
2. **E2** garantisce che l’uscita codifichi quel bit dopo il fronte attivo.
3. **E3** sulla cella del registro conserva il bit fino a $u$. Segue $G$.

**Esempio numerico.** In nanosecondi scegli $s=4$, $d_{max}=4$, $t=10$,
$t_{su}=2$, $t_h=1$, $t_{cq,max}=3$ e $u=15$. Il confronto è garantito
all’istante 8, proprio all’inizio della finestra. Per assicurare anche il
livello all’istante 11, E1 usa la stabilità degli ingressi sul tratto
$[7,11]$. Il registro dà il bit entro l’istante 13. E3 copre il tratto
$[13,15]$. Portando soltanto $s$ a 5, il limite sul tempo di arrivo diventa
9 e la prova lascia scoperto l’inizio della finestra.

Proviamo a togliere una premessa per volta. Scegliamo $g(x)=1$, un registro
inizialmente a zero e una lettura strettamente successiva al tempo di uscita
valida. Nel modello di questo collegamento si possono costruire tre alternative.

| Premessa omessa | Comportamento compatibile con le altre due | Bit letto |
| --- | --- | --- |
| E1 | La porta presenta uno zero stabile e il registro lo memorizza correttamente. | 0 |
| E2 | La porta presenta uno stabile 1 e il registro conserva il vecchio zero anche al fronte abilitato. | 0 |
| E3 | Il registro cattura 1 e la cella perde il bit prima della lettura, a controlli invariati. | 0 |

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
Per l’ingresso con guardia vera del [calcolo scalare](semantica.md),
una lettura stabile errata sceglierebbe il ramo della somma fuori limite.
La regola G4 sceglie il ramo indicato dal bit ricevuto. La prova del
collegamento deve assicurare che sia il bit atteso.

### Che cosa assumiamo su Apple Silicon?

Per un’immagine $B$ e un dominio di ingressi $U$ la premessa architetturale
del profilo nativo è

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
