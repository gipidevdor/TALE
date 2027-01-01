<!-- SPDX-License-Identifier: Apache-2.0 -->

# Sistema assiomatico di TALE

Quanto vale `se vero { 7 } altrimenti { 9223372036854775807 + 1 }`?
Puoi decidere fra 7 e un errore prima di scegliere un interprete o una
macchina. Chiediti quando viene valutato il secondo ramo. La risposta
sta nell’equazione C4. Se interprete e codice compilato valutassero
entrambi i rami, potrebbero concordare fra loro e sbagliare la risposta.

La [specifica della lingua](specifica.md) descrive i programmi ammessi.
Qui costruiamo un **modello matematico proposto** per motivare alcune delle
sue regole. C1–C4 determinano il significato delle espressioni del primo
frammento. La [semantica operazionale](semantica.md) prova la concordanza
fra tre modi di calcolarlo. Per la memoria, i circuiti e l’esecuzione su
Apple Silicon elenchiamo le premesse aggiuntive e le conclusioni che
consentono di trarre.

Leggi le sezioni fino a «Come si esegue un calcolo?» per seguire la prova
sulle espressioni. Per studiare i prestiti parti dal modello dei tipi e
segui il passaggio dagli indici ai permessi. Per il dispositivo parti
dagli assiomi elettronici e cerca dove entra ciascuna ipotesi.

## Leggere i simboli

| Simbolo | Domanda |
| --- | --- |
| $\Gamma \vdash e:A$ | Con queste dichiarazioni, che tipo ha il calcolo? |
| $\rho \models \Gamma$ | Ogni nome ha ricevuto un dato del tipo dichiarato? |
| $D_\rho(e)$ | Quale valore o errore denota l’espressione su quei dati? |
| $D_\rho(e)=\mathrm{val}(v)$ | Il calcolo riesce proprio con il valore $v$? |
| $H \models_T G$ | La garanzia vale in tutti i modelli delle ipotesi nella teoria scelta? |

Usa la prima riga prima di assegnare i dati, la seconda quando hai scelto
un ingresso, la terza e la quarta per calcolarne l’esito. L’ultima serve
per ragionare su tutti i casi insieme. La distinzione fra regola, giudizio
e derivazione è sviluppata nei [fondamenti](fondamenti.md).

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
di $G$ debba soddisfare proprio $A$, occorre provare anche $T,H \models (G \Rightarrow A)$.
Un’implementazione può per esempio ottenere la stessa affidabilità correggendo
un errore oppure impedendolo alla fonte.

| Livello | Che cosa si fissa | Che cosa si deve dimostrare |
| --- | --- | --- |
| Fondamenti | Giudizi di tipo, logica, uguaglianza, naturali e induzione nella [teoria di base proposta](fondamenti.md) | Correttezza delle regole rispetto al modello scelto. |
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
Il dominio di `Intero` è $\mathbb{I}=[-2^{63},2^{63}-1]\cap\mathbb{Z}$. Il dominio dei valori
logici è $\mathbb{B}=\{\mathrm{vero},\mathrm{falso}\}$. Un ambiente $\rho$ assegna a
ogni variabile del contesto un valore del tipo dichiarato. Il giudizio
$\Gamma \vdash e : A$ restringe l’analisi alle espressioni ben tipate. Usiamo la
[definizione di tipo](fondamenti.md) per distinguere un intero da un
valore logico. La firma di questo frammento comprende letterali interi e
logici, variabili, somma di interi e scelta fra rami dello stesso tipo.

### Assiomi equazionali del calcolo scalare

Sia $D_\rho(e)$ l’esito di un’espressione ben tipata $e$. Per il tipo $A$
l’esito appartiene alla somma disgiunta dei valori di $A$ e degli errori
aritmetici. Scriviamo $\mathrm{val}(v)$ e $\mathrm{errore}(k)$ per le due
iniezioni. Definiamo il concatenamento $r \triangleright f$ per casi. Su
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

Qui $S(a,b)$ restituisce il valore della somma matematica se appartiene
a $\mathbb{I}$ e l’errore di superamento altrimenti. La funzione $\mathrm{ramo}$
seleziona l’espressione $u$ per vero e $v$ per falso **prima** di valutarla.
C3 concatena gli esiti da sinistra a destra. Le regole di passo rendono
esplicito questo ordine anche quando il risultato da solo non lo distingue.
C4 lascia senza effetti il ramo escluso. Queste equazioni sono assiomi quando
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
La sicurezza dipende da due dati distinti, la guardia che apre il cammino
e il valore su cui si esegue l’addizione.

Per dare un significato preciso a «prima» distingui l’ordine dei passi
dal solo esito. C3 costruisce prima l’esito di $u$ e vincola la seconda
operazione al suo successo. Per osservare l’ordine quando entrambi gli
operandi falliscono nello stesso modo serviranno le [riduzioni del
sorgente](semantica.md#ordine-di-valutazione-e-propagazione).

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

| Equazione tolta | Interpretazione alternativa | Espressione che distingue i modelli |
| --- | --- | --- |
| C1 | Il letterale intero 1 denota 0. | Il letterale 1 dà 0. |
| C2 | Ogni variabile intera denota 0. | Con $\rho(x)=1$, $x$ dà 0. |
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
Propagare il superamento del ramo escluso produce un errore osservabile.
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
[passaggio al codice ARM64](semantica.md#confine-con-il-compilatore-disponibile)
richiede ulteriori lemmi di rappresentazione e di simulazione.

**Caso decisivo.** Consideriamo una scelta fra il valore 7 e una somma che
supera il limite di un intero. Se la guardia è vera, C4 dà 7. Un interprete
che valutasse entrambi i rami potrebbe fallire. Un compilatore che emettesse
un ciclo infinito violerebbe la terminazione, anche se la frase «quando
entrambi terminano i risultati coincidono» restasse vera. Un’istruzione
macchina può anticipare un calcolo soltanto se la sua esecuzione preserva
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

- Il **supporto** $|A|$ è l’insieme dei valori ammessi.
- La **relazione di equivalenza** $\approx_A$ stabilisce quando due valori
  sono uguali per quel tipo. Deve essere riflessiva, simmetrica e transitiva.
- Ogni operazione pura sul tipo deve **rispettare l’equivalenza**.
  Se $x \approx_A y$, una funzione pura e totale $f : A \to B$ deve
  soddisfare $f(x) \approx_B f(y)$.

Una coppia di questo genere si chiama *insieme munito di equivalenza*
(*setoid*). Possiamo pensare a due frazioni rappresentate da coppie di interi
con denominatore positivo. Le coppie $(1,2)$ e $(2,4)$ sono distinte.
Come numeri razionali sono equivalenti perché $1\cdot4=2\cdot2$. Leggere il numeratore
grezzo darebbe 1 e 2. Per renderlo un’operazione sui razionali dovremmo prima
scegliere una forma canonica, per esempio la frazione ridotta ai minimi termini.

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

In particolare, il supporto di `Intero` è il segmento degli interi da
$-2^{63}$ a $2^{63}-1$. Una funzione matematica totale è definita su ogni
elemento del dominio. Un programma che la realizza deve anche terminare.
Per $x=2^{63}-1$ l’identità $(x+1)-1=x$ vale in $\mathbb{Z}$. In TALE il primo
passaggio esce dal dominio di `Intero`. Il contratto deve giustificare
gli intermedi oltre al risultato.

### Come può un tipo dipendere da un valore?

Il capitolo sui [tipi dipendenti](dipendenti.md) segue una firma completa.
Qui interessa la differenza fra due modi di contare le posizioni della
stessa sequenza.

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
$\mathrm{Indice}(0)=\varnothing$ e $\mathrm{Taglio}(0)=\{0\}$.
La proposizione «ogni indice valido di una sequenza vuota è pari» è vera
per vacuità. Un contratto eseguibile di TALE deve invece ammettere almeno
un ingresso.

La [firma di restanti](dipendenti.md) usa già un intervallo che
dipende dal parametro precedente. Le espressioni $\mathrm{Indice}(n)$ e
$\mathrm{Taglio}(n)$ sono nomi matematici proposti per la specifica.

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

Il tipo delle sequenze finite di elementi di $A$ è una somma dipendente
$\sum_{n:\mathbb{N}}(\mathrm{Indice}(n) \to A)$. Per ogni lunghezza, il dato
è una funzione definita esattamente sulle posizioni valide. Questa definizione
lascia aperta la scelta della rappresentazione in memoria.

Per un contesto variabile scriviamo $[\![A]\!]_\rho$ per il tipo
ottenuto assegnando valori $\rho$ alle variabili di $\Gamma$. La sostituzione di un
termine a una variabile deve corrispondere alla sostituzione del suo valore
nell’ambiente. Se $x \approx_A y$, la famiglia $B$ deve specificare un
**trasporto** $\tau_{xy}:B(x)\to B(y)$ che rispetti l’equivalenza. Il trasporto
lungo l’identità è l’identità e quello lungo due passi è la loro composizione,
a meno di equivalenza e indipendentemente da come si è provato $x\approx_A y$.

Nella somma dipendente $(x,b)$ e $(y,c)$ sono equivalenti quando
$x\approx_A y$ e $\tau_{xy}(b)\approx_{B(y)} c$. Nel prodotto dipendente una
sezione $f$ soddisfa $\tau_{xy}(f(x))\approx_{B(y)} f(y)$ per ogni $x\approx_A y$.
Due sezioni sono equivalenti se lo sono punto per punto. Per le lunghezze naturali con
l’uguaglianza ordinaria basta il trasporto identico.

## Che cosa si può dedurre dagli assiomi?

Una **teoria assiomatica** ha una firma di simboli $\Sigma$, assiomi $Ax$ e
regole di inferenza $R$. Scriviamo $T=(\Sigma,Ax,R)$. Una definizione introduce un nome per una
costruzione. Un assioma introduce una premessa ammessa senza derivazione.
Un teorema esige una derivazione. Un lemma è un teorema usato in una prova.

La scrittura $\Gamma \vdash_T P$ indica che $P$ è derivabile nella teoria $T$.
La scrittura $\Gamma \models_T P$ indica che $P$ vale in ogni modello di $T$ che
soddisfa $\Gamma$. Il passaggio dalla prima affermazione alla seconda richiede
un metateorema di **correttezza del sistema deduttivo**. Per escludere una
teoria contraddittoria possiamo esibire un modello dei suoi assiomi.

### Una legge della libreria

Dalla definizione di sequenza ricaviamo una legge della libreria. Definiamo
la trasformazione di $(n,s)$ mediante $f$ come $(n,f\circ s)$. Applicando
prima $f:A\to B$ e poi $g:B\to C$ otteniamo $(n,g\circ(f\circ s))$. Per associatività
della composizione questo valore è uguale a $(n,(g\circ f)\circ s)$. La prova vale
anche per la sequenza vuota. La trasformazione mediante l’identità restituisce
la sequenza iniziale. Queste due leggi fanno della costruzione delle sequenze
un **funtore** sulla categoria dei tipi e delle funzioni pure totali del modello.
Per fondere i due attraversamenti nel codice restano da controllare gli effetti
osservabili e le risorse del programma.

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
l’operazione in quel punto del percorso. Leggere richiede anche il byte
inizializzato. L’uguaglianza dei byte osservati è più debole dell’identità
di origine e di permesso.

Per una funzione con effetti il contratto mette in relazione stato iniziale,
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
da 1 a 0 e mantieni tutte le altre righe. Le due viste coprono allora il
primo byte proprio mentre la scrittura ha bisogno di leggerlo attraverso
`primo`. Il [controllo dei prestiti](viste.md) rifiuta la sovrapposizione.
Il teorema seguente generalizza il motivo per cui il taglio iniziale
consente i due accessi.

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

Il primo passo è fissare, per ogni enunciato, il contesto minimo dichiarato.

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

Il [nucleo attuale](verifica.md#ricontrollare-una-derivazione-con-il-nucleo) dovrà essere
esteso per ricontrollare questi giudizi. Per la divisione di una vista
chiediamo una sola prova simbolica dei permessi per tutti i 4097 tagli di
un blocco da 4096 byte, compresi i due casi con una parte vuota.
