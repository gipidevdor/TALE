---
pnt: 0378
titolo: "Componenti calcolate del prodotto locale"
stato: Bozza
tipo: Standard
creata: 2026-08-17
aggiornata: 2026-08-25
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
  - 0367
  - 0369
  - 0373
  - 0376
grado: G2
---

# PNT-0378 — Componenti calcolate del prodotto locale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0378 |
| Titolo | Componenti calcolate del prodotto locale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0324, PNT-0365, PNT-0366, PNT-0367, PNT-0369, PNT-0373, PNT-0376 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta estende il prodotto locale nominato monouso di PNT-0373: le due
componenti del vettore possono essere espressioni aritmetiche pure su letterali
`Intero`, anziché soli letterali. Il frontend Seed produce direttamente la
`T0Z1` risolta; non introduce un nuovo contenitore storico e non amplia
TALE-Seed.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Prodotti locali binari i cui valori nascono da calcoli aritmetici puri |
| Proprietà del compilatore | Conserva ed abbassa ricorsivamente le espressioni che formano un prodotto |
| Avvicinamento a `talec` in TALE | Sostituisce la codifica compatta di costanti con la prima costruzione composta da valori calcolati |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Calcolare le componenti nell'oracolo e serializzare due costanti | Perde struttura e ordine di valutazione prima della RI; respinta |
| Estendere il descrittore storico `T0A1` | Fa crescere un formato transitorio già relegato a oracolo; respinta |
| Ammettere subito nomi, chiamate ed effetti | Richiede regole di ambiente e valutazione più ampie del necessario; rinviata |
| Costruire direttamente i due nodi centrali | Riusa T0Z1/RIG1 esistenti e rende osservabile il calcolo; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il sorgente contiene una procedura `principale` nullaria senza effetti, un solo
legame locale `Vettore`, un inizializzatore `vettore(e0, e1)` e un unico accesso
statico totalizzato al legame. `e0` ed `e1` sono espressioni pure formate da
letterali `Intero`, parentesi e operatori `più`, `meno`, `per`.

Il profilo non ammette nomi o chiamate nelle componenti, arità diversa da due,
altri legami, riuso del prodotto, indice diverso da zero o uno, indice calcolato
o ripiego calcolato.

### 5.2 Semantica

Le componenti sono valutate esattamente una volta, in ordine sorgente da
sinistra a destra, prima della formazione del prodotto. L'accesso conserva la
semantica totalizzata già definita: seleziona la componente indicata oppure il
ripiego.

### 5.3 Produzione diretta

Il frontend condivide testata, scanner, parser di espressione e involucro T0Z1
con PNT-0376. Ogni componente è verificata come espressione postfix pura e
convertita ricorsivamente in un nodo centrale `Intero`. Il prodotto e l'accesso
sono poi costruiti direttamente in T0Z1, senza materializzare `T0A1` o una copia
del sorgente.

### 5.4 Compatibilità

Non cambiano codici di nodo, tipi, `T0Z1`, `RIG1`, TALO, ABI o sintassi
TALE-Seed. I vettori letterali e i tre percorsi diretti precedenti restano
invariati. PNT-0324 e questa proposta restano Bozze e non modificano il canone
Accettato.

## 6. Proprietà

La T0Z1 conserva entrambi gli alberi aritmetici, il prodotto, l'indice e il
ripiego; non incorpora il sorgente. La RIG1 valuta le componenti in ordine,
costruisce il prodotto una volta e ne proietta una componente. Gli ingressi
fuori profilo sono rifiutati prima dell'emissione centrale. La parte posteriore
usa tutte le sedici celle indirizzabili dal profilo di frame: la cella di indice
quindici è valida, mentre una diciassettesima cella resta un errore di risorsa.

## 7. Verifica

Il vettore `vettori/aggregati/calcolo-binario.tale` attraversa:

```text
TALE → T0Z1 (108 byte) → RIG1 (108 byte)
     → TALO (340 byte) → Mach-O (20.480 byte) → uscita 42
```

La T0Z1 coincide con l'oracolo semantico e conserva i due calcoli; la RIG1
contiene, nell'ordine, due costanti e una somma, due costanti e una
moltiplicazione, una costruzione, una proiezione e il ritorno. Il seedbc
transitorio del frontend misura 43.014 byte dopo le estensioni condivise fino a
PNT-0385. Una variante con sottrazione,
spazi e commento è accettata; cinque forme fuori profilo e l'assenza di
`principale` sono rifiutate. T0Z1, RIG1, TALO e Mach-O sono byte-identici agli
oracoli e l'esecuzione nativa sulla macchina Seed termina con 42.

## 8. Rischi e interazioni

PNT-0324, PNT-0365/0366/0367/0369, PNT-0373/0376 e questa proposta restano
Bozze. Gli altri percorsi aggregati dell'oracolo ospitante mantengono i propri
limiti; l'estensione candidata riguarda il confine centrale diretto, non una
generalizzazione implicita di ogni backend storico.

## 9. Evoluzione e compatibilità

PNT-0379 introduce componenti che leggono un solo legame intero precedente.
PNT-0380 compone due legami scalari dipendenti. Un incremento successivo può combinare
componenti calcolate e riuso del prodotto, con una proposta dedicata che
definisca ambienti e ordine osservabile.

## 10. Profili

Una procedura nullaria, un vettore binario locale, due espressioni aritmetiche
pure su letterali, un accesso monouso statico, ripiego letterale e risultato
`Intero`.

## 11. Domande aperte

1. Più legami interi dipendenti nelle componenti.
2. Chiamate pure e relativo ordine osservabile.
3. Riuso di un prodotto con componenti calcolate.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0324, PNT-0365, PNT-0366, PNT-0367, PNT-0369,
PNT-0373, PNT-0376 e questa proposta (Bozze);
`docs/agentic/policy-evidenze.md`.
