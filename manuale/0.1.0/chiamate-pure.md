<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chiamate scalari e induzione ben fondata

Per dimostrare che una funzione mantiene la sua garanzia, possiamo usare
la garanzia di un’altra funzione. Se le due funzioni si richiamano a vicenda,
che cosa impedisce di giustificare la prima con la seconda e la seconda con
la prima? Ordiniamo le singole invocazioni. Ogni volta che usiamo una garanzia
deve esserci un’invocazione strettamente minore a cui applicare l’induzione.

La specifica estende il [nucleo scalare](semantica.md) con legami e
chiamate per valore. Dimostriamo la **correttezza totale** nel modello
astratto. Per ogni ingresso ammesso il calcolo finisce, tutte le operazioni
eseguite sono definite e il valore ottenuto soddisfa il contratto. La prova
richiede risorse astratte illimitate per le chiamate sospese. La capienza
della pila fisica richiede un obbligo ulteriore.

Ogni corpo di questo frammento opera nello [spazio di calcolo](algebra.md#il-confine-del-calcolo)
dell’invocazione. Il teorema di esistenza e unicità permette quindi di
associare al corpo una funzione matematica sul dominio dichiarato.

## Valori e contratti

Adottiamo l’[algebra di TALE](algebra.md). Il tipo astratto `Intero` ha
supporto $\mathbb Z$. Il suo sottoinsieme `Intero64` ha supporto
$I_{64}=\{z\in\mathbb Z\mid -2^{63}\le z<2^{63}\}$.
Lo stesso teorema vale per entrambi i domini, a patto di precisare su quali
operandi è definita ogni operazione. Per esempio, la somma astratta è totale
su $\mathbb Z$. Per la somma a 64 bit occorre dimostrare
$x+y\in I_{64}$ prima di usare quel valore. Anche la misura di una
[chiamata ricorsiva](ricorsione.md#scegliere-una-misura) si calcola in
$\mathbb Z$, perfino quando gli argomenti appartengono a $I_{64}$.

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
assegnato dall’ambiente. Una lista vuota produce la tupla vuota $()$.
Per valutare $e::L$ si valuta prima $e$ ottenendo $u$, poi la coda $L$
ottenendo $b$ e si consegna la tupla $u::b$. Il simbolo $::$ aggiunge
un elemento in testa.

Un’operazione stretta valuta la lista degli operandi e applica la funzione
parziale deterministica $\delta$ associata all’operatore. Fuori dal dominio
di $\delta$ si ha errore. Un legame locale valuta il valore da legare e
prosegue nell’ambiente esteso. Una scelta valuta la guardia e poi soltanto
il ramo selezionato. Rappresentiamo anche i connettivi a valutazione breve
con scelte equivalenti. Una chiamata valuta gli argomenti da sinistra a
destra e apre un ambiente con i soli parametri del destinatario.

$$
\frac{\rho\vdash L\Downarrow b\qquad \rho_g^b\vdash e_g\Downarrow w}
     {\rho\vdash g(L)\Downarrow w}
$$

Gli errori si propagano al primo passaggio fallito. Un calcolo infinito
non ha derivazione finita. In queste regole di esecuzione non intervengono
i contratti. In particolare la regola di chiamata esige il calcolo del corpo.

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

In un gruppo ricorsivo il figlio deve perciò diminuire la misura rispetto
ai dati iniziali del padre. Due figli dello stesso padre possono avere la
stessa misura. Verso un altro gruppo basta la discesa della prima componente.

## Verificare un’espressione per ogni seguito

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

La seconda riga usa la misura dopo aver stabilito il requisito. L’ultima
riga chiede di giustificare il seguito per ogni esito che il contratto
consente. La [composizione di due firme](specifica.md#regole-di-chiamata)
mostra come una garanzia troppo debole possa impedire questa deduzione.
Il giudizio visita soltanto il corpo corrente. Nella regola di chiamata
si usa la firma di $g$, quindi la definizione del giudizio è finita anche
per una chiamata a $f$ stessa.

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
