---
pnt: 0392
titolo: "Risultato d'errore interprocedurale"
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
  - 0375
  - 0391
grado: G2
---

# PNT-0392 — Risultato d'errore interprocedurale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0392 |
| Titolo | Risultato d'errore interprocedurale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363, PNT-0364, PNT-0365, PNT-0366, PNT-0375, PNT-0391 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta introduce nel profilo funzionale candidato il tipo sorgente
`RisultatoIntero`, specializzazione chiusa di `Risultato[Intero, Intero]`.
Una funzione pura e nullaria può costruire `successo(valore)` oppure
`errore(codice)`, restituire il risultato di un'altra funzione con la stessa
firma e demandarne la gestione esplicita a `recupera(risultato, ripiego)`.

Il valore conserva variante e contenuto attraverso TALE-0, RIG1 e le chiamate.
Non vengono introdotti svolgimento invisibile della pila, stato diagnostico
ambientale o valori sentinella.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni pure nullarie che restituiscono successo o errore tipato, lo inoltrano fra procedure e lo eliminano esplicitamente con un ripiego |
| Proprietà del compilatore | Tipo, variante e contenuto del risultato attraversano TALE → T0Z1 → RIG1 → TALO → Mach-O senza collassare in `Intero` |
| Avvicinamento a `talec` in TALE | Gli stadi del compilatore possono iniziare a restituire fallimenti come valori, senza sentinelle o diagnostica implicita |

Il profilo è intenzionalmente minimo: dimostra il contratto interprocedurale
prima di aggiungere parametri di tipo risultato, tipi d'errore distinti o
combinatori più generali.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Riservare un valore `Intero` all'errore | Ambiguo e non verificabile dal tipo; respinta |
| Usare una diagnostica ambientale | Introduce comportamento nascosto e non attraversa le firme; respinta |
| Introdurre subito `Risultato[T, E]` generico | Richiede una generalizzazione sintattica e rappresentativa maggiore del varco necessario; rinviata |
| Specializzare un risultato intero chiuso e abbassarlo alla somma RI esistente | Mantiene il cambiamento circoscritto e verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

`RisultatoIntero` denota `Risultato[Intero, Intero]`. Nel profilo iniziale:

- soltanto una `funzione` pura e nullaria diversa da `principale` può
  dichiararlo come risultato;
- `successo(e)` ed `errore(e)` richiedono `e: Intero` e producono
  `RisultatoIntero`;
- una chiamata a una funzione con tale risultato conserva il tipo;
- `recupera(r, e)` richiede `r: RisultatoIntero` ed `e: Intero`, valuta `r`
  una sola volta e produce il contenuto di `successo` oppure `e` per `errore`;
- `principale` resta nullaria e restituisce `Intero`.

Il vettore canonico è:

```tale
funzione tenta() restituisce RisultatoIntero.
  restituisce errore(7).
funzione inoltra() restituisce RisultatoIntero.
  restituisce tenta().
funzione principale() restituisce Intero.
  restituisce recupera(inoltra(), 42).
```

La variante `successo(24)` deve produrre 24; il canone con `errore(7)` deve
produrre 42.

### 5.2 TALE-0 e T0Z1

TALE-0 usa il tipo `Risultato[Intero,Intero]` e le forme semantiche
`risultato` e `recupero_risultato`. La prima contiene `variante`, pari a
`successo` o `errore`, e un contenuto `Intero`; la seconda contiene il
risultato e il ripiego, con valutazione singola del primo.

T0Z1 assegna il codice di tipo 4 a `Risultato[Intero,Intero]`, l'etichetta 20
alla costruzione e l'etichetta 21 al recupero. La costruzione codifica
variante `u8`, dimensione `u32` e contenuto; il recupero codifica due segmenti
dimensionati `u32`, prima il risultato e poi il ripiego. Le applicazioni e le
firme possono usare il codice 4 come risultato, ma i parametri restano
`Intero` nel profilo.

### 5.3 RIG1 e analisi totale

L'abbassamento rappresenta `Risultato[Intero,Intero]` come la somma RI
`Somma[Intero,Intero]`: `successo` usa il lato 0, `errore` il lato 1.
`recupera` emette un solo valore somma e un `salta_somma` verso due blocchi
distinti, entrambi con un parametro `Intero`. Il blocco di successo restituisce
il parametro; quello d'errore restituisce il ripiego e deve comunque accettare
il codice d'errore, così l'analisi resta totale.

### 5.4 ABI candidata

Una funzione che restituisce il risultato composto usa `X0` per la variante
(`0` successo, `1` errore) e `X1` per il contenuto. Una chiamata con risultato
composto salva entrambe le celle prima di proseguire. Le firme `Intero` e gli
argomenti non cambiano.

## 6. Proprietà

### 6.1 Proprietà garantite

- distinzione statica fra `Intero` e `RisultatoIntero`;
- costruzione, inoltro e gestione espliciti;
- valutazione singola dell'operando di `recupera`;
- analisi esaustiva delle due varianti;
- assenza di sentinelle e svolgimento invisibile della pila;
- T0Z1, RIG1, TALO e Mach-O deterministici;
- variante e contenuto conservati attraverso almeno due chiamate.

### 6.2 Proprietà non garantite

La proposta non introduce parametri `RisultatoIntero`, tipi generici, codici
d'errore nominali, più di due varianti, combinatori monadici, cattura implicita,
effetti o diagnostica autenticata.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza fra sorgente, TALE-0 e T0Z1 per il canone e la variante;
2. firma composta conservata nelle due funzioni intermedie;
3. una sola chiamata a `inoltra` nel blocco di ingresso di `principale`;
4. `salta_somma` totale verso successo ed errore;
5. RIG1 byte-identica fra prodotto Seed e oracolo;
6. ABI `X0`/`X1` e uscite RI/native 42 e 24;
7. rifiuto di firme, costruttori, recuperi e tipi incompatibili;
8. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 223 byte; SHA-256 `2f0644f7e91b1217d6b5fc0c5006364cad51bd3f907915296c2c974b0b5be4d2` |
| T0Z1 | 116 byte; SHA-256 `cefe92e6c3c8c364f3418732950b951e5d1f41524a27f40c024d921728e84871`; byte-identica fra prodotto Seed e oracolo |
| RIG1 | 216 byte; SHA-256 `fdcba325326698bd2514c56eab5ebfd4af69cce6d7cad787e1324721529a3095`; byte-identica fra prodotto Seed e oracolo |
| TALO | 506 byte; SHA-256 `bb8edb61e774517a645f7232c7003acd33f889d77909e11e9f3ca6b4e27da62c`; ABI composta `X0`/`X1` byte-identica |
| Mach-O pre-firma | 20.480 byte; SHA-256 `2c553c51ed792c5fbb59fae4dd85a45bf26258a15e57e6b737e780c0f23a6928`; uscita nativa 42 |
| Stadi Seed osservabili | TALE→T0Z1 20.667 byte; T0Z1→RIG1 2.354; RIG1→TALO 31.967; TALO→Mach-O 6.840 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 116/216/506 byte; Mach-O 20.480 byte; uscite RI e nativa 24 |
| Prove negative condivise | 213 ingressi sorgente/storici, 88 T0Z1 nel produttore centrale, 81 T0Z1 nel trasformatore e sei corruzioni RIG1 specifiche rifiutati |

I quattro stadi Seed del canone e della variante sono eseguiti separatamente
sulla macchina Seed; ogni uscita coincide byte per byte con l'oracolo. La firma
ad hoc viene applicata soltanto alle copie Mach-O destinate all'esecuzione.
Il trasformatore specializzato PNT-0392 resta separato da quello generale: misura
2.354 byte e non fa crescere i prodotti storici; il maggiore percorso migrato
resta entro il limite con 64.194 byte.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366, PNT-0375, PNT-0391 e questa proposta restano Bozze. Il rischio
principale è validare il risultato soltanto nel sorgente ma trattarlo come
`Intero` a un confine successivo. Per questo le prove devono corrompere firme e
tipi sia in T0Z1 sia in RIG1, oltre a eseguire entrambe le varianti.

## 9. Evoluzione e compatibilità

Un incremento successivo può ammettere parametri risultato, sostituire la
specializzazione con `Risultato[T, E]` o introdurre selezioni che producono un
risultato. Tali estensioni richiedono una proposta dedicata. Le codifiche
esistenti restano valide perché i nuovi codici erano in precedenza illeciti.

## 10. Profili

Il profilo richiede tre funzioni pure, nullarie e acicliche: produttrice,
inoltratrice e `principale`. Il contenuto e il ripiego sono letterali
`0…65535`; il resto dei limiti T0Z1/RIG1 resta invariato.

## 11. Domande aperte

1. Parametri e legami locali di tipo risultato.
2. Generalizzazione a `Risultato[T, E]`.
3. Integrazione dei codici diagnostici del compilatore.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366, PNT-0375, PNT-0391 e questa proposta
(Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
