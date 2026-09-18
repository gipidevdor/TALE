---
pnt: 0396
titolo: "Ripiego calcolato nel parametro risultato"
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
grado: G2
---

# PNT-0396 — Ripiego calcolato nel parametro risultato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0396 |
| Titolo | Ripiego calcolato nel parametro risultato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363, PNT-0364, PNT-0365, PNT-0366, PNT-0392, PNT-0393, PNT-0394, PNT-0395 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende il consumatore puro di PNT-0395 con due parametri
`Intero`, usati entrambi per calcolare il ripiego di `recupera`. La firma
candidata diventa `(RisultatoIntero, Intero, Intero) → Intero`; il corpo
canonico calcola `base più incremento`. TALE-0 e RIG1 conservano ordine,
tipo e dipendenza dei tre parametri logici. L'ABI usa `X0`/`X1` per variante
e contenuto del risultato, `X2` per `base` e `X3` per `incremento`.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni riutilizzabili nelle quali la politica di recupero dipende da più valori forniti dal chiamante |
| Proprietà del compilatore | Un'espressione reale nel ramo d'errore usa due parametri scalari distinti dopo un parametro composto, senza perdere ordine, tipo o registri |
| Avvicinamento a `talec` in TALE | Una fase può trasformare un esito diagnostico in un codice calcolato da contesto e incremento, invece di propagare un solo letterale |

È il minimo incremento semantico successivo a PNT-0395: prova che il secondo
scalare non è soltanto trasportato, ma partecipa al calcolo. Non introduce
firme miste arbitrarie, più risultati, mutabilità o nuove varianti.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Calcolare `40 più 2` nel chiamante e passare un solo ripiego | Non prova l'uso di due scalari nel consumatore; respinta |
| Ignorare uno dei due parametri | Non aggiunge una dipendenza semantica; respinta |
| Consentire un numero arbitrario di parametri | Estende prematuramente codifica, validazione e ABI; rinviata |
| Un risultato seguito da due `Intero`, entrambi sommati | Circoscritto, discriminante e verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il profilo comprende quattro funzioni:

- `tenta` e `inoltra` sono pure, nullarie e restituiscono
  `RisultatoIntero`;
- `gestisce(esito: RisultatoIntero, base: Intero, incremento: Intero)`
  restituisce esattamente `recupera(esito, base più incremento)`;
- `principale` conserva `inoltra()` in un solo legame
  `RisultatoIntero` e chiama `gestisce(esito, base-letterale,
  incremento-letterale)` una sola volta.

Il vettore canonico è
[`ripiego-calcolato-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/ripiego-calcolato-parametro-risultato-interprocedurale.tale).
`errore(7)` con base 40 e incremento 2 produce 42; la variante
`successo(24)` produce 24 e la variante d'errore con base 35 produce 37.

### 5.2 TALE-0 e T0Z1

La firma di `gestisce` e quella incorporata nella chiamata contengono, in
ordine, `Risultato[Intero,Intero]`, `Intero` e `Intero`. Il corpo riferisce i
parametri con indici zero, uno e due. Il ripiego è una `somma` tipata dei
riferimenti uno e due; la chiamata conserva il riferimento locale composto
seguito dai due letterali.

### 5.3 RIG1

RIG1 ammette la firma
`(Somma[Intero,Intero], Intero, Intero) → Intero`. Nel blocco d'errore il
contenuto della somma entra come parametro di blocco distinto, i parametri di
indice uno e due producono due valori virtuali e un'istruzione `somma` ne
produce il valore restituito. La chiamata usa tre argomenti virtuali
nell'ordine della firma.

### 5.4 ABI candidata

Il primo parametro logico occupa `X0` e `X1`; il secondo occupa `X2` e il
terzo `X3`. Il chiamato salva i quattro registri, ricostruisce il valore somma
e usa `X2`/`X3` soltanto nel ramo d'errore. Il profilo non ammette ordine
inverso, altri parametri o un secondo parametro risultato.

## 6. Proprietà

### 6.1 Proprietà garantite

- identità del tipo somma e dei due parametri scalari lungo tutti i confini;
- ordine stabile risultato/base/incremento;
- valutazione singola di `inoltra` e `gestisce`;
- dipendenza osservabile del ripiego da entrambi gli scalari;
- ABI `X0`/`X1`/`X2`/`X3` derivata dalla firma logica;
- uscite deterministiche 42, 24 e 37.

### 6.2 Proprietà non garantite

Restano esclusi ordine inverso, più parametri scalari, più risultati,
parametri risultato multipli, tipi generici, operatori di ripiego diversi
dalla somma canonica e nuove forme di eliminazione.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza fra sorgente, TALE-0 e T0Z1;
2. firma ternaria mista e riferimenti parametrici agli indici zero, uno e due;
3. RIG1 con chiamata ternaria tipata e `somma` reale nel ramo d'errore;
4. trasporto in `X0`/`X1`/`X2`/`X3` senza sovrapposizioni;
5. uscite RI e native 42, 24 e 37;
6. rifiuto di operatori, arità, tipi, indici, valori virtuali e registri
   incompatibili;
7. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 413 byte; SHA-256 `3d2adca1ed1436422cd85fd343190ae68386f417028326c7faf911b6a3309505` |
| T0Z1 | 233 byte; SHA-256 `1e72fde8b46cca58b4be39376b9d31d1cb7ca1dbcfa86c32f92e54c170ab5ea5`; byte-identica fra Seed e oracolo |
| RIG1 | 302 byte; SHA-256 `de1633473735baad82155e61a0fabb084a1d7468b465fce9f1bc071f151b2ed3`; firma `(Somma, Intero, Intero) → Intero` conservata |
| Codice AArch64 | 380 byte; SHA-256 `0208eb8a08f0616ce85f415bff76bd01c46f5dc9d52bf3d1319ea76ca0f587e6`; parametri in `X0`/`X1`/`X2`/`X3` |
| TALO | 675 byte; SHA-256 `dac50b5b87c790c98ae1f7c5a7b64ec79fed9d0067e90cb2d42a028147ea6b47`; byte-identico fra Seed e oracolo |
| Mach-O pre-firma | 20.480 byte; SHA-256 `ee6aa71e9c0b46b8ff41fe20524095778561b5f9bf2d55e4f69d304cd2ad3cfb`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 288 |
| Stadi Seed osservabili | TALE→T0Z1 23.484 byte; T0Z1→RIG1 4.596; RIG1→TALO 32.318; TALO→Mach-O 7.516 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 233/302/675 byte; uscita nativa 24; stadi Seed 23.496/4.596/32.318/7.516 byte |
| Variante base 35 | T0Z1/RIG1/TALO 233/302/675 byte; uscita nativa 37; stadi Seed 23.484/4.596/32.318/7.516 byte |
| Prove negative dedicate | Sei sorgenti nell'oracolo, otto sorgenti Seed, otto T0Z1 centrali e dieci corruzioni specializzate T0Z1/RIG1, oltre alle regressioni condivise, rifiutate |

I quattro stadi Seed delle tre varianti sono stati eseguiti separatamente
sulla macchina Seed. T0Z1, RIG1, TALO e Mach-O pre-firma coincidono byte per
byte con l'oracolo; la firma ad hoc viene applicata soltanto alle copie Mach-O
destinate all'esecuzione.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0397 restano Bozze. I rischi principali sono
contare il parametro composto come un solo registro macchina, sovrascrivere
`X2`/`X3`, scambiare base e incremento, oppure accettare una firma della
stessa arità ma con tipi incompatibili. Le prove corrompono separatamente
firma, riferimenti, operatore, chiamata e valori virtuali.

## 9. Evoluzione e compatibilità

PNT-0397 introduce il ripiego conservato in un legame locale puro e monouso.
Ulteriori legami o una generalizzazione controllata di espressioni e firme
richiedono una proposta dedicata. Le codifiche riusano tipi e operazioni
esistenti in una combinazione prima fuori profilo.

## 10. Profili

Il profilo richiede quattro funzioni nell'ordine del vettore, la sola firma
mista di `gestisce`, un solo legame risultato in `principale`, la somma
ordinata dei parametri scalari e argomenti letterali `0…65535`.

## 11. Domande aperte

1. Due legami scalari dipendenti nel consumatore.
2. Più parametri risultato.
3. Generalizzazione a `Risultato[T, E]`.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0397 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
