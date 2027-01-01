<!-- SPDX-License-Identifier: Apache-2.0 -->

# L’algebra fondazionale

Hai letto 255 da un file e vuoi aggiungere un’unità. Quanto ottieni?
La somma esatta vale 256. Se devi scriverla in un solo byte, il dato
è fuori intervallo. Se stai sommando due parole di otto bit secondo
l’aritmetica modulare, ottieni zero. Le tre risposte dipendono
dall’operazione che hai chiesto alla libreria.

**Proposta R1.** Chiamiamo **algebra fondazionale** l’insieme delle
tipologie, delle operazioni, dei contratti e delle leggi su cui si fonda
la libreria standard. Per dichiarare una voce segui le
[regole di `tipologia`](tipologia.md) e la [grammatica](grammatica.md).
I nomi della libreria si risolvono come quelli delle altre dichiarazioni.
Solo i tre scalari primitivi sono già disponibili per definizione.
Le parole `struttura`, `variante`, `funzione` e `predicato` appartengono
alla lingua. Per nomi come `Minuto`, `Percentuale` e `Prezzo` scrivi una
dichiarazione nel modulo applicativo.

Le prime ventiquattro voci fissano i requisiti della revisione. Per
ciascuna occorre stabilire con prove distinte quali forme accetta `talec`,
quali operazioni esegue e quali nomi puoi importare da altri moduli. Per
esempio, la [sequenza di interi](grammatica.md#sequenze) della 0.1.0
ammette un uso specifico. Qui precisiamo che cosa richiedere a una
sequenza con elementi di tipo arbitrario.

## Come leggere una scheda

Per ogni tipologia scegli una rappresentazione valida e fissa
[l’equivalenza fra rappresentazioni](teoria.md#che-cos-è-un-tipo).
Due rappresentazioni equivalenti devono ammettere le stesse operazioni
pure e dare risultati equivalenti. Se occorre confrontare gli elementi
durante l’esecuzione, fornisci un algoritmo totale che decida proprio
quella relazione. Per una funzione generica dichiara tale requisito
oppure esibisci l’algoritmo nell’istanza concreta.

Le equazioni che seguono specificano le leggi da verificare. Una
dimostrazione sul modello giustifica la legge matematica. A ogni
implementazione spetta anche la prova che la sua rappresentazione e le
sue operazioni realizzino il modello. Quando due rappresentazioni hanno
lo stesso costo asintotico possono differire per ingombro, allineamento e
numero di accessi. Indichiamo perciò la quantità di dati che una
rappresentazione di riferimento conserva. I limiti di memoria e il costo
di una particolare traduzione vanno misurati sulla macchina scelta.

Per confrontare i costi conta i bit significativi per gli interi di
precisione arbitraria e i blocchi di dimensione fissa per gli altri dati.
Se un intero occupa $k$ cifre binarie, anche il naturale che usa la stessa
codifica occupa $k$ cifre. Con la somma cifra per cifra bastano $k+1$
cifre per il risultato su due moduli di al più $k$ cifre. Il prodotto
ne richiede al più $2k$ perché ciascun modulo è minore di $2^k$. Per una
coppia somma i costi delle componenti. Per una sequenza aggiungi al costo
degli elementi quello della lunghezza. Quando il controllo richiede
l’uguaglianza di $n$ elementi conta anche il costo di ciascun confronto.

## I tre scalari e le due costruzioni di arità zero

### Logico

Basta un bit per distinguere `vero` da `falso`. La negazione li scambia.
In `a e b` e in `a implica b` valuta il secondo operando solo se il primo
è vero. Se è falso ottieni rispettivamente falso e vero. In `a o b` il
primo operando vero basta a dare vero. Negli altri casi il risultato
è il secondo operando. La scelta valuta soltanto il ramo indicato dalla
guardia. Confronta le [regole di valutazione](espressioni.md) prima di
sostituire una formula con una equivalente che esegue più operazioni.

### Intero

Il supporto è $\mathbb Z$. Zero, uno, opposto, somma, differenza, prodotto
e ordine seguono le [leggi degli interi](algebra.md). Per rappresentare
$x$ in segno e modulo servono il segno e tante cifre binarie quante
ne richiede il modulo, con un’unica grafia per zero.

Per dividere $a$ per $b\ne0$ la libreria deve restituire l’unica coppia
$(q,r)$ con $a=bq+r$ e $0\le r<|b|$. Prendi
$k=\lfloor a/|b|\rfloor$, scegli $q=k$ per $b>0$ e $q=-k$ per $b<0$.
Allora $r=a-|b|k$ rispetta i limiti. Due resti possibili differirebbero
di un multiplo di $b$ di modulo inferiore a $|b|$, dunque coincidono e
anche i quozienti coincidono. Con $a=-7$ e $b=-3$ ottieni $(3,2)$.

### Intero64

Una parola di 64 bit con segno rappresenta gli interi da $-2^{63}$
a $M=2^{63}-1$. Per ogni operazione eseguita su questa base calcola
il risultato matematico e dimostra che rientra nei limiti. La prima
somma in `(M + 1) - 1` viola l’obbligo. La stessa espressione in
`Intero` restituisce $M$. Segui la [scelta della base](specifica.md#come-si-sceglie-la-base-in-r1)
anche quando la base del risultato è più ampia.

### Vuoto e Unità

La variante senza alternative `Vuoto` ha zero elementi. Per eliminare
un caso di questo tipo devi dimostrare che il percorso è impossibile.
Nessuna sequenza di bit codifica un suo elemento valido.

Una struttura senza campi, `Unità`, ha un solo elemento, `Unità {}`.
Per costruirlo basta la tupla vuota. Due tuple vuote concordano in tutti
i campi. Per distinguere l’unico elemento bastano zero bit. La posizione
fisica che gli si riserva dipende dalle regole di memoria.

## Numeri e posizioni

### Naturale e Positivo

Rappresenta ciascun elemento con un intero. Per `Naturale` richiedi
$n\ge0$, per `Positivo` richiedi $n>0$. Usa l’uguaglianza e l’ordine
degli interi. Lo zero appartiene soltanto al primo supporto, l’uno
a entrambi. Il successivo cresce di uno. La somma e il prodotto restano
nel rispettivo supporto per le leggi dell’ordine. La differenza fra
naturali $a-b$ è naturale se e solo se $b\le a$. Per ottenerla positiva
occorre $b<a$. Nel calcolo esatto la quantità di cifre può crescere.

### Razionale

**Modello.** Conserva due interi $(a,b)$ con $b>0$. Definisci
$(a,b)\approx(c,d)$ quando $ad=bc$. L’ordine si legge dallo stesso
confronto, sostituendo l’uguaglianza con $\le$. Per la somma usa
$(ad+bc,bd)$, per il prodotto $(ac,bd)$ e per l’opposto $(-a,b)$.
Per l’inverso esigi $a\ne0$ e restituisci $(b,a)$ se $a>0$, $(-b,-a)$
altrimenti.

**Dimostrazione.** La mappa $(a,b)\mapsto a/b$ identifica due coppie
esattamente quando i prodotti incrociati coincidono, perché i denominatori
sono positivi. Preserva l’ordine per lo stesso motivo. Dividendo il primo
campo di ogni risultato per il secondo ottieni rispettivamente somma,
prodotto, opposto e inverso delle immagini. La condizione $a\ne0$ equivale
alla non nullità dell’immagine. Anche il dominio dell’inverso è dunque
indipendente dal rappresentante. Prova con $(1,2)$ e $(2,4)$, poi con
$(1,0)$. L’ultima coppia è esclusa prima del confronto.

**Rappresentazione nominale in R1.** Riduci prima di costruire il dato.
Dividi entrambi i termini per $g=\gcd(|a|,b)$ dopo aver reso positivo il
denominatore. Richiedi al costruttore $b>0$ e $\gcd(|a|,b)=1$. Così lo
zero ha rappresentazione $(0,1)$. Applica la riduzione anche a ogni
risultato. Per due coppie ridotte equivalenti, $ad=bc$ e la coprimalità
di $a,b$ implicano che $b$ divide $d$. Scambiando le coppie ottieni che
$d$ divide $b$. La positività dà $b=d$ e allora $a=c$. L’uguaglianza dei
campi decide quindi l’uguaglianza del numero. Questa è una prescrizione
per la libreria. Per dichiararla nel linguaggio occorre poter giustificare
il calcolo del massimo comune divisore nel contratto.

### Bit e Byte

`Bit` ha i simboli 0 e 1. La conversione esplicita manda 0 in `falso`
e 1 in `vero`. Il ritorno associa a ciascun logico il simbolo di partenza.
Trasporta negazione, congiunzione e disgiunzione lungo questa corrispondenza.

`Byte` ammette gli interi da 0 a 255. Per costruirlo controlla entrambi
gli estremi. Otto bit $b_0,\ldots,b_7$ rappresentano
$\sum_{j=0}^7 b_j 2^j$. La lettura della posizione $j$ con $0\le j<8$
restituisce il resto modulo due del quoziente intero per $2^j$.
La divisione successiva per due recupera tutti gli otto bit e dimostra
l’unicità della codifica. La somma esatta di due byte restituisce un
`Intero`. Con 255 e 1 ottieni 256. La costruzione di `Byte` fallisce sul
limite superiore.

### Indice e Taglio

Considera una sequenza di [lunghezza naturale](dipendenti.md#indice-e-taglio)
$n$. Conserva la posizione come naturale e tieni disponibile $n$
per un eventuale controllo.
A parità di famiglia e parametro, due posizioni coincidono quando hanno
lo stesso numero.

- `Indice(n)` richiede $0\le i<n$. Vi sono $n$ posizioni di lettura.
- `Taglio(n)` richiede $0\le p\le n$. Vi sono $n+1$ punti di separazione.

Puoi trasformare un indice nel taglio che lo precede. Il passaggio
inverso esige $p<n$. Per $n=0$ puoi dividere la sequenza nel punto zero
e ottieni due sequenze vuote. Manca ogni posizione da leggere.

### Intervallo

Conserva gli estremi interi $(a,b)$ con $a\le b$ e confrontali componente
per componente per decidere l’uguaglianza. Un intero $x$ appartiene
all’intervallo se $a\le x\le b$. L’ampiezza vale $b-a$. La traslazione
$x\mapsto x-a$ dà una biiezione con gli interi da zero a $b-a$, dunque
la cardinalità vale $b-a+1$. Per $[3,3]$ ottieni zero e uno.

Per intersecare due intervalli prendi il massimo dei minimi e il minimo
dei massimi. Se il primo supera il secondo restituisci `Nessuno`,
altrimenti restituisci `Qualcuno` con i nuovi estremi. Riserviamo
`Intervallo` alla coppia. Nella firma `Intero da 3 a 3` il solo valore
ammesso è l’intero 3.

## Prodotti, alternative e risultati

### Coppia e Somma

`Coppia[A,B]` conserva un elemento di ciascun tipo. Le proiezioni di
$(a,b)$ danno $a$ e $b$. L’uguaglianza richiede l’equivalenza di entrambe
le componenti. Lo scambio produce $(b,a)$ e un secondo scambio ripristina
entrambe le proiezioni.

`Somma[A,B]` conserva l’etichetta sinistra o destra e il dato di quel
ramo. Due valori coincidono quando coincidono l’etichetta e il dato
secondo l’equivalenza del ramo. L’esame applica al dato l’operazione del
ramo scelto. Copri entrambe le possibilità anche per `Somma[Byte,Byte]`.
Un’etichetta binaria e lo spazio per il ramo più grande bastano quando
entrambe le dimensioni sono fisse, salvo l’allineamento.

### Opzione ed Esito

`Opzione[T]` distingue `Nessuno` da `Qualcuno(x)` per ogni $x$ di tipo
`T`. `Esito[T,E]` distingue `Successo(x)` da `Fallimento(e)`. In entrambi
i casi usa la rappresentazione e il confronto per alternative di
`Somma`. Per l’assenza basta l’etichetta. Si ottiene così un solo elemento
in `Opzione[Vuoto]`. Un parametro di tipo `Vuoto` da solo impedisce
invece di esibire il testimone richiesto dalla [regola sul dominio](specifica.md).

Le corrispondenze con prodotti e somme descrivono i valori a meno
di isomorfismo. Il passaggio fra tipi nominali distinti esige una costruzione
o una conversione esplicita.

Per distinguere assenza e zero confronta `Opzione[Byte].Nessuno` e
`Opzione[Byte].Qualcuno(Byte { valore: 0 })` che portano etichette diverse.

Il chiamante può esaminare `Fallimento(e)` perché la funzione ha restituito
un valore ammesso. Se manca la prova del requisito della chiamata o la
verifica resta inconclusa, il verificatore deve fermarsi prima di invocarla.

### Confronto

Due bit bastano per distinguere `Minore`, `Uguale` e `Maggiore`. Scarta
la quarta configurazione se scegli questa codifica. Dato un ordine totale
decidibile, restituisci `Uguale` per argomenti equivalenti, `Minore` se
il primo precede strettamente il secondo, `Maggiore` altrimenti. La
tricotomia rende unico il caso. Invertendo gli argomenti si scambiano
i due casi stretti e si conserva `Uguale`.

## Dal vettore al testo

### Vettore e Sequenza

Un `Vettore[T](n)` assegna un elemento di `T` a ogni `Indice(n)`.
Conserva $n$ dati e confrontali posizione per posizione. L’aggiornamento
funzionale in $i$ produce un vettore della stessa lunghezza che dà il
nuovo elemento in $i$ e il vecchio in ogni altra posizione. Applicare
una funzione totale $T\to U$ a ciascun dato produce un `Vettore[U](n)`.
Da un insieme vuoto parte una sola funzione verso ogni insieme, quindi
`Vettore[Vuoto](0)` ha un elemento. Per $n>0$ la lettura in zero
richiederebbe un elemento di `Vuoto`, dunque `Vettore[Vuoto](n)` è vuoto.

Una `Sequenza[T]` conserva insieme la lunghezza $n$ e il vettore.
La sequenza vuota ha lunghezza zero. Due sequenze coincidono quando
coincidono le lunghezze e i vettori. Per concatenare $s$ e $t$ di
lunghezze $n,m$ costruisci una sequenza di lunghezza $n+m$. All’indice
$i<n$ leggi $s$ in $i$, agli altri indici leggi $t$ in $i-n$.
Una copia completa trasferisce $n+m$ elementi.

**Legge del taglio.** Presi due tagli $p\le q$, la porzione $[p,q)$ ha
lunghezza $q-p$ e all’indice $j$ dà l’elemento di partenza in $p+j$.
Per ogni taglio $p$, concatena le porzioni $[0,p)$ e $[p,n)$. La nuova
lunghezza è $p+(n-p)=n$. Prima di $p$ ritrovi l’elemento in $i$,
da $p$ in poi quello in $p+(i-p)=i$. Vale anche agli estremi, perché
una delle porzioni è vuota.

### Lista

Una `Lista[T]` è vuota oppure è un nodo con una testa di tipo `T` e
una coda di tipo `Lista[T]`. Considera solo costruzioni finite. Per
inserire in testa basta un nodo aggiuntivo se condividi la coda.
Confronta due liste per casi, confrontando teste e code nel caso di due
nodi. Assegna zero alla lista vuota e uno più la lunghezza della coda
al nodo. Il richiamo sulla coda scende quindi di un’unità. La
[ricorsione strutturale](ricorsione.md) termina anche quando i valori
delle teste sono tutti uguali.

### ScalareUnicode e Testo

`ScalareUnicode` ammette i punti di codice da U+0000 a U+10FFFF esclusi
quelli da U+D800 a U+DFFF inclusi. Controlla questi limiti quando converti
un intero. Confronta gli scalari per numero. Per la codifica usa da uno a
quattro byte per scalare secondo [Unicode 16.0, definizioni D76 e D92 e
tabella 3-7](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/).

`Testo` è una sequenza di scalari. Concatena come per le sequenze.
Confronta per lunghezza e per scalare nella stessa posizione. U+00E8 e
la coppia U+0065 U+0300 danno testi distinti, rispettivamente di due e
tre byte in UTF-8. Per confrontarli dopo normalizzazione richiedi
esplicitamente la stessa forma per entrambi, per esempio NFC.
Distingui la lunghezza in scalari da quella in byte e dal numero di
grafemi.

La decodifica rigorosa restituisce un `Esito`. Per un testo $t$ la
decodifica della sua codifica UTF-8 dà `Successo` con $t$, poiché ogni
scalare ha una codifica univoca e il primo byte ne determina la lunghezza.
Se i byte esadecimali sono `C3 A8` ottieni U+00E8. Con `C3 28` restituisci
`Fallimento` perché il secondo byte non è una continuazione valida.

## InsiemeFinito

Per `InsiemeFinito[T]` scegli un confronto decidibile coerente con
l’equivalenza di `T`. Conserva un rappresentante per classe presente.
Due insiemi coincidono quando hanno gli stessi elementi. L’ordine
di memorizzazione è irrilevante. Con una sequenza di $n$ rappresentanti
bastano al più $n$ confronti per decidere l’appartenenza.

Per l’unione ammetti gli elementi presenti in almeno un insieme, per
l’intersezione quelli presenti in entrambi, per la differenza quelli
presenti nel primo e assenti nel secondo. Poiché ogni classe compare
una sola volta, la lunghezza della rappresentazione è la cardinalità.
Inserisci $1/2$ e poi $2/4$ nell’insieme vuoto dei razionali. L’equivalenza
per prodotti incrociati dà una sola classe. Nella forma ridotta
entrambi gli inserimenti ricevono $(1,2)$. La cardinalità resta uno.
Anche l’insieme stesso richiede una forma canonica per l’uguaglianza
eseguibile per campi. Con un ordine totale coerente puoi memorizzare
gli elementi in ordine crescente senza ripetizioni. Con la sola uguaglianza
decidibile realizza il confronto estensionale con un’operazione esplicita
e usa questa operazione nelle leggi della scheda.

## La seconda dotazione

**Proposta successiva.** Ogni famiglia richiede una propria dichiarazione
e una verifica distinta. Fissa le operazioni parziali e i confronti
prima di impiegare una famiglia nel codice generato. Ogni confronto
eseguibile deve decidere l’equivalenza richiesta. Per una mappa, per
esempio, due chiavi equivalenti devono portare allo stesso risultato di
ricerca. Il contratto richiede l’algoritmo senza presupporre che la lingua
disponga di tratti.

| Famiglia | Supporto e comportamento richiesto |
| --- | --- |
| `Intero8`, `Intero16`, `Intero32`, `Intero128` | Su $w$ bit ammetti da $-2^{w-1}$ a $2^{w-1}-1$. Controlla gli intermedi come per `Intero64`. |
| `Naturale16`, `Naturale32`, `Naturale64`, `Naturale128` | Su $w$ bit ammetti da zero a $2^w-1$. Per otto bit usa `Byte`. Dimostra i limiti di ogni conversione. |
| `Parola(w)` | Per $w>0$ conserva $w$ bit. Applica le operazioni logiche bit per bit e somma modulo $2^w$. Per gli spostamenti logici di $0\le k<w$ posti riempi di zeri e scarta i bit che escono. |
| `Decimale` | Rappresenta $c/10^s$ con $c$ intero e $s$ naturale. Confronta dopo aver portato alla stessa scala. Per esempio $10/10=100/100$. Per un divisore non nullo il quoziente esatto può richiedere un `Razionale`. |
| `ComplessoRazionale` | Per le parti razionali $(a,b)$ e $(c,d)$ la somma dà $(a+c,b+d)$ e il prodotto $(ac-bd,ad+bc)$. |
| `AlberoBinario[T]` | L’albero vuoto ha zero nodi. Un nodo conserva un valore di tipo `T` e due sottoalberi. Conta uno più la somma dei conteggi dei figli. Procedi per induzione sui due figli. |
| `MappaFinita[K,V]` | Funzione parziale su un dominio finito di chiavi. La ricerca confronta le chiavi e restituisce `Opzione[V]`. |
| `RelazioneFinita[A,B]` | Insieme finito di coppie. Verifica l’appartenenza confrontando entrambi i campi. Per l’inversa scambia i campi. Per comporre unisci le coppie che concordano sul dato intermedio e conserva i due estremi senza duplicati. |
| `Pila[T]`, `Coda[T]` | Estrai rispettivamente l’ultimo o il primo elemento inserito fra quelli rimasti. Per la struttura vuota segnala l’assenza mediante `Opzione`. |

## Dove finisce il modello dei valori

Dopo aver scritto un byte in due blocchi distinti puoi leggere due
elementi uguali. Per scrivere ancora devi sapere di quale blocco disponi.
In [`spazio(n)`](memoria.md) il proprietario governa la vita del blocco
di $n$ byte e il suo trasferimento. Per leggere da una [vista](viste.md)
controlla origine viva, permesso, limiti e inizializzazione. In una
`Vista modificabile` la scrittura richiede il permesso esclusivo sulla
porzione e inizializza la cella. L’uguaglianza dei dati lascia distinti
i permessi. La proposta di spazio per elementi descritta con
[`tipologia`](tipologia.md) richiede inoltre dimensione e allineamento.

Nelle specifiche puoi usare $\mathbb R$ e $\mathbb C$ come modelli.
Per `VirgolaMobile32` e `VirgolaMobile64` occorrerà fissare separatamente
arrotondamento, confronti, errori e valori speciali. Anche le funzioni
$A\to B$, i predicati generali, gli insiemi arbitrari, i prodotti e le
somme dipendenti hanno un’interpretazione [matematica](teoria.md).
Per usarli in un eseguibile occorrono una forma della lingua e regole
di traduzione che ne giustifichino il comportamento.

## Come controllare una realizzazione

Parti dai tre scalari e dai due casi di arità zero. Aggiungi i naturali,
i positivi, i bit, i byte, i prodotti e le alternative. Controlla poi
le frazioni equivalenti, gli intervalli e le due famiglie di posizioni.
Per le collezioni verifica prima il taglio, poi la concatenazione.
Per il testo cambia un solo byte di una codifica valida. Passa infine
alle strutture che richiedono un confronto fra elementi.

Per ogni voce registra la rappresentazione scelta, i limiti di capacità,
le prove di equivalenza e i costi in spazio e tempo. Esegui lo stesso
caso sia sul modello sia sul programma e conserva la variante che deve
fallire. Una risposta corretta su un esempio lascia da dimostrare la legge
generale. Puoi cominciare con i tre esiti della somma iniziale. Verifica
che il calcolo esatto dia 256, la conversione in `Byte` fallisca
perché $256>255$ e la somma in `Parola(8)` dia zero.
