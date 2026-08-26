---
pnt: 0375
titolo: "Produzione diretta della TALE-0 centrale"
stato: Bozza
tipo: Standard
creata: 2026-08-17
aggiornata: 2026-08-17
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0324
  - 0365
  - 0366
  - 0374
grado: G2
---

# PNT-0375 — Produzione diretta della TALE-0 centrale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0375 |
| Titolo | Produzione diretta della TALE-0 centrale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0324, PNT-0365, PNT-0366, PNT-0374 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta aggiunge al prodotto `talec` in TALE-Seed un primo percorso che
produce direttamente `T0Z1` dal sorgente TALE. Il profilo ristretto del
prodotto locale riusato di PNT-0374 non materializza più un documento `T0A1`:
lo scanner e il parser costruiscono subito il legame composto centrale, poi la
catena esistente lo abbassa in `RIG1`.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: cambia la realizzazione del profilo PNT-0374, non la sua semantica |
| Proprietà del compilatore | Un frontend Seed può emettere direttamente la forma centrale risolta senza formato storico osservabile |
| Avvicinamento a `talec` in TALE | Rimuove un involucro transitorio e prova l'architettura sorgente → TALE-0 centrale richiesta al compilatore completo |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare sempre `T0A1` | Mantiene un confine storico non necessario nella catena candidata; respinta |
| Codificare il solo testo canonico | Non prova un frontend: nomi, spazi e letterali diventerebbero dati incorporati; respinta |
| Produrre direttamente `RIG1` | Salta il confine semantico tipizzato e risolto; respinta |
| Condividere scanner e parser, emettendo direttamente `T0Z1` | Mantiene una sola grammatica operativa senza documento storico; proposta |

## 5. Specifica / soluzione

### 5.1 Ingresso

Il profilo sorgente è quello di PNT-0374: una procedura nullaria, un solo
vettore binario letterale, due proiezioni statiche complementari e una somma.
Nomi di procedura e legame, spaziatura, commenti, letterali e ripieghi non sono
incorporati nell'implementazione.

### 5.2 Uscita e percorso

L'ingresso diretto restituisce il normale risultato Seed
`posizione, errore, dimensione, dati`; in caso di successo `dati` è un
documento `T0Z1` canonico. Scanner lessicale, lettura dei letterali e delle
espressioni sono condivisi con il frontend storico. Non sono costruiti
intestazione `T0A1`, copia del sorgente, record storico o relativa convalida.

La migrazione `T0A1 → T0Z1` resta disponibile come compatibilità e oracolo di
equivalenza, ma non appartiene al percorso candidato del dimostratore.

### 5.3 Formati

La proposta non aggiunge codici né modifica `T0Z1`, `RIG1`, TALO, ABI o
diagnostiche. Il documento diretto deve essere byte-identico a quello ottenuto
dalla migrazione per lo stesso sorgente.

## 6. Proprietà

La produzione è deterministica, non incorpora il sorgente e conserva tipo,
categoria, risoluzione del legame e singola costruzione del prodotto. Gli
ingressi fuori dal profilo sono rifiutati prima dell'emissione di `T0Z1`.
TALE-Seed non riceve nuovi costrutti linguistici.

## 7. Verifica

Il vettore `vettori/aggregati/riuso-binario.tale` attraversa:

```text
TALE → T0Z1 (130 byte) → RIG1 (95 byte)
     → TALO (316 byte) → Mach-O (20.480 byte) → uscita 42
```

La `T0Z1` diretta coincide byte per byte con la migrazione dal `T0A1` da 196
byte e con l'oracolo. Due varianti non canoniche del testo verificano nomi del
legame, spazi, commenti, letterali, ripieghi e ordine delle proiezioni. Cinque
forme fuori profilo sono rifiutate. La catena sulla macchina Seed produce
RIG1, TALO e Mach-O byte-identici agli oracoli ed esegue con uscita 42.

## 8. Rischi e interazioni

PNT-0324 e PNT-0365/0366/0374 restano Bozze. Il percorso diretto iniziale è
volutamente specializzato; non sostituisce ancora gli altri migratori storici
e non autorizza una seconda grammatica divergente. Le primitive condivise e il
confronto byte per byte impediscono che i due percorsi evolvano silenziosamente
con semantiche diverse.

## 9. Evoluzione e compatibilità

Tutte le forme precedenti restano byte-identiche. Il passo successivo utile è
estendere la produzione diretta a inizializzatori composti calcolati oppure a
un'altra classe semantica già rappresentabile in `T0Z1`, mantenendo le forme
storiche soltanto come radice verificabile del bootstrap.

PNT-0376 propone il primo riuso della struttura sintattica diretta per il
prodotto nominato monouso di PNT-0373, senza introdurre un secondo parser.

## 10. Profili

Una procedura nullaria senza effetti, un prodotto locale binario di letterali,
due accessi complementari e risultato `Intero`.

## 11. Domande aperte

1. Condivisione della struttura sintattica per procedure generali senza
   serializzazione storica.
2. Inizializzatori composti calcolati una sola volta.
3. Ritiro progressivo dei restanti formati storici dalla catena candidata.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0324, PNT-0365, PNT-0366, PNT-0374, PNT-0376 e
questa proposta (Bozze); `docs/agentic/policy-evidenze.md`.
