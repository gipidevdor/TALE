<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chiamate con viste e stato

Un byte contiene 2. Una funzione lo legge, scrive 3 nella stessa posizione
e restituisce il numero che ha letto. Dopo la chiamata, quale valore puoi
usare? Se hai conservato il risultato della chiamata, hai in mano una copia
di 2. Se leggi la cella attraverso una vista ancora valida, ottieni 3.
Per descrivere entrambi gli esiti dobbiamo sapere sia quale numero è stato
restituito sia quali scritture sono avvenute prima del ritorno. Estendiamo
quindi il [teorema scalare](chiamate-pure.md) con uno stato della memoria e
una traccia degli accessi.

Il frammento con stato di TALE 0.1.0 comprende blocchi locali, prestiti, scelte e
[chiamate private con viste](viste.md#restituire-una-porzione) senza cicli.
Assumiamo che il programma esegua un passo alla volta e disponga di spazio
astratto sufficiente. Nella dimostrazione calcoliamo gli estremi in
$\mathbb Z$. Nel corpo valgono gli obblighi della base scelta per ciascuna
operazione.

Applica la [definizione di purezza](algebra.md#definizione-di-purezza)
al caso iniziale. Ripeti la chiamata a parità di vista e di permessi, cambiando
soltanto il contenuto iniziale della cella da 2 a 5. Il valore restituito
passa da 2 a 5. La lettura fa dipendere il risultato dallo stato del chiamante.
La scrittura produce un secondo effetto che il chiamante può osservare.

## Stato, celle e diritti

Per leggere la formula che segue, immagina di assegnare un numero progressivo
a ogni blocco di memoria al momento della sua creazione. Chiamiamo $o$ questo
identificatore. Se il programma libera un blocco e la macchina ne riutilizza
l’indirizzo per un nuovo blocco, il secondo riceve un identificatore diverso.
L’identificatore nella vecchia vista appartiene al primo blocco. Cercandolo
nell’elenco dei blocchi vivi possiamo riconoscere il prestito scaduto anche
quando l’indirizzo è stato riutilizzato.

Qui scriviamo $s$ per lo stato $\sigma$ del [giudizio di esecuzione](fondamenti.md).
Nello stato $s=(L,m,\Pi)$, la tabella $L$ assegna una lunghezza a ciascun blocco
ancora in vita, $m$ descrive i contenuti e $\Pi$ raccoglie i permessi.
Indichiamo con $D(s)$ l’insieme delle celle appartenenti ai blocchi vivi.

$$
D(s)=\{(o,i)\mid o\in\operatorname{dom}(L),\ 0\le i<L(o)\},
\qquad
m:D(s)\to\{0,\ldots,255\}\cup\{\bot\}.
$$

Il simbolo $\bot$ indica una cella di cui conosciamo la posizione, ma nella
quale nessuno ha ancora scritto un valore. Se un blocco ha lunghezza 3,
l’indice 2 individua una cella che appartiene a $D(s)$. Per autorizzare la
lettura occorre anche sapere che il contenuto è diverso da $\bot$ e che il
prestito consente di leggerlo. Una vista
$V=(h,o,b,e,p)$ distingue l’identità del prestito $h$, il blocco $o$,
l’intervallo $[b,e)$ e il permesso $p$. Ordiniamo i permessi per inclusione
delle operazioni autorizzate, con lettura sotto modifica. Indichiamo con
$C(V)$ le celle $(o,i)$ per $b\le i<e$.

In $\Pi$ ogni origine ha un proprietario e i prestiti formano un albero
radicato nel proprietario. Ogni figlio ricorda il padre da cui deriva,
anche quando due padri di lettura coprono gli stessi byte. Un prestito
resta vivo fino all’ultimo uso sul percorso seguito, inclusi gli usi dei
discendenti. La scadenza procede dalle foglie verso la radice. Il
[calcolo della durata](permessi.md#come-si-deduce-la-durata-oltre-una-chiamata)
deve giustificare ogni scadenza con l’assenza di usi successivi.

Scriviamo $I(s)$ quando valgono queste proprietà.

1. Ogni nodo vivo ha un’origine viva e $0\le b\le e\le L(o)$.
   La radice copre l’intero blocco con diritto di modifica.
2. Ogni arco conserva l’origine, restringe l’intervallo e conserva o
   riduce il permesso.
3. Due nodi vivi dello stesso albero, nessuno dei quali discende dall’altro,
   possono coprire lo stesso byte soltanto se sono entrambi di lettura.

Su ciascuna cella un discendente modificabile sospende ogni accesso
dell’antenato. Un discendente di lettura sospende la scrittura. Chi usa
un nome deve avere ancora il diritto effettivo corrispondente. Ne segue
l’esclusività della scrittura. Infatti un altro nodo sulla stessa cella
sarebbe un antenato sospeso, un discendente che sospende la scrittura,
oppure un nodo indipendente escluso dalla terza proprietà.

### Dal tipo di vista al diritto di accesso

**Definizione.** Il giudizio $s\vdash V:\mathrm{Vista}(p)$ richiede
$I(s)$ e la presenza in $\Pi$ del nodo $h$ con esattamente i dati
$(o,b,e,p)$ di $V$. Ogni nuovo prestito riceve un’identità distinta.
Le identità di origine e prestito si scelgono fra quelle mai usate nella
traccia, anche quando si concatenano due tracce. Il contatore progressivo
serve alla dimostrazione e può restare fuori dal programma eseguito.

Per una cella $\ell\in C(V)$ definiamo $A_s(V,\ell)$ come l’insieme
delle operazioni del permesso $p$ compatibili con tutti i discendenti
vivi che coprono $\ell$. Una vista può essere valida e avere temporaneamente
sospeso il diritto di scrittura. Al momento di ogni accesso controlliamo
le premesse della tabella.

| Operazione | Premesse aggiuntive, con $\ell=(o,b+i)$ | Esito |
| --- | --- | --- |
| Leggere | $0\le i<e-b$, lettura in $A_s(V,\ell)$ e $m(\ell)\ne\bot$ | Copia intera di $m(\ell)$ |
| Scrivere $z$ | $0\le i<e-b$, modifica in $A_s(V,\ell)$ e $z\in\{0,\ldots,255\}$ | Stato con $m[\ell\mapsto z]$ |

Prendi una vista modificabile su $[2,6)$ e una figlia di lettura sul suo
intervallo relativo $[1,3)$. La madre può ancora scrivere agli indici 0 e 3.
All’indice 1 deve attendere la scadenza della figlia, anche per riscrivere il
byte già presente. All’indice 4 fallisce il controllo del limite anche dopo
la scadenza. La [prova sui prestiti](../../prove/test_prestiti.py) distingue
inoltre la scadenza di una vista dal trasferimento della proprietà del blocco.

### Quali usi mantengono vivo un permesso?

**Proposta R1.** Il [contesto delle risorse](fondamenti.md) $\Delta$
registra il proprietario di ogni blocco, i prestiti con il loro padre e
le posizioni sicuramente inizializzate. Uno stato realizza il contesto
quando ogni diritto richiesto corrisponde a un nodo vivo con il permesso
effettivo richiesto e ogni inizializzazione dichiarata ha un byte in memoria.
Un prestito sospeso resta nell’albero con le sole operazioni ancora disponibili.
Sul percorso finito $\pi$ numeriamo gli eventi a partire da 1. Sia $u_\pi(h)$
il massimo fra il punto di apertura e tutti i punti in cui si usa $h$ o
un discendente, compresi gli usi nelle garanzie e nell’eventuale risultato.
Un parametro resta aperto per le osservazioni richieste dal contratto.
Dopo $u_\pi(h)$ chiudi i nodi in scadenza a partire dalle foglie. Al
[ritorno di una vista](permessi.md#contratto-di-una-vista-restituita)
collega il nuovo prestito all’argomento che lo ha generato. Ogni suo uso nel
chiamante prolunga anche la durata di quel prestito di origine.

Nel ramo con trasferimento in [questa prova](../../prove/test_prestiti.py)
la vista `v` scade prima di `sposta dati`. Nell’altro ramo serve fino a `v[0]`.
Se aggiungi la lettura anche nel primo ramo dopo `sposta dati`, il prestito
resta vivo al momento del trasferimento e lo impedisce. Se più percorsi
raggiungono uno stesso punto, per usare un diritto senza ulteriori condizioni
devi ritrovarlo su tutti. Un controllo conservativo può tenere un prestito
aperto più a lungo. Una chiusura anticipata richiede invece la prova che
nessun seguito raggiungibile userà il prestito o una vista derivata.

## Conservazione in un passo

Una traccia $\tau$ è una sequenza finita di operazioni elementari con i
loro stati di partenza e arrivo. Concatenare due tracce richiede che il
primo stato di arrivo coincida con il secondo stato di partenza. Scriviamo
$S(\tau)$ quando ogni passo rispetta le regole seguenti e $W(\tau)$ per
l’insieme delle celle raggiunte da scritture, anche quando si riscrive il
valore precedente.

**Definizione degli eventi.** Per ogni passo annota l’operazione, l’origine,
il nome che la autorizza e, per un accesso, la posizione assoluta e il byte
letto o scritto. Un’apertura annota anche padre, intervallo e permesso.
Trasferimento, scadenza, creazione e rilascio hanno eventi propri. Scriviamo
$\rho,s\vdash e\Downarrow(r,s',\tau)$ per un’esecuzione finita, con valore
oppure errore in $r$. In caso di errore la traccia conserva gli eventi
precedenti al passo fallito.
Per un’esecuzione infinita si conservano tutti i prefissi finiti osservabili
e si registra la divergenza anche quando la proiezione degli eventi è finita.
La correttezza totale richiede un valore e un ritorno sicuro per ogni
esecuzione consentita.

Il chiamante osserva risultato, contenuti raggiungibili, diritti recuperati
e prestiti restituiti. La proiezione della traccia conserva gli eventi che
il contratto rende visibili. Nel modello locale sequenziale supponiamo
assenza di accessi esterni e disponibilità di memoria sufficiente. Supponi
che allocazioni e accessi privati siano invisibili al chiamante. Una funzione
scrive i dati locali, li legge, restituisce una copia determinata dagli
ingressi e rilascia tutti i suoi blocchi. Soddisfa la
[definizione di purezza](algebra.md#definizione-di-purezza) se termina in
sicurezza su ogni percorso ammesso, lascia intatti lo stato e i diritti
pubblici e non produce eventi osservabili. Per un dispositivo
occorre fissare le risposte ammesse, le condizioni di progresso e gli eventi
esterni da conservare. La prova qui sotto copre il modello locale.

**Lemma di conservazione.** Ogni passo ammesso a partire da $I(s)$ porta
a uno stato $s'$ con $I(s')$. Soltanto una scrittura può cambiare il
contenuto di una cella che rimane viva.

**Dimostrazione.** Consideriamo tutti i passi relativi alla memoria.

- Per leggere l’indice $i$ servono il diritto effettivo di lettura,
  $0\le i<e-b$ e $m(o,b+i)\ne\bot$. Dalle disuguaglianze segue
  $b\le b+i<e\le L(o)$. Si copia il byte lasciando lo stato invariato.
- Per scrivere, lo stesso limite e il permesso effettivo di modifica
  individuano una cella esclusiva. Il dato $z$ deve soddisfare
  $0\le z\le255$. La sostituzione $m[(o,b+i)\mapsto z]$ conserva il
  dominio, tutte le altre celle e l’albero dei permessi.
- Per derivare una vista si richiedono $0\le i\le j\le e-b$ e
  $p'\le p$. Da $b\le b+i\le b+j\le e$ segue il contenimento.
  Controlliamo la compatibilità con ogni nodo vivo indipendente dal
  nuovo figlio. I vincoli fra i nodi precedenti restano veri e la regola
  sugli antenati sospende gli accessi incompatibili. L’apertura simultanea
  applica lo stesso controllo anche a ogni coppia dei nuovi figli.
- Alla scadenza di una foglia si elimina il suo nodo. Gli archi residui
  conservano le proprietà 1–3. I diritti effettivi si ricalcolano sui
  discendenti rimasti. Per esempio, alla scadenza di un lettore su due
  la scrittura resta sospesa sul byte condiviso.
- Un blocco fresco nasce con un solo proprietario e celle a $\bot$.
  Il trasferimento a prestiti conclusi cambia il nome del proprietario
  e consuma il precedente. Al rilascio si richiede la proprietà e
  l’assenza di prestiti vivi. Rimuovere l’albero e le celle di questa
  origine lascia intatte tutte le altre origini.

I passi scalari conservano lo stato. Questo esaurisce i casi. $\square$

**Lemma di stabilità.** Se $\tau$ porta da $s$ a $s'$ con $S(\tau)$, per
ogni $\ell\in D(s)\cap D(s')$ vale

$$
\ell\notin W(\tau)\quad\Longrightarrow\quad m_{s'}(\ell)=m_s(\ell).
$$

**Dimostrazione.** La freschezza delle origini impedisce che una cella
rimossa ricompaia con la stessa identità. Dunque $\ell$ resta viva lungo
tutta la traccia. Per la traccia vuota vale l’identità. Aggiungendo un
passo che non scrive $\ell$, il lemma di conservazione lascia intatto
il suo contenuto. La tesi segue per induzione sulla lunghezza. $\square$

### Quali affermazioni restano vere?

**Definizione.** Sia $F$ un insieme fissato di celle e sia $H$ una proprietà
che dipende soltanto dalla restrizione di $m$ a $F$. Se in due stati le
celle di $F$ sono vive e hanno gli stessi contenuti, compreso $\bot$, la
proprietà $H$ ha lo stesso valore di verità.

**Regola di Hoare derivata.** Supponi di aver dimostrato la tripla totale
$\{P\}\ e\ \{v.Q(v)\}$ con le regole di questo capitolo. Per ogni traccia
da $s$ a $s'$ ammessa sotto $P\land H$ verifica le seguenti condizioni.

$$
F\subseteq D(s)\cap D(s')\qquad\land\qquad F\cap W(\tau)=\varnothing.
$$

Puoi concludere $\{P\land H\}\ e\ \{v.Q(v)\land H\}$. Infatti $P$
assicura il ritorno sicuro e la garanzia. Il lemma di stabilità, applicato
a ogni cella di $F$, dà l’uguaglianza delle restrizioni di $m$, dunque $H$
all’uscita. Il controllo del dominio ammesso richiede a parte un testimone
di $P\land H$.

Per vedere perché la regola richiede che $H$ dipenda soltanto dai contenuti,
restituisci una vista di lettura sul byte 2.
Si conserva la proprietà «il byte 2 contiene 30» se nessuno vi ha scritto.
La proprietà «il proprietario può scrivere il byte 2» dipende anche da
$\Pi$ e può diventare falsa pur con traccia di scritture vuota. Per usarla
dopo il ritorno occorre verificare la scadenza del prestito restituito.

## Dal requisito al ritorno

Per una funzione $g$ indichiamo con $U_g$ l’unione delle celle dei suoi
parametri modificabili all’ingresso. Il permesso fissa un limite superiore
alle scritture sulle celle del chiamante. Per stabilire quale promessa
aggiungere confrontiamo tre corpi con lo stesso parametro modificabile
e una cella $\ell$ inizializzata a 2.

| Corpo | $\ell\in W(\tau)$ | Contenuto all’uscita | Che cosa si può dedurre |
| --- | --- | --- | --- |
| Copia il byte e ritorna | Falso | 2 | Una lettura può rendere il valore dipendente dalla memoria. |
| Copia il byte e riscrive la copia | Vero | 2 | La traccia registra la scrittura anche a contenuto invariato. |
| Copia il byte e ne aumenta il valore di uno | Vero | 3 | Il cambiamento del byte prova che vi è stata almeno una scrittura. |

Se il dispositivo osserva anche scritture identiche, il secondo corpo
richiede una garanzia sulla traccia. Se invece vuoi certificare l’aumento,
devi confrontare i due stati e ammettere solo byte iniziali sotto 255.

Distinguiamo gli stati

$$
s_0\xrightarrow{\tau_a}s_a
\xrightarrow{\tau_e}s_e
\xrightarrow{\tau_b}s_b
\xrightarrow{\tau_u}s_r.
$$

Leggi le quattro frecce nell’ordine in cui il chiamante incontra gli eventi.
La prima descrive la valutazione degli argomenti. La seconda segna l’ingresso
nella funzione. La terza registra gli accessi compiuti dal corpo e la quarta
descrive il ritorno. Se un argomento contiene a sua volta una chiamata,
quella chiamata si conclude prima che inizi il prestito relativo ai parametri
della funzione esterna.

Nell’[ordine di valutazione degli argomenti](funzioni.md#chiamare-una-funzione)
occorre tenere traccia del blocco a cui si riferisce ciascuna vista.
Una vista temporanea già prodotta conserva
i vincoli del suo prestito. Quando tutti gli argomenti sono pronti, si aprono insieme i prestiti
corrispondenti ai parametri della funzione. Il controllo riguarda anche
i parametri che il corpo non utilizzerà. In $s_e$ si
legge il requisito $P_g(a,s_e)$. Dopo il corpo si legge la garanzia
$Q_g(a,s_e,v,s_b)$ mentre le viste necessarie sono ancora vive. Le due
formule sono osservazioni pure e devono avere letture definite. Il
riferimento allo stato iniziale nella relazione matematica permette di
descrivere il cambiamento di un byte. Tale riferimento appartiene al modello.
Una lettura nella garanzia eseguibile osserva lo stato dopo il corpo.

Definiamo la relazione di ritorno $T_g(a,s_e,v,s_r,\tau)$ per
$\tau=\tau_b\tau_u$. Deve esistere uno stato intermedio $s_b$ che
soddisfa la garanzia dichiarata. Inoltre richiediamo

$$
S(\tau)\land I(s_r)\land
W(\tau)\cap D(s_e)\subseteq U_g
\land D(s_r)=D(s_e).
$$

La traccia $\tau_b$ deve iniziare proprio in $s_e$ e terminare in $s_b$,
mentre $\tau_u$ collega $s_b$ a $s_r$. Il chiamato può usare soltanto i
diritti che ha ricevuto e quelli sulle proprie allocazioni. Deve lasciare
intatti proprietari e prestiti del chiamante ancora necessari. Questa clausola
è indispensabile. L’uguaglianza dei domini da sola permetterebbe di cambiare
il proprietario di un blocco senza alterarne lunghezza o contenuti.

La traccia di uscita $\tau_u$ rilascia gli spazi locali e chiude i prestiti
del chiamato. Per un risultato scalare restituisce i permessi al chiamante
secondo i prestiti che aveva ancora vivi. Per una vista richiede una
catena che risale a un parametro preciso. Si conserva il prestito della
porzione restituita collegandolo all’origine nel chiamante. Il contenimento
degli intervalli e l’ordine dei permessi sono transitivi, dunque il nuovo
arco rispetta entrambi. Ogni conflitto indipendente nel chiamante era già
escluso sul parametro più ampio. Il prestito superstite sospende i diritti
incompatibili fino al suo ultimo uso. Una vista su un blocco locale
fallisce la condizione sulla provenienza anche se attraversa più chiamate.

Per verificare il corpo si provano la garanzia all’uscita, la provenienza
e la possibilità di chiudere ogni prestito e spazio locale secondo queste
regole. La sicurezza dell’intera traccia e il limite delle scritture
seguiranno dai singoli passi.

## Regola di composizione

Scriviamo $\rho,s\models e:R$ per il giudizio locale nell’ambiente
$\rho$ e nello stato $s$. La condizione $R(v,s',\tau)$ riceve il risultato,
lo stato finale e la traccia. Le regole [scalari](chiamate-pure.md)
trasmettono anche lo stato e concatenano le tracce. Ogni operazione
elementare richiede le premesse del lemma di conservazione e la condizione
$R$ sul suo esito. Per una lista di argomenti, con $::$ che antepone un
elemento e $\epsilon$ traccia vuota, poniamo

$$
\begin{aligned}
\rho,s\models []:K &\iff K((),s,\epsilon),\\
\rho,s\models(e::L):K
&\iff \rho,s\models e:
\bigl((u,s_1,\tau_1)\mapsto
\rho,s_1\models L:K_u\bigr),\\
K_u(b,s_2,\tau_2)&=K(u::b,s_2,\tau_1\tau_2).
\end{aligned}
$$

Qui $K_u$ dipende anche dalla traccia $\tau_1$ appena ottenuta. Per la
chiamata a $g$ si applica questa regola con la condizione seguente su
ogni tupla tipata $a$, stato $s_a$ e traccia $\tau_a$ prodotti.
L’apertura deve essere ammessa e produrre $s_e,\tau_e$. Devono valere

$$
\begin{aligned}
&I(s_e)\land P_g(a,s_e),\\
&\forall v,s_r,\tau.\quad
T_g(a,s_e,v,s_r,\tau)\Longrightarrow
R(v,s_r,\tau_a\tau_e\tau).
\end{aligned}
$$

Il chiamante deve quindi saper proseguire per ogni ritorno consentito.
Per rendere esplicita la valutazione di una lista, considera due espressioni
consecutive $e_1,e_2$. La seconda riceve lo stato lasciato dalla prima.

$$
\frac{
\rho,s\vdash e_1\Downarrow(u,s_1,\tau_1)
\qquad
\rho,s_1\vdash e_2\Downarrow(v,s_2,\tau_2)
}{
\rho,s\vdash [e_1,e_2]\Downarrow((u,v),s_2,\tau_1\tau_2)
}
$$

Qui $u$ e $v$ sono valori. Se la prima operazione fallisce, si conserva
il suo stato di arresto e la sua sola traccia. Se fallisce la seconda,
la conclusione contiene il suo errore e lo stato raggiunto con la traccia
concatenata. In entrambi i casi il corpo a cui erano destinati gli argomenti
resta escluso. Ogni espressione successiva richiede ancora la validità dei
permessi necessari. Se il primo argomento produce una vista temporanea su
una cella, il compilatore deve rilevare una scrittura incompatibile durante
il secondo argomento anche se i prestiti dei parametri devono ancora aprirsi.

La dimostrazione seguente fornisce un ritorno effettivo.

## Teorema di correttezza totale con viste

**Enunciato.** Supponiamo che tutti i corpi del frammento soddisfino
il giudizio locale per ogni ingresso ammesso con invariante valido.
I corpi sono finiti e le chiamate scalari pure soddisfano le ipotesi del
[teorema scalare](chiamate-pure.md). Allora ogni invocazione ammessa di
$f$ termina con un risultato $v$, uno stato $s_r$ e una traccia $\tau$
che soddisfano $T_f(a,s_e,v,s_r,\tau)$. In particolare

$$
\forall\ell\in D(s_e)\setminus U_f,\qquad
m_{s_r}(\ell)=m_{s_e}(\ell).
$$

**Dimostrazione.** Ordiniamo le funzioni con viste per la lunghezza massima
di un cammino uscente. Il grafo finito aciclico assegna così un naturale
a ogni funzione. Ogni chiamato con viste ha rango strettamente inferiore.
Fissiamo $f$ e assumiamo l’enunciato per tutti i ranghi inferiori.

Per induzione strutturale sul corpo e sulle liste proviamo che ogni
espressione verificata termina, soddisfa la propria condizione finale,
conserva l’invariante e scrive fra le celle di $D(s_e)$ soltanto in $U_f$.
Nel corpo sono disponibili come origini solo i parametri ricevuti e gli
spazi locali. L’ambiente del chiamato contiene i suoi parametri, senza
accesso ai nomi privati del chiamante.

**Passi elementari.** Per le operazioni scalari valgono le condizioni
di rappresentabilità del frammento puro. Per la memoria applichiamo il
lemma di conservazione. Ogni scrittura su una cella già viva all’ingresso
di $f$ risale a un parametro modificabile perché l’origine è anteriore a
ogni allocazione locale e nessun passaggio può aumentare il permesso.
Il contenimento lungo la catena colloca la cella in $U_f$.

**Liste, legami e scelte.** La lista vuota soddisfa la sua condizione
con traccia vuota. Per la testa, l’ipotesi strutturale produce
$u,s_1,\tau_1$ e il giudizio sulla coda in $s_1$. La seconda applicazione
produce $b,s_2,\tau_2$ con $K(u::b,s_2,\tau_1\tau_2)$. Per un legame
estendiamo l’ambiente col valore ottenuto e proseguiamo dallo stato
prodotto. Per una scelta usiamo l’esito della guardia e il suo stato
per il ramo selezionato. In ciascun caso l’unione delle scritture sulle
celle iniziali rimane contenuta in $U_f$.

**Chiamata.** La lista produce $a,s_a,\tau_a$. L’apertura simultanea
è ammessa e stabilisce il requisito in $s_e^g$, stato d’ingresso di $g$.
Per l’induzione sul rango otteniamo $v,s_r^g,\tau$ che soddisfano
$T_g(a,s_e^g,v,s_r^g,\tau)$. La regola di composizione fornisce la
condizione finale con la traccia concatenata. Una chiamata scalare pura
termina per il teorema scalare e preserva la memoria.

Sia $\ell$ una cella di $D(s_e)$ scritta dal chiamato $g$. Poiché il
chiamato non può ricreare un’origine già rimossa, $\ell$ esiste ancora
al suo ingresso. Per $T_g$ appartiene a $U_g$. Risaliamo dal parametro
modificabile di $g$ lungo gli archi dei prestiti. Gli intervalli si
allargano o restano uguali e ciascun antenato permette la modifica.
L’origine di $\ell$ precede gli spazi locali di $f$. La catena passa
dunque per un parametro modificabile di $f$ e $\ell\in U_f$.

**Ritorno.** La condizione finale del corpo dà la garanzia in $s_b$
e la provenienza dell’eventuale risultato in prestito. L’uscita descritta
sopra elimina i temporanei in ordine di dipendenza e conserva l’invariante.
Ogni spazio locale può scadere perché il risultato fa capo a un parametro
oppure è una copia scalare. Si ottiene $T_f$. Per ciascuna cella iniziale
esterna a $U_f$ applichiamo il lemma di stabilità. Questo conclude
l’induzione sul rango, incluso il rango zero dove mancano chiamate con
viste nel corpo. $\square$

## Perché il primo argomento vede l’ultima scrittura?

Riprendiamo [l’ordine degli effetti](viste.md#in-quale-ordine-cambiano-i-byte)
di `unisci(dati, avanza(dati, 1), avanza(dati, 2))`. La relazione di
`avanza` con passo $p$ su una cella inizializzata $\ell$ richiede
$m_e(\ell)+p\in[0,255]$ e consegna

$$
v=m_e(\ell),\qquad m_r(\ell)=m_e(\ell)+p.
$$

| Passaggio | Valore conservato | Byte corrente |
| --- | --- | --- |
| Designazione di `dati` | Identità del blocco | 2 |
| Primo `avanza` | 2 | 3 |
| Secondo `avanza` | 3 | 5 |
| Apertura dei parametri di `unisci` | Vista di lettura | 5 |

Il corpo di `unisci` combina le copie 2 e 3 con il byte che legge attraverso
la vista. Ottiene $100\cdot2+10\cdot3+5=235$.

Se conservassimo fin dall’inizio una copia del byte al posto dell’identità
del blocco, l’ultima cifra sarebbe 2 e otterremmo 232. Se aprissimo subito
il prestito di lettura per il primo parametro, la prima chiamata ad `avanza`
perderebbe il diritto di scrivere. Infine il lemma di stabilità applicato
al corpo di `unisci` conserva 5 perché $U_{\mathrm{unisci}}=\varnothing$.
Il lemma confronta il byte all’ingresso e all’uscita del corpo.
Le due modifiche appartengono alla traccia degli argomenti e precedono
entrambi i punti di osservazione.

Il [caso di prova sull’ordine](../../prove/test_effetti_viste.py) ripete il
calcolo cambiando soltanto l’ordine degli incrementi. Prova prima ad aggiungere
2, poi 1. La prima chiamata legge 2 e scrive 4. La seconda legge 4 e scrive 5.
La seconda cifra del risultato cambia da 3 a 4, mentre le altre due restano
uguali. Il valore finale diventa quindi 245.
Per estendere la conclusione a tutti i programmi accettati occorre provare
che gli obblighi sulle durate, sulle origini e sugli accessi implicano le
regole locali per ogni percorso raggiungibile.
