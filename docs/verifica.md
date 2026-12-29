<!-- SPDX-License-Identifier: Apache-2.0 -->

# Che cosa prova TALE?

Nella [funzione a gradini](../esempi/gradino.tale) la clausola

```tale
garantisce { indice >= 6 o risultato == 0 }
```

impone il valore zero per ogni indice ammesso minore di 6. Per questi
indici la prima condizione è falsa, quindi la seconda deve essere vera.
Prova a spostare la prima soglia da 6 a 5 nel solo corpo della funzione.

```sh
mkdir -p build
sed 's/se indice < 6/se indice < 5/' esempi/gradino.tale > build/anticipato.tale
./talec build/anticipato.tale --verifica
```

Dopo il nome del file compare questa diagnosi.

```text
Garanzia violata alla riga 4. Controesempio: indice = 5.
```

Con la nuova soglia, `gradino(5)` vale 7 e viola la garanzia.
Ora riparti dal sorgente originale e sostituisci 12 con 11 nell’ultimo
ramo. Tutte le garanzie restano vere perché per gli indici da 18 a 120
il contratto ammette qualsiasi intero da 1 a 12. Per imporre il valore 12
su tutto l’intervallo aggiungi `garantisce { indice < 18 o risultato == 12 }`.
La [guida allo sviluppo](sviluppo.md#in-tre-minuti-cambia-una-promessa)
mostra come ripetere l’esperimento.

## Un obbligo alla volta

Chiamiamo D l’insieme degli interi da −2⁶³ a 2⁶³ − 1, P la precondizione,
F il calcolo e G ciascuna garanzia. Con un parametro, x indica un intero
in D. Con due, x indica una coppia ordinata in D × D. Se manca `richiede`,
P è sempre vera. Il compilatore deve stabilire nell’ordine

1. Per ogni ingresso x, la valutazione di P(x) è sicura. Il programma deve poter
   decidere se ammettere anche un ingresso che poi rifiuterà.
2. Esiste almeno un ingresso x per cui P(x) è vera. Il verificatore trova un
   testimone concreto e ne ricontrolla l’appartenenza al dominio.
3. Per ogni ingresso x che soddisfa P, ogni operazione eseguita da F(x) ha
   un valore in D. Si controllano anche i risultati intermedi.
4. Sotto le stesse ipotesi, ogni clausola `dimostra { … }` viene provata.
   Solo a quel punto la proprietà diventa disponibile per il passo successivo.
   Un passo falso blocca la compilazione anche quando la garanzia finale è vera.
5. Per ciascuna garanzia si esclude l’esistenza di un x ammesso tale che
   G(x, F(x)) sia falsa. In `garantisce { A o B }` la violazione richiede che
   entrambe le alternative siano false. Ogni garanzia vale sull’intero dominio.

Ad esempio, per verificare il prodotto di due interi in un ramo eseguito
sotto la condizione C, il verificatore cerca un ingresso che soddisfi
P(x) ∧ C(x) ∧ (a(x) × b(x) ∉ D). Un controesempio basta a rifiutare
il programma. Lo stesso controllo vale per la somma, la differenza e la
negazione. I rami di `se` hanno condizioni opposte. Il secondo operando
di `e` si valuta solo quando il primo è vero, quello di `o` solo quando è falso.

Le garanzie e i passi di dimostrazione lavorano su interi matematici.
Nel [modulo](../esempi/modulo.tale) i quadrati possono quindi superare il
massimo rappresentabile. L’eseguibile calcola soltanto il valore assoluto.
La precondizione esclude −2⁶³, il solo intero della macchina il cui opposto
positivo non è rappresentabile.

## Come si dimostra una scansione?

Per ogni richiesta il canale offre una vista immutabile lunga da 1 a 65 536
byte. Ogni byte appartiene a [0, 255]. Alla posizione `base` il byte coincide
con `primo`. Senza `accetta` la base vale zero. Il [traduttore](../tale/dimostra.py) genera questi obblighi per la
[scansione](lingua.md#una-scansione-di-byte) dopo la prova delle funzioni private.

1. Prova la sicurezza delle inizializzazioni e verifica `conserva` per ogni
   lunghezza, base e primo byte ammessi. Soltanto dopo può assumere la proprietà
   su un indice e un prefisso arbitrari.
2. Dimostra che la misura è non negativa a ogni visita e che la guardia è
   sicura. Quando è vera richiede `base <= indice e indice < lunghezza` prima
   di caricare il byte. Un ingresso fuori vista blocca la compilazione.
3. Per un byte arbitrario verifica la sicurezza di `accetta`, quando presente.
   Se il byte è ammesso prova i requisiti delle chiamate e la sicurezza
   del passo. Controlla le relazioni `dimostra` con il vecchio indice e il
   nuovo prefisso `successivo`. Prova che l’indice può aumentare di uno,
   che lo stato così ottenuto conserva l’invariante e che la misura cala.
4. Quando la guardia è falsa o il byte viene respinto, controlla le
   espressioni di uscita e la garanzia sullo stato corrente. Con `accetta`
   prova anche `base <= indice e indice <= lunghezza` su entrambe le uscite.
   Il secondo caso rende vero `fermato`. Un risultato sconosciuto o un tempo scaduto ferma la firma.

La prova procede per induzione. Le formule usano gli interi matematici per
la specifica. Le operazioni eseguite richiedono anche la prova sui 64 bit.
La [somma dei byte](../prove/test_invariante.py) e il [lettore decimale](../compilatore/avvio.tale)
usano invarianti diversi. Sostituire `indice < lunghezza` con
`indice <= lunghezza` nella somma rende possibile una lettura dopo l’ultimo byte.

### Quanto spazio può occupare la risposta?

Per le scansioni con `accetta`, il [generatore di obblighi](../tale/dimostra.py)
dimostra anche l’invariante del [blocco](lingua.md#risposta-per-intervalli).
Siano `b` la base da leggere, `n` i byte già scritti nel corpo della risposta
e `f` la fine esclusiva dell’ultimo intervallo emesso. Prima di ogni lettura
valgono insieme

```text
0 ≤ f ≤ b ≤ lunghezza
0 ≤ n ≤ 16 × b
```

All’inizio le tre variabili sono zero. Il ciclo interno assicura
`b ≤ fine ≤ lunghezza`. Se `fine == b`, il ciclo esterno avanza di un byte
e lascia intatti `n` e `f`. Se `fine > b`, l’intervallo parte da `b`, che è almeno
`f`. La nuova base è `fine`. Il nucleo aggiunge 4 byte per un nome, 16 per
un decimale e zero negli altri casi. In tutti i casi scrive al massimo
`16 × (nuova_base - b)` byte. Ogni intervallo emesso aggiorna `f` alla fine
appena raggiunta. L’invariante è quindi conservato e la misura
`lunghezza - b` diminuisce strettamente. Per induzione il corpo rientra in
1 048 576 byte. Il limite copre anche un ciclo che produca un intero per
ciascun byte del documento. Il conteggio iniziale dispone di spazio proprio.

La parola `b + 65536 × (fine - 1)` ha resto `b` e quoziente `fine - 1` nella
divisione per 65 536. Entrambi appartengono a 0…65 535. Il resto è al massimo
il quoziente, quindi la parola 65 535 è libera per marcare un decimale.
Le [prove dell’invariante](../prove/test_invariante.py) ripetono gli obblighi
e mostrano che scrivere 17 byte per un numero oppure codificare direttamente
la fine esclusiva rende falsa la dimostrazione. Il [riscontro](../tale/riscontro.py)
verifica l’implementazione ARM64 prima della firma.

### Che cosa prova il lettore del compilatore?

[Avvio](../compilatore/avvio.tale) distingue il segno e la prima cifra con
[`scorri`](../compilatore/scorri.tale). Se `direzione == 0`, la scansione
parte da `base` con `prefisso == 0`. La clausola `accetta` ammette una cifra
ASCII oppure un byte che [`carattere`](../compilatore/carattere.tale) riconosce
alla distanza `indice - base`. Il primo byte ha già escluso le cifre ASCII
in questo ramo. Ogni passo conserva il prefisso nullo. La garanzia lega
`stato == 3` a `direzione == 0 e indice > base` e in quel caso impone
`risultato == base`. La garanzia dimostra anche
`fermato == (indice < lunghezza)` quando il nome riesce. La misura
`lunghezza - indice` cala di uno per ogni byte ammesso. Per induzione il
tratto fra `base` e `indice` contiene solo il primo byte valido e le
continuazioni ammesse. Il primo rifiuto lascia l’indice sul separatore,
quindi l’indice di uscita è la fine esclusiva del nome.

Il contratto di `carattere` classifica un byte alla volta. Ammette le lettere
ASCII e i byte di testa UTF-8 da 194 a 244. Dopo la prima posizione ammette
anche il trattino basso e i byte da 128 a 191. Il [servizio Unicode in Python](../tale/comando.py)
decodifica il sorgente e prepara una vista della stessa lunghezza. Sostituisce
il byte di testa con 128 per una cifra decimale non ASCII o per un segno che,
insieme al prefisso già composto, forma un unico carattere alfanumerico in
NFC. Usa 192 per un separatore non ASCII. Gli altri byte UTF-8 restano invariati.

Per esempio, `à` occupa due byte. Scritta come `a` seguita da U+0300 ne
occupa tre. Le [prove sugli identificatori](../prove/test_identificatori.py)
controllano gli intervalli nel sorgente originale. La decodifica UTF-8,
la classificazione Unicode e la corrispondenza tra le posizioni in byte
e le colonne NFC dipendono da Python. Z3 verifica la scansione sui byte
della vista ricevuta.

### Come si distinguono separatore e fine della vista?

Il programma di prova [`NOME`](../prove/test_invariante.py) riconosce una lettera ASCII
seguita da lettere, cifre o trattini bassi. Se `primo` è una lettera, il ciclo
parte da `base + 1` con un prefisso lungo uno. Altrimenti restituisce lunghezza
zero e lascia l’indice su `base`. L’invariante lega la lunghezza del nome
alla posizione assoluta con `prefisso == indice - base`.

Nella vista `9_Z2,a` con `base` uguale a 2 il nome `Z2` termina all’indice 4.
La virgola resta disponibile e `fermato` è vero. Con `base` uguale a 5 il nome
`a` termina all’indice 6, la guardia è falsa e `fermato` è falso. Imporre
`indice == lunghezza` per ogni nome valido fa fallire la prova sul caso
del separatore. Imporre sempre `fermato` la fa fallire a fine vista.

## Quando si valuta un’espressione introdotta da `sia`?

Un legame `sia` dà un nome a un’espressione. Il lettore la sostituisce
nel punto in cui compare il nome. Salva questo esempio in `build/riduci.tale`.

```tale
pubblica funzione riduci(x: Intero) restituisce Intero
    garantisce { risultato >= 0 }
{
    sia precedente = x - 1
    se x > 0 { precedente } altrimenti { 0 }
}
```

Esegui `./talec build/riduci.tale --verifica`. Il compilatore accetta il
contratto perché valuta la sottrazione solo quando `x > 0`. Se sostituisci
`altrimenti { 0 }` con `altrimenti { precedente }`, l’ingresso
`x = -9223372036854775808` comporta una sottrazione fuori dai limiti.
La diagnosi riguarda la sicurezza del calcolo, che precede la prova della
garanzia. Le [prove sui legami](../prove/test_legami.py) ripetono il controllo
anche con un legame nel ramo di un altro `se`.

## Quale contratto può usare chi chiama?

Nell’[esempio area](../esempi/area.tale), `area` accetta misure da 0 a 100
e restituisce `quadrato(misura)`. Il verificatore prova prima `quadrato` su
tutto il suo dominio, da 0 a 3037000499. Poi dimostra che la misura ammessa
da `area` soddisfa il requisito di `quadrato`. Se la chiamata è in un ramo,
l’obbligo vale solo quando si entra in quel ramo.

Per ogni chiamata il verificatore introduce un nuovo valore del tipo dichiarato,
intero a 64 bit o logico, e
assume le sole garanzie dichiarate, sostituendo i parametri con gli argomenti.
Qui l’uguaglianza con il quadrato della misura basta per concludere che
l’area è fra 0 e 10000. Prova a indebolire la garanzia privata in
`risultato >= 0`. La prova del limite superiore di `area` fallisce anche
lasciando intatti il corpo e gli eventuali lemmi di `quadrato`.

Il controesempio riporta la misura. Con misura 2, per esempio, il contratto
indebolito ammette anche 10 001, benché il corpo restituisca 4. Una diagnosi
nel chiamante può dunque rivelare una lacuna nella specifica della funzione
privata. Confronta la sua garanzia con quella necessaria ad `area`.

Prima di usare il contratto di una funzione, il verificatore controlla
anche la sicurezza aritmetica degli argomenti. Le
[prove sulle chiamate](../prove/test_chiamate_prove.py) mostrano il caso
di `riduci(x + 1)` quando `x` può già valere 2⁶³ − 1.

### Come restano collegati i campi di un risultato?

Il compilatore verifica insieme tutti i campi restituiti, compresi quelli che
il chiamante trascura. Una somma che supera i 64 bit nel secondo campo di una
coppia fa fallire la prova anche se il primo campo soddisfa la garanzia.

Nel codice nativo una chiamata privata può calcolare separatamente le parti
del risultato. Il verificatore le tratta come funzioni pure degli stessi
argomenti. Per questo il file degli obblighi usa anche funzioni non interpretate
(`QF_UFNIA`) quando una chiamata privata restituisce più parole.
A parità di argomenti, l’indice di una variante e il dato letto nel ramo
scelto rispettano insieme il contratto della stessa chiamata. Il risolutore
può usare le relazioni fra campi dichiarate nel contratto e le regole del
tipo. Una garanzia debole resta insufficiente anche se il corpo copia ogni
campo. Le [prove sulle firme pubbliche](../prove/test_pubblici.py)
controllano entrambi i fallimenti.

### Quando si può aggiungere un nodo?

Nella [lista](../esempi/lista.tale) ogni ramo `Nodo` usa due parole e
`Fine` usa una sola parola. Se il primo indice vale zero, tutti i dati e
l’indice della coda devono essere zero. Ripetendo il controllo sulla coda si
ottiene la stessa proprietà fino all’ultima parola. In quel punto l’unico
indice ammesso è zero. Questo controllo precede i requisiti scritti da chi
programma. La ricerca di un ingresso ammesso li considera insieme.

Quando si estrae una coda, il compilatore completa con zeri le posizioni
liberate. Quando la si inserisce in un altro nodo, deve dimostrare la
trasformazione inversa. Per ogni posizione che uscirebbe dallo spazio
disponibile Z3 cerca un valore diverso da zero. Controlla anche che l’indice
che diventerebbe terminale valga zero. Il calcolo si può firmare soltanto
quando la ricerca di una violazione restituisce `unsat` per ogni costruzione
sul percorso che la raggiunge.

Con otto nodi già presenti, anche una testa finale uguale a zero richiede
l’indice 1. Le [prove della capienza](../prove/test_ricorsivi.py) escludono
che il compilatore accetti il nono nodo perdendo quell’indice. Controllano
anche che un ramo non eseguito non impedisca di restituire la lista intatta.

## Perché una chiamata ricorsiva termina?

In [trasferisci](../esempi/trasferisci.tale) la misura è il parametro `origine`.
Per ogni ingresso ammesso il verificatore prova che la misura è non negativa.
Sul percorso di ogni chiamata verifica i calcoli intermedi, la precondizione
sui nuovi parametri e la discesa stretta della misura fra interi naturali.
Solo allora usa la garanzia della chiamata come ipotesi induttiva. La misura
è un’espressione matematica. Il programma esegue le operazioni del corpo
su interi con segno a 64 bit. Se sostituisci `origine - 1` con `origine`,
la [prova di terminazione](../prove/test_ricorsione.py) fallisce anche se
la garanzia è impossibile. Se togli l’incremento della destinazione, la
funzione termina ma viola la garanzia.

Per [conta](../esempi/conta.tale) la misura è il numero di nodi rimasti.
Con zero nodi il risultato deve rispettare il contratto senza leggere una
testa. Con n positivo il verificatore considera una testa arbitraria a 64 bit
e controlla il nuovo accumulatore. Dopo aver provato che n − 1 è naturale,
strettamente minore di n e ammesso dalla precondizione insieme al nuovo
accumulatore, può applicare la garanzia a quella coda. Dimostra infine la
garanzia sul dato iniziale per i due casi. La [prova induttiva](../tale/catene.py)
vale per ogni lunghezza rappresentabile. Il numero di nodi delle prove native
serve a controllare la traduzione.

```sh
./talec esempi/conta.tale --obblighi /tmp/conta.smt2
z3 /tmp/conta.smt2
./talec esempi/conta.tale --piano | z3 -in -smt2
```

Serve un `unsat` per ogni `check-sat`. Gli obblighi riguardano il sorgente.
Il piano aggiunge i controlli sulla [memoria della variante](memoria.md).
Una risposta inconclusa blocca la firma.

### Come si usano i risultati dei due figli?

Per [cardinalità](../esempi/cardinalità.tale), ogni albero è vuoto oppure
ha una radice con due figli propri. Nel primo caso il compilatore controlla
la garanzia con misura zero. Nell’altro genera due misure naturali distinte
come simboli, anche quando valgono entrambe zero. Se il padre ha n nodi
interni e i figli ne hanno s e d, allora n = 1 + s + d. Da qui Z3 dimostra
0 ≤ s < n e 0 ≤ d < n. La precondizione deve valere separatamente per
ciascun figlio, prima dell’uso del suo contratto. Con due risultati arbitrari
ammessi dai contratti, TALE controlla le espressioni del ramo, il rispetto
dei 64 bit, i lemmi e la garanzia del padre. Un risultato inventato o una
chiamata sul padre invalidano la [prova per induzione](../prove/test_induzione_alberi.py).

La [riduzione](../tale/memoria_alberi.py) termina anche su un ingresso
malformato finito. Con n rami dichiarati, r ancora da combinare e k celle
vive, la misura è 2r + n + 1 − k. Un terminale aumenta k di uno. Un ramo
consuma due celle e ne deposita una, quindi diminuisce sia k sia r. Entrambi
i passi diminuiscono la misura di uno. Ogni dato supplementare segue
obbligatoriamente il suo indice, poi il lettore torna alla verifica del
numero di celle. L’ingresso mancante o fuori forma porta all’uscita d’errore.

### Come si verifica un calcolo rimasto in sospeso?

Il verificatore dimostra prima la funzione scritta, compresi caso base,
discesa e garanzie. Poi deve provare che la forma scelta per ARM64 è
equivalente. In [somma](../esempi/somma.tale), per ogni prefisso a che può
essere sommato all’esito, il nuovo corpo deve restituire a più quell’esito.
L’elemento neutro è 0 per somma e differenza, 1 per prodotto. Un calcolo
originario che rientra nei 64 bit può traboccare dopo un riordinamento.
La [prova sull’accumulatore](../prove/test_ricorsione_espressioni.py) lo intercetta.

In [fibonacci](../esempi/fibonacci.tale) il corpo richiede due visite.
Per n = 1 la seconda scenderebbe a −1. Sostituire `n <= 1` con `n == 0`
viola il dominio. Per ogni richiamo il compilatore dimostra che la guardia
e l’argomento della forma abbassata coincidono con quelli di partenza.
Verifica poi il valore ripreso, mantenendo distinti i due risultati.
Il contratto dell’esempio impone i casi iniziali, la non negatività e un
limite superiore nel dominio da 0 a 15. Il corpo definisce la successione.

Per il ciclo macchina considera un lavoro residuo di peso C(n) = 3^(n+1).
Ogni figlio ha peso al massimo C(n)/3. Alla prima discesa restano il costo
del figlio e 1 per la ripresa semplice, oppure i costi dei due figli e 2
per le due riprese. La guardia e la misura escludono una discesa da zero.
Al ritorno dal primo figlio il secondo è ancora da avviare. La ripresa
toglie un’unità e conserva il peso del secondo figlio. L’ultima ripresa
toglie l’unità rimasta. Z3 controlla i cambiamenti locali nel
[modello delle cornici](../tale/memoria_sospese.py). Il peso resta matematico
e la terminazione non implica un tempo di calcolo lineare.

## Quando un passo si può ripetere?

In [traiettoria](../esempi/traiettoria.tale) il predicato
`ammesso` vale sugli interi da 0 a 1000. Il risultato di ogni passo deve
rientrare in quell'intervallo. Per controllare le 32 invocazioni salva il file
di prove e conta i requisiti della funzione `passo`.

```sh
mkdir -p build
./talec esempi/traiettoria.tale --obblighi build/traiettoria.smt2
grep -c 'Precondizione di passo' build/traiettoria.smt2
z3 -smt2 build/traiettoria.smt2
```

Il conteggio atteso è 32. Se la postcondizione si limita al vincolo
`risultato >= 0`, la verifica della seconda chiamata fallisce. Il
[caso di rifiuto](../prove/test_ripeti.py) mostra perché serve il limite
superiore. Il [predicato](lingua.md#dare-un-nome-a-una-proprietà) abbrevia la
formula. È il calcolo della funzione privata che deve soddisfarla.

## Che cosa vale per una sequenza?

Nell’[esempio delle cifre](sintassi.md#dal-singolo-carattere-alla-sequenza)
la proprietà `risultato >= -1 e risultato <= 9` riguarda ciascun elemento
in uscita. Con `per ogni` il lettore trasferisce il contratto della funzione privata
ai parametri pubblici, rispettandone l’ordine. La dimostrazione considera
un elemento o una coppia di elementi alla volta. Un controesempio riporta
i valori scalari dei parametri della funzione interessata. Il numero
di elementi, il trasporto dei byte e la conservazione dell’ordine nel
lotto richiedono [controlli distinti](catena.md).

## Una coppia che smentisce il calcolo

La funzione [massimo](../esempi/massimo.tale) accetta tutte le coppie di
interi a 64 bit con segno. Le prime due garanzie impongono che il risultato
sia almeno pari a ciascun ingresso. La terza impone che sia uno dei due.
Senza la terza, restituire sempre 9 223 372 036 854 775 807 sarebbe lecito.

Prova a invertire il confronto solo nel corpo, lasciando intatte le garanzie.

```sh
mkdir -p build
sed 's/se primo > secondo/se primo < secondo/' esempi/massimo.tale > build/invertito.tale
./talec build/invertito.tale --verifica
```

La prima garanzia fallisce alla riga 2. Per esempio, con `primo = 1` e
`secondo = 0` il ramo alternativo restituisce 0, che è minore di 1.
Il compilatore mostra entrambi i nomi e i valori trovati da Z3. Qualunque
coppia con `primo > secondo` dimostra lo stesso errore.

## Come ripetere una verifica

Esegui i comandi dalla radice del progetto. Per ogni esempio, confronta
il numero di risposte di Z3 con quello delle righe `(check-sat)` nel file.

```sh
mkdir -p build
./talec esempi/dispari.tale --obblighi build/dispari.smt2
z3 -smt2 build/dispari.smt2
```

Per [dispari](../esempi/dispari.tale) sono attese sei risposte `unsat`.
Le prime tre riguardano sicurezza della precondizione, testimone e sicurezza
del corpo. Seguono due passi di prova e una garanzia. Anche `massimo` produce
sei risposte. Dopo i primi tre controlli vengono le tre garanzie.
Per il testimone di `massimo` la seconda domanda fissa simultaneamente
i due valori prima di negare la precondizione.

Per `area` ripeti la verifica con questi comandi.

```sh
./talec esempi/area.tale --obblighi build/area.smt2
z3 -smt2 build/area.smt2
```

Attendi nove risposte `unsat`. Quattro riguardano `quadrato`,
cinque riguardano `area`, compresa la verifica del requisito alla chiamata.
Un comando `(reset)` separa i contesti delle funzioni.

Le funzioni indipendenti possono usare fino a quattro processi Z3 in parallelo,
entro il numero di processori logici rilevato. Le chiamate impongono l’ordine
fra gruppi. L’esportazione segue l’ordine delle dipendenze anche quando un
processo termina prima di un altro. Le righe `; Verifica CPU` di
`./talec esempi/area.tale --piano` mostrano i gruppi e il limite di
parallelismo per ciascuno.

Ciascuna domanda cerca una violazione. Il file riporta l’impronta SHA-256
del sorgente, le definizioni degli interi e dei valori logici e le formule
in ordine di prova. Per il testimone il risolutore cerca di smentire la
precondizione sul valore concreto trovato in precedenza. Per ogni lemma
il file verifica prima la negazione e poi aggiunge il lemma alle ipotesi.
Nel rieseguire il file, controlla **tutte** le risposte.

Una volta trovato il testimone, il compilatore invia insieme a Z3 le domande
di una funzione nello stesso ordine del file SMT-LIB. Per accettare la funzione
serve esattamente un `unsat` per domanda. Alla prima risposta `sat` il compilatore
cerca il controesempio con le sole ipotesi disponibili a quel punto.
Se la precondizione contiene operazioni aritmetiche, ne controlla la sicurezza
anche prima di cercare il testimone.

Il compilatore invoca Z3 attraverso il formato SMT-LIB, con cinque secondi
per invocazione. Un tempo scaduto, una risposta inconcludente o un errore
bloccano la produzione del file. Il risolutore può avere difficoltà con i
prodotti fra espressioni variabili. In quel caso si possono esplicitare
passi matematici più semplici.

## Quanto si estende la verifica

Il [lettore](../tale/modello.py) costruisce un albero tipato. La
[traduzione logica](../tale/dimostra.py) ricava dall’albero le domande
su interi matematici. Il [generatore](../tale/nativo.py) usa lo stesso
albero per costruire un eseguibile Mach-O. Un [secondo lettore](../tale/riscontro.py)
esamina i byte delle espressioni prima della firma. Controlla l’assegnazione
dei parametri ai registri, gli operandi, le costanti, i confronti, le
operazioni sulla pila e le destinazioni dei salti.
Le [prove di alterazione](../prove/test_riscontro.py) verificano che respinga
anche istruzioni valide per il processore ma incoerenti col sorgente.

Confronta il file di obblighi di `area` con il piano dello stesso sorgente.

```sh
mkdir -p build
./talec esempi/area.tale --piano > build/area-piano.smt2
z3 -smt2 build/area-piano.smt2
```

Qui si ottiene un solo `unsat`. Il [modello della chiamata](../tale/registri.py)
controlla il passaggio degli argomenti e il ripristino dello stato,
assumendo pila disponibile e celle salvate intatte al ritorno dal corpo.
Il risultato del corpo è arbitrario. La domanda «l’area è al massimo
10 000?» appartiene invece al file `area.smt2`. Per
[massimo](../esempi/massimo.tale) il piano contiene la
[prova locale del confronto e della scelta](../tale/macchina.py).
Con una firma pubblica composta, il piano include anche la prova della
disposizione dei dati sulla pila. Per ogni firma ammessa e ogni indice valido,
il modello controlla che i 32 byte della conversione restino separati dagli
ingressi e dalle uscite, che la base sia allineata a 16 byte e che la stampa
legga i campi nell’ordine di deposito. L’ipotesi è che la pila sia disponibile
e ogni espressione ripristini il puntatore. Il riscontro indipendente verifica
le istruzioni e gli scostamenti del singolo eseguibile.
Il comando `./talec esempi/esito.tale --piano | z3 -in -smt2` produce due
risposte `unsat`. La prima riguarda l’eseguibile decimale. Dopo il comando
`(reset)` la seconda dimostra che per ogni riga del blocco binario le aree di
lettura e scrittura restano separate, gli indici sono validi e il numero di
righe ancora da trattare diminuisce. Puoi cambiare anche la larghezza della
firma, per esempio con [lista](../esempi/lista.tale).
Le [prove sul riscontro](../prove/test_riscontro_composti.py) cambiano gli
indici nel modello e nei byte emessi.

Per una firma scalare senza coppie dirette e chiamate private, il piano può
contenere solo commenti e Z3 termina senza stampare risposte.

La verifica matematica riguarda la funzione descritta dall’albero.
Ci fidiamo della lettura del sorgente, della traduzione in formule e delle
risposte di Z3. I file SMT-LIB consentono di ripetere le domande e richiedono
ancora un risolutore. Il controllo strutturale del codice assume corretta
la propria interpretazione delle istruzioni e gli indirizzi forniti dal
generatore. L’ingresso, la stampa, il caricamento Mach-O, il sistema operativo
e la firma sono esterni alla dimostrazione. Le prove native coprono esempi
concreti di questi passaggi.
