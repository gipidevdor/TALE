---
pnt: 0340
titolo: "Ordine indipendente degli oggetti nel collegamento"
stato: Accettata
tipo: Standard
creata: 2026-08-13
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/352"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0005
  - 0013
  - 0329
  - 0333
  - 0338
  - 0339
grado: G2
---

# PNT-0340 — Ordine indipendente degli oggetti nel collegamento

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0340 |
| Titolo | Ordine indipendente degli oggetti nel collegamento |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#352](https://github.com/gpicchiarelli/TALE/issues/352) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0329, PNT-0333, PNT-0338, PNT-0339 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: classificazione completa, ordine irrilevante, VM → uscita 42 |

## 2. Abstract

La proposta elimina dal profilo a diamante l'obbligo di fornire i quattro
oggetti in ordine topologico prestabilito. Il linker classifica gli oggetti
validi, verifica che ogni ruolo compaia esattamente una volta, normalizza
l'ordine e produce lo stesso Mach-O deterministico.

## 3. Motivazione

### 3.1 Problema

PNT-0339 rappresenta un diamante, ma l'API del linker assegna ancora un ruolo
semantico a ciascuna posizione. Un sistema di compilazione reale può presentare
le unità in ordine diverso senza modificare il programma.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Programmi modulari i cui oggetti arrivano al linker in ordine non topologico |
| Nuova proprietà del compilatore | Identità e contenuto, non posizione, determinano il ruolo di ogni oggetto |
| Avanzamento verso `talec` in TALE | Separa la risoluzione delle unità dall'ordine imposto dal chiamante e prepara un futuro piano di collegamento |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare parametri posizionali | Espone un dettaglio fragile del profilo |
| Ordinare nell'ambiente ospite | Viola l'autonomia dello strumento Seed |
| Fidarsi soltanto della dimensione | Può classificare oggetti corrotti o estranei |
| Classificare per oggetto completo e normalizzare | Mantiene validazione e determinismo nel prodotto |

## 5. Specifica / soluzione

Il linker riceve quattro coppie `(oggetto, dimensione)` in ordine arbitrario.
Ogni coppia viene classificata come `algebra`, `matematica`, `calcolo` o
`principale` soltanto se dimensione e contenuto coincidono con l'oggetto
compilato valido del profilo PNT-0339.

Le quattro classi devono avere somma 10 e prodotto 24, equivalenti nel dominio
chiuso `{1,2,3,4}` alla presenza esatta di ogni ruolo. Oggetti estranei hanno
classe zero. Dopo la verifica, il linker seleziona i quattro oggetti per classe
e invoca il collegamento canonico. Tutte le 24 permutazioni ammissibili devono
produrre gli stessi 20.480 byte pre-firma.

Duplicati, ruoli mancanti, dimensioni errate e contenuti alterati sono errori e
producono il rifiuto, senza risultato parziale.

## 6. Proprietà

### 6.1 Proprietà garantite

- L'ordine d'ingresso non modifica il risultato.
- Ogni ruolo compare esattamente una volta.
- La classificazione verifica l'intero oggetto e non soltanto la dimensione.
- Il risultato coincide byte per byte con il collegamento canonico PNT-0339.

### 6.2 Proprietà non garantite

Non sono definiti quantità arbitrarie, lettura da archivio, ordinamento
topologico generale, cicli, simboli duplicati o diagnostiche testuali pubbliche.

## 7. Verifica

1. Rotazioni che collocano ogni tipo in ogni posizione e una permutazione inversa producono il Mach-O canonico.
2. L'invariante di classificazione copre le 24 permutazioni dei quattro ruoli.
3. Duplicazione di un ruolo e conseguente assenza di un altro sono rifiutate.
4. Un oggetto alterato ma di pari dimensione è rifiutato.
5. Il SeedBC del linker attraversa la Seed VM e il Mach-O termina 42.

Collegamenti: prodotto ↔ `src/seed/taleld-ordine-oggetti.seed`; oracolo ↔
`strumenti/verifica-ordine-oggetti-tale.py`; VM ↔
`strumenti/prova-taleld-ordine-oggetti-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Oggetti della stessa dimensione confusi | Confronto byte per byte con l'oggetto atteso |
| Duplicati compensati da un ruolo assente | Invarianti simultanei di somma e prodotto nel dominio chiuso |
| Normalizzazione diversa dal link canonico | Delega finale a `TaleldGrafoDiamante` |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALO v1 e il Mach-O risultante restano invariati. Una proposta successiva può
sostituire la classificazione chiusa con una collezione parametrica e un piano
topologico senza reinterpretare gli oggetti esistenti.

## 10. Profili

Profilo prodotto dell'ordine indipendente degli oggetti; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti formato della collezione, quantità massima, diagnostiche per
duplicati, rilevamento dei cicli e ordinamento topologico generale.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0013;
PNT-0329; PNT-0333; PNT-0338; PNT-0339; `docs/agentic/policy-evidenze.md`.
