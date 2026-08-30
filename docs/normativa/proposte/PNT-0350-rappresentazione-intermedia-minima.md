---
pnt: 0350
titolo: "Rappresentazione intermedia minima tipizzata"
stato: Accettata
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/355"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0013
  - 0318
  - 0319
  - 0320
  - 0321
  - 0322
  - 0323
grado: G2
---

# PNT-0350 — Rappresentazione intermedia minima tipizzata

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0350 |
| Titolo | Rappresentazione intermedia minima tipizzata |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0013, PNT-0318…0323 |
| Grado | G2 |
| Stato attuativo | Accettata; RIM1 tipizzata (profili fino a vista byte); `make verifica-ri-minima-tale` / `prova-talec-ri-minima-vm` |

## 2. Abstract

La proposta introduce la **rappresentazione intermedia minima** RIM1 come
confine binario tipizzato, deterministico, serializzabile e indipendente da
AArch64. I profili iniziali rappresentano procedure intere, parametri, chiamate,
locali immutabili, confronto, selezione, diramazione terminale, iterazione
limitata, accesso totalizzato a una coppia intera, sequenza byte e testo UTF-8
compatti, relativo passaggio per valore e inoltro fra procedure. TALE-0 resta
la rappresentazione semantica proveniente dall'analisi; RIM1 diventa l'ingresso
verificabile della generazione del codice.

## 3. Motivazione

### 3.1 Problema

I candidati PNT-0318…0323 passavano direttamente da varianti TALE-0 alla
generazione AArch64. Il significato validato, il flusso e le scelte macchina
sono quindi separati soltanto nel codice, non da un contratto osservabile. Ciò
rende difficile sostituire la parte anteriore, verificare autonomamente la
forma consumata o confrontare due compilatori.

### 3.2 Avanzamento verso l'autocompilazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | I programmi candidati con procedure, locali, controllo e accesso a dati minimi possiedono una forma indipendente dal sorgente e dalla macchina |
| Nuova proprietà del compilatore | Produzione, validazione e consumo della RI sono confini separati e confrontabili byte per byte |
| Avvicinamento a `talec` in TALE | La futura parte anteriore può produrre un formato piccolo senza incorporare AArch64; la parte posteriore può essere sostituita dietro lo stesso contratto |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare a consumare direttamente TALE-0 | Conserva la fusione fra rappresentazione semantica e ingresso della generazione |
| Usare AArch64 come RI | Impedisce verifiche indipendenti dalla destinazione e anticipa scelte macchina |
| Adottare subito assegnazione singola statica completa | Introduce blocchi, valori phi e trasformazioni non richieste dai dimostratori correnti |
| Creare un involucro opaco attorno a TALE-0 | Non renderebbe osservabile la separazione fra record semantici e provenienza |
| Estrarre una forma tipizzata minima e riusare temporaneamente un adattatore | Ha introdotto il confine nel primo incremento; l'attuazione corrente ha completato la migrazione al consumo diretto |

## 5. Specifica / soluzione

### 5.1 Ruoli distinti

TALE-0 conserva l'esito dell'analisi semantica e la provenienza utile alle
diagnostiche. RIM1 ordina prima i record tipizzati consumati dalla parte
posteriore e colloca la provenienza in coda. AArch64, disposizione della pila,
registri, scostamenti e istruzioni non appartengono a RIM1.

Il primo traduttore conserva le operazioni postfix già tipizzate delle forme
`T0F1`, `T0V1`, `T0S1`, `T0C1`, `T0I1`, `T0D1`, `T0Q1`, `T0L1`, `T0N1` e `T0W1`. Il riuso delle codifiche operative è
deliberato; non autorizza un consumatore a trattare TALE-0 e RIM1 come formati
intercambiabili.

### 5.2 Intestazione RIM1

Tutti gli interi multibyte sono senza segno e little-endian.

| Offset | Dimensione | Campo |
| ---: | ---: | --- |
| 0 | 4 | magia ASCII `RIM1` |
| 4 | 1 | profilo: 0 procedure, 1 locali, 2 selezione, 3 controllo, 4 iterazione, 5 dati minimi, 6 sequenza/testo compatti |
| 5 | 1 | riservato, obbligatoriamente zero |
| 6 | 2 | numero di procedure |
| 8 | 2 | dimensione complessiva dei record tipizzati |
| 10 | 2 | dimensione della provenienza UTF-8 |
| 12 | variabile | record tipizzati autodelimitati |
| successivo | variabile | provenienza UTF-8 |

La dimensione esatta è `12 + dimensione_record + dimensione_provenienza`.
Non sono ammessi byte residui.

### 5.3 Operazioni tipizzate iniziali

| Codice | Operazione | Tipo / effetto |
| ---: | --- | --- |
| 1 | procedura | apre un record con firma e arità |
| 2 | fine procedura | chiude esattamente il record |
| 10 | costante intera | produce `Intero` |
| 11 | parametro risolto | produce il tipo dichiarato |
| 12 | chiamata risolta | consuma gli argomenti e produce `Intero` |
| 13 | somma | consuma due `Intero`, produce `Intero` |
| 14 | restituzione | consuma il risultato della procedura |
| 15 | definizione locale | consuma un valore e inizializza un indice |
| 16 | lettura locale | produce il valore inizializzato |
| 17 | confronto di uguaglianza | consuma due `Intero`, produce un valore logico interno |
| 18 | selezione pura | consuma condizione e due `Intero`, produce `Intero` |
| 19 | diramazione terminale | contiene due flussi autodelimitati, uno solo dei quali viene eseguito |
| 20 | iterazione limitata | contiene indici locali, intervalli di provenienza e un flusso autodelimitato per la riduzione |
| 21 | accesso totalizzato a coppia | consuma due membri, indice e ripiego `Intero`; produce `Intero` senza letture fuori limite |
| 22 | sequenza compatta | produce un descrittore `u64` immutabile di uno…tre byte |
| 23 | lunghezza compatta | consuma il descrittore e produce la lunghezza in byte |
| 24 | accesso compatto totalizzato | consuma descrittore, indice e ripiego; produce il byte o il ripiego |

Archi generali, cicli non limitati, memoria dinamica, record, unioni, sequenze
variabili e testo di lunghezza arbitraria non appartengono a questa versione.

### 5.4 Validazione

Il consumatore valida, prima dell'emissione:

1. magia, profilo e byte riservato;
2. somme delle dimensioni senza letture oltre il file;
3. consumo esatto;
4. numero e autodelimitazione delle procedure;
5. tipi, profondità postfix, arità e indici;
6. inizializzazione dei locali prima dell'uso;
7. dimensioni, tipi finali e ambiti dei due rami;
8. indici, intervalli e corpo autodelimitato dell'iterazione;
9. disponibilità dei quattro operandi e profilo del tag dati;
10. descrittore, profondità e profilo delle operazioni compatte;
11. intervalli nella provenienza UTF-8.

La diagnostica candidata per una forma RIM1 illecita è
`TALE-E-TALEC-RI-FORMA-001`. PNT-0358 propone la sua serializzazione
strutturata `TRD1`, prodotta prima dell'emissione con posizione byte.

### 5.5 Generazione diretta

La parte posteriore accetta RIM1 soltanto dopo la validazione. Validatore ed
emettitore navigano direttamente intestazione, record e provenienza RIM1 senza
ricostruire TALE-0. La routine di andata/ritorno TALE-0 resta disponibile
soltanto come prova di conservazione del significato e non appartiene al
percorso di generazione.

L'attuazione di prodotto dispone inoltre di due stadi Seed separati: il primo
emette la RIM1 canonica osservabile, il secondo valida l'ingresso e produce il
medesimo Mach-O del prodotto monolitico. PNT-0357 propone separatamente il
contratto file esterno → involucro seedbc v1, senza modificare RIM1.

## 6. Proprietà

### 6.1 Proprietà garantite

- confine serializzato distinto da TALE-0 e AArch64;
- rappresentazione di procedure, locali, selezione, controllo terminale,
  iterazione limitata, accesso totalizzato a una coppia intera e sequenza/testo
  compatti;
- validazione autonoma prima della generazione;
- traduzione TALE-0 → RIM1 deterministica;
- andata e ritorno byte-identici nel profilo candidato;
- prodotto AArch64/TALO/Mach-O identico al percorso precedente.

### 6.2 Proprietà non garantite

RIM1 non è una RI generale del linguaggio completo, non adotta assegnazione
singola statica e non rappresenta ancora aggregati nominabili, sequenze
variabili, testo arbitrario o memoria. La sua attuazione non promuove
PNT-0318…0324, PNT-0351…0358 né
questa proposta.

## 7. Verifica

1. I dieci profili TALE-0 candidati producono RIM1 valide.
2. Prodotto Seed e oracolo indipendente coincidono byte per byte.
3. La ricostruzione restituisce la TALE-0 originale byte per byte.
4. Magia, profilo, riservato, dimensioni, record, iterazione, operazioni dati e
   sequenza, troncamento e residui corrotti sono rifiutati.
5. RIM1 e percorso TALE-0 producono lo stesso TALO; una prova dinamica rende
   inaccessibili le routine di ricostruzione durante il consumo RIM1.
6. Il traduttore eseguito dalla macchina di fondazione produce il riferimento
   canonico e il percorso completo termina con stato 42.
7. Gli artefatti `seedbc` restano entro `FILE_CAP` e sono riproducibili.

Tracciabilità: proposta ↔ `src/seed/talec-funzioni.seed` ↔
`vettori/ri-minima/` ↔ `strumenti/verifica-ri-minima-tale.py` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| RIM1 diventa una copia nominale di TALE-0 | Ordine fisico distinto, ruolo dichiarato e consumo diretto provato dinamicamente |
| La provenienza influenza il significato | Record tipizzati precedono la provenienza; gli intervalli servono soltanto a nomi e diagnosi |
| Una ricostruzione TALE-0 rientra accidentalmente nel percorso | La prova sostituisce le routine di conversione con firme incompatibili prima di invocare la parte posteriore |
| Una forma ostile raggiunge l'emettitore | Validazione completa e consumo esatto precedono la generazione diretta |
| La Bozza viene trattata come canone | Stato ripetuto in indice, matrice e documentazione |

## 9. Evoluzione e compatibilità

RIM1 è additiva e non modifica TALE-0, TALO, AArch64 o Mach-O. Una futura
versione che estenda memoria, capacità, ingressi o nuovi tipi deve usare una nuova
magia/versione o una regola di compatibilità esplicita. I nomi tecnici
esistenti restano invariati.

## 10. Profili

Profilo candidato del primo `talec` per Apple Silicon/AArch64/Mach-O. Escluso
dai profili Accettati finché la proposta resta Bozza.

## 11. Domande aperte

1. Forma dei blocchi e degli archi per controllo e cicli generali.
2. Rappresentazione futura di capacità dinamica, ingresso esterno, testo arbitrario, record, unioni
   discriminate e riferimenti.
3. Tassonomia diagnostica più precisa del singolo errore di forma.

## 12. Riferimenti

PNT-0000; PNT-0001 §§19, 40, 50.5; PNT-0005; PNT-0013;
PNT-0318…0324 e PNT-0351…0358 (Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/progetto/MATRICE-DI-CONFORMITA.md`;
`docs/agentic/policy-evidenze.md`.
