---
pnt: 0377
titolo: "Produzione diretta della coppia incorporata"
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
  - 0323
  - 0365
  - 0366
  - 0371
  - 0372
  - 0376
grado: G2
---

# PNT-0377 — Produzione diretta della coppia incorporata

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0377 |
| Titolo | Produzione diretta della coppia incorporata |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0323, PNT-0365, PNT-0366, PNT-0371, PNT-0372, PNT-0376 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta produce direttamente `T0Z1` dal profilo di coppia incorporata di
PNT-0371, senza materializzare il contenitore storico `T0D1` usato da
PNT-0372. La lettura della testata di procedura è condivisa con i frontend
diretti dei prodotti locali; il migratore storico resta un oracolo
byte-identico della radice di bootstrap.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: resta il profilo statico di PNT-0371 |
| Proprietà del compilatore | Tutti i prodotti composti coperti dalla dorsale candidata entrano direttamente nella TALE-0 centrale |
| Avvicinamento a `talec` in TALE | Rimuove l'ultimo formato storico dal percorso candidato dei prodotti e condivide un ingresso strutturale più generale |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare `T0D1` nel percorso candidato | Mantiene una serializzazione intermedia non necessaria; respinta |
| Incorporare direttamente RIG1 | Salta il confine semantico T0Z1 e la relativa verifica; respinta |
| Duplicare l'intera lettura della procedura | Aumenta deriva e dimensione del prodotto Seed; respinta |
| Condividere testata, parser di espressione e involucro T0Z1 | Elimina T0D1 conservando i confini e l'oracolo storico; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo

Il sorgente contiene una procedura nullaria senza effetti che restituisce
direttamente `elemento(coppia(a, b), indice, ripiego)`, con quattro letterali
`Intero` e indice zero o uno. Non sono ammessi legami locali, indice calcolato,
indice fuori dominio o ripiego calcolato.

### 5.2 Produzione diretta

La parte anteriore condivide con PNT-0376 la lettura lessicale della testata di
procedura e con il frontend storico il parser dell'espressione. Convalida la
forma postfix ristretta e costruisce direttamente il nodo T0Z1
`accesso_totalizzato(prodotto(...), indice, ripiego)` da 41 byte.

Non sono costruiti intestazione `T0D1`, copia del sorgente o record storico.
La migrazione `T0D1 → T0Z1` resta disponibile e deve produrre gli stessi byte.

### 5.3 Compatibilità

Non cambiano codici, tipi, categorie, diagnostiche, `T0Z1`, `RIG1`, TALO o
ABI. Il nuovo ingresso è interno al prodotto Seed e non aggiunge sintassi a
TALE o TALE-Seed.

## 6. Proprietà

Il sorgente non è incorporato in T0Z1; prodotto, indice e ripiego sono
conservati fino alla specializzazione RIG1; determinismo, totalizzazione e
tipo restano invariati. Gli ingressi fuori profilo sono rifiutati prima
dell'emissione centrale.

## 7. Verifica

Il vettore `vettori/dati/secondo.tale` attraversa:

```text
TALE → T0Z1 (76 byte) → RIG1 (80 byte)
     → TALO (292 byte) → Mach-O (20.480 byte) → uscita 42
```

La T0Z1 diretta coincide byte per byte con quella migrata dal T0D1 da 119
byte e con l'oracolo. Una variante non canonica verifica commenti, spazi e
letterali differenti. Le tre forme fuori profilo di PNT-0371 sono rifiutate
anche dall'ingresso diretto; l'assenza della procedura `principale` è rifiutata
da tutti e tre gli ingressi diretti condivisi. L'artefatto Seed transitorio
misura 33.661 byte dopo le estensioni condivise fino a PNT-0385, contro 64.080
del percorso migrato.

## 8. Rischi e interazioni

PNT-0323, PNT-0365/0366, PNT-0371/0372 e PNT-0376 restano Bozze. La
produzione diretta non generalizza l'accesso totalizzato dinamico e non ritira
il formato storico dagli strumenti di compatibilità.

## 9. Evoluzione e compatibilità

Tutte le forme centrali precedenti restano byte-identiche. PNT-0378 introduce
separatamente un inizializzatore composto calcolato senza modificare questo
profilo; gli artefatti Seed transitori possono crescere quando riusano lo
stesso frontend o abbassatore.

## 10. Profili

Una procedura nullaria, una coppia incorporata di due letterali, indice
statico zero o uno, ripiego letterale e risultato `Intero`.

## 11. Domande aperte

1. Accesso totalizzato dinamico nella RI generale.
2. Componenti calcolate che leggono legami interi.
3. Ritiro progressivo dei contenitori storici dalla catena candidata generale.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0323, PNT-0365, PNT-0366, PNT-0371, PNT-0372,
PNT-0376 e questa proposta (Bozze); `docs/agentic/policy-evidenze.md`.
