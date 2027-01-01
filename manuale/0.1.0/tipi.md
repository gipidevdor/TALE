<!-- SPDX-License-Identifier: Apache-2.0 -->

# Tipi, strutture e generici

Un sensore spento e un sensore che misura zero inviano lo stesso numero.
Per interpretarli serve anche una risposta alla domanda «è acceso?».
Una struttura conserva insieme le due informazioni e permette di nominarle
nel contratto.

## Come si assegna un tipo a un’espressione

**Definizione.** Nel frammento dei valori puri fissa le dichiarazioni
di tipo e le firme risolte nel modulo. Il [contesto](fondamenti.md)
$\Gamma$ assegna un tipo a ciascun nome visibile nel punto di lettura.
Scriviamo $\Gamma\vdash e:A$ quando le regole assegnano il tipo $A$
all’espressione $e$.
Il tipo guida la scelta delle operazioni. Le [condizioni di
percorso](dipendenti.md) stabiliscono quali limiti occorre dimostrare.

| Espressione | Premesse per assegnare il tipo | Tipo ottenuto |
| --- | --- | --- |
| Nome $x$ | $\Gamma(x)=A$ | $A$ |
| Somma, differenza, prodotto | Due operandi sulla stessa base intera $I$ dopo i passaggi ammessi | $I$ |
| Confronto di ordine | Due operandi sulla stessa base intera | `Logico` |
| Uguaglianza o disuguaglianza | Due valori dello stesso tipo concreto confrontabile, tolti i vincoli di intervallo | `Logico` |
| Negazione, congiunzione, disgiunzione, implicazione | Ogni operando ha tipo `Logico` | `Logico` |
| Scelta | Guardia logica e due rami di tipo $A$ dopo le [conversioni ammesse](algebra.md) | $A$ |
| Legame locale seguito da un blocco | Il dato ha tipo $A$ e il resto del blocco ha tipo $B$ in $\Gamma,x:A$ con $x$ fresco | $B$ |

Per esempio, in `se m.acceso { m.dato } altrimenti { -1 }` la guardia
ha tipo `Logico` e i rami hanno la stessa base intera. Sostituire −1
con `falso` viola la regola della scelta anche se il requisito imponesse
un sensore acceso. Per dedurre che il risultato appartiene a un intervallo
si può invece usare l’ipotesi che il ramo sia raggiungibile. Le [regole
delle espressioni](specifica.md) precisano l’ordine di valutazione e i
controlli di sicurezza. Per accessi e scritture servono anche i
[permessi](permessi.md).

## Intero e Logico

Nell’[algebra di TALE](algebra.md), `Intero` comprende tutti gli interi
matematici $\mathbb Z$. Il sottoinsieme `Intero64` va da
−9 223 372 036 854 775 808 a 9 223 372 036 854 775 807 inclusi.
Ogni suo valore occupa una parola a 64 bit con segno.

Per passare da `Intero64` a `Intero` basta l’inclusione. Nel verso opposto
devi provare che il valore rientra nell’intervallo. Quando leggi una firma
in un esempio eseguibile, tieni presente che `talec` usa la grafia `Intero`
per il [tipo a 64 bit](specifica.md#valori-e-rappresentazioni-nella-0-1-0).

Nel corpo e nei requisiti eseguibili anche i risultati intermedi devono
rientrare nei limiti su ogni percorso che li calcola. Nelle garanzie,
nelle misure e nei passi di prova puoi ragionare sugli interi matematici.
Segui lo stesso calcolo nei diversi [percorsi](espressioni.md#percorsi-e-limiti-degli-interi).

`Logico` ha due valori, `vero` e `falso`. Un confronto come `dato > 0`
produce un logico. Una condizione richiede proprio questo tipo. Per testare
un intero diverso da zero scrivi `dato != 0`. Per ottenere un intero da un
logico scegli esplicitamente i due risultati con `se acceso { 1 } altrimenti { 0 }`.

Per esporre un logico nella firma pubblica racchiudilo in un campo o nel
dato di una [variante](varianti.md). Una funzione privata può restituire
direttamente un `Logico`. Per riceverlo come parametro segui le
[regole delle firme tipate](grammatica.md#firme-e-contratti).

## Delimitare un intero nella firma

Per una base intera `T`, la firma `T da minimo a massimo` seleziona i valori di
`T` compresi fra gli estremi inclusi. La base delle operazioni resta `T`.
Per esempio, `lunghezza: Intero da 1 a 1024` rende disponibile `lunghezza`
nell’intervallo `posizione: Intero da 1 a lunghezza`. Nella funzione
[indice](funzioni.md) puoi quindi provare che `posizione - 1` resta fra zero
e il numero di elementi meno uno.

Per un solo valore usa due estremi uguali, per esempio `Intero da -3 a -3`.
Se due estremi costanti sono invertiti, il lettore segnala un intervallo
vuoto. Il segno si applica al numero. Per un estremo calcolato come
`lunghezza - 1` esprimi invece il confronto in una [clausola](contratti.md).

Per sapere quali firme accettano questi estremi, segui la produzione
[intervallo](grammatica.md#intervalli-dipendenti).

## Dichiarare e costruire una struttura

Salva il programma in `lettura.tale`. Dichiara i tipi prima delle funzioni.
Ogni campo ha un nome distinto, seguito dai due punti e dal tipo.

```tale
struttura Misura { dato: Intero, acceso: Logico }

pubblica funzione lettura(m: Misura) restituisce Intero
    richiede { 0 <= m.dato e m.dato <= 100 }
    garantisce { m.acceso implica risultato == m.dato }
    garantisce { non m.acceso implica risultato == -1 }
{
    se m.acceso { m.dato } altrimenti { -1 }
}
```

La selezione `m.dato` legge il campo intero. Il requisito limita il dato
anche a sensore spento. Serve a distinguere ogni lettura valida dal segnale
di assenza scelto qui, −1. Se ti servono anche misure negative puoi
[distinguere i due casi nel risultato](varianti.md).

```sh
printf '0 1\n0 0\n23 1\n' | ./talec lettura.tale
```

Ottieni 0, −1 e 23 su righe diverse. Sostituisci `0 0` con `0 2` per
provare un campo logico invalido. Il comando respinge l’intero lotto
e lascia vuota l’uscita ordinaria.

## Usare due parametri di tipo

`Coppia[T, U]` descrive due campi i cui tipi si scelgono al momento
dell’uso. In questo esempio `T` diventa `Intero` e `U` diventa `Logico`.
Le stesse parentesi quadre dopo il nome di una funzione indicano i tipi
con cui la chiami.

```tale
struttura Coppia[T, U] { primo: T, secondo: U }

funzione scambia[T, U](p: Coppia[T, U]) restituisce Coppia[U, T]
    garantisce { risultato.primo == p.secondo }
    garantisce { risultato.secondo == p.primo }
{
    Coppia[U, T] { primo: p.secondo, secondo: p.primo }
}

pubblica funzione classifica(n: Intero) restituisce Coppia[Logico, Intero]
    garantisce { risultato.primo == (n >= 0) }
    garantisce { risultato.secondo == n }
{
    sia dato = Coppia[Intero, Logico] { primo: n, secondo: n >= 0 }
    scambia[Intero, Logico](dato)
}
```

Con `n` uguale a −3 la struttura `dato` contiene −3 nel campo `primo` e
`falso` in `secondo`. La chiamata a `scambia` riceve una `Coppia[Intero, Logico]`
e restituisce una `Coppia[Logico, Intero]`. Per questo trovi `0 -3` in uscita.
Lo zero iniziale rappresenta `falso`.

Prova poi con 0. La condizione `n >= 0` è vera e ottieni `1 0`. Cambia
`n >= 0` in `n > 0` nella sola costruzione. Per −3 il risultato resta lo
stesso. Per 0 la prima parola passa a 0 e la garanzia pubblica fallisce.
Se invece ometti il secondo campo, il compilatore si ferma già alla
costruzione. Devi fornire ogni campo esattamente una volta. Si valutano
solo i dati necessari sul percorso eseguito.

Un tipo o una funzione generica ammette uno o due parametri di tipo.
Scrivili nell’ordine dichiarato. Il compilatore prepara una versione
della funzione per ogni combinazione concreta usata e respinge una
funzione generica priva di usi concreti. La firma pubblica deve già
specificare tutti i tipi. Puoi usare `==` e `!=` tra valori dello stesso
tipo composto. L’uguaglianza di due strutture confronta tutti i campi,
anche quelli ignorati dal calcolo successivo.

## Formare un tipo concreto

**Definizione.** Un parametro di tipo ha arità zero. Una dichiarazione
$D[X_1,\ldots,X_k]$ ha arità $k$ fra zero e due. I parametri sono distinti
e locali alla dichiarazione. Se ogni $A_i$ è un tipo ben formato, puoi
formare $D[A_1,\ldots,A_k]$. Con zero parametri si scrive solo il nome.
Per usare l’istanza in una firma concreta devono essere risolte anche le
variabili che compaiono negli argomenti. La sostituzione
$\theta=(X_1\mapsto A_1,\ldots,X_k\mapsto A_k)$ agisce simultaneamente
sui campi, sui dati dei casi e sui tipi delle firme. L’identità di un
tipo composto dipende dalla dichiarazione e dalla lista ordinata delle
identità degli argomenti.

Per una dichiarazione con membri $m_i:B_i$, scrivi $A_i=\theta(B_i)$
e indica con $V(A)$ l’insieme dei valori del tipo $A$. Fissato il nome
concreto $D[\ldots]$, distingui due costruzioni.

* **Struttura.** Un valore assegna a ciascun campo $m_i$ un valore di
  $V(A_i)$. È un prodotto con campi nominati. Per costruirlo verifica che
  l’insieme dei nomi coincida con quello dichiarato e che ciascun valore
  abbia il tipo del suo campo. La proiezione su $m_i$ restituisce quel
  valore, anche quando il costruttore elenca i campi in ordine inverso.
* **Variante.** Un valore è una coppia $(m_i,v)$ con $v\in V(A_i)$.
  Per un caso privo di dato si usa un insieme con un solo elemento,
  rappresentato dall’assenza di argomento. Si ottiene una somma disgiunta.
  Per [esaminare](varianti.md) il valore controlla ogni caso una volta,
  estendendo $\Gamma$ col dato attivo nel solo ramo che lo riceve. Tutti
  i rami devono dare lo stesso tipo. Il calcolo sceglie il ramo $m_i$
  e vi lega $v$ quando è previsto.

**Proprietà dimostrata.** La proiezione di una struttura costruita secondo
la prima regola conserva il tipo assegnato al campo. Infatti, la presenza
e l’unicità di $m_i$ danno esattamente un dato da selezionare e la premessa
sul costruttore lo colloca in $V(A_i)$. Per una variante la stessa unicità
riguarda il ramo. La disgiunzione conserva l’etichetta anche quando due
casi portano il medesimo intero. Così un codice di guasto 3 si distingue
da una lettura 3.

Per dati ricorsivi interpreta queste equazioni per costruzioni finite
a partire dai casi di base. Una capienza limita le costruzioni ammesse e
aggiunge un obbligo sul percorso di ogni costruzione. Per i profili
[senza capienza dichiarata](alberi.md) controlla anche la forma dei figli
e la discesa strutturale.

## Quali istanze controlla il compilatore

Per una chiamata a $f[X_1,\ldots,X_k](x_1:B_1,\ldots,x_n:B_n)$ con
ritorno $C$, risolvi prima gli argomenti di tipo. Ogni espressione
$e_i$ deve avere il tipo $\theta(B_i)$. Il risultato ha tipo $\theta(C)$.
Per usare la garanzia occorre inoltre dimostrare i requisiti sui valori
effettivi. Per `scambia[Intero, Logico]` la sostituzione trasforma
`Coppia[U, T]` in `Coppia[Logico, Intero]` con entrambe le posizioni
scambiate in un solo passo.

**Comportamento di `talec`.** Il compilatore controlla il corpo della
funzione generica per le specializzazioni concrete richieste nel modulo.
Prova a confrontare un valore di tipo `T` con lo zero intero.

```tale
funzione nullo[T](v: T) restituisce Intero
    garantisce { risultato == 0 o risultato == 1 }
{ se v == 0 { 1 } altrimenti { 0 } }

pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == 0 o risultato == 1 }
{ nullo[Intero](x) }
```

L’unica istanza usa due interi nel confronto. Nella variante seguente
l’argomento effettivo ha proprio il tipo richiesto dalla chiamata. Il
confronto interno riceve invece un logico e un intero.

```tale rifiuta: qui serve «Logico», ho trovato «Intero»
funzione nullo[T](v: T) restituisce Intero
    garantisce { risultato == 0 o risultato == 1 }
{ se v == 0 { 1 } altrimenti { 0 } }

pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == 0 o risultato == 1 }
{ nullo[Logico](x == 0) }
```

**Proposta per la verifica di una dichiarazione isolata.** Per pubblicare
una prova valida per ogni tipo ammesso occorre controllare il corpo con
$T$ arbitrario sotto le sole operazioni dichiarate per $T$, poi dimostrare
che ogni sostituzione ammessa conserva il giudizio. Il secondo programma
fornisce un controesempio alla generalizzazione della verifica del primo.
Una prova per la sola istanza intera deve indicare esattamente tale istanza.

## Contare le parole di una firma

Una parola contiene 64 bit. Un `Intero` ne usa una, come un `Logico`
rappresentato da 0 o 1. Nella riga di ingresso segui i parametri della
firma e, per ogni struttura, i campi nell’ordine di dichiarazione.
Applica la regola anche ai campi annidati. Una coppia di punti con due
coordinate intere ciascuno richiede quattro parole.

| Limite per i dati a dimensione fissa | Massimo |
| --- | ---: |
| Tipi dichiarati nel modulo | 16 |
| Campi o alternative per dichiarazione | 128 |
| Tipi composti concreti dopo la sostituzione dei parametri | 256 |
| Caratteri del nome di un tipo dopo la sostituzione, incluse parentesi e virgole | 1024 |
| Parole per un tipo, compreso il risultato | 128 |
| Parole complessive dei parametri in ingresso | 256 |

Per una [variante](varianti.md) conta anche l’indice del caso e i posti
riservati ai dati inattivi. Per un insieme di byte locali con accessi in
scrittura usa uno [spazio](memoria.md).

## Applicare una funzione a una o due sequenze

`Sequenza di Intero` permette di eseguire lo stesso calcolo per ogni
posizione. Con due ingressi, la prima colonna contiene i valori della
prima sequenza e la seconda quelli della seconda. Salva in `scarto.tale`.

```tale
pubblica funzione scarto(misure: Sequenza di Intero, basi: Sequenza di Intero)
    restituisce Sequenza di Intero
{
    per ogni (misura, base) in (misure, basi) calcola differenza(misura, base)
}

funzione differenza(x: Intero, y: Intero) restituisce Intero
    richiede { 0 <= x e x <= 100 }
    richiede { 0 <= y e y <= 100 }
    garantisce { risultato + y == x }
{
    x - y
}
```

```sh
printf '12 7\n7 12\n8 8\n' | ./talec scarto.tale
```

Ottieni 5, −5 e 0. Con `101 7` il primo requisito fallisce. Con un solo
ingresso scrivi per esempio `per ogni (x) in (dati) calcola doppio(x)`
e fornisci un intero per riga.

La funzione pubblica contiene solo questa regola. Gli elenchi indicano
nell’ordine i nomi locali, le sequenze della firma e gli argomenti della
chiamata. Ripeti i nomi locali nello stesso ordine anche se la funzione
privata usa altri nomi. Scrivi i requisiti e le garanzie sulla privata,
che riceve un intero per colonna e produce un intero. La verifica riguarda
una posizione alla volta. Il risultato conserva lunghezza e ordine.

## Scegliere fra una condizione e un importo

Supponi di dover arrotondare una frazione di euro alla moneta intera più
vicina, con i cinquanta centesimi arrotondati in alto. La decisione della
privata è logica. L’operazione pubblica restituisce la quantità da aggiungere
alla parte intera. Salva il modulo come `arrotonda.tale`.

```tale
pubblica funzione arrotonda(centesimi: Intero da 0 a 99) restituisce Intero da 0 a 1
    garantisce { risultato == se centesimi >= 50 { 1 } altrimenti { 0 } }
{
    se metà(centesimi) { 1 } altrimenti { 0 }
}

funzione metà(x: Intero) restituisce Logico
    garantisce { risultato == (x >= 50) }
{
    x >= 50
}
```

```sh
printf '0\n49\n50\n99\n' | ./talec arrotonda.tale
```

Attendi 0, 0, 1 e 1. L’intervallo `Intero da 0 a 1` contiene esattamente due
valori. Per ciascuno puoi fare somme o prodotti. Usare direttamente un tale
numero come guardia produce lo stesso errore che ottieni togliendo la chiamata
in questo esempio.

```tale rifiuta: serve una condizione
pubblica funzione arrotonda(centesimi: Intero da 0 a 99) restituisce Intero da 0 a 1
    garantisce { risultato == se centesimi >= 50 { 1 } altrimenti { 0 } }
{
    se centesimi { 1 } altrimenti { 0 }
}
```

La diagnosi indica il dato dopo `se`. Cambia la guardia in `centesimi >= 50`
oppure riusa `metà` insieme alla sua dichiarazione. Un confronto tra due
logici, per esempio `risultato == (x >= 50)` nella funzione privata, esprime
l’uguaglianza dei valori di verità.

## Che cosa distingue due tipi con gli stessi campi?

In un preventivo la quantità e il costo possono occupare una sola parola
ciascuno. Per impedire di scambiarli prima del calcolo assegna un nome a
ogni struttura. Con prezzo unitario pari a uno il costo ripete la quantità.

```tale
struttura Quota { numero: Intero }
struttura Costo { numero: Intero }

pubblica funzione preventivo(q: Quota) restituisce Costo
    garantisce { risultato.numero == q.numero }
{
    Costo { numero: q.numero }
}
```

Il costruttore rende visibile il passaggio da una quantità a un prezzo.
Il nome del tipo fa parte dell’identità del valore. Anche a parità di nome
del campo, dimensione e contenuto, il risultato deve avere il tipo della firma.

```tale rifiuta: qui serve «Costo»
struttura Quota { numero: Intero }
struttura Costo { numero: Intero }

pubblica funzione preventivo(q: Quota) restituisce Costo
    garantisce { risultato.numero == q.numero }
{
    q
}
```

Il controllo si arresta su `q`. Z3 non deve decidere se due nomi di
struttura sono intercambiabili. Se invece costruisci il tipo corretto ma
scrivi `numero: 0`, il corpo è ben tipato e serve la garanzia per escludere
l’errore. Per due unità diverse in una funzione generica segui il tipo
assegnato a ciascun parametro prima di contare le parole.

## Estremi che cambiano con l’ingresso

Per tre posti esistono quattro confini. Prima di leggere il primo elemento
il cursore vale 0 e dopo aver letto l’ultimo vale 3. Con una fila vuota
rimane solo il confine 0. La funzione seguente calcola il numero di posti
che separano il cursore dalla fine.

```tale
pubblica funzione posizioni(n: Intero da 0 a 4, p: Intero da 0 a n)
    restituisce Intero da 0 a n
{
    n - p
}
```

| Lunghezza n | Cursori ammessi p | Risultati nello stesso ordine |
| --- | --- | --- |
| 0 | 0 | 0 |
| 1 | 0, 1 | 1, 0 |
| 4 | 0, 1, 2, 3, 4 | 4, 3, 2, 1, 0 |

Come si dimostrano i limiti del risultato? Sappiamo che `p` arriva al più
a `n`, quindi `n - p` è almeno zero. Sappiamo anche che `p` è almeno zero,
quindi `n - p` arriva al più a `n`. Entrambi gli estremi si possono ottenere.
Con il cursore in fondo restano zero posti. Con il cursore all’inizio
restano tutti e `n` i posti. Per una fila vuota le due situazioni coincidono.

L’ordine dei parametri conta. Quando incontra `p`, il lettore conosce già
`n` e può usarlo per fissare l’estremo superiore. Lo conosce anche quando
legge il tipo del risultato. Prova a far dipendere i due parametri l’uno
dall’altro.

```tale rifiuta: parametro precedente
pubblica funzione posizioni(n: Intero da 0 a p, p: Intero da 0 a n)
    restituisce Intero da 0 a n
{
    n - p
}
```

Come passi dai confini alle posizioni leggibili? Aggiungi `richiede { p < n }`.
Con `n = 0` manca una posizione ammessa, mentre la coppia (1, 0) resta nel
dominio. Per usare un estremo negativo, dichiara `costante minimo: Intero = -3`
e scrivi `da minimo a 0`. Il [segno dell’estremo](grammatica.md#intervalli-dipendenti)
può precedere un numero, per esempio `-3`. Il lettore rifiuta `-minimo`.

Gli [intervalli dipendenti](dipendenti.md) interpretano questo esempio
come una famiglia di insiemi, uno per lunghezza. I nomi matematici per
indici e confini appartengono alla teoria proposta. Per il programma
corrente scrivi `Intero da` e usa i [contratti](contratti.md) per
precisare il calcolo.

## Raffinamenti componibili di R1

**Proposta R1.** Vuoi controllare che una quantità stia in un byte,
oppure vuoi distinguere un byte da ogni altro dato di pari ampiezza?
Nel primo caso basta un vincolo sull’intero. Nel secondo occorre anche
l’identità introdotta da [`tipologia`](tipologia.md). Confronta le prime
due righe e segui poi l’uso degli intervalli nei campi e nelle alternative.
In questo esempio il modulo dichiara il proprio `Byte` secondo la
[specifica della libreria](libreria.md).

```text
tipo Ottetto64 = Intero64 da 0 a 255
tipologia Byte { valore: Intero da 0 a 255 }
tipo NonNegativo = Intero dove x { x >= 0 }
tipo Posizione(n: NonNegativo) = NonNegativo dove i { i < n }
tipo Confine(n: NonNegativo) = NonNegativo dove p { p <= n }
tipologia Batteria {
    struttura { carica: Intero64 da 0 a 100, disponibile: Logico }
}
tipologia Risposta[T] {
    variante { Valore(T), Guasto(Intero64 da 1 a 9), Assente }
}
```

**Formazione.** Un alias ha un’unica definizione aciclica. Leggi i parametri
interi in ordine, controlla il tipo di ogni indice effettivo e sostituiscilo
evitando la cattura. L’espansione è trasparente. Se `x` ha tipo `Ottetto64`,
puoi usarlo come `Intero64`. Se `b` ha tipo `Byte`, scrivi `b.valore` per
ottenere la componente di base `Intero`. Per costruire il byte da `x` scrivi
`Byte { valore: estendi(x) }`. La prova dei limiti segue dall’intervallo
di `x`. Scrivere direttamente `x` dove è atteso un `Byte` fallisce anche
quando `x` vale 42, come per [Quota e Costo](#che-cosa-distingue-due-tipi-con-gli-stessi-campi).

Un raffinamento conserva base e operazioni. Per una base intera $B$ già
formata e un vincolo puro e totale $P$ ben formato sotto $x:B$, ottieni

$$
S_{B[P]}(\rho)=\{v\in S_B(\rho)\mid P(\rho,v)\}.
$$

Espandi più vincoli sulla stessa base per congiunzione. Il nome dopo
`dove` lega il valore solo fra le sue graffe. Per campi e alternative
consenti costanti e variabili di tipo dichiarate, escludendo dipendenze
fra campi fratelli. Nelle firme ammetti anche parametri interi precedenti,
nel ritorno tutti gli ingressi interi. Per una vista ammetti il raffinamento
sui parametri interi associati. Le [regole del prestito](viste.md) provano
separatamente la relazione con la vista effettiva. Un argomento di tipo
raffinato mantiene il vincolo in ogni sostituzione. Le istanze composte
restano invarianti nei propri argomenti, salvo conversione definizionale.

Nella firma privata `leggi(n: NonNegativo, i: Posizione(n))` il nome `n`
è visibile quando si forma il tipo di `i`. Scambiando i due parametri
si ottiene un errore sul riferimento a `n` prima di cercare una prova.
Con `n` pari a zero il tipo `Posizione(n)` è ben formato e vuoto. Se
`n` è libero, la coppia (1, 0) testimonia il dominio. La firma
`leggi(n: Intero da 0 a 0, i: Posizione(n))` fallisce alla verifica
del dominio. Per l’estremo superiore di un parametro come `usati` in
`residuo` è sufficiente il nome `totale` dichiarato alla sua sinistra.

Le [famiglie nominali](dipendenti.md#indice-e-taglio) `Indice(n)` e
`Taglio(n)` ammettono nel campo `valore` gli stessi interi di `Posizione(n)`
e `Confine(n)` a parità di lunghezza. Nella versione nominale anche la
lunghezza è un elemento di `Naturale`. Una funzione che riceve un indice
richiede il dato costruito con il nome appropriato anche quando la verifica
dei limiti si riduce alla stessa disuguaglianza.

**Frammento iniziale.** Controlla dopo la risoluzione dei nomi. Nei predicati
dei raffinamenti con `dove` usa interi matematici con numerali, costanti,
nomi interi, opposto, somma, sottrazione e prodotti con almeno un fattore
costante. Componi confronti con le costanti logiche e i connettivi. Per
gli argomenti di alias usa la [produzione `indice`](grammatica.md#spazi-e-prestiti-locali).
Rifiuta con la
posizione del primo nodo escluso prodotti fra variabili, chiamate anche
ricorsive, letture, quantificatori espliciti e ogni altra operazione.
Un prodotto fra due interi variabili resta lecito nel corpo sotto gli
[obblighi della sua base](algebra.md). Per una procedura automatica
di aritmetica lineare intera senza quantificatori occorre che anche le
ipotesi tradotte appartengano al frammento. Altrimenti una prova può
richiedere lemmi ulteriori. Una ricerca interrotta lascia l’obbligo aperto.
Il controllo di una derivazione finita segue le regole del
[nucleo](prove.md). La validità quantifica sugli ambienti ammessi.

**Introduzione e uso.** Quando un valore $v$ della base raggiunge una
destinazione raffinata devi provare $P[v/x]$ sotto le condizioni del
percorso. Alla proiezione, nel ramo attivo o all’ingresso puoi assumere
questa formula. La cancellazione del vincolo conserva il dato. Registra
l’origine della richiesta e la destinazione in caso di fallimento.

| Dato R1 | Controllo alla costruzione e alla lettura esterna | Uso o variazione da respingere |
| --- | --- | --- |
| `Ottetto64` | 255 appartiene a $I_{64}$ e soddisfa entrambi i limiti | 256 eccede il massimo. La somma di due byte può richiedere un risultato più ampio. |
| `NonNegativo` | 0 soddisfa il predicato | −1 lo viola. Il canale deve poter rappresentare interi di precisione arbitraria o dichiarare il proprio limite. |
| `Posizione(n)`, `Confine(n)` | Sostituisci 0 a $n$. Il confine 0 soddisfa $0\leq 0$ | La posizione 0 richiederebbe $0<0$. Con $n=1$ è ammessa. |
| `Batteria` | Verifica carica 100 e disponibilità vera, codificata con 1 | Rifiuta 101 anche a batteria indisponibile. Un requisito locale di carica positiva vale solo nella funzione che lo dichiara. |
| `Risposta[Intero64]` | `Risposta[Intero64].Guasto(1)` produce le parole `1 0 1` | `1 0 0` viola l’intervallo attivo. `2 0 0` rappresenta `Assente`. Rifiuta `2 0 1` per riempimento invalido. |

**Derivazione.** Nell’esame di `Risposta[Intero64]` usa
`caso Valore(v) { v }`, `caso Guasto(c) { -c }` e `caso Assente { 0 }`.
Dal costruttore attivo o dalla decodifica valida segue $1\leq c\leq9$.
Cambiando segno ottieni $-9\leq-c\leq-1$, quindi l’opposto è sicuro.
Omettendo `Assente` manca la copertura statica. Due valori della variante
sono uguali se coincidono tipo nominale, etichetta e dato attivo. Per
[decodificare](varianti.md) controlla prima l’etichetta, poi il dato
selezionato e gli zeri nelle posizioni inattive. Solo il dato selezionato
deve soddisfare il proprio raffinamento.

**Traduzione progressiva.** Espandi gli alias conservando le posizioni
originali. Genera condizioni di ingresso e uscita prima di rimuovere i
vincoli dalla rappresentazione. Introduci poi controlli sui costruttori,
sulle chiamate con viste e sulle istanze generiche. Ogni fase richiede sia
la prova sul sorgente sia la convalida su tutti i canali di entrata.
Per una destinazione priva di supporto rifiuta la firma indicando base e
posizione. Nell’attuale lettore dei composti puoi trascrivere gli intervalli
in requisiti e garanzie espliciti a ogni confine, controllando il caso attivo.
Omettere un solo costruttore richiede una nuova dimostrazione di copertura.

## Generici di R1

**Proposta di revisione.** Una definizione privata deve valere già sotto
i parametri astratti. La [regola `astratto`](grammatica.md#grammatica-differenziale-di-r1)
ammette al più due parametri distinti. Un parametro libero da vincoli
ammette trasporto, legame e costruzioni che lo conservano. Il vincolo
`confrontabile` fornisce uguaglianza decidibile sul tipo e disuguaglianza
per negazione. Il vincolo `additivo` richiede una base intera senza
raffinamenti, il letterale 1 e la somma. Per la somma genera anche il
controllo di sicurezza quando la base è limitata. In R1 `additivo` include
`confrontabile`. Respinta ogni operazione priva di regola nel contesto,
controlla corpo e contratto con le sole ipotesi dichiarate.

```text
tipologia Coppia[T, U] { struttura { primo: T, secondo: U } }

funzione scambia[T: confrontabile, U: confrontabile](p: Coppia[T, U]) restituisce Coppia[U, T]
    garantisce { risultato.primo == p.secondo }
    garantisce { risultato.secondo == p.primo }
{ Coppia[U, T] { primo: p.secondo, secondo: p.primo } }
```

I due vincoli consentono di verificare le due uguaglianze eseguibili.
Per il caso senza vincoli scrivi `scambia[T, U]` e
sostituisci entrambe le garanzie con `garantisce { vero }`. Puoi ancora
dimostrare matematicamente lo scambio per parametri astratti. Infatti le
proiezioni hanno rispettivamente tipi $U$ e $T$ e per la regola del prodotto
selezionano proprio i due dati originali in ordine inverso. Sostituisci
`p.secondo` nel corpo con `p.secondo + 1`. Nessuna regola fornisce la somma
su $U$ arbitrario. Anche se specializzi poi con due interi, la definizione
generale fallisce sul segno `+`. Per un letterale accanto a un parametro
`additivo` si applica la [regola della base nota](algebra.md) per ogni
base ammessa. Un secondo scambio ricompone ogni campo
per la regola di proiezione. La proprietà vale per tutti i prodotti ammessi.

**Obbligo di implementazione.** Prima controlla la derivazione astratta,
poi per ogni uso prova i vincoli dell’istanza, sostituisci simultaneamente
i tipi e verifica capienza, rappresentazione e costo. Mantieni separati
i limiti di specializzazione della macchina. Una definizione ben formata
senza usi concreti in R1 non genera codice. Per collegare la prova generica
a ciascuna immagine resta da verificare la sostituzione sulle operazioni
astratte e la conservazione dei risultati dopo la specializzazione.

Per liste e alberi conserva l’ordine dei figli. Le misure sono zero per
la fine o la foglia e uno più la somma delle misure dei figli per un nodo.
In una lista con capienza due il terzo nodo va respinto. Una lista senza
capienza dichiarata richiede invece dati finiti, una visita dei figli
propri e una misura strettamente decrescente. Per `mappa` su due colonne
di lunghezza $n$, produci alla posizione $i$ il risultato della privata
sui due elementi in posizione $i$. Una colonna di lunghezza diversa
impedisce di formare il lotto. Il dominio degli indici di uscita coincide
con quello di ingresso, quindi la lunghezza resta $n$ anche per $n=0$
quando il canale ammette il lotto vuoto.
