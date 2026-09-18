---
pnt: 0395
titolo: "Ripiego scalare nel parametro risultato"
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
grado: G2
---

# PNT-0395 — Ripiego scalare nel parametro risultato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0395 |
| Titolo | Ripiego scalare nel parametro risultato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363, PNT-0364, PNT-0365, PNT-0366, PNT-0392, PNT-0393, PNT-0394 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende il consumatore puro di PNT-0394 con un secondo parametro
`Intero`, usato come ripiego di `recupera`. La firma candidata diventa
`(RisultatoIntero, Intero) → Intero`. TALE-0 e RIG1 conservano ordine e tipo
dei due parametri; l'ABI usa `X0`/`X1` per variante e contenuto del risultato e
`X2` per il ripiego scalare.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni riutilizzabili che ricevono sia un esito tipato sia la politica scalare di ripiego scelta dal chiamante |
| Proprietà del compilatore | Firme e chiamate miste contano valori logici e registri macchina distintamente senza perdere ordine o tipo |
| Avvicinamento a `talec` in TALE | Le fasi possono propagare un risultato diagnostico e scegliere contestualmente il codice di recupero |

È il minimo incremento successivo a PNT-0394. Non aggiunge più risultati,
parametri composti multipli, mutabilità o nuove varianti.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il ripiego letterale nel consumatore | Non permette al chiamante di scegliere la politica; respinta |
| Passare tre parametri `Intero` | Cancella il tipo somma; respinta |
| Consentire firme miste arbitrarie | Estende prematuramente ABI e validazione; rinviata |
| Un risultato seguito da un solo `Intero` | Circoscritto e verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il profilo comprende quattro funzioni:

- `tenta` e `inoltra` sono pure, nullarie e restituiscono
  `RisultatoIntero`;
- `gestisce(esito: RisultatoIntero, ripiego: Intero)` restituisce
  `recupera(esito, ripiego)` senza legami locali;
- `principale` conserva `inoltra()` in un solo legame `RisultatoIntero` e
  chiama `gestisce(esito, ripiego-letterale)` una sola volta.

Il vettore canonico è
[`ripiego-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/ripiego-parametro-risultato-interprocedurale.tale).
`errore(7)` con ripiego 42 produce 42; la variante `successo(24)` produce 24 e
la variante d'errore con ripiego 37 produce 37.

### 5.2 TALE-0 e T0Z1

La firma di `gestisce` e quella incorporata nella chiamata contengono, in
ordine, `Risultato[Intero,Intero]` e `Intero`. Il corpo riferisce il parametro
risultato con indice zero e il ripiego con indice uno. La chiamata conserva il
riferimento locale composto come primo argomento e il letterale come secondo.

### 5.3 RIG1

RIG1 ammette la firma `(Somma[Intero,Intero], Intero) → Intero`. Nel blocco
d'errore, l'istruzione `parametro` di indice uno produce il valore restituito;
il contenuto d'errore resta un parametro di blocco separato e non sostituisce
il ripiego. La chiamata usa due argomenti virtuali tipati nell'ordine della
firma.

### 5.4 ABI candidata

Il primo parametro logico occupa `X0` e `X1`; il secondo occupa `X2`. Il
chiamato salva i tre registri e ricostruisce il valore somma come una singola
entità tipata. Il profilo non ammette l'ordine inverso né altri parametri.

## 6. Proprietà

### 6.1 Proprietà garantite

- identità del tipo somma e del parametro scalare lungo tutti i confini;
- ordine stabile risultato/ripiego;
- valutazione singola di `inoltra` e `gestisce`;
- ABI `X0`/`X1`/`X2` derivata dalla firma logica;
- uscite deterministiche 42, 24 e 37.

### 6.2 Proprietà non garantite

Restano esclusi parametri nell'ordine inverso, più parametri scalari, più
risultati, parametri risultato multipli, tipi generici, memorizzazione e nuove
forme di eliminazione.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza fra sorgente, TALE-0 e T0Z1;
2. firme miste e riferimenti parametrici agli indici zero e uno;
3. RIG1 con chiamata binaria tipata e analisi totale della somma;
4. trasporto in `X0`/`X1`/`X2` senza sovrapposizioni;
5. uscite RI/native 42, 24 e 37;
6. rifiuto di ordine, arità, tipi, indici e registri incompatibili;
7. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 380 byte; SHA-256 `4a27b34058edad133625461038d00f27115b387de4878b5b784093cb55a8ee40` |
| T0Z1 | 198 byte; SHA-256 `483c4f52cb50ba2cb6d33b38f93e3256056c820c31ae92d5b35a4c2e9a3b8d7c`; byte-identica fra Seed e oracolo |
| RIG1 | 280 byte; SHA-256 `c435f20d8541af7bd02c948f05fc0ef0761a68381fc7ba471f711bffbb3c39ed`; firma `(Somma, Intero) → Intero` conservata |
| Codice AArch64 | 340 byte; SHA-256 `e757376011ced535df11677f36a57ed6cdd923f51d1e402daf39324694bd511e`; parametri in `X0`/`X1`/`X2` |
| TALO | 635 byte; SHA-256 `381675bf459d1985112767a0e2751dda58dc476cacd95958bd7a2780d2ee478e`; byte-identico fra Seed e oracolo |
| Mach-O pre-firma | 20.480 byte; SHA-256 `b3468e6a7a08a100957214e90cda109eb1f8efa70a12433c3ccf725009d568d2`; uscita nativa 42 |
| Stadi Seed osservabili | TALE→T0Z1 22.882 byte; T0Z1→RIG1 4.170; RIG1→TALO 32.230; TALO→Mach-O 7.356 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 198/280/635 byte; uscita nativa 24; stadi Seed 22.894/4.170/32.230/7.356 byte |
| Variante ripiego 37 | T0Z1/RIG1/TALO 198/280/635 byte; uscita nativa 37; stadi Seed 22.882/4.170/32.230/7.356 byte |
| Prove negative | Undici sorgenti, sette T0Z1 centrali e nove corruzioni specializzate T0Z1/RIG1, oltre alle regressioni condivise, rifiutate; coperto esplicitamente il secondo parametro risultato |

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

PNT-0363…0366 e PNT-0392…0397 restano Bozze. I rischi principali sono contare
il parametro composto come un solo registro macchina, caricare il ripiego da
`X1` invece che da `X2`, oppure validare solo l'arità senza confrontare ordine
e tipi. Le prove corrompono separatamente firma, riferimenti e chiamata.
Il caso sorgente con due parametri `RisultatoIntero` impedisce inoltre che il
profilo ospitante diverga dal validatore Seed, che ammette un solo parametro
composto.

## 9. Evoluzione e compatibilità

PNT-0396 propone il primo incremento successivo con due parametri scalari,
entrambi usati per calcolare il ripiego. Più legami risultato o una
generalizzazione ulteriore richiedono ancora una proposta dedicata. Le
codifiche riusano tipi e operazioni esistenti in combinazioni di firma prima
fuori profilo.

## 10. Profili

Il profilo richiede quattro funzioni nell'ordine del vettore, la sola firma
mista di `gestisce`, un solo legame risultato in `principale` e contenuti o
ripieghi letterali `0…65535`.

## 11. Domande aperte

1. Più parametri scalari dopo il risultato.
2. Più parametri risultato.
3. Generalizzazione a `Risultato[T, E]`.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0397 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
