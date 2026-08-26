---
pnt: 0376
titolo: "Produzione diretta del prodotto nominato"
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
  - 0373
  - 0375
grado: G2
---

# PNT-0376 — Produzione diretta del prodotto nominato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0376 |
| Titolo | Produzione diretta del prodotto nominato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0324, PNT-0365, PNT-0366, PNT-0373, PNT-0375 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta estende il percorso diretto di PNT-0375 al prodotto nominato
monouso di PNT-0373. Il frontend Seed condivide scanner, parser e costruzione
del documento centrale fra i profili monouso e riusato, producendo `T0Z1`
direttamente dal sorgente senza materializzare `T0A1`.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: il profilo sorgente e la semantica restano quelli di PNT-0373 |
| Proprietà del compilatore | Un secondo profilo composto usa il frontend centrale diretto e condiviso |
| Avvicinamento a `talec` in TALE | Riduce la dipendenza evolutiva dai formati storici senza duplicare il parser |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare `T0A1` per il caso monouso | Lascia un percorso più semplice dipendente dal formato storico; respinta |
| Duplicare integralmente il frontend diretto | Aumenta divergenza e dimensione del sorgente Seed; respinta |
| Eliminare la migrazione storica | Perde un oracolo utile alla radice verificabile del bootstrap; respinta |
| Generalizzare il frontend diretto ai due profili | Condivide grammatica e involucro T0Z1, mantenendo distinti i nodi centrali; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo

Il sorgente contiene una procedura nullaria senza effetti, un unico vettore
binario letterale nominato e un solo accesso statico totalizzato. Arità uno o
tre, indice calcolato, più legami o più usi restano fuori profilo.

### 5.2 Produzione diretta

Il frontend locale diretto riceve un discriminante interno `monouso` o
`riusato`. Entrambi condividono analisi della dichiarazione, risoluzione del
legame, lettura del vettore e costruzione del record `T0Z1`. Il profilo monouso
normalizza il legame nel nodo `accesso prodotto` da 41 byte già definito; il
profilo riusato conserva il legame da 95 byte di PNT-0374.

Il discriminante non appartiene alla sintassi TALE, a TALE-Seed o ai formati
binari: è una scelta interna dell'ingresso di prodotto.

### 5.3 Compatibilità

Non cambiano codici, tipi, diagnostiche, `T0Z1`, `RIG1`, TALO o ABI. La
migrazione `T0A1 → T0Z1` resta disponibile come oracolo e deve produrre gli
stessi byte del percorso diretto.

## 6. Proprietà

Il sorgente non è incorporato in `T0Z1`; il legame è risolto ed eliminato
prima della RI; determinismo, accesso totalizzato e tipo prodotto restano
invariati. Nessun nuovo costrutto viene aggiunto a TALE-Seed.

## 7. Verifica

Il vettore `vettori/aggregati/accesso-diretto.tale` attraversa:

```text
TALE → T0Z1 (76 byte) → RIG1 (80 byte)
     → TALO (292 byte) → Mach-O (20.480 byte) → uscita 42
```

La T0Z1 diretta coincide byte per byte con quella migrata dal T0A1 da 159
byte e con l'oracolo. Una variante con commento, spazi, nome del legame,
letterali e ripiego differenti prova che il frontend non incorpora il testo
canonico. Cinque forme fuori profilo sono rifiutate. L'artefatto Seed
transitorio misura 36.010 byte dopo le estensioni condivise fino a PNT-0385,
contro 64.196 del percorso migrato.

## 8. Rischi e interazioni

PNT-0324, PNT-0365/0366, PNT-0373 e PNT-0375 restano Bozze. La condivisione
del parser riduce la duplicazione, ma i due profili restano volutamente
ristretti e non autorizzano legami composti generali.

## 9. Evoluzione e compatibilità

Tutte le forme precedenti restano byte-identiche. PNT-0377 estende la
produzione diretta alla coppia incorporata di `T0D1`; un inizializzatore
composto calcolato richiede una proposta dedicata.

## 10. Profili

Una procedura nullaria, un vettore locale binario di letterali, un accesso
statico totalizzato e risultato `Intero`.

## 11. Domande aperte

1. Produzione diretta della coppia incorporata.
2. Inizializzatori composti calcolati.
3. Ritiro progressivo di `T0A1` dalla catena candidata generale.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0324, PNT-0365, PNT-0366, PNT-0373, PNT-0375 e
questa proposta (Bozze); `docs/agentic/policy-evidenze.md`.
