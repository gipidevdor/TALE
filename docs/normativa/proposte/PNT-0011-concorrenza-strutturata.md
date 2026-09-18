---
pnt: 0011
titolo: "Concorrenza strutturata di compiti con determinismo osservabile"
stato: Bozza
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
---

# PNT-0011 — Concorrenza strutturata di compiti con determinismo osservabile

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0011 |
| Titolo | Concorrenza strutturata di compiti con determinismo osservabile |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001 |
| Nota | Rinumerata da bozza già etichettata 0007: il numero 0007 è PNT-0007 (VM seedbc, Accettata). |

## 2. Abstract

Questa proposta avvia la chiusura della questione aperta «modello della
concorrenza» (PNT-0001 §50.15), nel rispetto dei vincoli già normati in
PNT-0001 §38 e §20. Fissa, per la versione 1 del sottoinsieme sicuro, un
modello di **concorrenza strutturata di compiti**: unità di lavoro organizzate
in albero, comunicazione solo per messaggi o valori trasferiti, assenza di
memoria condivisa mutabile, fili grezzi, mutex e atomiche. Nel sottoinsieme
sicuro impone **determinismo osservabile** obbligatorio: stesso programma e
stessi input dichiarati producono la stessa storia osservabile. Il
parallelismo di dati resta fuori ambito e sarà oggetto di PNT successiva.
Questa PNT è in stato **Bozza** e non eleva ancora il modello a canone.

## 3. Motivazione

### 3.1 Problema

PNT-0001 §38 impone che la concorrenza non sia automatica, che si distinguano
i concetti (fili, attività, attori, canali, …) e che il sottoinsieme sicuro
impedisca le corse; vieta inoltre di confondere memoria, corse, determinismo,
stallo e tempo. PNT-0001 §20 richiede che restino possibili programmi senza
concorrenza. La questione §50.15 («modello della concorrenza») resta aperta:
manca una scelta normativa su quale unità primaria adottare, come strutturare
avvio e giunzione, e quale garanzia di determinismo esigere oltre all’assenza
di corse.

Senza questa PNT, implementazioni o dialetti potrebbero introdurre fili
grezzi, scheduling non riprodibile o parallelismo implicito, in contrasto con
esplicitezza, determinismo e assenza di comportamento nascosto (PNT-0001 §3).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Il modello di concorrenza appartiene al **linguaggio** e alla semantica del
sottoinsieme sicuro (PNT-0001 §38), non a una convenzione di libreria esterna
né a un singolo progetto applicativo. Condiziona tipizzazione degli effetti,
diagnostiche del compilatore e, in seguito, runtime e profili. Non chiude il
§50.9 (proprietà e prestiti): lo cita come dipendenza aperta per le regole di
possesso sui messaggi.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Lascia §50.15 aperta senza direzione; rischia modelli incompatibili. |
| Fili + esclusione reciproca (mutex) | Alto sforzo utente; corse e non-determinismo facili; viola lo spirito del sottoinsieme sicuro. |
| Canali in stile Go con memoria condivisa ammessa | Mescola messaggi e stato condiviso; non garantisce assenza di corse né storia fissa. |
| Attori con scheduling non deterministico (stile Erlang/Akka) | Utile per distribuzione, ma non fornisce storia osservabile riproducibile obbligatoria. |
| Introduzione automatica di parallelismo dal compilatore | Vietata da PNT-0001 §38; comportamento nascosto. |
| Parallelismo di dati / SIMD / mappe parallele in questa PNT | Ambito distinto; rimandato a PNT successiva (scelta v1: solo compiti). |
| Solo assenza di corse, senza determinismo osservabile | Insufficiente rispetto alla garanzia forte scelta per il sottoinsieme sicuro v1. |

## 5. Specifica / soluzione

### 5.1 Ambito e stato

1. Questa PNT specifica il **modello normativo v1** della concorrenza per il
   sottoinsieme sicuro di TALE, in stato **Bozza**.
2. Non riscrive né duplica il corpo di PNT-0001: i vincoli di §38 e §20 restano
   canone; questa proposta li precisa.
3. Chiude in bozza la direzione di §50.15 per i **compiti strutturati**; non
   chiude altre voci del §50.
4. Seed v1 resta **senza concorrenza** (PNT-0006 §5.1). Questa PNT non impone
   concorrenza nel Seed né nel primo traguardo Mach-O 42.

### 5.2 Unità primaria: compito

Termine ufficiale (lessico chiuso, da integrare nella PNT lessicale quando
disponibile): **compito**.

Nota informativa (non normativa sul lessico): corrisponde all’idea di *task* /
*structured concurrency task* in letteratura inglese; non equivale a «filo di
esecuzione» del sistema operativo.

Un **compito** è un’unità di lavoro con:

* ambito di vita delimitato;
* avvio esplicito;
* comunicazione solo per messaggi o valori trasferiti;
* terminazione osservabile rispetto al genitore.

Nel modello v1 i termini «attività» e «attore» di PNT-0001 §38 non sono unità
primarie distinte: il compito strutturato è l’unica unità di concorrenza del
sottoinsieme sicuro v1. Eventuali raffinamenti (attori distribuiti, fili OS)
richiedono PNT successive.

### 5.3 Albero di compiti e giunzione strutturata

I compiti formano un **albero**:

1. Esiste un **ambito radice** (di norma il programma o un ambito di modulo /
   blocco che opta esplicitamente per la concorrenza).
2. Un compito genitore può avviare zero o più **compiti figli**.
3. Il genitore **non termina** prima della **giunzione** di tutti i figli
   (attesa strutturata di completamento o fallimento normato).
4. È vietata la **fuga** di un compito fuori dall’albero (riferimento a compito
   figlio che sopravvive al genitore senza giunzione).

Flusso normativo (modello mentale):

```text
ingresso dichiarato
        │
        ▼
  ambito radice
     ├── compito figlio A ──┐
     └── compito figlio B ──┼──► giunzione strutturata
                            │
                            ▼
              storia osservabile deterministica
```

### 5.4 Comunicazione e possesso

Nel sottoinsieme sicuro v1:

1. **Vietati:** fili grezzi, mutex, atomiche su memoria condivisa, memoria
   condivisa mutabile tra compiti.
2. **Ammessi:** messaggi e valori trasferiti tramite **canali** o **caselle**
   tipizzate (superficie lessicale provvisoria; vedi §5.7).
3. Le regole di **possesso** dei valori trasferiti si allineano al futuro
   modello di proprietà e prestiti (PNT-0001 §50.9, ancora aperta): questa PNT
   non chiude §50.9; richiede solo che il trasferimento sia esplicito e che la
   condivisione mutabile sia rifiutata staticamente nel sottoinsieme sicuro.

### 5.5 Determinismo osservabile (obbligo nel sottoinsieme sicuro)

Definizioni normative:

1. **Storia osservabile:** sequenza degli effetti dichiarati prodotti dal
   programma — in particolare I/O dichiarato, messaggi in uscita e risultato
   del programma — nell’ordine di **commit normativo** fissato dallo scheduler
   e dalle regole di giunzione.
2. **Determinismo osservabile:** a parità di programma e di **input
   dichiarati**, la storia osservabile è unica e riproducibile.
3. **Scheduler normativo v1:** ordinamento deterministico dei compiti pronti.
   Regola di default (finché non raffinata da PNT successiva):
   * all’interno di un ambito, i compiti pronti sono serviti in **ordine di
     dichiarazione** (coda FIFO per ambito);
   * priorità diverse sono ammesse solo se **esplicite** nel programma e
     totalizzate da una regola documentata.
4. **Divieto** di fonti di non-determinismo silenziose nel sottoinsieme sicuro:
   race sullo scheduling, generatori pseudocasuali non seminati da input
   dichiarato, orologi o entropia usati come input non dichiarati.

L’assenza di corse è necessaria ma **non sufficiente**: il sottoinsieme sicuro
v1 esige anche la storia osservabile deterministica.

### 5.6 Opt-in e programmi sequenziali

1. Il profilo **senza concorrenza** resta il default (PNT-0001 §20).
2. La concorrenza è **opt-in** per ambito o modulo: senza dichiarazione
   esplicita, il programma è sequenziale.
3. Un programma sequenziale valido resta valido e semanticamente invariato
   rispetto all’introduzione di questa PNT.

### 5.7 Superficie sintattica (provvisoria)

Finché non esiste PNT dedicata a lessico/grammatica della concorrenza, le
forme seguenti sono **bozza di superficie** in italiano tecnico, marcate come
*provvisorie* (non congelate):

| Intento | Forma indicativa (provvisoria) |
| --- | --- |
| Dichiarare ambito concorrente | `ambito concorrente … .` |
| Avviare un compito | `avvia compito Nome con … .` |
| Attesa / giunzione | `attendi compiti .` / giunzione implicita a fine ambito |
| Invio messaggio | `invia valore a Canale .` |
| Ricezione | `ricevi da Canale in Nome .` |

Il compilatore **non inventa** parallelismo: diagnostica e rifiuta
concorrenza implicita, condivisione mutabile, fuga di compiti, assenza di
giunzione. «Propositivo» significa messaggi di guida e forme consigliate, non
avvio automatico di compiti.

### 5.8 Ruolo del compilatore

Nel sottoinsieme sicuro v1 il compilatore deve:

1. rifiutare concorrenza non dichiarata;
2. rifiutare memoria condivisa mutabile tra compiti;
3. rifiutare fuga di compiti fuori dall’albero;
4. rifiutare assenza di giunzione strutturata;
5. produrre (o presupporre) uno scheduling conforme allo scheduler normativo
   quanto alla storia osservabile.

L’implementazione runtime completa non è oggetto di questa PNT (solo
requisiti sul modello).

## 6. Proprietà

### 6.1 Proprietà garantite

Nel sottoinsieme sicuro v1, quando questa PNT sarà Accettata:

1. La concorrenza non è introdotta automaticamente (allineamento a PNT-0001 §38).
2. I programmi senza concorrenza restano esprimibili e sono il default
   (allineamento a PNT-0001 §20).
3. Nessuna corsa su dati tra compiti (comunicazione solo per trasferimento).
4. **Determinismo osservabile:** stesso programma + stessi input dichiarati →
   stessa storia osservabile.
5. Vita dei compiti a albero con giunzione obbligatoria (niente fuga).
6. Diagnostiche statiche contro gli anti-pattern del §5.8.

### 6.2 Proprietà non garantite

1. **Parallelismo di dati**, SIMD, mappe parallele, vettorizzazione automatica
   — fuori ambito; PNT successiva.
2. **Tempo reale** soft o hard — resta PNT-0001 §39; questa PNT non promette
   limiti temporali né assenza di stallo in generale.
3. API di **fili OS**, GCD, libdispatch o equivalenti — non fanno parte del
   modello linguistico v1.
4. **Implementazione runtime completa** (scheduler macchina, pool di fili,
   bilanciamento) — solo requisiti sul modello; Seed v1 senza concorrenza
   (PNT-0006).
5. Chiusura di PNT-0001 §50.9 (prestiti) o di altre voci del §50 oltre la
   direzione su §50.15 per i compiti.
6. Fairness debole oltre quanto implicato dallo scheduler normativo v1;
   assenza generale di stallo o di attesa infinita.

## 7. Verifica

1. **Vettori golden documentali** sotto `docs/normativa/vettori/` (o
   sotto-cartella dedicata, da istituire quando la PNT passerà In discussione /
   Accettata), che fissino almeno:
   * stesso input dichiarato → stessa storia osservabile;
   * rifiuto di programmi con fuga di compito o corsa / condivisione mutabile;
   * programma sequenziale invariato (nessuna concorrenza implicita).
2. **Checklist di revisione** secondo PNT-0001 §51 e PNT-0000: problema,
   alternative, proprietà garantite/non garantite, profili, rischi.
3. Finché lo stato è **Bozza**, i vettori non sono obbligatori in CI; la
   conformità si giudica sulla completezza normativa del testo.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Superficie sintattica prematura congelata | Marcata *provvisoria* in §5.7; lessico chiuso in PNT dedicata. |
| Conflitto con §50.9 (prestiti) | Citata come dipendenza aperta; nessuna regola di prestito chiusa qui. |
| Pressione ad aggiungere fili OS «per prestazioni» | Vietati nel sottoinsieme sicuro v1; eventuale profilo distinto richiede PNT. |
| Confusione Seed / TALE completo | PNT-0006 resta senza concorrenza; questa PNT non altera Seed v1. |
| Over-spec dello scheduler | Regola FIFO/ordine di dichiarazione come default minimo e documentato. |
| Interazione con §39 (tempo reale) | Esplicitamente fuori garanzia (§6.2); il profilo tempo reale potrà restringere ulteriormente. |

## 9. Evoluzione e compatibilità

1. Stato attuale: **Bozza**. Accettazione solo tramite processo PNT-0000
   (Bozza → In discussione → Accettata).
2. Dopo Accettata, raffinamenti dello scheduler, della superficie lessicale o
   del parallelismo di dati avvengono con **nuove PNT** (o revisione esplicita
   di questa), non con modifiche silenziose.
3. I programmi sequenziali esistenti (e il percorso Seed → exit42) non devono
   regressare.
4. Un’eventuale sostituzione del modello richiede PNT con `sostituisce: 0007`.

## 10. Profili

Ipotesi minima finché i profili non sono stabilizzati oltre PNT-0001:

| Profilo / sottoinsieme | Ruolo di questa PNT |
| --- | --- |
| Senza concorrenza (default) | Obbligatorio come default; concorrenza assente. |
| Sottoinsieme sicuro con concorrenza opt-in | Questa PNT (quando Accettata) è **obbligatoria**. |
| Seed v1 (PNT-0006) | **Non applicabile** — concorrenza fuori ambito Seed. |
| Tempo reale / alta integrità (orientamento §39) | Potrà **restringere** ulteriormente; non allenta determinismo né albero. |
| Eventuale profilo «fili OS / interoperabilità» | Fuori v1; richiede PNT dedicata. |

## 11. Domande aperte

1. Forma lessicale definitiva di ambito, avvio, giunzione e canali (dipende da
   PNT lessico/grammatica).
2. Dettaglio delle caselle tipizzate rispetto ai canali (una sola primitiva o
   due).
3. Interazione fine con il modello di prestiti (§50.9) sui buffer trasferiti.
4. Se lo scheduler normativo v1 debba ammettere priorità esplicite già in
   prima Accettata o solo FIFO per ambito.
5. Collocazione esatta dei vettori golden (cartella dedicata sotto
   `docs/normativa/vettori/`).
6. Numero e titolo della PNT futura sul parallelismo di dati.

## 12. Riferimenti

* PNT-0000 — Processo delle Proposte Normative TALE.
* PNT-0001 — Documento fondativo: §3 (principi), §20 (programmi senza
  concorrenza), §38 (concorrenza), §39 (tempo reale), §50.9 (prestiti,
  aperta), §50.15 (modello della concorrenza, aperta), §51 (metodo).
* PNT-0006 — TALE-Seed: Seed v1 senza concorrenza.
* Letteratura di contesto (informativa, non normativa): structured concurrency
  (es. nursery/ambito con giunzione); modelli a messaggi senza memoria
  condivisa mutabile.
