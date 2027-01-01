<!-- SPDX-License-Identifier: Apache-2.0 -->

# Dichiarare una tipologia

Hai ricevuto il numero 42. Potrebbe indicare il contenuto di un byte,
l’indice di una cella o il numero di celle ancora libere. Chi legge una
firma deve sapere quale di queste informazioni gli stai consegnando.
Chi traduce il programma deve sapere quali operazioni può applicarle.

**Proposta R1.** In questo capitolo e nel [catalogo dell’algebra](libreria.md)
i riquadri di sorgente presentano la lingua proposta. Per eseguire oggi
l’esempio di un dato con campi usa la [forma della 0.1.0](tipi.md).
Per tradurre le vecchie dichiarazioni segui la [migrazione](edizione.md).

```text
tipologia Byte {
    valore: Intero da 0 a 255
}
```

Il nome `Byte` identifica la tipologia. Il campo `valore` ne descrive
la rappresentazione. L’intervallo stabilisce quali interi puoi usare.
Costruisci `Byte { valore: 42 }` e chiamalo `b`. La proiezione `b.valore`
restituisce 42. Per scrivere `Byte { valore: 256 }` dovresti provare
$256\le255$. Il compilatore può indicare il campo e il limite violato.

## Dal nome all’elemento

Una **tipologia** è un oggetto del sistema formale. La sua dichiarazione
stabilisce quali dati sono validi e quando rappresentano lo stesso elemento.
La sua algebra assegna alle operazioni un dominio e le leggi che devono
rispettare. Un **tipo** è ciò che attribuiamo a un termine nel [giudizio di tipo](teoria.md#che-cos-è-un-tipo). Una tipologia
con parametri dà origine a una famiglia di tipi. Per esempio `Indice`
designa la famiglia, `Indice(3)` un tipo della famiglia e
`Indice(3) { valore: 2 }` un termine di quel tipo.

Un **elemento** è il valore astratto. Se $R$ è l’insieme delle
rappresentazioni valide e $\approx$ è una relazione di equivalenza su
$R$, l’elemento rappresentato da $r$ è la classe
$[r]=\{s\in R\mid s\approx r\}$. Il supporto astratto è $R/{\approx}$.
Per il byte la classe di 42 contiene la sola rappresentazione logica
con campo 42. Nel modello del [razionale](libreria.md#razionale) le coppie $(1,2)$ e $(2,4)$
possono denotare la medesima frazione. In entrambi i casi due allocazioni
possono custodire lo stesso elemento in posti diversi.

Per confrontare due elementi della stessa istanza in R1 confronta tutti
i campi di un prodotto oppure l’etichetta e l’eventuale dato attivo di
una somma. Per generare un confronto eseguibile prova la disponibilità
dei confronti sulle componenti con il [vincolo richiesto](tipi.md). Per dare ai razionali questa uguaglianza
scegli una rappresentazione ridotta con denominatore positivo. Dichiarare
una relazione di equivalenza arbitraria nel sorgente resta una questione
aperta. La [legge di compatibilità](algebra.md#compatibilità-delle-operazioni) consente già di controllare
nel modello se una scelta di rappresentazione è adeguata.

### Un nome nuovo o un’abbreviazione?

```text
tipo Ottetto = Intero da 0 a 255
tipologia Intensità { valore: Intero da 0 a 255 }
```

Dopo aver espanso `Ottetto` rimane un intervallo di interi. Per `Intensità`
e `Byte` rimangono due dichiarazioni distinte. Se una funzione chiede
un’intensità e disponi di `b: Byte`, scrivi `Intensità { valore: b.valore }`.
La prova dei limiti segue dalla lettura del campo. Un passaggio diretto di
`b` alla funzione fallisce già al confronto dei nomi.

Il compilatore identifica un’istanza con la dichiarazione risolta nel
modulo, gli argomenti di tipo e gli indici nell’ordine della firma.
Espandi gli alias, sostituisci i parametri evitando la cattura e confronta
le forme per [uguaglianza definizionale](fondamenti.md). Confronta gli indici
per valore dopo aver sostituito le costanti e costruito gli argomenti
nominali. Un parametro libero conserva l’identità del suo legame.
L’ipotesi `n.valore == 3` può provare un limite su un campo di `Indice(n)`.
Per passare a `Indice(3)` ricostruisci l’indice con quel campo e verifica
il nuovo limite. Due istanze con la stessa cardinalità possono essere
distinte anche quando sono entrambe vuote.

## Un campo, una struttura o una variante

Scrivi `tipologia` e il nome. Se la dichiarazione ha parametri, indica
prima i tipi fra parentesi quadre e poi i valori fra tonde. Fra il nome
completo e il corpo ometti il segno `=`. Fra le graffe scegli esattamente
una rappresentazione. La [grammatica di R1](grammatica.md) fissa l’ordine
delle clausole che possono seguirla.

```text
tipologia Quantità { valore: Intero }
tipologia Punto { struttura { x: Intero, y: Intero } }
tipologia Stato { variante { Acceso, Spento } }
```

Il campo singolo abbrevia una struttura con quel campo. In un prodotto
costruisci tutti i campi una volta, separati da virgole. Controlla prima
nomi, assenze e duplicati. Valuta le espressioni nell’ordine scritto e
associa i risultati ai campi per nome. La proiezione usa il nome dichiarato.
In una somma scegli un’unica etichetta e fornisci il suo dato se previsto.
Per `Stato.Acceso` il solo nome dell’alternativa determina il valore.

```text
tipologia Unità { struttura {} }
tipologia Vuoto { variante {} }
```

Quante volte puoi scegliere un dato per ciascun campo quando i campi sono
zero? Una sola assegnazione soddisfa la richiesta, la funzione vuota.
Perciò `Unità {}` costruisce l’unico elemento di `Unità`. Per scegliere
un’alternativa di `Vuoto` dovresti invece indicare un’etichetta nell’insieme
vuoto. Non esiste un simile costruttore. Puoi chiudere un caso impossibile
dimostrando la contraddizione fra le sue ipotesi. La sola assenza di rami
nel testo non dimostra tale contraddizione.

### Contare i dati prima di scegliere la codifica

Con $p$ campi di supporti finiti $A_1,\ldots,A_p$ e $q$ alternative di
supporti finiti $B_1,\ldots,B_q$, prima dei filtri esterni ottieni

$$
\left|\prod_{j=1}^p A_j\right|=\prod_{j=1}^p |A_j|,\qquad
\left|\coprod_{j=1}^q B_j\right|=\sum_{j=1}^q |B_j|.
$$

**Dimostrazione.** Una scelta per i primi $p-1$ campi si estende in
$|A_p|$ modi. Per induzione il prodotto conta tutte le scelte, partendo
dalla tupla vuota. Per le alternative l’etichetta rende disgiunti i casi,
quindi l’aggiunta di un caso aumenta il totale della cardinalità del suo
dato. La variante vuota avvia l’induzione da zero. L’ordine in cui
codifichi i casi può cambiare i bit usati per un elemento e lasciare
intatto questo conto.

Un valore di `Byte` richiede almeno otto bit se vuoi una codifica iniettiva
di larghezza fissa, perché con sette distingui al più 128 elementi.
Prova ad aggiungere l’assenza. Per `Opzione[Byte]` ottieni 257 possibilità.
Servono almeno nove bit. Puoi usare zero per l’assenza e $x+1$ per il
dato presente $x$. Quando decodifichi nove bit, rifiuta i numeri da 257
a 511. La [codifica a parole](varianti.md) sceglie una disposizione diversa
e deve poter distinguere gli stessi casi.

### Quando il parametro è un tipo

```text
tipologia Coppia[A, B] {
    struttura { primo: A, secondo: B }
}

tipologia Opzione[T] {
    variante { Nessuno, Qualcuno(T) }
}
```

Per formare `Coppia[Byte, Logico]` sostituisci simultaneamente `Byte` ad
`A` e `Logico` a `B`. La proiezione `primo` conserva il tipo `Byte`.
Per `Opzione[Byte].Qualcuno(b)` controlla `b: Byte`. Per
`Opzione[Byte].Nessuno` manca il dato per scelta dell’etichetta.
Il confronto con `Opzione[Byte].Qualcuno(Byte { valore: 0 })` è falso
già sulle etichette. Per `Opzione[Vuoto]` il secondo costruttore richiederebbe
un elemento impossibile. Resta esattamente il primo.

### Quando il parametro è una lunghezza

```text
tipologia Naturale {
    valore: Intero
    richiede { valore >= 0 }
}

tipologia Indice(n: Naturale) {
    valore: Intero
    richiede { 0 <= valore e valore < n.valore }
}

tipologia Taglio(n: Naturale) {
    valore: Intero
    richiede { 0 <= valore e valore <= n.valore }
}
```

Leggi `n: Naturale` prima di formare il corpo della famiglia. Come
argomento di indice, il numerale 3 abbrevia qui la costruzione verificata
`Naturale { valore: 3 }`. Questa regola riguarda la posizione di indice
di una famiglia con parametro rappresentato da un solo campo intero chiamato `valore`.
Controlla sulla base dichiarata il numero con segno e tutti i suoi vincoli.
La stessa abbreviazione vale per una costante intera, per esempio
`costante tre: Intero = 3`. Perciò `Indice(tre)`, `Indice(+3)` e `Indice(3)`
indicano la stessa istanza. Un parametro già legato deve avere il tipo
richiesto. Per un parametro intero ordinario valgono le regole della sua base. Rifiuta
`Indice(-1)` alla formazione del tipo, prima di controllare l’elemento.

Con `Indice(3) { valore: 2 }` provi $0\le 2<3$.
Se sostituisci 2 con 3, la disuguaglianza stretta fallisce.
`Taglio(3) { valore: 3 }` indica proprio il punto dopo l’ultimo elemento.
Per $n=0$ la famiglia è ancora ben formata. Il sistema può dichiarare
`Indice(0)` benché il suo supporto sia vuoto. Una funzione ordinaria che
lo richiede come ingresso obbligatorio fallisce alla
[prova di non vacuità](contratti.md). Per una funzione con `n: Naturale` e `i: Indice(n)`
esibisci una tupla ammessa, per esempio lunghezza 1 e indice 0.
Il testimone apre la verifica della firma. Gli obblighi sul corpo valgono
per ogni lunghezza e ogni indice ammesso dalla firma.

### Quando servono il tipo e la lunghezza

```text
tipologia Ripiano[T](n: Naturale) {
    struttura { posizione: Indice(n), dato: T }
}
```

In `Ripiano[Byte](3)` il primo campo ha tipo `Indice(3)` e il secondo
ha tipo `Byte`. Usa il byte del primo esempio.

```text
Ripiano[Byte](3) {
    posizione: Indice(3) { valore: 2 },
    dato: Byte { valore: 42 }
}
```

Dopo la sostituzione puoi controllare i campi separatamente. La lunghezza
3 forma il tipo di `posizione` prima ancora che tu scelga il byte.
Con `Ripiano(3)[Byte]` la lettura si interrompe alla quadra. Con
`Ripiano[Byte]` manca l’argomento di valore. Con `Ripiano[Byte](0)`
la formazione riesce e manca un ingresso per il primo campo.

## Dove si dimostra una proprietà

Su uno scaffale i ripiani dal 3 all’8 sono sei. Misurando la distanza
fra gli estremi ottieni cinque. Per spiegare la differenza raccogli nella
stessa dichiarazione il vincolo sugli estremi e il calcolo della cardinalità.

```text
tipologia Intervallo {
    struttura {
        minimo: Intero,
        massimo: Intero
    }

    predicato ordinati(a: Intero, b: Intero) {
        a <= b
    }

    richiede { ordinati(minimo, massimo) }
    garantisce { massimo - minimo >= 0 }

    funzione cardinalità(i: Intervallo) restituisce Naturale
        garantisce { risultato.valore == i.massimo - i.minimo + 1 }
        dimostra { i.massimo - i.minimo >= 0 }
    {
        Naturale { valore: i.massimo - i.minimo + 1 }
    }

    funzione spostaMinimo(i: Intervallo, m: Intero) restituisce Intervallo
        richiede { m <= i.massimo }
        garantisce { risultato.minimo == m }
        garantisce { risultato.massimo == i.massimo }
    {
        Intervallo { minimo: m, massimo: i.massimo }
    }
}
```

Costruisci `sia i = Intervallo { minimo: 3, massimo: 8 }`. I campi formano
una coppia di interi. Il predicato locale si riduce a $3\le8$. La garanzia
esterna deriva sottraendo 3 da entrambi i membri. Ora
`Intervallo.cardinalità(i)` produce `Naturale { valore: 6 }`.
La biiezione $x\mapsto x-3$ manda gli interi ammessi in $0,\ldots,5$.
Con estremi uguali rimane un solo intero. Se contassi la sola differenza
otterresti zero proprio sul ripiano che hai scelto.

Per `Intervallo.spostaMinimo(i, 9)` gli argomenti hanno i tipi attesi.
È la chiamata a richiedere $9\le8$. Per `Intervallo { minimo: 4, massimo: 2 }`
fallisce invece la costruzione, prima di poter chiamare qualsiasi operazione.
Prova a ricavare da questa distinzione quale posizione del testo indicare
al lettore.

### Formare la dichiarazione

Controlla nella sequenza seguente anche una dichiarazione che nessuna
funzione del modulo usa.

1. Registra il nome e le due arità. Controlla prima i tipi formali e poi
   gli indici da sinistra a destra. Ogni indice può usare soltanto parametri
   già formati. Controlla il tipo e il dominio di ogni argomento alla sua
   posizione. Risolvi i tipi dei campi senza leggere gli altri campi come
   parametri. Per i cicli usa la regola di formazione indicata più avanti.
2. Leggi la rappresentazione, poi le costanti locali e i blocchi
   `predicato`. Una costante segue le regole del modulo e diventa visibile
   dopo la sua riga. Un predicato puro vede i parametri della famiglia, le
   costanti già introdotte, i propri parametri e i predicati precedenti.
   Passagli i campi come argomenti. Conserva il legame di ogni nome durante
   l’espansione. Escludi ridefinizioni, occultamenti e cicli di espansione.
3. Controlla nell’ordine i blocchi `richiede`, poi `garantisce`, poi
   `dimostra`. Nel contratto esterno di un prodotto usa i nomi dei campi.
   In quello di una variante lega `valore` alla somma prima del
   filtro esterno. Per vederne il dato apri il ramo corrispondente.
   In entrambi i casi sono visibili i parametri e le definizioni locali
   precedenti. Riserva `risultato` alle garanzie e ai passi di prova di una funzione.
   Solo una funzione può dichiarare una misura con `diminuisce`.
4. Raccogli le firme delle operazioni associate. Risolvi i corpi dopo
   aver formato le firme. Un’operazione riceve i propri argomenti in modo
   esplicito. Usa i parametri della famiglia istanziati, le costanti, i
   predicati e i propri parametri. Per leggere un campo passa dall’argomento,
   come in `i.massimo`. Per invocare un’altra operazione usa il nome della
   tipologia istanziata. Verifica le [condizioni di ricorsione](ricorsione.md)
   anche attraverso le chiamate reciproche.

Per evitare una prova circolare, nelle condizioni di validità ammetti
soltanto espressioni pure la cui definitezza sia già giustificata.
Impedisci ogni ciclo che richieda la validità della dichiarazione in corso
per definire il suo stesso dominio. Applica la stessa disciplina alle
dipendenze indirette attraverso alias e predicati.

### Quali dati soddisfano i requisiti?

Fissa l’ambiente $\rho$ dei parametri. Chiama $R_0(\rho)$ l’insieme dei
dati della rappresentazione con componenti già valide. Per il prodotto è
il prodotto cartesiano dei supporti dei campi. Per la variante è l’unione
disgiunta dei supporti associati alle etichette. Un caso senza dato
contribuisce con un singoletto. Per ciascun requisito $P_j$ nell’ordine
scritto dimostra che $P_j$ è logico e definito su $R_{j-1}(\rho)$. Poni

$$
R_j(\rho)=\{r\in R_{j-1}(\rho)\mid P_j(\rho,r)\}.
$$

Con $k$ requisiti ottieni $R(\rho)=R_k(\rho)$. Per l’istanza $K$
determinata dalla dichiarazione e da $\rho$ scriviamo anche $R_K$.
In assenza di requisiti conservi $R_0$. Per ogni garanzia $G$ prova che

$$
\forall \rho\ \text{ammesso},\quad
\forall r\in R(\rho),\quad G(\rho,r).
$$

Controlla prima la definitezza di ciascun passo `dimostra` e la sua
verità su $R$ con i soli passi già provati. Usa poi i passi per stabilire
definitezza e verità delle garanzie. Se il supporto è vuoto, l’enunciato
universale vale per vacuità. Costruire un elemento richiederebbe ancora
un testimone. Una garanzia esterna non elimina mai un controesempio dal
supporto.

Per esempio `tipologia A { x: Intero garantisce { x > 0 } }` ammette
la rappresentazione zero. Il verificatore deve esibirla come controesempio
se la trova. Sostituendo `garantisce` con `richiede` cambi il supporto.
Alla costruzione devi ora provare la positività. Se la ricerca resta
[inconclusa](verifica.md), registra l’obbligo aperto.

### Scambiare gli estremi di un intervallo

Prima di costruire una coppia di interi considera il prodotto
$\mathbb Z\times\mathbb Z$. Dopo il requisito di `Intervallo` puoi
costruire esattamente le coppie $(a,b)$ con $a\le b$. Ricostruire gli
estremi di un intervallo esistente ha successo. Se invece scambi i
campi, il nuovo dato richiede $b\le a$. Insieme alla condizione iniziale
ottieni $a=b$. La funzione di scambio interna a `Intervallo` è quindi
definita esattamente sugli intervalli che contengono un solo intero.

Per una variante il requisito riguarda l’alternativa attiva.

```text
tipologia Lettura {
    variante { Assente, Presente(Intero) }
    richiede {
        esamina valore {
            caso Assente { vero }
            caso Presente(x) { x > 0 }
        }
    }
}
```

`Lettura.Assente` supera il filtro sul primo ramo. `Lettura.Presente(0)`
lo fallisce nel secondo. Il dato $0$ scritto come riempimento di un canale
per il ramo assente resta estraneo al controllo di positività.
Sul dato grezzo puoi esaminare i casi e usare i vincoli propri dei figli.
Passarlo come argomento a una funzione che già richiede `Lettura` creerebbe
una premessa circolare. Dopo l’ultimo requisito riuscito disponi invece
di un elemento e puoi chiamare la funzione.

Nella dichiarazione `Lettura` ogni etichetta individua l’unico costruttore
con quel nome. Fino alla fine del contratto, `valore` ha il tipo interno
della rappresentazione. Consenti su questo tipo soltanto il legame locale,
l’esame per casi e l’uso delle componenti nei rami. Il nome interno cessa
di essere visibile all’uscita dal contratto.

### Costruire, leggere, sostituire

Sia $K$ un’istanza ben formata di una dichiarazione risolta.
Indica con $r$ la rappresentazione candidata e con $H$ le ipotesi del
percorso. Dopo il controllo delle componenti applica la regola

$$
\frac{\Gamma\vdash r:\operatorname{rep}(K)\qquad
      \Gamma,H\vdash r\in R_K}
     {\Gamma,H\vdash \operatorname{costruisci}_K(r):K}.
$$

Qui $\operatorname{rep}(K)$ designa il prodotto o la somma prima dei
requisiti esterni. La seconda premessa abbrevia le prove dei requisiti
nell’ordine già stabilito. Ogni proiezione da un elemento valido recupera
il campo con il suo tipo dichiarato. Per un’alternativa l’esame introduce
l’etichetta e l’eventuale dato nel solo ramo scelto. Dopo la costruzione
usa le garanzie esterne già dimostrate per quel dato. Una struttura con due campi vincolati può perdere la validità
quando ne cambi uno solo. Ricontrolla l’intera rappresentazione risultante
a ogni ricostruzione, aggiornamento o decodifica.

**Conservazione della validità.** Supponi corretta la verifica delle
espressioni dei campi. Se la costruzione termina, i valori calcolati
appartengono ai supporti dichiarati, quindi il dato appartiene a $R_0$.
Dall’appartenenza a $R_{j-1}$ e dalla prova del requisito $j$ deduci
l’appartenenza a $R_j$. L’induzione fino a $k$ dà $r\in R_K$.
Applicando il teorema esterno a $r$ ottieni ogni garanzia. Questa prova
copre il costruttore. Un decodificatore che legge byte esterni deve
giustificare la stessa premessa sui dati realmente ricevuti.

### Qual è il dominio di un’operazione?

La funzione `cardinalità` può assumere l’ordine degli estremi perché riceve
un `Intervallo` valido. Da $a\le b$ ricava $0\le b-a$ e poi
$0\le b-a+1$. La seconda disuguaglianza autorizza la costruzione del
`Naturale`. La proiezione del campo dà esattamente il termine promesso.
La chiamata `spostaMinimo` restringe ulteriormente il dominio usando `m`.
Un intervallo valido con un nuovo minimo inammissibile resta utilizzabile
per `cardinalità`.

Per ogni operazione controlla nell’ordine gli ingressi, i requisiti,
l’eventuale misura, le garanzie, i passi e il corpo. Applica
[l’ordine delle prove](specifica.md) per stabilire quando ciascuna
proprietà diventa disponibile. Nei passi e nelle garanzie della funzione
`risultato` denota il valore che restituisce. Per il ritorno nominale
prova l’appartenenza e almeno una garanzia esplicita, anche se il solo
campo ha un intervallo. L’esenzione riguarda l’intervallo scritto
direttamente sul risultato dell’operazione. A ogni chiamata ricorsiva
interna al gruppo prova la discesa su un figlio proprio riconosciuto
oppure la stretta diminuzione della misura non negativa.

### Dalla chiamata al nodo tipato

Traduci `Intervallo.cardinalità(i).valore` con `i: Intervallo`. Il nome a
sinistra del primo punto indica la dichiarazione. Il nome a destra designa
un’operazione associata con un solo ingresso. Verifica l’identità dell’istanza
di `i` e applica il contratto. Al secondo punto hai un termine di tipo
`Naturale`. La proiezione produce un `Intero` con il vincolo del campo
e quello dimostrato dalla funzione.

| Nodo tipato | Giudizio disponibile dopo il controllo |
| --- | --- |
| Parametro `i` | Il modello di `i` è $(a,b)\in\mathbb Z^2$ e $a\le b$. |
| Chiamata associata con argomento `i` | Il risultato $r$ è un dato di tipo `Naturale` e $r.\mathrm{valore}=b-a+1$. |
| Proiezione `valore` su $r$ | Il termine ha base `Intero`. Il suo valore è almeno uno per $a\le b$. |

Il compilatore può eliminare il prodotto a un campo durante la traduzione
se conserva la prova dei limiti e l’ordine dei calcoli. Per passare a una
parola fissa usa anche il [teorema di trasferimento](algebra.md).
Con $(a,b)=(0,2^{63}-1)$ entrambi gli estremi entrano in parole con segno.
La cardinalità esatta richiede $2^{63}$. Basta questo solo caso per scartare
la traduzione che assegna alla risposta una parola con segno e trascura
l’obbligo sul risultato.

### Contare i ripiani con un programma R1

Raccogli in un solo file `Naturale` e `Intervallo`
e aggiungi la funzione pubblica seguente. Per questa prova scrivi gli
ingressi e il risultato nella base matematica di R1.

```tale frammento
pubblica funzione conta(a: Intero, b: Intero) restituisce Intero
    richiede { a <= b }
    garantisce { risultato == b - a + 1 }
{
    sia i = Intervallo { minimo: a, massimo: b }
    Intervallo.cardinalità(i).valore
}
```

Nel modulo così ottenuto trovi due dichiarazioni nominali, due firme
associate a `Intervallo` e un solo ingresso pubblico. Il verificatore
può scegliere $(0,0)$ per dimostrare la non vacuità. Alla costruzione
usa il requisito della firma. Alla chiamata usa la garanzia di
`cardinalità` con l’intervallo appena formato. La proiezione conclude
la prova della funzione pubblica. Il [canale decimale](edizione.md)
riceve `3 8` seguito da LF e risponde con `6` seguito da LF. Inverti gli
argomenti. La funzione rifiuta l’ingresso prima di costruire il prodotto.

## Dichiarazioni finite e famiglie ricorsive

Nel nucleo R1 il compilatore costruisce il grafo dei riferimenti dopo
l’espansione degli alias. Distingue la ricorsione dei dati dalla
ricorsione delle operazioni. Per una componente ciclica di dati ammette
le [forme ricorsive](alberi.md) già disciplinate, con i riferimenti
ricorsivi sugli stessi parametri nello stesso ordine. Il passaggio
attraverso il dato di una variante permette di scegliere un caso.
Rifiuta un ciclo di soli campi obbligatori per il quale la costruzione
richiederebbe una copia già costruita dello stesso dato.

Nel modello induttivo parti da insiemi vuoti per i nomi del gruppo.
A ogni stadio aggiungi i dati i cui figli interni appartengono allo
stadio precedente e applica i vincoli. Per questa costruzione ammetti solo
vincoli locali puri e totali sui dati già formati, indipendenti dallo
stadio e dall’insieme delle costruzioni ancora possibili. L’unione degli
stadi finiti contiene precisamente gli alberi finiti validi. Infatti
ogni nodo prende un numero finito di figli, quindi il massimo delle loro
altezze dà uno stadio sufficiente. Viceversa l’induzione sullo stadio
esclude ogni albero infinito. Una capienza esplicita limita ulteriormente
le costruzioni secondo le [regole delle varianti](varianti.md).

Nell’algebra puoi così ragionare sulla [lista](libreria.md) di lunghezza
arbitraria. Per generare codice dichiara come la rappresenti. Se la
destinazione ammette soltanto dati con capienza fissa, segnala il limite
prima della generazione. Lo stesso vale per `Vettore[T](n)` quando la
lunghezza è nota solo all’esecuzione. La firma della famiglia descrive il
dato che l’implementazione deve realizzare.

## Che cosa si importa

Nella revisione iniziale colloca dichiarazione e usi nello stesso modulo.
L’identità di una tipologia locale include il modulo di origine. Due copie
incollate in moduli diversi introducono due identità. Il caricatore
[attuale](grammatica.md#file-principale-e-dipendenze) importa una funzione
scalare. La libreria indica le famiglie da rendere disponibili quando
l’interfaccia fra moduli potrà esportare anche dichiarazioni.

**Requisito per l’estensione dei moduli.** Esporta insieme al nome la
dichiarazione d’origine, le due arità, i domini degli indici, la
rappresentazione visibile, i contratti verificati e le firme associate.
Risolvi i riferimenti privati nella loro unità di origine. Un secondo
percorso verso la medesima dichiarazione deve dare la stessa identità.
Esegui il controllo delle collisioni prima di scegliere un costruttore.
Se cambia un requisito, invalida le prove dei costruttori e dei chiamanti
che dipendono da esso. Una convenzione di collegamento deve fissare anche
il formato dei valori che attraversano il confine.

## Allocare un elemento di una tipologia

Per allocare un elemento della tipologia `Byte` riservi una posizione che
potrà ospitarlo. La dichiarazione fissa i valori ammissibili. La costruzione
produce uno di quei valori. L’inizializzazione lo deposita per la prima
volta nella posizione. La lettura lo recupera finché ne hai il diritto.

**Estensione distinta.** Confronta le tre righe della
[memoria per elementi](memoria.md) prima e dopo aver tolto la scrittura.

```text
sia dati = spazio[Byte](1)
scrivi dati[0] = Byte { valore: 42 }
dati[0]
```

Indica lo stato iniziale della posizione con $\bot$ e il proprietario con
$p$. La prima riga stabilisce che la cella 0 appartiene a $p$ ed è ancora
priva di valore. Prima di scrivere controlla sia il permesso esclusivo sulla
posizione 0 sia l’appartenenza di 42 all’intervallo. Se entrambi i controlli
riescono, la cella contiene un elemento valido. La terza riga può leggerlo
con il permesso di lettura e restituisce `Byte { valore: 42 }`.

| Variazione | Primo obbligo che manca |
| --- | --- |
| Togli la scrittura. | La cella 0 è ancora nello stato $\bot$. |
| Scrivi `Byte { valore: 256 }`. | La costruzione fallisce sul limite del campo. |
| Mantieni la scrittura corretta e leggi `dati[1]`. | L’indice deve essere strettamente minore di 1. |
| Conserva una vista condivisa viva sulla cella durante la scrittura. | Manca il permesso esclusivo sulla porzione. |

Un legame `sia b = Byte { valore: 42 }` rende disponibile il valore anche
quando il compilatore lo conserva in un registro. Per decidere se ammettere
`spazio[T](n)` controlla la [rappresentazione memorizzabile](memoria.md),
la dimensione e l’allineamento. Anche se una destinazione sa riservare
spazio per `Vuoto`, resta impossibile fornire il primo elemento valido.

## Dalla dichiarazione alla diagnosi

Per ripetere il controllo parti da una dichiarazione ammessa. Cambia una
sola cosa e osserva dove le due letture si separano. I casi della tabella
riguardano R1. Il capitolo sulle [prove di conformità](revisione.md)
spiega come registrare anche l’esito di un controllo inconcluso.

| Sorgente o variazione | Prima decisione richiesta |
| --- | --- |
| `tipologia A {}` oppure `tipologia A { struttura {} variante {} }` | Nella prima manca la rappresentazione. Nella seconda `variante` ne introduce una di troppo. |
| `tipologia A { struttura { x: Intero y: Intero } }` | Prima di `y` occorre la virgola. |
| `tipologia A { x: Intero diminuisce { x } }` | La misura è ammessa solo nella firma di una funzione. |
| `tipologia A { x: Intero garantisce { risultato == x } }` | Il nome `risultato` è fuori contesto. |
| `tipologia A { x: Intero garantisce { x > 0 } }` | La garanzia è falsa per `x = 0`. |
| `Indice(3) { valore: 3 }` | La disuguaglianza stretta è falsa. Con `Taglio(3)` la costruzione riesce. |
| `Intervallo.cardinalità(i)` con $i=[3,3]$ | Si ottiene `Naturale { valore: 1 }`. Senza il termine `+ 1` la garanzia fallisce. |

A questo punto puoi rispondere alla domanda iniziale. Il dato 42 entra
in un byte perché soddisfa due disuguaglianze. Per usarlo come indice
serve anche la lunghezza della sequenza. Con 42 elementi puoi arrivare
fino all’indice 41. Il taglio 42 è ancora lecito e lascia a destra la
sequenza vuota.
