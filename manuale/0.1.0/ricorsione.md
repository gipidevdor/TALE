<!-- SPDX-License-Identifier: Apache-2.0 -->

# Ricorsione e misure

Una chiamata ricorsiva risolve una parte del problema. Scrivi quale quantità
cala e quale proprietà del risultato serve quando la chiamata termina.
Per dati che si consumano un nodo alla volta vedi [Liste e alberi](alberi.md).

## Trasferire una quantità

Nel [profilo eseguibile](specifica.md#valori-e-rappresentazioni-nella-0-1-0)
`Intero` indica qui la base con segno a 64 bit. `trasferisci` lavora anche
con una destinazione negativa. Puoi leggerla come il saldo di un conto
a cui aggiungi un’unità per volta. A ogni passo trasferisci un’unità
dall’origine alla destinazione.
L’origine misura il lavoro rimasto. La somma dei due saldi indica quanto
troverai nella destinazione alla fine. Nel corpo ogni incremento della destinazione
deve essere rappresentabile [su 64 bit](specifica.md#valori-e-rappresentazioni-nella-0-1-0).
Nella garanzia puoi sommare le due quantità sugli [interi matematici](algebra.md).

```tale
pubblica funzione trasferisci(origine: Intero, destinazione: Intero) restituisce Intero
    richiede { origine >= 0 e destinazione <= 9223372036854775807 - origine }
    diminuisce { origine }
    garantisce { risultato == origine + destinazione }
{
    se origine == 0 { destinazione }
    altrimenti { trasferisci(origine - 1, destinazione + 1) }
}
```

Segui `trasferisci(2, 7)`. La misura conta le unità rimaste da trasferire.
La somma delle quantità rimane costante.

| Origine | Destinazione | Misura | Somma | Scelta |
| --- | --- | --- | --- | --- |
| 2 | 7 | 2 | 9 | Trasferisci un’unità |
| 1 | 8 | 1 | 9 | Trasferisci un’unità |
| 0 | 9 | 0 | 9 | Restituisci 9 |

Perché il passo è sicuro per tutti gli ingressi ammessi? Nel secondo ramo
sai che `origine` è diversa da zero e il requisito la vuole non negativa.
Puoi quindi sottrarre 1. Il secondo confronto del requisito assicura che
alla destinazione si possano aggiungere tutte le unità rimaste. Dopo il
passo lo spazio libero diminuisce di uno, come il numero di unità da
trasferire. Anche la nuova coppia soddisfa il requisito.

Controlla infine il requisito stesso. Se l’origine è negativa, `e` interrompe
la valutazione al primo confronto. Così si evita di sottrarre un numero
negativo al massimo di `Intero64`.

```sh
printf '0 7\n2 7\n' | ./talec esempi/trasferisci.tale
```

Attendi 7 e 9. Su una copia sostituisci il richiamo con
`trasferisci(origine, destinazione)`. Con l’ingresso `1 0` i nuovi dati sono ammessi,
ma la misura rimane 1. Se invece passi `origine - 1, destinazione`,
la misura scende e il risultato a 1 e 0 diventa 0. La prima modifica
viola la terminazione, la seconda la garanzia.

Considera ora il confine $M=2^{63}-1$. Con origine 1 e destinazione $M-1$
l’ultimo passo è ammesso e restituisce $M$. Sostituisci solo la destinazione
con $M$. La condizione $M\le M-1$ è falsa e la chiamata si ferma già
all’ingresso. Inverti poi i due confronti del requisito. Su $(-1,0)$ il
primo confronto tenterebbe di calcolare $M-(-1)$ prima di sapere che
l’origine è negativa. Il controllo della sicurezza del requisito respinge
questa versione.

## Scegliere una misura

Nella ricorsione su interi dichiara `diminuisce { espressione }` dopo
i requisiti e prima delle garanzie. Nella visita di una [lista o di un
albero](alberi.md) la struttura offre già una misura e puoi aggiungere
un’espressione per chiedere una verifica ulteriore.
L’espressione intera dei parametri ha valore matematico.
Per ogni ingresso ammesso deve essere non negativa. Per applicare il contratto su un arco del gruppo ricorsivo occorrono tre
condizioni sul percorso in cui si raggiunge la chiamata.

1. Il percorso e il calcolo degli argomenti sono definiti nella base scelta.
2. Gli argomenti soddisfano i requisiti della funzione chiamata.
3. La misura del destinatario sui nuovi argomenti è non negativa e
   strettamente minore di quella del chiamante sui suoi dati iniziali.

A quel punto la [verifica](verifica.md) può usare le garanzie del richiamo
come ipotesi induttiva. Ogni figlio ha un proprio obbligo. Due fratelli
possono avere la stessa misura perché il confronto avviene col padre.
Una misura costante fallisce al primo richiamo raggiungibile.

**Passo induttivo.** Perché puoi usare la promessa della chiamata pur
dovendo ancora dimostrare la funzione intera? Considera insieme tutte le
funzioni del gruppo. Supponi che su ogni dato ammesso con misura minore di
$n$ ciascuna termini in sicurezza e mantenga la promessa. Prendi una visita
di misura $n$. Per ogni chiamata raggiunta i tre controlli ti autorizzano ad
applicare l’ipotesi. La promessa appena ottenuta può giustificare la guardia
o gli argomenti della visita successiva. Dopo l’ultimo richiamo restano solo
passi locali che hai giustificato in sicurezza. Dimostra la promessa del
padre e chiudi l’induzione. A misura zero ogni richiamo raggiunto esigerebbe
un naturale minore di zero. Rimangono quindi soltanto i percorsi senza figli.

Quando gli indici crescono, misura la distanza dall’arrivo. In questo
esempio due quantità aumentano insieme.

```tale
pubblica funzione segmento(inizio: Intero, fine: Intero, somma: Intero) restituisce Intero
    richiede { 0 <= inizio e inizio <= fine e fine <= 1000000 e somma >= 0 e somma <= 1000000 + inizio }
    diminuisce { fine - inizio }
    garantisce { risultato == somma + 2 * (fine - inizio) }
{
    se inizio == fine { somma }
    altrimenti { 1 + segmento(inizio + 1, fine, somma + 1) }
}
```

Con `1 5 2` la distanza iniziale è 4. La prima chiamata riceve `2 5 3`.
A ogni passo crescono sia `inizio` sia `somma` e la distanza diminuisce di 1.
Al termine, `segmento(5, 5, 6)` restituisce 6.

Rileggi ora `1 + segmento(...)`. Ciascuna delle quattro chiamate in attesa
deve ancora aggiungere 1 al valore che riceve. I risultati al ritorno sono
7, 8, 9 e 10. Il fattore 2 della garanzia tiene conto di entrambe le
aggiunte per passo, una nell’argomento `somma + 1` e una al ritorno.

Controlla adesso il calcolo su tutti gli ingressi. Indica con $i,f,a$ i
tre parametri e poni $L=10^6$. Dal requisito ottieni

$$
0\le a+2(f-i)\le L+i+2f-2i\le3L-i\le3L.
$$

Se $i<f$ allora $i+1\le f$ e $1\le a+1\le L+i+1$.
Sono quindi sicuri sia l’incremento dell’indice sia quello dell’argomento,
e il figlio soddisfa la stessa precondizione. Per l’ipotesi induttiva dà
$(a+1)+2(f-i-1)=a+2(f-i)-1$. Aggiungendo l’ultima unità ottieni proprio
il valore promesso, che per la stima sopra rientra nei limiti. A distanza
zero resta da provare $a=a+2\cdot0$.

## Chiamate in coda e calcoli sospesi

In `trasferisci` il ramo restituisce direttamente l’esito del richiamo.
La versione nativa può riutilizzare i parametri e ripartire con un salto.
In `segmento` rimane da aggiungere uno. Per una somma, un prodotto o una
sottrazione col richiamo a sinistra il compilatore può introdurre un
accumulatore. Deve provare sia il valore finale sia la sicurezza delle
operazioni nel nuovo ordine. Un calcolo equivalente sugli interi matematici
può superare i limiti di `Intero64` in un passaggio intermedio.

Quando servono più risultati, considera questo corpo di Fibonacci.

```tale frammento
se n <= 1 { n }
altrimenti { fibonacci(n - 1) + fibonacci(n - 2) }
```

Per `n = 2` servono prima 1 e poi 0. Sostituendo la guardia con
`n == 0`, a 1 il secondo figlio riceverebbe −1. Il dominio che parte
da zero basta a rifiutare quel percorso. Con tre richiami a distanza
1, 2 e 3 prova la stessa modifica al confine di 2 in `esempi/tribonacci.tale`.

Per l’esempio [Fibonacci](../../esempi/fibonacci.tale) il dominio è
$0\le n\le15$. Le garanzie dichiarano i due valori iniziali e limitano
il risultato fra 0 e $(n+1)^8$. Dagli stessi limiti si ricava la sicurezza
della somma. Per $2\le n\le15$ il primo figlio dà al massimo $n^8$ e il
secondo al massimo $(n-1)^8$. La somma è al più $2\cdot15^8$, entro i 64 bit.
Questo controllo giustifica l’operazione. Resta da dimostrare la promessa
del padre. Per $n=2$ entrambi i richiami ricadono nei casi iniziali. Per $3\le n\le15$ si ha
$n^8+(n-1)^8\le(n+1)^8$. Dividi per $(n+1)^8$. I due rapporti
$n/(n+1)$ e $(n-1)/(n+1)$ crescono al crescere di $n$, quindi basta
controllare $15^8+14^8=4\,038\,679\,681<16^8=4\,294\,967\,296$.
Una promessa più debole come $0\le r\le M$ ammetterebbe due esiti
uguali a $M$ per i figli di 4. La loro somma supererebbe il limite.
È un controesempio alla sufficienza della promessa indebolita. La funzione
effettiva restituisce 2 e 1 sui due argomenti 3 e 2.

Nel percorso sospeso il programma conserva una cornice per ogni visita
in attesa. La fase indica dove riprendere. Rimangono leggibili i parametri
del padre e gli esiti già ottenuti. Con misura iniziale $m$ sono possibili al più
$m+1$ visite simultanee lungo una discesa. Dopo $k$ archi la misura
è al più $m-k$ e rimane naturale. Ne segue $k\le m$. La radice conta
come prima visita anche quando $m=0$. Per Fibonacci la riserva è di
32 × (m + 1) byte. La stessa visita può generare più figli in successione.
Il limite di profondità lascia quindi aperto il costo totale del calcolo.

## Ricorsione reciproca e ingresso pubblico

Quando più funzioni formano un ciclo, ciascuna deve poter tornare a ogni
altra attraverso le chiamate. Dichiara una misura in ciascun membro.
La scelta dei nomi e del numero di parametri è locale alla firma.

```tale
pubblica funzione andata(n: Intero) restituisce Intero
    richiede { n >= 0 }
    diminuisce { n }
    garantisce { risultato == n }
{
    se n == 0 { 0 }
    altrimenti { 1 - ritorno(n - 1) }
}

funzione ritorno(m: Intero) restituisce Intero
    richiede { m >= 0 }
    diminuisce { m }
    garantisce { risultato == -m }
{
    se m == 0 { 0 }
    altrimenti { -andata(m - 1) - 1 }
}
```

Segui `andata(2)` fino al caso base. A ogni chiamata sostituisci i dati
nella misura della funzione che sta per partire.

| Chiamata | Misura | Calcolo al ritorno | Risultato |
| --- | ---: | --- | ---: |
| `andata(2)` | 2 | 1 − (−1) | 2 |
| `ritorno(1)` | 1 | −0 − 1 | −1 |
| `andata(0)` | 0 | 0 | 0 |

Parti dalla colonna della misura e scendi di una riga per chiamata. Quando
raggiungi zero, risali lungo la colonna del risultato. Ogni passaggio fra
le due funzioni dell’esempio riduce la misura di uno. La [prova di terminazione](obblighi.md#perché-una-chiamata-ricorsiva-termina)
permette anche di passare lo stesso argomento se la misura del destinatario
è minore, per esempio da `2 * n + 1` a `2 * n`.

Qui `andata` fa parte del ciclo e riceve direttamente i dati.
Per restringere il dominio puoi aggiungere un [ingresso separato](lingua.md#come-restringere-il-dominio-di-una-visita).
Lascialo senza misura e affidane l’intero calcolo alla prima funzione privata.
Passa gli argomenti nell’ordine della firma privata. Con soli interi puoi calcolarli
dai parametri, anche con `se`, senza altre chiamate negli argomenti della
delega. Controlla la sottrazione prima di usare una distanza come primo
dato. Due estremi rappresentabili possono avere differenza maggiore di
2⁶³ − 1. Il modulo contiene l’ingresso e il gruppo ricorsivo.

## Risultati composti e percorsi condizionati

Per firme composte a dimensione fissa usa un `se` esterno comune ai
campi. Puoi prendere la misura da un campo o con `esamina` sul caso attivo.
Ogni valore occupa al massimo 128 parole e i parametri insieme 256.
Anche due funzioni che si richiamano possono avere tipi e larghezze diversi.

In `esempi/gradini.tale` la struttura `Quota` conserva livello e doppio.
La garanzia stabilisce `risultato.livello == n e risultato.doppio == 2 * n`.
Nel ramo con n positivo il calcolo segue questo ordine.

```tale frammento
sia prima = gradini(n - 1)
se prima.livello == 0 { Quota { livello: 1, doppio: 2 } }
altrimenti {
    sia seconda = gradini(prima.livello - 1)
    Quota { livello: seconda.livello + 2, doppio: prima.doppio + 2 }
}
```

Per `n` uguale a 1 la prima visita restituisce `0 0`. La guardia seleziona
il ramo che produce `1 2`. Se inverti il confronto, il programma tenta
di visitare il livello −1, che il contratto esclude.

Per `n` uguale a 3 la prima visita restituisce `2 4`. La seconda riceve
`2 - 1` e restituisce `1 2`. Il livello finale si ricava dalla seconda
visita, `1 + 2`, e il doppio dalla prima, `4 + 2`. Ottieni così `3 6`.
Se cambi `prima.livello - 1` in `prima.livello + 1`, la seconda visita
riceve 3. La misura resta quella della chiamata iniziale e manca la
prova di discesa.

Ogni chiamata distinta conta come una visita. Con `sia` più letture di
campi condividono la visita. Le chiamate interne precedono quelle che ne
usano il risultato. Fra quelle indipendenti vale l’ordine del testo.
In una guardia, i secondi operandi di `e` e `o` seguono il corto circuito.
Un richiamo nella guardia o nel caso terminale ha gli stessi obblighi degli
altri. Le ipotesi ottenute valgono solo dove è avvenuta la visita.
Il lettore respinge dipendenze circolari fra guardie. Nei contratti le
chiamate a funzioni restano escluse.

## Richiami nella guardia e nel caso base

Supponi che la misura di `conta(n)` sia `2 * n + 1` e quella di
`prepara(n)` sia `2 * n`, entrambe per `n >= 0`. La scelta può attendere
un risultato anche quando tutti i valori sono interi.

```tale frammento
se n == 0 o conta(n - 1) == 0 { prepara(n) }
altrimenti { conta(n - 2) + 2 }
```

Con `n = 0` il primo confronto chiude la guardia e si visita soltanto
`prepara(0)`. La misura passa da 1 a 0. Se `conta` e `prepara` garantiscono entrambe
`risultato == n`, a 1 il richiamo nella guardia produce zero e si visita
`prepara(1)`. Di nuovo la misura cala, questa volta da 3 a 2.
Per entrare nel ramo finale occorre che `n` sia positivo e `n - 1`
diverso da zero. Quindi `n >= 2` e il nuovo argomento è nel dominio.
Con $n\ge2$ vale $0\le n-2\le M-2$ e la promessa del figlio dà $n-2$.
Sommando due si torna a $n$ in sicurezza. Per chiudere l’induzione congiunta
occorre anche un corpo verificato per `prepara`. Un esempio di passo
compatibile è `se n == 0 { 0 } altrimenti { conta(n - 1) + 1 }`.
A $n>0$ la misura scende da $2n$ a $2n-1$ e la somma finale vale $n$.
La misura matematica $2n+1$ può superare $M$. Se la esegui per
[dimensionare una riserva](permessi.md#quanto-spazio-occupa-la-ricorsione)
devi giustificarne anche la rappresentazione e il prodotto in byte.

Scambia i due operandi di `o`. Già a zero la prima chiamata passerebbe −1.

## Controllare il percorso nativo

```sh
printf '0\n1\n3\n' | ./talec esempi/gradini.tale --compila --lotto -
./talec esempi/segmento.tale --piano
```

Su macOS arm64 attendi `0 0`, `1 2` e `3 6`. Il piano distingue la pila
fissa dalla memoria delle riprese. La riserva deve essere rappresentabile
e disponibile. Per Fibonacci con $n=15$ occorrono al più
$32\cdot16=512$ byte per le cornici, oltre alla pila del calcolo locale. L’[esecuzione in lotto](esecuzione.md) delle chiamate sospese
avvia il binario per ogni riga e trattiene i risultati fino alla fine.
