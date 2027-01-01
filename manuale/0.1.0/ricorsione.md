<!-- SPDX-License-Identifier: Apache-2.0 -->

# Ricorsione e misure

Una chiamata ricorsiva risolve una parte del problema. Scrivi quale quantità
cala e quale proprietà del risultato serve quando la chiamata termina.
Per dati che si consumano un nodo alla volta vedi [Liste e alberi](alberi.md).

## Trasferire una quantità

Immagina due recipienti. Ogni passo trasferisce un’unità dal primo al secondo.
La quantità nel primo misura il lavoro rimasto. La somma indica quanto
troverai nel secondo alla fine.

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

Con `trasferisci(2, 7)` le coppie successive sono `(1, 8)` e `(0, 9)`.
Nel secondo ramo la guardia e il requisito implicano `origine >= 1`.
Quindi si può togliere uno senza diventare negativi. Il limite superiore
sulla destinazione lascia spazio a tutte le aggiunte. Anche il requisito
è sicuro perché `e` evita la sottrazione quando l’origine è negativa.

```sh
printf '0 7\n2 7\n' | ./talec esempi/trasferisci.tale
```

Attendi 7 e 9. Su una copia sostituisci il richiamo con
`trasferisci(origine, destinazione)`. A 1 e 0 i nuovi dati sono ammessi,
ma la misura rimane 1. Se invece passi `origine - 1, destinazione`,
la misura scende e il risultato a 1 e 0 diventa 0. La prima modifica
viola la terminazione, la seconda la garanzia.

## Scegliere una misura

Dichiara `diminuisce { espressione }` dopo i requisiti e prima delle
garanzie. L’espressione intera dei parametri ha valore matematico.
Per ogni ingresso ammesso deve essere non negativa. Ogni chiamata
raggiungibile deve soddisfare, nell’ordine, questi controlli.

1. Il percorso e il calcolo degli argomenti sono sicuri a 64 bit.
2. Gli argomenti soddisfano i requisiti della funzione chiamata.
3. La misura del destinatario sui nuovi argomenti è non negativa e
   strettamente minore di quella del chiamante sui suoi dati iniziali.

A quel punto la [verifica](verifica.md) può usare le garanzie del richiamo
come ipotesi induttiva. Ogni figlio ha un proprio obbligo. Due fratelli
possono avere la stessa misura perché il confronto avviene col padre.
Una misura costante fallisce al primo richiamo raggiungibile.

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

Su `1 5 2` la distanza passa da 4 a 3. Dopo quattro passi il caso
terminale restituisce 6. Le quattro aggiunte danno 10.

## Chiamate in coda e calcoli sospesi

In `trasferisci` il ramo restituisce direttamente l’esito del richiamo.
La versione nativa può riutilizzare i parametri e ripartire con un salto.
In `segmento` rimane da aggiungere uno. Per una somma, un prodotto o una
sottrazione col richiamo a sinistra il compilatore può introdurre un
accumulatore. Deve provare sia il valore finale sia la sicurezza delle
operazioni nel nuovo ordine. Un calcolo equivalente sugli interi matematici
può superare i limiti in un passaggio intermedio.

Quando servono più risultati, considera questo corpo di Fibonacci.

```tale frammento
se n <= 1 { n }
altrimenti { fibonacci(n - 1) + fibonacci(n - 2) }
```

Per `n = 2` servono prima 1 e poi 0. Sostituendo la guardia con
`n == 0`, a 1 il secondo figlio riceverebbe −1. Il dominio che parte
da zero basta a rifiutare quel percorso. Con tre richiami a distanza
1, 2 e 3 prova la stessa modifica al confine di 2 in `esempi/tribonacci.tale`.

Nel percorso sospeso il programma conserva una cornice per ogni visita
in attesa. La fase indica dove riprendere. Rimangono leggibili i parametri
del padre e gli esiti già ottenuti. Una misura iniziale m consente al più
m + 1 visite simultanee lungo una discesa. Per Fibonacci la riserva è di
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

Per `andata(2)` la visita a `ritorno(1)` produce −1. Il padre restituisce
1 − (−1), cioè 2. Ogni verso del ciclo perde un’unità. Si può anche
cambiare funzione a parità di argomento se la misura del destinatario è
più piccola, per esempio da `2 * n + 1` a `2 * n`.

Puoi far coincidere la pubblica con un membro, oppure usare la pubblica
per delimitare il dominio e delegare l’intero corpo alla prima privata
ricorsiva. Nel secondo caso lascia la pubblica senza misura. Passa gli
argomenti nell’ordine della firma privata. Con soli interi puoi calcolarli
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

A 1 il primo livello è 0. Il programma evita sia la sottrazione sia la
seconda visita. A 3 il primo livello è 2, la seconda visita riceve 1 e il
risultato è `3 6`. Inverti il confronto con zero e riappare il valore −1
a 1. Cambiando invece il meno in più, l’argomento torna uguale al padre.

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
`prepara(0)`. La misura passa da 1 a 0. Se `conta` garantisce
`risultato == n`, a 1 il richiamo nella guardia produce zero e si visita
`prepara(1)`. Di nuovo la misura cala, questa volta da 3 a 2.
Per entrare nel ramo finale occorre che `n` sia positivo e `n - 1`
diverso da zero. Quindi `n >= 2` e il nuovo argomento è nel dominio.
Scambia i due operandi di `o`. Già a zero la prima chiamata passerebbe −1.

## Controllare il percorso nativo

```sh
printf '0\n1\n3\n' | ./talec esempi/gradini.tale --compila --lotto -
./talec esempi/segmento.tale --piano
```

Su macOS arm64 attendi `0 0`, `1 2` e `3 6`. Il piano distingue la pila
fissa dalla memoria delle riprese. La riserva deve essere rappresentabile
e disponibile. L’[esecuzione in lotto](esecuzione.md) delle chiamate sospese
avvia il binario per ogni riga e trattiene i risultati fino alla fine.
