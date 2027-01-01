<!-- SPDX-License-Identifier: Apache-2.0 -->

# Specifica del linguaggio

Hai cinque pezzi in magazzino e ne consegni due. Il calcolo `5 - 2` dà 3.
Una funzione che promette soltanto di restituire un valore fra 0 e 5
potrebbe però restituire anche zero. Che cosa deve promettere perché
chi la chiama possa contare proprio su quei tre pezzi?

## Come leggere una regola

Leggi la [firma di `residuo`](#ingressi-esito-e-controesempio) in tre passaggi.
La grammatica stabilisce come scrivere i parametri. Il secondo può variare
fra zero e il valore del primo. La garanzia lega a entrambi il numero di
pezzi rimasti. Per seguire il conto fino all’eseguibile passa poi
[dal contratto al codice](revisione.md).

| Stato | Come interpretare la regola | Esempio |
| --- | --- | --- |
| Specifica 0.1.0 | Prescrive il significato della forma di riferimento. | La produzione `tipo_intero` distingue due basi. |
| Implementazione documentata | Descrive il profilo attribuito a `talec` dal manuale. | Nel corpo scalare ogni risultato intermedio calcolato deve rientrare nei 64 bit. |
| Comportamento osservato | Riguarda una revisione, un ambiente e dati riproducibili. | Con [questi comandi](revisione.md#dal-sorgente-al-processo) il lotto contenente `5 6` viene respinto. |
| Modello o risultato matematico | Vale sotto le ipotesi e nel frammento dichiarati. | Il [teorema di trasferimento](algebra.md#teorema-di-trasferimento) riguarda espressioni pure. |
| Proposta di revisione | Descrive una regola da implementare e collaudare. | La [grammatica di R1](grammatica.md#grammatica-differenziale-di-r1) introduce conversioni esplicite. |

Nei capitoli pratici puoi seguire le regole del compilatore documentato.
Quando applichi un teorema, verifica che il programma soddisfi le ipotesi
del modello. La [tabella di riscontro](revisione.md#riscontro-con-la-0-1-0) espone le due
letture. La sigla **R1** identifica la revisione proposta in questi capitoli.
L’edizione di riferimento resta la 0.1.0.

## Fondamenti e dipendenze

**Proposta R1.** Usiamo la logica classica del primo ordine con
uguaglianza e la teoria degli insiemi ZF per descrivere il significato
dei programmi. I giudizi della teoria dei tipi disciplinano la formazione
e l’uso delle espressioni di TALE. La [teoria](teoria.md) distingue
definizioni, assiomi, ipotesi e teoremi dimostrati. Qui e nei capitoli
seguenti, una congettura richiede ancora una dimostrazione.

1. L’[algebra](algebra.md) associa a ogni operazione un insieme di
   argomenti e precisa per quali di essi l’operazione è definita.
2. La [grammatica](grammatica.md) determina la struttura della frase.
   I [tipi](tipi.md) vincolano i valori di ogni nodo. Un raffinamento
   conserva la base e seleziona i valori che soddisfano un predicato.
3. La [semantica operazionale](semantica.md) descrive i passi del
   calcolo e i loro effetti. Il contratto collega lo stato iniziale
   agli esiti che il chiamante può osservare.
4. La [deduzione](correttezza.md) giustifica gli obblighi. Il
   [nucleo](prove.md) ricontrolla le derivazioni che sa leggere.
   Il [riscontro della traduzione](catena.md) riguarda il programma emesso.

### Quale regola deve applicare il compilatore?

Per confrontare due implementazioni scegli lo stesso profilo, lo stesso
programma e lo stesso canale. Per la revisione proposta, **R1**,
segui quest’ordine.

1. Scegli il [profilo di origine](edizione.md#come-migrare-i-sorgenti)
   prima di assegnare un significato ai nomi di tipo. Mantienilo fino
   al termine dell’unità. Per importare una firma tradotta usa la stessa
   identità di tipo, la stessa base e lo stesso formato di scambio sui due lati.
2. Applica la [grammatica differenziale](grammatica.md#grammatica-differenziale-di-r1)
   con il suo lessico e le sue condizioni di contesto. Le produzioni nuove
   sostituiscono le omonime. Un elenco di forme ammesse indica che cosa
   puoi leggere. Per sapere quali alberi possono arrivare al generatore
   devi poi applicare le regole statiche e di prova.
3. Per il significato usa le definizioni della 0.1.0 con le modifiche
   esplicite di R1. Una regola locale vale nel costrutto che la introduce.
   Così l’eccezione sulle garanzie di una funzione con viste riguarda
   soltanto quella produzione. Una misura di tempo, un limite di risorse
   e l’esito di una prova con `talec` vanno registrati con la versione
   dello strumento che li ha prodotti.
4. Per il [canale della 0.1.0](esecuzione.md) e per il [decimale di R1](edizione.md#come-si-legge-un-intero-di-precisione-arbitraria)
   usa la firma risolta per interpretare i campi. Una destinazione che accetta soltanto parole di macchina deve
   giustificare la rappresentazione delle espressioni raggiungibili. Un
   valore ammesso nel linguaggio può richiedere un altro canale.

Se le premesse di due regole incompatibili restano vere nello stesso
profilo, indica il costrutto, le due regole e il caso che le distingue.
La specifica resta aperta su quel punto. Una scelta arbitraria del lettore
renderebbe il programma dipendente dal compilatore usato.

Chi implementa una parte del linguaggio deve dichiarare il frammento
coperto e la destinazione. Deve riconoscere una forma prevista ma ancora
priva di traduzione e indicare quale passaggio manca. Per ciascuna delle forme accettate, l’esecuzione deve rispettare gli [esiti e gli effetti](semantica.md)
del modello entro le ipotesi dichiarate. Le prove su carta valgono per
i frammenti indicati nei singoli enunciati.

### Che cosa decide una dichiarazione in R1?

Usa `tipologia` per ogni identità nominale nuova. Espandi `tipo` come
abbreviazione trasparente. Le [regole della dichiarazione](tipologia.md)
fissano la formazione delle istanze, l’uguaglianza, le regole dei
costruttori e il contratto esterno. Le [leggi delle operazioni](algebra.md#l-algebra-di-una-tipologia)
determinano le prove da conservare. Le [schede della libreria](libreria.md)
specificano le istanze di riferimento. I nomi di quelle schede acquisiscono
significato nel modulo quando vi trovi la dichiarazione corrispondente.

Prendi `Byte` e una funzione che riceve `b: Byte`. Al confine di ingresso
decodifica la rappresentazione e controlla che il campo sia fra 0 e 255.
Nel corpo puoi ora usare entrambe le disuguaglianze. Per restituire un
`Byte` a partire da `b.valore + 1` devi ricostruire il dato. A 255 la
somma in `Intero` riesce e la costruzione fallisce. Se il corpo deve
riuscire sempre, `richiede { b.valore < 255 }` elimina esattamente il caso
che impedisce di provare il limite superiore.

Mantieni nell’albero tipato l’identità della dichiarazione e l’istanza
risolta anche quando scegli la stessa codifica per due tipi. Genera gli
obblighi di costruzione prima di rendere disponibili le proprietà generali
del dato. Per il formato esterno verifica separatamente che il canale
ammetta quel tipo di firma. La [memoria per elementi](memoria.md) richiede
inoltre una scelta esplicita dell’estensione `spazio[T]`.

### In che ordine si applicano i giudizi

Per controllare un’espressione procedi dall’albero risolto agli obblighi.
Per ciascun nodo registra la posizione nel sorgente, i nomi visibili, il
tipo, le condizioni di percorso e le risorse che entrano e che escono.
Conserva anche la base di calcolo e il punto di ogni conversione.
Quando segnali un errore puoi così indicare al lettore la premessa che manca.

| Domanda | Regola da applicare | Caso che distingue le letture |
| --- | --- | --- |
| Che cosa lega il nome? | [Risolvi il riferimento](grammatica.md#grammatica-differenziale-di-r1) prima di controllare l’espressione. | Il secondo parametro dipende dal primo anche quando il corpo ignora entrambi. |
| Che cosa si può calcolare? | [Ricava il tipo](fondamenti.md#dati-e-giudizi-della-revisione) e genera gli obblighi della base sul percorso corrente. | La sottrazione di due quantità ammesse può ancora uscire dall’intervallo richiesto da chi riceve il risultato. |
| Che cosa succede ora? | Applica la [regola di esecuzione](semantica.md) con lo stato e i [permessi](permessi.md) disponibili. | Un indice entro i limiti può indicare una cella ancora priva di valore. |
| Che cosa può usare il chiamante? | Applica la [regola di chiamata](#regole-di-chiamata) dopo aver provato il dominio e, dove serve, la discesa. | Il corpo privato può restituire sempre 3 per un dato anche se la firma permette 0. |
| Quale comportamento consegnare? | Confronta le osservazioni secondo il [criterio di conformità](correttezza.md#quando-il-controllore-può-autorizzare-la-consegna). | Una riga valida seguita da un dato fuori dominio rivela se il canale anticipa la prima risposta. |

## Valori e rappresentazioni nella 0.1.0

Nelle formule scriviamo $I_{64}=[-2^{63},2^{63}-1]\cap\mathbb Z$. Per leggere un
sorgente scegli prima il profilo e interpreta tutte le dichiarazioni
del modulo secondo quella scelta. Le [note di migrazione](edizione.md#come-migrare-i-sorgenti)
spiegano come conservare gli obblighi quando cambia la grafia.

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

## Come si sceglie la base in R1

**Proposta R1.** Per ogni operazione stabilisci quale base usare.
Considera un parametro `x: Intero64` e un risultato di tipo `Intero`. La base attesa per il risultato può guidare la lettura
delle cifre. Conserva il tipo del parametro anche quando la somma compare in una
funzione che può restituire un intero arbitrario.

### Come annotare l’albero

Nel frammento scalare il controllore procede in due direzioni. Quando
**sintetizzi** il tipo di un nodo ne osservi la forma e le dichiarazioni
visibili. Quando lo **controlli** hai anche una destinazione. Il contesto
atteso può mancare. Indichiamo con $Z$ la base `Intero` e con $W$ la base
`Intero64`. L’ordine $W\preceq Z$ riguarda soltanto la scelta della
base comune. Un nome conserva la base dichiarata anche a parità di supporto, come negli [intervalli uguali](algebra.md#intervalli-uguali-e-operazioni-diverse).

1. Risolvi i nomi e contrassegna i sottoalberi **numerici senza nomi**.
   Sono composti esclusivamente di numerali, parentesi di raggruppamento,
   opposto, somma, differenza e prodotto. Una costante dichiarata ha già
   una base e conta come nome. Una chiamata e una conversione hanno un
   tipo di ritorno, anche quando il loro argomento è una costante.
2. Ai confini espandi gli alias fino alla prima base o identità nominale.
   Fermati su `Byte`. La proiezione `b.valore` espone la base del campo. Di un intervallo o di un raffinamento
   trasmetti soltanto la base. Il corpo riceve quella del risultato
   dichiarato. Per una chiamata generica sostituisci simultaneamente gli
   argomenti di tipo nella firma, poi assegna a ciascun argomento di valore
   la base del parametro corrispondente. Mantieni le annotazioni del corpo
   ottenute sotto i [vincoli astratti](tipi.md#generici-di-r1). In una
   costruzione usa la base del campo o dell’alternativa attiva.
   `estendi` richiede $W$ e restituisce $Z$, `restringi` fa il passaggio
   inverso. All’interno di una conversione esplicita controlla la base
   ottenuta prima di aggiungere qualsiasi conversione al risultato del figlio.
3. Per un letterale considera il segno meno più vicino e le eventuali
   parentesi intorno alle sole cifre. Per esempio, `-(7)` e `-7` indicano
   lo stesso valore. In `-(-7)` il primo meno è un’operazione. Scegli $W$
   soltanto se il contesto chiede $W$ e il valore con segno è rappresentabile.
   Altrimenti scegli $Z$. Per un legame locale senza annotazione ricava il
   tipo della definizione una volta sola, senza contesto di uscita.
4. Per un nodo aritmetico binario con un solo sottoalbero numerico
   senza nomi, ricava prima la base dell’altro figlio senza usare il tipo di ritorno del padre.
   Passala al figlio ancora da elaborare. Con due figli senza nomi
   propaga a entrambi il contesto ricevuto. Con due figli già vincolati
   ricava ciascuna base separatamente. Per confronti numerici applica la
   stessa regola agli operandi, senza attesa numerica esterna. Per il meno
   unario che indica un’operazione, se il figlio è un calcolo senza
   nomi, trasmettigli il contesto. Altrimenti ricava il tipo del figlio senza
   contesto. L’opposto conserva la base così ottenuta.
5. Inserisci l’inclusione nei figli con base $W$ se uno dei due ha base
   $Z$. Ora annota l’operatore con la base comune. Un confronto restituisce
   `Logico`. Una scelta richiede una guardia logica e passa la base attesa
   ai rami. Fra rami interi di basi diverse scegli $Z$ e includi il ramo
   limitato. Per più rami applica la stessa regola a tutti insieme.
   Per rami di altra natura esigi l’[uguaglianza per calcolo](fondamenti.md).
6. Nel passaggio alla destinazione applica l’inclusione se la destinazione è
   più ampia. Per restringerlo prova prima l’appartenenza a $I_{64}$,
   poi il predicato della destinazione. Per una scelta colloca la
   conversione del valore sul solo ramo che lo produce. Conserva separati
   gli obblighi sorti durante il calcolo dei figli.

Per le conversioni esplicite c’è un controllo in più. Con `x: Intero64`,
`restringi(x)` dà errore di tipo anche se ogni valore di `x` è rappresentabile.
In `restringi(estendi(x))` entrambe le basi sorgenti sono quelle richieste.
Il risultato è `x` per la legge di [inclusione e restrizione](algebra.md#sottoinsiemi-e-inclusioni).
Un errore di base precede la ricerca di una prova numerica.

Qui scegli soltanto la rappresentazione delle operazioni. L’[ordine di
valutazione](#ordine-di-valutazione-e-sicurezza) resta quello dell’albero
sorgente. Anche se assegni un tipo prima al figlio destro, calcola l’operando
sinistro per primo. La sicurezza di un nodo si dimostra sul percorso che
lo raggiunge. Un errore di tipo resta tale in ogni ramo.

Nelle garanzie, nei passi di prova e nelle misure distingui il tipo
assegnato a un’operazione dal suo significato nella formula. Stabilisci
le basi con le regole precedenti. Controlla che l’argomento di ogni
conversione esplicita abbia la base richiesta. Poi includi i valori in
$\mathbb Z$ e interpreta le operazioni aritmetiche in questa base.
`estendi(x + 1)` nella garanzia, con `x: Intero64`, ha dunque un argomento
di tipo `Intero64`. Quando $x=2^{63}-1$ la somma nella formula vale $2^{63}$.
L’inclusione logica conserva quel valore matematico. Il solo `restringi`
introduce qui un obbligo esplicito di rappresentabilità. Ripeti il confronto
[nel corpo eseguibile](algebra.md#conversioni-esplicite-in-r1) e individua
il primo nodo che richiede la prova di sicurezza.

Forma gli [estremi](grammatica.md#intervalli-dipendenti) nell’ambiente
disponibile. Confrontali in $\mathbb Z$ con il valore da ammettere prima di
intersecare l’intervallo con la base. Per esempio, con un estremo precedente
$n=2^{63}$ di base pura, `Intero64 da 0 a n` comprende gli interi da 0 a
$2^{63}-1$. Per i requisiti d’ingresso valgono invece le operazioni eseguibili
previste per ciascuna base. Il predicato di un
[raffinamento](tipi.md#raffinamenti-componibili-di-r1) segue il proprio
frammento logico.

**Perché la scelta è unica.** Fissa l’ambiente dei nomi e la destinazione.
Il primo passo classifica ogni nodo a partire dai figli. Il quarto
usa la base di un operando per leggere l’altro soltanto se può calcolare
la prima in assenza della seconda. Nessuna richiesta torna al padre. Per induzione sull’altezza ogni visita determina un unico
nodo oppure segnala una premessa mancante. Il massimo tra $W$ e $Z$ è
unico e l’ultimo passo ha una sola direzione per ogni coppia di basi.
Questa dimostrazione riguarda gli alberi aritmetici già risolti. La
[lettura della frase](grammatica.md#grammatica-differenziale-di-r1) ha
obblighi propri.

### Quale limite controllare alla chiamata

Leggi la firma proposta `identita[T](x: T) restituisce T` con garanzia
`risultato == x` e corpo `{ x }`. Scrivi queste chiamate nel corpo di una funzione
scalare. Fra le ultime due cambia soltanto l’argomento di tipo.

| Chiamata R1 | Perché passa o si ferma |
| --- | --- |
| `identita[Intero64 da 0 a 1](1 + 1 - 1)` | La somma 2 appartiene alla base. Alla chiamata consegni 1, che rispetta anche l’intervallo. |
| `identita[Intero64](9223372036854775807 + 1 - 1)` | La prima somma viola il limite anche se il valore consegnato rientrerebbe nella parola. |
| `identita[Intero](9223372036854775807 + 1 - 1)` | La somma e la sottrazione sono definite in $\mathbb Z$. La chiamata restituisce $2^{63}-1$. |

### Una parentesi che il generatore deve rispettare

Sia $M=2^{63}-1$. Usa $x=M$ con base $W$ e $z=-1$ con base $Z$.
Il tipo di ritorno atteso è $Z$. In questa tabella tutte le espressioni
sono corpi eseguibili della proposta R1.

| Calcolo | Prima operazione | Esito su questi dati |
| --- | --- | --- |
| `(x + 1) + z` | Somma a 64 bit | Il controllo si ferma perché $M+1\notin I_{64}$. |
| `x + (1 + z)` | Somma matematica | Il secondo operando vale 0 e l’esito è $M$. |
| `x + 9223372036854775808` | Somma matematica | Il letterale supera $M$ e l’esito è $2^{64}-1$. |
| `x + (9223372036854775807 + 1)` | Somma interna a 64 bit | Entrambi i letterali interni entrano nella parola. La loro somma ne esce. |

Nell’ultima riga la somma interna riceve la base da `x`.
Ripeti la prova dando un nome a quella somma in un legame locale puro,
poi addiziona il nome a `x`. Ora la definizione si legge senza contesto e
ha base $Z$. Per espandere il legame conserva il suo albero tipato.
Se copi il testo e ricalcoli le basi, puoi trasformare una funzione sicura
in una che il controllore deve respingere.

## Mappa delle regole

| Oggetto | Dove si trova la regola |
| --- | --- |
| Testo, parole, numeri e nomi | [Lessico](lessico.md) e [produzioni lessicali](grammatica.md#parole-e-righe) |
| Unità di compilazione e visibilità | [Funzioni](funzioni.md) e [dipendenze](grammatica.md#file-principale-e-dipendenze) |
| Operatori, condizioni e valutazione | [Precedenze](espressioni.md#tipi-e-precedenze), [intermedi](espressioni.md#percorsi-e-limiti-degli-interi) e [rami](espressioni.md) |
| Identità e operazioni di R1 | [Tipologia](tipologia.md), [leggi dell’algebra](algebra.md) e [libreria](libreria.md) |
| Tipi e uguaglianza | [Scalari e strutture](tipi.md), [varianti](varianti.md) e [intervalli dipendenti](grammatica.md#intervalli-dipendenti) |
| Dominio, misura, esito e lemmi | [Contratti](contratti.md), [ricorsione](ricorsione.md) e [liste e alberi](alberi.md) |
| Proprietà, inizializzazione e durata | [Memoria locale](memoria.md), [viste](viste.md) e [letture e scritture](grammatica.md#spazi-e-prestiti-locali) |
| Passi su più dati | [Ripetizioni](funzioni.md), [sequenze, scansioni e nastri](scansione.md) |
| Scambio decimale di R1 | [Forma canonica e fine riga](edizione.md#come-si-legge-un-intero-di-precisione-arbitraria) |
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

Considera una funzione scalare pura. Indichiamo con **x** gli argomenti
di una chiamata, nell’ordine della firma. Se i parametri sono due, una coppia
come `(5, 2)` costituisce un solo ingresso. Il **dominio D** comprende gli
ingressi che rispettano sia i vincoli sui tipi sia i requisiti espliciti.

Fissato un ingresso ammesso, raccogliamo in $R(x)$ i valori del tipo di
ritorno che soddisfano tutte le garanzie per quell’ingresso. Se il corpo termina con successo chiamiamo $f(x)$ il valore calcolato.
Dopo aver dimostrato che il calcolo termina in sicurezza per ogni ingresso
ammesso, resta da provare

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
Un corpo deterministico sceglie un solo risultato per ingresso, anche
quando il contratto ne ammette diversi.

### Correttezza totale di una funzione scalare

**Definizione.** Sia $P$ la congiunzione dei vincoli d’ingresso e sia
$Q$ la congiunzione del vincolo sul risultato e delle garanzie. Scriviamo
$\{P\}\ e\ \{Q\}_{\mathrm{tot}}$ se, per ogni ambiente che soddisfa $P$,
il corpo termina senza errori e ogni valore restituito soddisfa $Q$.
Per ammettere la dichiarazione richiediamo separatamente $\exists x\,P(x)$.
Anche il controllo di un requisito deve essere sicuro su ogni percorso
che lo raggiunge, compreso quello che conduce al rifiuto.

**Teorema per il frammento puro deterministico.** Se la tripla vale,
il corpo definisce una funzione totale su $D$ il cui grafo è contenuto
nella relazione del contratto. Viceversa, se per ogni ingresso ammesso il
calcolo termina con successo e il suo unico risultato appartiene a $R(x)$,
vale la tripla.

**Dimostrazione.** Per ciascun $x\in D$ la terminazione con successo dà
un valore $v$. Il determinismo lo rende unico. Le coppie $(x,v)$ formano
quindi il grafo di una funzione di dominio $D$. Per la postcondizione
$v\in R(x)$. Nel verso inverso l’appartenenza dà sia il tipo di ritorno
sia ciascuna garanzia. Con l’ipotesi di terminazione si ottiene la
definizione della tripla. $\square$

Con la [memoria](chiamate-viste.md) si quantifica anche sugli stati
iniziali ammessi. La postcondizione deve indicare quali celle possono
cambiare, quali permessi ritornano e quali eventi si osservano. Per la
[ricorsione](ricorsione.md) serve una misura in un ordine ben fondato.
Su ogni arco ricorsivo si prova la discesa prima di usare la garanzia
del figlio. Una misura costante su un solo arco lascia aperta la prova.

Con la tripla di **correttezza parziale** $\{P\}\ e\ \{Q\}_{\mathrm{par}}$
richiediamo che ogni ritorno normale soddisfi $Q$. Con questa convenzione
la sicurezza costituisce un obbligo distinto. Un corpo che richiama sé
stesso sugli stessi dati senza mai restituire un valore soddisfa la tripla
parziale perché manca un ritorno che possa smentirla. Per la correttezza
totale occorre escludere sia la divergenza sia gli errori.

**Sostituzione di una funzione.** Il chiamante prova $x\in D$, chiama $y$ il
risultato con un nome nuovo e prosegue sotto l’ipotesi $y\in R(x)$.
Una funzione
pura già provata sul dominio $D'$ può prendere il posto della precedente se

$$
D\subseteq D'\quad\land\quad
\forall x\in D,\ R'(x)\subseteq R(x).
$$

Infatti ogni chiamata già ammessa resta tale e ogni nuovo risultato
soddisfa le ipotesi usate dal chiamante. Il ragionamento conserva
le conclusioni dedotte dalla firma. Se il contratto ammette più valori,
due corpi conformi possono sceglierne di diversi.

### In quale ordine valgono le clausole

Segui l’[ordine della firma](contratti.md#ordinare-le-clausole).
Distingui la posizione di una clausola nel file dal momento in cui puoi
usarne il contenuto.

1. `richiede` filtra gli ambienti che hanno superato i limiti dei parametri
   e i requisiti precedenti. Prova la sicurezza di ciascuna condizione
   prima di assumerla. Cerca poi un testimone per la loro congiunzione.
2. `diminuisce` associa una misura al problema ammesso. In una ricorsione
   reciproca considera anche la fase della funzione nel gruppo. La misura deve
   restare non negativa e diminuire a ogni chiamata interna. Nelle [visite strutturali](alberi.md)
   la discesa su un figlio proprio può fornire direttamente la misura.
3. `garantisce` enuncia ciò che vale al ritorno. In una firma ordinaria
   occorre una garanzia esplicita, salvo quando l’intervallo di ritorno
   la fornisce già. Ogni clausola aggiunta vale insieme alle precedenti.
4. `dimostra` compare dopo le garanzie e si verifica prima di usarle come
   conclusioni. Calcola simbolicamente il corpo, lega `risultato` al suo
   valore, dimostra ciascun passo con le ipotesi e i passi precedenti, poi
   controlla tutte le garanzie. Un passo falso impedisce di concludere
   anche quando la promessa finale è vera.

Nelle [firme private con viste](grammatica.md#viste-nelle-firme) valgono
le clausole ammesse dalla loro produzione. Per una [mappa](grammatica.md#sequenze)
si verifica il contratto della funzione privata su ogni elemento e si
conservano l’ordine e la lunghezza. Se il canale ammette la sequenza
vuota, la mappa restituisce la sequenza vuota senza invocare la funzione.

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

Leggi dapprima la funzione nella grafia della specifica 0.1.0.

    pubblica funzione residuo(totale: Intero64 da 0 a 100,
                              usati: Intero64 da 0 a totale)
        restituisce Intero64 da 0 a totale
        garantisce { risultato + usati == totale }
    {
        totale - usati
    }

Per provarla, apri [residuo.tale](../../esempi/residuo.tale).
Nelle tre posizioni di tipo il compilatore legge `Intero` e usa interi
con segno a 64 bit.

```tale
pubblica funzione residuo(totale: Intero da 0 a 100,
                          usati: Intero da 0 a totale)
    restituisce Intero da 0 a totale
    garantisce { risultato + usati == totale }
{
    totale - usati
}
```

**Derivazione.** Il dominio è $D=\{(n,u)\in I_{64}^2\mid 0\le u\le n\le100\}$.
La coppia $(0,0)$ prova che il dominio contiene almeno un elemento. Il tipo di ritorno ammette
ogni intero in $[0,n]\cap I_{64}$. La garanzia seleziona i valori $r$ tali che
$r+u=n$. Per cancellazione in $\mathbb Z$ l’unico candidato è $n-u$.

Nell’albero tipato la radice del corpo è la sottrazione a 64 bit. I due
figli denotano i parametri. Nella garanzia la somma si svolge in
$\mathbb Z$. Con $\iota$ indichiamo l’[inclusione](algebra.md#sottoinsiemi-e-inclusioni)
degli interi rappresentabili negli interi matematici. Ecco come leggere
le tre operazioni nell’albero tipato di R1.

```text
ambiente   totale : Intero64[0,100], usati : Intero64[0,totale]
corpo      differenza₆₄(totale, usati) : Intero64
uscita     verifica 0 ≤ risultato ≤ totale
garanzia   ugualeℤ(sommaℤ(ι(risultato), ι(usati)), ι(totale)) : Logico
```

**Dimostrazione.** Da $u\le n$ segue $0\le n-u$. Da $u\ge0$ segue
$n-u\le n$. Dunque la sottrazione produce un valore tra 0 e 100,
rappresentabile e compreso fra gli estremi dichiarati. La valutazione dei
due nomi e la sottrazione terminano. Sostituendo il valore nella promessa
otteniamo $(n-u)+u=n$ per associatività e inverso additivo. La funzione è quindi totalmente corretta nel modello scalare. $\square$

### Che cosa ammette il solo intervallo

Togli la garanzia e sostituisci il corpo con zero. Ogni ingresso ammesso
soddisfa $0\le 0\le n$. Ripristina la garanzia. Con cinque elementi e due
già usati, il nuovo corpo promette che $0+2=5$.

```tale rifiuta: Garanzia violata
pubblica funzione residuo(totale: Intero da 0 a 100,
                          usati: Intero da 0 a totale)
    restituisce Intero da 0 a totale
    garantisce { risultato + usati == totale }
{
    0
}
```

Inverti invece la sottrazione. La differenza resta fra −100 e 0.
Il primo vincolo sul risultato che fallisce per `5 2` è il limite
inferiore, perché $2-5=-3$. Puoi isolare l’errore togliendo la garanzia
esplicita. Il controllo dell’intervallo basta a respingere il corpo.

```tale rifiuta: Garanzia violata
pubblica funzione residuo(totale: Intero da 0 a 100, usati: Intero da 0 a totale)
    restituisce Intero da 0 a totale
{ usati - totale }
```

### Dalla firma ai dati

Dalla radice del progetto esegui le due prove separatamente.

```sh
printf '0 0\n5 2\n5 5\n' | ./talec esempi/residuo.tale
printf '5 6\n' | ./talec esempi/residuo.tale
```

Il primo comando scrive 0, 3 e 0 su tre righe. Nel secondo, 6 supera il
totale di 5. Il comando respinge i dati all’ingresso, prima del calcolo.
Segui la [derivazione controllabile](revisione.md#dal-sorgente-al-processo)
per ricostruire gli obblighi e confrontare interprete e macchina.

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
nel solo ramo `altrimenti`. Per questo legame scalare puro vale la sostituzione sul percorso d’uso.
La somma si calcola solo quando serve. Una [chiamata che scrive
attraverso una vista](semantica.md#quando-avviene-una-scrittura-dentro-un-legame)
può invece cambiare lo stato già nel punto in cui compare `sia`.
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
| `sia x = e` | L’espressione `e` ha tipo T e il blocco ammette la dichiarazione di x. | x ha tipo T nel resto del blocco. Per un legame scalare puro si valuta `e` sul percorso di ciascun uso. Le [scritture tramite una vista](semantica.md#quando-avviene-una-scrittura-dentro-un-legame) seguono l’ordine dei comandi. |
| `Intero da minimo a massimo` nel sorgente, con base `Intero64` nella lettura a 64 bit | Gli estremi sono ammessi dalla [firma](grammatica.md#intervalli-dipendenti). | Il valore `x` deve appartenere alla base dichiarata e soddisfare `minimo ≤ x ≤ massimo`. |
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

### Un requisito può rendere sicuro il successivo?

Prima di rifiutare un ingresso devi pur sempre leggerlo e decidere se la
condizione vale. Considera il massimo intero di macchina. Il primo requisito
lo esclude prima che il secondo ne calcoli il successore.

```tale
pubblica funzione limite(x: Intero) restituisce Intero
    richiede { x < 9223372036854775807 }
    richiede { x + 1 > 0 }
    garantisce { risultato == x }
{ x }
```

Per ogni $x$ di macchina il primo confronto termina. Se è vero sai che
$x+1$ è rappresentabile. Il secondo confronto restringe gli ingressi ai
valori da zero a $2^{63}-2$. Il valore $x=0$ testimonia che il dominio
contiene almeno un elemento.

Scambia soltanto le due righe. Come formule su $\mathbb Z$ hanno ancora
la stessa congiunzione. Il nuovo primo filtro deve però terminare anche
per $x=2^{63}-1$. Per quel valore l’addizione è indefinita nella base
eseguibile.

```tale rifiuta: Superamento dei 64 bit nella precondizione
pubblica funzione limite(x: Intero) restituisce Intero
    richiede { x + 1 > 0 }
    richiede { x < 9223372036854775807 }
    garantisce { risultato == x }
{ x }
```

### Come confrontare due verificatori

**Proposta R1.** Fissa il modulo già letto e tipato. Per ogni funzione
parti dal prodotto dei supporti delle basi di ingresso. Prima di
aggiungere una condizione $A$ alle ipotesi $H$, devi sapere che il controllo
di $A$ è definito negli ambienti in cui lo esegui. Distingui poi le
tre domande seguenti.

| Fase | Formula da soddisfare | Che cosa dimostra un testimone verificato |
| --- | --- | --- |
| Cercare il dominio dopo l’ultimo filtro | $H$ | Esiste almeno un ingresso ammesso. |
| Controllare un’operazione raggiunta sotto la guardia $C$ | $H\land C\land\neg\mathrm{Sicura}(e)$ | C’è un percorso su cui manca la sicurezza richiesta. |
| Giustificare una conclusione $A$ | $H\land C\land\neg A$ | Le ipotesi usate fin qui lasciano aperto almeno un caso contrario. |

Nel primo caso un rifiuto per dominio vuoto richiede la prova che $H$
è insoddisfacibile. Negli altri due la stessa risposta chiude l’obbligo.
Un modello numerico deve soddisfare anche i predicati degli ingressi, la
decodifica e le guardie. Se il modello contiene il risultato astratto di
una funzione privata, verifica nel [chiamante](#regole-di-chiamata)
se hai confutato la conseguenza di una firma oppure riprodotto il
comportamento del corpo.

Supponi che un lettore interpreti l’estremo superiore di `usati` come
escluso. Per `5 2` ottieni comunque 3. Il dato `1 0` dimostra ancora
l’esistenza di un ingresso e tutte le garanzie valgono sul dominio ridotto.
Eppure la coppia `5 5`, che deve produrre zero, viene respinta. Prova allora
**entrambi i versi** dell’inclusione fra i domini ricostruiti, anche quando
i due verificatori accettano il medesimo sorgente.

Su ogni ingresso comune controlla poi le due inclusioni fra gli insiemi
degli esiti consentiti. Due lettori potrebbero infatti risolvere la stessa
postcondizione con due intervalli diversi. Passa quindi alla sicurezza
delle operazioni effettivamente valutate. Per le funzioni con effetti confronta
anche i permessi, le tracce e lo stato restituito.

Un traduttore può scegliere obblighi più forti se dichiara i limiti del
frammento. Se resta un obbligo aperto deve indicarlo. Se esibisce un dato
che viola solo una condizione aggiunta dal traduttore, la diagnosi riguarda
quel limite. Per dichiarare errato il sorgente serve una violazione di una
regola del profilo scelto.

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
