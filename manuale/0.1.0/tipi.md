<!-- SPDX-License-Identifier: Apache-2.0 -->

# Tipi, strutture e generici

Un sensore spento e un sensore che misura zero inviano lo stesso numero.
Per interpretarli serve anche una risposta alla domanda «è acceso?».
Una struttura conserva insieme le due informazioni e permette di nominarle
nel contratto.

## Intero e Logico

Nell’[algebra di TALE](algebra.md) della specifica 0.1.0, `Intero` è il tipo
puro astratto degli interi matematici $\mathbb Z$. Puoi sempre aggiungere
uno a un intero. `Intero64` è il sottoinsieme degli interi da
−9 223 372 036 854 775 808 a 9 223 372 036 854 775 807 inclusi.
Ogni suo valore ha una rappresentazione in una parola a 64 bit con segno.

Nelle garanzie, nelle misure e nelle prove, un valore di `Intero64` si usa in `Intero`
per inclusione. Per assegnare un valore di `Intero` a `Intero64` occorre
dimostrare che appartiene all’intervallo. Nel corpo, ogni operazione
aritmetica su `Intero64` deve produrre un valore rappresentabile lungo
ogni percorso eseguito. In `(x + 1) - 1` con `x` al massimo di `Intero64`
la prima somma esce dall’intervallo, anche se la formula matematica vale `x`.

Anche nei requisiti eseguibili ogni operazione su `Intero64` deve essere
sicura per tutti gli ingressi che la raggiungono. Vedi il
[caso al limite](espressioni.md#percorsi-e-limiti-degli-interi).

`Logico` ha due valori, `vero` e `falso`. Un confronto come `dato > 0`
produce un logico. Una condizione richiede proprio questo tipo. Per testare
un intero diverso da zero scrivi `dato != 0`. Per ottenere un intero da un
logico scegli esplicitamente i due risultati con `se acceso { 1 } altrimenti { 0 }`.

Nella firma pubblica di un calcolo singolo usa interi o tipi composti
concreti. Per esporre un logico racchiudilo in un campo o nel dato di una
[variante](varianti.md). Una funzione privata può restituire direttamente
un `Logico`. Per riceverlo come parametro usa una [firma tipata](grammatica.md)
in un modulo con tipi composti o generici. Nelle firme scalari ordinarie
ogni parametro ha base `Intero` o `Intero64`.

## Delimitare un intero nella firma

Per una base intera `T`, la firma `T da minimo a massimo` seleziona i valori di
`T` compresi fra gli estremi inclusi. La base delle operazioni resta `T`.
Un estremo può essere un numero intero con segno facoltativo, una costante intera del
modulo oppure un parametro intero che lo precede nella firma. Sul risultato
puoi riferirti a tutti i parametri interi. Per esempio, con
`lunghezza: Intero da 1 a 1024` puoi poi scrivere
`posizione: Intero da 1 a lunghezza`, come in [indice](funzioni.md).

Per un solo valore usa due estremi uguali, per esempio `Intero da -3 a -3`.
Se due estremi costanti sono invertiti, il lettore segnala un intervallo
vuoto. Il segno si applica al numero. Per un estremo calcolato come
`lunghezza - 1` esprimi invece il confronto in una [clausola](contratti.md).

Gli intervalli si scrivono nei parametri interi e sul risultato intero
delle funzioni scalari ordinarie. Le firme con viste, i generici, i tipi
composti e le sequenze conservano la propria sintassi.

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

Davanti a un numero puoi scrivere un segno facoltativo.
Per una costante negativa dichiara `costante minimo: Intero = -3` e usa
`da minimo a 0`. Il prefisso `-minimo` e il calcolo `n - 1` non rientrano
nella sintassi degli estremi. Per limitare una posizione a quelle
effettivamente leggibili aggiungi `richiede { p < n }`. Ora n uguale a
zero non ammette posizioni, ma (1, 0) resta nel dominio.

Gli [intervalli dipendenti](dipendenti.md) interpretano questo esempio
come una famiglia di insiemi, uno per lunghezza. I nomi matematici per
indici e confini appartengono alla teoria proposta. Per il programma
corrente scrivi `Intero da` e usa i [contratti](contratti.md) per
precisare il calcolo.
