---
pnt: 0348
titolo: "Emissione generale di un grafo TALO a cinque oggetti"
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
  - 0347
grado: G2
---

# PNT-0348 — Emissione generale di un grafo TALO a cinque oggetti

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0348 |
| Titolo | Emissione generale di un grafo TALO a cinque oggetti |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#354](https://github.com/gpicchiarelli/TALE/issues/354) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0013, PNT-0347 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: emissione generale N=5 con quinto fornitore chiamato; VM → uscita 42 |

## 2. Abstract

La proposta estende da quattro a cinque oggetti il dominio dell'emettitore
generale di PNT-0347, senza cambiare TALO v1, il profilo di rilocazione o il
formato Mach-O. Il vettore canonico aggiunge una procedura identità realmente
chiamata dall'ingresso e dimostra che il quinto oggetto partecipa a piano,
layout, risoluzione per nome e applicazione di `AARCH64_CALL26`.

## 3. Motivazione

### 3.1 Problema

PNT-0347 elimina tre emettitori chiusi ma conserva una rappresentazione Seed a
quattro coppie oggetto/dimensione. L'algoritmo è generale entro quella soglia,
ma non esiste evidenza che pianificazione e fixup operino oltre il diamante a
quattro nodi.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Un grafo aciclico di cinque TALO, con un quinto fornitore realmente invocato, diventa collegabile |
| Nuova proprietà del compilatore | Conteggio, selezione, disposizione e risoluzione attraversano cinque nodi senza scegliere un profilo chiuso |
| Avanzamento verso `talec` in TALE | Riduce la dipendenza del linker Seed dalla cardinalità del primo diamante e avvicina una collezione di unità compilate separatamente |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un quinto oggetto non referenziato | Non prova la risoluzione né l'applicazione della sua rilocazione |
| Duplicare un emettitore specifico N=5 | Reintroduce il catalogo di profili rimosso da PNT-0347 |
| Cambiare TALP insieme alla soglia | Amplia inutilmente l'incremento e confonde trasporto con emissione |
| Estendere il piano e l'emettitore vigenti | Modifica minima, verificabile e compatibile con gli artefatti precedenti |

## 5. Specifica / soluzione

L'emettitore di PNT-0347 accetta una collezione da due a cinque TALO. La
rappresentazione Seed espone cinque coppie oggetto/dimensione; per conteggi
inferiori, le coppie residue sono vuote e hanno dimensione zero. La validazione
considera soltanto le prime `N` coppie.

Il pianificatore, lo stato di selezione, la ricerca del fornitore, il calcolo
delle basi collegate e l'emissione del codice devono attraversare tutti i nodi
con indice minore di `N`. Il valore sentinella per «nessun candidato» è `N=5`
nel profilo corrente e non può essere confuso con un indice valido.

Il vettore canonico N=5 contiene:

- `_inizio`, che chiama `_identita`, `_duevolte` e `_trevolte`;
- `_identita`, che conserva `X0` e restituisce;
- `_duevolte` e `_trevolte`, che importano `_incrementa`;
- `_incrementa`, foglia condivisa.

L'ordine fisico di ingresso non è topologico. Il layout deterministico atteso
è `_inizio`, `_duevolte`, `_identita`, `_trevolte`, `_incrementa`; gli indici
corrispondenti sono `[0,3,4,1,2]`. Il Mach-O risultante deve terminare con stato
42. Le regole strutturali, i limiti di codice e le sole rilocazioni
`AARCH64_CALL26` restano quelli di PNT-0347.

Questa proposta estende il confine diretto dell'emettitore, non il formato di
trasporto. Il distinto candidato PNT-0349 porta successivamente lo stesso caso
nel percorso TALP v2.

## 6. Proprietà

### 6.1 Proprietà garantite

- Un solo pianificatore e un solo emettitore coprono N=2…5.
- Il quinto oggetto è raggiungibile dal punto d'ingresso e la sua definizione
  risolve una rilocazione reale.
- N=2, N=3 e N=4 conservano i Mach-O byte-identici di PNT-0347.
- Il layout N=5 è deterministico sotto l'ordine fisico canonico.
- Il prodotto N=5 attraversa la Seed VM e termina con stato 42.

### 6.2 Proprietà non garantite

Non sono garantiti N>5, una collezione Seed dinamica di TALO, il trasporto
TALP entro questa proposta, più definizioni per oggetto, sezioni dati, rilocazioni diverse da
`AARCH64_CALL26`, collegamento dinamico o diagnostiche testuali.

## 7. Verifica

1. I layout N=2…4 restano invariati e i relativi Mach-O coincidono byte per
   byte con i prodotti precedenti.
2. N=5 produce il piano `[1,5,0,3,4,1,2]`.
3. Il codice collegato N=5 contiene la chiamata risolta a `_identita` e produce
   un Mach-O di 20.480 byte con uscita 42.
4. Il SeedBC N=5 resta sotto `FILE_CAP`, coincide con il golden e sulla Seed VM
   coincide con l'oracolo del prodotto.
5. I negativi strutturali, la radice errata e il ciclo di PNT-0347 continuano
   a essere rifiutati.

Collegamenti: oggetti ↔ `src/seed/talec-grafo-cinque.seed`; pianificatore ↔
`src/seed/taleld-piano-parametrico.seed`; emettitore ↔
`src/seed/taleld-emissione-generale.seed`; oracolo ↔
`strumenti/verifica-emissione-generale-tale.py`; VM ↔
`strumenti/prova-taleld-emissione-generale-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Quinto parametro ignorato in una fase | Oggetto referenziato, layout esplicito, confronto VM e uscita 42 |
| Regressione N=2…4 | Confronto byte per byte e rigenerazione dei golden transitivi |
| Sentinella scambiata per indice | Sentinella cinque e rifiuto prima dell'accesso |
| Estensione implicita di TALP | Perimetro diretto dichiarato; il trasporto N=5 è separato in PNT-0349 |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALO v1, TALP v2 e Mach-O non cambiano. I prodotti N=2…4 restano compatibili.
PNT-0349 estende separatamente a N=5 la collezione auto-delimitante TALP v2.
Restano incrementi separati una collezione Seed oltre le cinque coppie statiche
e più definizioni per oggetto.

## 10. Profili

Profilo prodotto del grafo TALO a cinque oggetti; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti N>5, la collezione dinamica, più definizioni per oggetto,
sezioni dati e ulteriori rilocazioni. Il trasporto TALP N=5 è proposto da
PNT-0349.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 31, 40, 50.5, 50.7; PNT-0002 §5.7; PNT-0003;
PNT-0004; PNT-0005; PNT-0013; PNT-0347; PNT-0349;
`docs/agentic/policy-evidenze.md`.
