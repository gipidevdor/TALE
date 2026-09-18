---
pnt: 0433
titolo: "Tre unità nell'invocazione comune"
stato: Bozza
tipo: Standard
creata: 2026-09-01
aggiornata: 2026-09-01
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0004
  - 0005
  - 0013
  - 0316
  - 0329
  - 0330
  - 0331
  - 0332
  - 0333
  - 0334
  - 0335
  - 0336
  - 0337
  - 0414
  - 0428
  - 0429
  - 0430
  - 0431
  - 0432
grado: G2
---

# PNT-0433 — Tre unità nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0433 |
| Titolo | Tre unità nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329…0337, PNT-0414, PNT-0428…0432 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta porta le tre unità PNT-0337 nella stessa invocazione pubblica di
`talec`. Due librerie sorgente, `algebra` e `matematica`, producono due TALI e
due TALO autonomi; `applicazione` consuma entrambe le interfacce, produce il
terzo TALO e il collegatore genera il Mach-O deterministico.

Non viene introdotto un profilo, un contenitore multi-TALI o un nuovo formato.
L'ordine esplicito degli ingressi è parte del contratto del comando e tutti i
prodotti coincidono byte per byte con PNT-0337 Accettata.

## 3. Motivazione

PNT-0428…0432 rendono pubblica la compilazione separata di una libreria e un
principale, ma non attraversano ancora più di un confine di dipendenza. La
prova Accettata PNT-0337 contiene già il minimo caso con due fornitori distinti
e permette di estendere il comando senza duplicare semantica nell'ospite.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Applicazioni che compongono servizi esportati da due unità compilate separatamente |
| Nuova proprietà del compilatore | Due TALI vengono validate separatamente e tre TALO vengono collegati per nome |
| Avvicinamento a `talec` in TALE | Le future fasi del compilatore possono vivere in più unità con dipendenze osservabili |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Fondere le due TALI in un contenitore nuovo | Cambierebbe il confine Accettato senza necessità; respinta |
| Collegare direttamente il prodotto monolitico PNT-0337 | Nasconderebbe compilazione separata e prodotti intermedi; respinta |
| Interpretare nomi, firme e rilocazioni nell'ospite | Sposterebbe semantica fuori dal prodotto Seed; respinta |
| Invocare stadi Seed separati e conservare cinque prodotti | Mantiene responsabilità e byte canonici; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso e ordine

L'invocazione è:

```text
talec algebra.tale matematica.tale applicazione.tale -o programma
```

I tre ingressi sono ordinati e hanno ruolo esplicito. Lo scambio delle due
librerie o un sorgente non riconosciuto è rifiutato con diagnostica TFD1.

### 5.2 Prodotti conservabili

`--conserva-prodotti-modulari DIRECTORY` conserva:

| Percorso | Prodotto | Dimensione |
| --- | --- | ---: |
| `algebra.tali` | interfaccia unaria di `algebra` | 62 byte |
| `matematica.tali` | interfaccia binaria di `matematica` | 60 byte |
| `algebra.talo` | oggetto di `algebra` | 173 byte |
| `matematica.talo` | oggetto di `matematica` | 168 byte |
| `applicazione.talo` | oggetto principale con due `CALL26` | 316 byte |

Il principale dispone `19` in `X0`, chiama `_incrementa`, dispone `22` in
`X1` e chiama `_somma`. Il collegatore risolve entrambe le rilocazioni, produce
un TALO collegato da 201 byte incorporato nello stadio Seed e un Mach-O
pre-firma da 20.480 byte che termina con stato `42` dopo la firma ad hoc.

### 5.3 Responsabilità

Gli stadi Seed riconoscono i sorgenti, producono e validano TALI e TALO e
collegano i simboli. Lo strumento ospitante materializza gli ingressi, esegue
gli stadi e conserva i byte ottenuti; non interpreta firme, nomi o rilocazioni.
`--conserva-ri` non si applica alla catena TALI/TALO.

### 5.4 Diagnostica

Restano i codici pubblici esistenti:

- sorgente libreria non riconosciuto → `TALE-E-TALEC-INTERFACCIA-LIBRERIA-001`;
- sorgente principale non riconosciuto → `TALE-E-TALEC-INTERFACCIA-PRINCIPALE-001`;
- TALI assente, scambiata, corrotta o con firma errata → `TALE-E-TALEC-INTERFACCIA-TALI-001`;
- TALO corrotto, scambiato o incompatibile → `TALE-E-TALELD-INTERFACCIA-OGGETTI-001`.

## 6. Proprietà

- due TALI e tre TALO restano osservabili e autonomi;
- i prodotti PNT-0337 non vengono reinterpretati né ricodificati;
- identità di modulo, simbolo, arità e tipo sono consumate negli stadi Seed;
- le due rilocazioni vengono risolte verso oggetti distinti;
- l'ordine degli argomenti `incrementa(19), 22` conserva l'ABI `X0`/`X1`;
- ripetere l'invocazione produce gli stessi byte pre-firma;
- i percorsi a uno e due ingressi restano invariati;
- non viene definito alcun nuovo profilo pubblico.

## 7. Verifica

1. Confrontare due TALI, tre TALO e Mach-O con gli oracoli PNT-0337.
2. Eseguire ogni stadio separato nell'interprete e nella macchina Seed.
3. Ripetere il comando e confrontare byte per byte tutti i prodotti pre-firma.
4. Firmare ed eseguire il Mach-O, ottenendo stato `42`.
5. Rifiutare interfacce e oggetti scambiati, CRC/firma errati e sorgenti troncati.
6. Rieseguire integralmente le regressioni PNT-0331…0337.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore TALI pubblico SeedBC | 12.085 byte; SHA-256 `9724bad64a2d0f9a6aa7a80c38874bc71e0fa0de1313b7587a4108b6ad45c04e` |
| Compilatore libreria pubblico SeedBC | 8.691 byte; SHA-256 `29e3998b0d7f447bdded821903f15786edb128e250fea13567cbaba2909d4ff3` |
| Compilatore principale a due TALI SeedBC | 5.786 byte; SHA-256 `7316311f76cb7b9446ab8e72d451d595f381e90d6434197719f55c66050d76a2` |
| Collegatore a tre TALO SeedBC | 10.068 byte; SHA-256 `53ee742a0b5be09693244d3a6cb28387c692607565d6e0677a471e4f3c0092b3` |
| TALI `algebra` / `matematica` | 62 / 60 byte; SHA-256 `c60c1d60b33d15da5a677cdaeaf4a8f4db6991f95b02a9f939288e34002883bd` / `0691205b53f7ebba67c134e8fc944010cd7b66babe55b3b587077230e8b90d4a` |
| TALO `algebra` / `matematica` / `applicazione` | 173 / 168 / 316 byte; SHA-256 `10fd7e790ea1163c4589480c3ab94c11a11964d15e5254dbba48b5a77e9ec28f` / `7a9450c3eed563164d9d6baf838a175d1dc6d988784939b6fd1985784581bd40` / `362a840a26d442736f68ae24cc1f0edf9fc5688d7907e7edf9ef818cb2943d72` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `e7af9c5e71997dd8e9348cffa993623228c079150c4b8202d14ad384af3b1e3b` |

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-pubblica.seed` e
`src/seed/talec-tre-moduli.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-algebra,libreria-matematica-somma,principale-tre-moduli}.tale`;
prova ↔ `strumenti/verifica-interfaccia-pubblica-tale.py`; macchina Seed ↔
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Le due TALI vengono attribuite al modulo errato | Validazione separata del nome modulo e prova di scambio |
| I prodotti vengono fusi per comodità | Cinque file distinti conservati e confrontati |
| Il coordinatore ospite assume semantica | Decisioni e rifiuti restano nelle procedure Seed |
| Regressione dei percorsi precedenti | Prove pubbliche e dedicate PNT-0331…0337 |

## 9. Evoluzione e compatibilità

PNT-0434 integra la dipendenza transitiva PNT-0338 nello stesso comando,
continuando a conservare interfacce e oggetti distinti. PNT-0433 non
generalizza quantità o ordinamento a un grafo arbitrario.

## 10. Profili

Non viene definito alcun nuovo profilo pubblico.

## 11. Riferimenti

- [PNT-0337](PNT-0337-collegamento-tre-moduli-due-interfacce.md)
- [PNT-0432](PNT-0432-firma-binaria-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
