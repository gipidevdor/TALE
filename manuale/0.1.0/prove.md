<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dalla promessa alla prova controllabile

La [guida alla verifica](verifica.md#ricontrollare-una-derivazione-con-il-nucleo)
mostra come eseguire il controllo. Qui seguiamo una derivazione passo per
passo e vediamo quale modifica basta a invalidarla. Per ripetere gli esempi
esegui i comandi dalla radice del progetto.

Per le prove sui limiti fissiamo il dominio [Intero64](algebra.md).
Nei profili del nucleo `Intero` è la [grafia dei sorgenti eseguibili](specifica.md#valori-e-rappresentazioni-nella-0-1-0)
per questa base. Per esempio, quando una prova usa il massimo di `Intero`
il limite è $2^{63}-1$.
Le identità usate nelle derivazioni sono uguaglianze fra interi matematici.

In [area](../../esempi/area.tale) servono due prove. La funzione privata
`quadrato` deve soddisfare il proprio contratto per tutto il dominio
dichiarato. La funzione pubblica `area` deve dimostrare la
[validità della chiamata](obblighi.md#quale-contratto-può-usare-chi-chiama)
per ogni misura che ammette in ingresso.

In [area](../../esempi/area.tale) `talec` usa il contratto della funzione
privata dopo averla verificata con Z3. In un [ciclo di chiamate](ricorsione.md)
l’ipotesi induttiva si usa soltanto dopo aver provato la discesa e il dominio
su ciascun richiamo.
Puoi ripetere i [controlli attuali](obblighi.md) passando il file SMT-LIB
a un risolutore di cui ti fidi. Per `quadrato`, `dispari`, `massimo`, `area`,
`scegli` e [restanti](#controllare-le-inclusioni-senza-z3) puoi anche
ricontrollare la derivazione con il nucleo Python senza avviare Z3.

Le sezioni fino agli interi raffinati descrivono i profili disponibili.
La [proposta sui tipi dipendenti](#un-nucleo-per-i-tipi-dipendenti) presenta
le regole in progetto per i tipi, le risorse e i controlli sulle dipendenze.

## Quali controlli puoi ripetere oggi?

| Domanda | Comando dalla radice | Evidenza |
| --- | --- | --- |
| Ogni chiamata rispetta il contratto di `quadrato` e la funzione pubblica mantiene la promessa? | `./talec esempi/area.tale --obblighi build/area.smt2` dopo `mkdir -p build` | [Nove risposte](obblighi.md#come-ripetere-una-verifica) sul programma tipato |
| Il passaggio degli argomenti e il ritorno preservano lo stato previsto? | `./talec esempi/area.tale --piano` | Un modello della [convenzione privata](../../tale/registri.py) con ipotesi sulla pila e sul corpo chiamato |
| Il confronto seguito dalla scelta restituisce il parametro atteso? | `./talec esempi/massimo.tale --piano` | Un confronto fra la [semantica delle istruzioni riconosciute](../../tale/macchina.py) e l’espressione del sorgente |

Negli obblighi sul sorgente gli interi matematici permettono di rilevare
anche un risultato intermedio fuori dai limiti. Nei piani le sequenze di bit
rappresentano registri e indicatori della macchina. Nei tre esempi ogni
`check-sat` cerca di smentire una proprietà, perciò attendi `unsat`.
Leggi sempre la formula e le ipotesi. Se cambia il traduttore, la stessa
risposta può riguardare una proprietà diversa.

### Che cosa si dimostra per un tipo composto?

In [lettura](../../esempi/lettura.tale) il controllo dei tipi impone che
`Intervallo` abbia entrambi i campi e che `esamina` tratti sia `Valore`
sia `Vuoto`. Il compilatore specializza `identità[T]` per `Intero`.
Il risolutore verifica il contratto di questa istanza e la garanzia di
`lettura` su tutti i codici interi a 64 bit. Puoi ripetere il controllo.

```sh
mkdir -p build
./talec esempi/lettura.tale --obblighi build/lettura.smt2
z3 -smt2 build/lettura.smt2
```

Le undici risposte sono `unsat`. Sostituendo `-1` con `0` nel solo ramo
`Vuoto`, il codice 47 smentisce la seconda garanzia. Anche altri ingressi
possono comparire nel controesempio.

Per rappresentare una variante il compilatore conserva l’indice del caso e i
dati di tutti i casi. L’indice deve scegliere un caso dichiarato. I campi
inattivi devono valere zero o falso. All’ingresso pubblico l’eseguibile
controlla questi vincoli. Per una chiamata privata li dimostra il chiamante.
Due valori dello stesso tipo sono uguali quando tutte le componenti
coincidono, indice compreso.

Quando la funzione restituisce un valore composto, il compilatore verifica
insieme i campi prodotti dal corpo, la validità della rappresentazione e le
garanzie sull’intero valore. Nelle [prove delle firme pubbliche](../../prove/test_pubblici.py)
la garanzia di una copia generica diventa `garantisce { vero }`. A quel punto
il chiamante perde l’unica informazione che gli permetteva di dimostrare che
la copia conserva il valore. Le [prove sui tipi](../../prove/test_tipi.py)
includono una garanzia falsa sul dato di una variante e una precondizione
troppo stretta su un campo.

La prova copre le specializzazioni concrete verificate. La sua validità
dipende anche dalla correttezza con cui il compilatore traduce il tipo
composto in espressioni scalari.

## Quanto può valere il quadrato?

Per verificare [quadrato](../../esempi/quadrato.tale) su tutti gli ingressi
ammessi, esegui dalla radice

```sh
python3 -B -m tale.nucleo esempi/quadrato.tale esempi/quadrato.prova
```

Il nucleo ricontrolla la [derivazione](../../esempi/quadrato.prova) secondo
le [regole di `aritmetica 1`](#le-regole-di-aritmetica-1). Moltiplicando
gli estremi dell’intervallo ottiene un massimo di 9 223 372 030 926 249 001.
Il prodotto rientra nei 64 bit con segno e le due garanzie valgono per tutto
il dominio. Con un ingresso in più basta [un controesempio](risolutore.md#la-prima-domanda-che-deve-risolvere)
per smentire la sicurezza del calcolo.

### Quando posso usare la regola del quadrato?

Se il dominio si estende da −3 037 000 499 a 3 037 000 499, i quattro
prodotti fra gli estremi includono anche un valore negativo. Per provare
la prima garanzia, cambia il limite inferiore nel sorgente e nella riga
`dominio` della derivazione. Sostituisci la riga `calcolo` con

```text
quadrato lato lato * : 0 9223372030926249001
```

Il nucleo confronta i coefficienti dei due fattori. Se coincidono, a ogni
ingresso i fattori assumono lo stesso valore. Il loro prodotto è quindi
un quadrato e il suo minimo è almeno zero. Quando il prodotto degli intervalli
ammette valori negativi, la riga `quadrato` permette di alzare a zero il
limite inferiore. Il limite superiore resta il massimo dei quattro prodotti.
La riga `calcolo` conserva la regola generale.

Prova ora `lato * (0 - lato)`. Sul dominio simmetrico i due fattori hanno
lo stesso intervallo, ma il coefficiente di `lato` vale 1 nel primo e −1
nel secondo. Il nucleo respinge il passo `quadrato`. Con lato 1 il prodotto
vale infatti −1.

## Come ricontrollare la somma dei dispari senza Z3

Dalla radice del progetto esegui con Python 3.9 o successivo

```sh
python3 -B -m tale.nucleo esempi/dispari.tale esempi/dispari.prova
```

Il [nucleo aritmetico](../../tale/nucleo.py) usa il lettore e il controllo dei
tipi di TALE per ricostruire il programma dal [sorgente](../../esempi/dispari.tale).
Poi controlla ogni passo della [derivazione](../../esempi/dispari.prova) con
l’aritmetica esatta di Python. Il messaggio `Prova controllata per dispari.`
vale per il programma tipato. Per compilare con `talec` serve ancora Z3.
Il riscontro del codice macchina è un controllo separato.

### Le regole di `aritmetica 1`

Il profilo ammette una funzione autonoma da `Intero` a `Intero`. La prima riga
fissa la versione, la seconda nomina la funzione e il parametro. Le espressioni
mettono l’operatore dopo i due operandi. Per esempio `n 1 -` significa `n - 1`.

1. **Dominio.** Il requisito ha la forma `n >= a e n <= b`. I confronti
   fra interi rappresentabili sono sicuri per qualsiasi ingresso. Il nucleo
   controlla che il `testimone` appartenga all’intervallo chiuso indicato da
   `dominio`. Per `dispari` basta 1. I passi seguenti valgono per tutto l’intervallo.
2. **Calcolo.** Parti dalle operazioni più interne del corpo. Prima di
   giustificare una somma, una differenza o un prodotto devi conoscere i
   limiti dei due operandi. Per ciascuna operazione una riga `calcolo` riporta
   l’espressione e i due limiti. Il nucleo somma gli estremi corrispondenti,
   sottrae quelli opposti oppure prende il minimo e il massimo dei quattro
   prodotti. Controlla che l’intero intervallo rientri nei 64 bit con segno.
   La riga `corpo` identifica il risultato anche quando la funzione restituisce
   direttamente il parametro.
3. **Lemmi e garanzie.** Per ogni `dimostra` serve una riga `lemma`, poi una
   riga `garanzia` per ogni `garantisce`. Per un limite come `risultato >= 0`
   il nucleo controlla l’intervallo del corpo. Per un’identità sostituisce
   a `risultato` il polinomio del corpo. Normalizza i due membri separatamente
   sugli interi matematici e confronta i coefficienti di 1, n e n² con quelli
   dopo i due punti. Per il primo lemma di `dispari` sono 1, −2 e 1. Ogni
   identità deve reggere da sola.

Per provare il confine, porta il massimo a 3 037 000 500 e aggiorna anche
gli intervalli della derivazione. L’identità resta vera, ma la somma finale
supera il massimo di 145 474 193. Le [prove del nucleo](../../prove/test_nucleo.py)
controllano anche segni alterati, passi mancanti e lo scambio del corpo.

Il comando esce con codice 1 se il controllo fallisce. Intervalli troppo
ampi, prodotti oltre il secondo grado, regole sconosciute o passi aggiuntivi
impediscono l’accettazione. Un rifiuto può dipendere dai limiti del profilo.
Per `aritmetica 1` si prepara la derivazione a mano.

## Come controllare il massimo di due interi senza Z3

Puoi ricontrollare la [derivazione di massimo](../../esempi/massimo.prova) oppure
chiedere al risolutore di costruirla dal sorgente.

```sh
python3 -B -m tale.nucleo esempi/massimo.tale esempi/massimo.prova
python3 -B -m tale.nucleo esempi/massimo.tale --genera-ordine
```

Il secondo comando cerca una prova nel solo profilo `ordine 1`. Il nucleo
ricontrolla il certificato prima di scriverlo sull’uscita ordinaria.

Il testimone `0 0` basta a dimostrare che almeno un ingresso è ammesso.
Per estendere le tre garanzie di [massimo](../../esempi/massimo.tale) a **tutte**
le coppie, il nucleo ricava dal confronto del sorgente due ipotesi. Ogni
coppia soddisfa una e una sola delle due.

| Ramo | Ipotesi | Corpo | `risultato >= primo` | `risultato >= secondo` | Valore scelto |
| --- | --- | --- | --- | --- | --- |
| Vero | `primo > secondo` | `primo` | `=` | `>` | sinistra |
| Falso | `primo <= secondo` | `secondo` | `>=` | `=` | destra |

A parità il programma entra nel ramo falso. L’ipotesi `primo < secondo`
escluderebbe da quel ramo proprio la coppia del testimone. Per vedere come
il risolutore [trova una coppia che viola la prima garanzia](risolutore.md#come-si-cerca-un-controesempio-per-massimo),
inverti la guardia. Con `primo = 1` e `secondo = 0` il ramo falso restituisce 0
e viola `risultato >= primo`. Ripeti il [caso di rifiuto](obblighi.md#una-coppia-che-smentisce-il-calcolo)
con il compilatore e confrontare il ramo eseguito nei due programmi.

### Le regole di `ordine 1`

Il profilo richiede due parametri `Intero` senza restrizioni, un solo `se`
con guardia `<`, `<=`, `>` o `>=` fra i due parametri e un parametro come
risultato di ciascun ramo. Confronti e copie sono sicuri anche agli estremi
dei 64 bit con segno. Il nucleo legge nome e parametri in ordine, controlla
il testimone e il dominio, poi esige il confronto e i due rami in ordine.
Ogni ramo riporta il corpo e tutte le garanzie del sorgente.

Leggi `garanzia risultato primo >= : >=` in due tempi. La parte prima dei
due punti trascrive la clausola in forma postfissa. La parte successiva
riporta la relazione che si ottiene sostituendo il valore del ramo
a `risultato`. Se i due nomi coincidono, la relazione è `=`. Altrimenti usa
l’ipotesi del ramo e inverti il verso se scambi gli operandi.

Il nucleo verifica che la relazione ottenuta implichi la clausola per tutti
i casi che ammette. Per esempio `>` implica `>=`. Se conosci soltanto `>=`
resta possibile la parità e non puoi concludere `>`.

Una garanzia può essere un confronto di ordine, un’uguaglianza o la
disgiunzione di due confronti fra parametri e `risultato`. Per `o` si indica
il primo lato dimostrabile sull’intero ramo con `sinistra` o `destra`, seguito
dalla relazione. Se occorrono entrambi, si scrive `insieme` e l’ipotesi del ramo.
Per esempio, nel ramo falso di `massimo` vale `primo <= secondo` e il corpo
restituisce `secondo`. La garanzia `primo < risultato o risultato == primo`
usa il primo lato per la disuguaglianza stretta e il secondo per la parità.
Il passo è `garanzia primo risultato < risultato primo = o : insieme <=`.
Il nucleo ricostruisce entrambi i lati e rifiuta lemmi,
ipotesi aggiuntive e operazioni fuori profilo. Le [prove sui due rami](../../prove/test_massimo.py)
controllano anche lo spostamento della parità nel ramo vero.
Le [prove sugli ingressi concreti](../../prove/test_ordine_concreto.py) tolgono
la parità dalla disgiunzione e controllano il rifiuto della derivazione.

## Come controllare la chiamata da area a quadrato senza Z3

Dalla radice del progetto esegui

```sh
python3 -B -m tale.nucleo esempi/area.tale esempi/area.prova
```

La [derivazione di area](../../esempi/area.prova) segue l’ordine delle dipendenze.
Prima dimostra la funzione privata `quadrato` su tutto il suo dominio. Poi
controlla la chiamata nel [sorgente](../../esempi/area.tale) e la garanzia pubblica.
Il nucleo ricostruisce i passi dall’albero tipato. Ogni funzione ha un proprio
testimone, qui zero in entrambi i casi.

1. **Corpo privato.** Per `lato` da 0 a 3 037 000 499 il prodotto arriva a
   9 223 372 030 926 249 001 e rientra in `Intero`. Con le regole aritmetiche
   il nucleo dimostra che il risultato è proprio il quadrato del lato.
2. **Requisito di chiamata.** La riga `requisito 0 100 entro 0 3037000499`
   giustifica il passaggio di `misura` a `quadrato`. Ogni valore ammesso da
   `area` appartiene al dominio della funzione chiamata, compresi gli estremi.
3. **Garanzia del chiamante.** Sostituendo `misura` a `lato` nella garanzia
   dimostrata si ottiene `risultato == misura * misura`. I quattro prodotti
   degli estremi di `[0, 100]` danno 0, 0, 0 e 10 000. Ogni risultato compatibile
   con il contratto soddisfa quindi entrambi i limiti pubblici.

I due controlli falliscono per motivi diversi. Se ammetti 3 037 000 500,
la chiamata esce dal dominio di `quadrato`. Se ammetti 101, il requisito
regge, ma il quadrato di 101 vale 10 201 e supera la garanzia di `area`.

### Che cosa attraversa la chiamata

Sostituisci la garanzia privata con `risultato >= 0`. Puoi anche conservare
`dimostra { risultato == lato * lato }` nella funzione privata. Per il
chiamante resta possibile qualunque risultato fra 0 e 2⁶³ − 1. Il nucleo
respinge la vecchia uguaglianza nella riga `contratto` e, aggiornando i passi,
rifiuta il limite superiore pubblico. Se anche `area` promette solo la non
negatività, la prova aggiornata riesce. Le [prove della chiamata](../../prove/test_nucleo_area.py)
riproducono le tre varianti.

### Le regole di `chiamata 1`

Il profilo copre una funzione pubblica e una funzione privata nello stesso sorgente,
entrambe da `Intero` a `Intero` con dominio chiuso come in `aritmetica 1`.
Il chiamato usa il profilo aritmetico e dichiara una sola garanzia. Può
definire `risultato` con un’uguaglianza il cui membro destro contiene soltanto
il parametro, costanti, somme, differenze e prodotti. Può anche promettere un
solo limite costante con `>=` o `<=`. In questo caso la prova privata riporta
gli estremi calcolati per il corpo dopo i due punti. Nella chiamata l’altro
estremo viene dal tipo `Intero`.

Il chiamante passa direttamente il proprio parametro e restituisce il valore
ricevuto. La derivazione indica il nome della funzione chiamata, l’argomento,
l’inclusione dei domini, il contratto dopo la sostituzione e l’intervallo di
ritorno. Le garanzie pubbliche confrontano il risultato con limiti costanti,
anche in congiunzione. Il nucleo usa intervalli conservativi sugli interi
matematici nelle formule e controlla ogni operazione del corpo nei 64 bit.
Un intervallo troppo ampio può impedire la prova anche per una funzione corretta.
La [derivazione di area](../../esempi/area.prova) continua a usare `chiamata 1`.

## Come controllare le chiamate annidate senza Z3

```sh
python3 -B -m tale.nucleo esempi/scegli.tale esempi/scegli.prova
```

In [scegli](../../esempi/scegli.tale) il corpo è `ultimo(y, riduci(x))`. La
[derivazione](../../esempi/scegli.prova) dimostra prima `riduci` e `ultimo`,
ciascuna per l’intero dominio dichiarato. Per `x > 0` e qualunque `y`
il risultato deve essere `x - 1`. Il nucleo ricostruisce questi passaggi.

| Chiamata | Argomenti nell’ordine della firma | Garanzia applicata | Ritorno |
| --- | --- | --- | --- |
| `riduci(x)` | `x` da 1 a 2⁶³ − 1 | `risultato == x - 1` | `@1` da 0 a 2⁶³ − 2 |
| `ultimo(y, riduci(x))` | `y` e `@1`, entrambi rappresentabili | `risultato == @1` | `@2` da 0 a 2⁶³ − 2 |

I nomi `x` e `y` nella firma di `ultimo` sono locali. Il nucleo associa il primo
a `y` del chiamante e il secondo a `@1` in un’unica sostituzione. Se sostituisse
prima `x` con `y` e poi ogni `y` con `@1`, entrambi finirebbero per indicare il
risultato di `riduci`.

Per vedere perché l’ordine conta, scambia gli argomenti nel corpo e scrivi
`ultimo(riduci(x), y)`. Per `x = 1` e `y = 1` otterresti 1 al posto di 0.
Anche aggiornando la derivazione fino al ritorno di `ultimo`, il controllo
fallisce sulla garanzia pubblica.

### Le regole di `chiamata 2`

- **Funzioni.** Il nucleo segue le dipendenze del programma tipato. Ogni
  funzione scalare ha un testimone per la sua firma e una riga `dominio`
  per parametro. I requisiti ammessi sono congiunzioni di confronti
  `<`, `<=`, `==`, `>=`, `>` fra parametro e costante. Un parametro libero
  copre tutto `Intero`. Un dominio vuoto blocca la prova.
- **Argomenti.** Il nucleo visita ogni argomento da sinistra a destra,
  prima della chiamata che lo riceve. Controlla ogni operazione del corpo
  nei 64 bit, anche se il destinatario ignora quel valore. In
  `ultimo(y + 1, riduci(x))` il primo argomento trabocca per `y = 2⁶³ − 1`.
- **Chiamate.** In ogni funzione la numerazione riparte da 1. Per ciascun
  parametro `requisito` riporta l’argomento e il suo intervallo, che deve
  rientrare nel dominio ammesso. La riga `contratto` istanzia la sola garanzia
  dichiarata della funzione già provata. `ritorno` assegna al risultato
  un riferimento locale come `@1`. Il nucleo ricalcola tutti i riferimenti
  dal sorgente e respinge un ritorno anticipato, omesso o scambiato.
- **Garanzie.** Una funzione privata esporta un’uguaglianza
  `risultato == espressione` oppure un solo limite costante con `>=` o `<=`.
  Un’uguaglianza conserva la relazione con gli argomenti. Un solo limite
  lascia un valore distinto per ogni chiamata, con l’altro estremo dato
  da `Intero`. I lemmi restano locali anche quando dicono di più.
  Per i corpi e le formule sono disponibili somme, differenze e prodotti.
  Le identità si controllano confrontando i coefficienti dei monomi
  fino al secondo grado, con una variabile per ogni parametro libero
  e per ogni ritorno privo di uguaglianza. Per i limiti si usano intervalli.

Il profilo copre espressioni scalari intere con funzioni private nello stesso
sorgente, anche quando una funzione privata ne chiama un’altra. Richiede un ordine
senza cicli. Gli intervalli possono perdere dipendenze fra valori e il
nucleo respinge i passi che non riesce a giustificare.
Le [prove sulle chiamate annidate](../../prove/test_nucleo_annidate.py)
comprendono due usi di `riduci`, una catena di chiamate private e una
garanzia indebolita con un lemma esatto.

## Interi raffinati nelle firme

**Profilo del nucleo disponibile.** Nella tabella scriviamo `Intero` per la
grafia a 64 bit del compilatore. L’[estensione alla base matematica](dipendenti.md)
richiede formule giustificate su tutti gli interi e un nuovo criterio per
accettare i certificati. Per esempio, un controllo che avesse esaminato
soltanto numeri a 64 bit potrebbe accettare sempre la tesi $x<2^{63}$.
L’intero matematico $2^{63}$ la smentisce.

Per rappresentare un **taglio** nella sequenza puoi scrivere
`cursore: Intero da 0 a lunghezza`. I due estremi sono inclusi. A lunghezza
zero resta il taglio 0 fra due porzioni vuote. Per usare il cursore come
**indice** di lettura devi dimostrare anche `cursore < lunghezza`.

Chiamiamo `I` l’insieme degli interi rappresentabili con segno su 64 bit.
Scriviamo `[a,b]` per gli x di I tali che a ≤ x ≤ b. Il contesto Γ contiene
le costanti intere del modulo e i parametri già dichiarati, con i loro vincoli.
Le formule seguenti sono giudizi sul programma. Il segno `⊨` indica che la
formula a destra vale per ogni assegnazione ammessa a sinistra.

| Giudizio | Condizione |
| --- | --- |
| Formazione `Γ ⊢ [a,b] tipo` | Ciascun estremo è un letterale intero con segno facoltativo, una costante intera del modulo o un parametro `Intero` già in Γ. Se entrambi gli estremi sono costanti, il minimo deve essere minore o uguale al massimo. |
| Introduzione `Γ ⊢ e : [a,b]` | Il calcolo di e produce un `Intero` in sicurezza e `Γ ⊨ a ≤ e ∧ e ≤ b`. |
| Sottotipo `Γ ⊢ [a,b] <: [c,d]` | `Γ ⊨ ∀x ∈ I. (a ≤ x ∧ x ≤ b) → (c ≤ x ∧ x ≤ d)`, con x nuovo. |

Qui gli estremi valutati appartengono a $I=I_{64}$. Il simbolo `⊨` descrive
la [condizione semantica](dipendenti.md#dimostrare-un-inclusione) e per
accettare il giudizio il controllore deve averla giustificata. Se la ricerca
viene interrotta, la domanda resta aperta.

Perché un intervallo `[a,b]` sia contenuto in `[c,d]` quando a ≤ b, occorre
e basta che c ≤ a e b ≤ d. Il limite inferiore è quindi controvariante e il
superiore covariante. Per esempio, per includere `[2,5]` in `[0,8]` confronta
prima 0 con 2 e poi 5 con 8.

Con estremi dipendenti, ragiona su una singola assegnazione alla volta.
Se hai `lunghezza = -1`, l’intervallo `[0, lunghezza]` è vuoto e l’inclusione
vale per vacuità. A `lunghezza = 0` contiene solo zero. Puoi usare zero come
testimone di entrambi gli estremi. La [prova generale](dipendenti.md#dimostrare-un-inclusione)
ricava i due versi e spiega quando si possono usare gli estremi.

Nelle chiamate si sostituiscono i parametri con gli argomenti effettivi,
senza catturare nomi locali. Una funzione che ne sostituisce un’altra deve
accettare tutti gli ingressi ammessi dalla firma originaria. Per ciascuno
di quegli ingressi deve mantenere almeno le garanzie già offerte.
Può quindi allargare il dominio e restringere l’insieme degli esiti. La regola
vale anche quando l’intervallo di ritorno dipende dall’ingresso.

Gli intervalli dei parametri si aggiungono ai requisiti. Quello di ritorno
aggiunge una garanzia sul risultato.

Prendi la firma con `lunghezza: Intero` e `cursore: Intero da 0 a lunghezza`.
Per una lunghezza negativa manca un cursore ammesso. La funzione ha
comunque un ingresso valido, per esempio la coppia (0, 0). Se aggiungi
`richiede { lunghezza < 0 }`, elimini anche le coppie con lunghezza
non negativa. Il dominio diventa vuoto e il compilatore ferma la prova.

Un intervallo di ritorno vuoto anche per **un solo** ingresso ammesso rende
invece impossibile mantenere la garanzia su quell’ingresso.

Il raffinamento conserva la rappresentazione a una parola. Il controllo
ordinario dipende dalla traduzione delle clausole e dalle risposte di Z3.
Il profilo `intervalli 1` permette un controllo indipendente nel caso descritto sotto.
Per mettere alla prova la dipendenza limita la lunghezza a 100 in entrambe
le versioni. Così la somma entra sempre nei 64 bit.

```tale
pubblica funzione posizione(lunghezza: Intero da 0 a 100, indice: Intero da 0 a lunghezza)
    restituisce Intero da 0 a lunghezza
    garantisce { risultato >= 0 }
{
    indice
}
```

Il corpo `indice` soddisfa il contratto. Cambia soltanto il corpo in
`indice + 1`. La garanzia esplicita resta vera. La coppia (0, 0) smentisce
il limite superiore dichiarato dal tipo di ritorno. Il compilatore deve
respingere la seconda versione prima della firma.

### Controllare le inclusioni senza Z3

[Restanti](../../esempi/restanti.tale) calcola quanti elementi rimangono dopo
una lettura. Ammette anche la coppia (0, 0). Su due intervalli separati la
sottrazione potrebbe diventare negativa. La relazione fra i parametri basta
a provare il limite inferiore.

```sh
python3 -B -m tale.nucleo esempi/restanti.tale esempi/restanti.prova
```

Il profilo `intervalli 1` del [nucleo](../../tale/nucleo.py) ricava le ipotesi
dal programma letto e controlla che un testimone concreto le soddisfi tutte.
Riceve una sola funzione scalare, senza chiamate né ricorsione. Il dominio
è una congiunzione di confronti fra nomi di ingresso e numeri. Il corpo può
usare nomi, numeri, somme e sottrazioni. Nelle tesi valgono le forme
polinomiali del nucleo fino al secondo grado. Un caso fuori profilo viene
respinto anche se il verificatore ordinario lo accetta.

Scrivi ciascun confronto come `P ≥ 0`. Per `x < y` usa `y − x − 1 ≥ 0`
perché i valori sono interi. Per un’uguaglianza prova entrambi i versi.
L’ordine delle congiunzioni è quello di lettura. Per `restanti`, chiamati
L la lunghezza, N gli elementi letti e M il massimo di `Intero64`, i polinomi sono
L, M − L, N, L − N. La quarta ipotesi conserva la dipendenza.

Una riga `somma` contiene un peso intero da 0 a M per ciascuna ipotesi.
Il nucleo sottrae alla tesi la somma pesata delle ipotesi. Tutti i coefficienti
delle variabili devono annullarsi e la costante residua deve essere almeno
zero. Così ogni tesi è una somma di termini non negativi. I calcoli del
controllore usano precisione arbitraria.

Nel [certificato](../../esempi/restanti.prova) ogni `calcolo` in ordine
postfisso richiede due somme, prima per il minimo di macchina, poi per il
massimo. Per esempio, M − (L − N) è (M − L) + N, da cui `somma 0 1 1 0`.
Il nucleo controlla anche gli intermedi che spariscono nel polinomio finale.
Dopo `corpo` sostituisce a `risultato` la forma ottenuta dal programma.
Per ogni `tesi` di un passo o di una garanzia esige una somma per verso.
Il limite superiore L − (L − N) coincide con N. Cambia l’ultima riga in
`somma 1 0 0 0`: provare L ≥ 0 lascia N − L senza giustificazione.

La derivazione riguarda il programma tipato. Restano da controllare il
lettore, la traduzione delle firme e il passaggio dal programma alle istruzioni.
Le [prove di alterazione](../../prove/test_raffinamenti.py) cambiano anche un
testimone, il segno di un peso e la sicurezza di un calcolo intermedio.

## Un nucleo per i tipi dipendenti

**Ricerca futura.** I profili descritti sopra sono utilizzabili con `tale.nucleo`.
Le sezioni che seguono specificano le proprietà richieste a un futuro nucleo
per i tipi dipendenti, i comandi con effetti e le loro dimostrazioni.

Puoi esprimere con un tipo dipendente la proprietà «per ogni ingresso
ammesso esiste un risultato che soddisfa il contratto».

```text
Π (x : Intero64). P(x) → Σ (y : Intero64). Esegue(F, x, y) × G(x, y)
```

Il prodotto dipendente `Π` richiede un’unica costruzione che funzioni per
ogni ingresso. La coppia dipendente `Σ` contiene il risultato scelto e la prova
che il programma indicato lo produce e mantiene la garanzia. Se omettessimo
`Esegue`, potremmo fornire un risultato ottenuto con un altro calcolo che
rispetta la stessa promessa. Il primo modello riguarderà funzioni pure e
deterministiche.

Per applicare la specifica di TALE dovrai aggiungere alla formula
il [testimone del dominio](dipendenti.md#legare-la-prova-al-programma-eseguito)
per escludere un contratto privo di ingressi. Altrimenti, scegliendo
una precondizione sempre falsa, la promessa varrebbe per vacuità.

1. **Giudizi.** Specificare contesti, sostituzione senza cattura, formazione
   dei tipi, appartenenza e uguaglianza per calcolo. Partire da universi
   predicativi `Uᵢ : Uᵢ₊₁`, funzioni e coppie dipendenti, naturali, tipo vuoto
   e identità con il suo eliminatore. Ammettere ricorsione strutturale.
   Respingere `Uᵢ : Uᵢ`, induttivi con occorrenze negative e definizioni circolari.
2. **Controllo.** Separare la ricerca degli argomenti impliciti dal controllo
   di termini espliciti. Il nucleo sintetizzerà un tipo o controllerà il tipo
   atteso. Ogni conversione dovrà seguire le regole di calcolo pubblicate.
   Per usare un’uguaglianza dimostrata servirà un trasporto esplicito.
3. **Metateoria.** Formalizzare sostituzione, conservazione del tipo,
   normalizzazione, canonicità e decidibilità della conversione. Dimostrare
   che il verificatore accetta solo giudizi derivabili e decide i giudizi
   del frammento esplicito. Pubblicare ipotesi e versioni della formalizzazione.
   Un limite operativo esaurito dovrà produrre un esito inconcluso.
4. **Cancellazione.** Classificare dati e prove prima della generazione.
   Vietare che una decisione eseguibile dipenda da un dato cancellato.
   Dimostrare che la cancellazione conserva valori e tracce osservabili.
   Una coppia che contiene un indice usato dal programma deve conservare l’indice.

Un primo collaudo dovrà costruire un vettore di lunghezza `n`, accettare un
indice naturale accompagnato da `i < n` e respingere un testimone per `i = n`.
Per un indice intero con segno serve anche `0 <= i`. Le regole di
[formazione e sostituzione](fondamenti.md) e il [taglio al limite](dipendenti.md#indice-e-taglio)
separano le due richieste.
Un’eventuale estensione cubica dovrà precisare intervallo, facce, composizione
e trasporto. Richiederà nuove prove di normalizzazione e di decisione della
conversione per il frammento esteso prima di entrare nel nucleo.

## Dalle espressioni alle risorse

Una funzione che modifica una cella deve precisare anche che cosa lascia
intatto. Nel giudizio proposto `{P} c {v. Q(v)}`, la precondizione `P` descrive
lo stato da cui puoi eseguire il comando `c`. La postcondizione `Q(v)` descrive
lo stato che deve risultare quando `c` restituisce `v`.

Per interpretare il giudizio servirà una semantica che descriva, passo per
passo, stati, eventi, restituzioni ed errori. La correttezza parziale richiederà
che ogni prefisso ammesso sia sicuro e che ogni ritorno soddisfi `Q`.
La correttezza totale richiederà inoltre che ogni esecuzione ammessa termini.
Il contratto dovrà includere gli errori di risorse fra gli esiti permessi,
oppure una prova del consumo massimo dovrà escluderli.

La logica dovrà definire come si compongono i diritti su una risorsa.
Scriviamo `P ∗ R` quando lo stato si può dividere in parti compatibili
che soddisfano rispettivamente `P` e `R`. Per una cella scrivibile `a`,
il contratto locale dell’incremento, sotto l’ipotesi `n < 2⁶³ − 1`, sarà

```text
{ a ↦ n } incrementa(a) { a ↦ n + 1 }
```

Considera una seconda cella, distinta da `a`. Indica con `R` la proprietà
che ne descrive il contenuto. La regola di estensione dovrà consentire di
aggiungere la stessa risorsa `R` a entrambi i lati della specifica quando il
comando conserva la porzione separata e le variabili libere di `R`.

La dimostrazione dovrà spiegare perché la seconda cella resta intatta. Se
due nomi diversi indicano lo stesso indirizzo, il controllore dovrà impedire
che entrambi rivendichino la proprietà esclusiva della stessa cella.

Prima di ammettere esecuzioni concorrenti serviranno un modello dei passi
intercalati, regole di apertura e ripristino degli invarianti e una prova
di adeguatezza. Il teorema dovrà collegare i giudizi della logica alle
esecuzioni concrete. Per affermare che un’attesa termina occorrerà esplicitare
le ipotesi sullo schedulatore e dimostrare il progresso sotto quelle ipotesi.

## Come accettare una dimostrazione

Il controllore dovrà ricostruire l’enunciato dal programma tipato e dal
contratto. Ogni dimostrazione indicherà versione delle regole, definizioni,
ipotesi transitive e dipendenze. Il profilo di verifica dovrà elencare gli
assiomi ammessi e rifiutare ogni dipendenza che ne importi uno ulteriore.
Il controllo dovrà riuscire con il solo
nucleo e i termini espliciti, anche disattivando ricerca e risolutore.
Una prova automatica potrà fornire un’identità polinomiale normalizzata o
una derivazione di disuguaglianze. Ogni passaggio dovrà essere ricontrollato.
Una regola sconosciuta, un’ipotesi fuori ambito o un termine incompleto
bloccheranno l’accettazione. La conclusione riguarderà il programma tipato.
Per estenderla ai byte eseguibili servirà la [prova di conservazione](catena.md)
per ogni passaggio fino all’esecuzione.

Il [risolutore scritto in TALE](risolutore.md) dovrà produrre giustificazioni
che questo nucleo può ricontrollare. Tenere la ricerca separata dal controllo
permette di sostituirne la strategia senza cambiare il significato dei teoremi.

## Risultati pubblicati che orientano le scelte

- Adjedj e colleghi ricavano un controllore eseguibile dalla decidibilità
  della tipizzazione per una teoria con un universo. [Controllo dei tipi in una teoria di Martin-Löf](https://arxiv.org/abs/2310.06376)
- Sterling e Angiuli dimostrano la normalizzazione e la decidibilità
  dell’uguaglianza giudiziale nel loro sistema cubico cartesiano. [Normalizzazione nella teoria cubica dei tipi](https://arxiv.org/abs/2101.11479)
- Krebbers e colleghi derivano regole per invarianti e precondizioni deboli
  e ne dimostrano l’adeguatezza. [Logica di separazione concorrente di ordine superiore](https://iris-project.org/pdfs/2017-esop-iris3-final.pdf)
- Il progetto SMTCoq documenta un controllore certificato per attestazioni
  prodotte da risolutori esterni e precisa le teorie supportate. [SMTCoq](https://smtcoq.github.io/)
