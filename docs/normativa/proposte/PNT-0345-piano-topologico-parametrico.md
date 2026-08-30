---
pnt: 0345
titolo: "Piano topologico parametrico per due–quattro TALO"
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
  - 0344
grado: G2
---

# PNT-0345 — Piano topologico parametrico per due–quattro TALO

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0345 |
| Titolo | Piano topologico parametrico per due–quattro TALO |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#354](https://github.com/gpicchiarelli/TALE/issues/354) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0342, PNT-0344 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: pianificatore unico N=2…4, tre linker verificati, VM → uscita 42 |

## 2. Abstract

La proposta rende parametrico fra due e quattro il numero di nodi del piano
topologico. Validazione, risoluzione degli importi, unicità delle definizioni,
spareggio lessicografico e rilevamento dei cicli usano lo stesso algoritmo; il
conteggio seleziona soltanto l'emettitore già verificato per il profilo.

## 3. Motivazione

### 3.1 Problema

PNT-0342 trasporta 2–4 oggetti ma seleziona il profilo dal conteggio e li
classifica per contenuto. PNT-0344 deriva un piano dai simboli, ma è limitata a
quattro nodi. Le due proprietà non sono ancora composte in un solo percorso.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Grafi aciclici da due, tre o quattro unità con una definizione per oggetto e importi univoci sono pianificabili dalla stessa operazione |
| Nuova proprietà del compilatore | Quantità, cicli di validazione, risoluzione, scelta dei nodi ed emissione del piano dipendono da `N`, non da tre implementazioni separate |
| Avanzamento verso `talec` in TALE | Unifica collezione parametrica e algoritmo di grafo nel prodotto Seed, riducendo il codice specifico richiesto dal futuro collegatore in TALE |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Tre pianificatori distinti | Duplica regole di sicurezza e determinismo |
| Estendere subito oltre quattro | Non dispone ancora di una collezione Seed di oggetti arbitraria |
| Usare `N` per classificare i ruoli | Conserva il catalogo di PNT-0342 |
| Un ciclo parametrico 2–4 con emettitori verificati | Compone le proprietà esistenti senza promettere emissione generale |

## 5. Specifica / soluzione

Il parametro `N` deve essere 2, 3 o 4. Sono significativi soltanto i primi
`N` oggetti e le rispettive dimensioni; gli slot rimanenti non vengono letti.
Per ogni nodo si applicano i vincoli simbolici di PNT-0344. Un doppio ciclo
verifica che tutte le definizioni siano distinte; ciascun importo è confrontato
con le `N` definizioni e deve avere esattamente una risoluzione.

L'ordinamento ripete `N` volte la selezione del nodo pronto con definizione
lessicograficamente minore. Il piano valido è `[1, N, i0, …, iN-1]`; qualunque
errore produce `[0]`. Conteggi fuori dominio sono rifiutati prima di accedere
agli oggetti.

L'emissione usa il piano, non l'ordine d'ingresso, e instrada:

| N | Emettitore verificato |
| ---: | --- |
| 2 | collegamento minimo PNT-0329 |
| 3 | collegamento a tre moduli PNT-0337 |
| 4 | grafo a diamante PNT-0339 |

La selezione dell'emettitore resta dipendente da `N`; dentro ciascun profilo la
validazione integrale degli oggetti resta obbligatoria.

## 6. Proprietà

### 6.1 Proprietà garantite

- Un solo algoritmo pianifica N=2, N=3 e N=4.
- Gli slot oltre `N` non sono osservati.
- Importi irrisolti o ambigui, definizioni duplicate e cicli sono rifiutati.
- Il piano è deterministico e indipendente dall'ordine d'ingresso.
- I tre Mach-O coincidono con i prodotti dei linker precedenti.

### 6.2 Proprietà non garantite

Non sono definiti N<2, N>4, collezioni dinamiche, più definizioni per oggetto,
emissione di nuovi profili, formato pubblico del piano o diagnostiche testuali.

## 7. Verifica

1. N=2, N=3 e N=4 producono i piani attesi da ingressi non topologici.
2. I tre piani instradano gli emettitori precedenti e producono risultati
   byte-identici.
3. N=1 e N=5 sono rifiutati senza leggere slot fuori dominio.
4. Un ciclo nel profilo N=4 è rifiutato.
5. Tre SeedBC coincidono con i rispettivi golden e restano sotto `FILE_CAP`.
6. Sulla Seed VM, ciascun profilo produce 20.480 byte e termina con stato 42.

Collegamenti: prodotto ↔ `src/seed/taleld-piano-parametrico.seed`; oracolo ↔
`strumenti/verifica-piano-parametrico-tale.py`; VM ↔
`strumenti/prova-taleld-piano-parametrico-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Accesso agli slot assenti | Controllo di `N` prima dei cicli; indici sempre minori di `N` |
| Divergenza fra conteggi | Stesse procedure di validazione, risoluzione e selezione |
| Emettitore scelto per conteggio errato | Validazione integrale specifica dopo il piano |
| Ciclo mascherato da simbolo assente | Risoluzione totale prima dell'ordinamento |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

Nessun formato esistente cambia. Una proposta successiva può serializzare il
piano insieme al pacchetto o sostituire il limite quattro con una collezione
dinamica, mantenendo il contratto deterministico qui definito.

## 10. Profili

Profilo prodotto del piano topologico parametrico; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti collezione dinamica, emissione generale dal piano, più
definizioni per oggetto, diagnostiche e integrazione diretta con TALP.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0013;
PNT-0329; PNT-0337; PNT-0339; PNT-0342; PNT-0344;
`docs/agentic/policy-evidenze.md`.
