<!-- SPDX-License-Identifier: Apache-2.0 -->

# Verifica, obblighi e prove

Dopo aver scritto un [contratto](contratti.md), chiedi al compilatore di
cercare dove potrebbe fallire. Una riga di dati mette alla prova un caso.
La verifica riguarda ogni valore ammesso, comprese le scelte di ramo e
le operazioni intermedie.

## Costruire un controesempio piccolo

Salva questa funzione come `soglia.tale`. La specifica richiede una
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

Attendi 0, 7, 7 e 12. Su una copia cambia soltanto la guardia del corpo in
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

Un obbligo è una domanda precisa con le sole ipotesi disponibili nel punto
del programma in cui nasce. Per una funzione intera senza chiamate segui
questa sequenza.

1. Controlla gli intervalli dei parametri nell’ordine della firma, poi
   i requisiti espliciti finché quelli precedenti sono veri. Anche decidere
   di scartare un dato deve essere sicuro.
2. Cerca un ingresso che soddisfi tutti i requisiti e ricontrollalo. Con
   `x > 0` e `x <= 0` nessun testimone esiste. Il dominio vuoto blocca la prova.
3. Per gli ingressi ammessi controlla ogni operazione del corpo sul percorso
   che la esegue. In `se` usa la condizione nel primo ramo e la sua negazione
   nell’altro. Per `e` e `o` rispetta il corto circuito.
4. Dimostra ogni passo `dimostra` sul risultato calcolato. Un passo già
   provato può aiutare quelli successivi. Un lemma falso impedisce di
   proseguire anche quando la garanzia sarebbe vera.
5. Cerca, per ciascuna garanzia, dati ammessi che la rendano falsa. Il
   controllo comprende entrambi gli estremi dell’intervallo di ritorno.

Il tipo `Intero` comprende da −2⁶³ a 2⁶³ − 1. In `(x + 1) - 1` l’addizione
fallisce per il massimo anche se la formula si semplifica in x. Garanzie,
misure e lemmi usano interi matematici. Una loro moltiplicazione può così
descrivere un quadrato che il programma evita di calcolare.

Per ricostruire la domanda matematica su un prodotto intermedio leggi
[un obbligo alla volta](obblighi.md#un-obbligo-alla-volta). Troverai anche
gli obblighi di terminazione delle [chiamate ricorsive](obblighi.md#perché-una-chiamata-ricorsiva-termina).

## Usare il contratto di un’altra funzione

Il chiamante deve dimostrare i requisiti del destinatario sui dati effettivi.
Può poi ragionare su qualunque valore conforme alle garanzie dichiarate.
In `esempi/area.tale` il parametro pubblico va da 0 a 100. Il quadrato privato
accetta da 0 a 3 037 000 499 e promette il prodotto del parametro per se
stesso. Il chiamante può dedurne i limiti da 0 a 10 000. Una garanzia privata
ridotta a `risultato >= 0` lascia aperta anche la risposta 10 001.

Nei valori composti tutti i campi di una chiamata appartengono allo stesso
esito. La prova tiene insieme l’indice di una variante, i campi attivi e
gli zeri prescritti per gli altri casi. In [ricorsione](ricorsione.md)
l’uso del contratto del figlio richiede anche il calo della misura. Nelle
[liste e negli alberi](alberi.md) si dimostra il caso terminale e si usa
l’ipotesi sui soli sottovalori ammessi. Nei cicli si controllano ingresso,
conservazione dell’invariante, progresso e proprietà all’uscita.

## Leggere la risposta

| Esito | Come procedere |
| --- | --- |
| Contratto verificato | Cambia il corpo in un modo che dovrebbe essere impossibile per controllare la precisione della specifica. |
| Controesempio | Sostituisci i dati nei requisiti, segui la guardia e identifica il primo valore che smentisce la proprietà. Più ingressi possono essere validi testimoni dello stesso errore. |
| Dominio vuoto | Trova un ingresso concreto ammesso da tutti i requisiti insieme. |
| Prova inconclusa | Isola la domanda, riduci il calcolo o aggiungi un lemma da dimostrare. Il risolutore potrebbe aver esaurito il tempo. |
| Errore dello strumento | Verifica `z3 --version`, i percorsi e l’integrità delle risposte. Un esito mancante impedisce la firma. |

Una diagnosi di lettura o di tipo precede queste domande. Correggi prima la
posizione indicata. Un dato respinto durante l’[esecuzione](esecuzione.md)
può invece essere esterno al dominio di una funzione verificata.

## Ripetere le domande SMT-LIB

Usa una cartella nuova. `--obblighi` pubblica il file dopo la verifica.
Se il comando fallisce, un file già esistente può appartenere a un altro
sorgente.

```sh
cartella=$(mktemp -d)
./talec esempi/dispari.tale --obblighi "$cartella/dispari.smt2" &&
    z3 -smt2 "$cartella/dispari.smt2"
```

L’intestazione riporta l’impronta del materiale sorgente. Ogni `check-sat`
cerca una violazione. In `dispari` attendi sei risposte `unsat`. Nell’ordine
riguardano la sicurezza del requisito, il testimone, il calcolo a 64 bit,
due lemmi e la garanzia. Per il testimone il compilatore ha già trovato un
valore e cerca di smentire il requisito proprio su quel valore.

`sat` indica che i vincoli ammettono una soluzione. `unknown` lascia la
domanda aperta. Controlla ogni risposta anche se l’ultima è `unsat`.
Per `area` le domande sono nove, quattro della privata e cinque della
pubblica. `reset` separa i contesti. Il file esportato permette di ripetere
le domande con Z3. Leggi anche le ipotesi per sapere che cosa modellano.

## Ricontrollare una derivazione con il nucleo

Il comando ordinario usa Z3. Il nucleo Python controlla in modo indipendente
una derivazione nei profili disponibili. Puoi usarlo senza avviare Z3.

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
| `chiamata 1` | Delega diretta a una privata, inclusione dei domini e limiti del valore restituito. |
| `chiamata 2` | Chiamate annidate nel profilo ammesso. Ogni ritorno ha un nome distinto e i parametri vengono sostituiti insieme. |

Con `python3 -B -m tale.nucleo esempi/massimo.tale --genera-ordine` leggi
la derivazione generata. Il ramo falso di `primo > secondo` comprende la
parità. In una copia `invertito.tale` cambia la sola guardia in `primo < secondo`.

```sh
python3 -B -m tale.nucleo invertito.tale --controesempio 1 0
```

Il nucleo segue il ramo falso, trova zero e indica la prima garanzia violata.
Per un limite aritmetico allarga in una copia `oltre.tale` di `quadrato.tale`
il massimo a 3037000500 e passa `--controesempio 3037000500`. Il prodotto
9 223 372 037 000 250 000 supera 9 223 372 036 854 775 807. Il valore
precedente resta rappresentabile e viene respinto come controesempio.
Un profilo fuori dalla copertura del nucleo richiede la verifica ordinaria.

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

Chiama L la lunghezza, N il numero di elementi letti e M il massimo
intero. Il nucleo ricava dalla firma quattro quantità non negative,
nell’ordine L, M − L, N, L − N. L’ultima esprime il vincolo fra i due dati.
Ogni riga `somma` assegna un peso intero non negativo a ciascuna ipotesi.
Il nucleo sottrae la somma pesata alla quantità da provare. Deve restare
una costante maggiore o uguale a zero.

| Obiettivo | Quantità da provare non negativa | Pesi |
| --- | --- | --- |
| Minimo a 64 bit | (L − N) + 2⁶³ | `somma 0 0 0 1` |
| Massimo a 64 bit | M − (L − N) | `somma 0 1 1 0` |
| Limite inferiore promesso | L − N | `somma 0 0 0 1` |
| Limite superiore promesso | L − (L − N) | `somma 0 0 1 0` |

Per il massimo sommi M − L e N. Per l’ultimo limite basta N.
Questo profilo accetta una sola funzione scalare senza ricorsione né chiamate.
I requisiti confrontano direttamente parametri e numeri e si uniscono con
`e`. Il corpo usa nomi, numeri, somme e sottrazioni. Il nucleo verifica
ogni calcolo intermedio, poi i passi e le garanzie. Per [indice](funzioni.md)
serve la verifica ordinaria perché il corpo delega il calcolo a una privata.

## Distinguere il piano di macchina

```sh
./talec esempi/area.tale --piano > "$cartella/area.smt2" &&
    z3 -smt2 "$cartella/area.smt2"
```

Per `area` l’unico `unsat` riguarda il passaggio degli argomenti e il
ripristino dello stato, assumendo spazio di pila disponibile e celle salvate
intatte al ritorno. Il valore restituito dalla privata nel modello è arbitrario.
Il piano usa parole di bit per i registri e gli indicatori ARM64. Il riscontro
indipendente legge i byte, controlla operandi e destinazioni dei salti e
può impedire la firma anche quando il contratto è valido. Al sistema operativo
restano la mappatura, la disponibilità delle risorse e l’esecuzione della
versione firmata.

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
Nel secondo il codice 1 indica il rifiuto del testimone perché la parità
soddisfa tutte le garanzie. La funzione resta sbagliata. Ripetere la verifica
su 1 e 1 dimostra soltanto che quel singolo ingresso non separa le due guardie.

## Diagnosticare una derivazione alterata

Per scoprire che cosa controlla una regola, cambia l’ultima riga della
derivazione di `restanti` da `somma 0 0 1 0` a `somma 1 0 0 0`. Lascia intatti il sorgente,
il testimone e le altre combinazioni.

```sh
cartella=$(mktemp -d)
sed 's/^somma 0 0 1 0$/somma 1 0 0 0/' esempi/restanti.prova > "$cartella/errata.prova"
python3 -B -m tale.nucleo esempi/restanti.tale "$cartella/errata.prova"
```

Il coefficiente 1 ora seleziona L invece di N. Sottraendo L alla tesi N
rimane N − L, che per (3, 0) vale −3. Leggi la diagnosi
`La somma non dimostra il limite richiesto.` L’errore riguarda il
tentativo di derivazione. Puoi distinguerlo da una funzione errata ripetendo
il controllo di `esempi/restanti.prova` sullo stesso sorgente. Il rifiuto
di una derivazione e la presenza di un controesempio al programma rispondono
a domande diverse.

## Seguire la catena dei controlli

| Se devi sapere… | Prima operazione | Riferimento |
| --- | --- | --- |
| Che cosa hai effettivamente promesso | Calcola dominio e conseguenze di ciascuna clausola | [Contratti](contratti.md) |
| Che cosa sta cercando di escludere il compilatore | Individua il percorso e leggi le ipotesi disponibili | [Obblighi](obblighi.md) |
| Quale conclusione puoi ricostruire da una derivazione | Confronta la regola e le premesse col profilo del nucleo | [Prove](prove.md) |
| Quale valutazione prescrive il modello proposto | Segui una riduzione, compresa l’eventuale uscita per errore | [Semantica](semantica.md) |
| Quali ipotesi separano un enunciato dal risultato osservabile | Elenca le regole del calcolo, le assunzioni della macchina e quelle di esecuzione | [Sistema assiomatico proposto](teoria.md) |

Il successo di `--verifica` vale per il contratto del modulo letto.
Per un’asserzione sull’eseguibile occorrono anche una corrispondenza
tra sorgente e istruzioni e le ipotesi sul sistema ospite. Il piano
espone i controlli disponibili per il calcolo scelto. Il capitolo sui [fondamenti](fondamenti.md) precisa il livello a cui si colloca ogni
ulteriore affermazione.
