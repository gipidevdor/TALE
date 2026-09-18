---
pnt: 0398
titolo: "Due dichiarazioni dipendenti nel ripiego calcolato"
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
  - 0394
  - 0395
  - 0396
  - 0397
grado: G2
---

# PNT-0398 — Due dichiarazioni dipendenti nel ripiego calcolato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0398 |
| Titolo | Due dichiarazioni dipendenti nel ripiego calcolato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363, PNT-0364, PNT-0365, PNT-0366, PNT-0392…0397 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende PNT-0397 con due dichiarazioni locali scalari dipendenti nel
consumatore di un risultato interprocedurale. `gestisce` calcola
`parziale = base più incremento`, assegna `ripiego = parziale` e usa il
secondo legame in `recupera`. T0Z1 conserva entrambi i legami, gli indici e
la dipendenza; RIG1 elimina la seconda associazione ridondante e coincide con il profilo precedente.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Consumatori che organizzano una politica di ripiego attraverso due nomi locali dipendenti |
| Proprietà del compilatore | Due dichiarazioni scalari annidate attraversano TALE-0 con riferimenti risolti; la seconda associazione ridondante è eliminata senza alterare ordine o cardinalità del calcolo |
| Avvicinamento a `talec` in TALE | Le fasi possono nominare e inoltrare un risultato intermedio fra legami successivi, forma comune nel codice di compilatore |

È l'estensione semantica minima dopo PNT-0397. Un secondo calcolo aritmetico
richiederebbe anche di rivedere il contratto di risorsa del fotogramma
composto; questa proposta non modifica quel confine.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Un solo legame | Non prova dipendenza e ambito successivo; è PNT-0397 |
| Seconda dichiarazione con un'altra somma | Supera il limite dichiarato del fotogramma composto e richiede una proposta di risorsa dedicata; rinviata |
| Materializzare la seconda associazione in RIG1 | Aggiunge un valore virtuale privo di significato osservabile; respinta |
| Due dichiarazioni in T0Z1, associazione ridondante eliminata in RIG1 | Minimo, deterministico e verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il corpo canonico di `gestisce` è:

```text
sia parziale: Intero = base più incremento.
sia ripiego: Intero = parziale.
restituisce recupera(esito, ripiego).
```

Sono ammesse esattamente due dichiarazioni immutabili `Intero` ordinate. La prima ha indice
locale zero e contiene la somma ordinata dei parametri scalari uno e due. La
seconda dichiarazione ha indice uno, riferisce il locale zero e costituisce l'unico ripiego
di `recupera`. Il vettore canonico è
[`due-legami-ripiego-calcolato-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/due-legami-ripiego-calcolato-parametro-risultato-interprocedurale.tale).

### 5.2 TALE-0 e T0Z1

La firma resta `(RisultatoIntero, Intero, Intero) → Intero`. T0Z1 annida due
nodi `legame` tipati `Intero`: il riferimento inizializzatore del secondo è di
categoria locale, indice zero; il riferimento di ripiego è locale, indice
uno. Il documento canonico misura 265 byte.

### 5.3 RIG1 ed eliminazione

La trasformazione di livello valuta la somma una sola volta nel ramo d'errore
e associa entrambi i nomi allo stesso valore virtuale. Il ramo di successo non valuta la
somma. La RIG1 deve coincidere byte per byte con PNT-0396 e PNT-0397. La
trasformazione è chiusa alla forma specificata: non autorizza un terzo legame,
un secondo operatore, indici diversi, riuso o inizializzatori impuri.

### 5.4 ABI e risorse candidate

Variante e contenuto restano in `X0`/`X1`, `base` in `X2` e `incremento` in
`X3`. La seconda associazione non occupa una posizione macchina né aumenta il numero di valori
virtuali RIG1. Restano invariati i limiti di risorsa già dichiarati.

## 6. Proprietà

### 6.1 Proprietà garantite

- tipo, ordine, indice e dipendenza dei due legami osservabili in T0Z1;
- somma valutata al più una volta e soltanto nel ramo d'errore;
- eliminazione deterministica della seconda associazione pura;
- RIG1, codice, TALO e Mach-O identici a PNT-0396/0397;
- uscite native 42, 24 e 37.

### 6.2 Proprietà non garantite

Restano esclusi un secondo calcolo, più di due dichiarazioni, riuso multiplo,
inizializzatori impuri, mutabilità, più risultati e generalizzazione dei tipi.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 con le due dichiarazioni esplicite;
2. rifiuto di tipo, ordine, indice, categoria, operatore, arità e forma incompatibili;
3. eliminazione della seconda associazione soltanto nel profilo chiuso;
4. uguaglianza byte per byte con PNT-0397 da RIG1 al Mach-O;
5. uscite RI e native 42, 24 e 37;
6. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 481 byte; SHA-256 `483b3b98a26438bcad06790c827222f48b9a8191c1813a4e497b2f02c5811ee9` |
| T0Z1 | 265 byte; SHA-256 `e256473ef8a6aa9a7ae93ed6cd9bfa9aa0295960b39efb2c5c175141bd46fe33`; byte-identica fra Seed e oracolo |
| RIG1 | 302 byte; SHA-256 `de1633473735baad82155e61a0fabb084a1d7468b465fce9f1bc071f151b2ed3`; byte-identica a PNT-0396/0397 |
| Codice AArch64 | 380 byte; SHA-256 `0208eb8a08f0616ce85f415bff76bd01c46f5dc9d52bf3d1319ea76ca0f587e6` |
| TALO | 675 byte; SHA-256 `dac50b5b87c790c98ae1f7c5a7b64ec79fed9d0067e90cb2d42a028147ea6b47` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `ee6aa71e9c0b46b8ff41fe20524095778561b5f9bf2d55e4f69d304cd2ad3cfb`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 288 |
| Stadi Seed osservabili | TALE→T0Z1 24.280 byte; T0Z1→RIG1 4.924; RIG1→TALO 32.318; TALO→Mach-O 7.516 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 265/302/675 byte; uscita nativa 24; stadi Seed 24.292/4.924/32.318/7.516 byte |
| Variante base 35 | T0Z1/RIG1/TALO 265/302/675 byte; uscita nativa 37; stadi Seed 24.280/4.924/32.318/7.516 byte |
| Prove negative dedicate | Otto sorgenti nell'oracolo, otto sorgenti Seed, otto T0Z1 centrali e dieci corruzioni specializzate T0Z1/RIG1, oltre alle regressioni condivise, rifiutate |

I quattro stadi Seed delle tre varianti sono stati eseguiti separatamente
sulla macchina Seed. Gli artefatti da T0Z1 in avanti coincidono con gli
oracoli; la firma ad hoc è applicata soltanto alle copie Mach-O eseguite.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0401 restano Bozze. Il rischio principale è
confondere la seconda associazione con una nuova valutazione o generalizzare
l'eliminazione a dichiarazioni impure o riusate. Il riconoscitore chiuso e le prove ostili impediscono
questa estensione implicita.

## 9. Evoluzione e compatibilità

PNT-0399 propone il secondo calcolo dipendente e il corrispondente contratto
delle celle effettivamente indirizzate; PNT-0400 aggiunge il primo riuso locale
in due consumatori. Le codifiche esistenti non cambiano.

## 10. Profili

Il profilo richiede le quattro funzioni canoniche, la firma ternaria mista,
due dichiarazioni locali `Intero` con indici zero e uno, somma ordinata dei parametri
uno e due, associazione locale `1 ← 0`, riferimento locale uno come ripiego e
argomenti letterali `0…65535`.

## 11. Domande aperte

1. Riuso sicuro di un valore locale in più consumatori.
2. Più parametri risultato e `Risultato[T, E]`.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0401 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
