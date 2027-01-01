<!-- SPDX-License-Identifier: Apache-2.0 -->

# Contratti e dimostrazioni

Un contratto risponde a due domande. Quali ingressi accetta la funzione?
Che cosa deve valere per il risultato su ciascuno di quegli ingressi?
Per capire se manca una condizione, cerca un calcolo sbagliato che rispetti
tutte le garanzie.

## Descrivere il risultato

```tale
pubblica funzione massimo(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato >= primo }
    garantisce { risultato >= secondo }
    garantisce { risultato == primo o risultato == secondo }
{
    se primo > secondo { primo } altrimenti { secondo }
}
```

Per 3 e 7 le prime due garanzie ammettono anche 100. La terza obbliga a
scegliere uno dei dati e resta soltanto 7. A parità di dati lo stesso
valore soddisfa entrambe le alternative.

Salva l’esempio in `massimo.tale` e lancia `./talec massimo.tale --verifica`.
Per provocare un errore, modifica nel solo corpo `>` in `<`. Il programma
sceglie il minore. Ogni coppia di interi diversi viola almeno una delle
prime due garanzie. La diagnosi indica una clausola e una coppia concreta.
Con due numeri uguali la modifica passerebbe inosservata in una prova
su quel singolo ingresso.

## Ordinare le clausole

Per una funzione scalare scrivi le clausole dopo la firma in questo ordine.
Ciascuna racchiude un blocco fra graffe.

| Clausola | Quante | Significato |
| --- | --- | --- |
| `richiede` | Zero o più | Condizione logica sugli ingressi |
| `diminuisce` | Una per funzione ricorsiva | Misura intera di [terminazione](ricorsione.md) |
| `garantisce` | Una o più, facoltative se il risultato ha un intervallo | Proprietà logica dell’esito su tutto il dominio |
| `dimostra` | Zero o più | Passo logico da provare prima delle garanzie |

L’ultimo blocco contiene il calcolo. `risultato` indica il valore di quel
blocco, con il tipo dichiarato dopo `restituisce`. È disponibile in
`garantisce` e `dimostra`. Un uso dentro `richiede` o nel calcolo stesso
produce una diagnosi. Puoi usare [legami locali](espressioni.md) in ciascuna
clausola. Ogni legame termina alla chiusura del proprio blocco.

## Stabilire il dominio

```tale
pubblica funzione successivo(n: Intero) restituisce Intero
    richiede { n >= 0 }
    richiede { n <= 9 }
    garantisce { risultato >= 1 e risultato <= 10 }
    garantisce { risultato == n + 1 }
    dimostra { risultato > n }
{ n + 1 }
```

I requisiti valgono insieme nell’ordine scritto. Qui il dominio contiene
i dieci interi da 0 a 9. Senza limiti sui parametri né clausole `richiede`,
il requisito implicito è `0 == 0`. Ogni ingresso rappresentabile del tipo
dichiarato è allora ammesso. Sostituisci 9 con −1 e il dominio diventa vuoto.
Il verificatore richiede almeno un testimone ammesso, anche per una
funzione privata.

I requisiti devono poter decidere in sicurezza se accettare qualunque
ingresso, compreso quello che verrà escluso. Per proteggere `n + 1`
scrivi prima `richiede { n < 9223372036854775807 }` e poi l’eventuale
requisito che calcola la somma. Il secondo requisito viene valutato
soltanto se il primo è vero.

## Leggere il contratto nella firma

In `successivo` puoi spostare i due requisiti e la prima garanzia nella
firma usando gli [intervalli inclusivi](tipi.md). Mantieni l’uguaglianza
e il passo di prova.

```tale
pubblica funzione successivo(n: Intero da 0 a 9) restituisce Intero da 1 a 10
    garantisce { risultato == n + 1 }
    dimostra { risultato > n }
{ n + 1 }
```

TALE controlla gli intervalli dei parametri nell’ordine della firma,
poi le clausole `richiede` nell’ordine scritto. Se aggiungi
`richiede { n + 1 <= 9 }`, il controllo della somma riguarda solo gli
interi da 0 a 9. Il nuovo dominio va da 0 a 8.

L’intervallo di ritorno aggiunge la garanzia
`risultato >= 1 e risultato <= 10`. Con il solo `restituisce Intero` serve
almeno una clausola `garantisce`. Con l’intervallo sul risultato puoi
ometterle tutte. Riparti dall’esempio senza requisiti aggiuntivi, togli il blocco
e cambia il corpo in `{ 10 }`. Anche il passo `risultato > n` resta vero,
ma per 0 ottieni 10 anziché 1.

Un limite può dipendere da un altro parametro. Con `n: Intero` e
`p: Intero da 0 a n` la coppia (0, 0) è un testimone. Per `n = -1`
manca un valore ammesso di `p`. Aggiungendo `richiede { n < 0 }` elimini
tutte le coppie. Sul risultato basta invece un solo ingresso ammesso
con estremi invertiti per smentire la promessa. Per esempio, con
`n: Intero da 0 a 1` e `restituisce Intero da n a 0` nessun calcolo
può soddisfare il contratto per 1.

## Dare un nome a una condizione

```tale
predicato tra_zero_e(n: Intero, limite: Intero) {
    n >= 0 e n <= limite
}

predicato minuto(m: Intero) {
    tra_zero_e(m, 59)
}

pubblica funzione seguente(minuti: Intero) restituisce Intero
    richiede { minuto(minuti) }
    garantisce { minuto(risultato) }
    garantisce { minuti == 59 implica risultato == 0 }
    garantisce { minuti < 59 implica risultato == minuti + 1 }
{
    se minuti == 59 { 0 } altrimenti { minuti + 1 }
}
```

Il predicato `minuto` esprime la stessa condizione all’ingresso e all’uscita.
Per 58 il risultato è 59. Per 59 il risultato torna a zero. Il solo vincolo
`minuto(risultato)` ammetterebbe anche una funzione che dà sempre zero.

Dichiara i predicati nel file prima delle funzioni. Ciascuno riceve uno
o due interi e produce una condizione. Usa ogni parametro. Puoi riferirti
a costanti del file, ad abbreviazioni locali e a predicati già definiti.
Scegli un nome distinto dalle funzioni, dai parametri del predicato e dai
valori logici. Il predicato resta nel file che lo dichiara.

Il lettore sostituisce simultaneamente i parametri nella formula. Passa
nomi interi o numeri. Se scrivi `minuto(minuti + 1)` la diagnosi chiede
un nome o una costante intera. Nella garanzia puoi usare direttamente
`minuto(risultato)`. La formula espansa segue le regole aritmetiche
del punto in cui compare. Una [funzione privata](funzioni.md) che
restituisce `Logico` ha invece un proprio contratto e si chiama nel corpo.

## Seguire la verifica

1. Il verificatore controlla la sicurezza dei requisiti e cerca un ingresso
   che li soddisfi tutti.
2. Sugli ingressi ammessi controlla ogni operazione eseguita nel corpo,
   inclusi gli intermedi. Tiene conto del ramo scelto e degli operandi
   saltati dalle [operazioni logiche](espressioni.md). A ogni chiamata
   verifica gli argomenti e il dominio della funzione chiamata.
3. Prova i passi `dimostra` nell’ordine scritto. Ciascun passo provato
   diventa disponibile per quelli successivi e per le garanzie.
4. Per ogni garanzia, inclusi i limiti del risultato nella firma, cerca un
   ingresso ammesso che la renda falsa. La prova riesce quando ha escluso
   ogni violazione.

Nelle garanzie e nei passi di prova le operazioni lavorano sugli interi
matematici. Per esempio, una garanzia può confrontare i quadrati di due
numeri anche se il prodotto supera i 64 bit. Nel calcolo eseguito ogni
intermedio deve rientrare nei limiti. In `successivo` prova a sostituire
il passo con `dimostra { risultato > n + 1 }`. Il passo falso blocca
la verifica anche se le due garanzie sono vere.

## Capire un rifiuto

| Esito | Che cosa controllare |
| --- | --- |
| Errore di lettura o di tipo | Controlla la posizione indicata, l’ordine delle clausole e il tipo dell’espressione. |
| Dominio vuoto | Cerca un dato che soddisfi insieme tutti i requisiti. |
| Controesempio | Sostituisci i dati indicati nella guardia e segui solo il percorso selezionato. |
| Prova inconclusa | L’obbligo resta aperto. Isola la formula e cerca un passo intermedio dimostrabile. |
| Errore dello strumento | Controlla il comando e la disponibilità del risolutore con `z3 -version`. |

Se il controesempio riguarda una chiamata, controlla il contratto della
privata. Chi chiama può usare solo le garanzie pubblicate dalla funzione,
anche se il corpo realizza una proprietà più forte. Ogni esito rimasto
aperto impedisce la firma. Una verifica riuscita copre tutte le promesse
scritte. Per controllarne la precisione, altera una soglia nel calcolo
lasciando fisse le clausole e cerca il primo ingresso su cui la risposta
dovrebbe cambiare.
