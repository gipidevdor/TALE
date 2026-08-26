---
pnt: 0393
titolo: "Legame locale del risultato interprocedurale"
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
grado: G2
---

# PNT-0393 — Legame locale del risultato interprocedurale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0393 |
| Titolo | Legame locale del risultato interprocedurale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363, PNT-0364, PNT-0365, PNT-0366, PNT-0392 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta consente a `principale` di conservare in un legame locale
immutabile un valore `RisultatoIntero` prodotto da una chiamata nullaria e di
eliminarlo successivamente con `recupera`. Tipo, ambito e identità del valore
attraversano TALE-0 e T0Z1; l'abbassamento RI elimina il nome locale associandolo
al medesimo valore virtuale, senza ripetere la chiamata.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Stadi che nominano un esito tipato prima di gestirlo esplicitamente |
| Proprietà del compilatore | Il tipo e l'ambito di un risultato locale sono conservati senza duplicare la sua produzione |
| Avvicinamento a `talec` in TALE | Analisi e diagnostiche possono essere mantenute come valori locali espliciti anziché come sentinelle |

Il varco è la minima estensione successiva a PNT-0392: non aggiunge parametri
risultato, mutabilità o nuove varianti.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Ripetere la chiamata dentro `recupera` | Perde l'identità del valore e può duplicare lavoro; respinta |
| Conservare variante e contenuto in due `Intero` | Elude il tipo somma e rende possibile uno stato incoerente; respinta |
| Introdurre subito legami risultato arbitrari in ogni blocco | Amplia ambiti e profili oltre il varco necessario; rinviata |
| Un solo legame immutabile, tipato e risolto lessicalmente | Circoscritto, deterministico e verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Nel profilo iniziale PNT-0393:

- `principale` dichiara esattamente un legame locale di tipo
  `RisultatoIntero`;
- l'inizializzatore è la chiamata nullaria `inoltra()`, la cui firma restituisce
  `RisultatoIntero`;
- il corpo legge il legame come primo operando di `recupera` e usa un
  `Intero` letterale come ripiego;
- il legame è immutabile, non può essere ombreggiato e resta confinato alla
  procedura;
- l'inizializzatore è valutato una sola volta prima del corpo.

Il vettore canonico è:

```tale
funzione tenta() restituisce RisultatoIntero.
  restituisce errore(7).
funzione inoltra() restituisce RisultatoIntero.
  restituisce tenta().
funzione principale() restituisce Intero.
  sia esito: RisultatoIntero = inoltra().
  restituisce recupera(esito, 42).
```

La variante `successo(24)` deve produrre 24; il canone con `errore(7)` deve
produrre 42.

### 5.2 TALE-0 e T0Z1

TALE-0 avvolge il corpo di `principale` in un `legame` di tipo `Intero`, con
inizializzatore `Risultato[Intero,Intero]` e riferimento locale dello stesso
tipo nel `recupero_risultato`. Il tipo del `legame` descrive il risultato del
corpo, non quello dell'inizializzatore.

T0Z1 riusa l'etichetta 18 per il legame e l'etichetta 19 per il riferimento.
Entrambe usano il codice di tipo 4 già assegnato da PNT-0392 al valore locale;
il riferimento usa categoria locale e indice zero. I due segmenti del legame
restano dimensionati e canonici.

### 5.3 RIG1 e valutazione singola

L'inizializzatore è abbassato per primo a un valore virtuale
`Somma[Intero,Intero]`. Il nome locale è risolto nello stesso valore, quindi
`salta_somma` lo consuma senza nuove istruzioni di caricamento e senza una
seconda chiamata. Eliminato il nome, la RIG1 canonica coincide byte per byte con
quella PNT-0392 equivalente.

### 5.4 ABI candidata

L'ABI resta quella PNT-0392: variante in `X0`, contenuto in `X1`. Il legame
locale non introduce una rappresentazione in memoria né cambia firme,
registri o convenzioni di chiamata.

## 6. Proprietà

### 6.1 Proprietà garantite

- distinzione statica fra legami `Intero`, aggregati e `RisultatoIntero`;
- visibilità lessicale e immutabilità del legame;
- una sola valutazione della chiamata inizializzatrice;
- identità del valore virtuale fra inizializzazione e `salta_somma`;
- RIG1, TALO e Mach-O invariati rispetto al programma PNT-0392 equivalente;
- uscite deterministiche 42 e 24 per le due varianti.

### 6.2 Proprietà non garantite

La proposta non introduce più legami risultato, legami nei rami, parametri
risultato, assegnazione, cattura, restituzione del legame da `principale`, tipi
generici o nuove forme di eliminazione.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza fra sorgente, TALE-0 e T0Z1 per canone e variante;
2. riferimento locale tipato `Risultato[Intero,Intero]` e indice zero;
3. una sola chiamata a `inoltra` nella RIG1 di `principale`;
4. identità byte per byte della RIG1 con il vettore PNT-0392 equivalente;
5. ABI `X0`/`X1` e uscite RI/native 42 e 24;
6. rifiuto di tipo locale, inizializzatore, uso, indice, categoria e ambito
   incompatibili;
7. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 261 byte; SHA-256 `a8f8ad1cf70784d5698cc45c4b5d323b16361fe3855ebcec58574465d564506e` |
| T0Z1 | 132 byte; SHA-256 `4f6ca2d9cfdf63ac9e1e930904fa8d5f48115176bf53ccce8d99497e7b883671`; byte-identica fra prodotto Seed e oracolo |
| RIG1 | 216 byte; SHA-256 `fdcba325326698bd2514c56eab5ebfd4af69cce6d7cad787e1324721529a3095`; byte-identica a PNT-0392 e fra prodotto Seed e oracolo |
| TALO | 506 byte; SHA-256 `bb8edb61e774517a645f7232c7003acd33f889d77909e11e9f3ca6b4e27da62c`; ABI composta `X0`/`X1` invariata |
| Mach-O pre-firma | 20.480 byte; SHA-256 `2c553c51ed792c5fbb59fae4dd85a45bf26258a15e57e6b737e780c0f23a6928`; uscita nativa 42 |
| Stadi Seed osservabili | TALE→T0Z1 21.359 byte; T0Z1→RIG1 2.829; RIG1→TALO 31.967; TALO→Mach-O 6.840 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 132/216/506 byte; Mach-O 20.480 byte; uscite RI e nativa 24; parte anteriore Seed 21.371 byte |
| Prove negative condivise | 240 ingressi sorgente/storici, 109 T0Z1 nel produttore centrale, 81 T0Z1 nel trasformatore, sette corruzioni del legame specializzato e sei corruzioni RIG1 specifiche rifiutati |

I quattro stadi Seed del canone e della variante sono eseguiti separatamente
sulla macchina Seed; ogni uscita coincide byte per byte con l'oracolo. La firma
ad hoc viene applicata soltanto alle copie Mach-O destinate all'esecuzione. Il
trasformatore PNT-0393 resta isolato da quello generale e misura 2.829 byte;
il maggiore percorso migrato precedente resta entro il limite con 64.194 byte.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366, PNT-0392 e questa proposta restano Bozze. Il rischio principale
è ricodificare o ricaricare il risultato come `Intero`, oppure rieseguire la
chiamata quando si incontra il nome. Le prove confrontano quindi identità di
tipo, numero di chiamate e prodotti binari.

## 9. Evoluzione e compatibilità

Un incremento successivo può ammettere più legami risultato, passaggio come
parametro o produzione condizionale. Richiede una proposta dedicata. La
codifica riusa forme già valide e assegna loro una combinazione di tipo prima
fuori profilo, senza invalidare documenti precedenti.

## 10. Profili

Il profilo richiede le tre funzioni pure e nullarie di PNT-0392, un solo legame
locale in `principale`, un riferimento singolo nel recupero e contenuto/ripiego
letterali `0…65535`. Gli altri limiti T0Z1/RIG1 restano invariati.

## 11. Domande aperte

1. Passaggio di `RisultatoIntero` come parametro.
2. Più legami risultato e selezioni che li producono.
3. Generalizzazione a `Risultato[T, E]`.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366, PNT-0392 e questa proposta (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
