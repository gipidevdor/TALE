<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

<p align="center">
  <img src="docs/assets/tale-hero.svg" alt="TALE — italiano tecnico normato" width="100%">
</p>

<p align="center">
  <a href="https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml"><img src="https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  &nbsp;
  <a href="LICENSE"><img src="https://img.shields.io/badge/licenza-BSD--3--Clause-0b3d91?style=flat" alt="Licenza BSD-3-Clause"></a>
</p>

# TALE

TALE è un progetto di linguaggio di programmazione nativo che assume
l’**italiano tecnico normato** come parte della propria architettura, non come
semplice traduzione superficiale di parole chiave inglesi. Il disegno mira a un
linguaggio compilato, staticamente tipizzato e sicuro rispetto alla memoria,
con una catena di strumenti controllabile dal progetto e priva di dipendenze
obbligatorie da LLVM, Clang o GCC.

La prima piattaforma è Apple Silicon con formato eseguibile Mach-O. Il cammino
architetturale previsto è:

```text
TALE → TALE-0 → RI → AArch64 → TALO → Mach-O
```

Questa è la direzione del prodotto completo. Il deposito contiene già una
catena di avvio funzionante, una macchina Seed, strumenti scritti in TALE-Seed
e un primo compilatore `talec` su un profilo deliberatamente ristretto. Non
contiene ancora l’intero linguaggio descritto dal documento fondativo. La
distinzione tra **visione**, **norma accettata**, **attuazione** ed **evidenza**
è essenziale per leggere correttamente il progetto.

## Stato in breve

| Piano | Stato effettivo |
| --- | --- |
| Identità e principi | Definiti dalla [PNT-0001](docs/normativa/proposte/PNT-0001-documento-fondativo.md), Accettata / Fondativa |
| Processo normativo | Operativo tramite PNT, [indice ufficiale](docs/normativa/INDICE.md) e controllo `talenorma` |
| Formati minimi | TALO, AArch64 e Mach-O definiti e verificati nel profilo del primo traguardo |
| Avvio della catena | TALE-Seed, seedbc, macchina Seed e abbassamento Seed presenti |
| `taleas` e `taleld` | Presenti in TALE-Seed per il profilo dimostrato; non sono ancora strumenti generali |
| `talec` | Presente in TALE-Seed; profilo aritmetico F2–F3km, nucleo canone nominato, moduli e RIM1 sono normati fino a PNT-0358; PNT-0414…0479 Bozze forniscono un solo comando da uno a quattro file a Mach-O, fanno convergere percorsi scalari e composti su `TALE → T0Z1 → RIG1`, condividono una tabella nominale fra tre grammatiche composte, separano testate e corpi nella classe PNT-0406 e portano negli osservatori PNT-0411 espressioni aritmetiche con fino a due legami locali immutabili dipendenti e zero o un parametro `Intero`; il chiamante può piegare una misura chiusa, conservarla come somma locale oppure calcolarla in una coordinatrice unaria nominale invocata da `principale`; la sequenza scalare della coordinatrice ammette zero o una misura con singola valutazione e riuso e il suo ingresso può derivare da un accesso totalizzato a vettore compatto prodotto da uno dei due osservatori risolto nominalmente o da una procedura di fase distinta conservata come ottavo record; quando la fase produce un `Prodotto[Intero,Intero]`, la coordinatrice può proiettarne entrambe le componenti, instradarle separatamente e restituire l'esito strutturato scelto, che `principale` inoltra insieme agli esiti locali distinti `s` e `r`; PNT-0473 fa attraversare `s` a una procedura identità, PNT-0474 conserva separatamente le due produzioni, PNT-0475 consegna i tre `RisultatoIntero` ancora strutturati a una politica finale a sette blocchi, PNT-0476 rende invocabile dal comando comune l'inoltro simultaneo PNT-0407 di due risultati composti, PNT-0477 aggiunge il ripiego scalare PNT-0408 in `X4`, PNT-0478 porta nello stesso percorso i due verificatori unari parametrici PNT-0409 e PNT-0479 separa valore atteso e osservato nei verificatori binari PNT-0410; conservano inoltre la catena separata `TALE → TALI/TALO → TALP v2`, con un solo pacchetto topologico e un solo emettitore generale per i casi Accettati a due, tre e quattro TALO, senza profilo pubblico |
| Prodotto TALE completo | Non ancora raggiunto: restano aperte parti del linguaggio, TALE-0 completo, RI e autocompilazione |

Il risultato più forte oggi riproducibile parte da un file `.tale` e genera un
Mach-O tramite stadi Seed. Le quindici classi storiche producono RIM1; diciotto
grafi funzionali scalari attraversano invece il confine T0Z1 e producono
RIG1; sette classi composte nel comando, con risultati locali, risultati inoltrati, verificatori unari o binari, ripiego scalare e controllo con unione
tipata producono ora anch'esse T0Z1 e usano lo stesso abbassatore RIG1. Nel
controllo con unione, nomi e dimensioni delle prime due dichiarazioni derivano
ora dal sorgente e sono conservati fino alla RIG1. Nella composizione maggiore
anche i due osservatori sono risolti per nome e le loro somme condividono un
costruttore T0Z1. Il controllo di unicità e la risoluzione usano ora una tabella
compatta comune alle tre grammatiche; anche i due produttori locali PNT-0406
possono essere ridenominati. Per questa classe le tre testate e gli intervalli
dei corpi vengono ora raccolti in una tabella interna da 24 byte prima che una
sola espressione venga letta. I due osservatori possono inoltre costruire
espressioni aritmetiche variabili e anteporre fino a due legami `Intero`: il
secondo dipende dal primo e ciascun valore è calcolato una volta e riusato senza
duplicarne la RIG1. Ciascun osservatore può ora ricevere anche un parametro
`Intero`, distinto dai locali e inoltrato da `principale`; parametro e valori
letterali equivalenti sono caricati una sola volta nel grafo.
L'argomento può ora essere una misura aritmetica chiusa: la parte anteriore
Seed ne controlla il dominio e la piega nel letterale T0Z1 canonico prima
dell'abbassamento comune.
Una coppia minima di unità con
`modulo`/`esporta`/`usa` produce ora due TALO separati e un TALP v2 con `N=2`.
La coppia multi-simbolo produce invece TALI v1 e
due TALO separati nella medesima invocazione; uno o due importi determinano un
TALO da 260, 261 o 320 byte, l'ordine sorgente è conservato e il collegamento
avviene per nome. Una seconda coppia consuma inoltre la firma TALI nullaria di
`costante()` e produce TALO da 258/259 byte senza argomento sintetico. Il caso
a tre unità conserva invece due TALI e tre TALO distinti: l'insieme indipendente
li raccoglie in TALP v2 con `N=3` e compone
`somma(incrementa(19), 22)` sia la catena transitiva
`duevolte(40) → incrementa(incrementa(40))` fino all'uscita nativa. Nel secondo
caso `matematica` consuma `algebra.tali` e conserva due chiamate esterne nel
proprio TALO. Il caso a quattro unità aggiunge `calcolo` come secondo ramo:
entrambi i rami consumano la stessa `algebra.tali`, il principale riceve le due
TALI derivate e sette chiamate convergono sull'unica definizione condivisa.
I quattro TALO raggiungono deliberatamente il collegatore in ordine non
topologico; lo stesso stadio parametrico li pianifica e produce un TALP v2
con `N=4` da 1.144 byte, poi un secondo stadio Seed valido per `N=2…4` valida e
collega il solo pacchetto. Per tutti e tre i conteggi produttore e consumatore
attraversano ora il pacchetto topologico PNT-0346: delimitazione, estrazione e
piano derivano da `SIMBOLI`/`STRINGHE` TALO prima dell'autenticazione integrale;
un solo emettitore PNT-0347 calcola poi layout e `CALL26`. Il coordinatore
ospite non costruisce, interpreta o riordina il contenitore. TALI, TALO e
`oggetti.talp` sono conservabili
separatamente. Le famiglie multi-simbolo/a firme e la dipendenza transitiva
restano sui collegatori precedenti perché PNT-0342 non le include.
Tre grafi conservano in RIG1 un unico
descrittore `u64` per vettori di uno, due e tre elementi e lo visitano con
l'indice del ciclo; l'undicesimo passa lo stesso descrittore in `X0` a una
procedura che lo accede. Due grafi costruiscono invece una cella posseduta da
quattro membri nel frame; tre grafi la prestano a una procedura e gli ultimi
due correlano due proprietari distinti, materializzandone gli indirizzi soltanto
in `X0`/`X1`. Tutte le classi già attuate,
incluse aggregati, memoria posseduta e prestiti immutabili, possiedono una prova nativa
con uscita `42`; una variante osservabile termina con `43`. Errori di sorgente,
RIM1 o RIG1 producono diagnostiche strutturate e posizionate. È un traguardo
reale e verificato, ma circoscritto: PNT-0412…0479 restano Bozze e non
descrivono un compilatore generale.

Su macOS Apple Silicon la verticale candidata si prova direttamente con:

```bash
make compila SORGENTE=docs/normativa/vettori/ri-minima/controllo.tale USCITA=build/controllo
./build/controllo

make compila SORGENTE=docs/normativa/vettori/funzioni/somma-42.tale USCITA=build/somma
./build/somma

make compila SORGENTE=docs/normativa/vettori/doppio-prestito/somma-estremi.tale USCITA=build/prestiti
./build/prestiti

make compila SORGENTE=docs/normativa/vettori/nucleo-semantico/osservazioni-fase-calcolate-risultati-inoltrati.tale USCITA=build/composto
./build/composto

make compila SORGENTE=docs/normativa/vettori/nucleo-semantico/grafo-scalare-annidato.tale USCITA=build/scalare
./build/scalare

make compila SORGENTE=docs/normativa/vettori/memoria-posseduta/accesso-quarto.tale USCITA=build/memoria
./build/memoria

python3 strumenti/talec.py \
  docs/normativa/vettori/moduli/libreria.tale \
  docs/normativa/vettori/moduli/principale.tale \
  -o build/moduli
./build/moduli

python3 strumenti/talec.py \
  docs/normativa/vettori/moduli-multipli/libreria-firme-binarie.tale \
  docs/normativa/vettori/moduli-multipli/principale-somma.tale \
  --conserva-prodotti-modulari build/prodotti-modulari \
  -o build/moduli-multipli
./build/moduli-multipli

python3 strumenti/talec.py \
  docs/normativa/vettori/moduli-multipli/libreria-algebra.tale \
  docs/normativa/vettori/moduli-multipli/libreria-matematica-somma.tale \
  docs/normativa/vettori/moduli-multipli/principale-tre-moduli.tale \
  --conserva-prodotti-modulari build/prodotti-tre-moduli \
  -o build/tre-moduli
./build/tre-moduli

python3 strumenti/talec.py \
  docs/normativa/vettori/moduli-multipli/libreria-algebra.tale \
  docs/normativa/vettori/moduli-multipli/libreria-matematica-transitiva.tale \
  docs/normativa/vettori/moduli-multipli/libreria-calcolo-diamante.tale \
  docs/normativa/vettori/moduli-multipli/principale-diamante.tale \
  --conserva-prodotti-modulari build/prodotti-diamante \
  -o build/diamante
./build/diamante
```

Gli eseguibili terminano con stato `42`. Non esiste un'opzione `PROFILO`: il
coordinatore ospitante trasporta soltanto i byte, invoca la macchina Seed e
firma l'uscita; riconoscimento, lessico, sintassi, tipi, RI e generazione
restano negli stadi Seed. Le varianti numeriche sopravvivono temporaneamente
nel formato RIM1 per compatibilità, non nell'interfaccia del compilatore.

La spiegazione estesa e aggiornata è in
[`docs/progetto/STATO.md`](docs/progetto/STATO.md). Il profilo F2–F3km è
descritto in prosa in
[`docs/linguaggio/profilo-aritmetico.md`](docs/linguaggio/profilo-aritmetico.md).

## Come orientarsi

| Se vuoi capire… | Parti da… |
| --- | --- |
| che cosa vuole essere TALE | [`docs/progetto/README.md`](docs/progetto/README.md) |
| che cosa esiste davvero oggi | [`docs/progetto/STATO.md`](docs/progetto/STATO.md) |
| come sono disposti i componenti | [`docs/progetto/ARCHITETTURA.md`](docs/progetto/ARCHITETTURA.md) |
| quale linguaggio accetta oggi `talec` | [`docs/linguaggio/README.md`](docs/linguaggio/README.md) |
| quali decisioni sono vincolanti | [`NORMATIVA.md`](NORMATIVA.md) e [`docs/normativa/INDICE.md`](docs/normativa/INDICE.md) |
| come contribuire | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| come deve operare un agente | [`AGENTS.md`](AGENTS.md) |

## Struttura del deposito

| Percorso | Responsabilità |
| --- | --- |
| [`docs/progetto/`](docs/progetto/README.md) | Visione leggibile, architettura e stato del prodotto |
| [`docs/linguaggio/`](docs/linguaggio/README.md) | Guide informative al linguaggio e ai profili attuati |
| [`docs/normativa/`](docs/normativa/README.md) | Processo PNT, indice ufficiale, proposte e vettori normativi |
| [`src/bootstrap/`](src/bootstrap/LEGGIMI.md) | Nuclei macchina e specifiche della catena di avvio |
| [`src/seed/`](src/seed/LEGGIMI.md) | Sorgenti ufficiali in TALE-Seed e relativi artefatti seedbc |
| [`strumenti/`](strumenti/) | Oracoli, generatori e controlli di sviluppo; non sono il prodotto TALE |
| [`prove/`](prove/README.md) | Politica e materiali di prova |
| [`docs/agentic/`](docs/agentic/README.md) | Metodo operativo per agenti e automazioni |

La disposizione segue una regola semplice: la norma dice **che cosa deve
valere**; i sorgenti realizzano quella norma; le prove producono evidenze; le
guide spiegano il sistema senza acquisire autorità normativa.

## Verifiche locali

```bash
make docs-check
make agent-check
make verifica-onda-f-host
```

Le prove che eseguono direttamente binari Mach-O richiedono macOS su Apple
Silicon. Gli oracoli scritti in Python sono strumenti di confronto e diagnosi:
non sostituiscono `talec`, `taleas`, `taleld` o la macchina Seed ufficiale.

## Governo del progetto

Le decisioni osservabili su sintassi, semantica, tipi, formati e catena degli
strumenti passano attraverso le **Proposte Normative TALE (PNT)**. Solo una PNT
indicata come **Accettata** nell’indice ufficiale è vincolante nel proprio
ambito; una Bozza resta un’ipotesi, anche quando descrive una direzione
ragionevole o possiede già un prototipo.

Il corpo del documento fondativo non viene duplicato nelle guide. In caso di
contrasto, prevalgono la PNT-0001 e le PNT Accettate secondo le regole del
processo normativo.

## Licenza

TALE è distribuito con licenza [BSD 3-Clause](LICENSE), identificatore SPDX
`BSD-3-Clause`.
