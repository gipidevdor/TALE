---
pnt: 0397
titolo: "Ripiego locale calcolato nel parametro risultato"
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
grado: G2
---

# PNT-0397 — Ripiego locale calcolato nel parametro risultato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0397 |
| Titolo | Ripiego locale calcolato nel parametro risultato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363, PNT-0364, PNT-0365, PNT-0366, PNT-0392…0396 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende PNT-0396 nominando il ripiego calcolato in un legame
locale immutabile prima di eliminare il risultato composto. `gestisce`
calcola una sola volta `base più incremento`, conserva il valore in
`ripiego` e restituisce `recupera(esito, ripiego)`. T0Z1 rappresenta
esplicitamente il legame e il riferimento locale; RIG1 ne risolve
l'inizializzatore puro nel solo ramo d'errore e produce lo stesso documento
canonico del profilo privo di nome locale.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Consumatori di risultati che nominano una politica di ripiego calcolata prima dell'eliminazione |
| Proprietà del compilatore | Un legame scalare puro e monouso attraversa TALE-0 con tipo e ambito espliciti ed è eliminato senza duplicare il calcolo |
| Avvicinamento a `talec` in TALE | Le fasi possono nominare risultati intermedi leggibili senza imporre allocazioni o copie residue nella RI |

È il minimo incremento successivo a PNT-0396: aggiunge un solo legame
immutabile e nessuna nuova operazione, firma, variante o regola ABI.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare la somma incorporata in `recupera` | Non prova il legame locale; è PNT-0396 |
| Materializzare sempre il locale in RIG1 | Introduce lavoro e stato non necessari per un valore puro monouso; respinta |
| Eliminare il locale già in T0Z1 | Perde un confine osservabile utile a tipo, ambito e diagnostica; respinta |
| Legame in T0Z1 ed eliminazione canonica in RIG1 | Circoscritto, deterministico e verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il profilo usa le quattro funzioni di PNT-0396. La sola differenza è il corpo
di `gestisce`:

```text
sia ripiego: Intero = base più incremento.
restituisce recupera(esito, ripiego).
```

È ammesso esattamente un legame `Intero`, di indice locale zero, inizializzato
dalla somma ordinata dei parametri scalari uno e due e usato come solo ripiego.
Il vettore canonico è
[`ripiego-locale-calcolato-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/ripiego-locale-calcolato-parametro-risultato-interprocedurale.tale).

### 5.2 TALE-0 e T0Z1

La firma resta `(RisultatoIntero, Intero, Intero) → Intero`. T0Z1 conserva
un nodo `legame` tipato `Intero`, il suo inizializzatore `somma` e un
riferimento locale di categoria due e indice zero nel ripiego di `recupera`.
Il documento canonico misura 249 byte.

### 5.3 RIG1 ed eliminazione

Poiché l'inizializzatore è puro e il locale è monouso, l'abbassamento sposta
la somma nel solo blocco d'errore. Il ramo di successo non la valuta. RIG1
deve coincidere byte per byte con PNT-0396: la trasformazione non è ammessa
per un secondo uso, un altro indice, un tipo diverso o una forma impura.

### 5.4 ABI candidata

L'ABI resta invariata: variante e contenuto in `X0`/`X1`, `base` in `X2` e
`incremento` in `X3`. Nessuna posizione macchina è riservata al nome locale.

## 6. Proprietà

### 6.1 Proprietà garantite

- tipo, indice e ambito del legame osservabili in T0Z1;
- valutazione al più singola dell'inizializzatore;
- nessuna valutazione della somma nel ramo di successo;
- eliminazione deterministica del locale puro e monouso;
- RIG1, codice, TALO e Mach-O identici a PNT-0396;
- uscite native 42, 24 e 37.

### 6.2 Proprietà non garantite

Restano esclusi più legami, riuso del locale, inizializzatori impuri,
mutabilità, dipendenze fra locali, più risultati e generalizzazione dei tipi.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 con legame esplicito;
2. rifiuto di tipo, indice, categoria, operatore, arità e forma incompatibili;
3. eliminazione del legame soltanto nel profilo chiuso;
4. uguaglianza byte per byte con PNT-0396 da RIG1 al Mach-O;
5. uscite RI e native 42, 24 e 37;
6. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 446 byte; SHA-256 `ad6cd84fce774a4620accaf7fc556102ce67f57b98be618bedc4231a9535f161` |
| T0Z1 | 249 byte; SHA-256 `987c870a84399fca9ae925a8d4fa92627e36ec3939d976010af162eae62454ee`; byte-identica fra Seed e oracolo |
| RIG1 | 302 byte; SHA-256 `de1633473735baad82155e61a0fabb084a1d7468b465fce9f1bc071f151b2ed3`; byte-identica a PNT-0396 |
| Codice AArch64 | 380 byte; SHA-256 `0208eb8a08f0616ce85f415bff76bd01c46f5dc9d52bf3d1319ea76ca0f587e6`; ABI `X0`/`X1`/`X2`/`X3` |
| TALO | 675 byte; SHA-256 `dac50b5b87c790c98ae1f7c5a7b64ec79fed9d0067e90cb2d42a028147ea6b47`; byte-identico a PNT-0396 |
| Mach-O pre-firma | 20.480 byte; SHA-256 `ee6aa71e9c0b46b8ff41fe20524095778561b5f9bf2d55e4f69d304cd2ad3cfb`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 288 |
| Stadi Seed osservabili | TALE→T0Z1 23.869 byte; T0Z1→RIG1 4.754; RIG1→TALO 32.318; TALO→Mach-O 7.516 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 249/302/675 byte; uscita nativa 24; stadi Seed 23.881/4.754/32.318/7.516 byte |
| Variante base 35 | T0Z1/RIG1/TALO 249/302/675 byte; uscita nativa 37; stadi Seed 23.869/4.754/32.318/7.516 byte |
| Prove negative dedicate | Sette sorgenti nell'oracolo, otto sorgenti Seed, otto T0Z1 centrali e dieci corruzioni specializzate T0Z1/RIG1, oltre alle regressioni condivise, rifiutate |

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
eliminare un legame che non sia puro o monouso, anticipando il calcolo nel
ramo di successo o duplicandolo. Il riconoscitore chiuso e le prove ostili
impediscono questa generalizzazione implicita.

## 9. Evoluzione e compatibilità

PNT-0398 aggiunge un secondo legame scalare dipendente come alias tipato e ne
prova l'eliminazione canonica. PNT-0399 aggiunge un secondo calcolo dipendente;
PNT-0400 riusa il primo valore in due consumatori. Le codifiche esistenti non
cambiano.

## 10. Profili

Il profilo richiede le quattro funzioni canoniche, la firma ternaria mista,
un solo legame locale `Intero` in `gestisce`, somma ordinata dei parametri uno
e due, riferimento locale zero come ripiego e argomenti letterali `0…65535`.

## 11. Domande aperte

1. Riuso sicuro del ripiego locale.
2. Più parametri risultato e `Risultato[T, E]`.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0401 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
