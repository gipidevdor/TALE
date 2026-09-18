---
pnt: 0432
titolo: "Firma binaria nell'invocazione comune"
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
  - 0414
  - 0428
  - 0429
  - 0430
  - 0431
grado: G2
---

# PNT-0432 — Firma binaria nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0432 |
| Titolo | Firma binaria nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329…0336, PNT-0414, PNT-0428…0431 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta porta la firma binaria omogenea PNT-0336 nella stessa invocazione
pubblica delle PNT-0428…0431. La libreria `matematica` esporta anche
`somma(x: Intero, y: Intero)`; la TALI registra le arità `[1,1,0,2]` e il
principale `somma(20, 22)` dispone gli argomenti, nell'ordine sorgente, nei
registri ABI `X0` e `X1` prima della `CALL26`.

Comando, TALI v1, TALO e Mach-O restano invariati. Non vengono introdotti
profili pubblici, selettori, discriminanti, opzioni o formati. Firma e ordine
degli argomenti sono verificati e consumati negli stadi Seed; lo strumento
ospitante coordina soltanto prodotti già materializzati.

## 3. Motivazione

PNT-0431 rende operativa l'arità zero, ma il comando comune non prova ancora
un servizio che riceve più valori né il secondo registro ABI. PNT-0336 contiene
già i prodotti Accettati per il minimo caso binario e permette di estendere la
catena senza inventare una semantica parallela.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli che consumano un servizio binario intero fra unità compilate separatamente |
| Nuova proprietà del compilatore | La firma TALI governa due argomenti ordinati e il codegen `X0`/`X1` |
| Avvicinamento a `talec` in TALE | Gli stadi del compilatore possono combinare due valori attraverso un'interfaccia di modulo verificata |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Abbassare `somma(a,b)` a chiamate unarie | Perde il contratto binario e non prova `X1`; respinta |
| Selezionare il caso con un'opzione pubblica | Ricrea un profilo operativo; respinta |
| Verificare arità e ordine nello strumento ospitante | Sposta semantica TALE fuori dal prodotto Seed; respinta |
| Integrare i prodotti PNT-0336 nei quattro stadi pubblici | Conserva formati e responsabilità; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso

L'interfaccia resta:

```text
talec libreria-firme-binarie.tale principale-somma.tale -o programma
```

La libreria dichiara le quattro esportazioni PNT-0336 e il principale importa
`matematica.somma`. Il riconoscimento avviene dal contenuto dei due sorgenti
dentro gli stadi Seed. I quattro piani PNT-0430 e la firma nullaria PNT-0431
restano validi e byte-identici.

### 5.2 TALI e oggetti separati

| Prodotto | Proprietà | Dimensione |
| --- | --- | ---: |
| TALI `matematica` | firme `[1,1,0,2]`, tipi parametro `[1,1,0,1]` | 126 byte |
| TALO libreria | quattro definizioni, inclusa `_somma` a offset 24 | 297 byte |
| TALO principale | `MOVZ X0,#20`, `MOVZ X1,#22`, `CALL26 _somma` | 264 byte |

Il compilatore del principale accetta `somma(20, 22)` soltanto quando il record
TALI dichiara arità due, risultato `Intero` e parametro omogeneo `Intero`. La
forma `somma(20)` è un errore di sorgente; una TALI che dichiara `somma` unaria
è un errore d'interfaccia. `--conserva-prodotti-modulari` conserva esattamente i
tre prodotti della tabella.

### 5.3 Collegamento

Il collegatore riconosce integralmente la coppia TALO PNT-0336, risolve
`_somma` all'offset 44 del codice collegato ed emette `BL +9`. Oggetti delle
famiglie PNT-0430, PNT-0431 e PNT-0432 non possono essere incrociati: una coppia
non prevista dai prodotti Accettati è rifiutata prima del collegamento.

Il Mach-O pre-firma misura 20.480 byte, ha SHA-256
`abec7fd380fa3109e1c2336325f7157df86a74761e29e6d05813ca9411be17d4`
e, firmato ad hoc, termina con stato `42`.

### 5.4 Diagnostica

Restano i codici TFD1 delle PNT-0428…0431:

- sorgente libreria non riconosciuto → `TALE-E-TALEC-INTERFACCIA-LIBRERIA-001`;
- chiamata binaria sintatticamente incoerente → `TALE-E-TALEC-INTERFACCIA-PRINCIPALE-001`;
- arità, tipo o nome TALI incoerenti → `TALE-E-TALEC-INTERFACCIA-TALI-001`;
- TALO corrotto, rilocazione errata o coppia incompatibile → `TALE-E-TALELD-INTERFACCIA-OGGETTI-001`.

## 6. Proprietà

- l'arità TALI viene consumata prima della generazione del TALO;
- l'ordine sorgente `20, 22` coincide con i registri `X0`, `X1`;
- TALI e i due TALO restano osservabili, separati e conservabili;
- i prodotti coincidono byte per byte con gli oracoli PNT-0336;
- le famiglie di oggetti incompatibili sono rifiutate esplicitamente;
- lo strumento ospitante classifica soltanto forme e dimensioni dei prodotti;
- i percorsi PNT-0430/0431 e le relative diagnostiche non cambiano;
- non viene definito alcun nuovo profilo pubblico.

## 7. Verifica

1. Produrre due volte TALI e TALO dal comando pubblico e confrontarli con gli
   oracoli indipendenti PNT-0336.
2. Verificare firme `[1,1,0,2]`, TALO 297/264 e istruzioni `X0`/`X1` ordinate.
3. Eseguire i quattro stadi sulla macchina Seed e confrontarli con l'interprete.
4. Firmare ed eseguire il Mach-O, ottenendo stato `42`.
5. Rifiutare `somma(20)`, arità TALI alterata, CRC, rilocazioni e coppie di
   oggetti incompatibili con diagnostica TFD1.
6. Rieseguire integralmente le regressioni PNT-0331…0336.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore TALI pubblico SeedBC alla PNT-0432 | 9.477 byte; SHA-256 `72cfe8ca2e747d671f9fe448d01ca37a8d17c01d6ea029c9f4b049eb19a468c0` |
| Compilatore libreria pubblico SeedBC alla PNT-0432 | 7.445 byte; SHA-256 `7a7eddbc91e7711352b16eef1923c5fec5d217f79f9a3effb0de0fca2759cfea` |
| Compilatore principale pubblico SeedBC | 10.088 byte; SHA-256 `ab96645f6dc77089d87d051af387a1cbc5ec8203914dcfb2f31ba06a160a4d21` |
| Collegatore pubblico SeedBC | 12.560 byte; SHA-256 `33fcbd5f7d467e93b6d98cc5228eed54a790ea509d90bb2451d8e8ab2624b1ca` |
| TALI firme binarie | 126 byte; SHA-256 `8cfd3819776b36b5722a129978287172e85f4572363918c29bba2604a65b702a` |
| TALO libreria binaria | 297 byte; SHA-256 `d5a1dd5502ce41944bb58ec6cf034afd55d361fdc8c3bfd184cf1ffad1af9d9c` |
| TALO principale binario | 264 byte; SHA-256 `cde8fa742b3532867cc7a0ab41dcac8fda48ac523675df388a217e5479a00e31` |

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-pubblica.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-firme-binarie,principale-somma}.tale`;
prova ↔ `strumenti/verifica-interfaccia-pubblica-tale.py`; macchina Seed ↔
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| I due argomenti vengono scambiati | Letterali distinti e confronto byte per byte del TALO |
| `X1` non viene predisposto | Verifica delle istruzioni esatte prima della chiamata |
| Una firma alterata viene accettata per nome | Mutazioni di arità e tipo con CRC valido |
| Oggetti di famiglie diverse vengono collegati | Prove incrociate e confronto integrale dei TALO |

## 9. Evoluzione e compatibilità

PNT-0433 porta nello stesso comando le tre unità PNT-0337, conservando due
TALI e tre TALO distinti. Il prossimo incremento utile è PNT-0338. PNT-0432
non modifica le codifiche 0/1 né i prodotti PNT-0430/0431.

## 10. Profili

Non viene definito alcun nuovo profilo pubblico.

## 11. Riferimenti

- [PNT-0334](PNT-0334-importi-parametrici-guidati-tali.md)
- [PNT-0335](PNT-0335-firme-nullarie-interfaccia-tali.md)
- [PNT-0336](PNT-0336-firma-binaria-omogenea-tali.md)
- [PNT-0431](PNT-0431-firme-nullarie-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
