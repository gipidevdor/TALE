---
pnt: 0350
titolo: "Rappresentazione intermedia minima tipizzata"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-16
autori:
  - Giacomo Picchiarelli
discussione: null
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
grado: G2
---

# PNT-0350 — Rappresentazione intermedia minima tipizzata

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0350 |
| Titolo | Rappresentazione intermedia minima tipizzata |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0013, PNT-0318…0321 |
| Grado | G2 |
| Stato attuativo | Formato RIM1, traduttore, validatore e percorso macchina candidati completi; la parte posteriore usa ancora un adattatore TALE-0 esplicito; la proposta resta Bozza |

## 2. Abstract

La proposta introduce la **rappresentazione intermedia minima** RIM1 come
confine binario tipizzato, deterministico, serializzabile e indipendente da
AArch64. Il primo profilo rappresenta procedure intere, parametri, chiamate,
locali immutabili, confronto, selezione e diramazione terminale. TALE-0 resta
la rappresentazione semantica proveniente dall'analisi; RIM1 diventa l'ingresso
verificabile della generazione del codice.

## 3. Motivazione

### 3.1 Problema

I candidati PNT-0318…0321 passano direttamente da varianti TALE-0 alla
generazione AArch64. Il significato validato, il flusso e le scelte macchina
sono quindi separati soltanto nel codice, non da un contratto osservabile. Ciò
rende difficile sostituire la parte anteriore, verificare autonomamente la
forma consumata o confrontare due compilatori.

### 3.2 Avanzamento verso l'autocompilazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | I programmi candidati con procedure, locali e controllo possiedono una forma indipendente dal sorgente e dalla macchina |
| Nuova proprietà del compilatore | Produzione, validazione e consumo della RI sono confini separati e confrontabili byte per byte |
| Avvicinamento a `talec` in TALE | La futura parte anteriore può produrre un formato piccolo senza incorporare AArch64; la parte posteriore può essere sostituita dietro lo stesso contratto |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare a consumare direttamente TALE-0 | Conserva la fusione fra rappresentazione semantica e ingresso della generazione |
| Usare AArch64 come RI | Impedisce verifiche indipendenti dalla destinazione e anticipa scelte macchina |
| Adottare subito assegnazione singola statica completa | Introduce blocchi, valori phi e trasformazioni non richieste dai dimostratori correnti |
| Creare un involucro opaco attorno a TALE-0 | Non renderebbe osservabile la separazione fra record semantici e provenienza |
| Estrarre una forma tipizzata minima e riusare temporaneamente un adattatore | Introduce il confine con una migrazione incrementale e verificabile; soluzione proposta |

## 5. Specifica / soluzione

### 5.1 Ruoli distinti

TALE-0 conserva l'esito dell'analisi semantica e la provenienza utile alle
diagnostiche. RIM1 ordina prima i record tipizzati consumati dalla parte
posteriore e colloca la provenienza in coda. AArch64, disposizione della pila,
registri, scostamenti e istruzioni non appartengono a RIM1.

Il primo traduttore conserva le operazioni postfix già tipizzate delle forme
`T0F1`, `T0V1`, `T0S1` e `T0C1`. Il riuso delle codifiche operative è
deliberato; non autorizza un consumatore a trattare TALE-0 e RIM1 come formati
intercambiabili.

### 5.2 Intestazione RIM1

Tutti gli interi multibyte sono senza segno e little-endian.

| Offset | Dimensione | Campo |
| ---: | ---: | --- |
| 0 | 4 | magia ASCII `RIM1` |
| 4 | 1 | profilo: 0 procedure, 1 locali, 2 selezione, 3 controllo |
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

Archi generali, cicli, memoria dinamica, record, unioni, sequenze e testo non
appartengono a questa versione.

### 5.4 Validazione

Il consumatore valida, prima dell'emissione:

1. magia, profilo e byte riservato;
2. somme delle dimensioni senza letture oltre il file;
3. consumo esatto;
4. numero e autodelimitazione delle procedure;
5. tipi, profondità postfix, arità e indici;
6. inizializzazione dei locali prima dell'uso;
7. dimensioni, tipi finali e ambiti dei due rami;
8. intervalli nella provenienza UTF-8.

La diagnostica candidata per una forma RIM1 illecita è
`TALE-E-TALEC-RI-FORMA-001`. Il prodotto attuale la rappresenta con il rifiuto
prima dell'emissione; la serializzazione diagnostica strutturata resta lavoro
successivo.

### 5.5 Generazione e adattatore transitorio

La parte posteriore accetta RIM1 soltanto dopo la validazione. L'attuazione
iniziale ricostruisce internamente una TALE-0 equivalente e riusa l'emettitore
esistente. Tale adattatore è dichiarato, deterministico e coperto da confronto
byte per byte, ma costituisce debito: una parte posteriore RIM1 diretta dovrà
eliminarlo senza cambiare RIM1.

## 6. Proprietà

### 6.1 Proprietà garantite

- confine serializzato distinto da TALE-0 e AArch64;
- rappresentazione di procedure, locali, selezione e controllo terminale;
- validazione autonoma prima della generazione;
- traduzione TALE-0 → RIM1 deterministica;
- andata e ritorno byte-identici nel profilo candidato;
- prodotto AArch64/TALO/Mach-O identico al percorso precedente.

### 6.2 Proprietà non garantite

RIM1 non è una RI generale del linguaggio completo, non adotta assegnazione
singola statica, non rappresenta ancora iterazione, dati composti o memoria e
non elimina l'adattatore TALE-0 della parte posteriore. La sua attuazione non
promuove PNT-0318…0321 né questa proposta.

## 7. Verifica

1. I quattro profili TALE-0 candidati producono RIM1 valide.
2. Prodotto Seed e oracolo indipendente coincidono byte per byte.
3. La ricostruzione restituisce la TALE-0 originale byte per byte.
4. Magia, profilo, riservato, dimensioni, record, troncamento e residui
   corrotti sono rifiutati.
5. RIM1 e percorso diretto producono lo stesso TALO.
6. Il traduttore eseguito dalla macchina di fondazione produce il riferimento
   canonico e il percorso completo termina con stato 42.
7. Gli artefatti `seedbc` restano entro `FILE_CAP` e sono riproducibili.

Tracciabilità: proposta ↔ `src/seed/talec-funzioni.seed` ↔
`vettori/ri-minima/` ↔ `strumenti/verifica-ri-minima-tale.py` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| RIM1 diventa una copia nominale di TALE-0 | Ordine fisico distinto, ruolo dichiarato e futura parte posteriore diretta richiesta |
| La provenienza influenza il significato | Record tipizzati precedono la provenienza; gli intervalli servono soltanto a nomi e diagnosi |
| L'adattatore viene nascosto come completamento | Stato attuativo e §5.5 lo registrano esplicitamente |
| Una forma ostile raggiunge l'emettitore | Validazione completa e consumo esatto precedono la ricostruzione |
| La Bozza viene trattata come canone | Stato ripetuto in indice, matrice e documentazione |

## 9. Evoluzione e compatibilità

RIM1 è additiva e non modifica TALE-0, TALO, AArch64 o Mach-O. Una futura
versione che aggiunga iterazione, memoria o nuovi tipi deve usare una nuova
magia/versione o una regola di compatibilità esplicita. I nomi tecnici
esistenti restano invariati.

## 10. Profili

Profilo candidato del primo `talec` per Apple Silicon/AArch64/Mach-O. Escluso
dai profili Accettati finché la proposta resta Bozza.

## 11. Domande aperte

1. Forma dei blocchi e degli archi quando verrà incorporata l'iterazione.
2. Strategia per eliminare l'adattatore e consumare RIM1 direttamente.
3. Rappresentazione futura di record, unioni discriminate e riferimenti.
4. Contratto della diagnostica strutturata del validatore.

## 12. Riferimenti

PNT-0000; PNT-0001 §§19, 40, 50.5; PNT-0005; PNT-0013;
PNT-0318…0321 (Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/progetto/MATRICE-DI-CONFORMITA.md`;
`docs/agentic/policy-evidenze.md`.
