<!-- SPDX-License-Identifier: Apache-2.0 -->

# Correttezza della catena

Supponiamo che una funzione riceva il massimo di `Intero64` e calcoli
$(x+1)-1$ nella stessa base. La garanzia matematica che il risultato sia
$x$ segue dalla cancellazione. Se il traduttore degli obblighi dimentica
la prima somma, una prova corretta dell’uguaglianza lascia passare un
programma che fallisce. Individuiamo le ipotesi necessarie per escludere
questa omissione.

## Dal contratto alle formule

Un giudizio locale $J$ è quello delle [espressioni pure](chiamate-pure.md)
o quello delle [espressioni con stato](chiamate-viste.md). Indichiamo con
$O(J)$ una famiglia finita di formule di validità. Per un contesto $\Gamma$
scriviamo $\Gamma\models A$ quando ogni assegnazione che soddisfa $\Gamma$
soddisfa $A$. Un contesto comprende i tipi, le ipotesi di percorso e i fatti
già giustificati. Un obbligo di validità è la chiusura universale di
$\Gamma\Rightarrow A$.

Fissiamo come criterio di adeguatezza della generazione degli obblighi la
seguente regola per ogni costrutto. Indicati con $J_i$ i giudizi sui figli
e con $B$ gli obblighi propri del costrutto, deve valere

$$
O(J)=B\cup\bigcup_i O(J_i),
\qquad
\left(\bigwedge_{\beta\in B}\models\beta\right)
\land\left(\bigwedge_i J_i\right)\Longrightarrow J.
$$

Sono ammesse altre famiglie di formule se ne è dimostrata l’implicazione
verso quelle necessarie. I figli sono i sottoalberi del corpo e le liste
di argomenti. La garanzia di un richiamo entra attraverso la regola di
chiamata, senza espandere il corpo ricorsivo.

**Lemma di composizione.** Se la regola vale a ogni nodo e ogni formula
in $O(J)$ è valida, allora vale $J$.

**Dimostrazione.** Per induzione sull’altezza dell’albero finito. In una
foglia la seconda premessa è la congiunzione vuota, vera. In un nodo
interno ogni formula di ciascun figlio appartiene all’unione. L’induzione
dà tutti i $J_i$. La validità delle formule residue dà la prima premessa
e la regola locale conclude. $\square$

Per una somma limitata, dati i valori degli operandi $a,b$ sul percorso
$C$, occorre in particolare la formula

$$
\Gamma\land C\Longrightarrow -2^{63}\le a+b<2^{63}.
$$

La condizione successiva sul valore $a+b$ si aggiunge agli obblighi sugli
operandi. In una scelta, il giudizio della guardia deve stabilire che il
valore della guardia è definito prima di usarlo nelle due ipotesi di ramo.
Per una chiamata occorrono il dominio, la discesa quando prevista e la
continuazione per tutti gli esiti contrattuali. Con le viste occorre anche
provare che ogni apertura e ogni scadenza siano ammesse. Se si omette la
formula della somma nell’esempio iniziale, il caso $x=2^{63}-1$ smentisce
l’implicazione locale al nodo della somma.

## Quale prova accetta il nucleo?

Fissiamo una teoria $\Theta$ e un’interpretazione nei domini
dell’[algebra](algebra.md). Per una formula chiusa $\varphi$ e un certificato
$\pi$, il nucleo $K_\Theta$ deve soddisfare

$$
K_\Theta(\varphi,\pi)=\mathrm{accetta}
\Longrightarrow \models_\Theta\varphi.
$$

Per ciascuna teoria si dichiarano la sintassi, l’interpretazione, gli
assiomi, le regole e le condizioni laterali. Per ogni assioma occorre
dimostrarne la validità. Per ogni regola si prova che la validità delle
premesse implica la validità della conclusione sotto le condizioni
controllate. Se il certificato è un elenco finito di passi che citano solo
passi precedenti, l’induzione sulla posizione dimostra la validità di ogni
riga. Il nucleo confronta la conclusione finale con la domanda originale.
Se una trasformazione ha cambiato formula, occorre una derivazione che
riporti la conclusione alla domanda.

Per provare che il dominio è abitato basta ricontrollare un ingresso concreto
nel dominio della firma, con requisiti definiti e veri. Per smentire una
garanzia serve anche un’esecuzione ammessa che la viola. Un valore scelto
liberamente entro la garanzia debole di una funzione privata può smentire
un passo della prova modulare pur essendo irraggiungibile nel corpo concreto.
In quel caso si dichiara fallito quel passo. Per attribuire l’errore a
un’esecuzione occorre ricostruire la chiamata effettiva.

Una dimostrazione mancante, un limite di ricerca raggiunto o una teoria
non coperta lasciano aperto l’obbligo. Un errore di lettura o di esecuzione
dello strumento rende inutilizzabile la risposta. Soltanto la chiusura di
tutti gli obblighi autorizza il passaggio alla firma.

## Dal calcolo alla macchina

Fissiamo la stessa [osservazione pubblica](algebra.md#definizione-di-purezza)
per il sorgente e per la destinazione.
Comprende l’esito, i valori restituiti, i byte visibili al chiamante e
gli effetti esterni nell’ordine previsto. Per una vista si osservano
origine, intervallo e diritti trasferiti. Gli indirizzi fisici possono
cambiare conservando questa relazione.

Siano $s$ uno stato sorgente e $M$ uno stato di macchina. La relazione
$R(s,M)$ associa valori vivi a registri o celle, blocchi a regioni disgiunte,
continuazioni a indirizzi di ritorno e permessi a operazioni consentite.
Per [Apple Silicon](chiamate-arm64.md) la relazione deve specificare ogni
registro, inclusi quelli riservati e quelli temporanei, le condizioni,
il puntatore alla pila, il suo allineamento e i salti consentiti.

**Teorema di trasferimento alla macchina.** Assumiamo una macchina
deterministica, risorse sufficienti secondo un limite dimostrato e una
relazione iniziale $R(s_0,M_0)$. Per ogni passo raggiungibile $s\to t$
da una coppia in relazione richiediamo che la macchina compia un numero
finito positivo di passi sicuri fino a $N$ con $R(t,N)$ e gli stessi
effetti osservabili del passo. Per ogni stato finale correlato richiediamo
un’uscita finita e sicura che restituisca l’osservazione prescritta.
Se il sorgente termina correttamente, anche la macchina termina correttamente
con la stessa osservazione.

**Dimostrazione.** Per induzione sul numero di passi residui del sorgente.
A zero applichiamo la regola di uscita. Al successore il primo passo ha
una realizzazione finita e sicura. La coppia ottenuta soddisfa la premessa
induttiva per il suffisso. Concatenando i due tratti si conservano sicurezza
e ordine degli effetti. Il determinismo della macchina esclude un’altra
esecuzione dallo stesso stato iniziale. $\square$

Si può ammettere una traduzione che elimina un passo puro usando zero
istruzioni se la relazione dopo quel passo resta valida e la sua osservazione
è vuota. La stessa induzione sul calcolo sorgente finito giustifica il caso.
Per una scelta che protegge una lettura, anticipare un accesso privo di
permesso viola la sicurezza del primo tratto, anche a risultato identico.

Per `Intero` un limite di memoria fisso non copre ogni ingresso matematico.
Se una realizzazione espone un dominio limitato, deve dichiararlo e provare
l’inclusione dei dati ammessi. Se espone una rappresentazione estensibile,
deve descrivere l’esaurimento delle risorse e gli effetti già visibili.
Il teorema precedente vale sotto l’ipotesi di sufficienza dichiarata.

## Comporre i risultati

Per un programma del frammento coperto, supponiamo che il testo sia stato
ricondotto all’albero con le firme e l’ordine di valutazione prescritti.
Supponiamo dimostrate l’adeguatezza degli obblighi per quell’albero, la
correttezza del nucleo per le teorie impiegate e le premesse di trasferimento
per l’immagine consegnata. Se tutti i certificati sono accettati e le risorse
bastano, ogni ingresso ammesso produce sulla macchina l’osservazione
prescritta dal contratto.

Infatti la correttezza del nucleo dà la validità delle formule. Il lemma
di composizione dà i giudizi sui corpi. I teoremi sulle chiamate danno
terminazione e sicurezza astratte. Il trasferimento alla macchina conclude.
L’ipotesi sulla lettura lega la conclusione al testo di partenza. Ogni
applicazione a una traduzione concreta richiede le prove delle sue premesse.

## Due criteri di autonomia

Per l’[autocompilazione](autocompilazione.md) si fissano sorgenti,
librerie, ambiente e opzioni. Si ricostruisce da sorgenti e si confrontano
le immagini complete delle ultime due generazioni prima della firma. Il
punto fisso attesta la riproducibilità per quei dati. Una traduzione che
restituisce sempre la stessa immagine supererebbe la sola uguaglianza.
Per questo si richiede anche il comportamento prescritto su programmi
nuovi e su un contratto falso.

Per l’[autonomia del risolutore](risolutore.md) occorre ricostruire e
verificare insieme compilatore, librerie, risolutore e nucleo senza Z3
esterno. Per ogni teoria si dichiarano le formule trattate, le derivazioni
controllabili e gli esiti inconclusi. Il criterio comprende le prove del
risolutore stesso. Per dichiarare la compatibilità generale con una versione
di Z3 serve inoltre la copertura documentata delle sue funzionalità.
