<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chiamate scalari e induzione ben fondata

Considera due funzioni matematiche sui numeri naturali. A zero, `pari`
risponde `vero` e `dispari` risponde `falso`. Per ogni numero positivo,
`pari` chiede a `dispari` di esaminare il numero precedente e `dispari` fa lo
stesso con `pari`. Per giustificare la risposta di
`pari(4)` puoi usare la garanzia di `dispari(3)`. Per giustificare quella
risposta puoi usare la garanzia di `pari(2)`. Dopo altri due passi raggiungi
`pari(0)`, il caso che sai risolvere direttamente.

Perché il ragionamento è valido anche se i nomi delle funzioni si ripetono?
Segui le singole **invocazioni**. Ogni invocazione comprende il nome della
funzione e i dati con cui è stata chiamata. `pari(4)` e `pari(2)` sono quindi
due casi distinti. L’induzione permette di usare la garanzia di una chiamata
soltanto dopo aver stabilito che il caso a cui si riferisce è più piccolo
di quello che stai dimostrando.

La specifica estende il [nucleo scalare](semantica.md) con legami e
chiamate per valore. Dimostriamo la **correttezza totale** nel modello
astratto. Per ogni ingresso ammesso, il calcolo termina, ciascuna
operazione eseguita è definita e il valore restituito soddisfa il contratto.

Il modello ammette che il chiamante possa conservare tutti i risultati
intermedi di cui ha ancora bisogno mentre attende una risposta. Su una
macchina fisica dobbiamo anche verificare che la pila abbia spazio sufficiente
per tutte le invocazioni in attesa.

Una chiamata di questo frammento riceve gli argomenti per valore. I nomi
locali e le operazioni sul corpo restano nello [spazio di calcolo](algebra.md#il-confine-del-calcolo)
di quella invocazione. Il teorema di esistenza e unicità permette quindi di
associare al corpo una funzione matematica sul dominio dichiarato.

## Valori e contratti

La prova usa le [operazioni della base dichiarata](algebra.md#operazioni-e-contesto).
Per una somma in `Intero` basta la chiusura di $\mathbb Z$. Per una somma in
`Intero64` occorre anche $x+y\in I_{64}$. La misura di una
[chiamata ricorsiva](ricorsione.md#scegliere-una-misura) si calcola sempre in
$\mathbb Z$, anche quando gli argomenti appartengono a $I_{64}$.

Fissiamo un insieme finito di funzioni con firme distinte per nome. La
funzione $f$ ha corpo $e_f$, prodotto dei tipi dei parametri $A_f$ e tipo
del risultato $B_f$. Per $a\in A_f$ scriviamo $\rho_f^a$ per l’ambiente
che lega in ordine i parametri distinti ai valori di $a$. Il requisito
$P_f(a)$ ammette l’ingresso e la garanzia $Q_f(a,v)$ mette in relazione
l’ingresso con un risultato $v\in B_f$. Le clausole sono predicati matematici
definiti sui rispettivi domini. La loro interpretazione è fissata prima
di valutare i corpi. In particolare si può interpretare $Q_f(a,v)$ dando
a `risultato` il valore $v$, senza rieseguire la chiamata.

## Come si valuta un corpo

Scriviamo $\rho\vdash e\Downarrow v$ quando esiste una derivazione finita
di successo. Consideriamo solo espressioni ben tipate in ambienti che danno
ai nomi valori del tipo dichiarato. Il tipo di un’espressione $e$ ha insieme
di valori $B_e$. Una costante denota il proprio valore e una variabile quello
assegnato dall’ambiente.

Il simbolo $::$ aggiunge un elemento all’inizio di una lista. In $e::L$
chiamiamo $e$ la **testa** e $L$ la **coda**. La lista vuota produce la tupla
vuota $()$. Se la lista contiene almeno un’espressione, valuta prima la testa
e, se la valutazione riesce, prosegui con la coda. Indica con $u$ il valore della testa
e con $b$ la tupla ottenuta dalla coda. Il risultato della valutazione
dell’intera lista è la tupla $u::b$.

Un’operazione si dice **stretta** quando richiede il valore di tutti gli
operandi. Per una somma, per esempio, calcoli prima i due addendi e poi
applichi la funzione $\delta$ associata all’operatore. Questa funzione è
deterministica e parziale. Per gli operandi compresi nel suo dominio fornisce
un solo valore. Al di fuori del dominio segnala un errore.

Per una scelta valuta la guardia, poi il solo ramo selezionato. I connettivi
logici che possono evitare la lettura del secondo operando si descrivono
mediante scelte equivalenti.

Occorre distinguere i [nomi locali del sorgente](specifica.md#regole-di-tipizzazione)
dai legami usati nella dimostrazione. Nel sorgente `sia` introduce
un’abbreviazione. Prima di applicare le regole del modello, espandila nel
punto in cui compare ciascun uso, rispettando la visibilità dei nomi.
Una somma usata soltanto nel ramo vero resta così protetta dalla guardia.

Per dimostrare la correttezza di un calcolo che richiede davvero un valore
prima di proseguire, usiamo nel modello un **legame stretto**. Per legare $x$
a $e_1$ nel calcolo di $e_2$, valuta prima $e_1$, associa il valore ottenuto
a $x$ e valuta $e_2$ nell’ambiente esteso. La dichiarazione `sia prossimo = x + 1`
seguita da una scelta che usa `prossimo` in un solo ramo mostra il rischio
di anticipare il calcolo. Con $x$ al massimo di `Intero64`, la valutazione
immediata produrrebbe un errore anche scegliendo il ramo che ignora il nome.

La regola seguente avvia il corpo di $g$ quando gli argomenti sono pronti.

$$
\frac{\rho\vdash L\Downarrow b\qquad \rho_g^b\vdash e_g\Downarrow w}
     {\rho\vdash g(L)\Downarrow w}
$$

Leggi sopra la barra da sinistra a destra. Nel contesto del chiamante
valuti gli argomenti in ordine e ottieni la tupla $b$. L’ambiente $\rho_g^b$
contiene soltanto i parametri di $g$ con i valori corrispondenti. Se anche il
corpo restituisce un valore $w$, la conclusione sotto la barra assegna proprio
$w$ all’intera chiamata.

Se la valutazione di un argomento fallisce, l’errore si propaga e la funzione
non viene avviata. Se la chiamata continua all’infinito, manca una derivazione
finita che ne giustifichi l’esito. La regola richiede di eseguire il corpo
della funzione. Il contratto entrerà nel ragionamento quando dovremo provare
che quell’esecuzione termina con un risultato ammesso.

## Ordinare le invocazioni

Nel grafo delle chiamate introduciamo un arco da $f$ a $g$ per ogni
chiamata a $g$ nel corpo di $f$, comprese quelle nelle guardie e negli
argomenti. Raggruppiamo le funzioni che si raggiungono a vicenda. Un ciclo
fra gruppi distinti li renderebbe tutti raggiungibili fra loro, in
contraddizione con la definizione dei gruppi. Il grafo dei gruppi è dunque
finito e aciclico. Definiamo $r(G)$ come la lunghezza massima in archi di
un cammino che parte dal gruppo $G$. Un gruppo senza uscite ha rango zero.
Per un arco fra gruppi distinti $G$ e $H$ possiamo anteporre l’arco a un
cammino massimo da $H$, quindi $r(G)\ge 1+r(H)$.

Per ogni gruppo ricorsivo assumiamo che le misure $\mu_f$ siano naturali
sugli ingressi ammessi. Negli altri gruppi poniamo $\mu_f=0$. Per
un’invocazione ammessa $c=(f,a)$ definiamo

$$
\kappa(c)=(r(G_f),\mu_f(a))\in\mathbb N\times\mathbb N.
$$

**Lemma di discesa.** Il confronto lessicografico stretto tra questi ranghi
è ben fondato. In ogni insieme non vuoto di invocazioni ammesse scegliamo
la prima componente minima e, fra le invocazioni con quella componente,
la seconda minima. Nessun elemento dell’insieme precede l’invocazione
così scelta. Questo dimostra il lemma anche se più invocazioni hanno lo
stesso rango.

Torniamo a `pari(4)`. Le funzioni `pari` e `dispari` appartengono allo stesso
gruppo. Come misura scegliamo il numero naturale passato alla funzione. La prima componente del rango resta quindi uguale lungo tutta la
catena. La seconda scende da 4 a 3, poi a 2, a 1 e infine a 0. Se una delle
funzioni delega un calcolo a un altro gruppo, diminuisce già la prima
componente del rango. In quel caso la seconda può anche aumentare.

Se una funzione effettua due chiamate ricorsive, confronta separatamente
la misura di ciascuna chiamata con quella che la funzione aveva al proprio
ingresso. Partendo da 4, due chiamate con misura 3 soddisfano entrambe la
regola. Nell’albero delle invocazioni i due richiami partono dallo stesso nodo.
Per questo il confronto fra le loro misure è irrilevante.

## Verificare un’espressione per ogni seguito

Il **seguito** di un’espressione è la parte del calcolo che ne userà il
valore. In `g(x) + 1` il seguito di `g(x)` deve ancora aggiungere un’unità.
Per verificare la chiamata ci chiediamo dunque quale proprietà del suo
risultato renderà possibile completare l’addizione.

Fissiamo $c=(f,a)$ all’ingresso nel corpo. Il giudizio
$\rho\models_c e:R$ significa che verifichiamo $e$ nell’ambiente $\rho$
con la condizione $R$ sul valore da consegnare al resto del calcolo.
Per esempio, se il seguito aggiunge uno al valore $w$ e vuole ottenere
$n$ a 64 bit, chiede $1+w\in I_{64}$ e $1+w=n$. Il predicato $R$ è definito
su tutti i valori di $B_e$.

Definiamo il giudizio per struttura, insieme al giudizio sulle liste con
condizione $K$ sulla tupla. Per la lista vuota chiediamo $K(())$. Per una
lista non vuota chiediamo

$$
\rho\models_c(e::L):K
\iff
\rho\models_c e:
\bigl(u\mapsto (\rho\models_c L:(b\mapsto K(u::b)))\bigr).
$$

Una costante o una variabile richiede $R(v)$ per il suo valore $v$.
Per un’operazione $\delta(L)$ verifichiamo $L$ con condizione

$$
K(b)\iff b\in\operatorname{dom}(\delta)
\land R(\delta(b)),
$$

dove si applica $R$ solo dopo aver stabilito che il valore esiste.
Per un legame di $x$ a $e_1$ seguito da $e_2$ verifichiamo $e_1$ con
condizione $u\mapsto(\rho[x\mapsto u]\models_c e_2:R)$. Per una scelta
verifichiamo la guardia con condizione
$b\mapsto(\rho\models_c e_b:R)$, dove $e_b$ indica il ramo scelto da $b$.

Per una chiamata $g(L)$ verifichiamo $L$ con la condizione seguente,
nell’ordine indicato. Conosciamo già $b\in A_g$ dalla firma.

$$
\begin{aligned}
K_g(b)\iff{}& P_g(b)\\
&{}\land \kappa(g,b)<_{\mathrm{lex}}\kappa(c)\\
&{}\land \forall w\in B_g.\ (Q_g(b,w)\Rightarrow R(w)).
\end{aligned}
$$

Nella seconda riga possiamo usare la misura perché nella prima abbiamo già
dimostrato che i dati soddisfano il requisito della chiamata. L’ultima
riga chiede di giustificare il seguito per ogni esito che il contratto
consente. La [composizione di due firme](specifica.md#regole-di-chiamata)
mostra come una garanzia troppo debole possa impedire questa deduzione.
Il giudizio visita soltanto il corpo corrente. Nella regola di chiamata
si usa la firma di $g$, quindi la definizione del giudizio è finita anche
per una chiamata a $f$ stessa.

### Quando posso usare una garanzia per induzione?

**Definizione.** Fissati i contratti e le misure, scriviamo
$\{P\}\ e\ \{v.R(v)\}_{c}$ per la verifica locale in ogni ambiente tipato
$\rho$ che soddisfa $P(\rho)$. Il parametro $c$ conserva gli argomenti
all’ingresso del padre anche durante la valutazione degli argomenti del
figlio. Per una chiamata con valori già pronti la regola si può leggere
come una tripla di Hoare.

$$
\frac{
 \begin{aligned}
 &P\Rightarrow P_g(b)\\
 &P\land P_g(b)\Rightarrow\kappa(g,b)<_{\mathrm{lex}}\kappa(c)\\
 &\forall w\in B_g.\ (P\land Q_g(b,w))\Rightarrow R(w)
 \end{aligned}
}{
 \{P\}\ g(b)\ \{w.R(w)\}_{c}
}
$$

Interpreta la seconda premessa sui dati ammessi dalla prima. Il
[lemma del corpo](#lemma-del-corpo) collega la tripla all’esecuzione
sotto l’ipotesi sui ranghi inferiori. Se togli la discesa, il ragionamento
diventa circolare già sul dominio $\{0\}$. Scegli per corpo la chiamata
$f(0)$ a sé stessa e per garanzia $Q_f(0,w)\iff w\ne w$. Il requisito è
soddisfatto. L’ultima premessa vale per ogni seguito, poiché l’antecedente è
falso. Eppure una derivazione di successo dovrebbe contenere una derivazione di altezza
minore per la stessa invocazione. Scegliendo una derivazione di altezza
minima si ottiene una contraddizione. La seconda premessa esclude il caso
perché richiederebbe $\kappa(f,0)<_{\mathrm{lex}}\kappa(f,0)$.

La [prova sulla discesa](../../prove/test_ricorsione.py) ripete l’esperimento
su [trasferisci](../../esempi/trasferisci.tale). Lascia invariati gli
argomenti nel richiamo e rende impossibile la garanzia. Deve emergere
l’errore sulla misura anche con quella garanzia.

```sh
python3 -B -m unittest -v prove.test_ricorsione.Ricorsione.test_ipotesi_induttiva_solo_dopo_la_discesa
```

### Che cosa conserva il passaggio degli argomenti?

**Lemma.** Se la lista restituisce $b\in A_g$ e vale $P_g(b)$, l’ambiente
$\rho_g^b$ soddisfa la firma d’ingresso. Per ogni formula di contratto $H$
sui parametri, valutarla in $\rho_g^b$ equivale a sostituire i valori di $b$
ai rispettivi nomi liberi. Supponiamo le osservazioni definite e
interpretiamo le clausole sulla base prevista dalla [specifica](specifica.md#in-quale-ordine-valgono-le-clausole).

**Prova.** Procedi nell’ordine della firma. Il primo parametro riceve la
prima componente, che appartiene alla base prevista e soddisfa il suo
vincolo. Se i primi $i$ nomi hanno le assegnazioni richieste, gli estremi
del parametro successivo trovano già tutti i dati da cui dipendono.
Il vincolo vale per $P_g(b)$ e per la tipatura della tupla. L’estensione
con un nome nuovo conserva le assegnazioni precedenti. Per induzione su
$H$ le costanti restano le stesse, ogni parametro designa la componente
corrispondente e gli operatori ricevono gli stessi dati sui rami selezionati.
Ne segue l’uguaglianza dell’esito. $\square$

Per [residuo](../../esempi/residuo.tale) la coppia $(5,2)$ associa prima 5
a `totale`. Il secondo estremo diventa 5 e ammette 2. Scambia soltanto
le componenti. Ora il secondo estremo vale 2 e la richiesta $5\le2$
fallisce prima dell’ingresso nel corpo.

Il lemma riguarda gli argomenti già valutati. Sostituire nel corpo
l’espressione di un argomento potrebbe saltarne il calcolo se il parametro
non viene usato. In $g(M+1)$ anche una funzione costante richiede il calcolo
dell’argomento e incontra il superamento sulla base a 64 bit, con $M=2^{63}-1$.

## Lemma del corpo

Assumiamo che ogni invocazione ammessa di rango strettamente minore di
$\kappa(c)$ termini senza errori e soddisfi la sua garanzia. Allora

$$
\rho\models_c e:R
\Longrightarrow
\exists v\in B_e.\ (\rho\vdash e\Downarrow v\land R(v)).
$$

Per una lista l’enunciato corrispondente conclude con una tupla che soddisfa
$K$. In entrambi i casi ogni chiamata eseguita rispetta il requisito.

**Dimostrazione.** Procediamo per induzione simultanea sulla struttura delle
espressioni e delle liste, quantificando su tutti gli ambienti compatibili
e tutte le condizioni finali. Possiamo quindi cambiare ambiente e condizione
nelle applicazioni dell’ipotesi strutturale.

**Foglie e liste.** Per una foglia la valutazione consegna proprio il valore
su cui il giudizio richiede $R$. La lista vuota consegna $()$ con $K(())$.
Per $e::L$ l’ipotesi su $e$ dà un valore $u$ e il giudizio su $L$ con
condizione $b\mapsto K(u::b)$. L’ipotesi su $L$ produce $b$ con
$K(u::b)$. Componiamo le derivazioni finite nell’ordine della regola.

**Operazione.** L’ipotesi sulla lista dà gli operandi effettivi $b$.
La condizione $K(b)$ assicura sia l’esistenza di $\delta(b)$ sia
$R(\delta(b))$. Aggiungiamo l’applicazione dell’operatore alla derivazione.

**Legame e scelta.** Nel legame l’ipotesi su $e_1$ dà $u$ e il giudizio su
$e_2$ con ambiente esteso. L’ipotesi su $e_2$ conclude in quell’ambiente.
Nella scelta l’ipotesi sulla guardia dà il booleano $b$ e il giudizio sul
ramo $e_b$. L’ipotesi sul ramo produce il risultato. In ciascun caso la
regola di esecuzione compone proprio le due valutazioni ottenute.

**Chiamata.** L’ipotesi sulla lista fornisce $b$ con $K_g(b)$. Le prime
due righe autorizzano l’ipotesi sulle invocazioni minori. Otteniamo una
valutazione finita e sicura del corpo di $g$ con risultato $w\in B_g$
per cui vale $Q_g(b,w)$. L’ultima riga dà $R(w)$. La regola di chiamata
unisce la derivazione degli argomenti a quella del corpo e conclude.

## Teorema di correttezza totale

Per ogni funzione e ogni ingresso ammesso richiediamo la verifica locale

$$
\rho_f^a\models_{(f,a)} e_f:(v\mapsto Q_f(a,v)).
$$

**Teorema.** Sotto queste ipotesi, per ogni $f$ e ogni $a\in A_f$ vale

$$
P_f(a)\Longrightarrow
\exists! v\in B_f.\ (f(a)\Downarrow v\land Q_f(a,v)).
$$

Qui $f(a)$ indica l’invocazione con argomenti già calcolati. Ogni operazione
raggiunta è definita e ogni chiamata raggiunta rispetta i propri requisiti.

**Dimostrazione.** Per induzione ben fondata sul rango dell’invocazione
ammessa corrente, assumiamo la conclusione per tutte le invocazioni ammesse
di rango minore. È esattamente l’ipotesi del lemma del corpo. Applicandolo
alla verifica locale di $e_f$ nell’ambiente $\rho_f^a$, otteniamo una
derivazione finita e sicura del corpo e la garanzia sul valore consegnato.
La regola di chiamata conclude l’esistenza. Al rango minimo il lemma vale
con l’ipotesi vuota, perché nessuna chiamata eseguita potrebbe soddisfare
la discesa.

Per l’unicità confrontiamo due derivazioni di successo dallo stesso ambiente
per induzione sull’altezza della prima. Le foglie hanno valore fissato.
Nelle liste e nei legami la prima sottoderivazione dà lo stesso valore per
induzione, quindi anche la seconda parte dagli stessi dati. Le operazioni
sono univoche sulla tupla ottenuta. La guardia dà lo stesso booleano e impone
lo stesso ramo. Nella chiamata la tupla uguale determina lo stesso ambiente
del chiamato e l’induzione sulla derivazione del suo corpo dà lo stesso
risultato. Lo stesso ordine obbligato esclude un errore o una divergenza
alternativi lungo la derivazione finita.

**Conseguenza.** Per ogni ingresso ammesso esiste un risultato che soddisfa
la garanzia, anche se la regola locale quantifica universalmente sui risultati
consentiti. L’esistenza viene dalla valutazione del corpo. La richiesta
separata di un [testimone del dominio](specifica.md#significato-di-una-chiamata)
esclude il caso in cui nessun ingresso sia ammesso.

## Una somma dopo il ritorno

Sia $M=2^{63}-1$. Consideriamo nel profilo a 64 bit la funzione che conta i
passi fino a zero con ingresso e uscita di tipo `Intero64`.
Il requisito è $0\le n\le M$, la misura è $\mu(n)=n$
e la garanzia è $Q(n,v)\iff v=n$. Il corpo matematico è

$$
f(n)=
\begin{cases}
0 & n=0,\\
1+_{64}f(n-_{64}1) & n>0.
\end{cases}
$$

A zero il ramo selezionato soddisfa $Q(0,0)$. Nell’altro ramo
$0\le n-1<n\le M$ dimostra sicurezza della sottrazione, requisito del
figlio e discesa. Resta il seguito della chiamata. Per ogni $w$ con
$Q(n-1,w)$ sappiamo $w=n-1$. Quindi $1+w=n\in I_{64}$ e $Q(n,1+w)$.
Questo conclude la verifica locale anche quando $n=M$.

Due variazioni isolano le ipotesi. Con $f(n)$ al posto di $f(n-1)$ sul
ramo positivo, già a $n=1$ si richiederebbe $1<1$. Con la sola garanzia
$w\ge0$ per il figlio, il contratto ammetterebbe $w=M$ anche a $n=1$.
La somma successiva supererebbe il limite. Nel primo caso manca la discesa.
Nel secondo il corpo originale ha ancora lo stesso risultato, ma la
garanzia indebolita non basta a giustificare la somma.

Un’ultima distinzione riguarda l’ordine di grandezza della prova. Sul tipo
astratto `Intero` possiamo ripetere la stessa induzione per ogni $n\ge0$,
compreso $2^{63}$. Basta usare somma e sottrazione matematiche e togliere
il limite superiore. Per eseguire quel caso occorre una rappresentazione
che lo ammetta. Anche per $n=M$ la terminazione astratta lascia aperto il
problema dello spazio per i ritorni sospesi.

Il passaggio al verificatore concreto richiede ancora di mostrare che gli
obblighi prodotti per ciascuna espressione implicano il giudizio locale
qui definito. In particolare la traduzione deve conservare il percorso
selezionato, controllare ogni intermedio e confrontare ciascun richiamo
con i dati iniziali del padre.
