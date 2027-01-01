<!-- SPDX-License-Identifier: Apache-2.0 -->

# Verifica, obblighi e prove

Dopo aver scritto un [contratto](contratti.md), chiedi al compilatore di
cercare dove potrebbe fallire. Una riga di dati mette alla prova un caso.
La verifica riguarda ogni valore ammesso, comprese le scelte di ramo e
le operazioni intermedie.

## Costruire un controesempio piccolo

Negli esempi eseguibili `Intero` è il nome usato da `talec` per il tipo
a 64 bit con segno. La [specifica](specifica.md) chiama questo tipo
`Intero64` e riserva `Intero` agli interi matematici.

Salva questa funzione come `soglia.tale`. Il contratto richiede una
risposta positiva dal sesto passo in poi.

```tale
pubblica funzione soglia(indice: Intero) restituisce Intero
    richiede { indice >= 0 e indice <= 120 }
    garantisce { risultato >= 0 e risultato <= 12 }
    garantisce { indice >= 6 o risultato == 0 }
    garantisce { indice < 6 o risultato > 0 }
{
    se indice < 6 { 0 }
    altrimenti { se indice < 18 { 7 } altrimenti { 12 } }
}
```

```sh
./talec soglia.tale --verifica
printf '5\n6\n17\n18\n' | ./talec soglia.tale
```

Attendi 0, 7, 7 e 12. Su una copia cambia soltanto la prima guardia del corpo in
`indice < 5`. A indice 5 il nuovo risultato è 7. Le due alternative della
seconda garanzia sono false. La diagnosi indica la clausola e un valore
che puoi ripetere a mano.

```text
Garanzia violata alla riga 4. Controesempio: indice = 5.
```

Riparti dalla funzione iniziale e cambia 7 in 8. La verifica riesce perché
per 6…17 ogni intero da 1 a 12 soddisfa le clausole. Aggiungi prima del
corpo `garantisce { (indice >= 6 e indice < 18) implica (risultato == 7) }`.
La prova adesso distingue le due versioni. Per fissare l’ultimo tratto
aggiungi anche `garantisce { indice < 18 o risultato == 12 }`.

## Seguire una funzione passo per passo

Un obbligo è una domanda a cui il verificatore deve rispondere usando le
ipotesi disponibili nel punto del programma in cui la domanda nasce.
Per seguirne l’ordine considera una funzione che lavora sugli interi e non
chiama altre funzioni.

1. Controlla gli intervalli dei parametri nell’ordine della firma. Poi valuta
   ciascun requisito esplicito solo se i precedenti sono veri. Il programma
   deve poter decidere in sicurezza anche quando rifiutare un ingresso.
2. Cerca un ingresso che soddisfi tutti i requisiti e controllalo di nuovo.
   Questo ingresso è il testimone. I requisiti `x > 0` e `x <= 0` lasciano
   vuoto il dominio. In questo caso il compilatore si ferma.
3. Per gli ingressi ammessi controlla ogni operazione lungo il percorso che
   la esegue. In `se` aggiungi alle ipotesi la condizione nel primo ramo e
   la sua negazione nell’altro. Con `e` valuta il secondo operando soltanto
   se il primo è vero. Con `o` valutalo soltanto se il primo è falso.
4. Verifica le clausole `dimostra` sul risultato calcolato, nell’ordine in cui
   compaiono. Dopo aver dimostrato un lemma puoi usarlo nei passi successivi.
   Un lemma falso blocca la prova anche se la garanzia finale è vera.
5. Cerca, per ciascuna garanzia, un ingresso ammesso che la renda falsa.
   Se la firma dichiara un intervallo di ritorno, controlla anche che il
   risultato ne rispetti entrambi gli estremi.

Il tipo `Intero` comprende i valori da −2⁶³ a 2⁶³ − 1. Se `x` ha il massimo
valore ammesso, l’addizione in `(x + 1) - 1` supera il limite prima che la
sottrazione possa riportare il risultato a `x`. Le garanzie, le misure e i
lemmi usano invece interi matematici. Puoi quindi descrivere un quadrato
in una formula di prova anche quando il programma evita di calcolarlo.

Per ricostruire la domanda matematica su un prodotto intermedio leggi
[un obbligo alla volta](obblighi.md#un-obbligo-alla-volta). Troverai anche
gli obblighi di terminazione delle [chiamate ricorsive](obblighi.md#perché-una-chiamata-ricorsiva-termina).

## Usare il contratto di un’altra funzione

Chi chiama una funzione deve dimostrare che gli argomenti effettivi soddisfano
i requisiti della funzione chiamata. Per completare la propria prova può poi
usare le garanzie dichiarate. Il ragionamento deve valere per ogni risultato
che le soddisfa.

In `esempi/area.tale` la misura ammessa va da 0 a 100. La funzione privata
`quadrato` accetta valori da 0 a 3 037 000 499 e garantisce il prodotto
dell’argomento per se stesso. Perciò `area` può passare la misura a `quadrato`
e dedurre che il risultato va da 0 a 10 000. Riduci la garanzia privata a
`risultato >= 0`. Anche 10 001 ora soddisfa il contratto della privata e
`area` non può più dimostrare il proprio limite superiore.

Per un risultato composto la prova conserva il legame fra tutti i campi della
stessa chiamata. Per esempio, l’indice di una variante determina quali campi
sono attivi e quali devono valere zero.

Nella [ricorsione](ricorsione.md) per applicare il contratto alla chiamata
figlia devi anche dimostrare che la misura diminuisce. Per [liste e
alberi](alberi.md) dimostra il caso terminale e applica l’ipotesi induttiva ai
soli sottovalori ammessi. Per un ciclo controlla che l’invariante valga
all’ingresso, che ogni passo lo conservi e faccia progredire il calcolo e
che all’uscita valga la proprietà richiesta.

## Leggere la risposta

| Esito | Come procedere |
| --- | --- |
| Contratto verificato | Cambia il corpo in un modo che dovrebbe essere impossibile per controllare la precisione della specifica. |
| Controesempio | Sostituisci i dati nei requisiti, segui la guardia e identifica il primo valore che smentisce la proprietà. Più ingressi possono essere validi testimoni dello stesso errore. |
| Dominio vuoto | Trova un ingresso concreto ammesso da tutti i requisiti insieme. |
| Prova inconclusa | Isola la domanda, riduci il calcolo o aggiungi un lemma da dimostrare. Il risolutore potrebbe aver esaurito il tempo. |
| Errore dello strumento | Verifica `z3 --version`, i percorsi e l’integrità delle risposte. Un esito mancante impedisce la firma. |

Il compilatore controlla la sintassi e i tipi prima di formulare questi
obblighi. Se segnala un errore in questa fase, correggi prima il punto indicato.
Un rifiuto durante l’[esecuzione](esecuzione.md) può avere un’altra causa.
Anche una funzione verificata può ricevere un dato esterno al suo dominio.

## Ripetere le domande SMT-LIB

Usa una cartella nuova. `--obblighi` pubblica il file dopo la verifica.
Se il comando fallisce, un file già esistente può appartenere a un altro
sorgente.

```sh
cartella=$(mktemp -d) || exit 1
./talec esempi/dispari.tale --obblighi "$cartella/dispari.smt2" &&
    z3 -smt2 "$cartella/dispari.smt2"
```

L’intestazione riporta l’impronta dei sorgenti. Ogni `check-sat` cerca una
violazione. Per `dispari` attendi sei risposte `unsat`. Nell’ordine riguardano
la sicurezza del requisito, il testimone, il calcolo a 64 bit, due lemmi e la
garanzia.

Perché il testimone richiede `unsat`? Il compilatore ha già trovato un ingresso
che dovrebbe soddisfare il requisito. Fissa quell’ingresso e chiede a Z3
se il requisito possa essere falso. La risposta `unsat` esclude questa
possibilità e conferma il testimone.

Con `sat` i vincoli ammettono una soluzione. Con `unknown` la domanda resta
aperta. Controlla tutte le risposte, anche quando l’ultima è `unsat`.
Per `area` trovi nove domande, quattro per la funzione privata e cinque
per la funzione pubblica. Il comando `reset` separa i due contesti. Il file esportato
permette di ripetere le domande con Z3. Leggi anche le ipotesi per capire
quali proprietà descrivono.

## Ricontrollare una derivazione con il nucleo

Il comando ordinario interroga Z3. Il nucleo Python ricostruisce le
conclusioni da una derivazione esplicita senza avviare Z3. Entrambi usano
lo stesso lettore e le stesse regole di controllo dei tipi. Se il nucleo
rifiuta una riga, controlla prima che il sorgente e il profilo corrispondano
al certificato.

```sh
python3 -B -m tale.nucleo esempi/quadrato.tale esempi/quadrato.prova
python3 -B -m tale.nucleo esempi/dispari.tale esempi/dispari.prova
python3 -B -m tale.nucleo esempi/massimo.tale esempi/massimo.prova
python3 -B -m tale.nucleo esempi/area.tale esempi/area.prova
python3 -B -m tale.nucleo esempi/scegli.tale esempi/scegli.prova
python3 -B -m tale.nucleo esempi/restanti.tale esempi/restanti.prova
```

| Profilo | Che cosa puoi ricostruire |
| --- | --- |
| `aritmetica 1` | Intervalli, identità di polinomi e quadrati su un parametro intero con estremi costanti. Il nucleo controlla anche le operazioni intermedie. |
| `intervalli 1` | Limiti dipendenti fra parametri, sicurezza di somme e sottrazioni e inclusione del risultato nell’intervallo promesso. |
| `ordine 1` | Ordine fra due interi, ramo scelto e garanzie di confronto e appartenenza. |
| `chiamata 1` | Delega diretta a una funzione privata, inclusione dei domini e limiti del valore restituito. |
| `chiamata 2` | Chiamate annidate nel profilo ammesso. Ogni ritorno ha un nome distinto e i parametri vengono sostituiti insieme. |

Esegui `python3 -B -m tale.nucleo esempi/massimo.tale --genera-ordine` e
leggi la derivazione prodotta. Il ramo in cui `primo > secondo` è falso
comprende sia `primo < secondo` sia la parità. In una copia `invertito.tale`
cambia soltanto la guardia in `primo < secondo`.

```sh
python3 -B -m tale.nucleo invertito.tale --controesempio 1 0
```

Con 1 e 0 il nucleo segue il ramo falso, trova zero e indica la prima
garanzia violata. Per provare un limite aritmetico, copia `quadrato.tale`
in `oltre.tale`, alza il massimo a 3037000500 e passa
`--controesempio 3037000500`. Il quadrato 9 223 372 037 000 250 000
supera il massimo 9 223 372 036 854 775 807. Il quadrato dell’ingresso
precedente resta rappresentabile, quindi il nucleo respinge quell’ingresso
come controesempio. Per i casi che escono dai profili del nucleo ricorri
alla verifica ordinaria.

Per confrontare le derivazioni, segui [i passi del nucleo](prove.md)
da un calcolo aritmetico fino alle [chiamate annidate](prove.md#come-controllare-le-chiamate-annidate-senza-z3).
Ogni profilo precisa le informazioni che possono attraversare una chiamata.

## Seguire una prova con estremi dipendenti

In `esempi/restanti.tale` vuoi sapere quanti elementi rimangono da leggere.
L’intervallo di ritorno fornisce già una [garanzia](contratti.md).

```tale
pubblica funzione restanti(lunghezza: Intero da 0 a 9223372036854775807,
                            letti: Intero da 0 a lunghezza)
    restituisce Intero da 0 a lunghezza
{
    lunghezza - letti
}
```

Con `printf '0 0\n3 0\n3 3\n10 4\n' | ./talec esempi/restanti.tale` ottieni
0, 3, 0 e 6. Per ricontrollare la prova senza Z3, esegui il comando del
nucleo per `restanti` riportato sopra. Apri `esempi/restanti.prova`.
Il testimone `0 0` dimostra che almeno una coppia è ammessa.

Indica con L la lunghezza, con N il numero di elementi letti e con M il
massimo di `Intero64`. Dalla firma il nucleo ricava, in ordine, quattro quantità
non negative. Sono L, M − L, N e L − N. L’ultima esprime il vincolo che
impedisce di leggere più elementi di quanti ne siano disponibili.

Ogni riga `somma` associa un peso intero non negativo a ciascuna ipotesi.
Il nucleo moltiplica le quantità per i rispettivi pesi, le somma e sottrae
il totale alla quantità da dimostrare non negativa. Se le variabili si
cancellano e resta una costante maggiore o uguale a zero, le ipotesi bastano
a dimostrare la tesi.

| Obiettivo | Quantità da provare non negativa | Pesi |
| --- | --- | --- |
| Minimo a 64 bit | (L − N) + 2⁶³ | `somma 0 0 0 1` |
| Massimo a 64 bit | M − (L − N) | `somma 0 1 1 0` |
| Limite inferiore promesso | L − N | `somma 0 0 0 1` |
| Limite superiore promesso | L − (L − N) | `somma 0 0 1 0` |

Per dimostrare che L − N è al massimo M, riscrivi la tesi come
M − (L − N) ≥ 0. A sinistra ottieni la somma di M − L e N, che sono la seconda
e la terza ipotesi. Per l’ultimo limite basta N.

Questo profilo accetta una sola funzione scalare senza ricorsione né chiamate.
I requisiti confrontano direttamente parametri e numeri e si uniscono con
`e`. Il corpo usa nomi, numeri, somme e sottrazioni. Il nucleo verifica
ogni calcolo intermedio, poi i passi e le garanzie. Per [indice](funzioni.md)
serve la verifica ordinaria perché il corpo delega il calcolo a una funzione
privata.

## Distinguere il piano di macchina

```sh
cartella=$(mktemp -d) || exit 1
./talec esempi/area.tale --piano > "$cartella/area.smt2" &&
    z3 -smt2 "$cartella/area.smt2"
```

Per `area` il modello lascia libero il risultato della funzione privata.
L’unica risposta `unsat` riguarda il passaggio degli argomenti e il ripristino
dello stato. La prova assume che ci sia spazio sulla pila e che le celle
salvate siano intatte al ritorno.

Il piano rappresenta i registri e gli indicatori ARM64 come sequenze di bit.
Il riscontro indipendente legge i byte, controlla gli operandi e le destinazioni
dei salti e può impedire la firma anche quando il contratto è valido.
Il sistema operativo provvede a caricare in memoria la versione firmata,
a metterle a disposizione le risorse e a eseguirla.

## Controllare anche il dato che smentisce il programma

Prendi una copia in cui la guardia del massimo sceglie sistematicamente il
minore. Il programma seguente merita una diagnosi precisa.

```tale rifiuta: Garanzia violata
pubblica funzione invertito(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato >= primo }
    garantisce { risultato >= secondo }
    garantisce { risultato == primo o risultato == secondo }
{
    se primo < secondo { primo } altrimenti { secondo }
}
```

Salva il testo come `invertito.tale`. Il risolutore generale può scegliere una
coppia diversa a ogni verifica. Per costruire a mano un caso ripetibile scegli
1 e 0. La guardia è falsa. Il secondo ramo produce 0. Confronta 0 con il
primo dato, 1. La prima garanzia è già falsa.

```sh
python3 -B -m tale.nucleo invertito.tale --controesempio 1 0
python3 -B -m tale.nucleo invertito.tale --controesempio 1 1
```

Nel primo comando il codice 0 indica che il nucleo ha **confermato l’errore**.
Nel secondo il codice 1 indica il rifiuto del testimone perché i due dati
uguali soddisfano tutte le garanzie. La funzione resta sbagliata. Ripetere la verifica
su 1 e 1 mostra soltanto che le due guardie scelgono lo stesso ramo su quella
coppia.

## Diagnosticare una derivazione alterata

Per scoprire che cosa controlla una regola, cambia l’ultima riga della
derivazione di `restanti` da `somma 0 0 1 0` a `somma 1 0 0 0`. Lascia intatti
il sorgente, il testimone e le altre combinazioni.

```sh
cartella=$(mktemp -d)
sed 's/^somma 0 0 1 0$/somma 1 0 0 0/' esempi/restanti.prova > "$cartella/errata.prova"
python3 -B -m tale.nucleo esempi/restanti.tale "$cartella/errata.prova"
```

Il coefficiente 1 ora seleziona L invece di N. Sottraendo L alla tesi N
rimane N − L, che per (3, 0) vale −3. Il nucleo segnala
`La somma non dimostra il limite richiesto.`

Ripeti il controllo sullo stesso sorgente con la derivazione originale
`esempi/restanti.prova`. Il suo successo permette di isolare il difetto nella
combinazione di ipotesi che hai modificato. Per dimostrare che il programma
viola il contratto occorrerebbe invece un ingresso ammesso per cui il
calcolo fallisce o la garanzia è falsa.

## Seguire la catena dei controlli

| Se devi sapere… | Prima operazione | Riferimento |
| --- | --- | --- |
| Che cosa hai effettivamente promesso | Calcola dominio e conseguenze di ciascuna clausola | [Contratti](contratti.md) |
| Che cosa sta cercando di escludere il compilatore | Individua il percorso e leggi le ipotesi disponibili | [Obblighi](obblighi.md) |
| Quale conclusione puoi ricostruire da una derivazione | Confronta la regola e le premesse col profilo del nucleo | [Prove](prove.md) |
| Quale valutazione prescrive il modello proposto | Segui una riduzione, compresa l’eventuale uscita per errore | [Semantica](semantica.md) |
| Quali ipotesi separano un enunciato dal risultato osservabile | Elenca le regole del calcolo, le assunzioni della macchina e quelle di esecuzione | [Sistema assiomatico proposto](teoria.md) |

Se `--verifica` riesce, il contratto vale per il modulo che il compilatore ha
letto. Per estendere la conclusione all’eseguibile occorre anche stabilire
la corrispondenza fra sorgente e istruzioni e precisare le ipotesi sul sistema
che le esegue. Il piano mostra i controlli disponibili per il calcolo scelto.
Il capitolo sui [fondamenti](fondamenti.md) chiarisce a quale livello vale
ciascuna affermazione.
