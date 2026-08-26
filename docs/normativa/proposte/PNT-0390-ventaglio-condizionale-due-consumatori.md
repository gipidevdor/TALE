---
pnt: 0390
titolo: "Ventaglio condizionale di due consumatori"
stato: Bozza
tipo: Standard
creata: 2026-08-26
aggiornata: 2026-08-26
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0318
  - 0321
  - 0360
  - 0363
  - 0364
  - 0365
  - 0366
  - 0367
  - 0369
  - 0389
grado: G2
---

# PNT-0390 — Ventaglio condizionale di due consumatori

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0390 |
| Titolo | Ventaglio condizionale di due consumatori |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0321, PNT-0360, PNT-0363…0367, PNT-0369, PNT-0389 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato; resta Bozza |

## 2. Abstract

La proposta compone il ventaglio interprocedurale di PNT-0389 con
l'alternativa non stretta. Lo stesso parametro formale `Intero` è disponibile
in due blocchi esclusivi; ciascun blocco lo legge in un valore virtuale locale
e lo consegna a un consumatore unario distinto, ma soltanto il ramo selezionato
viene eseguito. I risultati confluiscono in un parametro di blocco `Intero` e
proseguono come un solo valore.

La capacità riusa i tag T0Z1 e le istruzioni RIG1 esistenti. Non aggiunge tipi,
formati, effetti, regole ABI o istruzioni macchina.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Trasformazioni pure che instradano un valore verso uno solo di due consumatori interprocedurali |
| Proprietà del compilatore | L'identità dello stesso parametro formale è preservata in due blocchi mutuamente esclusivi e i risultati sono riuniti con lo stesso tipo |
| Avvicinamento a `talec` in TALE | Uno stadio può scegliere una sola analisi per un nodo e continuare con un esito uniforme senza eseguire il percorso escluso |

Un terzo consumatore incondizionato aumenterebbe soprattutto una cardinalità.
Il ventaglio condizionale introduce invece una proprietà osservabile nuova:
la non strettezza delle chiamate poste nei due rami.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Valutare entrambi i consumatori e selezionarne il risultato | Perde la non strettezza e può duplicare lavoro o effetti futuri; respinta |
| Duplicare la procedura di scelta presso ogni chiamante | Nasconde dominanza e unione interprocedurale; respinta |
| Aggiungere una nuova istruzione RIG1 | I blocchi, `salta_se`, `salta_con` e `parametro_blocco` esprimono già il profilo; respinta |
| Comporre alternativa e chiamate esistenti | Minima estensione semantica verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento canonico contiene cinque funzioni pure, in ordine:

1. un produttore unario `incrementa`;
2. due consumatori unari distinti `aumenta` e `raddoppia`;
3. `scegli`, con due parametri `Intero`, che confronta il selettore con zero;
4. `principale`, nullaria, che passa il risultato del produttore e il
   selettore alla procedura di scelta.

Il ramo vero di `scegli` chiama il primo consumatore con il parametro valore;
il ramo falso chiama il secondo con lo stesso parametro. I due rami devono
avere tipo `Intero`. Il vettore canonico usa nomi e corpi distinti e non
contiene il produttore, entrambi i consumatori o un valore sostitutivo nello
stesso ramo; alias e inversioni restano programmi validi usati come
discriminanti, non forme canoniche del dimostratore.

### 5.2 Semantica

La condizione viene valutata prima della scelta. Viene valutata esattamente una
fra le due chiamate consumatrici. Il valore selezionato attraversa l'unione e
diventa il risultato di `scegli`.

Nel vettore canonico `incrementa(20)` produce 21; il selettore uno sceglie
`raddoppia(21)` e restituisce 42. Il selettore zero sceglie `aumenta(21)` e
restituisce 24. Scambiare i consumatori produce rispettivamente 24 e 42 nei
due casi e deve restare distinguibile.

### 5.3 Confini centrali

La T0Z1 usa l'alternativa tipata esistente nella quarta funzione. La RIG1 di
`scegli` contiene quattro blocchi: ingresso con confronto e `salta_se`; due
rami con una sola chiamata ciascuno e `salta_con`; unione con un solo
`parametro_blocco Intero` e restituzione.

Due istruzioni `parametro`, una per ramo, leggono entrambe l'indice formale zero
e definiscono valori virtuali locali distinti, usati come argomenti delle due
chiamate. Non sono ammesse chiamate consumatrici nel blocco d'ingresso o due
chiamate nello stesso ramo.

### 5.4 Stadi osservabili e ponte storico

Sorgente, T0K1 di migrazione, T0Z1, RIG1, TALO e Mach-O sono materializzati fra
stadi Seed separati, osservabili e confrontabili byte per byte. T0K1 resta un
ponte storico di bootstrap: questa proposta non lo promuove a confine canonico
e il significato centrale candidato continua a essere T0Z1.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti osservabili;
- valutazione di un solo consumatore per invocazione;
- identità dello stesso parametro formale nei due blocchi esclusivi;
- consumatori, blocchi, chiamate e destinazioni distinti;
- unione tipata con un solo parametro `Intero`;
- verifica di nomi, tipi, arità, riferimenti e flusso prima del backend;
- conservazione del risultato 42 fino all'esecuzione nativa.

### 6.2 Proprietà non garantite

La proposta non definisce più di due rami, condizioni composte, effetti,
mutabilità, somme come risultati di procedura, provenienza autenticata nelle
diagnostiche o un contratto generale di risorse per grafi condizionali.

## 7. Verifica

Il vettore `vettori/nucleo-semantico/ventaglio-condizionale-due-consumatori.tale`
deve attraversare:

```text
TALE → T0K1 di migrazione → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte fra prodotto Seed e oracoli ai confini T0Z1,
   RIG1, TALO e Mach-O;
2. quattro blocchi RIG1 nella funzione `scegli`;
3. una chiamata consumatrice distinta in ciascun ramo;
4. due letture dell'indice formale zero, con valori virtuali locali distinti,
   usate come argomenti delle rispettive chiamate;
5. assenza di chiamate consumatrici nel blocco d'ingresso;
6. un solo parametro di unione e uscita RI/nativa 42;
7. esecuzione della variante vera con uscita 24;
8. discriminazione di rami coincidenti e inversioni; rifiuto di tipi, arità,
   riferimenti, destinazioni e dimensioni illeciti.

Evidenza eseguita il 2026-08-26:

| Confine | Misura / esito |
| --- | --- |
| Sorgente canonico | 483 byte |
| T0K1 di migrazione | 620 byte, prodotto da uno stadio Seed separato |
| T0Z1 | 337 byte, byte-identica all'oracolo |
| RIG1 | 438 byte, round-trip canonico e byte-identica all'oracolo |
| TALO | 816 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Esecuzione RI / nativa | 42 / 42; variante con selettore zero 24 |
| Stadi seedbc separati | 42.744 / 13.092 / 14.546 / 25.407 / 8.080 byte |

Gli stadi restano tutti sotto il limite di 65.536 byte senza aumentarlo. Otto
ingressi sorgente fuori profilo e otto corruzioni T0Z1 specifiche verificano
nomi, firme, destinazioni, arità, indici, dimensioni e tipo dell'alternativa.
La suite condivisa raggiunge 45 forme T0Z1, quindici prodotti diretti più il
percorso condizionale, sedici varianti dirette più quella condizionale, 205
controlli sorgente/storici e 78 T0Z1 ostili; l'abbassatore RIG1 rifiuta 71
T0Z1 ostili. L'oracolo generale conserva 60 positivi e 61 negativi.

La corruzione del tipo della testata dell'alternativa ha rivelato che
l'abbassatore verificava forma e dimensioni ma non l'uguaglianza con il tipo di
risultato dichiarato. Il controllo è stato aggiunto prima dell'abbassamento;
la RIG1 canonica e il relativo SHA-256 sono rimasti invariati:
`c7ba262181af595871d70966af78b6824e9615d9db2caec54470dbcc6974b841`.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

Le dipendenze semantiche e questa proposta restano Bozze. Il rischio principale
è confondere la selezione pura, che valuta entrambi i valori, con il controllo
non stretto: le prove devono ispezionare il grafo RIG1 e non soltanto l'uscita.

## 9. Evoluzione e compatibilità

PNT-0391 propone e attua come candidato l'eliminazione di T0K1 dal percorso
osservabile, conservandolo soltanto come oracolo storico. La generalizzazione
della struttura dei rami e i risultati d'errore tipati restano incrementi
distinti e non sono implicati da questa proposta.

## 10. Profili

Cinque funzioni pure; produttore e consumatori unari; selettore binario;
principale nullaria; alternativa non stretta con due chiamate e unione
`Intero`.

## 11. Domande aperte

1. Risultati d'errore e somme interprocedurali.
2. Provenienza autenticata e contratto generale di risorse del grafo.
3. Eliminazione delle rappresentazioni temporanee storiche interne al parser.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0321, PNT-0360, PNT-0363…0367,
PNT-0369, PNT-0389, questa proposta e PNT-0391 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
