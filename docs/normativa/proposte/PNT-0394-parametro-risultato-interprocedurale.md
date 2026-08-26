---
pnt: 0394
titolo: "Parametro risultato interprocedurale"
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
grado: G2
---

# PNT-0394 — Parametro risultato interprocedurale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0394 |
| Titolo | Parametro risultato interprocedurale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363, PNT-0364, PNT-0365, PNT-0366, PNT-0392, PNT-0393 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta consente a una funzione pura di ricevere un unico parametro
`RisultatoIntero` e di eliminarlo con `recupera`. Un legame locale in
`principale` può essere passato alla funzione senza collassare variante e
contenuto. TALE-0 e RIG1 conservano la firma composta; la convenzione candidata
usa `X0` per la variante e `X1` per il contenuto anche in ingresso.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni riutilizzabili che ricevono e gestiscono un esito tipato prodotto altrove |
| Proprietà del compilatore | Firme, chiamate e parametri composti sono verificati e trasportati senza perdita di tipo |
| Avvicinamento a `talec` in TALE | Le fasi possono separare produzione e politica di gestione delle diagnostiche |

È il minimo varco successivo a PNT-0393: non aggiunge parametri misti, più
risultati, mutabilità o nuove varianti.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Gestire sempre il risultato nel chiamante | Duplica la politica di eliminazione; respinta |
| Passare variante e contenuto come due `Intero` | Perde il vincolo del tipo somma; respinta |
| Parametri risultato arbitrari e misti | Estende prematuramente arità e ABI; rinviata |
| Un parametro composto in una funzione eliminatrice pura | Circoscritto e verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il profilo iniziale comprende quattro funzioni:

- `tenta` e `inoltra` restano pure, nullarie e restituiscono
  `RisultatoIntero`;
- `gestisce` riceve il solo parametro `esito: RisultatoIntero`, restituisce
  `Intero` e usa `recupera(esito, ripiego-letterale)`;
- `principale` conserva `inoltra()` in un unico legame `RisultatoIntero` e
  chiama `gestisce(esito)` una sola volta.

Il vettore canonico è
[`parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/parametro-risultato-interprocedurale.tale).
`errore(7)` produce 42 e la variante `successo(24)` produce 24.

### 5.2 TALE-0 e T0Z1

La firma di `gestisce` e la firma incorporata nella relativa applicazione
contengono `Risultato[Intero,Intero]`. Nel corpo di `gestisce`, il riferimento
ha categoria parametro, indice zero e lo stesso tipo. Il legame in
`principale` conserva categoria locale e indice zero.

### 5.3 RIG1 e valutazione singola

RIG1 ammette una funzione con la firma
`(Somma[Intero,Intero]) → Intero`. L'istruzione `parametro` produce un valore
somma, che alimenta direttamente `salta_somma`. La chiamata da `principale`
usa il valore virtuale già prodotto da `inoltra`; nessuna chiamata viene
duplicata e nessuna coppia di interi sostituisce il tipo somma.

### 5.4 ABI candidata

L'unico parametro `RisultatoIntero` occupa due registri consecutivi: variante
in `X0`, contenuto in `X1`. Il chiamato li salva come un solo valore virtuale
composto. Il profilo non ammette altri parametri nella stessa firma.

## 6. Proprietà

### 6.1 Proprietà garantite

- identità statica del tipo somma in firma, argomento e parametro;
- valutazione singola della produzione e della chiamata eliminatrice;
- ABI `X0`/`X1` simmetrica fra ritorno e ingresso;
- analisi totale tramite due blocchi tipati;
- uscite deterministiche 42 e 24.

### 6.2 Proprietà non garantite

Restano esclusi parametri risultato multipli o misti, restituzione del
parametro, memorizzazione, rami che lo catturano, tipi generici e nuove forme
di eliminazione.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza fra sorgente, TALE-0 e T0Z1;
2. firma e riferimento parametro di tipo risultato, indice zero;
3. RIG1 con parametro somma e `salta_somma` totale;
4. una sola chiamata a `inoltra` e una a `gestisce` in `principale`;
5. trasporto della coppia in `X0`/`X1` e uscite RI/native 42 e 24;
6. rifiuto di firme, tipi, categorie, indici, arità e ABI incompatibili;
7. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 354 byte; SHA-256 `220018dc86cdae84df18c2b32d30253739205c8b934f0c8bcc0abdadf2945d38` |
| T0Z1 | 179 byte; SHA-256 `258da6e9a2e0f03e5d9b825a76f6f6a79f9d58cb72ebd767d2741220714dc85a`; byte-identica fra prodotto Seed e oracolo |
| RIG1 | 272 byte; SHA-256 `f2dfcd28d280d80eaf45eba16ca4e5524b09a54d25885c66caf6a13f0bb39aaa`; firma `(Somma) → Intero` e parametro composto conservati |
| Codice AArch64 | 324 byte; SHA-256 `8b2521370456fcc0fd6214d19fb7116aed2b5012bc1ae1e4b32a88935a281b08`; parametro in `X0`/`X1` |
| TALO | 619 byte; SHA-256 `5788440ea280f74eca257b22c17b41e0eaf20091beee80d63938e03743a59159`; byte-identico fra prodotto Seed e oracolo |
| Mach-O pre-firma | 20.480 byte; SHA-256 `3ae3d060037c807c8db2ad30226c760de7a70920a7fdd56d08465b31ddf8d87d`; uscita nativa 42 |
| Stadi Seed osservabili | TALE→T0Z1 22.535 byte; T0Z1→RIG1 3.972; RIG1→TALO 32.198; TALO→Mach-O 7.292 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 179/272/619 byte; Mach-O 20.480 byte; uscite RI e nativa 24; stadi Seed 22.547/3.972/32.198/7.292 byte |
| Prove negative | Otto sorgenti del profilo, sei T0Z1 specifiche nel decodificatore, quattro T0Z1 e tre RIG1 nel percorso specializzato, più le regressioni condivise, rifiutate |

I quattro stadi Seed del canone e della variante sono stati eseguiti
separatamente sulla macchina Seed. Le uscite coincidono byte per byte con
l'oracolo; la firma ad hoc viene applicata soltanto alle copie Mach-O destinate
all'esecuzione.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0394 restano Bozze. I rischi principali sono
validare soltanto l'arità senza confrontare il tipo dell'argomento, oppure
trasportare un solo componente della somma. Le prove devono corrompere
separatamente firma, riferimento, chiamata e secondo registro.

## 9. Evoluzione e compatibilità

Un incremento successivo può aggiungere un ripiego come secondo parametro,
più parametri risultato o una combinazione con parametri scalari. Richiede una
proposta dedicata. Le codifiche riusano il tipo composto già assegnato e
combinazioni di firma prima fuori profilo.

## 10. Profili

Il profilo richiede quattro funzioni nell'ordine del vettore, un solo parametro
risultato in `gestisce`, un solo legame risultato in `principale` e contenuti o
ripieghi letterali `0…65535`.

## 11. Domande aperte

1. Parametri risultato e scalari nella stessa firma.
2. Più parametri risultato.
3. Generalizzazione a `Risultato[T, E]`.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0394 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
