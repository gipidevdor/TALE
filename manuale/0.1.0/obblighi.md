<!-- SPDX-License-Identifier: Apache-2.0 -->

# Che cosa prova TALE?

Dopo la [verifica di una funzione](verifica.md#seguire-una-funzione-passo-per-passo),
puoi ricostruire gli obblighi del compilatore. Parti da un controesempio,
poi segui le ipotesi disponibili nelle chiamate, nei cicli e nelle scansioni.
Per distinguere la prova sul sorgente dai controlli sull’eseguibile leggi
[quanto si estende la verifica](#quanto-si-estende-la-verifica).
Per ricontrollare una derivazione senza Z3 consulta le
[regole del nucleo](prove.md).

I comandi di questo capitolo si eseguono dalla radice del progetto.

Nella [funzione a gradini](../../esempi/gradino.tale) la clausola

```tale frammento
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

Confronta il messaggio con la [diagnosi per la stessa soglia](verifica.md#costruire-un-controesempio-piccolo).
Perché compare proprio 5? Per raggiungere il ramo modificato serve
`indice >= 5`. Per smentire la prima alternativa della clausola serve invece
`indice < 6`. L’unico intero nell’intersezione è 5. Su quel dato `gradino`
restituisce 7, quindi risulta falsa anche la seconda alternativa.

Ora riparti dal sorgente originale e sostituisci 12 con 11 nell’ultimo
ramo. Tutte le garanzie restano vere perché per gli indici da 18 a 120
il contratto ammette qualsiasi intero da 1 a 12. Per imporre il valore 12
su tutto l’intervallo aggiungi `garantisce { indice < 18 o risultato == 12 }`.
La [guida allo sviluppo](sviluppo.md#in-tre-minuti-cambia-una-promessa)
mostra come ripetere l’esperimento.

## Un obbligo alla volta

Per i [programmi eseguibili](specifica.md#valori-e-rappresentazioni-nella-0-1-0) poniamo $I=I_{64}$,
il dominio di `Intero64` nella specifica. Per l’intero matematico `Intero`
si prende $I=\mathbb Z$. Con basi diverse si usa il prodotto dei domini e si
controlla ogni operazione nella [sua base](algebra.md). Per una funzione
con $k$ parametri interi, $x\in I^k$ indica la tupla dei loro valori. Chiamiamo
$P$ la precondizione, $F$ il calcolo e $G$ ciascuna garanzia. Il
[dominio della funzione](specifica.md#significato-di-una-chiamata) è
$D=\{x\in I^k\mid P(x)\}$. Congiungi prima gli intervalli dei parametri
nell’ordine della firma, poi le clausole `richiede` nell’ordine scritto.
Quando mancano sia gli intervalli di ingresso sia le clausole `richiede`,
$P$ è sempre vera.

Per una funzione con parametri e risultato interi, senza chiamate né ricorsione,
segui questo ordine.

1. Per ogni ingresso $x\in I^k$, la valutazione di $P(x)$ è sicura. Il programma deve poter
   decidere se ammettere anche un ingresso che poi rifiuterà.
2. Esiste almeno un ingresso $x$ per cui $P(x)$ è vera. Il verificatore trova un
   testimone concreto e ne ricontrolla l’appartenenza al dominio.
3. Per ogni ingresso $x\in D$, ogni operazione aritmetica raggiunta nel corpo
   $F(x)$ ha un valore in $I$. Il controllo comprende i risultati intermedi.
4. Sotto le stesse ipotesi, ogni clausola `dimostra { … }` viene provata.
   Solo a quel punto la proprietà diventa disponibile per il passo successivo.
   Un passo falso blocca la compilazione anche quando la garanzia finale è vera.
5. Per ciascuna garanzia, compreso l’eventuale intervallo di ritorno, si
   esclude un ingresso $x\in D$ per cui $G(x,F(x))$ sia falsa. Per violare
   `garantisce { A o B }` devono essere false entrambe le alternative.
   Ogni garanzia vale sull’intero dominio.

Ad esempio, per verificare il prodotto di due interi in un ramo eseguito
sotto la condizione $C$, il verificatore cerca un ingresso che soddisfi
$P(x)\land C(x)\land (a(x)\times b(x)\notin I)$. Un controesempio basta a rifiutare
il programma. Lo stesso controllo vale per la somma, la differenza e la
negazione. I rami di `se` hanno condizioni opposte. Il secondo operando
di `e` e di `implica` si valuta solo quando il primo è vero, quello di `o`
solo quando il primo è falso.

Consideriamo la funzione seguente con aritmetica limitata.
La firma esclude il massimo di `Intero64` prima dell’addizione. Fra gli undici dati
che superano il primo filtro, dieci soddisfano anche la clausola esplicita.

```tale
pubblica funzione limita(n: Intero da 0 a 10) restituisce Intero da 0 a 9
    richiede { n + 1 <= 10 }
{ n }
```

Togli soltanto `da 0 a 10`. La diagnosi indica il superamento dei 64 bit
nella precondizione con `n = 9223372036854775807`. Il compilatore deve
poter decidere in sicurezza anche il rifiuto di quel dato.

Le garanzie, le misure di discesa e i passi di dimostrazione usano interi
matematici. Se la macchina usa la misura anche per riservare spazio,
il compilatore deve giustificare il calcolo effettivo della [riserva](#come-si-verifica-un-calcolo-rimasto-in-sospeso).
Nel [modulo](../../esempi/modulo.tale) i quadrati possono quindi superare il
massimo rappresentabile. L’eseguibile calcola soltanto il valore assoluto.
La precondizione esclude −2⁶³, il solo intero della macchina il cui opposto
positivo non è rappresentabile.

### Quando due controlli possono condividere una risposta?

Ogni nucleo di avvio ha un processo Z3 dedicato, anche quando contiene
una sola funzione come [precedenza](../../compilatore/precedenza.tale).
Quando genera un eseguibile per una funzione isolata senza scansione o
ricorsione sospesa, il compilatore usa lo stesso processo per le domande
sul dominio e per gli obblighi. Con `--continuo` lo avvia alla prima domanda
che richiede un nuovo calcolo. Le catene mantengono il proprio verificatore.

In ciascuna sessione il compilatore invia `reset` prima di ogni testo,
comprese le domande sul dominio. Così ogni dichiarazione e ipotesi proviene
dalla domanda corrente.

Un solo lettore attende il delimitatore di fine e controlla ogni esito.
Una chiusura prematura, una risposta inconclusa, un errore o il superamento
del limite di cinque secondi impediscono la firma. Il limite vale per
l’intero nucleo di avvio. Per la funzione isolata del programma utente
vale per ciascuna domanda e per la chiusura del processo. Le dipendenze
si dimostrano nello stesso ordine del percorso a processi separati.

Due funzioni dello stesso programma possono porre la stessa domanda SMT.
Chiama `Q₁` e `Q₂` le due sequenze complete di comandi dopo aver tolto le
sole righe di commento prodotte dal compilatore. Se i testi coincidono, a ogni
`check-sat` coincidono le dichiarazioni, le ipotesi attive e la proprietà da
controllare. Lo si dimostra per induzione sui comandi. Le due domande partono
dallo stesso contesto vuoto e ogni comando lo modifica nello stesso modo.

Un modello valido per la prima domanda vale quindi anche per la seconda.
Una risposta `unsat` esclude esattamente lo stesso insieme di controesempi.
Per ogni funzione il compilatore controlla il numero e il contenuto delle
risposte e conserva i riferimenti alle righe del sorgente. Se il controllo
fallisce, ricevono l’errore anche le funzioni che ne attendono l’esito.

La tabella delle domande comuni vale per una sola dimostrazione.
Nel piano di ogni funzione restano tutti gli obblighi, anche quelli ripetuti.

Con `--continuo` il compilatore può riutilizzare alcuni verdetti anche dopo
una modifica del sorgente. Le verifiche parallele condividono una tabella
privata del processo. Il compilatore sincronizza le letture e gli aggiornamenti
e usa come chiave l’intera domanda inviata a Z3.

Dopo la chiusura regolare del risolutore il compilatore salva una risposta
soltanto se contiene esattamente un verdetto `sat` o `unsat` per ogni controllo.
I dati ottenuti con `get-value` servono alla singola verifica. Se Z3 non fornisce
un modello leggibile con valori nel dominio dei parametri, il compilatore
impedisce la firma e scarta anche il precedente `sat` per quella domanda.

Ogni chiamante ricontrolla i verdetti in base alla proprietà che vuole provare.
Per stabilire che il dominio contiene almeno un ingresso serve `sat`.
Per escludere un accesso fuori cornice serve `unsat`. Se la risposta resta
inconclusa, occorre sottoporre di nuovo la domanda al risolutore.

La tabella contiene al massimo 128 coppie di domanda e risposta, per un totale
di 8 388 608 caratteri. Per fare spazio a una nuova voce il compilatore elimina
prima quelle che non consulta da più tempo. Una domanda più grande dell’intera
tabella passa comunque al risolutore. Le
[prove incrementali](../../prove/test_dimostrazioni.py) cambiano la cornice e
controllano che il risolutore riceva nuovamente il problema di memoria.

A ogni Invio il comando rilegge il sorgente e le dipendenze, ricostruisce le
espressioni e gli obblighi, genera e controlla i byte. Prima di pubblicare il
nuovo file lo firma e verifica la firma.

Per esempio, se la misura di una chiamata ricorsiva smette di diminuire,
la verifica fallisce.
La [prova del comando](../../prove/test_tale.py) controlla che in questo caso resti
disponibile l’ultima immagine valida. Se si interrompe un canale, al successivo
Invio il compilatore riapre i canali e ricostruisce gli indici del lettore.
Una riga finale senza Invio lascia valido l’esito dell’ultimo tentativo.
La chiusura del processo elimina le risposte memorizzate.

Il riscontro ARM64 rilegge ogni istruzione prima di confrontare le formule.
Il piano conserva sia le posizioni sia le parole in esadecimale. Nei confronti
diretti la formula contiene i valori letti dai registri, i predicati, gli
effetti attesi e quelli osservati.

Anche qui il riuso richiede formule identiche. Il riscontro controlla comunque
i salti e i confini di ogni singolo programma. Le
[prove sul risolutore](../../prove/test_dimostrazioni.py) confrontano i piani dei
nuclei e ripetono una domanda dopo un contesto insoddisfacibile.

## Come si dimostra una scansione?

Per ogni richiesta il canale offre una vista immutabile che contiene da 1 a
65 536 byte. Ogni byte assume un valore fra 0 e 255. Il byte alla posizione
`base` coincide con `primo`. In assenza di `accetta` la base vale zero.

Dopo aver verificato le funzioni private il [traduttore](../../tale/dimostra.py)
genera quattro gruppi di obblighi per la [scansione](scansione.md#sommare-i-byte).

1. Prova la sicurezza delle inizializzazioni e verifica `conserva` per ogni
   lunghezza, base e primo byte ammessi. Soltanto dopo può assumere la proprietà
   su un indice e un prefisso arbitrari.
2. A ogni visita prova che la misura resta non negativa e che si può valutare
   la guardia in sicurezza. Quando la guardia è vera, prima di leggere il byte
   deve essere dimostrata la condizione `base <= indice e indice < lunghezza`.
   Basta un solo ingresso che consenta di uscire dalla vista per bloccare la
   compilazione.
3. Per un byte arbitrario il traduttore verifica che sia sicuro calcolare
   `accetta`, se presente. Se il ciclo accetta il byte, verifica i requisiti
   delle chiamate e la sicurezza del passo. Le clausole `dimostra` usano
   l’indice prima dell’incremento e il nuovo prefisso `successivo`. Il traduttore
   prova infine che l’indice può aumentare di uno, che il nuovo stato conserva
   l’invariante e che la misura diminuisce.
4. Se la guardia è falsa o il ciclo rifiuta il byte, il traduttore verifica
   le espressioni di uscita e la garanzia nello stato corrente. Con `accetta`
   dimostra `base <= indice e indice <= lunghezza` per entrambe le cause
   di arresto. Solo il rifiuto del byte rende vero `fermato`.

Un esito inconcluso o il superamento del tempo disponibile impediscono la firma.

La prova procede per induzione. Le formule usano gli interi matematici per
la specifica. Le operazioni eseguite richiedono anche la prova sui 64 bit.
La [somma dei byte](../../prove/test_invariante.py) e il [lettore decimale](../../compilatore/avvio.tale)
usano invarianti diversi. Sostituire `indice < lunghezza` con
`indice <= lunghezza` nella somma rende possibile una lettura dopo l’ultimo byte.

### Quanto spazio può occupare la risposta?

Per le scansioni con `accetta`, il [generatore di obblighi](../../tale/dimostra.py)
dimostra anche l’invariante del [blocco](scansione.md#risposta-per-intervalli).
Siano `b` la base da leggere, `n` i byte già scritti nel corpo della risposta
e `f` la fine esclusiva dell’ultimo intervallo emesso. Prima di ogni lettura
valgono insieme

```text
0 ≤ f ≤ b ≤ lunghezza
0 ≤ n ≤ 16 × b
```

All’inizio le tre variabili valgono zero. Il ciclo interno assicura
`b ≤ fine ≤ lunghezza`. Per controllare il passo esterno distingui due casi.

- Se `fine == b`, il ciclo interno non ha consumato byte. Il ciclo esterno
  avanza di un byte e lascia invariati `n` e `f`.
- Se `fine > b`, l’intervallo comincia da `b`, che vale almeno `f`. La nuova
  base è `fine`. Il nucleo scrive quattro byte per un nome, otto per un segno
  o un valore decimale fuori dai limiti, sedici per un numero esatto e zero per
  spazi e commenti. Se emette un intervallo, aggiorna `f` alla fine appena
  raggiunta.

In entrambi i casi il nucleo scrive al massimo
`16 × (nuova_base - b)` byte. Quindi conserva l’invariante e riduce
strettamente la misura `lunghezza - b`. Per induzione il corpo occupa al massimo
16 × 65 536 = 1 048 576 byte. Lo spazio basta anche se ogni byte del documento
produce un intero. Il campo iniziale che indica il numero di byte del corpo
ha uno spazio riservato a parte.

Dividi la parola `b + 65536 × (fine - 1)` per 65 536. Il resto è `b`, il quoziente
è `fine - 1`. I due valori sono compresi fra 0 e 65 535. Per un intervallo che
contiene almeno un byte il resto è al più uguale al quoziente.

Questa disuguaglianza lascia libere le coppie in ordine inverso. Il lettore
le usa per distinguere parole e marcatori. Quando il primo campo vale 65 535,
osserva il secondo. Lo zero indica un decimale, uno il superamento del limite,
i valori da 2 a 4 096 le parole in coda e quelli da 8 192 a 8 703 i segni.

Le [prove dell’invariante](../../prove/test_invariante.py) ripetono gli obblighi.
Prova a riservare 17 byte per un numero o a codificare direttamente la fine
esclusiva. Nel primo caso il corpo può superare la riserva. Nel secondo,
la fine esclusiva 65 536 non entra nei 16 bit del campo. Entrambe le modifiche
invalidano la prova. Il [riscontro](../../tale/riscontro.py) verifica le
istruzioni ARM64 prima della firma.

### Che cosa prova il lettore del compilatore?

[Avvio](../../compilatore/avvio.tale) distingue il segno e la prima cifra con
[`scorri`](../../compilatore/scorri.tale). Se `direzione == 0`, la scansione
parte da `base` con `prefisso == 0`. La clausola `accetta` ammette una cifra
ASCII oppure un byte che [`carattere`](../../compilatore/carattere.tale) riconosce
alla distanza `indice - base`. Il primo byte ha già escluso le cifre ASCII
in questo ramo.

Ogni passo conserva il prefisso nullo. La garanzia lega
`stato == 3` a `direzione == 0 e indice > base` e in quel caso impone
`risultato == base`. La garanzia dimostra anche
`fermato == (indice < lunghezza)` quando il nome riesce. La misura
`lunghezza - indice` cala di uno per ogni byte ammesso. Per induzione il
tratto fra `base` e `indice` contiene solo il primo byte valido e le
continuazioni ammesse. Il primo rifiuto lascia l’indice sul separatore,
quindi l’indice di uscita è la fine esclusiva del nome.

Il contratto di `carattere` classifica un byte alla volta. Ammette le lettere
ASCII e i byte di testa UTF-8 da 194 a 244. Dopo la prima posizione ammette
anche il trattino basso, la classe 245 e i byte da 128 a 191.

### Come si collega la vista Unicode al testo NFC?

Se si scrive `citta` seguita da U+0300 e da `)`, la parentesi comincia al
byte 7 e in colonna 6. In `città)` la parentesi è al byte 6, sempre in
colonna 6. Gli indici in byte partono da zero nel sorgente UTF-8.
Le colonne partono da uno e contano gli scalari dopo la composizione in NFC.

Il [passo Unicode in TALE](../../compilatore/unicode.tale) riceve in lotti le
proprietà di ogni scalare. `decompone` sceglie la mappa canonica e scarta
le espansioni di compatibilità. Così `ſe` conserva la lettera iniziale e resta
distinto da `se`. La chiave −1 distingue una base di classe combinante zero
dai segni, che hanno come chiave la classe stessa. Prima il lettore Python
usava queste chiavi per permutare i segni e chiedeva una decisione per
ogni coppia. Ora quattro funzioni TALE scelgono la prossima cella da leggere
e quella da aggiornare sul [nastro](canali.md#come-si-controlla-un-nastro).

### Quale proprietà si conserva fra i passi?

1. **[Decodifica UTF-8](../../compilatore/utf8.tale).** Per un documento da 1 a
   65 536 byte separiamo i tratti di soli byte alti in corrispondenza
   delle sequenze ASCII massimali. Un byte ASCII può iniziare uno scalare
   e non può proseguirlo. Perciò il valore di un tratto e il suo primo
   rifiuto dipendono solo dai suoi byte. Una coda troncata incontra uno
   zero oppure la fine del nastro, che la respingono sulla stessa testa.

   Il ponte consegna a TALE la prima occorrenza di ogni tratto distinto,
   nell’ordine del file, con uno zero fra due tratti. Questi zeri sono gli
   unici U+0000 decodificabili dal nastro, perché la grafia sovralunga è
   vietata e i NUL del file appartengono alla parte ASCII conservata.

   Per induzione sui tratti originali, ricopiare ogni esito nella sua sede
   ricostruisce il medesimo prefisso. Il primo errore appartiene sempre
   alla prima occorrenza del suo tratto. L’indice originale è la somma
   delle lunghezze delle parti precedenti più lo scarto dall’ultimo zero
   escluso, o dall’inizio. Il nastro occupa al massimo i byte del file.

   La cella `i` contiene una finestra di al massimo quattro byte del flusso
   compresso da `i`. La lunghezza residua esclude il riempimento finale.
   Prima di ogni lettura, il prefisso che precede `i` è una sequenza completa
   di scalari nella codifica più breve. Ogni testa visitata contiene codice e
   larghezza. Le finestre da `i` in poi sono intatte.

   Un passo valido consuma
   da uno a quattro byte, quindi diminuisce `lunghezza − i`. Al primo errore
   il passo scrive codice −1 e larghezza zero e si ferma sulla testa invalida.
   Il lettore segnala quel byte anche per una sequenza troncata, sovralunga
   o che codifica un surrogato o un valore sopra U+10FFFF. Un documento
   interamente ASCII passa direttamente alla scansione.

2. **[Espansione canonica](../../compilatore/espandi.tale).** Per ogni blocco di
   al massimo 16 384 scalari, l’intestazione precede gli ingressi, la riserva
   di quattro uscite per ingresso e la mappa dei rimandi. In ogni istante,
   concatenando le foglie già scritte, l’espansione del termine corrente,
   quelle dei termini in pila dalla cima al fondo e quelle degli ingressi
   ancora da aprire, si ottiene l’espansione completa nell’ordine originale.

   Ogni foglia conserva il byte iniziale del suo scalare. Un rimando binario
   accantona il termine destro e visita il sinistro. Una foglia passa nella
   riserva. Diminuisce il numero di visite ancora da compiere nell’insieme
   degli alberi sviluppati, contando anche le riprese dei termini destri.

   Si assume la mappa canonica aciclica. Per Hangul una sillaba con coda
   si riduce a sillaba senza coda e consonante finale, poi a lettere.
   Un rimando fuori intervallo, una quinta voce in attesa o una riserva
   esaurita producono −1 nell’intestazione. Il lettore riunisce i blocchi
   prima dell’ordinamento.

3. **[Ordine stabile](../../compilatore/ordina.tale).** Il nastro contiene
   un’intestazione, fino a 100 000 elementi e una lista per ognuna delle
   256 classi.

   Il suffisso chiuso è in ordine canonico. Nel gruppo aperto ogni elemento
   raccolto compare una sola volta nella lista della sua classe. Percorrere
   gli indici a ritroso e inserire in testa conserva l’ordine originale
   a parità di classe. Una base o l’indice 1 chiude il gruppo, anche se il
   testo inizia con soli segni. Dalla classe massima a zero si antepone ogni
   lista al suffisso e si svuota la sua intestazione. Nessun segno supera la
   base.

   A parità d’indice le fasi 1–3 avanzano verso la raccolta completa.
   Nelle fasi 4–5 diminuisce la classe oppure si passa da 4 a 5. Alla fine
   del gruppo l’indice diminuisce o si entra nella fase finale 6. Quindi
   decresce in ordine lessicografico la terna `(indice, classe residua, 6 − fase)`
   se si assegna alla raccolta iniziale la classe residua fittizia 256.

4. **[Composizione](../../compilatore/componi.tale).** Prima di ogni nuovo
   scalare, decomponendo l’uscita e riordinandola stabilmente si recupera
   il prefisso visitato della lista ordinata. Le basi precedenti sono chiuse.
   `posizione` indica l’unica base ancora modificabile, oppure zero quando
   manca. `ultima` è la classe dell’ultimo scalare rimasto separato, inizialmente
   zero. Uno scalare emesso conserva il proprio codice più uno nel campo `d`,
   così zero indica un assorbimento anche in presenza di U+0000. L’emissione
   aggiorna `ultima` e sposta la base solo con classe zero.

   Con una base disponibile si cerca la coppia se `ultima` è zero o è
   strettamente minore della classe corrente. Una fusione ammessa riscrive
   la base, conserva `ultima` e lascia intatti i collegamenti. Riordinando
   l’espansione della nuova base si recupera la sequenza precedente, perché
   tutti i segni scavalcati hanno classe inferiore. Ogni coppia libera è
   stata così tentata.

   In `A` U+0305 U+0301 il primo segno resta separato e
   blocca l’accento acuto, perché entrambi hanno classe 230. In `A` U+030A
   U+0301 la prima fusione lascia libera la seconda e si ottiene `Ǻ`.
   Anche due basi adiacenti di classe zero possono fondersi. U+1100 e
   U+1161 danno `가`, che con U+11A8 dà `각`.

   La misura principale conta gli elementi ancora da consumare nella lista.
   L’intestazione, la lista e il dizionario occupano insieme al massimo
   131 072 celle. Dal nodo `j` il confronto fra coppie porta al figlio
   `2 × j` o `2 × j + 1` se presente. Diminuisce quindi il numero
   di indici ancora disponibili. Dopo un insuccesso (`nodo = −1`) si emette
   senza ripetere la ricerca. Dopo una fusione (`nodo = −2`) si passa al
   successore dello scalare assorbito. In entrambi i casi cala la misura
   principale.

Il [lettore](../../tale/unicode.py) include nel tratto non ASCII l’eventuale
scalare ASCII immediatamente precedente, che può fare da base. Ogni ASCII
ha classe zero e nessuna coppia ammessa ha un secondo termine ASCII.
Il lettore conserva direttamente i tratti di sole basi stabili, atomiche
oppure ricomponibili dai due termini atomici, escludendo ogni possibile
secondo termine. Salta anche l’espansione degli scalari già atomici e il
riordino delle sequenze già ordinate.

### Quando basta un passo per due scalari?

Siano `a` e `b` due foglie canoniche con classe di `a` uguale a zero.
L’espansione è l’identità. Una sola classe dopo la base è già in ordine.
Dopo la prima emissione il nastro ha base `a`, classe precedente zero e
nessun segno frapposto.

Se il dizionario propone `p` per la coppia, il
contratto di [unicode](../../compilatore/unicode.tale) con memoria
`(a, 0, 0, lunghezza)` garantisce che l’emissione è −1 e la nuova base
è `p`. Sono gli stessi due effetti della ricerca seguita dalla fusione di
[componi](../../compilatore/componi.tale). La decomposizione di `p` consuma
esattamente le due foglie, perciò l’origine successiva è la fine esclusiva.
La vista conserva la classe della testa di `p` e completa tutti i byte
residui con 128.

Una base già composta, una classe iniziale diversa da zero
o un segno ulteriore richiedono il controllo generale quando il tratto è
instabile. Le [prove differenziali](../../prove/test_equivalenza_unicode.py)
coprono anche i tratti ripetuti e l’indice del primo rifiuto.

### Come si ritrovano le posizioni nel file?

Per allineare la vista, `origini` ripete l’indice in byte di ciascuno
scalare originale tante volte quanti sono gli elementi della sua
decomposizione canonica completa. In coda aggiunge la fine esclusiva.
Per ogni scalare NFC da emettere si aumenta `passo` della lunghezza della
sua decomposizione. Se la mappa diretta ha altri livelli, il lettore ripete
`espandi` usando gli indici NFC come origini.

Per riutilizzare i tratti di
pari larghezza passa a `allinea` le coordinate relative
`indice = 0` e `origine = max(0, origini[passo] - inizio)`. Sommando
`fine` a `inizio` si ottiene `max(inizio + 1, origini[passo])`. Ogni tratto
dispone così di almeno un byte per la testa.

Gli scalari ASCII mantengono il
proprio codice. Gli altri ricevono 245 per una cifra decimale, 193 per
uno spazio, 194 per un altro alfanumerico e 192 negli altri casi. Ogni
byte restante del tratto vale 128. Alla fine la vista deve occupare
esattamente i byte del documento.

### Che cosa controlla Z3?

Z3 verifica il contratto di un passo per tutti i dati e gli stati ammessi.
Le [prove delle trasformazioni](../../prove/test_trasformazioni_nastro.py)
controllano anche gli obblighi del codice ARM64. Se si ripete la stessa
classe invece di passare a `classe − 1` si perde il progresso di `prosegui`.
Se si sostituisce `<` con `<=` nel controllo di `ultima` in `considera`,
si ammette una ricerca bloccata. Entrambe le modifiche devono dare un
controesempio.

Per ripetere il controllo del passo in lotti esegui
`./talec compilatore/unicode.tale --verifica`. In una copia sostituisci
nel corpo `memoria.ultima < dato.classe` con `memoria.ultima <= dato.classe`.
La garanzia su `emesso` respinge la fusione che formerebbe `Á` oltre il
primo segno. In un’altra copia sostituisci `indice + 1` con `indice + 2`
nel corpo di `allinea`. All’indice 65 535 il risultato può diventare 65 537
e superare il limite del contratto.

Le proprietà del prefisso e le misure sopra descritte sono argomenti per
induzione sul documento. I contratti locali coprono singole transizioni.
Per estenderli a tutto il ciclo si assumono finestre fedeli, mappe complete
e acicliche, classi corrette, liste ben formate, dizionario ordinato e
risorse sufficienti entro i limiti del nastro.

Python prepara le celle,
fornisce le proprietà Unicode, costruisce il dizionario per i possibili
secondi termini, sceglie i tratti e le scorciatoie e raccoglie i risultati.
Il lettore controlla che la lista visiti esattamente il numero previsto di
elementi prima di terminare. L’esattezza delle tabelle, la costruzione
degli ingressi e l’ordine delle chiamate restano ipotesi della prova locale.

Per controllare la [tabella delle coppie](../../tale/coppie_unicode.py) esegui
`python3 -B strumenti/coppie_unicode.py --verifica`. Il [generatore](../../strumenti/coppie_unicode.py)
ricompone in NFC ogni decomposizione canonica diretta a due termini e
conserva la coppia se restituisce lo scalare di partenza. Con Unicode 13.0.0
risultano 941 coppie in 191 intervalli, oltre alle regole Hangul. Per rigenerare
gli intervalli con una nuova versione usa `--scrivi`. Al primo uso con dati
Unicode più recenti, il lettore ricava le esclusioni interrogando
`is_normalized` sul singolo scalare candidato e conserva le coppie per il processo.

Le [prove Unicode](../../prove/test_unicode.py) confrontano il testo composto
con `unicodedata.normalize("NFC", testo)` e la vista con la proiezione Python
conservata soltanto fra le prove. Il confronto copre le 11 172 sillabe Hangul.
Le [prove del ciclo](../../prove/test_ciclo_nfc.py) verificano stabilità,
blocchi e riapertura del canale. Le [prove UTF-8](../../prove/test_utf8.py)
controllano anche gli arresti. Le prove confrontano le parole emesse
prima di una diagnosi.

Per esempio
`a` U+0315 U+0300 dà `à` U+0315. Il riordino conserva il numero di elementi
decomposti e ne cambia la provenienza. U+0F43 si espande in U+0F42 e U+0FB7.
Qui il confine fra le due teste cade dentro uno scalare UTF-8 del file.
Il lettore deve dare il nome U+0F42 e segnalare U+0FB7 in colonna 2.

### Come si contano righe e colonne?

Considera i primi `i` byte della vista. Chiama `a` il numero di LF già incontrati
e `b` il numero di byte iniziali di scalare dopo l’ultimo LF. Se manca LF,
conta dall’inizio. L’[invariante](../../tale/dimostra.py) lega le due quantità
alla posizione del carattere successivo.

All’inizio `a` e `b` valgono zero. Dopo ogni passo valgono `a ≥ 0`, `b ≥ 0`,
`a + b ≤ i`, `riga = a + 1` e `colonna = b + 1`. Per ricostruire il
[passo in TALE](../../compilatore/avvio.tale) distingui tre casi.

- Il byte 10, cioè LF, incrementa `a` e azzera `b`.
- I byte da 128 a 191 proseguono uno scalare già iniziato. Entrambi i contatori
  restano invariati.
- Ogni altro byte iniziale di scalare incrementa soltanto `b`.

La somma cresce al massimo di uno e la distanza dalla fine del tratto cala di
uno. I tratti consecutivi coprono il sorgente, compresi spazi e commenti. In
CRLF, CR occupa una colonna prima che LF riporti il contatore a uno. Le due
grafie di `à` hanno una sola testa dopo la normalizzazione, anche se in origine
occupano rispettivamente due e tre byte.

Prima di leggere un byte vale `i ≤ 65 535`. Sottraendo uno a riga e colonna
ottieni quindi due valori rappresentabili in 16 bit ciascuno. Un segno seguito
da una cifra occupa almeno due byte. Puoi registrare anche la posizione della
prima cifra. Al termine di un documento composto da 65 536 LF la riga raggiunge
65 537. I due contatori finali occupano quindi 32 bit ciascuno.

Un record ordinario occupa al massimo 20 byte. Un record con due posizioni ne
occupa al massimo 24 e consuma almeno due byte di ingresso. Nel secondo caso,
per ciascun byte consumato spendi al massimo 24 ÷ 2 = 12 byte. In entrambi i
casi, dopo `i` byte bastano `20 * i` byte di risposta più gli 8 byte finali.
Il [riscontro ARM64](../../tale/registri.py) controlla indirizzi e codifica.
Le [prove](../../prove/test_coordinate.py) confrontano le posizioni con quelle
del lettore di avvio.

### Come si dimostra il confine di spazi, commenti e confronti?

La [classificazione](../../compilatore/separa.tale) decide la direzione dal
primo byte. Per le direzioni da 3 in avanti l’indice ha già superato la
base e il prefisso numerico rimane zero. Alla testa del ciclo tutti i byte
del tratto consumato appartengono alla stessa unità. Il primo byte rifiutato
rimane disponibile per il passo esterno.

- In direzione 3 il primo byte è uno spazio. Ciascun passo ammette un'altra
  spaziatura con la stessa classificazione. La fine del tratto è il primo
  byte di classe diversa o la lunghezza della vista.
- In direzione 4 il primo byte è `!`, `<`, `=` o `>`. L’unico avanzamento
  consentito legge `=` alla distanza uno. L’indice resta entro `base + 2`.
- In direzione 5 l’unico byte consumato all’ingresso è `/`. Alla distanza
  uno occorre un’altra barra. Dalla distanza due sono ammessi esattamente
  i byte diversi da LF. In assenza della seconda barra esce un segno
  singolo, altrimenti il tratto viene scartato per intero. Il cambio di
  riga può ancora essere letto dal passo seguente.
- In direzione 6 il singolo byte chiude subito il tratto. L’uscita conserva
  anche i caratteri illeciti per una diagnosi nella posizione originale.

L’[invariante di avvio](../../compilatore/avvio.tale) fissa la classe e limita
l’indice. La relazione `dimostra` controlla ogni byte consumato. Per induzione
sulla differenza `indice - base` si ottengono i quattro casi. Sia il rifiuto
sia la fine della vista preservano il prefisso. Ogni passo interno riduce
`lunghezza - indice`. Anche quando la risposta è vuota il passo esterno
riduce `lunghezza - base`.

Z3 controlla i campi del codice, la capienza del
blocco e la distinzione dai marcatori delle parole e dei numeri. Le [varianti
errate](../../prove/test_separazione.py) sostituiscono LF con CR, ammettono una
barra seguita da spazio, estendono i confronti e ammettono segni tra gli spazi.

### Quando il codice identifica esattamente la parola?

Per ogni prefisso `p` del [dizionario](../../compilatore/avvio.tale) vale
l’equivalenza seguente. Lo stato dell’automa è quello di `p` se e solo se
i byte consumati coincidono con `p`. All’ingresso il tratto è vuoto e il
registro vale 255. Per ogni prefisso non vuoto `p·b` esiste un solo arco
entrante, dal padre `p` col byte `b`. Il [riscontro](../../tale/riscontro.py)
ricostruisce questi archi dalle grafie e conta le celle diverse da zero
per escludere ogni altro arco. Lo zero rimane zero per qualsiasi byte.

La [prova del passo](../../tale/dimostra.py) rappresenta il vuoto con 1 e
l’aggiunta di un byte `b` a una sequenza di valore `v` con `256 × v + b`.
Questi interi matematici esistono solo nella prova. Z3 controlla che nessuna
estensione valga 1. Per l’unicità di quoziente e resto, raggiungere il figlio
equivale ad avere consumato il padre e accettato proprio l’ultimo byte del
figlio. Se il byte è rifiutato, stato e sequenza restano fermi. Per induzione
l’equivalenza vale a ogni indice, anche a fine documento.

Quando lo stato della scansione è 3, Z3 controlla anche che l’indice iniziale
sia `base`. Solo gli stati da uno al numero di parole sono terminali. Il
codice restituito individua quindi proprio il tratto `[base, indice)`.
La [codifica](scansione.md#risposta-per-intervalli) usa quattro byte e conserva
origine e codice per ogni posizione ammessa. Le due metà sono in ordine
inverso e la coppia differisce da `65535, 0`. La capienza del blocco resta
quella dimostrata sopra. Le [prove](../../prove/test_invariante.py) cambiano
la guardia dell’arco, la larghezza e i due campi per ottenere controesempi.

### Come si distinguono separatore e fine della vista?

Il programma di prova [`NOME`](../../prove/test_invariante.py) riconosce una lettera ASCII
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

Nel frammento scalare puro il lettore sostituisce l’espressione di `sia`
nel punto in cui compare il nome. Mantieni l’identità dei nomi e la base
delle operazioni stabilita prima dell’uso. Se la chiamata scrive attraverso
una vista, vale l’[ordine dei comandi](semantica.md#quando-avviene-una-scrittura-dentro-un-legame). Salva questo esempio in `build/riduci.tale`.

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
garanzia. Le [prove sui legami](../../prove/test_legami.py) ripetono il controllo
anche con un legame nel ramo di un altro `se`.

## Quale contratto può usare chi chiama?

Nell’[esempio area](../../esempi/area.tale), `area` accetta misure da 0 a 100
e restituisce `quadrato(misura)`. Il verificatore prova prima `quadrato` su
tutto il suo dominio, da 0 a 3037000499. Poi dimostra che la misura ammessa
da `area` soddisfa il requisito di `quadrato`. Se la chiamata è in un ramo,
l’obbligo vale solo quando si entra in quel ramo.

Per una chiamata scalare ordinaria il verificatore introduce un valore del tipo
di ritorno. Nelle garanzie dichiarate sostituisce i parametri con i valori degli argomenti
effettivi già calcolati e assegna a `risultato` il nome nuovo del ritorno.
Applica la stessa sostituzione agli estremi di ritorno della firma.
Per esempio, per `quadrato(misura + 1)` devi giustificare `misura + 1` nella
base del corpo prima di usare la promessa $z=(\mathrm{misura}+1)^2$ in
aritmetica matematica. Se `misura` vale $2^{63}-1$ nella grafia eseguibile,
fallisce già il passaggio dell’argomento. La formula del quadrato in
$\mathbb Z$ ha ancora un significato.
I passi `dimostra` restano a disposizione della sola funzione che li ha provati.

Con misura 2 la garanzia originale impone l’uguaglianza $r=2\times 2$.
La [seconda modifica dell’esempio](sintassi.md#una-chiamata-con-contratto)
lascia soltanto $r\ge 0$. Scrivi allora l’obbligo del chiamante. Devi escludere
un valore $r$ tale che $r\ge 0$ e $r>10000$. Il valore 10 001 soddisfa entrambi
i vincoli. È sufficiente a respingere la prova anche se il corpo restituisce 4.
Il controesempio riporta la misura. Ricostruisci i risultati ammessi dal
contratto per capire che cosa manca.

Prima di usare il contratto di una funzione, il verificatore controlla
anche la sicurezza aritmetica degli argomenti. Le
[prove sulle chiamate](../../prove/test_chiamate_prove.py) mostrano il caso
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
campo. Le [prove sulle firme pubbliche](../../prove/test_pubblici.py)
controllano entrambi i fallimenti.

### Quando si può aggiungere un nodo?

Nella [lista](../../esempi/lista.tale) ogni ramo `Nodo` usa due parole e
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
l’indice 1. Le [prove della capienza](../../prove/test_ricorsivi.py) escludono
che il compilatore accetti il nono nodo perdendo quell’indice. Controllano
anche che un ramo non eseguito non impedisca di restituire la lista intatta.

## Perché una chiamata ricorsiva termina?

In [trasferisci](../../esempi/trasferisci.tale) la misura è il parametro `origine`.
Per ogni ingresso ammesso il verificatore prova che la misura è non negativa.
Sul percorso di ogni chiamata verifica i calcoli intermedi, la precondizione
sui nuovi parametri e la discesa stretta della misura fra interi naturali.
Solo allora usa la garanzia della chiamata come ipotesi induttiva.

La misura è un’espressione matematica. Il programma esegue le operazioni del corpo
su interi con segno a 64 bit. Se sostituisci `origine - 1` con `origine`,
la [prova di terminazione](../../prove/test_ricorsione.py) fallisce anche se
la garanzia è impossibile. Se togli l’incremento della destinazione, la
funzione termina ma viola la garanzia.

In [consegna](../../esempi/consegna.tale) l’induzione segue i due versi del
percorso. Per entrare in `inoltra` il compilatore verifica che il caso attivo
sia ammesso e che il numero di passi sia calato. Per tornare in `consegna`
verifica il dominio del nuovo pacco e la sua misura. Solo dopo questi
controlli assegna al figlio un unico risultato arbitrario conforme al suo
contratto.

L’indice e i dati di ogni alternativa appartengono allo stesso
valore. La prova copre anche i campi inattivi e le parole che il padre ignora.
Le [prove di induzione](../../prove/test_induzione_composti.py) alterano un solo
campo o una sola direzione del ciclo.

In [turni](../../esempi/turni.tale) il compilatore usa un’ipotesi induttiva
per ciascuno dei tre richiami del passo. L’ordine delle visite segue la posizione nel sorgente.
La prima produce i due campi di `ieri`, la seconda l’indice e il dato di
`oggi`, la terza i due campi di `prima`. Il compilatore dimostra dominio,
calcoli a 64 bit e discesa per ciascuna visita. Per il ritorno da `presenza`
a `turni` serve una quarta prova di discesa. I valori già prodotti restano
validi quando cambia la funzione da eseguire.

In [gradini](../../esempi/gradini.tale) il primo richiamo restituisce un valore
arbitrario conforme al contratto per `n - 1`. Il suo livello è quindi
`n - 1`. Per entrare nel secondo richiamo il livello deve essere diverso da
zero. Si deduce `n >= 2` e dunque `0 <= prima.livello - 1 < n`. Invertendo
il confronto con zero compare un controesempio a `n = 1`. Passando invece
`prima.livello + 1` la misura resta uguale a quella del padre.

Il compilatore [ricostruisce i percorsi](../../tale/modello.py) dalle parole del
corpo e, per ogni visita, confronta con Z3 la condizione del sorgente e quella
del piano. Dimostra l’uguaglianza degli argomenti sul percorso attivo e verifica
le operazioni effettivamente eseguite. Solo a quel punto usa la garanzia del
figlio sotto la stessa condizione. Le [prove di induzione](../../prove/test_induzione_percorsi.py)
includono la lettura anticipata di una parola e l’inversione di una guardia.

Una guardia ricorsiva deve giustificare la propria discesa con i soli
dati già disponibili. Le garanzie di quel richiamo diventano utilizzabili
nei rami che lo hanno eseguito. Anche la visita nel caso base richiede
una misura strettamente minore. Le [prove sulle guardie](../../prove/test_induzione_guardie.py)
invertono il corto circuito a zero e sopprimono una visita che restituisce
zero. Il secondo errore conserva il risultato ma cambia il percorso.

La terminazione segue dalla discesa di una misura naturale su ciascun arco
e dal numero finito di richiami per visita. Il [modello della pila](../../tale/memoria_sospese.py)
controlla anche il passaggio da un fratello al successivo. A ogni ritorno
la fase avanza o la cornice si chiude. Una parola scelta arbitrariamente
fra gli esiti già depositati deve restare identica dopo la copia successiva.
Il [riscontro ARM64](../../prove/test_riscontro_ricorsivi_composti.py) altera
gli spostamenti di copia e le [prove native](../../prove/test_fratelli_nativi.py)
leggono i campi in ordine inverso rispetto alla discesa.

Il lotto ricorsivo esegue un processo per riga e pubblica gli esiti solo dopo
l’ultima riga valida. Con `./talec esempi/consegna.tale --piano | z3 -in -smt2`
le due risposte `unsat` riguardano il canale decimale e la memoria delle
[chiamate sospese](permessi.md#quanto-spazio-occupa-la-ricorsione). Il riscontro confronta le istruzioni ARM64
con la firma di ciascuna ripresa.

Per [conta](../../esempi/conta.tale) la misura è il numero di nodi rimasti.
Con zero nodi il risultato deve rispettare il contratto senza leggere una
testa. Con n positivo il verificatore considera una testa arbitraria a 64 bit
e controlla il nuovo accumulatore.

Dopo aver provato che n − 1 è naturale,
strettamente minore di n e ammesso dalla precondizione insieme al nuovo
accumulatore, può applicare la garanzia a quella coda. Dimostra infine la
garanzia sul dato iniziale per i due casi. La [prova induttiva](../../tale/catene.py)
vale per ogni lunghezza rappresentabile. Il numero di nodi delle prove native
serve a controllare la traduzione.

```sh
./talec esempi/conta.tale --obblighi /tmp/conta.smt2
z3 /tmp/conta.smt2
./talec esempi/conta.tale --piano | z3 -in -smt2
```

Serve un `unsat` per ogni `check-sat`. Gli obblighi riguardano il sorgente.
Il piano aggiunge i controlli sulla [memoria della variante](permessi.md#quanto-spazio-occupa-la-ricorsione).
Una risposta inconclusa blocca la firma.

### Come si usano i risultati dei due figli?

Per [cardinalità](../../esempi/cardinalità.tale), ogni albero è vuoto oppure
ha una radice con due figli propri. Nel primo caso il compilatore controlla
la garanzia con misura zero. Nell’altro genera due misure naturali distinte
come simboli, anche quando valgono entrambe zero. Se il padre ha n nodi
interni e i figli ne hanno s e d, allora n = 1 + s + d. Da qui Z3 dimostra
0 ≤ s < n e 0 ≤ d < n.

La precondizione deve valere separatamente per
ciascun figlio, prima dell’uso del suo contratto. Con due risultati arbitrari
ammessi dai contratti, TALE controlla le espressioni del ramo, il rispetto
dei 64 bit, i lemmi e la garanzia del padre. Un risultato inventato o una
chiamata sul padre invalidano la [prova per induzione](../../prove/test_induzione_alberi.py).

La [riduzione](../../tale/memoria_alberi.py) termina anche quando l’ingresso
è malformato, se la lettura restituisce ogni volta un dato, la fine o un
errore in tempo finito. Indica con n il numero di rami dichiarati, con r quelli che devi
ancora combinare e con k il numero di celle vive. Considera la misura
2r + n + 1 − k e calcola di quanto cambia dopo ogni operazione.

- Una foglia occupa una cella in più. k aumenta di uno e la misura cala di uno.
- Per comporre un ramo il lettore consuma due celle e ne deposita una.
  r e k calano entrambi di uno. La variazione totale è quindi −2 + 1 = −1.

Prima di impegnare un ramo servono $r>0$ e $k\ge2$. Per una foglia si
richiede $k\le n$ prima del deposito. Restano quindi $r\ge0$ e $k\le n+1$,
da cui la misura è sempre non negativa. Se si raggiunge lo zero si ha
$r=0$ e $k=n+1$. Un prefisso malformato può contenere troppe foglie, per esempio due
foglie seguite da un ramo e poi da un’altra foglia per $n=1$. Alla fine
$r=0$ e $k=2$. La riga è respinta perché restano due alberi.
Su una riga valida $r=0$ e $k=1$, quindi alla fine la misura vale $n$.
La dimostrazione esclude una successione infinita di passi riusciti.
Le verifiche di formato decidono poi se il calcolo possa restituire un dato.

Ogni dato aggiuntivo segue necessariamente il suo indice, poi il lettore
controlla di nuovo il numero di celle. Un dato mancante o di forma errata
porta all’uscita di errore.

### Come si verifica un calcolo rimasto in sospeso?

Il verificatore dimostra prima la funzione scritta, compresi caso base,
discesa e garanzie. Poi deve provare che la forma scelta per ARM64 è
equivalente. In [somma](../../esempi/somma.tale), per ogni prefisso a che può
essere sommato all’esito, il nuovo corpo deve restituire a più quell’esito.
Per la somma si parte da 0 e per il prodotto da 1.
Per una differenza `richiamo - t` si parte da 0 e si aggiorna il prefisso
additivo con $a-t$. Infatti $a+(r-t)=(a-t)+r$ sugli interi.
Questa dimostrazione presuppone che le operazioni eseguite su ciascun lato
rispettino i limiti. Se il richiamo è a destra, come in $t-r$, la stessa
trasformazione cambierebbe il segno del suo contributo. Con $a=0,t=3,r=1$
darebbe $-2$ al posto di 2. Un calcolo
originario che rientra nei 64 bit può traboccare dopo un riordinamento.
La [prova sull’accumulatore](../../prove/test_ricorsione_espressioni.py) lo intercetta.

In [fibonacci](../../esempi/fibonacci.tale) il corpo richiede due visite.
Per n = 1 la seconda scenderebbe a −1. Sostituire `n <= 1` con `n == 0`
viola il dominio. Per ogni richiamo il compilatore dimostra che la guardia
e l’argomento della forma abbassata coincidono con quelli di partenza.
Verifica poi il valore ripreso, mantenendo distinti i due risultati.
Il contratto dell’esempio impone i casi iniziali, la non negatività e un
limite superiore nel dominio da 0 a 15. Il corpo definisce la successione.

In [andata](../../esempi/andata.tale) i contratti si dimostrano insieme,
per induzione sul parametro. A zero ciascuna funzione deve soddisfare la sua
garanzia senza usare quella dell’altra. A n positivo, `andata` dimostra
che n − 1 appartiene al dominio di `ritorno` e che 0 ≤ n − 1 < n.
Solo allora può usare il risultato −(n − 1) per concludere 1 − (−(n − 1)) = n.

Il verso inverso richiede una prova distinta. Un errore in un solo membro
blocca l’intero gruppo. Il [controllo di induzione](../../prove/test_induzione_gruppi.py)
altera anche la destinazione di una chiamata a parità di argomento.

In [bilancio](../../esempi/bilancio.tale) si dimostrano insieme due contratti
con firme diverse. Da cinque parametri si passa a due. Il compilatore prova
che il netto è compreso fra 0 e 1000 e che `0 ≤ periodi - 1 < periodi`.
Al ritorno verso la firma a cinque parametri sostituisce
`(restanti - 1, 0, importo, 0, 0)` nei requisiti e nella misura di `bilancio`.
Con `restanti` al posto di `restanti - 1` basta un solo periodo residuo
per smentire la discesa stretta.

In [percorso](../../esempi/percorso.tale) la prova induttiva comprende solo
`andata` e `ritorno`. Il compilatore controlla ciascuna sul suo intero dominio,
anche per valori che la funzione pubblica esclude. Solo dopo aver provato entrambe
verifica che `percorso` possa chiamare `andata` e dedurre la propria garanzia
dal contratto della privata. Ammettere −1 nella pubblica produce il
[controesempio](../../prove/test_induzione_ingresso.py) `passi = -1`. La misura
può restare identica nel passaggio iniziale perché il gruppo non torna alla pubblica.

In [segmento](../../esempi/segmento.tale) la misura sul padre è fine − inizio.
Nel ramo in cui gli estremi sono diversi, la precondizione implica inizio < fine.
La misura del figlio è fine − (inizio + 1). È non negativa e strettamente
minore della precedente. In [cammino](../../esempi/cammino.tale) il salto dipende
dalla distanza residua. Il contratto deve dimostrare che il salto è positivo
e non supera tale distanza. Un salto di due anche sull’ultima unità violerebbe
il dominio della funzione privata.

Il compilatore verifica sulla radice ogni operazione a 64 bit che calcola la
misura usata per la riserva. Per una delega usa gli argomenti effettivi dopo
il controllo della precondizione pubblica. Sui discendenti confronta le misure
come interi matematici. La discesa già provata giustifica il riuso della riserva.
Le [prove di induzione](../../prove/test_induzione_misure.py) coprono anche funzioni
reciproche che misurano il progresso su parametri diversi. Il [riscontro](../../prove/test_riscontro_misure.py)
rifiuta un limite calcolato sul primo parametro quando la misura è una differenza.

Per [intervallo](../../esempi/intervallo.tale) la precondizione pubblica
implica che n = fine − inizio + 1 è positivo e che il secondo argomento
p = inizio − 1 soddisfa 0 ≤ p ≤ 1 000 000 − n. Infatti p + n = fine.
Il verificatore controlla ogni operazione a 64 bit anche se una successiva
sottrazione riporterebbe il valore finale entro i limiti. Poi verifica il
dominio della privata e usa il suo contratto per dedurre la formula della
somma.

Per `somma(n - 1, precedente + 1)` la somma dei due argomenti resta
costante. La misura del primo cala di uno e il secondo resta nel dominio.
Le [prove sugli argomenti](../../prove/test_induzione_ingresso.py) alterano anche
il secondo argomento lasciando intatta la discesa.

Ogni occorrenza raggiunta riceve un nome distinto per il risultato.
Questo lascia aperta l’eventualità che due risultati siano uguali. Per [tribonacci](../../esempi/tribonacci.tale)
servono tre verifiche di dominio e tre di discesa. I valori iniziali sono
0, 1 e 2. Il contratto dimostra inoltre la non negatività e un limite
superiore sul dominio da 0 a 10. Il confronto con la successione calcolata
in modo iterativo copre tutti gli undici ingressi.

La profondità cresce a ogni discesa e cala a ogni ritorno. Per dimostrare la
terminazione contiamo anche il lavoro in attesa. Considera un gruppo in cui
il numero di chiamate possibili per passo è al più $m\ge1$. Alla visita con
misura $n$ assegna il peso matematico $w(n)=(m+1)^{n+1}$. Il peso di una
cornice sospesa è un’unità per la ripresa e $w(d)+1$ per ogni ulteriore
chiamata in attesa di misura $d$. Se gli argomenti di un fratello dipendono
da un risultato ancora ignoto, prenota il peso massimo $w(n-1)+1$.
Il totale è la somma dei pesi di tutte le cornici e della visita attiva.
Per le visite ancora condizionate conta il credito prenotato fino alla
decisione della guardia. Per una visita già esclusa basta una sola unità.

**Discesa.** Con $n>0$, il primo figlio pesa al massimo $w(n-1)$.
Aggiungi una ripresa e al più $m-1$ chiamate future. Chiamiamo $p$ il peso
del nuovo tratto di pila. Vale

$$
p\le m(w(n-1)+1)<w(n)
$$

perché $w(n)-m(w(n-1)+1)=w(n-1)-m\ge1$. Per $m=2$ e $n=1$ il peso
scende da 9 ad al più 8. Le cornici esterne conservano il loro contributo.

**Ripresa.** Avviare il figlio seguente di misura $d$ sostituisce il credito
$w(d)+1$ col peso $w(d)$ del figlio attivo. Se il credito era una stima per
eccesso, il calo può essere maggiore. Saltare una visita esclusa dalla guardia
consuma il relativo credito. L’ultimo ritorno consuma l’unità di ripresa.
A misura zero la stretta discesa fra naturali esclude ogni figlio eseguito.
Le guardie a misura zero si risolvono senza discese. Il modello conta
direttamente i gettoni dei figli scartati.
Se il piano elenca anche $m$ visite poi escluse dalla guardia, per ciascuna
conta un solo gettone, senza alcun $w(d)$. Anche il totale di $m$ gettoni
è minore del peso iniziale $w(0)=m+1$.
Un caso base che restituisce subito il risultato consuma il peso
della visita attiva. In questo conteggio astratto raggruppiamo i passi
locali fino alla prossima discesa o al prossimo ritorno.
Fra questi passaggi il corpo residuo è un’espressione finita senza altre
chiamate. Per induzione sul peso ogni visita termina oppure raggiunge
un errore di risorse disciplinato dal canale.

Il [modello delle cornici](../../tale/memoria_sospese.py) controlla con Z3 i singoli
passaggi. Il peso serve soltanto alla dimostrazione. Il numero di visite può
crescere esponenzialmente anche se lo spazio cresce linearmente.

## Quando un passo si può ripetere?

In [traiettoria](../../esempi/traiettoria.tale) il predicato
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
[caso di rifiuto](../../prove/test_ripeti.py) mostra perché serve il limite
superiore. Il [predicato](contratti.md#dare-un-nome-a-una-condizione) abbrevia la
formula. È il calcolo della funzione privata che deve soddisfarla.

## Che cosa vale per una sequenza?

Nell’[esempio delle cifre](sintassi.md#dal-singolo-carattere-alla-sequenza)
la proprietà `risultato >= -1 e risultato <= 9` vale per ciascun elemento
prodotto. Con `per ogni` il lettore applica il contratto della funzione privata
ai parametri pubblici nell’ordine della firma.

La prova riguarda un elemento alla volta oppure una coppia di elementi quando
ci sono due colonne. Per questo il controesempio riporta i valori scalari dei
parametri della funzione interessata. Per stabilire quanti elementi viaggiano
nel lotto, come si trasferiscono i byte e se l’ordine delle righe resta intatto
servono [controlli distinti](catena.md).

## Una coppia che smentisce il calcolo

Riparti da [massimo](../../esempi/massimo.tale) con le sue
[tre garanzie](sintassi.md#perché-servono-tre-garanzie). Fra tutti gli interi
a 64 bit con segno, 9 223 372 036 854 775 807 è l’unico risultato costante
che soddisfa le prime due su ogni coppia. La terza lo esclude appena entrambi
gli ingressi sono inferiori. Ora lascia fisse le tre clausole e inverti il
confronto nel corpo.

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

Allinea le sei risposte di [dispari](../../esempi/dispari.tale) alle
[sei domande](verifica.md#ripetere-le-domande-smt-lib). Anche `massimo` produce
sei risposte `unsat`. Che cosa cambia? Dopo i primi tre controlli trovi
tre garanzie al posto dei due lemmi e della garanzia di `dispari`. Nella
seconda domanda, quella del testimone, il compilatore fissa entrambi i valori
della coppia prima di negare la precondizione.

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

Il compilatore comunica con Z3 in formato SMT-LIB. Ogni invocazione separata
ha un limite di cinque secondi. Nelle [sessioni con più domande](#quando-due-controlli-possono-condividere-una-risposta)
il limite dipende dal tipo di programma. Un tempo scaduto, una risposta inconclusa o un errore
bloccano la produzione del file. Il risolutore può avere difficoltà con i
prodotti fra espressioni variabili. In quel caso si possono esplicitare
passi matematici più semplici.

## Quanto si estende la verifica

Il [lettore](../../tale/modello.py) costruisce un albero tipato. La
[traduzione logica](../../tale/dimostra.py) ricava dall’albero le domande
su interi matematici. Il [generatore](../../tale/nativo.py) usa lo stesso
albero per costruire un eseguibile Mach-O. Un [secondo lettore](../../tale/riscontro.py)
esamina i byte delle espressioni prima della firma. Controlla l’assegnazione
dei parametri ai registri, gli operandi, le costanti, i confronti, le
operazioni sulla pila e le destinazioni dei salti.
Le [prove di alterazione](../../prove/test_riscontro.py) verificano che respinga
anche istruzioni valide per il processore ma incoerenti col sorgente.

Confronta il file di obblighi di `area` con il piano dello stesso sorgente.

```sh
mkdir -p build
./talec esempi/area.tale --piano > build/area-piano.smt2
z3 -smt2 build/area-piano.smt2
```

Per `area` Z3 risponde una sola volta `unsat`. Il
[modello della chiamata](../../tale/registri.py) controlla il passaggio degli
argomenti e il ripristino dello stato. Presuppone che ci sia spazio sulla pila
e che le celle salvate restino intatte fino al ritorno dal corpo. Il modello
lascia libero il valore restituito dal corpo.

Per verificare se l’area sia al massimo 10 000 devi quindi consultare
`area.smt2`. Per [massimo](../../esempi/massimo.tale) il piano contiene anche
la [prova locale del confronto e della scelta](../../tale/macchina.py).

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
firma, per esempio con [lista](../../esempi/lista.tale).

Le [prove sul riscontro](../../prove/test_riscontro_composti.py) cambiano gli
indici nel modello e nei byte emessi.

Per una firma scalare senza coppie dirette e chiamate private, il piano può
contenere solo commenti e Z3 termina senza stampare risposte.

La prova matematica riguarda la funzione rappresentata dall’albero tipato.
La sua validità dipende dalla correttezza con cui il lettore ha ricostruito il
programma, il traduttore ha formulato le domande e Z3 ha risposto. I file
SMT-LIB permettono di ripetere le domande con un risolutore.

Il controllo strutturale del codice si basa sulla propria interpretazione
delle istruzioni e sugli indirizzi forniti dal generatore. La dimostrazione
lascia aperti la lettura dei dati, la stampa, il caricamento Mach-O, il
comportamento del sistema operativo e la firma. Le prove native esercitano
questi passaggi su esempi concreti.
