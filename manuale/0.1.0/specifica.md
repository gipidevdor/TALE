<!-- SPDX-License-Identifier: Apache-2.0 -->

# Specifica del linguaggio

L’edizione 0.1.0 definisce la forma dei sorgenti TALE, le condizioni per
accettarli e il significato di una chiamata. Per sapere se una frase è
ammessa parti dalla [grammatica](grammatica.md). Per stabilire che cosa
deve valere prima e dopo il calcolo usa le regole seguenti.

Considera la firma di una funzione che riceve la lunghezza di una sequenza
e il numero di elementi già letti. La grammatica ti dice dove scrivere i due
parametri. Le regole sulla visibilità dei nomi stabiliscono se puoi usare la
lunghezza per delimitare il secondo parametro. Il contratto precisa quali coppie puoi
passare alla funzione e che cosa puoi dedurre dal risultato. Nell’esempio
[residuo](#ingressi-esito-e-controesempio) puoi verificare separatamente
queste tre proprietà.

## Valori e rappresentazioni nella 0.1.0

Prima di copiare una firma, controlla se stai leggendo la definizione
matematica o un esempio destinato a `talec`. Nelle due notazioni lo stesso
nome può indicare insiemi diversi.

| Valori | Tipo nella specifica | Come scrivere il programma con il compilatore attuale |
| --- | --- | --- |
| Tutti gli interi matematici | `Intero` | Le formule di prova possono usare questi valori. Il compilatore non dispone ancora di un tipo eseguibile per gli interi di grandezza arbitraria. |
| Interi con segno da $-2^{63}$ a $2^{63}-1$ | `Intero64` | Scrivi `Intero` per i parametri e per il risultato. Anche i risultati intermedi delle operazioni eseguite nel corpo devono rientrare nei 64 bit. |

Considera `x + 1` per $x = 2^{63}-1$. Nella specifica, se `x` ha tipo
`Intero`, ottieni $2^{63}$. Se invece copi il calcolo nel corpo di una
funzione con parametro e risultato `Intero`, il compilatore attuale deve
respingere la funzione quando il contratto ammette quel dato. Puoi provare
il caso limite nel [laboratorio](laboratorio.md). Per seguire il calcolo
nei diversi contesti consulta le [tre firme del successivo](algebra.md#tre-firme-per-il-successivo).

Le [chiamate pure](chiamate-pure.md) precisano quando si può usare una
garanzia per induzione. Le [chiamate con stato](chiamate-viste.md)
stabiliscono quali celle e permessi ritrova il chiamante. La
[correttezza della catena](correttezza.md) collega questi risultati agli
obblighi di prova e al comportamento osservabile di una traduzione.

La [distinzione fra funzione pura e funzione applicativa](algebra.md#funzioni-pure-e-funzioni-applicative)
fa parte del significato di una chiamata. Il contratto di una funzione
applicativa precisa quali dati del sistema può consultare o modificare
e quali interazioni con l’ambiente sono ammesse, nel loro ordine.

## Mappa delle regole

| Oggetto | Dove si trova la regola |
| --- | --- |
| Testo, parole, numeri e nomi | [Lessico](lessico.md) e [produzioni lessicali](grammatica.md#parole-e-righe) |
| Unità di compilazione e visibilità | [Funzioni](funzioni.md) e [dipendenze](grammatica.md#file-principale-e-dipendenze) |
| Operatori, condizioni e valutazione | [Precedenze](espressioni.md#tipi-e-precedenze), [intermedi](espressioni.md#percorsi-e-limiti-degli-interi) e [rami](espressioni.md) |
| Tipi e uguaglianza | [Scalari e strutture](tipi.md), [varianti](varianti.md) e [intervalli dipendenti](grammatica.md#intervalli-dipendenti) |
| Dominio, misura, esito e lemmi | [Contratti](contratti.md), [ricorsione](ricorsione.md) e [liste e alberi](alberi.md) |
| Proprietà, inizializzazione e durata | [Memoria locale](memoria.md), [viste](viste.md) e [letture e scritture](grammatica.md#spazi-e-prestiti-locali) |
| Passi su più dati | [Ripetizioni](funzioni.md), [sequenze, scansioni e nastri](scansione.md) |
| Rappresentazione esterna | [Ingressi e lotti](esecuzione.md) e [codici di uscita](comando.md#interpretare-gli-esiti) |
| Obblighi e prove indipendenti | [Verifica](verifica.md) e [nucleo](verifica.md#ricontrollare-una-derivazione-con-il-nucleo) |

## Come collegare il sorgente alle dimostrazioni

| Domanda | Regola disponibile | Trattazione matematica |
| --- | --- | --- |
| Che tipo ha il risultato? | [Scalari, strutture e generici](tipi.md) | [Giudizi, contesti e derivazioni](fondamenti.md) |
| Che cosa cambia se una firma dipende da un dato? | [Intervalli e inclusioni](contratti.md#leggere-il-contratto-nella-firma) | [Raffinamenti e famiglie di tipi](dipendenti.md) |
| Una somma nel ramo scartato può fallire? | [Tre diagnosi da riprodurre](laboratorio.md) | [Equazioni del calcolo](teoria.md) e [riduzioni](semantica.md) |
| Quando posso riscrivere un byte? | [Durata delle viste](viste.md) | [Permessi ed esclusività](permessi.md) |
| Quale risultato si osserva sulla macchina? | [Processo e uscita](esecuzione.md) | [Modello dei segnali](elettronica.md) e [obblighi di traduzione](catena.md) |

Per decidere quali firme sono ammesse nella 0.1.0, leggi la [grammatica](grammatica.md)
insieme alle regole contestuali di questa edizione.
L’ultima colonna spiega come formulare il problema in termini matematici.
Per estendere il controllo degli intervalli a una famiglia di tipi arbitraria
occorre precisare come rappresentare e verificare una prova che dipende da un
valore.

## Come si decide se un programma è valido

1. **Lettura.** Il sorgente deve rispettare il [lessico](lessico.md) e le produzioni della forma scelta. La grammatica prevede regole iniziali diverse per la forma corrente e per quella storica.
2. **Nomi e tipi.** Ogni uso deve individuare una dichiarazione visibile. Il compilatore controlla il tipo di ogni espressione, compresi i rami che non saranno eseguiti.
3. **Dominio.** Almeno una combinazione dei parametri deve soddisfare tutti i vincoli. Si controllano gli intervalli della firma e poi i requisiti espliciti. Ogni requisito deve poter essere calcolato in sicurezza sul percorso che lo raggiunge.
4. **Calcolo.** Per ogni ingresso ammesso, ogni operazione eseguita deve essere definita. Ogni chiamata deve rispettare il dominio della funzione chiamata. Una chiamata ricorsiva deve anche giustificare la discesa. I prestiti devono consentire gli accessi compiuti su quel percorso.
5. **Risultato.** Il valore calcolato dal corpo deve appartenere al tipo di ritorno. I passi di prova devono seguire dalle ipotesi disponibili e dai passi già dimostrati. Tutte le garanzie, compresi i vincoli sugli estremi dell’intervallo di ritorno, devono valere per ogni ingresso ammesso.

### Controllare anche il ramo escluso

Il compilatore deve assegnare un tipo a entrambi i rami di una scelta.
Per la sicurezza delle operazioni conta invece quali rami si possono
raggiungere. Nella funzione seguente la condizione è sempre vera. Il ramo
`altrimenti` ha il tipo richiesto e la somma che contiene non viene mai
eseguita.

```tale
pubblica funzione scelta(x: Intero) restituisce Intero da 1 a 1
{ se vero { 1 } altrimenti { 9223372036854775807 + 1 } }
```

Sostituisci la somma con `falso`. Il ramo `se` produce un intero, quello
introdotto da `altrimenti` un valore logico. La scelta è quindi priva di
un tipo comune anche se la condizione è sempre vera.

```tale rifiuta: i due rami di «se» devono avere lo stesso tipo
pubblica funzione scelta(x: Intero) restituisce Intero da 1 a 1
{ se vero { 1 } altrimenti { falso } }
```

Ripristina la somma e cambia solo la guardia in `falso`. Ora i due rami
hanno lo stesso tipo. Il ramo selezionato esegue però una somma il cui
risultato supera il massimo rappresentabile.
Per distinguere questa diagnosi da una garanzia falsa consulta il [laboratorio](laboratorio.md#riconoscere-tre-rifiuti-distinti).

```tale rifiuta: Superamento dei 64 bit nel calcolo del risultato
pubblica funzione scelta(x: Intero) restituisce Intero da 1 a 1
{ se falso { 1 } altrimenti { 9223372036854775807 + 1 } }
```

### Riconoscere l’esito della verifica

Per capire perché il compilatore si è fermato, cerca nella
[risposta del verificatore](verifica.md#leggere-la-risposta) l’obbligo
rimasto aperto. Se hai un controesempio, sostituisci i dati nella formula
e individua il primo passaggio falso. Se la prova è inconclusa o lo
strumento ha segnalato un errore, la validità della formula resta da stabilire.

## Significato di una chiamata

Considera una funzione scalare. Indichiamo con **x** tutti gli argomenti
di una chiamata, nell’ordine della firma. Se i parametri sono due, una coppia
come `(5, 2)` costituisce un solo ingresso. Il **dominio D** comprende gli
ingressi che rispettano sia i vincoli sui tipi sia i requisiti espliciti.

Fissato un ingresso ammesso, raccogliamo in **R(x)** i valori del tipo di
ritorno che soddisfano tutte le garanzie per quell’ingresso. La lettera **f**
indica la funzione calcolata dal corpo. Il verificatore deve stabilire che
per ogni ingresso ammesso il risultato appartiene all’insieme consentito.

$$
\forall x \in D,\quad f(x) \in R(x).
$$

Due controlli chiariscono la portata di questa regola. Se D è vuoto, non
esiste alcun dato su cui una promessa possa essere smentita. Per questo TALE
richiede che almeno un ingresso soddisfi i requisiti. Se invece D contiene
un ingresso per il quale R(x) è vuoto, nessun risultato può soddisfare il
contratto su quell’ingresso. Accadrebbe, per esempio, se al valore zero
chiedessimo contemporaneamente un risultato positivo e uno negativo.

Il chiamante deve provare che gli argomenti appartengono a D. Dopo la
chiamata può usare le proprietà comuni a tutti i valori di R(x).
Il corpo può calcolare sempre lo stesso risultato anche se il contratto ne ammette diversi.

## Regole di chiamata

Segui le due chiamate in `precedente(avanza(x))`. Con l’ingresso 9,
`avanza` restituisce 10 e `precedente` restituisce 9. Quali informazioni
servono per provare che la composizione rispetta la firma su tutti gli
ingressi?

```tale
pubblica funzione ingresso(x: Intero da 0 a 9) restituisce Intero da 0 a 9
{ precedente(avanza(x)) }

funzione avanza(x: Intero da 0 a 9) restituisce Intero da 1 a 10
{ x + 1 }

funzione precedente(y: Intero da 1 a 10) restituisce Intero da 0 a 9
{ y - 1 }
```

| Passaggio | Ipotesi a disposizione | Obbligo |
| --- | --- | --- |
| Chiamare `avanza(x)` | Dal parametro di `ingresso` sai che `0 <= x e x <= 9`. | Dimostrare che `x` appartiene al dominio di `avanza`. |
| Chiamare `precedente(y)` | Chiamiamo `y` il valore di `avanza(x)`. La firma di `avanza` assicura `1 <= y e y <= 10`. | Dimostrare che `y` appartiene al dominio di `precedente`. |
| Restituire il valore | La firma di `precedente` assicura un intero fra 0 e 9. | Dimostrare l’inclusione nell’intervallo di ritorno di `ingresso`. |

**Prova a ricostruire il dato iniziale.** Aggiungi alla funzione pubblica
`garantisce { risultato == x }`. Le due firme delimitano i risultati. Con `x = 4`, per esempio, la firma di `avanza` ammette 1.
Con 1 in ingresso la firma di `precedente` ammette 0. Il risultato 0 è
diverso da 4 e basta a smentire la nuova garanzia sulla base delle sole firme.
Per dimostrare l’uguaglianza, specifica esattamente il risultato delle due
funzioni private.
Aggiungi, subito dopo ciascuna firma privata, la clausola corrispondente.

| Funzione | Garanzia aggiuntiva |
| --- | --- |
| `avanza` | `garantisce { risultato == x + 1 }` |
| `precedente` | `garantisce { risultato == y - 1 }` |

Ripeti la verifica. Ora puoi sostituire nella seconda garanzia il valore
promesso dalla prima e concludere `(x + 1) - 1 == x`.

**Prova a indebolire una firma.** Riparti dal programma originale. Abbassa da 1 a 0 l’estremo inferiore del risultato di `avanza`.
La sua somma rispetta ancora la firma. La nuova firma ammette però anche
lo zero, che `precedente` esclude.

```tale rifiuta: Precondizione di precedente violata
pubblica funzione ingresso(x: Intero da 0 a 9) restituisce Intero da 0 a 9
{ precedente(avanza(x)) }

funzione avanza(x: Intero da 0 a 9) restituisce Intero da 0 a 10
{ x + 1 }

funzione precedente(y: Intero da 1 a 10) restituisce Intero da 0 a 9
{ y - 1 }
```

Per applicare la stessa regola a una [chiamata ricorsiva](ricorsione.md)
devi prima giustificare la diminuzione della misura. Nel caso degli
[alberi](alberi.md) puoi ricavare la misura dalla struttura del dato.

## Ingressi, esito e controesempio

Salva questo programma in `residuo.tale`. Il primo parametro indica quanti
elementi erano disponibili all’inizio. Il secondo conta quanti ne hai già
usati. Se il totale è 5, il numero degli elementi usati può essere qualunque
intero da 0 a 5, compresi i due estremi.

```tale
pubblica funzione residuo(totale: Intero da 0 a 100, usati: Intero da 0 a totale)
    restituisce Intero da 0 a totale
{ totale - usati }
```

Con cinque elementi in totale e due già usati, il corpo calcola `5 - 2`.
La firma consente di concludere che il valore è compreso fra 0 e 5. Per
capire come esigere anche il valore esatto, confronta le
[due versioni del conteggio](verifica.md#seguire-una-prova-con-estremi-dipendenti).

Esegui ora la funzione. Le tre righe provano, nell’ordine, il caso
di un insieme vuoto, quello in cui restano alcuni elementi e quello in cui
sono stati usati tutti.

```sh
./talec residuo.tale --verifica
printf '0 0\n5 2\n5 5\n' | ./talec residuo.tale
```

| Ingresso | Esito del programma | Regola decisiva |
| --- | --- | --- |
| `0 0` | 0 | Con zero elementi in totale, l’unico valore ammesso per `usati` è 0. |
| `5 2` | 3 | Il valore viene dal corpo della funzione. |
| `5 5` | 0 | Il limite superiore del secondo parametro è incluso. |
| `5 6` | Rifiuto all’ingresso | Il secondo parametro supera il primo. |

Prova ora `printf '5 6\n' | ./talec residuo.tale`. Il programma ha superato
la verifica, ma i dati violano la firma. Il comando respinge la coppia
prima di eseguire la sottrazione.

Che cosa succede invece quando i dati sono ammessi e il calcolo è sbagliato?
Salva in `invertito.tale` la variante seguente ed esegui
`./talec invertito.tale --verifica`. Su `5 2` la sottrazione dà −3, un valore
esterno all’intervallo dichiarato. Il verificatore può mostrare come
controesempio qualunque coppia ammessa con `usati < totale`.

```tale rifiuta: Garanzia violata
pubblica funzione residuo(totale: Intero da 0 a 100, usati: Intero da 0 a totale)
    restituisce Intero da 0 a totale
{ usati - totale }
```

Se scrivi il nome di un parametro che deve ancora essere dichiarato, il
lettore si ferma sulla firma. In questo caso il compilatore deve indicare
che l’estremo può usare solo un parametro precedente.

```tale rifiuta: parametro precedente
pubblica funzione anticipa(primo: Intero da 0 a secondo, secondo: Intero)
    restituisce Intero da 0 a primo
{ primo }
```

## Ordine di valutazione e sicurezza

Le [precedenze](grammatica.md#espressioni-e-precedenze) determinano il
raggruppamento. La condizione di `se` seleziona un solo ramo. In `A e B`
si valuta B soltanto se A è vera, in `A o B` soltanto se A è falsa,
in `A implica B` soltanto se A è vera. Un ramo escluso può contenere
un’operazione che supererebbe i limiti se venisse eseguita.

```tale
pubblica funzione avanza_se_possibile(x: Intero) restituisce Intero
    garantisce { risultato >= x }
    garantisce { risultato <= x + 1 }
{
    se x == 9223372036854775807 { x }
    altrimenti { x + 1 }
}
```

Quando `x` vale 9 223 372 036 854 775 807, la condizione è vera e il
corpo restituisce `x`. La seconda garanzia confronta il risultato con
la somma matematica 9 223 372 036 854 775 808.

Ora scrivi `sia prossimo = x + 1` prima della scelta e usa `prossimo`
nel solo ramo `altrimenti`. La somma viene calcolata solo quando serve.
Che cosa accade se sostituisci il ramo `{ x }` con `{ prossimo - 1 }`?
La somma supera il limite prima della sottrazione,
anche se sulla carta le due operazioni si annullano.

```tale rifiuta: Superamento dei 64 bit nel calcolo del risultato
pubblica funzione avanza_se_possibile(x: Intero) restituisce Intero
    garantisce { risultato >= x }
    garantisce { risultato <= x + 1 }
{
    sia prossimo = x + 1
    se x == 9223372036854775807 { prossimo - 1 }
    altrimenti { prossimo }
}
```

## Regole di tipizzazione

La scrittura `Γ ⊢ e : T` significa che l’espressione `e` ha tipo `T` con i nomi
e i vincoli raccolti in Γ. La scrittura `Γ ⊨ P` significa che P vale per
tutte le assegnazioni che rispettano Γ. Queste notazioni descrivono il
controllo del sorgente.

| Forma | Condizione per accettarla | Informazione ottenuta |
| --- | --- | --- |
| `se C { A } altrimenti { B }` | C ha tipo `Logico`. I rami hanno lo stesso tipo T. | Si prova la sicurezza di A in Γ con C e di B in Γ con `non C`. La scelta ha tipo T. |
| `sia x = e` | L’espressione `e` ha tipo T e il nome x è libero per una nuova dichiarazione. | x ha tipo T nel resto del blocco. Si valutano le operazioni di `e` sul percorso di ciascun uso. |
| `Intero da minimo a massimo` o `Intero64 da minimo a massimo` | Gli estremi sono ammessi dalla [firma](grammatica.md#intervalli-dipendenti). | Il valore `x` deve appartenere alla base dichiarata e soddisfare `minimo ≤ x ≤ massimo`. |
| Chiamata privata | Gli argomenti hanno i tipi attesi. Il percorso corrente implica il requisito con gli argomenti sostituiti ai parametri. | Le garanzie della funzione valgono sul percorso della chiamata. |
| Lettura da una vista | Il prestito è ancora valido, l’indice è interno alla vista e il byte è inizializzato. | L’esito è un intero fra 0 e 255. |

Per dimostrare che ogni valore in `[a,b]` rientra in `[c,d]`, controlla
`Γ ⊨ ∀x. a ≤ x ≤ b ⇒ c ≤ x ≤ d`. Se Γ assicura che `a ≤ b`, basta provare
`c ≤ a` e `b ≤ d`. Questa inclusione descrive gli obblighi fra firme scalari anche quando gli estremi dipendono dagli altri ingressi.
Per esempio, nelle [chiamate di indice](funzioni.md#passare-una-posizione-a-una-funzione-privata) la posizione massima
è la lunghezza, già delimitata a 1024. La funzione privata accetta quindi ogni
posizione che il chiamante può passarle.

Per una scrittura serve anche il permesso esclusivo sul byte. L’inclusione
aritmetica fra gli intervalli da sola lascia aperta la questione della
[durata delle viste](viste.md). La prova della sicurezza della memoria
deve giustificare ogni accesso anche se il valore scritto viene poi scartato.

## Dalla regola al programma

La notazione matematica `s(q,u,v)` corrisponde a `se q { u } altrimenti { v }`.
Per passare dal sorgente alla dimostrazione, identifica la condizione
e scrivi le ipotesi disponibili in ciascun ramo. Nella funzione
[`scelta`](#controllare-anche-il-ramo-escluso) per entrare nel secondo ramo
dovrebbe valere la negazione di `vero`, che è sempre falsa.

Il [laboratorio](laboratorio.md) mostra come ricavare il valore del ramo
scelto dagli assiomi. La [semantica operazionale](semantica.md) permette
di seguirne i passi. Per giustificare una traduzione che anticipa il calcolo
di entrambi i rami devi inoltre dimostrare che l’operazione anticipata
non introduce errori osservabili. Questo obbligo riguarda la
[correttezza della traduzione](correttezza.md).

## Come ripetere i controlli

Per verificare le regole di questa edizione segui le
[istruzioni per comporre il manuale](sviluppo.md#comporre-il-manuale).
Il controllo distingue i programmi completi dai frammenti. Per provare
un’espressione isolata, inseriscila in una funzione che ne dichiari gli
ingressi e il risultato. Se il programma deve essere respinto, controlla
anche che il compilatore segnali la causa prevista.

## Confini della specifica

La profondità massima che il lettore accetta dipende dalla versione del
compilatore. Lo spazio disponibile sulla pila dipende anche dalla piattaforma.
Per verificare, interpretare o compilare il sorgente usa le
[opzioni di `talec`](comando.md). La forma delle richieste binarie è descritta nei capitoli su
[ingressi e lotti](esecuzione.md) e [scansioni](scansione.md).

Per segnalare una divergenza indica la sezione, il sorgente minimo e il
risultato effettivo. Accompagna il caso accettato con la singola variazione
che deve cambiare esito. Le [note dell’edizione](edizione.md) descrivono
come registrare una correzione e come citare una regola.
