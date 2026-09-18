# Coordinamento onde parallele — freeze map

Regole anti-collisione tra chat/agent che lavorano in parallelo sulla roadmap
TALE. **Onda C3 (Seed VM) è chiusa** ([#8](https://github.com/gpicchiarelli/TALE/issues/8)).
**Onda D (lower Seed) è chiusa** ([#10](https://github.com/gpicchiarelli/TALE/issues/10)):
norma 0008/0009 Accettate, SPEC lower, oracolo `verifica-seed-lower`, CI e
smoke C3 invariati. **Onda E (lower prodotto) è chiusa**
([#21](https://github.com/gpicchiarelli/TALE/issues/21)): **E4/E5** —
`abbassa` su seed-vm (taleas+taleld); hex E2 deprecato come path primario;
PNT-0012 Accettata. **Onda F è attuata fino a F3km**: PNT-0013 e
PNT-0016…0315 Accettate, con catena prodotto verificabile fino a Mach-O/exit 42.
Freeze attivo = path
caldi **post-E**; sync prima di toccare lower, body `.seed` o golden.

Prima di aprire PR su path «caldi», sincronizzare con l’owner dell’ambito.

## Nota umana — CI Actions / billing

Actions su `main` risulta bloccata da **billing/spending** (job non avviati),
non da regressione codice. Sblocco a carico umano; agent verificano in locale.
Vedi anche [`src/bootstrap/onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).

## Path in freeze (non modificare senza sync)

| Path / pattern | Motivo |
| --- | --- |
| Body `src/seed/*.seed` (scrittura) | Sync — lower prodotto (Onda E) / bump lessico |
| `src/seed/taleas.seedbc.*` / `taleld.seedbc.*` | Golden C2 flattened — read-only salvo PNT Accettata |
| `src/seed/abbassa.seedbc.*` / `abbassa-taleld.seedbc.*` / `abbassa-talec.seedbc.*` / `abbassa-taleld-strutturato.seedbc.*` | Golden strutturati — sync se si rigenera (`--write` / fixture flags) |
| `src/seed/abbassa.seed` (blocchi `EmettiSeedbc*Canone`) | Fixture embed — sync: `genera-abbassa-fixture-embed.py` dopo `--talec` / `--taleld-strutturato --write` |
| `src/seed/talec.seedbc.*` / `talec-talo.seedbc.*` / `taleld-strutturato.seedbc.*` | Seedbc F2b — sync se si rigenera (`--talec` / `--talec-talo` / `--taleld-strutturato`) |
| `src/bootstrap/SPEC-seed-lower.md` | Contratto lower — sync se cambia criterio byte-identico |
| `strumenti/seed-lower*` | Oracolo regressione — sync se cambia contratto |
| `docs/normativa/proposte/PNT-0007*` | Accettata — non riscrivere il body |
| `docs/assets/tale-hero.*` | Asset hero — ownership dedicata |
| `docs/assets/tale-{og,square,banner,mark}.*` | Bundle manifesto (stesso stile hero) — sync con owner hero |

## Path scongelati (salvo sync strutturale)

| Path / pattern | Nota |
| --- | --- |
| `src/bootstrap/nucleo/seed-vm*` | C3 chiusa; sync prima di modifiche strutturali |
| `src/bootstrap/nucleo/**` (altri) | Nuclei writer/encode / **lower E** — sync strutturale |
| `PNT-0008*` / `PNT-0009*` | Accettate (Onda D); non riscrivere body senza PNT |

## Owner di ambito — Onda E (chiusa; E4/E5)

| Ambito | Branch tipico | Stato |
| --- | --- | --- |
| **E0** Igiene / freeze / LEGGIMI | `main` (#22) | In main (#21) |
| **E1** Design hex/nucleo (storico) | `main` (#22) | Documentato in `onda-e/LEGGIMI` |
| **E2** Spike lower hex (intermedio) | `main` (#23) | **Deprecato** path primario; `verifica-seed-lower-hex-e2` |
| **E3** Seed + PNT seedbc strutturato | `main` (Slice 1) | `abbassa.seed` + PNT-0012 Accettata + host |
| **E4** Make/CI + abbassa su VM | `onda-e-e4-abbassa-vm` | prodotto = VM/abbassa taleas+taleld |
| **E5** Chiusura / deprecare hex E2 | `main` (#21) | **Chiusa** — VM+host taleas/taleld |

## Owner di ambito (storico Onda D — chiusa)

| Ambito | Branch | Esito |
| --- | --- | --- |
| **D0** Igiene | `onda-d-d0-igiene` | Merged |
| **D1** PNT-0008 | `onda-d-d1-pnt-0008` | Accettata |
| **D2** PNT-0009 | `onda-d-d2-pnt-0009` | Accettata |
| **D3** SPEC lower | `onda-d-d3-spec-lower` | Merged |
| **D4** Oracolo lower | `onda-d-d4-lower-oracolo` | Merged |
| **D5** Integrazione | `onda-d-d5-integrazione` | CI + chiusura #10 |

`seed-lower.py` ≠ `taleas`/`taleld` (PNT-0005); resta oracolo regressione sotto
Onda E. Marker `.github/TOOLCHAIN_READY` resta (smoke C3); non = compilatore
TALE completo.

## Terminologia

Usare **piattaforma** (non «bersaglio») per architettura / formato eseguibile.
Allineato a PNT-0001 e alle regole agentic del repository.

## Lavoro parallelo ammesso

| Ambito | Path tipici |
| --- | --- |
| Vettori / oracoli esistenti | `docs/normativa/vettori/`, `strumenti/verifica-*`, smoke C3 |
| Prove negative | `prove/`, `vettori/negativi/` (senza bump golden seedbc) |
| Docs / freeze E0–E1 | `onda-e/LEGGIMI`, coordinamento, puntatori agentic |
| PNT oltre Seed | nuove PNT / INDICE — sync se tocca lower / Fase 6 |
| Hero | solo owner `docs/assets/tale-hero.*` |
| `talec` F2/F3 | `src/seed/talec*`; sync freeze prima di modificare `.seed` o rigenerare seedbc |
| Oracolo PNT-0016 | `verifica-exit42-tale`, `exit42.tale.txt`, `negativi/tale/` |

Oracoli host restano consentiti come prova; non sono `taleas`/`taleld`
(PNT-0005 / analogia PNT-0010).

## Orizzonte (E chiusa; F documentata)

| Onda | Stato | Obiettivo |
| --- | --- | --- |
| **E** | **Chiusa** (#21) | `abbassa`@VM taleas+taleld; host ≡ golden; hex E2 deprecato; PNT-0012 Accettata |
| **F** | **F3km attuato** | PNT-0013 e PNT-0016…0315 Accettate; 299 profili verificati; e2e seed-vm → exit 42; `onda-f/LEGGIMI` |

## Griglia per le nuove onde

Da PNT-0318 in avanti, ogni onda registra due coordinate:

- **asse verticale:** sorgente → analisi → semantica → abbassamento →
  macchina → oggetto → eseguibile;
- **asse orizzontale:** letterali → nomi → espressioni → procedure →
  legami locali immutabili → selezione → controllo → iterazione → strutture dati → memoria.

PNT-0318…0350, ora Accettate, attraversano procedure, legami locali,
selezione pura, ambiti, controllo, iterazione limitata e coppia indicizzabile
totalizzata, fino al vettore immutabile nominabile, al suo passaggio per valore
fra procedure, al possesso locale nel frame, ai prestiti immutabili call-scoped
singolo e doppio, al collegamento separato minimo e a due moduli sorgente con
esportazione/uso qualificato, un'interfaccia ordinata di due simboli e infine
una TALI v1 parametrica prodotta e consumata e un codegen/linker indipendente
dall'ordine grazie alla risoluzione per nome, quindi un piano iterato per una o
due dipendenze e layout TALO derivato, fino al Mach-O eseguito sulla Seed VM.
PNT-0335 aggiunge firme TALI unarie/nullarie consumate dal codegen; PNT-0336
aggiunge la firma binaria omogenea e i registri `X0`/`X1`, sempre fino
al Mach-O eseguito sulla Seed VM. Il loro stato normativo corrente è registrato
nell'indice PNT; l'evidenza attuativa resta distinta dall'autorità normativa.

Il resoconto dell'onda risponde inoltre ai tre quesiti della
[`scala di autosufficienza`](../progetto/SCALA-AUTOSUFFICIENZA.md): nuova classe
di programmi, nuova proprietà del compilatore e avanzamento verso `talec` in
TALE. Registra anche il nuovo errore diagnosticabile e l'evidenza
riproducibile. Un mero incremento di una soglia non costituisce una nuova onda,
salvo attraversamento di una codifica o rimozione documentata di un limite
architetturale. PNT-0334 sostituisce le due alternative di PNT-0333 con un
ciclo parametrico rispetto a TALI; PNT-0335 rende osservabile l'arità zero/uno;
PNT-0336 estende il profilo all'arità due omogenea.
PNT-0337 aggiunge due librerie con TALI autonome e un collegamento a tre TALO.
PNT-0338 aggiunge una dipendenza transitiva: una libreria non foglia conserva
rilocazioni esterne risolte insieme a quella del principale.
PNT-0339 forma un diamante di quattro moduli: due librerie condividono una TALI
e convergono sulla stessa definizione senza duplicarla.
PNT-0340 classifica i quattro TALO e rende il collegamento indipendente
dall'ordine nel quale sono forniti.
PNT-0341 introduce TALP v1, un singolo contenitore auto-delimitante validato
prima di estrarre e collegare i quattro TALO.
PNT-0342 introduce TALP v2: il conteggio 2–4 deriva tabella e profilo di
collegamento, mantenendo la normalizzazione per contenuto.
PNT-0343 deriva i ruoli del diamante dagli importi e dalle definizioni delle
sezioni TALO, conservando una validazione integrale distinta.
PNT-0344 risolve ogni importo contro una definizione, ordina topologicamente i
quattro nodi con spareggio lessicografico e rifiuta gli stalli ciclici.
PNT-0345 rende parametrico il piano per N=2…4 e instrada i tre emettitori
esistenti senza duplicare l'algoritmo di grafo.
PNT-0346 integra TALP v2 e piano, validando gli intervalli prima dell'estrazione
e ordinando dai simboli senza classificazione completa preventiva.
PNT-0347 generalizza layout e rilocazioni `CALL26` e rimuove l'instradamento ai
tre emettitori di profilo.
PNT-0348 supera il limite architetturale di quattro oggetti con un quinto
fornitore realmente chiamato e conserva i prodotti N=2…4 byte-identici.
PNT-0349 estende al quinto oggetto anche il confine auto-delimitante TALP v2,
conservando validazione degli intervalli, piano ed emissione generali.
PNT-0350 rende osservabile RIM1, PNT-0351 vi aggiunge sequenza byte e testo
UTF-8 compatti, PNT-0352 il parametro `SequenzaByte` con lunghezza conservata
in esecuzione, PNT-0353 il suo inoltro, PNT-0354 una vista immutabile su memoria
posseduta con ABI puntatore-lunghezza, PNT-0355 una somma di lunghezza provata
staticamente, PNT-0356 il trasporto della stessa prova tramite un legame
immutabile, PNT-0357 il file RIM1 esterno della parte posteriore e PNT-0358 la
diagnostica strutturata `TRD1`; i dieci
profili sono consumati direttamente senza ricostruire TALE-0. Il monolite
storico da 64.780 byte è affiancato da due prodotti Seed separati da 50.559 e
30.495 byte, con confine intermedio byte-identico e quattro ingressi ostili
diagnosticati con codice e posizione. PNT-0316…0358 sono ora Accettate; sul
fronte attuativo PNT-0412 Bozza aggiunge il primo ingresso sorgente esterno per
i dieci profili RIM1 Accettati. PNT-0413 Bozza appende in prodotti separati i
profili 10…14 per aggregati, memoria e prestiti: quindici file attraversano
RIM1/TFD1 e Mach-O/TRD1, terminando con 42, mentre una variante termina con 43.
PNT-0414 Bozza fonde l'ingresso pubblico: lo strumento ospitante trasporta
soltanto byte, invocazioni e firma ad hoc, mentre Seed sceglie la forma minima
sufficiente. I prodotti Accettati 0…9 restano byte-identici e non viene
aggiunto alcun profilo. PNT-0415 Bozza porta ora nel medesimo comando il primo
modulo composto: funzioni, chiamate, parametri, legami, calcoli e risultati
composti convergono su RIG1 e raggiungono l'uscita nativa 42. PNT-0416 Bozza
introduce la grammatica funzionale scalare parametrica: tre grafi differenti
costruiscono T0Z1 internamente, restituiscono RIG1 e terminano con 42; il
controllo con unione tipata usa la stessa RIG1 e termina con 42/30. PNT-0417
Bozza porta nello stesso percorso un quarto grafo con due legami dipendenti,
RIG1 da 144 byte e uscita 42. PNT-0418 Bozza fonde anche la riduzione finita:
il quinto grafo produce quattro blocchi RIG1, TALO e Mach-O con uscita 42,
mentre l'intervallo vuoto restituisce 21. PNT-0419 Bozza porta nel medesimo
ciclo la coppia totalizzata: il sesto grafo usa l'indice locale, produce RIG1
da 234 byte e verifica 0/1/fuori limite. PNT-0420 Bozza aggiunge il settimo
grafo: il vettore binario nominato viene risolto nella parte anteriore Seed e
abbassato nella RIG1 esistente da 80 byte. PNT-0421 Bozza aggiunge l'ottavo:
lo stesso prodotto domina il ciclo, viene acceduto con indice dinamico e
produce RIG1 da 209 byte. PNT-0422 Bozza completa la fusione rappresentativa:
tre grafi da uno, due e tre elementi conservano il descrittore PNT-0324 in un
solo valore `u64` fino alla RIG1 da 201 byte e al TALO da 444 byte. PNT-0423
Bozza porta lo stesso descrittore per valore in `X0` a una procedura, con RIG1
da 135 byte e uscita 42. PNT-0424 Bozza fonde poi il vettore posseduto nel
frame: accesso e lunghezza producono RIG1 da 81/85 byte e uscita 42, mentre
T0M1 resta migrazione interna. PNT-0425 Bozza fonde il prestito immutabile
call-scoped: accesso, lunghezza e selezione fra due proprietari producono RIG1
da 135/134/146 byte e uscita 42; T0R1 resta oracolo storico. PNT-0426 Bozza
fonde anche i due prestiti simultanei: T0B1 resta oracolo storico, mentre due
proprietari distinti attraversano T0Z1/RIG1 e arrivano in `X0`/`X1` con uscita
42. PNT-0427 porta quindi la prima coppia modulare nella RIG1 comune; le Bozze
PNT-0428…0442 mantengono invece la compilazione separata e la fanno avanzare
fino a TALP v2 parametrico: i casi Accettati a due, tre e quattro TALO usano lo
stesso produttore e consumatore Seed, mentre TALI e TALO restano autonomi;
PNT-0346 delimita gli oggetti e deriva il piano, quindi PNT-0347 calcola layout
e `CALL26` con un solo emettitore generale per tutti e tre i conteggi.
PNT-0443 torna quindi alla parte anteriore: scalare e composta producono T0Z1
e condividono un solo abbassatore RIG1. PNT-0444 rende parametriche le prime
due dichiarazioni della classe PNT-0405: il prodotto legge i nomi, risolve le
chiamate e deriva le dimensioni T0Z1/RIG1. PNT-0445 porta la stessa analisi ai
due osservatori della composizione maggiore PNT-0411 e condivide il costruttore
delle somme. PNT-0446 completa i due verificatori e il consumatore, lasciando
fisso soltanto `principale`. PNT-0447 estrae quindi la tabella nominale e la
riusa nelle classi PNT-0405, PNT-0406 e PNT-0411; come effetto osservabile i
due produttori locali PNT-0406 diventano parametrici. PNT-0448 separa nella
stessa classe la raccolta delle tre testate dalla lettura dei corpi: una tabella
interna da 24 byte delimita la seconda fase e rende la precedenza diagnostica
indipendente dai corpi precedenti. PNT-0449 generalizza quindi i due corpi
osservatore PNT-0411 alle espressioni aritmetiche pure di letterali, riusando
analizzatore sintattico, costruttore T0Z1 e abbassatore RIG1 comuni. PNT-0450
applica poi l'ambiente locale a questa classe concreta: ogni osservatore può
calcolare una volta un `Intero` immutabile e riusarne la destinazione virtuale
nel corpo. PNT-0451 aggiunge un secondo legame ordinato che deve dipendere dal
primo e deve essere consumato dal corpo, conservando dominanza e singola
valutazione nel DAG. Il prossimo incremento utile porta ambienti parametrici
in una fase reale del compilatore. PNT-0452 compie il primo passo: ciascun
osservatore può ricevere un parametro `Intero`, usarlo nella catena locale e
ricevere il letterale corrispondente dalla chiamata; T0Z1 e RIG1 distinguono
parametro e locali, mentre il chiamante riusa i valori SSA equivalenti entro
il contratto di risorse vigente. PNT-0453 fa derivare quel valore da una misura
aritmetica chiusa nel chiamante e la piega nel letterale T0Z1 canonico, con
controlli di dominio prima dell'abbassamento. PNT-0454 conserva poi una somma
nel locale del chiamante e ne riusa la stessa destinazione SSA nelle due
chiamate osservatore. PNT-0455 fa dipendere quella somma da una base locale
precedente e riusa l'unica definizione della base nei due operandi. PNT-0456
sposta base e misura in una coordinatrice unaria invocata dall'ingresso
nullario, conservando l'arco di chiamata in T0Z1/RIG1. PNT-0457 risolve ora i
nomi strutturali per ambito senza cambiare il grafo. PNT-0458 rende poi
parametrica a zero o una misura locale la sequenza della coordinatrice e deriva
indici e componenti dal caso effettivo. PNT-0459 alimenta infine l'involucro con
un accesso totalizzato a vettore compatto, riusando T0Z1/RIG1 esistenti. Il
PNT-0460 collega tale valore al secondo osservatore e ne inoltra il risultato
alla coordinatrice mediante due chiamate canoniche ordinate. PNT-0461 risolve
ora nominalmente anche il primo osservatore e conserva il suo indice nei due
confini, rendendo osservabile la trasformazione dell'ingresso. PNT-0462 separa
quel ruolo in una procedura unaria con record e indice propri. PNT-0463 rende
ora strutturata l'uscita della fase: il prodotto binario attraversa T0Z1/RIG1
per valore e la coordinatrice ne proietta una componente. PNT-0464 proietta
entrambe le componenti dello stesso prodotto e le instrada separatamente nei
due osservatori, conservando ordine, uso SSA e limite di risorse. PNT-0465
seleziona quindi uno dei due `RisultatoIntero`, lo restituisce ancora
strutturato dalla coordinatrice e lo totalizza soltanto in `principale`; il
telaio interno ammette 32 celle senza alzare il limite di sedici valori
virtuali. Il prossimo incremento utile introduce diagnostiche informative o
riduce riconoscitori chiusi e base fidata senza aggiungere profili. PNT-0466
inoltra ora l'esito al consumatore ternario storico con un errore neutro e un
ripiego zero, rendendo la totalizzazione un secondo confine di procedura senza
aggiungere record o cambiare il limite di risorse.
PNT-0467 sostituisce il carico neutro con quello prodotto da una chiamata
scalare valutata una volta prima della costruzione composta, conservando gli
stessi otto record e i limiti di risorsa.
PNT-0468 sostituisce anche il ripiego finale neutro con una seconda chiamata
scalare, ordinata dopo la costruzione composta e prima della totalizzazione;
il letterale uno è condiviso nella RIG1 senza definizioni morte.
PNT-0469 sostituisce la costruzione diretta del secondo errore con il
verificatore binario nominato `controllaSintassi`: il suo `RisultatoIntero`
attraversa la chiamata totalizzante dopo una sola valutazione della sonda.
PNT-0470 fa produrre anche il ripiego da `controllaTipi` e lo recupera
esplicitamente attraverso un'unione RIG1 prima della chiamata ternaria.
PNT-0471 conserva prima quell'esito verificato nel legame locale stabile `r`:
T0Z1 rende osservabili tipo e indice, mentre RIG1 riusa la singola definizione
SSA nel recupero senza nuovi tag, opcode o profili.
PNT-0472 inoltra lo stesso `r` anche come argomento strutturato del consumatore
ternario: due riferimenti T0Z1 al locale zero diventano un'unica definizione
SSA usata sia dalla chiamata sia dal recupero a blocchi.
PNT-0473 interpone la procedura identità tipata `inoltraDiagnostica`: lo stesso
valore SSA attraversa chiamata e ritorno prima di restare scrutinabile nel
recupero, senza estendere formato, ABI o opcode.
PNT-0474 conserva anche `s: RisultatoIntero`, prodotto da
`controllaSintassi`: l'inoltro consuma `s`, mentre il recupero continua a
scrutinare il distinto `r`, con due produzioni SSA a singola valutazione.
PNT-0475 consegna alla politica finale l'esito della coordinatrice, `s`
inoltrato e `r` ancora strutturato: i tre risultati mantengono tipo, ordine e
identità fino ai sette blocchi RIG1 del consumatore.
PNT-0476 porta nel comando pubblico anche la grammatica PNT-0407: un candidato
Seed separato riconosce i due produttori e la politica binaria, poi consegna la
T0Z1 al trasformatore comune. I prodotti componibile e canonico restano
byte-identici e il coordinatore ospitante non interpreta il sorgente.
PNT-0477 porta nello stesso comando anche la grammatica PNT-0408: il candidato
Seed conserva i due risultati composti e il ripiego scalare, mentre il
trasformatore comune mantiene il quinto argomento ABI in `X4`. Formati, prodotti
canonici e ruolo puramente orchestrale dell'ospite restano invariati.
PNT-0478 porta nel comando anche PNT-0409: due verificatori unari conservano
parametri dominanti, unioni e risultati distinti prima della politica comune.
Il dispatcher misura 60.000 byte, lascia 5.536 byte sotto `FILE_CAP` e l'ospite
continua a non interpretare il sorgente.
PNT-0479 porta nel comando anche PNT-0410: due verificatori binari conservano
ordine atteso/osservato, confronto, contenuto d'errore e risultati distinti.
Il dispatcher corrente misura 62.735 byte, lascia 2.801 byte sotto `FILE_CAP`
e l'ospite continua a non interpretare il sorgente.
Capacità dinamica e ulteriore riduzione della base fidata
restano incrementi successivi, con le PNT-0359+ ancora in Bozza.
Collezioni, più
definizioni e sezioni dati avanzano soltanto quando questi dimostratori ne
fissano il requisito; la restituzione di aggregati resta coordinata con la
relativa ABI.
Analisi storica:
[`ANALISI-ONDA-F.md`](../progetto/ANALISI-ONDA-F.md).

Mappa completa: [`progetto-tale.md`](progetto-tale.md) §9.
Guida E (chiusa): [`src/bootstrap/onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).
Guida F: [`src/bootstrap/onda-f/LEGGIMI.md`](../../src/bootstrap/onda-f/LEGGIMI.md).
Path primario lower = `verifica-seed-lower-prodotto` (VM).
