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

L’[algebra di TALE](algebra.md) fissa il significato dei tipi numerici.
In ogni firma `Intero` denota $\mathbb Z$ e `Intero64` denota
$I_{64}=\mathbb Z\cap[-2^{63},2^{63}-1]$. Per esempio il successivo
del massimo di `Intero64` appartiene a `Intero`. La larghezza di un registro
vincola le realizzazioni di un calcolo. Il dominio dei valori si ricava
dalla firma e dai requisiti.

Le [chiamate pure](chiamate-pure.md) precisano quando si può usare una
garanzia per induzione. Le [chiamate con stato](chiamate-viste.md)
stabiliscono quali celle e permessi ritrova il chiamante. La
[correttezza della catena](correttezza.md) collega questi risultati agli
obblighi di prova e al comportamento osservabile di una traduzione.

Per distinguere la base di un parametro dalla base dell’operazione, vedi
le [tre firme del successivo](algebra.md#tre-firme-per-il-successivo).
La regola sugli intermedi si applica alla base di ciascun nodo raggiunto.
Per la 0.1.0 adottiamo le [regole di contesto](algebra.md#operazioni-e-contesto)
per letterali, operandi di basi diverse e restrizioni di risultato.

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
2. **Nomi e tipi.** Ogni uso deve individuare una dichiarazione visibile. Ogni espressione deve avere il tipo richiesto dal contesto. Entrambi i rami di una scelta devono essere ben tipati, anche quando la condizione è costante.
3. **Dominio.** Almeno una combinazione dei parametri deve soddisfare tutti i vincoli. Si controllano gli intervalli della firma e poi i requisiti espliciti. Ogni requisito deve poter essere calcolato in sicurezza sul percorso che lo raggiunge.
4. **Calcolo.** Per ogni ingresso ammesso, ogni operazione eseguita deve essere definita. Ogni chiamata deve rispettare il dominio della funzione chiamata. Una chiamata ricorsiva deve anche giustificare la discesa. I prestiti devono consentire gli accessi compiuti su quel percorso.
5. **Risultato.** Il valore calcolato dal corpo deve appartenere al tipo di ritorno. I passi di prova devono seguire dalle ipotesi disponibili e dai passi già dimostrati. Tutte le garanzie, compresi i vincoli sugli estremi dell’intervallo di ritorno, devono valere per ogni ingresso ammesso.

### Controllare anche il ramo escluso

Prova una scelta con una guardia costante. Entrambi i rami producono un
intero. Il secondo contiene una somma fuori limite. Il compilatore accetta
il programma perché per ogni ingresso ammesso il primo ramo restituisce 1
e il calcolo della somma resta escluso.

```tale
pubblica funzione scelta(x: Intero) restituisce Intero da 1 a 1
{ se vero { 1 } altrimenti { 9223372036854775807 + 1 } }
```

Sostituisci la somma con `falso`. Il compilatore deve assegnare un tipo
alla scelta prima di stabilire quale ramo verrà eseguito. La costante
logica impedisce di ottenere un tipo comune ai due rami.

```tale rifiuta: i due rami di «se» devono avere lo stesso tipo
pubblica funzione scelta(x: Intero) restituisce Intero da 1 a 1
{ se vero { 1 } altrimenti { falso } }
```

Ripristina la somma e cambia solo la guardia in `falso`. Ora la scelta
ha tipo `Intero64`. Il calcolo raggiunge però la somma che supera il massimo.
Per distinguere questa diagnosi da una garanzia falsa consulta il [laboratorio](laboratorio.md#riconoscere-tre-rifiuti-distinti).

```tale rifiuta: Superamento dei 64 bit nel calcolo del risultato
pubblica funzione scelta(x: Intero) restituisce Intero da 1 a 1
{ se falso { 1 } altrimenti { 9223372036854775807 + 1 } }
```

### Riconoscere l’esito della verifica

Se la dimostrazione resta inconclusa, la compilazione si ferma.
Un [controesempio](verifica.md#leggere-la-risposta) indica invece quali dati
smentiscono un obbligo. Un errore dello strumento lascia aperta la domanda.

## Significato di una chiamata

Considera una funzione scalare. Indichiamo con **x** tutti gli argomenti
di una chiamata, nell’ordine della firma. Se i parametri sono due, una coppia
come `(5, 2)` costituisce un solo ingresso. Il **dominio D** comprende gli
ingressi che rispettano sia i vincoli sui tipi sia i requisiti espliciti.

Fissato un ingresso ammesso, raccogliamo in **R(x)** i valori del tipo di
ritorno che soddisfano tutte le garanzie per quell’ingresso. La lettera **f**
indica la funzione calcolata dal corpo. Il verificatore deve stabilire che

```text
per ogni x in D, f(x) appartiene a R(x)
```

Due controlli chiariscono la portata di questa regola. Se D è vuoto, non
esiste alcun dato su cui una promessa possa essere smentita. Per questo TALE
richiede che almeno un ingresso soddisfi i requisiti. Se invece D contiene
un ingresso per il quale R(x) è vuoto, nessun risultato può soddisfare il
contratto su quell’ingresso. Accadrebbe, per esempio, se al valore zero
chiedessimo contemporaneamente un risultato positivo e uno negativo.

Prima di invocare la funzione, chi la chiama deve dimostrare che i suoi
argomenti appartengono a D.
Dopo la chiamata può usare le proprietà dichiarate di R(x). Per esempio,
se una funzione promette soltanto un valore fra zero e dieci, il chiamante
può dimostrare che il doppio vale al massimo venti. Per dedurre che il
doppio vale esattamente dieci serve un’altra informazione.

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

In un [gruppo ricorsivo](ricorsione.md) puoi usare la garanzia della chiamata
successiva come **ipotesi induttiva**. Immagina di aver già dimostrato la
garanzia per tutti i problemi di dimensione inferiore a quella del problema
corrente. Per applicarla dimostra che la misura della chiamata successiva è strettamente
inferiore a quella della chiamata corrente. Per i [dati strutturali](alberi.md)
la discesa può risultare dalla forma del dato.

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

Con 5 elementi in totale e 2 già usati la sottrazione dà 3. La firma ammette
come risultato qualunque intero fra 0 e 5. Perciò anche una funzione che
restituisse sempre zero rispetterebbe questo contratto. Per richiedere
esattamente il numero di elementi ancora disponibili, aggiungi alla firma
la clausola `garantisce { risultato + usati == totale }`.

Esegui ora la versione originale. Le tre righe provano, nell’ordine, il caso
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

La quarta riga mostra che cosa accade se provi separatamente `5 6`. La
funzione ha superato la verifica, ma i dati violano la firma. Per vedere
invece un programma che sbaglia su dati ammessi, inverti i due operandi
della sottrazione.
Riparti dalla versione senza garanzie esplicite. Salva la funzione seguente
in `invertito.tale` e lancia `./talec invertito.tale --verifica`.
La coppia `5 2` è ammessa, ma la sottrazione invertita dà −3, che è fuori
dall’intervallo di ritorno. Il compilatore segnala quindi una violazione della garanzia sul risultato.
Il compilatore può scegliere
qualsiasi coppia ammessa con `usati < totale` come controesempio.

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

Al massimo di `Intero64` la condizione è vera. Il corpo restituisce il massimo.
La seconda garanzia usa la somma matematica 9 223 372 036 854 775 808.
Con `sia prossimo = x + 1` il calcolo avviene nel ramo che usa il nome.
Per `x` al massimo puoi ancora restituire `x`. Cambia quel ramo in
`{ prossimo - 1 }`. La somma supera il limite prima della sottrazione,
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

La scrittura `Γ ⊢ e : T` significa che l’espressione e ha tipo T con i nomi
e i vincoli raccolti in Γ. La scrittura `Γ ⊨ P` significa che P vale per
tutte le assegnazioni che rispettano Γ. Queste notazioni descrivono il
controllo del sorgente.

| Forma | Condizione per accettarla | Informazione ottenuta |
| --- | --- | --- |
| `se C { A } altrimenti { B }` | C ha tipo `Logico`. I rami hanno lo stesso tipo T. | Si prova la sicurezza di A in Γ con C e di B in Γ con `non C`. La scelta ha tipo T. |
| `sia x = e` | L’espressione `e` ha tipo T e il nome x è libero per una nuova dichiarazione. | x ha tipo T nel resto del blocco. Si valutano le operazioni di `e` sul percorso di ciascun uso. |
| `Intero da minimo a massimo` o `Intero64 da minimo a massimo` | Gli estremi sono ammessi dalla [firma](grammatica.md#intervalli-dipendenti). | Occorre appartenere alla base dichiarata e soddisfare `minimo ≤ x ≤ massimo`. |
| Chiamata privata | Gli argomenti hanno i tipi attesi. Il percorso corrente implica il requisito con gli argomenti sostituiti ai parametri. | Le garanzie della funzione valgono sul percorso della chiamata. |
| Lettura da una vista | Il prestito è vivo, l’indice è interno alla vista e il byte è inizializzato. | L’esito è un intero fra 0 e 255. |

Per dimostrare che ogni valore in `[a,b]` rientra in `[c,d]`, controlla
`Γ ⊨ ∀x. a ≤ x ≤ b ⇒ c ≤ x ≤ d`. Per estremi ordinati basta provare
`c ≤ a` e `b ≤ d`. Questa inclusione descrive gli obblighi fra firme scalari anche quando gli estremi dipendono dagli altri ingressi.
Per esempio, nelle [chiamate di indice](funzioni.md#passare-una-posizione-a-una-funzione-privata) la posizione massima
è la lunghezza, già delimitata a 1024. La funzione privata accetta quindi ogni
posizione che il chiamante può passarle.

Per una scrittura serve anche il permesso esclusivo sul byte. L’inclusione
aritmetica fra gli intervalli da sola lascia aperta la questione della
[durata delle viste](viste.md). La prova della sicurezza della memoria
deve giustificare ogni accesso anche se il valore scritto viene poi scartato.

## Dalla regola al programma

Il [sistema assiomatico](teoria.md)
descrive il valore di una scelta. La [semantica operazionale](semantica.md)
descrive i passi che portano a quel valore. Le due descrizioni riguardano
un nucleo di costanti, variabili, somme e scelte. Per tradurre la notazione
matematica `s(q,u,v)` in TALE scrivi `se q { u } altrimenti { v }`.

```tale
pubblica funzione passo(x: Intero da 0 a 6) restituisce Intero da 1 a 7
{
    se x <= 6 { x + 1 } altrimenti { 9223372036854775807 + 1 }
}
```

Per `x = 6` la condizione vale `vero`. Il passo successivo seleziona
`x + 1` e la somma dà 7. Il contratto rende irraggiungibile il secondo
ramo per ogni ingresso ammesso. Sostituisci `<=` con `<` e l’ingresso 6
rende osservabile il superamento dei 64 bit.

```tale rifiuta: Superamento dei 64 bit nel calcolo del risultato
pubblica funzione passo(x: Intero da 0 a 6) restituisce Intero da 1 a 7
{
    se x < 6 { x + 1 } altrimenti { 9223372036854775807 + 1 }
}
```

Nell’esempio basta cambiare un solo carattere per rendere raggiungibile
un’operazione che prima veniva sempre scartata. Una traduzione che calcolasse
entrambe le somme prima di scegliere il risultato introdurrebbe lo stesso
rischio anche nel programma originale, se la somma fuori limite causasse
un errore osservabile. Per questo la dimostrazione di preservazione segue
sia il valore sia gli eventuali errori delle macchine astratte.
Per il programma tradotto su Apple Silicon il compilatore esegue i
[controlli sul codice generato](verifica.md#distinguere-il-piano-di-macchina).

## Come ripetere i controlli

Dalla radice del progetto, dopo aver preparato le dipendenze del manuale,
esegui il controllo degli esempi e quello dei collegamenti.

```sh
build/venv-manuale/bin/python -B manuale/verifica.py
build/venv-manuale/bin/python -B manuale/genera.py
```

Per preparare l’ambiente consulta le [istruzioni di composizione](sviluppo.md#comporre-il-manuale).
Il primo comando passa i moduli completi dell’edizione corrente a `talec`,
controlla la causa del rifiuto per le varianti errate e cerca riferimenti
a produzioni mancanti nella grammatica. Controlla anche che le parole e i
simboli della grammatica corrente si trovino nell’[indice](indice.md).
Per verificare un frammento di un corpo serve la funzione in cui compare.

Il secondo comando controlla le pagine e i collegamenti interni, comprese
le destinazioni che puntano a una sezione.

## Confini della specifica

Per `Intero64` la regola sui limiti vale per il valore di ciascuna operazione
eseguita. La profondità massima ammessa dal lettore e la dimensione della
pila disponibile dipendono dal compilatore e dalla piattaforma.
Il [comando](comando.md) distingue verifica, interpretazione e traduzione
nativa. La forma delle richieste binarie è descritta nei capitoli su
[ingressi e lotti](esecuzione.md) e [scansioni](scansione.md).

Per segnalare una divergenza indica la sezione, il sorgente minimo e il
risultato effettivo. Accompagna il caso accettato con la singola variazione
che deve cambiare esito. Le [note dell’edizione](edizione.md) descrivono
come registrare una correzione e come citare una regola.
