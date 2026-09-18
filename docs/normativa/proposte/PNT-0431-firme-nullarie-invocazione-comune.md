---
pnt: 0431
titolo: "Firme nullarie nell'invocazione comune"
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
  - 0414
  - 0428
  - 0429
  - 0430
grado: G2
---

# PNT-0431 — Firme nullarie nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0431 |
| Titolo | Firme nullarie nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329…0335, PNT-0414, PNT-0428…0430 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta porta la firma nullaria PNT-0335 nella stessa invocazione pubblica
delle PNT-0428…0430. Una libreria può esportare `incrementa`, `raddoppia` e
`costante`; la TALI registra le arità `[1,1,0]` e il principale che chiama
`costante()` produce una `CALL26` senza predisporre un argomento in `X0`.

Il comando, TALI v1, TALO e Mach-O restano invariati. Non vengono introdotti
profili, selettori, discriminanti, opzioni o formati. L'arità viene verificata
e consumata negli stadi Seed, non nello strumento ospitante.

## 3. Motivazione

PNT-0430 rende parametrica la quantità degli importi, ma tutti i casi pubblici
restano unari. La TALI contiene già la firma: finché il comando comune non
distingue `costante()` da `costante(1)`, quel metadato resta non falsificabile
nel percorso operativo. PNT-0335 fornisce i prodotti Accettati necessari senza
richiedere una nuova codifica.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli che consumano un servizio intero senza argomenti accanto a servizi unari |
| Nuova proprietà del compilatore | L'arità TALI convalida la chiamata e governa la generazione degli argomenti |
| Avvicinamento a `talec` in TALE | Le fasi del compilatore possono esporre interrogazioni nullarie senza convenzioni implicite |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Trattare `costante()` come `costante(0)` | Introduce un argomento nascosto e contraddice la TALI; respinta |
| Selezionare il caso nullario con un'opzione pubblica | Ricrea un profilo operativo; respinta |
| Controllare l'arità nello strumento ospitante | Sposta semantica TALE fuori dal prodotto Seed; respinta |
| Integrare produttore, compilatori e collegatore PNT-0335 negli stadi pubblici | Conserva prodotti e responsabilità; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso

L'interfaccia resta:

```text
talec libreria-firme.tale principale-costante.tale -o programma
```

La libreria dichiara le tre esportazioni PNT-0335; il principale importa
`matematica.costante` e restituisce `costante()`. Il riconoscimento avviene dal
contenuto dei due sorgenti dentro gli stadi Seed. Le quattro forme a uno/due
importi PNT-0430 restano valide e byte-identiche.

### 5.2 TALI e oggetti separati

| Prodotto | Proprietà | Dimensione |
| --- | --- | ---: |
| TALI `matematica` | firme `[1,1,0]`, tipi parametro `[1,1,0]` | 108 byte |
| TALO libreria | tre definizioni, inclusa `_costante` a offset 16 | 258 byte |
| TALO principale | `BL` a offset zero, nessun `MOVZ X0` | 259 byte |

Il compilatore del principale accetta `costante()` soltanto quando il record
TALI dichiara arità zero, risultato `Intero` e nessun tipo parametro. La forma
`costante(1)` è un errore di sorgente; una TALI che dichiara `costante` unaria è
un errore d'interfaccia. `--conserva-prodotti-modulari` conserva esattamente i
tre prodotti della tabella.

### 5.3 Collegamento

Il collegatore riconosce integralmente la coppia di TALO PNT-0335, risolve
`_costante` all'offset 28 del codice collegato ed emette `BL +7`. Una libreria
PNT-0430 e un principale PNT-0431, o la combinazione inversa, non formano una
coppia valida e sono rifiutati prima del collegamento. Non viene inferita una
compatibilità non definita dai prodotti Accettati.

Il Mach-O pre-firma misura 20.480 byte, ha SHA-256
`6eb7e395f9c639da3edee5908d21a83c94e2f01a4ea0ac51186238916c4f964e`
e, firmato ad hoc, termina con stato `42`.

### 5.4 Diagnostica

Restano i codici TFD1 delle PNT-0428…0430:

- sorgente libreria non riconosciuto → `TALE-E-TALEC-INTERFACCIA-LIBRERIA-001`;
- chiamata nullaria sintatticamente incoerente → `TALE-E-TALEC-INTERFACCIA-PRINCIPALE-001`;
- arità, tipo o nome TALI incoerenti → `TALE-E-TALEC-INTERFACCIA-TALI-001`;
- TALO corrotto, rilocazione errata o coppia incompatibile → `TALE-E-TALELD-INTERFACCIA-OGGETTI-001`.

## 6. Proprietà

- l'arità TALI è consumata prima della generazione del TALO;
- una chiamata nullaria non prepara un argomento sintetico;
- TALI e i due TALO restano osservabili, separati e conservabili;
- i prodotti coincidono byte per byte con gli oracoli PNT-0335;
- le famiglie di oggetti incompatibili sono rifiutate esplicitamente;
- l'involucro ospitante classifica soltanto forme e dimensioni dei prodotti;
- i quattro piani PNT-0430 e le relative diagnostiche non cambiano;
- non viene definito alcun nuovo profilo.

## 7. Verifica

1. Produrre TALI e TALO due volte dal comando pubblico e confrontarli con gli
   oracoli indipendenti PNT-0335.
2. Verificare firme `[1,1,0]`, TALO 258/259 e prima istruzione `BL`.
3. Eseguire i quattro stadi sulla macchina Seed e confrontarli con l'interprete.
4. Firmare ed eseguire il Mach-O, ottenendo stato `42`.
5. Rifiutare `costante(1)`, arità TALI alterata, CRC, nomi, rilocazioni e
   coppie di oggetti incompatibili con diagnostica TFD1.
6. Rieseguire integralmente le regressioni PNT-0331…0335.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore TALI pubblico SeedBC | 7.841 byte; SHA-256 `a47c4833333581080c8d0d3879a17a34800e37d3d18662664b87716e18721833` |
| Compilatore libreria pubblico SeedBC | 5.630 byte; SHA-256 `ae733fe0b432548edd323572e2126b37d6c1f328d128313618b7294543884d24` |
| Compilatore principale pubblico SeedBC | 8.999 byte; SHA-256 `580925b983b9b2b6e7d32f4202151627d70095a10f07aed36df72d3628e8da4d` |
| Collegatore pubblico SeedBC | 11.306 byte; SHA-256 `6c4ebfa35046308bd3147a13eee6a1b85f5db8f25f94f07865afe44d43135c41` |
| TALI firme | 108 byte; SHA-256 `26dafd2ebeb78e605c685533ea5659afbd4fb2e2646c2bb96aebe992c5abf9e1` |
| TALO libreria firme | 258 byte; SHA-256 `a5f7d25f72db60f43caabdb51bb42d192b591a200168c9c78ce8878f5132b69d` |
| TALO principale nullario | 259 byte; SHA-256 `17d47a6ff21cdc10d7de3c468c8e1b6049f3d5f6793bebf6b1a60a8593b07301` |

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-pubblica.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-firme,principale-costante}.tale`;
prova ↔ `strumenti/verifica-interfaccia-pubblica-tale.py`; macchina Seed ↔
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| L'arità viene controllata ma ignorata | TALO esatto e prima istruzione `BL`, senza predisposizione `X0` |
| Una firma alterata viene accettata per nome | Mutazioni separate di arità e tipo parametro con CRC valido |
| Oggetti di due famiglie vengono collegati accidentalmente | Prove incrociate e confronto integrale dei TALO |
| PNT-0431 viene confusa con un profilo | Nessun selettore; PNT-0335 resta l'autorità Accettata |

## 9. Evoluzione e compatibilità

PNT-0432 porta nello stesso comando la firma binaria omogenea PNT-0336,
conservando ordine sorgente e registri `X0`/`X1`. Gli involucri originali di
PNT-0431 misuravano 7.841, 5.630, 8.999 e 11.306 byte; l'estensione successiva
non modifica la codifica dei record unari né i prodotti PNT-0430/0431. Il
PNT-0433 integra inoltre le tre unità PNT-0337 senza modificare questi
prodotti. Il prossimo incremento utile è PNT-0338.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0332](PNT-0332-interfaccia-binaria-parametrica-moduli.md)
- [PNT-0333](PNT-0333-codegen-collegamento-guidati-interfaccia.md)
- [PNT-0334](PNT-0334-importi-parametrici-guidati-tali.md)
- [PNT-0335](PNT-0335-firme-nullarie-interfaccia-tali.md)
- [PNT-0430](PNT-0430-piano-importi-invocazione-comune.md)
- [PNT-0432](PNT-0432-firma-binaria-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
