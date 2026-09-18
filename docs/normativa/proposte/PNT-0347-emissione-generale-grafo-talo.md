---
pnt: 0347
titolo: "Emissione generale di layout e rilocazioni dal grafo TALO"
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
  - 0003
  - 0004
  - 0005
  - 0013
  - 0345
  - 0346
grado: G2
---

# PNT-0347 — Emissione generale di layout e rilocazioni dal grafo TALO

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0347 |
| Titolo | Emissione generale di layout e rilocazioni dal grafo TALO |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#354](https://github.com/gpicchiarelli/TALE/issues/354) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0013, PNT-0345, PNT-0346 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: layout e CALL26 dal grafo N=2…4; N=5 in 0348; VM → uscita 42 |

## 2. Abstract

La proposta sostituisce la selezione di tre linker chiusi con un solo
emettitore che valida gli oggetti TALO, ricava un layout dal grafo, copia le
sezioni `CODICE` e applica le rilocazioni `AARCH64_CALL26` risolte per nome. I
tre prodotti esistenti restano byte-identici, mentre nomi e dimensioni del
codice non appartengono più a un catalogo di profili.

## 3. Motivazione

### 3.1 Problema

PNT-0345 e PNT-0346 costruiscono un piano generale ma l'ultimo stadio seleziona
ancora, in base a `N`, uno dei linker PNT-0329, PNT-0337 o PNT-0339. Layout,
offset delle chiamate e dimensioni finali rimangono quindi codificati per tre
esempi anziché derivati dai TALO.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Grafi aciclici da 2–4 TALO conformi, con una definizione per oggetto e un numero variabile di chiamate esterne, possono essere emessi senza profilo nominato |
| Nuova proprietà del compilatore | Layout, destinazioni e immediati `CALL26` dipendono soltanto da sezioni, simboli, rilocazioni e grafo |
| Avanzamento verso `talec` in TALE | Elimina tre corpi di collegamento specifici dal percorso corrente e realizza in Seed il nucleo iterativo di un collegatore TALE |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il `dispatch` per N | Non rimuove la conoscenza dei tre profili |
| Concatenare in ordine topologico diretto | Posiziona i fornitori prima dell'ingresso e cambia i prodotti esistenti |
| Applicare rilocazioni senza validazione canonica | Espone offset e indici ostili all'emettitore |
| Derivare layout e chiamate da metadati validati | Rende generale lo stadio conservando compatibilità binaria |

## 5. Specifica / soluzione

L'ingresso è una collezione di 2–4 TALO v1 già ammessa dal piano di PNT-0345.
Ogni oggetto deve avere, nell'ordine canonico, `CODICE`, `SIMBOLI`, una sezione
opzionale `RILOCAZIONI` e `STRINGHE`. Offset, dimensioni, allineamenti, padding,
CRC e consumo finale devono essere validi prima della copia. `CODICE` è non
vuota, multipla di quattro e la somma dei payload non supera 12.288 byte.

Ogni oggetto contiene esattamente una definizione globale di funzione; il suo
valore è allineato, interno a `CODICE` e può essere diverso da zero. Gli altri
simboli sono importi globali di funzione con valore zero. Ogni importo possiede
almeno una rilocazione e una definizione non può essere destinazione di una
rilocazione nello stesso oggetto.

Sono ammesse soltanto rilocazioni `AARCH64_CALL26` di PNT-0002: indice di
sezione destinazione zero, offset distinto, allineato e interno a `CODICE`,
indice di simbolo importato valido e parola iniziale `BL` con immediato zero.
La risoluzione per nome deve trovare esattamente un fornitore.

Il piano di layout seleziona prima l'unico nodo non consumato da altri nodi,
che deve definire `_inizio`. Dopo ogni selezione diventano disponibili i
fornitori i cui consumatori sono già disposti. Fra più candidati si sceglie la
definizione lessicograficamente minore. Questo produce l'ingresso per primo e
conserva l'ordine storico fra rami indipendenti.

Per ciascun oggetto l'emettitore copia le parole non rilocate. Alla posizione
di una rilocazione scrive `EncodeBl(posizione_collegata,
base_fornitore + valore_definizione)`. Il risultato è un TALO collegato con la
sola definizione `_inizio`, quindi un Mach-O pre-firma tramite il collegatore
Seed vigente. Il conteggio non seleziona più un emettitore specifico.

La correzione del secondo record di rilocazione nel principale del diamante
porta `indice_sezione_destinazione=0` e `indice_simbolo=1`, in conformità a
PNT-0002 §5.7; non introduce un nuovo formato.

## 6. Proprietà

### 6.1 Proprietà garantite

- Un solo algoritmo emette N=2, N=3 e N=4.
- Layout e immediati `CALL26` sono derivati, non precalcolati per profilo.
- Offset, indici, duplicati, padding, CRC e placeholder sono validati prima
  dell'uso.
- L'ingresso `_inizio` è unico e collocato all'offset zero.
- I tre Mach-O canonici restano byte-identici ai prodotti precedenti.
- Rinomine coerenti dei simboli non d'ingresso possono cambiare il layout in
  modo deterministico senza impedire l'emissione.

### 6.2 Proprietà non garantite

Non sono garantiti N>4, più definizioni per oggetto, simboli dati, sezioni dati,
`ASSOLUTO64`, `AARCH64_ADR_PRELPAGE`, collegamento dinamico, diagnostiche
testuali o portabilità oltre il profilo AArch64/Mach-O corrente.

## 7. Verifica

1. N=2, N=3 e N=4 producono i layout attesi.
2. I tre Mach-O coincidono byte per byte con i linker precedenti.
3. Una rinomina coerente dei simboli non d'ingresso inverte i rami pronti,
   produce un Mach-O differente e conserva dimensione ed eseguibilità.
4. Sezione destinazione errata, offset duplicato, placeholder non `BL`, radice
   rinominata e ciclo sono rifiutati.
5. I tre SeedBC restano sotto `FILE_CAP`, coincidono con i golden e sulla Seed
   VM producono Mach-O da 20.480 byte che terminano con stato 42.
6. Il percorso TALP v2 di PNT-0346 usa lo stesso emettitore e conserva i tre
   risultati canonici.

Collegamenti: prodotto ↔ `src/seed/taleld-emissione-generale.seed`; oracolo ↔
`strumenti/verifica-emissione-generale-tale.py`; VM ↔
`strumenti/prova-taleld-emissione-generale-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Scrittura fuori sezione | Controlli sottrattivi e allineamento prima della lettura |
| Rilocazione ambigua | Definizioni uniche e risoluzione totale di PNT-0345 |
| Layout non deterministico | Selezione per dipendenze con spareggio lessicografico |
| Regressione dei profili esistenti | Confronto byte per byte e tre esecuzioni VM |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALO v1, TALP v2 e Mach-O non cambiano. Una proposta successiva può introdurre
una collezione oltre quattro oggetti o altre classi di sezione e rilocazione,
mantenendo separati validazione, piano di layout e applicazione delle fixup.

## 10. Profili

Profilo prodotto dell'emissione generale dal grafo TALO; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti collezioni oltre quattro oggetti, più definizioni per oggetto,
sezioni dati, ulteriori tipi di rilocazione e diagnostiche strutturate.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 31, 40, 50.5, 50.7; PNT-0002 §5.7; PNT-0003;
PNT-0004; PNT-0005; PNT-0013; PNT-0345; PNT-0346;
`docs/agentic/policy-evidenze.md`.
