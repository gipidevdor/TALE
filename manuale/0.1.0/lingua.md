<!-- SPDX-License-Identifier: Apache-2.0 -->

# Leggere un programma

Come calcoli il precedente di un numero se anche zero è ammesso?
Parti dal caso in cui la sottrazione darebbe la risposta sbagliata.
La funzione seguente calcola il precedente dei numeri positivi e lascia
fermo lo zero.

Nell’[algebra](algebra.md) il precedente esiste anche per $2^{63}$ e vale
$2^{63}-1$. Per eseguire il programma con `talec` scegli un valore fra 0 e
$2^{63}-1$. La [tabella delle rappresentazioni](specifica.md#valori-e-rappresentazioni-nella-0-1-0)
spiega il significato di `Intero` nella specifica e nei programmi eseguibili.

```tale
pubblica funzione precedente(numero: Intero) restituisce Intero
    richiede { numero >= 0 }
    garantisce { risultato >= 0 }
    garantisce { risultato <= numero }
    dimostra { numero == 0 o risultato < numero }
{
    se numero == 0 { 0 } altrimenti { numero - 1 }
}
```

## Una frase, una lettura

Leggi la firma ad alta voce. «La funzione pubblica precedente riceve un
intero chiamato numero e restituisce un intero». Il requisito esclude i
negativi. Per 3 il secondo ramo dà 2. Per 0 il primo ramo dà 0. Se togli la
scelta e scrivi soltanto `numero - 1`, l’ingresso 0 smentisce la prima garanzia.

Che cosa succede invece con il corpo `{ 0 }`? Il valore zero è sempre
ammesso dalle due garanzie. Anche il passo `dimostra` regge. A zero vale
il primo confronto. Per ogni intero positivo vale `0 < numero`. Così un
programma che restituisce 0 anche per 3 supera la verifica. Se vuoi
escluderlo, aggiungi `garantisce { numero > 0 implica risultato == numero - 1 }`
prima di `dimostra`. A 3 ora l’unico risultato ammesso è 2.

Incolla la funzione nella [sessione](sessione.md) e confronta i risultati.

```text
tale> sia numero = precedente(3)
2
tale> precedente(numero)
1
tale> numero == 2
vero
```

Prova `precedente(-1)`, poi ripeti `precedente(numero)`. Il programma
respinge il numero negativo e conserva il legame. La seconda chiamata dà 1.
Nella sessione prova anche `2 * numero + 1` e `2 * (numero + 1)`. Ottieni 5 e 6.
Le [precedenze](espressioni.md) spiegano il raggruppamento. La [grammatica](grammatica.md)
indica in quali punti puoi scrivere un’espressione.

## Usare una soglia

```tale
costante soglia: Intero = 123
pubblica funzione limita(valore: Intero) restituisce Intero
    garantisce { risultato <= soglia }
    garantisce { risultato == valore o risultato == soglia }
{
    se valore > soglia { soglia } altrimenti { valore }
}
```

Sulla coppia di ingressi 122 e 124 la funzione restituisce 122 e 123.
Il confronto separa i valori che superano la soglia dagli altri.
Cambia soltanto la [costante](lessico.md#numeri-e-costanti)
in `costante soglia: Intero = -3` e ripeti le due chiamate. Ora entrambi
i dati superano la soglia ed entrambe le risposte valgono −3.
Il compilatore sostituisce il numero anche nelle garanzie.

Ripristina 123 e prova il corpo `{ soglia }`. Con 122 ottieni 123.
La prima garanzia consente il valore di confine e la seconda lo elenca
fra le due risposte ammesse. Per conservare gli ingressi sotto la soglia
aggiungi `garantisce { valore < soglia implica risultato == valore }`.
Il corpo costante ora fallisce. Ripristina la scelta originale.

Che cosa cambia se nella guardia scrivi `valore >= soglia`?
La sola chiamata che sceglie un ramo diverso è `limita(123)`. I due rami
valgono entrambi 123 su quell’ingresso. Per distinguere un nome fissato
nel file da un valore che dipende dalla chiamata consulta le regole sui
[legami locali](espressioni.md#dare-un-nome-a-un-espressione).

## Esaminare un intero

```tale
pubblica funzione segno(x: Intero) restituisce Intero
    garantisce { se x == 0 { risultato == 0 } altrimenti { risultato != 0 } }
    garantisce { se risultato < 0 { x < 0 } altrimenti { vero } }
    garantisce { esamina x { caso -1 { risultato == -1 } altrimenti { non falso } } }
{
    esamina x {
        caso -1 { -1 }
        caso 0 { 0 }
        altrimenti { se x < 0 { -1 } altrimenti { 1 } }
    }
}
```

Segui il percorso di −1, 0 e 4. I due casi espliciti producono −1 e 0.
Il ramo residuo sceglie 1 per 4 e −1 per −2. Le garanzie parlano anche
di valori logici. Per esempio il primo `se` sceglie fra due condizioni
mentre il corpo sceglie fra interi. Sostituisci `caso 0 { 0 }` nel corpo
con `caso 0 { 1 }`. Il primo vincolo fallisce a zero.

Perché la garanzia finale usa `non falso`? Equivale a `vero` e limita
l’obbligo al solo caso −1. Per controllare quanto dicono le garanzie sugli altri
negativi, sostituisci tutto il ramo finale del corpo con `altrimenti { 1 }`.
Tutte le promesse scritte restano valide, ma il programma restituisce 1
per −2. Aggiungi `garantisce { x < 0 implica risultato == -1 }`
e ripeti la verifica. Vedi anche i [casi interi](espressioni.md#distinguere-più-casi)
e i [controesempi](verifica.md).

## Campi, alternative e parametri di tipo

Un punto contiene due coordinate insieme. Un esito può contenere
un’ascissa oppure indicarne l’assenza. Per passare da una rappresentazione
all’altra scegli un campo e costruisci l’alternativa che lo trasporta.

```tale
struttura Punto { x: Intero, y: Intero }
variante Esito[T] { Valore(T), Vuoto }

funzione identità[T](dato: T) restituisce T
    garantisce { risultato == dato }
{ dato }

pubblica funzione ascissa(n: Intero) restituisce Intero
    garantisce { risultato == n }
{
    sia p = Punto { x: n, y: 1 }
    sia esito = Esito[Intero].Valore(p.x)
    esamina esito {
        caso Valore(v) { identità[Intero](v) }
        caso Vuoto { 0 }
    }
}
```

Con `n = 7` il punto vale (7, 1). Dal campo `x` arriva 7 e
`identità[Intero]` lo restituisce. Prova tre modifiche su copie separate.

1. Passa `p.y` al posto di `p.x`. Con 7 ottieni 1 e smentisci la garanzia.
2. Elimina `, y: 1`. Manca un campo nella [costruzione del punto](tipi.md).
3. Elimina il ramo `Vuoto`. L’[esame della variante](varianti.md)
   deve coprire entrambi i casi anche se il corpo costruisce sempre `Valore`.

Le parentesi in `identità[Intero](v)` separano due scelte.
Fra quadre indichi il tipo sul quale specializzare la funzione. Fra tonde
passi il dato di quel tipo. Con `identità[Intero](vero)` l’argomento ha
tipo logico e la chiamata fallisce prima della prova.

## Alberi senza capienza dichiarata

In una gerarchia puoi contare i nodi che uniscono due sottoalberi ignorando
il numero scritto su ciascuno di essi. Ogni incontro con `Vuoto` contribuisce
zero. Ogni `Nodo` aggiunge uno al totale dei suoi due figli.
Salva questo programma in `cardinalità.tale`.

```tale
variante Albero { Vuoto, Nodo(Ramo) }
struttura Ramo { valore: Intero, sinistro: Albero, destro: Albero }

pubblica funzione cardinalità(dati: Albero) restituisce Intero
    diminuisce { nodi(dati) }
    garantisce { risultato == nodi(dati) }
{
    esamina dati {
        caso Vuoto { 0 }
        caso Nodo(ramo) {
            cardinalità(ramo.sinistro) + cardinalità(ramo.destro) + 1
        }
    }
}
```

Il primo intero della riga conta i nodi interni. Scrivi i due sottoalberi
prima del nodo che li unisce. Il caso `Vuoto` usa solo lo zero.
Al segno 1 segue il valore del nodo.

```sh
printf '0 0\n1 0 0 1 7\n2 0 0 1 7 0 1 9\n' | ./talec cardinalità.tale
```

Ottieni 0, 1 e 2. Nell’ultima riga la radice 9 ha a sinistra il
nodo 7 e a destra un albero vuoto. Sostituisci il richiamo sul figlio
destro con un secondo richiamo sul sinistro. Entrambe le visite scendono
ancora a un figlio diretto. La somma diventa però 1 + 1 + 1, mentre il
contratto impone 2. La [regola sugli alberi](alberi.md) distingue
la misura della discesa dalla proprietà del risultato.

## Come restringere il dominio di una visita

Perché dichiarare un limite anche quando le funzioni che svolgono il lavoro
sanno trattare valori più grandi? Qui l’ingresso pubblico limita a un milione
il numero di passi. Le due funzioni private accettano qualsiasi intero
rappresentabile maggiore o uguale a zero. La prima promette di restituire
il numero ricevuto, la seconda il suo opposto.

```tale
pubblica funzione percorso(passi: Intero) restituisce Intero
    richiede { passi >= 0 e passi <= 1000000 }
    garantisce { risultato == passi }
{
    andata(passi)
}

funzione andata(n: Intero) restituisce Intero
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

Per 2 il calcolo visita `andata(2)`, `ritorno(1)`, `andata(0)`. Risalendo
trovi 0, −1 e 2. A 1 000 001 l’ingresso pubblico respinge il dato anche
se `andata` lo ammetterebbe. Per leggere le misure e i risultati in ordine
segui la [tabella della ricorsione reciproca](ricorsione.md#ricorsione-reciproca-e-ingresso-pubblico).
Sostituisci `ritorno(n - 1)` con `ritorno(n)`. Per 1 il nuovo richiamo ha
la stessa misura della chiamata che lo ha generato.

Per scegliere la regola da approfondire parti dal dato che cambia.
Con una posizione che dipende dall’ingresso consulta le [viste](viste.md).
Con un numero di righe ignoto alla compilazione segui le
[sequenze](scansione.md). Per la forma ammessa in ogni posizione
consulta il [lessico](lessico.md).
