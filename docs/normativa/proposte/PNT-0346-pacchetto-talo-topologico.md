---
pnt: 0346
titolo: "Pacchetto TALO con pianificazione topologica integrata"
stato: Accettata
tipo: Standard
creata: 2026-08-13
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/354"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0005
  - 0013
  - 0342
  - 0345
grado: G2
---

# PNT-0346 — Pacchetto TALO con pianificazione topologica integrata

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0346 |
| Titolo | Pacchetto TALO con pianificazione topologica integrata |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#354](https://github.com/gpicchiarelli/TALE/issues/354) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0342, PNT-0345 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: TALP v2 + piano N=2…4 (N=5 in 0349); VM → uscita 42 |

## 2. Abstract

La proposta integra il contenitore TALP v2 con il piano topologico parametrico:
il parser valida e delimita gli oggetti, quindi simboli e dipendenze ne
determinano l'ordine senza classificarli preventivamente per contenuto. Il
formato TALP non cambia e l'emettitore conserva la validazione integrale finale.

## 3. Motivazione

### 3.1 Problema

PNT-0342 fornisce un pacchetto auto-delimitante da due a quattro TALO, ma prima
del collegamento riconosce gli oggetti confrontandoli con un catalogo chiuso.
PNT-0345 pianifica invece dai metadati, ma riceve oggetti già estratti. Manca un
percorso unico dal pacchetto al piano che mantenga separati struttura,
dipendenze ed emissione.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Pacchetti TALP v2 con 2–4 unità acicliche possono essere ordinati direttamente dai simboli incorporati |
| Nuova proprietà del compilatore | Il confine osservabile `TALP → oggetti → piano` non dipende dal contenuto esatto dei profili prima dell'ordinamento |
| Avanzamento verso `talec` in TALE | Compone contenitore, validazione degli intervalli e algoritmo di grafo in un ingresso Seed eseguibile, avvicinando il collegatore a una pipeline generale |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare la classificazione completa di PNT-0342 | Mantiene un catalogo di oggetti prima del grafo |
| Serializzare un nuovo piano nel pacchetto | Cambierebbe TALP senza necessità per questo incremento |
| Estrarre senza validare le lunghezze | Espone il pianificatore ad accessi fuori intervallo |
| Validare struttura, estrarre e pianificare dai simboli | Compone i due stadi mantenendo i contratti esistenti |

## 5. Specifica / soluzione

L'ingresso accetta TALP v2 di PNT-0342 con `N` compreso fra 2 e 4. Deve
verificare magia, versione, campi riservati, conteggio, presenza e non nullità
delle `N` lunghezze. Ogni avanzamento si valida in forma sottrattiva:
`lunghezza ≤ dimensione - posizione`; il termine dell'ultimo oggetto deve
coincidere esattamente con la dimensione del pacchetto. Queste verifiche
precedono qualunque copia o lettura TALO.

Dopo l'estrazione dei soli `N` oggetti attivi, il piano è prodotto secondo
PNT-0345. Non è ammesso confrontare l'intero oggetto con un profilo canonico
prima del piano. Un errore strutturale TALP restituisce `[]`; una struttura
valida il cui grafo è invalido restituisce il piano d'errore `[0]`.

L'emissione riceve gli stessi oggetti e il piano. Continua a instradare i tre
emettitori verificati di PNT-0345, che applicano la validazione integrale del
proprio profilo. Un piano valido non implica quindi che gli oggetti siano
emettibili dal catalogo chiuso corrente.

Gli ingressi canonici N=2, N=3 e N=4 sono artefatti distinti e osservabili. Il
layout TALP v2 e il formato del piano non sono modificati.

## 6. Proprietà

### 6.1 Proprietà garantite

- Tutte le lunghezze attive sono non nulle, entro intervallo e consumano
  esattamente il pacchetto.
- Gli oggetti non sono classificati per contenuto prima della pianificazione.
- Il piano dipende da definizioni e importi TALO ed è deterministico per N=2…4.
- Errori del contenitore ed errori del grafo sono distinguibili.
- I tre prodotti canonici coincidono con gli emettitori precedenti.

### 6.2 Proprietà non garantite

Non sono garantiti N fuori da 2…4, un numero dinamico di slot Seed, diagnostiche
testuali, emissione generale da qualunque piano valido, nuovi formati TALO/TALP
o un formato pubblico stabile per il piano.

## 7. Verifica

1. I pacchetti canonici N=2, N=3 e N=4 producono i piani attesi.
2. I tre risultati emessi coincidono byte per byte con PNT-0342.
3. Rinomine TALO coerenti producono un piano valido con spareggio differente,
   ma sono respinte dalla validazione integrale finale.
4. Un ciclo in un pacchetto strutturalmente valido produce `[0]` e non emette.
5. Troncamento, coda, versione o riservato errati, conteggio fuori dominio,
   lunghezza nulla o oltre limite producono `[]`.
6. I tre SeedBC coincidono con i golden, restano sotto `FILE_CAP` e sulla Seed
   VM producono Mach-O da 20.480 byte che terminano con stato 42.

Collegamenti: prodotto ↔ `src/seed/taleld-pacchetto-topologico.seed`; oracolo ↔
`strumenti/verifica-pacchetto-topologico-tale.py`; VM ↔
`strumenti/prova-taleld-pacchetto-topologico-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Overflow o accesso oltre pacchetto | Avanzamento sottrattivo e consumo esatto prima dell'estrazione |
| Piano scambiato per autorizzazione a emettere | Validazione integrale separata e obbligatoria |
| Divergenza da TALP v2 | Riutilizzo invariato di magia, versione, conteggio e tabella lunghezze |
| Dipendenza da Bozze | Target e artefatti isolati; stato Bozza esplicito |

## 9. Evoluzione e compatibilità

Nessun formato o ingresso esistente cambia. Una proposta successiva può
sostituire i tre emettitori chiusi con calcolo generale di layout, simboli e
rilocazioni a partire dal piano, mantenendo la validazione strutturale qui
definita.

## 10. Profili

Profilo prodotto del pacchetto TALO topologico; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti emissione generale dal piano, collezione dinamica, diagnostiche
strutturate e più definizioni per oggetto.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0013;
PNT-0342; PNT-0345; `docs/agentic/policy-evidenze.md`.
