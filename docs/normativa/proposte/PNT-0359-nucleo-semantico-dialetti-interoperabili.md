---
pnt: 0359
titolo: "Nucleo semantico comune e dialetti interoperabili"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-16
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0013
grado: G1
---

# PNT-0359 — Nucleo semantico comune e dialetti interoperabili

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0359 |
| Titolo | Nucleo semantico comune e dialetti interoperabili |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0013 |
| Grado | G1 |
| Stato attuativo | Contratto architetturale proposto; nessun dialetto è ancora attuato o normato da questa Bozza |

## 2. Abstract

TALE è un solo linguaggio con un nucleo semantico comune, dialetti semantici e
profili di garanzia ortogonali. I dialetti iniziali sono funzionale puro,
imperativo controllato e di sistema; alta integrità, tempo reale e determinismo
sono profili che restringono uno o più dialetti. Un dialetto restringe o
abilita capacità ed effetti dichiarati; non crea una grammatica, un sistema di
tipi o una catena degli strumenti separati.
La proposta definisce identità, ordine delle capacità, confini di
interoperabilità e obblighi del compilatore, lasciando alle PNT semantiche
successive la sintassi concreta delle singole capacità.

## 3. Motivazione

Il documento fondativo prevede profili di integrità ed effetti espliciti, ma
non stabilisce come far crescere stili funzionali, imperativi e di sistema
senza produrre linguaggi concorrenti. Le PNT-0318…0358, tutte Bozze, hanno
attuato candidati isolati; non costituiscono da sole un'architettura dei
dialetti. Serve un contratto precedente alle nuove estensioni semantiche.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna immediata: diventa specificabile la composizione sicura fra programmi con capacità diverse |
| Nuova proprietà del compilatore | Ogni unità è verificata rispetto a un insieme dichiarato di capacità ed effetti |
| Avvicinamento a `talec` in TALE | Le parti pure, con stato, di memoria e ad alta integrità del compilatore possono essere separate senza ABI private |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Quattro linguaggi indipendenti | Duplica tipi, strumenti, formati e biblioteca; respinta |
| Un solo profilo che abilita tutto | Impedisce di provare purezza e assenza di effetti; respinta |
| Etichette soltanto documentali | Non sono verificabili né interoperabili; respinta |
| Nucleo comune con capacità controllate | Mantiene una sola identità e rende i confini controllabili; proposta |

## 5. Specifica / soluzione

### 5.1 Identità e nucleo comune

I dialetti condividono obbligatoriamente:

- lessico italiano canonico, sistema dei nomi e regole di visibilità;
- sistema dei tipi, identità nominale e rappresentazioni di dato;
- chiamate tipizzate, moduli, diagnostiche e metadati di provenienza;
- TALE-0, RI, ABI, TALO e collegamento della stessa catena ufficiale;
- semantica degli operatori e dei costrutti comuni, senza reinterpretazioni.

Una PNT successiva può aggiungere un costrutto al nucleo oppure a uno o più
dialetti. Non può assegnare significati diversi alla stessa forma comune.

### 5.2 Dialetti

| Dialetto | Capacità ammesse | Vincoli caratterizzanti |
| --- | --- | --- |
| Funzionale puro | valori immutabili, funzioni di ordine superiore, chiusure, tipi di dato algebrici, corrispondenza di forme, ricorsione disciplinata | trasparenza referenziale; nessun effetto nascosto; valutazione e terminazione dichiarate dal profilo |
| Imperativo controllato | stato locale, selezione e iterazione strutturate, effetti espliciti | inizializzazione obbligatoria; niente salti non strutturati; mutazione confinata e visibile nel tipo d'effetto |
| Di sistema | proprietà, prestiti, viste, regioni, ingresso/uscita e primitive di piattaforma normate | assenza di alias illeciti; durate verificate; operazioni pericolose isolate e dichiarate |
| Profili di garanzia | alta integrità, tempo reale, determinismo e altri contratti normati | restringono uno o più dialetti senza crearne combinazioni nominali distinte |

Un profilo di garanzia è un restringimento verificabile, non un insieme
automaticamente più potente. Il dialetto di sistema non autorizza primitive
non normate né comportamento indefinito. Dialetto e profilo sono dimensioni
distinte del giudizio di conformità.

### 5.3 Capacità, autorità ed effetti

Ogni unità di compilazione dichiara un dialetto e il compilatore ne deriva un
insieme canonico di capacità e autorità. Ogni funzione o procedura espone nel
proprio tipo gli effetti osservabili. L'insieme vuoto rappresenta un calcolo
puro.

I dialetti non formano una gerarchia lineare di potenza. Sono profili
semantici: il funzionale puro vieta autorità osservabili; l'imperativo
controllato ammette stato esplicito e circoscritto; il dialetto di sistema
aggiunge autorità nominate sulla piattaforma. L'alta integrità interseca gli
altri profili e ne rimuove capacità secondo un contratto nominato.

Purezza, capacità e autorità appartengono al giudizio di tipo. Un contesto può
concedere autorità aggiuntive, ma non può cancellare dal tipo gli effetti di un
calcolo. Una PNT successiva deve definirne la codifica canonica prima che gli
insiemi entrino in TALE-0, RI o ABI.

### 5.4 Interoperabilità

La dichiarazione del dialetto appartiene almeno al modulo o all'unità di
compilazione. Regioni più fini potranno essere introdotte soltanto quando
possiedano confini lessicali e giudizi di tipo verificabili; non sono ammesse
modalità globali implicite.

Una chiamata fra unità di dialetti diversi è valida soltanto quando:

1. i tipi pubblici hanno identità e rappresentazione comuni;
2. il chiamante ammette tutte le capacità richieste dal chiamato;
3. gli effetti del chiamato sono inclusi in quelli consentiti dal contesto;
4. proprietà, prestiti e durate restano verificabili oltre il confine;
5. eventuali conversioni sono esplicite, tipizzate e rappresentate in TALE-0;
6. l'interfaccia serializzata conserva dialetto, capacità, effetti e profilo
   d'integrità necessari alla validazione separata.

Il codice puro non può chiamare direttamente codice con effetti. Può ricevere
una descrizione immutabile dell'operazione o essere invocato da un contesto
effettuale. Un adattatore non cancella effetti né amplia durate.

### 5.5 Obblighi del compilatore

La parte anteriore deve separare analisi sintattica, risoluzione dei nomi,
controllo dei tipi, inferenza/verifica degli effetti e produzione TALE-0. La
parte posteriore riceve una RI già validata e non ricostruisce implicitamente
il dialetto dal codice macchina. Ogni confine serializzato deve essere
deterministico, autoidentificante e validabile prima dell'uso.

L'albero sintattico astratto (AST), TALE-0 e RI restano forme distinte: l'AST
conserva il sorgente, TALE-0 il significato tipato e la RI il flusso e i valori
necessari alla piattaforma.

## 6. Proprietà

### 6.1 Garantite se la proposta viene accettata

- una sola identità di linguaggio e una sola catena ufficiale;
- purezza verificabile e divieto di effetti nascosti;
- interoperabilità monotona rispetto a capacità ed effetti;
- impossibilità di usare «alta integrità» come semplice etichetta;
- separazione esplicita fra AST, TALE-0 e RI.

### 6.2 Non garantite

La proposta non introduce sintassi di dichiarazione del dialetto, chiusure,
tipi di dato algebrici, corrispondenza di forme, mutabilità, ricorsione,
effetti concreti o nuove codifiche. Non promuove PNT-0316…0358 e non modifica
il canone Accettato.

## 7. Verifica

Prima dell'Accettazione devono esistere:

1. esempi tipati di chiamata ammessa e rifiutata per ogni confine adiacente;
2. una matrice di capacità ed effetti con ordinamento deterministico;
3. vettori negativi per effetto nascosto, capacità mancante, prestito in fuga
   e profilo d'integrità incompatibile;
4. una codifica proposta per i metadati di interfaccia, senza modificare TALI
   o altri formati finché la relativa PNT non è approvata;
5. prove che le forme Accettate esistenti non cambino byte.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Dialetti trattati come prodotti separati | Tipi, formati e catena sono comuni per definizione |
| Gerarchia troppo rigida | Capacità esplicite; alta integrità modellata come intersezione |
| Etichette senza controllo | Metadati convalidati separatamente prima del collegamento |
| Effetti cancellati da adattatori | Inclusione degli effetti obbligatoria e verificata |
| Promozione implicita delle Bozze esistenti | Stato normativo invariato e dipendenze future esplicite |

## 9. Evoluzione e compatibilità

La proposta è architetturale e additiva. La sequenza normativa privilegia il
calcolo funzionale puro minimo prima di mutazione e cicli imperativi, anche se
i candidati storici relativi a queste capacità restano disponibili come
esperimenti. Le PNT successive devono indicare il
dialetto minimo che abilita ogni nuova capacità e l'effetto pubblico prodotto.
I formati Accettati non cambiano senza una proposta dedicata. I candidati
PNT-0318…0358 possono essere riallineati o consolidati, ma non acquistano
autorità per dipendenza retroattiva.

Il primo incremento semantico previsto dopo questa proposta è un calcolo
funzionale intero ricorsivo disciplinato: controllo condizionale non stretto,
sottrazione controllata e chiamata ricorsiva con argomento staticamente
decrescente. Il dimostratore obbligatorio è `fibonacci(10) = 55` lungo
TALE → TALE-0 → RI → AArch64 → TALO → Mach-O, senza precalcolo ospitante.

## 10. Profili

La proposta descrive l'architettura comune dei profili futuri. Finché resta
Bozza, nessun sorgente può dichiararsi conforme a questi dialetti e i profili
Accettati F2–F3km restano invariati.

## 11. Domande aperte

1. Sintassi canonica della dichiarazione di dialetto a livello di modulo.
2. Forma minima delle righe di effetti e delle capacità nelle interfacce.
3. Relazione precisa fra ricorsione disciplinata, terminazione e profili ad
   alta integrità.
4. Quali PNT-0318…0358 consolidare prima dell'Accettazione di questa proposta.

## 12. Riferimenti

PNT-0001 §§16–30, 40–42, 48–52; PNT-0005; PNT-0013; PNT-0316…0358
(Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/agentic/policy-evidenze.md`.
