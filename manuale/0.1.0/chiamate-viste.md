<!-- SPDX-License-Identifier: Apache-2.0 -->

# Chiamate con viste e stato

Se una funzione restituisce il byte che ha appena sostituito, che cosa
conserva il chiamante? La copia contiene il valore precedente. Una vista
sulla stessa cella permette di leggere il valore nuovo. Per dimostrare
entrambe le proprietà estendiamo il [teorema scalare](chiamate-pure.md)
con uno stato e una traccia degli accessi.

Il frammento con stato di TALE 0.1.0 comprende blocchi locali, prestiti, scelte e
[chiamate private con viste](viste.md#restituire-una-porzione) senza cicli.
Assumiamo esecuzione sequenziale e spazio astratto sufficiente. I calcoli
sugli estremi nella dimostrazione usano $\mathbb Z$, il tipo puro
`Intero` dell’[algebra](algebra.md). Per ogni passaggio aritmetico
raggiungibile su `Intero64` occorre dimostrare anche che il risultato
appartiene a questo sottoinsieme.

Una chiamata che modifica una cella del chiamante è una
[funzione applicativa](algebra.md#funzioni-pure-e-funzioni-applicative).
Per riconoscere una funzione pura con memoria locale dobbiamo dimostrare
anche l’indipendenza del risultato dallo stato esterno. Il solo fatto che
le celle ritrovino i valori iniziali lascia aperta questa proprietà.

## Stato, celle e diritti

Uno stato $s=(L,m,\Pi)$ registra le lunghezze dei blocchi vivi, i contenuti
e i permessi. Un blocco riceve un’identità $o$ fresca anche se la macchina
riutilizzerà un indirizzo. Poniamo

$$
D(s)=\{(o,i)\mid o\in\operatorname{dom}(L),\ 0\le i<L(o)\},
\qquad
m:D(s)\to\{0,\ldots,255\}\cup\{\bot\}.
$$

Il simbolo $\bot$ indica un byte da inizializzare. Una vista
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

## Conservazione in un passo

Una traccia $\tau$ è una sequenza finita di operazioni elementari con i
loro stati di partenza e arrivo. Concatenare due tracce richiede che il
primo stato di arrivo coincida con il secondo stato di partenza. Scriviamo
$S(\tau)$ quando ogni passo rispetta le regole seguenti e $W(\tau)$ per
l’insieme delle celle raggiunte da scritture, anche quando si riscrive il
valore precedente.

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

## Dal requisito al ritorno

Per una funzione $g$ indichiamo con $U_g$ l’unione delle celle dei suoi
parametri modificabili all’ingresso. Distinguiamo gli stati

$$
s_0\xrightarrow{\tau_a}s_a
\xrightarrow{\tau_e}s_e
\xrightarrow{\tau_b}s_b
\xrightarrow{\tau_u}s_r.
$$

La prima traccia valuta gli argomenti da sinistra a destra. Una designazione
di blocco conserva l’identità. Una vista temporanea già prodotta conserva
i vincoli del suo prestito. La seconda traccia apre insieme i prestiti
dei parametri, controllando anche i parametri inutilizzati. In $s_e$ si
legge il requisito $P_g(a,s_e)$. Dopo il corpo si legge la garanzia
$Q_g(a,s_e,v,s_b)$ mentre le viste necessarie sono ancora vive. Le due
formule sono osservazioni pure e devono avere letture definite. Il
riferimento allo stato iniziale nella relazione matematica permette di
descrivere il cambiamento di un byte.

Definiamo la relazione di ritorno $T_g(a,s_e,v,s_r,\tau)$ per
$\tau=\tau_b\tau_u$. Deve esistere uno stato intermedio $s_b$ che
soddisfa la garanzia dichiarata. Inoltre richiediamo

$$
S(\tau)\land I(s_r)\land
W(\tau)\cap D(s_e)\subseteq U_g
\land D(s_r)=D(s_e).
$$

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

Le due somme rispettano il limite del byte. Il corpo ottiene
$100\cdot2+10\cdot3+5=235$. Conservare il byte iniziale al posto
dell’origine darebbe 232. Aprire subito il parametro di lettura
impedirebbe la prima modifica. Infine il lemma di stabilità applicato
al corpo di `unisci` conserva 5 perché $U_{\mathrm{unisci}}=\varnothing$.
Le scritture durante il calcolo degli argomenti precedono tale intervallo.

Il [caso di prova sull’ordine](../../prove/test_effetti_viste.py) distingue
anche la variante con i passi invertiti. La prima copia vale ancora 2,
la seconda vale 4 e il byte finale resta 5. Si ottiene quindi 245.
Per estendere la conclusione a tutti i programmi accettati occorre provare
che gli obblighi sulle durate, sulle origini e sugli accessi implicano le
regole locali per ogni percorso raggiungibile.
