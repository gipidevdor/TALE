---
pnt: 0349
titolo: "Pacchetto TALO topologico a cinque oggetti"
stato: Accettata
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/354"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0004
  - 0005
  - 0346
  - 0348
grado: G2
---

# PNT-0349 — Pacchetto TALO topologico a cinque oggetti

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0349 |
| Titolo | Pacchetto TALO topologico a cinque oggetti |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#354](https://github.com/gpicchiarelli/TALE/issues/354) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0004, PNT-0005, PNT-0346, PNT-0348 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: TALP v2 topologico N=5; VM → uscita 42 |

## 2. Abstract

La proposta estende a cinque oggetti il percorso TALP v2 topologico di
PNT-0346. Il quinto oggetto già collegabile direttamente secondo PNT-0348
attraversa ora lo stesso ingresso binario auto-delimitante, la validazione
degli intervalli, il piano topologico e l'emettitore generale.

## 3. Motivazione

### 3.1 Problema

Il prodotto candidato collega direttamente cinque TALO, ma il percorso di
trasporto TALP v2 ne accetta al massimo quattro. Lo stesso grafo produce quindi
esiti diversi secondo il confine d'ingresso, benché formato, pianificatore ed
emettitore dispongano già delle informazioni necessarie.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Un programma distribuito su cinque oggetti TALO può essere trasportato in un solo pacchetto e collegato senza ricostruzione ospite |
| Nuova proprietà del compilatore | Conteggio, tabella delle lunghezze ed estrazione guidano la stessa collezione fino al piano e al layout N=5 |
| Avanzamento verso `talec` in TALE | Riduce la dipendenza da ingressi multipli predisposti dall'ospite e consolida un confine binario unico per unità compilate separatamente |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare TALP a quattro oggetti | Mantiene una divergenza artificiale fra trasporto ed emissione |
| Introdurre TALP v3 | Non serve: la tabella v2 è già parametrica e rappresenta cinque lunghezze |
| Passare direttamente a una collezione senza limite | Richiede capacità Seed e contratti di risorsa ulteriori, fuori dal minimo incremento verificabile |
| Estendere il parser v2 vigente a N=5 | Riusa formato, piano ed emettitore senza cambiare i prodotti N=2…4 |

## 5. Specifica / soluzione

TALP v2 ammette nel profilo candidato un conteggio `N` compreso fra due e
cinque. L'intestazione occupa `8 + 4*N` byte e contiene `N` lunghezze `u32`
little-endian, tutte maggiori di zero. Il parser valida ogni avanzamento prima
dell'estrazione e richiede il consumo esatto del pacchetto.

Per N=5 il parser passa cinque coppie oggetto/dimensione a
`PianoTopologicoParametrico` o a `TaleldEmissioneGenerale`. Il vettore canonico
usa, nell'ordine fisico, principale, calcolo, algebra, matematica e identità;
le dimensioni sono rispettivamente 367, 327, 173, 303 e 171 byte. Il pacchetto
misura 1.369 byte e il piano topologico, espresso dai fornitori verso la
radice, è `[1,5,4,2,3,1,0]`.

TALO v1, le regole `AARCH64_CALL26` e il Mach-O prodotto non cambiano.

## 6. Proprietà

### 6.1 Proprietà garantite

- Un solo parser TALP v2 copre N=2…5.
- Tutte le lunghezze sono validate prima della copia degli oggetti.
- Byte residui, troncamenti, lunghezze nulle e conteggi fuori intervallo sono
  rifiutati.
- Il prodotto N=5 coincide byte per byte con l'emissione diretta PNT-0348.
- I prodotti N=2…4 restano byte-identici.

### 6.2 Proprietà non garantite

Non sono garantiti N>5, allocazione dinamica della collezione, più definizioni
per oggetto, sezioni dati, restituzione di aggregati o ulteriori tipi di
rilocazione.

## 7. Verifica

1. TALP v2 N=2…5 produce i piani deterministici attesi.
2. I quattro Mach-O coincidono con i prodotti precedenti e misurano 20.480
   byte.
3. Il prodotto N=5 attraversa la Seed VM e termina con stato 42.
4. Conteggio sei, troncamenti, residui, lunghezze nulle o eccedenti e cicli
   sono rifiutati.
5. Il SeedBC N=5 resta sotto `FILE_CAP` e coincide con il golden committato.

Collegamenti: parser e prodotto ↔
`src/seed/taleld-pacchetto-topologico.seed`; oracolo ↔
`strumenti/verifica-pacchetto-topologico-tale.py`; VM ↔
`strumenti/prova-taleld-pacchetto-topologico-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Lettura della quinta lunghezza oltre l'intestazione | Calcolo e validazione di `8 + 4*N` precedono le letture |
| Overflow o intervallo eccedente | Avanzamento validato rispetto alla dimensione residua |
| Regressione dei pacchetti esistenti | Confronti byte per byte N=2…4 |
| Soglia confusa con collezione generale | Limite N=5 e capacità escluse dichiarati esplicitamente |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

La codifica TALP v2 non cambia; aumenta soltanto il conteggio ammesso dal
profilo candidato. I pacchetti N=2…4 restano validi. Una collezione oltre la
rappresentazione a cinque coppie richiederà un incremento separato con un
contratto di risorse esplicito.

## 10. Profili

Profilo prodotto del pacchetto topologico a cinque oggetti; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti N>5, la collezione Seed dinamica, più definizioni per oggetto,
sezioni dati e ulteriori rilocazioni.

## 12. Riferimenti

PNT-0000; PNT-0001 §§31, 40, 50.5, 50.7; PNT-0002; PNT-0004; PNT-0005;
PNT-0346; PNT-0348; `docs/agentic/policy-evidenze.md`.
