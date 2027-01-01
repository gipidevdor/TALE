<!-- SPDX-License-Identifier: Apache-2.0 -->

# Verifica, obblighi e prove

Dopo aver scritto un [contratto](contratti.md), chiedi al compilatore di
cercare dove potrebbe fallire. Una riga di dati mette alla prova un caso.
La verifica riguarda ogni valore ammesso, comprese le scelte di ramo e
le operazioni intermedie.

## Costruire un controesempio piccolo

Per eseguire gli esempi segui la [tabella della specifica](specifica.md#valori-e-rappresentazioni-nella-0-1-0).
Nel sorgente `Intero` indica qui il tipo a 64 bit con segno.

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

Per una prova sul massimo di `Intero64` nella [grafia eseguibile](specifica.md#valori-e-rappresentazioni-nella-0-1-0) individua l’operazione che il corpo
deve effettivamente eseguire. Una garanzia può descrivere un quadrato anche
quando il programma evita di calcolarlo. Riprendi il [caso al limite](espressioni.md#percorsi-e-limiti-degli-interi)
per distinguere il valore di una formula dalla sicurezza di ogni passaggio.

Per ricostruire la domanda matematica su un prodotto intermedio leggi
[un obbligo alla volta](obblighi.md#un-obbligo-alla-volta). Troverai anche
gli obblighi di terminazione delle [chiamate ricorsive](obblighi.md#perché-una-chiamata-ricorsiva-termina).

## Usare il contratto di un’altra funzione

Chi chiama una funzione deve dimostrare che gli argomenti effettivi soddisfano
i requisiti della funzione chiamata. Per completare la propria prova può poi
usare le garanzie dichiarate. Il ragionamento deve valere per ogni risultato
ammesso dalla firma con le sue garanzie. Se il requisito è raggiungibile,
il corpo della funzione chiamata deve essere già stato giustificato.
Nello stesso gruppo ricorsivo occorre invece provare la discesa su
quell’arco per applicare l’ipotesi induttiva.

Nell’[esercizio su `area`](sintassi.md#una-chiamata-con-contratto) chiediti
dove nasce il primo obbligo che fallisce. Se la misura supera il massimo
ammesso da `quadrato`, fermati prima della chiamata. Se la misura è ammessa
ma il contratto promette troppo poco, cerca un risultato che la privata
potrebbe restituire secondo quel contratto. Confrontalo con il limite
pubblico. Gli [obblighi alla chiamata](obblighi.md#quale-contratto-può-usare-chi-chiama)
mostrano quali ipotesi restano disponibili al ritorno.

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
| Dominio vuoto | Verifica se i vincoli ammettono una tupla intera. Per esempio, con $0\le i<n$ e $n=0$ manca un indice. Se volevi indicare il confine, usa $0\le i\le n$. |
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
Per passare a due funzioni, [ripeti la verifica di `area`](obblighi.md#come-ripetere-una-verifica)
e cerca il comando `reset`. Quali ipotesi restano valide quando cambia la
funzione? Confronta il primo requisito di ciascun contesto.

## Ricontrollare una derivazione con il nucleo

Il comando ordinario interroga Z3. Il nucleo Python ricostruisce le
conclusioni da una derivazione esplicita senza avviare Z3. Entrambi usano
lo stesso lettore e le stesse regole di controllo dei tipi. Se il nucleo
rifiuta una riga, controlla prima che il sorgente e il profilo corrispondano
al certificato.

Parti da [quadrato](prove.md#quanto-può-valere-il-quadrato) e dalla
[somma dei dispari](prove.md#come-ricontrollare-la-somma-dei-dispari-senza-z3).
Per i confronti segui [massimo](prove.md#come-controllare-il-massimo-di-due-interi-senza-z3).
Per il passaggio da una funzione all’altra confronta [area](prove.md#come-controllare-la-chiamata-da-area-a-quadrato-senza-z3)
e le [chiamate annidate](prove.md#come-controllare-le-chiamate-annidate-senza-z3).
Se il limite di un parametro dipende da un altro, segui
[la prova di inclusione per `restanti`](prove.md#controllare-le-inclusioni-senza-z3).
Qui sotto trovi i profili ammessi. Scegli quello che corrisponde alla
proprietà che vuoi ricostruire.

| Profilo | Che cosa puoi ricostruire |
| --- | --- |
| `aritmetica 1` | Intervalli, identità di polinomi e quadrati su un parametro intero con estremi costanti. Il nucleo controlla anche le operazioni intermedie. |
| `intervalli 1` | Limiti dipendenti fra parametri, sicurezza di somme e sottrazioni e inclusione del risultato nell’intervallo promesso. |
| `ordine 1` | Ordine fra due interi, ramo scelto e garanzie di confronto e appartenenza. |
| `chiamata 1` | Delega diretta a una funzione privata, inclusione dei domini e limiti del valore restituito. |
| `chiamata 2` | Chiamate annidate nel profilo ammesso. Ogni ritorno ha un nome distinto e i parametri vengono sostituiti insieme. |

Genera la derivazione di `massimo` seguendo il [confronto fra due interi](prove.md#come-controllare-il-massimo-di-due-interi-senza-z3).
Il ramo in cui `primo > secondo` è falso ammette sia `primo < secondo` sia
l’uguaglianza. Per provare una coppia concreta usa la
[guardia invertita](#controllare-anche-il-dato-che-smentisce-il-programma).

Copia `esempi/quadrato.tale` in `oltre.tale` e porta il limite a 3037000500.
Esegui `python3 -B -m tale.nucleo oltre.tale --controesempio 3037000500`.
Il prodotto supera il [massimo rappresentabile](sintassi.md#una-chiamata-con-contratto).
Riprova con 3037000499. Il quadrato rientra nei limiti e il nucleo respinge
questo secondo dato come controesempio. Per i casi fuori dai profili della
tabella ricorri alla verifica ordinaria.

## Seguire una prova con estremi dipendenti

In [`restanti.tale`](../../esempi/restanti.tale) la firma delimita il numero
di elementi che rimangono da leggere. Prova gli estremi e un caso intermedio.

```sh
printf '0 0\n3 0\n3 3\n10 4\n' | ./talec esempi/restanti.tale
```

Leggi 0, 3, 0 e 6. Per l’ingresso `10 4` la firma ammette tutti i risultati
fra 0 e 10. Se il corpo restituisse sempre zero, rispetterebbe comunque
l’intervallo dichiarato. Come puoi obbligare la funzione a restituire 6
per quella coppia e il conteggio esatto per tutte le altre?

```tale
pubblica funzione da_leggere(lunghezza: Intero da 0 a 9223372036854775807,
                             letti: Intero da 0 a lunghezza)
    restituisce Intero da 0 a lunghezza
    garantisce { risultato + letti == lunghezza }
{
    lunghezza - letti
}
```

La garanzia permette di ricostruire la lunghezza iniziale. Prova ora la
variante che restituisce sempre zero. Per esempio, con lunghezza 10 e
4 elementi letti la verifica richiederebbe che `0 + 4 == 10`.

```tale rifiuta: Garanzia violata
pubblica funzione da_leggere(lunghezza: Intero da 0 a 9223372036854775807,
                             letti: Intero da 0 a lunghezza)
    restituisce Intero da 0 a lunghezza
    garantisce { risultato + letti == lunghezza }
{
    0
}
```

Per esaminare la prova del programma originale, segui il
[controllo delle inclusioni](prove.md#controllare-le-inclusioni-senza-z3).
Nel [certificato di `restanti`](../../esempi/restanti.prova) il testimone
`0 0` mostra che il dominio contiene almeno una coppia. Le quattro righe
`somma` giustificano due proprietà distinte.

| Righe del certificato | Che cosa puoi concludere |
| --- | --- |
| Le due righe dopo `calcolo` | La sottrazione rientra nei limiti degli interi con segno a 64 bit. |
| Le due righe dopo `corpo`, ciascuna preceduta da `tesi` | Il valore ottenuto appartiene all’intervallo dichiarato nella firma. |

Quale riga dimostra che la somma del risultato e degli elementi letti
è uguale alla lunghezza? Nessuna. La nuova funzione `da_leggere` richiede
una prova anche di quell’uguaglianza. Il certificato del sorgente originale
copre soltanto gli obblighi che quel sorgente genera.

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
Nel secondo il codice 1 respinge il testimone. Per 1 e 1 entrambe le versioni
del programma restituiscono 1, anche se le guardie `<` e `>` risultano entrambe
false. Una sola coppia che soddisfa il contratto lascia aperta la ricerca
di altri ingressi che lo violano.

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
