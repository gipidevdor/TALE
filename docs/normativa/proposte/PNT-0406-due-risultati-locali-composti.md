---
pnt: 0406
titolo: "Due risultati locali composti"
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
  - 0363
  - 0364
  - 0365
  - 0366
  - 0392
  - 0393
  - 0405
grado: G2
---

# PNT-0406 — Due risultati locali composti

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0406 |
| Titolo | Due risultati locali composti |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0393, PNT-0405 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta consente a `principale` di conservare due valori
`RisultatoIntero`, prodotti da funzioni nullarie distinte, in due legami
immutabili e di totalizzarli in ordine: il primo successo viene restituito,
altrimenti viene esaminato il secondo risultato, infine viene usato un
ripiego `Intero`. Identità, tipo e ordine dei due valori restano osservabili
in TALE-0, T0Z1 e RIG1. ABI e formati binari restano invariati.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni che conservano due esiti composti locali e ne applicano una priorità esplicita |
| Proprietà del compilatore | Due valori `Somma[Intero,Intero]` restano distinti fra chiamate, legami e due analisi totali successive |
| Avvicinamento a `talec` in TALE | Una fase può mantenere separati gli esiti di due sottoprocedure, come analisi primaria e alternativa, prima di scegliere il valore utile |

PNT-0393 prova un solo risultato locale. PNT-0405 prova il trasporto di un
risultato composto attraverso un'unione, ma non la coesistenza di due risultati
indipendenti nello stesso ambiente. Senza questo incremento un abbassatore
potrebbe aliasare le due chiamate, riesaminare il primo valore al posto del
secondo o invertire la priorità e superare comunque le regressioni precedenti.

La modifica è osservabile nei due legami T0Z1 e nelle due destinazioni di
chiamata RIG1; richiede pertanto una proposta dedicata.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Annidare direttamente le due chiamate dentro `recupera` | Non prova due legami composti simultaneamente vivi; respinta |
| Convertire subito ciascun risultato in un intero | Perde variante, contenuto e identità tipata prima della scelta; respinta |
| Riutilizzare una sola destinazione per entrambe le chiamate | Impedisce di distinguere i risultati e rende l'ordine dipendente dalla sovrascrittura; respinta |
| Due legami e due `salta_somma` ordinati | Mantiene valori, tipi e priorità espliciti con i costrutti già codificati; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il vettore canonico è:

```text
funzione iniziale() restituisce RisultatoIntero.
restituisce errore(7).
funzione alternativo() restituisce RisultatoIntero.
restituisce successo(42).
funzione principale() restituisce Intero.
sia primo: RisultatoIntero = iniziale().
sia secondo: RisultatoIntero = alternativo().
restituisce recupera(primo, recupera(secondo, 24)).
```

Il vettore è
[`due-risultati-locali-composti.tale`](../vettori/nucleo-semantico/due-risultati-locali-composti.tale).
Le due funzioni produttrici devono essere nullarie, distinte e restituire
`RisultatoIntero`; i legami hanno indici zero e uno e vengono eliminati nello
stesso ordine. Il ripiego finale è un letterale `Intero` nel dominio
`0…65535`.

Entrambi gli inizializzatori vengono valutati, in ordine lessicale, prima del
primo `recupera`. La proposta non introduce inizializzazione pigra: l'ordine
dei recuperi stabilisce la priorità dei valori già prodotti.

### 5.2 TALE-0 e T0Z1

TALE-0 conserva due nodi `legame`: l'indice zero inizializza `primo` con
`iniziale()`, l'indice uno inizializza `secondo` con `alternativo()`. Il corpo
contiene due `recupero_risultato` annidati e riferimenti locali composti agli
indici zero e uno. La T0Z1 canonica misura 176 byte.

Il produttore Seed accetta soltanto il profilo chiuso descritto in §5.1. Il
decodificatore controlla tipo dell'inizializzatore, indici, firme delle
applicazioni, distinzione delle dichiarazioni, riferimenti e ripiego.

### 5.3 RIG1

Le due funzioni produttrici mantengono la rappresentazione
`Somma[Intero,Intero]`. `principale` contiene cinque blocchi ordinati:

1. `ingresso` chiama `iniziale` in `%0`, chiama `alternativo` in `%1` e
   applica `salta_somma` a `%0`;
2. `successo_iniziale` restituisce il contenuto del primo risultato;
3. `errore_iniziale` riceve il primo codice e applica `salta_somma` a `%1`;
4. `successo_alternativo` restituisce il contenuto del secondo risultato;
5. `errore_alternativo` riceve il secondo codice e restituisce il ripiego.

Le destinazioni `%0` e `%1` sono entrambe composte e distinte. Il secondo uso
è lecito nel blocco `errore_iniziale` perché `ingresso` domina il blocco e la
chiamata alternativa è già stata valutata. La RIG1 canonica misura 330 byte.

### 5.4 ABI e risorse

I risultati composti continuano a usare `X0` per la variante e `X1` per il
contenuto. `principale` possiede sette destinazioni e nessun parametro; il
fotogramma riserva quattordici posizioni da sedici byte. Le celle secondarie
dei risultati `%0` e `%1` sono distinte e restano entro il limite corrente.

Non cambiano la codifica T0Z1/RIG1, i numeri delle operazioni, TALO, Mach-O o
il limite `FILE_CAP` di 65.536 byte.

## 6. Proprietà

### 6.1 Proprietà garantite

- due chiamate produttrici eseguite una volta e in ordine lessicale;
- due legami locali composti con indici e riferimenti distinti;
- priorità del primo successo sul secondo;
- esame del secondo risultato soltanto lungo il ramo d'errore del primo;
- ripiego finale soltanto quando entrambi i risultati sono errori;
- due destinazioni composte RIG1 senza alias;
- dominanza del secondo risultato sul blocco che lo analizza;
- uscite discriminanti 42, 30 e 24;
- byte-identità Seed/oracolo a ogni confine;
- ABI e formati precedenti invariati.

### 6.2 Proprietà non garantite

Restano esclusi più di due risultati locali, produttori con parametri,
inizializzazione pigra, effetti osservabili fra le due chiamate, componenti
diverse da `Intero`, somme annidate, mutabilità, cicli RI e `phi` generali.

## 7. Verifica

La verifica deve dimostrare:

1. due legami T0Z1 composti, ordinati e riferiti separatamente;
2. due chiamate RIG1 con destinazioni `%0` e `%1` e procedure distinte;
3. primo `salta_somma` su `%0` e secondo su `%1`;
4. dominanza del valore `%1` nel blocco `errore_iniziale`;
5. rifiuto di tipi, indici, firme, destinazioni e riferimenti incompatibili;
6. byte-identità fra prodotto Seed e oracolo per T0Z1, RIG1, AArch64, TALO e Mach-O;
7. uscite RI e native 42, 30 e 24;
8. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 331 byte; SHA-256 `14ae34117ebfbb78590b7d6cb8a17c68871d7f5de7de3b370191a0994b2f8b28` |
| T0Z1 | 176 byte; SHA-256 `15386cd065973395cd4a976922c9df9e96bea63ebe3f9d9cf8c50c88119f6237`; byte-identica fra Seed e oracolo |
| RIG1 | 330 byte; SHA-256 `8d904497adc9db29b3a9dfa9a4b988905e90a5774c5cdbba14966993ae36261b` |
| Codice AArch64 | 316 byte; SHA-256 `bbce0e2bdaa7c6791a853a23636b3b5c87ea046fc8a289effe833f03113405f4` |
| TALO | 585 byte; SHA-256 `8063cf7b45a31657ba363d017cc64b62334c581eb40d51ccaa12c150ba6cdc9d` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `bb6969bfa5e29b64b68a8a00707bfe70c95321a52a14b03f4cc3a124f2f88c81`; uscita nativa 42 |
| Simboli | `_inizio` 0, `iniziale` 12, `alternativo` 80, `principale` 148 |
| Risorse `principale` | 7 destinazioni, 0 parametri; 14 posizioni riservate, celle composte secondarie distinte |
| Stadi Seed osservabili | TALE→T0Z1 22.059 byte; T0Z1→RIG1 3.378; RIG1→TALO 35.665; TALO→Mach-O 7.156 |
| Variante primo successo | T0Z1/RIG1/TALO 176/330/585 byte; uscita nativa 30 |
| Variante doppio errore | T0Z1/RIG1/TALO 176/330/585 byte; uscita nativa 24 |
| Prodotti Seed persistenti | TALE-0 51.589; RIG1 14.646; validatore 36.415; backend 36.453; collegatore 8.300 byte |
| Prove negative dedicate | Cinque sorgenti nell'oracolo, cinque sorgenti Seed, otto T0Z1 Seed e cinque RI nell'oracolo; altre otto corruzioni T0Z1/RIG1 nella catena completa |

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0406 restano Bozze. I rischi principali sono
aliasare `%0` e `%1`, invertire le chiamate, usare nuovamente `%0` nella
seconda analisi, perdere una cella del risultato o accettare riferimenti locali
fuori indice. Le uscite 42/30/24, il confronto byte-esatto e le prove ostili
discriminano questi difetti.

La valutazione anticipata del secondo produttore è intenzionale nel profilo
puro corrente. Un futuro sistema di effetti dovrà definire separatamente se
e quando tale valutazione possa diventare pigra.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti prodotti per PNT-0392…0405 restano byte-identici.
PNT-0407 propone l'inoltro simultaneo dei due risultati come parametri
composti. Un incremento ulteriore può aggiungere componenti eterogenee. Oltre
due valori, effetti e
inizializzazione pigra richiedono una proposta dedicata.

## 10. Profili

Il profilo sorgente richiede le tre funzioni nullarie canoniche, due produttori
distinti, due legami `RisultatoIntero` negli indici zero e uno e i due recuperi
annidati nell'ordine descritto. Il profilo RIG1 richiede tre procedure e il
grafo a cinque blocchi di §5.3.

## 11. Domande aperte

1. Più di due risultati composti locali.
2. Passaggio di più di due risultati composti a un'altra procedura.
3. Componenti eterogenee o `Risultato[T, E]` generale.
4. Valutazione pigra quando saranno introdotti effetti osservabili.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0406 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
