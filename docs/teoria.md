# Sistema assiomatico di TALE

**Quale calcolo esprime un programma, e perché possiamo fidarci del risultato
sia quando lo interpretiamo sia quando lo eseguiamo dopo averlo compilato?**
Per rispondere, diamo al sorgente un significato matematico indipendente dai
due procedimenti. Possiamo così riconoscere anche un errore comune a entrambi.

Questa è una **specifica proposta**. Il primo frammento ha quattro equazioni
indipendenti. La semantica a passi, la traduzione e la realizzazione fisica
hanno obblighi di prova distinti. Le formule sono notazione matematica.
La [grammatica](lingua.md) e le [regole di verifica](verifica.md) descrivono
il linguaggio disponibile. La [catena di compilazione](catena.md) precisa
quali passaggi vengono controllati oggi.

## Quali assiomi servono?

Fissiamo la teoria di base $T$, un insieme di ipotesi $H$ e una garanzia $G$.
Una premessa aggiuntiva $A$ entra nel profilo di $G$ se sappiamo indicare
il passaggio che la usa. Per giustificarne la **necessità relativa** chiediamo
due argomenti distinti.

1. **Sufficienza.** Da $T,H,A$ si deriva $G$.
2. **Prova per sottrazione.** Esiste un modello di $T,H$ che viola $G$
   quando si lascia libera la proprietà espressa da $A$.

In tal caso $H$ da solo, nella teoria $T$, lascia aperto un comportamento
che vogliamo escludere. Per sostenere la tesi più forte che ogni realizzazione
di $G$ debba soddisfare proprio $A$, occorre provare anche $T,H ⊨ (G ⇒ A)$.
Un’implementazione può per esempio ottenere la stessa affidabilità correggendo
un errore oppure impedendolo alla fonte.

| Livello | Che cosa si fissa | Che cosa si deve dimostrare |
| --- | --- | --- |
| Fondamenti | Giudizi di tipo, logica, uguaglianza, naturali e induzione nella [teoria di base proposta](prove.md#un-nucleo-per-i-tipi-dipendenti) | Correttezza delle regole rispetto al modello scelto. |
| Calcolo TALE | Equazioni caratteristiche delle espressioni e regole di transizione delle risorse | Determinismo, sicurezza e terminazione nel frammento considerato. |
| Interpretazione | Stati e passi dell’interprete, relazione fra ambiente e valori interni | L’interprete realizza il calcolo del sorgente. |
| Compilazione | Traduzione, convenzione di chiamata e semantica delle istruzioni bersaglio | L’esecuzione del codice prodotto realizza lo stesso calcolo. |
| Esecuzione fisica | Profilo del dispositivo e ipotesi sull’ambiente | Il comportamento osservato è ammesso dal modello della macchina. |

Una legge di libreria, la correttezza dell’interprete e la correttezza del
compilatore sono **teoremi da ottenere**. Assumerli fra le premesse renderebbe
circolare la verifica che ci interessa.

## Primo nucleo di calcolo

Partiamo dalle espressioni pure, finite e senza chiamate. Assumiamo come
base matematica i naturali con induzione e l’ordine usuale degli interi.
Il dominio di `Intero` è $\mathbb{I}=[-2^{63},2^{63}-1]∩ℤ$. Il dominio dei valori
logici è $𝔹=\{\mathrm{vero},\mathrm{falso}\}$. Un ambiente $ρ$ assegna a
ogni variabile del contesto un valore del tipo dichiarato. Il giudizio
$Γ ⊢ e : A$ restringe l’analisi alle espressioni ben tipate. Usiamo la
[definizione di tipo](#che-cosè-un-tipo) per distinguere un intero da un
valore logico. La firma di questo frammento comprende letterali interi e
logici, variabili, somma di interi e scelta fra rami dello stesso tipo.

### Assiomi equazionali del calcolo scalare

Sia $D_ρ(e)$ l’esito di un’espressione ben tipata $e$. Per il tipo $A$
l’esito appartiene alla somma disgiunta dei valori di $A$ e degli errori
aritmetici. Scriviamo $\mathrm{val}(v)$ e $\mathrm{errore}(k)$ per le due
iniezioni. Definiamo il concatenamento $r ▷ f$ per casi. Su
$\mathrm{val}(v)$ dà $f(v)$, su $\mathrm{errore}(k)$ conserva lo stesso errore.

Fissiamo quattro equazioni per il significato di $D$. Qui $c$ è un letterale,
$x$ un nome dichiarato e $q$ una guardia logica. In C3 gli operandi $u,v$ sono
interi. In C4 i rami $u,v$ hanno lo stesso tipo, intero oppure logico. La
scrittura $\mathrm{scelta}(q,u,v)$ indica il condizionale con guardia $q$.

$$
\begin{aligned}
\text{C1. Costante}\quad & D_ρ(c) = \mathrm{val}(c) \\
\text{C2. Variabile}\quad & D_ρ(x) = \mathrm{val}(ρ(x)) \\
\text{C3. Somma}\quad & D_ρ(u+v) =
  D_ρ(u) ▷ (a\mapsto D_ρ(v) ▷ (b\mapsto S(a,b))) \\
\text{C4. Scelta}\quad & D_ρ(\mathrm{scelta}(q,u,v)) =
  D_ρ(q) ▷ (b\mapsto D_ρ(\mathrm{ramo}(b,u,v))).
\end{aligned}
$$

Qui $S(a,b)$ restituisce il valore della somma matematica se appartiene
a $\mathbb{I}$ e l’errore di superamento altrimenti. La funzione $\mathrm{ramo}$
seleziona l’espressione $u$ per vero e $v$ per falso **prima** di valutarla.
C3 concatena gli esiti da sinistra a destra. Le regole di passo rendono
esplicito questo ordine anche quando il risultato da solo non lo distingue.
C4 lascia senza effetti il ramo escluso. Queste equazioni sono assiomi quando
$D$ è un simbolo astratto.
Se si definisce $D$ per ricorsione strutturale, le stesse equazioni diventano
leggi di calcolo derivate dalla definizione.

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

| Equazione tolta | Interpretazione alternativa | Espressione che distingue i modelli |
| --- | --- | --- |
| C1 | Il letterale intero 1 denota 0. | Il letterale 1 dà 0. |
| C2 | Ogni variabile intera denota 0. | Con $ρ(x)=1$, $x$ dà 0. |
| C3 | La somma restituisce sempre il primo operando. | $1+1$ dà 1. |
| C4 | Si valutano entrambi i rami e si propaga il primo errore. | Con guardia vera, ramo sinistro 7 e ramo destro $(2^{63}-1)+1$ si ottiene un errore. |

Questa è una base indipendente per la firma scelta. Il linguaggio completo
richiederà altre costruzioni, fra cui confronti, chiamate e ricorsione. Per
esempio il frammento scalare stabilisce il risultato di una scelta, mentre
la prova sui prestiti può ancora esaminare entrambi i rami per sicurezza.

## Come si esegue un calcolo?

La [semantica operazionale](semantica.md) sviluppa C1–C4 con quattro regole
di inferenza per i tipi, una riduzione del sorgente e due macchine astratte.
Il [teorema di preservazione](semantica.md#teorema-di-preservazione)
dimostra che, per il frammento puro e finito, il significato dato da $D$
coincide con l’esito di ciascuna macchina, inclusi gli errori aritmetici.

Il **lemma della continuazione** consente di interpretare un operando mentre
il resto del calcolo è sospeso. Il **lemma del seguito** dimostra che il
codice di un operando, in caso di successo, aggiunge un valore sulla pila
senza alterare i dati precedenti. In caso di errore il calcolo si arresta
prima di eseguire il seguito. Applicando i due lemmi all’espressione otteniamo
la stessa risposta per due vie indipendenti.

La [derivazione completa](semantica.md#una-derivazione-completa) segue una scelta
in cui il ramo escluso contiene una somma fuori dai limiti di «Intero».
Anticipare il controllo di quella somma produce un errore osservabile.
Accorciare di un’istruzione il salto del ramo falso porta a un blocco
con pila vuota. Entrambe le varianti violano il teorema.

Per i profili con memoria, chiamate e interazione esterna avremo bisogno di
configurazioni con stato e passi etichettati da eventi. La prova scalare
considera soltanto passi interni.

Una **traccia** è la successione degli eventi visibili dopo aver nascosto
i passi interni. Per ogni esecuzione massimale conserviamo la traccia e uno fra
ritorno con valore, errore, blocco imprevisto e divergenza. Una divergenza
silenziosa resta tale anche quando la traccia visibile è vuota. La sicurezza
richiede che ogni prefisso dell’esecuzione rispetti i permessi. La terminazione
richiede che tutti i percorsi ammessi raggiungano un esito finale consentito.

### Perché interpretazione e compilazione devono concordare?

Siano $S(P,x)$ il comportamento del sorgente, $I(P,x)$ quello
dell’interprete, $C(P)$ la traduzione e $M(B,y)$ l’esecuzione dell’immagine
$B$ sull’ingresso codificato $y$. Per una funzione deterministica ammessa,
con ingresso $x$ nel dominio e risorse sufficienti, chiediamo due teoremi
separati. Le proiezioni $α_I$ e $α_M$ riportano gli esiti e gli eventi al
livello del sorgente.

$$
\begin{aligned}
\text{Adeguatezza dell’interprete}\quad&
 α_I(I(P,x))=S(P,x),\\
\text{Correttezza della compilazione}\quad&
 C(P)=B \implies α_M(M(B,\mathrm{codifica}(x)))=S(P,x).
\end{aligned}
$$

Per un’espressione pura del primo nucleo il riferimento $S$ è l’esito di $D$
con traccia vuota. Per le funzioni totali occorre anche provare che la
compilazione riesca sul profilo promesso e che ogni ingresso ammesso dia un
ritorno. La seconda formula da sola sarebbe vera anche per un compilatore che
rifiutasse ogni programma. Per il frammento C1–C4 la specifica dimostra
l’esistenza della traduzione e la terminazione dei due modelli. Il
[passaggio al codice ARM64](semantica.md#confine-con-il-compilatore-disponibile)
richiede ulteriori lemmi di rappresentazione e di simulazione.

**Caso decisivo.** Consideriamo una scelta fra il valore 7 e una somma che
supera il limite di un intero. Se la guardia è vera, C4 dà 7. Un interprete
che valutasse entrambi i rami potrebbe fallire. Un compilatore che emettesse
un ciclo infinito violerebbe la terminazione, anche se la frase «quando
entrambi terminano i risultati coincidono» restasse vera. Un’istruzione
macchina può anticipare un calcolo soltanto se la sua esecuzione preserva
la sicurezza e le osservazioni richieste.

L’[interprete](../tale/interprete.py) opera già su una rappresentazione
elaborata dal compilatore. Un errore comune nella traduzione di una vista
potrebbe quindi far concordare entrambi sul byte sbagliato. La prova deve
partire dal significato della vista nel sorgente, prima della sua riduzione.

Gli ingressi esterni seguono il [contratto del processo](catena.md#obiettivo-di-preservazione-semantica).
Per il canale scalare decimale una riga fuori dominio deve produrre il
rifiuto con codice 65. L’errore di lettura o di risorse ha una specifica
distinta. Il rifiuto della compilazione precede l’esecuzione del processo.

## Che cos’è un tipo?

La formazione dei tipi precede le equazioni C1–C4. Riportiamo qui il modello
dei valori necessario per interpretarle e le costruzioni che serviranno
per estendere il nucleo alle sequenze e alle risorse.

Distinguiamo il tipo scritto nel programma dalla sua interpretazione.
Il **giudizio di formazione** $\Gamma \vdash A\ \mathrm{tipo}$ stabilisce che $A$ è
un tipo ben formato. $Γ ⊢ a : A$ è un **giudizio di tipo**.
Dice che, sotto le ipotesi e le dichiarazioni raccolte nel contesto $Γ$,
il termine $a$ ha tipo $A$.

Per interpretare un tipo chiuso, ossia privo di variabili libere,
scegliamo come primo modello una coppia

$$
[\![A]\!] = (|A|,\; \approx_A).
$$

- Il **supporto** $|A|$ è l’insieme dei valori ammessi.
- La **relazione di equivalenza** $\approx_A$ stabilisce quando due valori
  sono uguali per quel tipo. Deve essere riflessiva, simmetrica e transitiva.
- Ogni operazione pura sul tipo deve **rispettare l’equivalenza**.
  Se $x \approx_A y$, una funzione pura e totale $f : A → B$ deve
  soddisfare $f(x) \approx_B f(y)$.

Una coppia di questo genere si chiama *insieme munito di equivalenza*
(*setoid*). Possiamo pensare a due frazioni rappresentate da coppie di interi
con denominatore positivo. Le coppie $(1,2)$ e $(2,4)$ sono distinte.
Come numeri razionali sono equivalenti perché $1·4=2·2$. Leggere il numeratore
grezzo darebbe 1 e 2. Per renderlo un’operazione sui razionali dovremmo prima
scegliere una forma canonica, per esempio la frazione ridotta ai minimi termini.

La **specifica** di un tipo stabilisce come formarlo, come introdurre valori,
come eliminarli per ricavarne informazioni e
quali equazioni seguono dal calcolo. Per un prodotto $A × B$ la coppia
$(a,b)$ introduce un valore. La prima proiezione lo usa. L’equazione
$\pi_1(a,b)=a$ segue dalla definizione della proiezione.

L’equivalenza matematica, l’uguaglianza per calcolo nel sistema di tipi
e la disponibilità di un confronto eseguibile sono questioni distinte.
Per esempio, un reale è **calcolabile** se un algoritmo totale fornisce per
ogni precisione naturale $p$ un razionale $q_p$ tale che
$|x-q_p| ≤ 2^{-p}$. La radice di 2 è calcolabile. L’uguaglianza esatta di due
reali calcolabili dati mediante tali algoritmi è in generale indecidibile.

In particolare, il supporto di `Intero` è il segmento degli interi da
$-2^{63}$ a $2^{63}-1$. Una funzione matematica totale è definita su ogni
elemento del dominio. Un programma che la realizza deve anche terminare.
Per $x=2^{63}-1$ l’identità $(x+1)-1=x$ vale in $ℤ$. In TALE il primo
passaggio esce dal dominio di `Intero`. Il contratto deve giustificare
gli intermedi oltre al risultato.

### Come può un tipo dipendere da un valore?

Un **predicato** $P$ su $A$ è una proprietà di un elemento di $A$.
Un **tipo di raffinamento** raccoglie i valori di $A$ che la soddisfano.
La distinzione permette di passare dalla domanda «questo intero è un indice
valido?» al dato «possiedo un indice valido».

Un **tipo dipendente** si interpreta come una famiglia di tipi indicizzata
da un dato. Fissata una lunghezza naturale $n$, distinguiamo

$$
\begin{aligned}
\mathrm{Indice}(n) &= \{i \in \mathbb{Z} \mid 0 \leq i < n\},\\
\mathrm{Taglio}(n) &= \{p \in \mathbb{Z} \mid 0 \leq p \leq n\}.
\end{aligned}
$$

Un indice sceglie un elemento. Un taglio sceglie un confine. Per una sequenza
di tre byte ci sono tre indici e quattro tagli. Per la sequenza vuota
$\mathrm{Indice}(0)=∅$ e $\mathrm{Taglio}(0)=\{0\}$.
La proposizione «ogni indice valido di una sequenza vuota è pari» è vera
per vacuità. Un contratto eseguibile di TALE deve invece ammettere almeno
un ingresso.

La [firma di restanti](../esempi/restanti.tale) usa già un intervallo che
dipende dal parametro precedente. Le espressioni $\mathrm{Indice}(n)$ e
$\mathrm{Taglio}(n)$ sono nomi matematici proposti per la specifica.

### Quali costruzioni entrano nella teoria?

| Nome matematico | Notazione | Interpretazione |
| --- | --- | --- |
| Tipo unitario | $1$ | Un solo valore, utile quando conta soltanto la conclusione di un’operazione. |
| Tipo vuoto | $0$ | Nessun valore. Una funzione totale che vi restituisse un valore da un dominio abitato darebbe una contraddizione. |
| Prodotto cartesiano | $A × B$ | Una coppia con una componente per ogni fattore. |
| Somma disgiunta | $A + B$ | Un valore accompagnato dall’indicazione dell’alternativa scelta. Anche in $A+A$ le due iniezioni sono distinte. |
| Tipo delle funzioni | $A → B$ | Funzioni pure e totali che rispettano l’equivalenza. Due funzioni sono estensionalmente uguali se danno risultati equivalenti su ogni ingresso. |
| Tipo di raffinamento | $\{x : A \mid P(x)\}$ | Il sottodominio in cui vale il predicato $P$, stabile per equivalenza. |
| Somma dipendente | $\sum_{x:A} B(x)$ | Una coppia in cui il tipo del secondo valore dipende dal primo. |
| Prodotto dipendente | $\prod_{x:A} B(x)$ | Una funzione che per ogni $x$ produce un valore del tipo corrispondente $B(x)$. |

Il tipo delle sequenze finite di elementi di $A$ è una somma dipendente
$\sum_{n:\mathbb{N}}(\mathrm{Indice}(n) → A)$. Per ogni lunghezza, il dato
è una funzione definita esattamente sulle posizioni valide. Questa definizione
lascia aperta la scelta della rappresentazione in memoria.

Per un contesto variabile scriviamo $[\![A]\!]_ρ$ per il tipo
ottenuto assegnando valori $ρ$ alle variabili di $Γ$. La sostituzione di un
termine a una variabile deve corrispondere alla sostituzione del suo valore
nell’ambiente. Se $x \approx_A y$, la famiglia $B$ deve specificare un
**trasporto** $τ_{xy}:B(x)→B(y)$ che rispetti l’equivalenza. Il trasporto
lungo l’identità è l’identità e quello lungo due passi è la loro composizione,
a meno di equivalenza e indipendentemente da come si è provato $x\approx_A y$.

Nella somma dipendente $(x,b)$ e $(y,c)$ sono equivalenti quando
$x\approx_A y$ e $τ_{xy}(b)\approx_{B(y)} c$. Nel prodotto dipendente una
sezione $f$ soddisfa $τ_{xy}(f(x))\approx_{B(y)} f(y)$ per ogni $x\approx_A y$.
Due sezioni sono equivalenti se lo sono punto per punto. Per le lunghezze naturali con
l’uguaglianza ordinaria basta il trasporto identico.

## Che cosa si può dedurre dagli assiomi?

Una **teoria assiomatica** ha una firma di simboli $Σ$, assiomi $Ax$ e
regole di inferenza $R$. Scriviamo $T=(Σ,Ax,R)$. Una definizione introduce un nome per una
costruzione. Un assioma introduce una premessa ammessa senza derivazione.
Un teorema esige una derivazione. Un lemma è un teorema usato in una prova.

La scrittura $Γ ⊢_T P$ indica che $P$ è derivabile nella teoria $T$.
La scrittura $Γ ⊨_T P$ indica che $P$ vale in ogni modello di $T$ che
soddisfa $Γ$. Il passaggio dalla prima affermazione alla seconda richiede
un metateorema di **correttezza del sistema deduttivo**. Per escludere una
teoria contraddittoria possiamo esibire un modello dei suoi assiomi.

### Una legge della libreria

Dalla definizione di sequenza ricaviamo una legge della libreria. Definiamo
la trasformazione di $(n,s)$ mediante $f$ come $(n,f∘s)$. Applicando
prima $f:A→B$ e poi $g:B→C$ otteniamo $(n,g∘(f∘s))$. Per associatività
della composizione questo valore è uguale a $(n,(g∘f)∘s)$. La prova vale
anche per la sequenza vuota. La trasformazione mediante l’identità restituisce
la sequenza iniziale. Queste due leggi fanno della costruzione delle sequenze
un **funtore** sulla categoria dei tipi e delle funzioni pure totali del modello.
Per fondere i due attraversamenti nel codice restano da controllare gli effetti
osservabili e le risorse del programma.

## Dalla funzione pura alla vista

Un byte è un elemento di $\{0,\ldots,255\}$. Due viste possono mostrare gli
stessi byte e avere diritti diversi. Per interpretare una vista usiamo un
**tipo indicizzato dallo stato**. Nello stato $σ$ distinguiamo l’identità
delle allocazioni vive, i valori inizializzati e i permessi attivi.

Descriviamo una vista con origine $B$, base $a$, lunghezza $n$, modo
di accesso $m$ e identità del prestito $r$. Il suo indice $i$ individua
la posizione logica $(B,a+i)$. Per usare la vista occorre che il blocco sia
vivo, che l’intervallo resti entro la sua capienza e che il prestito autorizzi
l’operazione in quel punto del percorso. Leggere richiede anche il byte
inizializzato. L’uguaglianza dei byte osservati è più debole dell’identità
di origine e di permesso.

Per una funzione con effetti il contratto mette in relazione stato iniziale,
risultato e stato finale. Il giudizio $\{P\}\ c\ \{v.Q(v)\}$ richiede che
da ogni stato ammesso da $P$ ogni passo sia sicuro e ogni ritorno con valore
$v$ soddisfi $Q(v)$ nello stato finale. La correttezza totale aggiunge
la terminazione. La [logica di separazione](prove.md#dalle-espressioni-alle-risorse)
permette di precisare anche che cosa resta intatto.

### Il teorema di bipartizione

Siano $n$ la lunghezza di una vista e $p$ il punto di taglio, con
$0 ≤ p ≤ n$. Le posizioni sono intere. Indichiamo con $[a,b)$ le posizioni
$i$ tali che $a ≤ i < b$. La **funzione indicatrice** di un insieme $S$,
scritta $\mathbf{1}_S$, vale uno sui suoi elementi e zero altrove.

Per ogni $i ∈ ℤ$ vale

$$
\mathbf{1}_{[0,n)}(i)
= \mathbf{1}_{[0,p)}(i) + \mathbf{1}_{[p,n)}(i).
$$

**Dimostrazione.** Fuori da $[0,n)$ entrambi gli addendi sono nulli.
Dentro, per la tricotomia dell’ordine, vale esattamente una delle condizioni
$i<p$ e $i≥p$. Nel primo caso gli addendi valgono 1 e 0, nel secondo 0 e 1.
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
l’insieme finito delle posizioni che autorizza. Definiamo $P ⊕ Q$ come
l’unione quando $P ∩ Q = ∅$. Negli altri casi l’operazione è indefinita.
È un **monoide commutativo parziale** con unità $∅$. Le due associazioni
di tre insiemi sono definite esattamente quando gli insiemi sono a due a due
disgiunti e danno allora la stessa unione.

Se il chiamante dispone del permesso esclusivo sull’intera porzione,
il teorema giustifica la scomposizione $P=P_1 ⊕ P_2$. Il padre sospende
gli accessi incompatibili mentre i due prestiti sono attivi. Per ricomporli
occorre recuperare anche i permessi delle viste derivate. L’inizializzazione
di ogni byte resta quella prodotta dalle scritture. L’unione dei permessi
non inizializza alcun byte.

Il modello distingue il permesso sui byte dal titolo sul blocco e dai
prestiti ancora vivi. Una vista vuota consente zero accessi. Un suo uso
futuro può comunque impedire il trasferimento del proprietario, come nel
[controllore dei prestiti](../tale/prestiti.py). La lettura condivisa
richiede una regola separata perché più lettori possono osservare la stessa
cella.

L’operazione di divisione dovrà produrre due viste modificabili per ogni
taglio, conservando origine, permessi, inizializzazione e durata.
La prova simbolica dovrà valere anche oltre il limite di 64 percorsi del
[modello corrente](memoria.md). Il compilatore dovrà rifiutare un
estremo che duplica un byte, un’origine sostituita e una scrittura
incompatibile anche attraverso una vista derivata.

## Assiomi elettronici

L’equazione C3 definisce la somma astratta. Per dedurne il risultato di una
somma su un dispositivo fisico serve un collegamento con l’architettura.
Esaminiamo le premesse che giustificano il passaggio da un segnale a un bit.
Il profilo matematico e quello dell’interprete astratto restano validi
anche escludendo interamente questa sezione.

Un **assioma elettronico** è una proposizione ammessa per un modello
fisico dichiarato. Per chi progetta il circuito è un requisito da giustificare
con caratterizzazione, misure o una teoria più fine. Per chi usa il modello è
un’ipotesi esplicita di un teorema condizionale.

Fissiamo un profilo $Π$ che indichi il dispositivo, il campo di tensione
di alimentazione, la temperatura, il carico, i tempi di osservazione e i
guasti ammessi. Distinguiamo gli istanti dalle durate e misuriamo
le tensioni in volt rispetto a un riferimento comune. Una somma fra un
istante e una durata è un istante. La differenza fra due istanti è una
durata con segno.

Un segnale ha tipo $v : \mathrm{Istante} → \mathrm{Tensione}$. Il tipo **Bit**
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

### Teorema del margine di rumore

Consideriamo una linea a un istante stabile. Usiamo volt e soglie illustrative.
Il trasmettitore garantisce al più 0,2 V per lo zero e almeno 0,8 V per l’uno.
Il ricevitore riconosce zero fino a 0,3 V incluso e uno da 0,7 V incluso.
Assumiamo valida questa decodifica in tutto l’intervallo di tensioni ricevute
considerato. Il canale somma alla tensione $v$ una perturbazione $η$.

I **margini di rumore** sono $M_L=V_{IL,max}-V_{OL,max}$ per il livello basso
e $M_H=V_{OH,min}-V_{IH,min}$ per quello alto. Le lettere $I$ e $O$ indicano
ingresso del ricevitore e uscita del trasmettitore. In questo modello, se
$|η| ≤ \min(M_L,M_H)=0{,}1$ V, il livello logico si conserva.

**Dimostrazione.** Per lo zero, $v+η ≤ 0{,}2+0{,}1=0{,}3$. Per l’uno,
$v+η ≥ 0{,}8-0{,}1=0{,}7$. Il margine è ottimale per queste sole ipotesi.
Aumentandolo di un qualunque $ε>0$, basta prendere $v=0{,}2$ e
$η=0{,}1+ε$ per uscire dalla zona garantita dello zero. Un livello nella zona
indeterminata può ancora essere letto correttamente. Le soglie illustrano un
modello didattico e richiederebbero una caratterizzazione specifica per essere
applicate a un dispositivo Apple.

## Dal segnale al risultato osservabile

Per collegare due livelli chiediamo un **teorema di raffinamento**.
Scriviamo $Tr(X)$ per le tracce massimali ammesse dal modello $X$, comprensive
dell’esito, e $α$ per la funzione che traduce una traccia concreta negli
eventi visibili al livello superiore. L’obbligo è $α(Tr(X)) ⊆ Tr(Y)$.
La proiezione deve conservare anche la divergenza silenziosa e gli errori.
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

### Che cosa assumiamo su Apple Silicon?

Per un’immagine $B$ e un dominio di ingressi $U$ la premessa architetturale
del profilo nativo è

$$
\forall y\in U,\quad
α_{arch}(Tr_{\mathrm{Mac}}(B,y))\subseteq Tr_{\mathrm{ARM64+macOS}}(B,y).
$$

La proiezione conserva gli effetti architetturali confermati e gli eventi
del processo. La prova del compilatore può partire da questa interfaccia.
Per scaricare la premessa sul dispositivo fisico servirebbe un modello
dell’implementazione e una prova che esso realizza l’interfaccia. Un’istruzione
può richiedere più stadi interni e condividere il circuito con altre istruzioni.
Gli schemi E1–E3 riguardano il collegamento astratto appena descritto.

Sul Mac attuale il [riscontro del codice](catena.md#dove-si-estende-la-fiducia)
controlla proprietà dei byte emessi. La conformità del processore alle
istruzioni modellate rimane un’ipotesi architetturale. I tre schemi elettronici
da soli lasciano aperta la correttezza dell’intero processore. Il tempo al
[95º percentile](prestazioni.md) è una statistica su esecuzioni osservate.
Un limite temporale universale richiederebbe altre ipotesi e un’altra prova.

## Che cosa dovrà controllare il nucleo?

Il primo passo è fissare, per ogni enunciato, il contesto minimo dichiarato.

| Enunciato | Dipendenze ammesse nel primo profilo |
| --- | --- |
| Il taglio divide esattamente tutti gli indici. | Ordine degli interi, definizione di intervallo e funzione indicatrice. |
| Le due porzioni hanno permessi di scrittura separati. | Bipartizione, identità dell’allocazione, iniettività della posizione e regola di composizione dei permessi esclusivi. |
| Il registro restituisce il bit del confronto al tempo stabilito. | E1–E3 e le condizioni del collegamento e dei tempi dichiarate sopra. |
| L’interprete a continuazioni conserva l’esito delle espressioni scalari. | C1–C4, tipi delle continuazioni e induzione sulla derivazione di tipo. |
| Il codice a pila conserva l’esito delle espressioni scalari. | C1–C4, rappresentazione dei valori e lemma del seguito per G1–G4. |
| Il processo compilato conserva l’esito di TALE. | Correttezza della traduzione, profilo architetturale, caricamento, risorse e protocollo di ingresso e uscita. |

Ogni teorema esportato dovrà riportare l’enunciato, le definizioni,
la derivazione e tutte le ipotesi da cui dipende, comprese quelle dei lemmi.
La bipartizione aritmetica deve restare dimostrabile anche togliendo tutti
gli assiomi elettronici. Un lemma sul campionamento deve dichiarare E2 o
derivarlo da ipotesi più fini. Aggiungere una dipendenza elettronica nascosta
a una prova aritmetica deve bastare a respingerne l’importazione.

Il [nucleo attuale](prove.md#come-accettare-una-dimostrazione) dovrà essere
esteso per ricontrollare questi giudizi. Per la divisione di una vista
chiediamo una sola prova simbolica dei permessi per tutti i 4097 tagli di
un blocco da 4096 byte, compresi i due casi con una parte vuota.
