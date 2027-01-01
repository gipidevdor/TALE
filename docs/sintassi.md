<!-- SPDX-License-Identifier: Apache-2.0 -->

# Una firma italiana, un contratto, un calcolo

La firma di [massimo](../esempi/massimo.tale) si può leggere ad alta voce.
«La funzione pubblica massimo, dati due interi, restituisce un intero».
Per scriverla si mettono i nomi degli ingressi accanto ai loro tipi.

```tale
pubblica funzione massimo(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato >= primo }
    garantisce { risultato >= secondo }
    garantisce { risultato == primo o risultato == secondo }
{
    se primo > secondo {
        primo
    } altrimenti {
        secondo
    }
}
```

La [grammatica](lingua.md) specifica l’ordine dei blocchi. La firma usa
`restituisce` una sola volta. Il corpo è un’espressione e il ramo scelto
fornisce il risultato. La firma ammette uno o più parametri fino a 256 parole
complessive dopo la separazione dei campi. Per esempio,
in [esito](../esempi/esito.tale) i due campi della misura formano un solo parametro.
Solo la funzione pubblica può operare su [sequenze](lingua.md#un-calcolo-per-ogni-elemento).

In [consegna](../esempi/consegna.tale), `dato.passi` misura la discesa su
una struttura. Nel verso opposto, `esamina stato` assegna misura zero al
pacco arrivato e legge i passi dal pacco in viaggio. Le [firme ricorsive
composte](lingua.md#come-passo-e-restituisco-un-valore-composto-nella-ricorsione)
usano la stessa sintassi delle funzioni ordinarie.

## Come leggere un contratto

| Forma | Impegno di chi scrive | Che cosa può usare chi legge |
| --- | --- | --- |
| `pubblica funzione` | Dichiarare l’interfaccia visibile del programma | Nome e parametri in ordine |
| `restituisce Intero` | Produrre un intero per ogni ingresso ammesso | Il tipo del valore calcolato |
| `richiede { ... }` | Delimitare il dominio prima del calcolo | Le ipotesi lecite per il corpo |
| `garantisce { ... }` | Escludere ogni controesempio nel dominio | Una proprietà del valore finale |
| `dimostra { ... }` | Giustificare un lemma locale prima di usarlo | Un fatto dimostrato per i passi successivi |
| `{ se ... { ... } altrimenti { ... } }` | Calcolare un valore scegliendo un ramo | I due casi del calcolo |

Una clausola `garantisce` parla del risultato anche se precede il corpo.
Le garanzie dichiarate restano obiettivi da provare. Un lemma non può
utilizzarle come premesse. L’eseguibile controlla i requisiti all’ingresso.
Il compilatore verifica le promesse prima di generare codice.

## Lessico delle regole

Le parole della firma e delle clausole sono italiane. Per i nomi dei tipi si
usa l’iniziale maiuscola. I simboli conservano la notazione matematica. La
firma introduce il tipo con `restituisce`. Nel calcolo si sceglie fra valori
con `se` e `altrimenti`. Nelle formule `e`, `o` e `non` collegano le condizioni.
L’uguaglianza si scrive `==`. Ogni coppia di graffe delimita un’espressione.

Per scrivere il contratto di una funzione scalare segui questi tre passi.

1. Indicare il dominio con `richiede` quando occorre restringerlo. Per esempio,
   [modulo](../esempi/modulo.tale) esclude l’intero minimo. Ogni ingresso esterno
   viene controllato dall’eseguibile. Ogni chiamante deve dimostrare
   le precondizioni prima di calcolare il valore.
2. Indicare il risultato con almeno una clausola `garantisce` oppure con un
   [intervallo nella firma](lingua.md#intervalli-nella-firma). Quando scrivi
   entrambi, il risultato deve rispettare tutte le condizioni.
   Per limitare una garanzia a un caso, scrivi `ipotesi implica conclusione`.
   In [gradino](../esempi/gradino.tale) la formula `indice < 6 implica risultato == 0`
   equivale a `indice >= 6 o risultato == 0`.
3. Separare i fatti matematici dal calcolo. Ogni `dimostra` richiede un valore
   logico. Si possono usare solo i fatti già giustificati. Le dimostrazioni
   descritte dalla [guida alla verifica](verifica.md) operano sugli interi
   matematici e non aggiungono istruzioni al corpo.

Le funzioni sono pure e le chiamate formano un grafo senza cicli.
Terminano per costruzione per ogni ingresso ammesso. Quando arriveranno
cicli, effetti e prestiti, una garanzia sul valore restituito da sola
lascerà aperte le domande sulla terminazione, sulle risorse e sulle modifiche
osservabili. Il [progetto](progetto.md) tratta ciascuna proprietà separatamente.

## Un nome locale per la scelta

Puoi riscrivere il corpo di `massimo` dando un nome al confronto. Il valore
di `scegliPrimo` è una condizione. Quando gli ingressi coincidono la
condizione è falsa e il secondo ramo restituisce il valore comune.

```tale
{
    sia scegliPrimo = primo > secondo
    se scegliPrimo { primo } altrimenti { secondo }
}
```

Dopo `sia` il segno `=` introduce il calcolo associato al nome. Vai a capo
prima di usare quel nome. Se sostituisci `scegliPrimo` nel ramo vero al
posto di `primo`, otterrai un errore di tipo perché l’altro ramo dà un
intero. La [regola sui legami](lingua.md#dare-un-nome-a-un-calcolo)
spiega anche quando si può usare due volte un nome.

## Perché servono tre garanzie

Con gli ingressi 3 e 7, le due disuguaglianze ammettono anche 100.
La terza garanzia lo esclude. Prendi una variante ancora più vicina.
Sul solo ingresso (3, 7) fai restituire 8. Il programma soddisfa i primi
due vincoli persino su questo ingresso. La terza garanzia lo respinge.

```text
se primo == 3 e secondo == 7 {
    8
} altrimenti {
    se primo > secondo { primo } altrimenti { secondo }
}
```

Sostituisci il corpo di una copia di `massimo.tale` con questa espressione,
conservando le graffe esterne. La [prova pubblica](../prove/test_sintassi.py)
controlla anche il caso in cui il confronto è invertito e il programma sceglie
il valore minore.

## Una chiamata con contratto

Nel programma [area](../esempi/area.tale), la funzione pubblica chiama
`quadrato(misura)`. Per ogni misura da 0 a 100 vale il requisito del quadrato,
che ammette lati da 0 a 3 037 000 499. La promessa `risultato == lato * lato`
permette al chiamante di concludere che l’area è compresa fra 0 e 10 000.

Salva due copie del sorgente in una cartella temporanea. In ciascuna
cambia una sola clausola e ripeti `./talec percorso/area.tale --verifica`
con il percorso della copia.

1. Sostituisci `misura <= 100` con `misura <= 3037000500`. Il nuovo dominio ammette un lato
   che il quadrato rifiuta. Il verificatore segnala
   `Precondizione di quadrato violata` con `misura = 3037000500`.
2. Nella seconda copia conserva il dominio iniziale e sostituisci la promessa
   del quadrato con `garantisce { risultato >= 0 }`. Questa proprietà è vera,
   ma da sola lascia aperto il limite superiore dell’area. Il verificatore
   segnala `Garanzia violata` nella funzione pubblica. Il corpo di
   `quadrato` e i suoi eventuali lemmi restano privati.

Le [prove sui contratti](../prove/test_chiamate_prove.py) mostrano anche come
un ramo permetta di chiamare una funzione con un dominio più ristretto.

Una chiamata prende il posto di un valore nel corpo. Con una funzione privata
che calcola il massimo, `massimo(x, y) + 1` e `massimo(x, y + 1)` valgono
rispettivamente 9 e 8 quando `x` vale 8 e `y` vale 3.

## Dal singolo carattere alla sequenza

Un lettore di numeri deve distinguere le cifre dai separatori. In questa
funzione il codice ASCII di una cifra diventa il suo valore. Ogni altro
codice produce −1. Si può leggere il corpo dall'esterno verso l'interno.

```tale
pubblica funzione cifre(codici: Sequenza di Intero) restituisce Sequenza di Intero
{ per ogni (codice) in (codici) calcola cifra(codice) }

funzione cifra(codice: Intero) restituisce Intero
    garantisce { risultato >= -1 e risultato <= 9 }
    garantisce { codice < 48 o codice > 57 o risultato == codice - 48 }
{
    sia valore = codice - 48
    se codice < 48 { -1 }
    altrimenti se codice > 57 { -1 }
    altrimenti { valore }
}
```

La [regola delle sequenze](lingua.md#un-calcolo-per-ogni-elemento) conserva
l'ordine. Per i codici 48, 32 e 57 si ottengono 0, −1 e 9. La funzione
pubblica su `Sequenza di Intero` eredita il contratto di `cifra` elemento
per elemento. Con due sequenze, `per ogni` abbina i valori nella stessa
posizione. Un accumulatore che dipende dalla posizione precedente richiederebbe
un'altra regola.

Il blocco di `cifra` introduce con `sia` un nome locale immutabile.
Il nome abbrevia il calcolo dove lo si usa. Prova il minimo intero con segno.
Il primo ramo vale −1 e la sottrazione resta ineseguita. La forma
`altrimenti se` prosegue la scelta solo se la prima condizione è falsa.
Sposta `valore` nel primo ramo e il verificatore trova il traboccamento.
Le [prove sui legami](../prove/test_legami.py) distinguono i due casi.

## Ripetere un passo nel dominio provato

Quando la garanzia di un passo assicura il requisito di quello successivo,
il chiamante può scrivere una ripetizione finita. In
[traiettoria](../esempi/traiettoria.tale) il numero dei passi è una costante
dichiarata. `ripeti passi volte da inizio applica passo` esegue in ordine
i passaggi relativi a una posizione. TALE può invece distribuire le diverse
posizioni con `per ogni`. Questa distinzione permette di scegliere
[l’unità di calcolo](prestazioni.md) senza aggiungere il nome di un dispositivo
al programma.

## Costrutti compilati e interfacce da progettare

La [grammatica eseguibile](lingua.md) è il riferimento per i programmi di oggi.
Scegli `se` per una condizione, `esamina` per un elenco di interi distinti e
`altrimenti` per coprire i valori residui. Se il corpo deve dare una
risposta logica, usa una funzione privata con `restituisce Logico`.
[La soglia](../esempi/soglia.tale) dichiara il limite una sola volta e usa
`implica` per dire quale garanzia vale fuori intervallo.
Per leggere una dichiarazione da un altro file usa [`usa`](#usare-una-funzione-di-un-altro-file).

## Quale informazione deve restare distinta?

In [lettura](../esempi/lettura.tale) scegli una struttura quando ti servono
insieme più dati e una variante quando devi distinguere esiti diversi.
In [esito](../esempi/esito.tale) la firma pubblica riceve `Misura` e
restituisce `Esito[Intero]`. Il sensore acceso che misura zero e il sensore
spento si distinguono anche dopo l’esecuzione. Le [parole del risultato](lingua.md#come-passare-un-valore-composto)
sono rispettivamente `0 0` e `1 0`. La prima identifica il caso, la seconda
porta la misura se presente.

La cifra zero e l’assenza di una cifra hanno significati diversi. Il codice
48 produce `Esito[Intero].Valore(0)`, il codice 47 produce `Esito[Intero].Vuoto`.
Il ramo `Valore` restituisce 0 nel primo caso, quello per `Vuoto` restituisce
−1 nel secondo. Se cambi −1 in 0, il calcolo sul codice 48 rimane corretto
ma quello sul 47 viola il contratto. La [regola dei casi](lingua.md#campi-alternative-e-parametri-di-tipo)
obbliga a trattare entrambi gli esiti.

Se una funzione restituisce il dato ricevuto, la promessa
`risultato == dato` vale anche quando il dato è un valore logico.
Dichiara il parametro di tipo con `identità[T]` e alla chiamata indica
`identità[Intero](7)` oppure `identità[Logico](vero)`. Con
`identità[Intero](vero)` l’argomento ha il tipo sbagliato.

## Quando una lista è piena?

In [lista](../esempi/lista.tale) la prima alternativa, `Fine`, stabilisce
il punto in cui termina la lettura. Per scrivere la lista che contiene
soltanto 7 usa `1 7 0` e completa con quattordici zeri. Per una lista
con otto elementi, invece, usa otto coppie formate dall’indice 1 e dalla
testa, poi un solo 0. Sostituendo l’ultimo zero con 1 si annuncerebbe un
nono nodo in mancanza di spazio. La [regola della capienza](lingua.md#una-lista-con-capienza-dichiarata)
permette al chiamante e alla funzione di conoscere la dimensione prima
di leggere i dati.

## Forme proposte per i prossimi programmi

Le righe seguenti sono **proposte di sintassi**. Per ciascuna, l'ultima
colonna indica la prima distinzione che il compilatore dovrà saper fare.
Le parentesi quadre negli esempi fanno parte della proposta.

| Costrutto | Come si potrebbe scrivere | Prova di accettazione |
| --- | --- | --- |
| Nomi qualificati | `modulo Lettura` e `usa Lettura.cifra` | Distinguere due funzioni omonime in moduli diversi. |
| Tratti | `tratto Ordinabile { funzione precede(a: Sé, b: Sé) restituisce Logico }` | Richiedere un'implementazione univoca per ogni tipo usato con il vincolo `T: Ordinabile`. |
| Tipi dipendenti | `funzione leggi(n: Naturale, i: Indice(n)) restituisce Intero` | Ammettere il valore 2 per `n == 3` ed escluderlo per `n == 2`. |
| Prestiti | `testo: prestito di Testo` e `testo: prestito esclusivo di Testo` | Ammettere più lettori e impedire una scrittura durante la lettura. |
| Cicli | `mentre i < n conserva { i >= 0 e i <= n } diminuisce { n - i } { i = i + 1 }` | Verificare l'invariante all'ingresso e dopo ogni passo, e la discesa della misura naturale. |
| Prove nominate | `lemma passo(n: Intero) dimostra { n < n + 1 }` | Ammettere il riuso solo dopo avere controllato la derivazione sugli interi matematici. |
| Effetti | `effetti { lettura(ingresso), scrittura(uscita) }` | Segnalare una scrittura su una destinazione diversa anche attraverso una chiamata. |
| Concorrenza | `sia conteggio = avvia conta(dati)` e `attendi conteggio` | Restituire il valore al chiamante e impedire l'accesso simultaneo allo stesso prestito esclusivo. |

La forma `ripeti` copre le composizioni finite. La [scansione](lingua.md#una-scansione-di-byte)
accetta una lunghezza nota solo all’ingresso e uno stato intero. Il ciclo
generale con assegnamenti nella tabella resta una proposta.


## Usare una funzione di un altro file

Salva questo testo in `fascia.tale` accanto a una copia di
[**massimo.tale**](../esempi/massimo.tale). La funzione `fascia` porta
a 10 i valori inferiori alla soglia e conserva gli altri.

```tale
usa massimo

pubblica funzione fascia(valore: Intero) restituisce Intero
    garantisce { risultato >= 10 }
    garantisce { risultato == valore o risultato == 10 }
{ massimo(valore, 10) }
```

Con `./talec fascia.tale --compila` il compilatore verifica prima il contratto di
`massimo` e poi quello di `fascia`. Prova `./fascia -3` e `./fascia 15`.
I risultati attesi sono 10 e 15. Compilata da sola, `massimo` è pubblica.
Dentro questa unità diventa privata e l'unico ingresso pubblico è `fascia`.

Scrivi una direttiva `usa nome` per riga prima delle dichiarazioni.
Si ammettono righe vuote e commenti `//`. Il nome segue le regole degli
identificatori e viene normalizzato in NFC. Il compilatore cerca nella stessa
cartella il file ordinario `nome.tale`, senza seguire collegamenti simbolici.
Quel file deve dichiarare una sola funzione pubblica omonima nella sintassi
attuale. Elenca nel sorgente principale tutte le funzioni esterne necessarie,
una volta ciascuna. Le direttive annidate sono vietate.

Si possono indicare fino a 15 file oltre al principale. Restano i limiti
complessivi di 16 funzioni e 65 536 byte di sorgente. Senza direttive
l'impronta considera il solo file originale, anche per la sintassi storica.
Con le direttive, il materiale per l'impronta comincia con i byte esadecimali
`ff 54 41 4c 45 01`. Seguono il sorgente principale e i file nell'ordine
delle direttive. Ciascun testo è preceduto dalla lunghezza in byte su 32 bit
dal più significativo al meno significativo. Anche i commenti e i fine riga
originali entrano nell'impronta. Le [prove sui moduli](../prove/test_moduli.py)
controllano la corrispondenza fra dichiarazioni, file e obblighi salvati.
