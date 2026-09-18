---
pnt: 0374
titolo: "Riuso del prodotto locale nei confini centrali"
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
  - 0319
  - 0324
  - 0365
  - 0366
  - 0369
  - 0373
grado: G2
---

# PNT-0374 — Riuso del prodotto locale nei confini centrali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0374 |
| Titolo | Riuso del prodotto locale nei confini centrali |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0373 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta conserva nella TALE-0 centrale un legame per un prodotto locale
usato due volte. Il vettore binario letterale di PNT-0324 attraversa `T0A1`,
diventa un solo prodotto legato in `T0Z1` e viene abbassato in RIG1 con una
sola `forma_prodotto`, due `componente_prodotto` e una somma.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che riusano entrambe le componenti di un prodotto immutabile |
| Proprietà del compilatore | Un legame composto resta condiviso attraverso il confine centrale e non duplica la costruzione nella RI |
| Avvicinamento a `talec` in TALE | Tabelle e risultati strutturati possono alimentare più trasformazioni mantenendo una sola definizione |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Duplicare il prodotto dentro ogni accesso | Preserva il risultato del caso letterale ma perde condivisione e non scala a inizializzatori calcolati; respinta |
| Saltare T0Z1 e produrre direttamente RIG1 | Nasconde risoluzione e tipo composto; respinta |
| Introdurre legami generali di ogni tipo | Estensione più ampia del dimostratore necessario; rinviata |
| Aggiungere un legame composto ristretto | Rende osservabile la condivisione con due nuovi codici circoscritti; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il profilo ammette una procedura nullaria senza effetti con un solo legame:

```text
sia Nome : Vettore = vettore(Letterale, Letterale) .
restituisce elemento(Nome, I0, Ripiego) più elemento(Nome, I1, Ripiego) .
```

`I0` e `I1` sono i letterali zero e uno, in qualunque ordine. Ogni accesso usa
un ripiego letterale. Restano fuori vettori di altra arità, indici ripetuti o
calcolati, più di due usi, più legami, annidamento e trasferimento del composto.

### 5.2 Codifica T0Z1

Il sistema dei tipi resta invariato: `3` significa
`Prodotto[Intero,Intero]`. Sono aggiunte due forme:

| Codice | Forma | Carico |
| --- | --- | --- |
| 18 | `legame` | tipo risultato `1`, tipo legato `3`, indice locale `u8`, inizializzatore e corpo dimensionati `u32` |
| 19 | `riferimento locale` | tipo `3`, categoria locale `2`, indice `u8` |

Nel profilo iniziale l’indice è zero, l’inizializzatore è un prodotto binario
di letterali e il corpo è la somma di due accessi totalizzati complementari.
Il riferimento è valido soltanto nel corpo del proprio legame.

### 5.3 Abbassamento RIG1

L’abbassatore emette, nell’ordine: due costanti, una `forma_prodotto`, due
`componente_prodotto`, una `somma` e `restituisci`. Entrambe le proiezioni
usano lo stesso valore virtuale composto. Non vengono aggiunte operazioni o
codici RIG1, né cambia la disposizione interna del backend.

## 6. Proprietà

Il legame è immutabile, locale, risolto e privo di identità osservabile. La
costruzione è unica nella RIG1; il sorgente e il nome testuale non sono
incorporati nei formati centrali. Non vengono introdotti allocazione, alias,
mutazione, ABI composta o nuove capacità di TALE-Seed.

## 7. Verifica

Il vettore `vettori/aggregati/riuso-binario.tale` attraversa sulla macchina
Seed:

```text
TALE → T0A1 (196 byte) → T0Z1 (130 byte) → RIG1 (95 byte)
     → TALO (316 byte) → Mach-O (20.480 byte) → uscita 42
```

T0Z1, RIG1, TALO e Mach-O coincidono byte per byte con gli oracoli. Il corpus
centrale sale a trentadue forme. Il decodificatore rifiuta legami con indice
non canonico e riferimenti fuori ambito; il migratore rifiuta proiezioni
ripetute. Gli artefatti seedbc restano entro 65.536 byte: il prodotto
transitorio più ampio del percorso misura 64.304 byte dopo le estensioni
condivise del frontend e dell'abbassatore fino a PNT-0385.

## 8. Rischi e interazioni

PNT-0319, PNT-0324 e PNT-0365/0366/0369/0373 restano Bozze. I codici 18 e 19
non autorizzano legami generali: ogni forma fuori dal profilo esatto è
rifiutata. La vicinanza del prodotto transitorio al limite richiede di
preferire separazione degli stadi prima di ampliare ulteriormente il frontend.

## 9. Evoluzione e compatibilità

Le forme precedenti restano byte-identiche. Inizializzatori calcolati, più di
due usi, legami annidati, prodotti fra blocchi e firme composte richiedono
incrementi separati. PNT-0375 propone la produzione diretta di T0Z1 che elimina
il passaggio storico T0A1 dal percorso candidato senza cambiare questa semantica.

## 10. Profili

Un vettore locale binario di letterali `Intero`, due accessi complementari,
una somma, procedura nullaria senza effetti e risultato `Intero`.

## 11. Domande aperte

1. Inizializzatori composti calcolati una sola volta.
2. Più usi e legami composti annidati.
3. Trasporto di prodotti fra blocchi e procedure.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369,
PNT-0373 e questa proposta (Bozze); `docs/agentic/policy-evidenze.md`.
