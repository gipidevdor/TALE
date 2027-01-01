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

Per un programma, una stessa domanda SMT può comparire in più funzioni.
Siano `Q₁` e `Q₂` le sequenze di comandi complete tolte le sole righe di
commento prodotte dal compilatore. L’uguaglianza testuale implica per
induzione sui comandi uguaglianza di dichiarazioni, ipotesi attive e tesi
a ogni `check-sat`. Un modello valido è testimone per entrambe. Una risposta
`unsat` esclude esattamente lo stesso insieme di controesempi. Ciascun
richiedente verifica la cardinalità e il contenuto delle risposte e mantiene
le proprie righe diagnostiche. Un fallimento raggiunge anche chi attende.
Il dizionario delle richieste comuni vive per una sola dimostrazione.
All’uscita ogni funzione conserva tutti gli obblighi nel suo piano,
comprese le ripetizioni.

Con `--continuo` le verifiche parallele condividono una tabella privata del
processo. Il compilatore sincronizza le letture e gli aggiornamenti. La
chiave comprende l’intera domanda inviata a Z3. Dopo la chiusura regolare
del risolutore il compilatore registra solo risposte che contengono
esattamente un verdetto `sat` o `unsat` per ciascun controllo. I valori
ottenuti con `get-value` servono alla singola verifica. Se Z3 non restituisce
un modello leggibile entro i limiti di `Intero`, il compilatore blocca la firma
e scarta anche il precedente `sat` per quella domanda. Ogni chiamante
ricontrolla i verdetti. Per esempio, un dominio abitato richiede
`sat`, mentre la ricerca di un accesso fuori cornice deve dare `unsat`.
Un esito inconcluso richiede una nuova domanda. La tabella contiene al massimo
128 coppie di domanda e risposta. La somma delle loro lunghezze non può
superare 8 388 608 caratteri. Per fare spazio a una nuova voce il compilatore
rimuove prima le voci consultate meno di recente. Una domanda che da sola
supera la capienza passa comunque al risolutore. Le
[prove incrementali](../../prove/test_dimostrazioni.py) cambiano la cornice e
controllano che il risolutore riceva nuovamente il problema di memoria.

A ogni Invio il comando rilegge il sorgente e le dipendenze, ricostruisce
le espressioni e gli obblighi, genera e riscontra i byte, firma il nuovo
file e verifica la firma prima di pubblicarlo. Se la discesa fallisce, la
[prova del comando](../../prove/test_tale.py) controlla che resti disponibile
l’ultima immagine valida. Se si interrompe un canale, al successivo Invio
il compilatore riapre i canali e ricostruisce gli indici del lettore.
Una riga finale senza Invio lascia valido l’esito dell’ultimo tentativo.
La chiusura del processo elimina le risposte memorizzate.

Il riscontro ARM64 rilegge ogni istruzione prima del confronto fra formule.
Posizioni e parole in esadecimale rimangono nel piano. Per confronti diretti
i valori letti dai registri, i predicati, gli effetti attesi e quelli ottenuti
compaiono nella formula. Anche qui il riuso richiede formule identiche. Il controllo dei salti e dei confini resta puntuale.
Le [prove sul risolutore](../../prove/test_dimostrazioni.py) confrontano i piani
dei nuclei e ripetono una domanda dopo un contesto insoddisfacibile.

## Come si dimostra una scansione?

Per ogni richiesta il canale offre una vista immutabile lunga da 1 a 65 536
byte. Ogni byte appartiene a [0, 255]. Alla posizione `base` il byte coincide
con `primo`. Senza `accetta` la base vale zero. Il [traduttore](../../tale/dimostra.py) genera questi obblighi per la
[scansione](scansione.md#sommare-i-byte) dopo la prova delle funzioni private.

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

All’inizio le tre variabili sono zero. Il ciclo interno assicura
`b ≤ fine ≤ lunghezza`. Se `fine == b`, il ciclo esterno avanza di un byte
e lascia intatti `n` e `f`. Se `fine > b`, l’intervallo parte da `b`, che è almeno
`f`. La nuova base è `fine`. Il nucleo scrive quattro byte per un nome,
otto per un segno o un superamento decimale, sedici per un numero esatto
e zero per spazi e commenti. In tutti i casi scrive al massimo
`16 × (nuova_base - b)` byte. Ogni intervallo emesso aggiorna `f` alla fine
appena raggiunta. L’invariante è quindi conservato e la misura
`lunghezza - b` diminuisce strettamente. Per induzione il corpo rientra in
1 048 576 byte. Il limite copre anche un ciclo che produca un intero per
ciascun byte del documento. Il conteggio iniziale dispone di spazio proprio.

La parola `b + 65536 × (fine - 1)` ha resto `b` e quoziente `fine - 1` nella
divisione per 65 536. Entrambi appartengono a 0…65 535. Il resto è al massimo
il quoziente. Le coppie in ordine inverso codificano parole o marcatori.
Dopo 65 535 lo zero distingue un decimale, uno il superamento, i campi
da 2 a 4 096 le parole in coda e da 8 192 a 8 703 i segni.
Le [prove dell’invariante](../../prove/test_invariante.py) ripetono gli obblighi
e mostrano che scrivere 17 byte per un numero oppure codificare direttamente
la fine esclusiva rende falsa la dimostrazione. Il [riscontro](../../tale/riscontro.py)
verifica l’implementazione ARM64 prima della firma.

### Che cosa prova il lettore del compilatore?

[Avvio](../../compilatore/avvio.tale) distingue il segno e la prima cifra con
[`scorri`](../../compilatore/scorri.tale). Se `direzione == 0`, la scansione
parte da `base` con `prefisso == 0`. La clausola `accetta` ammette una cifra
ASCII oppure un byte che [`carattere`](../../compilatore/carattere.tale) riconosce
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
   larghezza. Le finestre da `i` in poi sono intatte. Un passo valido consuma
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
   base. A parità d’indice le fasi 1–3 avanzano verso la raccolta completa.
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
   stata così tentata. In `A` U+0305 U+0301 il primo segno resta separato e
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
nessun segno frapposto. Se il dizionario propone `p` per la coppia, il
contratto di [unicode](../../compilatore/unicode.tale) con memoria
`(a, 0, 0, lunghezza)` garantisce che l’emissione è −1 e la nuova base
è `p`. Sono gli stessi due effetti della ricerca seguita dalla fusione di
[componi](../../compilatore/componi.tale). La decomposizione di `p` consuma
esattamente le due foglie, perciò l’origine successiva è la fine esclusiva.
La vista conserva la classe della testa di `p` e completa tutti i byte
residui con 128. Una base già composta, una classe iniziale diversa da zero
o un segno ulteriore richiedono il controllo generale quando il tratto è
instabile. Le [prove differenziali](../../prove/test_equivalenza_unicode.py)
coprono anche i tratti ripetuti e l’indice del primo rifiuto.

### Come si ritrovano le posizioni nel file?

Per allineare la vista, `origini` ripete l’indice in byte di ciascuno
scalare originale tante volte quanti sono gli elementi della sua
decomposizione canonica completa. In coda aggiunge la fine esclusiva.
Per ogni scalare NFC da emettere si aumenta `passo` della lunghezza della
sua decomposizione. Se la mappa diretta ha altri livelli, il lettore ripete
`espandi` usando gli indici NFC come origini. Per riutilizzare i tratti di
pari larghezza passa a `allinea` le coordinate relative
`indice = 0` e `origine = max(0, origini[passo] - inizio)`. Sommando
`fine` a `inizio` si ottiene `max(inizio + 1, origini[passo])`. Ogni tratto
dispone così di almeno un byte per la testa. Gli scalari ASCII mantengono il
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
risorse sufficienti entro i limiti del nastro. Python prepara le celle,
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
prima di una diagnosi. Per esempio
`a` U+0315 U+0300 dà `à` U+0315. Il riordino conserva il numero di elementi
decomposti e ne cambia la provenienza. U+0F43 si espande in U+0F42 e U+0FB7.
Qui il confine fra le due teste cade dentro uno scalare UTF-8 del file.
Il lettore deve dare il nome U+0F42 e segnalare U+0FB7 in colonna 2.

### Come si contano righe e colonne?

Sul prefisso di `i` byte della vista siano `a` il numero di LF e `b` il numero
di teste dopo l'ultimo LF, o dall'inizio se manca LF. L'[invariante](../../tale/dimostra.py)
è `a ≥ 0`, `b ≥ 0`, `a + b ≤ i`, `riga = a + 1`, `colonna = b + 1`.
Alla partenza entrambi i conteggi sono zero. Il [passo in TALE](../../compilatore/avvio.tale)
sul byte 10 incrementa `a` e azzera `b`. Su 128…191 li conserva.
Ogni altra testa incrementa solo `b`. In ogni caso la somma cresce al più
di uno e la distanza dalla fine del tratto cala di uno. I tratti consecutivi
coprono il sorgente, inclusi spazi e commenti. Il CR di CRLF conta una
colonna prima dell'azzeramento dovuto a LF. Le due grafie di `à` hanno
una sola testa, anche se occupano rispettivamente due e tre byte.

Prima di un byte vale `i ≤ 65 535`, quindi i due contatori diminuiti di uno
stanno in due campi da 16 bit. Un segno seguito da cifre occupa almeno due
byte e consente di registrare anche la posizione della prima cifra. A fine
file i contatori possono raggiungere 65 537 e si emettono su 32 bit ciascuno.
Un record ordinario richiede al massimo 20 byte, quello con due posizioni
al massimo 24 per almeno due byte consumati. Dopo `i` byte sono quindi
sufficienti `20 * i` byte più 8 per la fine. Il [riscontro ARM64](../../tale/registri.py)
controlla gli indirizzi e la codifica. Le [prove](../../prove/test_coordinate.py)
confrontano le posizioni con quelle del lettore di avvio.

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
riduce `lunghezza - base`. Z3 controlla i campi del codice, la capienza del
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
garanzia. Le [prove sui legami](../../prove/test_legami.py) ripetono il controllo
anche con un legame nel ramo di un altro `se`.

## Quale contratto può usare chi chiama?

Nell’[esempio area](../../esempi/area.tale), `area` accetta misure da 0 a 100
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
Solo allora usa la garanzia della chiamata come ipotesi induttiva. La misura
è un’espressione matematica. Il programma esegue le operazioni del corpo
su interi con segno a 64 bit. Se sostituisci `origine - 1` con `origine`,
la [prova di terminazione](../../prove/test_ricorsione.py) fallisce anche se
la garanzia è impossibile. Se togli l’incremento della destinazione, la
funzione termina ma viola la garanzia.

In [consegna](../../esempi/consegna.tale) l’induzione segue i due versi del
percorso. Per entrare in `inoltra` il compilatore verifica che il caso attivo
sia ammesso e che il numero di passi sia calato. Per tornare in `consegna`
verifica il dominio del nuovo pacco e la sua misura. Solo dopo questi
controlli assegna al figlio un unico risultato arbitrario conforme al suo
contratto. L’indice e i dati di ogni alternativa appartengono allo stesso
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
e controlla il nuovo accumulatore. Dopo aver provato che n − 1 è naturale,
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
0 ≤ s < n e 0 ≤ d < n. La precondizione deve valere separatamente per
ciascun figlio, prima dell’uso del suo contratto. Con due risultati arbitrari
ammessi dai contratti, TALE controlla le espressioni del ramo, il rispetto
dei 64 bit, i lemmi e la garanzia del padre. Un risultato inventato o una
chiamata sul padre invalidano la [prova per induzione](../../prove/test_induzione_alberi.py).

La [riduzione](../../tale/memoria_alberi.py) termina anche su un ingresso
malformato finito. Con n rami dichiarati, r ancora da combinare e k celle
vive, la misura è 2r + n + 1 − k. Un terminale aumenta k di uno. Un ramo
consuma due celle e ne deposita una, quindi diminuisce sia k sia r. Entrambi
i passi diminuiscono la misura di uno. Ogni dato supplementare segue
obbligatoriamente il suo indice, poi il lettore torna alla verifica del
numero di celle. L’ingresso mancante o fuori forma porta all’uscita d’errore.

### Come si verifica un calcolo rimasto in sospeso?

Il verificatore dimostra prima la funzione scritta, compresi caso base,
discesa e garanzie. Poi deve provare che la forma scelta per ARM64 è
equivalente. In [somma](../../esempi/somma.tale), per ogni prefisso a che può
essere sommato all’esito, il nuovo corpo deve restituire a più quell’esito.
L’elemento neutro è 0 per somma e differenza, 1 per prodotto. Un calcolo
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
anche per valori che la pubblica esclude. Solo dopo aver provato entrambe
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
somma. Per `somma(n - 1, precedente + 1)` la somma dei due argomenti resta
costante. La misura del primo cala di uno e il secondo resta nel dominio.
Le [prove sugli argomenti](../../prove/test_induzione_ingresso.py) alterano anche
il secondo argomento lasciando intatta la discesa.

Ogni occorrenza riceve un risultato distinto. Per [tribonacci](../../esempi/tribonacci.tale)
servono tre verifiche di dominio e tre di discesa. I valori iniziali sono
0, 1 e 2. Il contratto dimostra inoltre la non negatività e un limite
superiore sul dominio da 0 a 10. Il confronto con la successione calcolata
in modo iterativo copre tutti gli undici ingressi.

La sola profondità cala al ritorno e cresce alla discesa. Per dimostrare
che l’intero ciclo termina prendi il massimo M di chiamate per passo nel
gruppo. Assegna a ogni ingresso di misura n il peso matematico
C(n) = (M + 1)^(n + 1). A una cornice assegna un’unità per il ritorno
in corso, più C(argomento) + 1 per ogni chiamata ancora da avviare.

Ogni figlio pesa al massimo C(n)/(M + 1). Alla discesa il peso del figlio
attivo e della cornice insieme è al massimo M × (C(n)/(M + 1) + 1).
Per n positivo questo totale è strettamente inferiore a C(n). A zero
la prova sul dominio esclude ogni discesa. Se tutte le visite vengono
saltate, ciascuna consuma solo il gettone della propria fase. Restano al
massimo M gettoni, meno delle M + 1 unità iniziali. Il caso terminale consegna
l’esito. Ogni ripresa consuma un’unità e l’ultimo ritorno elimina la
cornice. Il [modello delle cornici](../../tale/memoria_sospese.py) controlla
i passaggi con Z3. Il peso serve solo alla dimostrazione. Il numero di
visite può crescere esponenzialmente anche se lo spazio cresce linearmente.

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
la proprietà `risultato >= -1 e risultato <= 9` riguarda ciascun elemento
in uscita. Con `per ogni` il lettore trasferisce il contratto della funzione privata
ai parametri pubblici, rispettandone l’ordine. La dimostrazione considera
un elemento o una coppia di elementi alla volta. Un controesempio riporta
i valori scalari dei parametri della funzione interessata. Il numero
di elementi, il trasporto dei byte e la conservazione dell’ordine nel
lotto richiedono [controlli distinti](catena.md).

## Una coppia che smentisce il calcolo

La funzione [massimo](../../esempi/massimo.tale) accetta tutte le coppie di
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

Per [dispari](../../esempi/dispari.tale) sono attese sei risposte `unsat`.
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

Qui si ottiene un solo `unsat`. Il [modello della chiamata](../../tale/registri.py)
controlla il passaggio degli argomenti e il ripristino dello stato,
assumendo pila disponibile e celle salvate intatte al ritorno dal corpo.
Il risultato del corpo è arbitrario. La domanda «l’area è al massimo
10 000?» appartiene invece al file `area.smt2`. Per
[massimo](../../esempi/massimo.tale) il piano contiene la
[prova locale del confronto e della scelta](../../tale/macchina.py).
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

La verifica matematica riguarda la funzione descritta dall’albero.
Ci fidiamo della lettura del sorgente, della traduzione in formule e delle
risposte di Z3. I file SMT-LIB consentono di ripetere le domande e richiedono
ancora un risolutore. Il controllo strutturale del codice assume corretta
la propria interpretazione delle istruzioni e gli indirizzi forniti dal
generatore. L’ingresso, la stampa, il caricamento Mach-O, il sistema operativo
e la firma sono esterni alla dimostrazione. Le prove native coprono esempi
concreti di questi passaggi.
