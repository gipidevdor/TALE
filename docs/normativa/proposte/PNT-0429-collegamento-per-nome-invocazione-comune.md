---
pnt: 0429
titolo: "Collegamento per nome nell'invocazione comune"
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
  - 0414
  - 0428
grado: G2
---

# PNT-0429 — Collegamento per nome nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0429 |
| Titolo | Collegamento per nome nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329…0333, PNT-0414, PNT-0428 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta porta la generazione del codice e il collegamento per nome
PNT-0333 nella stessa invocazione pubblica introdotta dalla candidata
PNT-0428. Il principale può elencare `incrementa` e `raddoppia` in entrambi gli
ordini. Il TALO conserva l'ordine sorgente nella tabella dei simboli, le due
rilocazioni indicano rispettivamente `[0,1]` oppure `[1,0]` e il collegatore
risolve integralmente i nomi verso le definizioni della libreria.

TALI v1, i layout TALO e il formato Mach-O restano quelli delle PNT Accettate.
Non vengono introdotti profili, discriminanti, formati, opzioni o euristiche
basate sui nomi dei file.

## 3. Motivazione

PNT-0428 rende osservabili TALI e due TALO nella stessa invocazione, ma il suo
compilatore del principale e il suo collegatore accettano soltanto l'ordine
chiuso PNT-0331. PNT-0333 ha già eliminato l'associazione posizionale nei
prodotti Seed dedicati; lasciarla fuori dal comando pubblico manterrebbe due
catene con proprietà diverse.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Due unità multi-simbolo i cui importi qualificati possono essere riordinati senza cambiare le chiamate |
| Nuova proprietà del compilatore | L'ordine sorgente resta osservabile nel TALO, mentre il collegamento dipende soltanto dai nomi |
| Avvicinamento a `talec` in TALE | Le dipendenze fra futuri moduli del compilatore non dipendono dalla posizione nei file intermedi |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Normalizzare gli importi nell'involucro ospitante | Sposta analisi TALE fuori dal prodotto Seed; respinta |
| Continuare a usare indici fissi nel comando pubblico | Contraddice la proprietà Accettata PNT-0333; respinta |
| Aggiungere un selettore di profilo | Espone nuovamente la frammentazione storica; respinta |
| Riutilizzare i prodotti Seed PNT-0333 negli stadi PNT-0428 | Conserva formati, compilazione separata e autorità normativa; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso

L'interfaccia resta invariata:

```text
talec libreria.tale principale.tale -o programma
```

Per la coppia multi-simbolo il principale ammette le sequenze canonica e
invertita definite da PNT-0333. Ogni importo deve comparire esattamente una
volta; la composizione eseguita resta `raddoppia(incrementa(20))`.

### 5.2 Prodotti separati

La libreria produce la stessa TALI da 87 byte e lo stesso TALO da 216 byte in
entrambi i casi. Il principale produce uno dei due TALO da 320 byte:

| Ordine importi | Simboli esterni | Indici delle rilocazioni | SHA-256 TALO principale |
| --- | --- | --- | --- |
| `incrementa`, `raddoppia` | `_incrementa`, `_raddoppia` | `[0,1]` | `432d2bc9f47cb874971fef93cc47400a4ceda1c74a3c575953067b432f2f22a4` |
| `raddoppia`, `incrementa` | `_raddoppia`, `_incrementa` | `[1,0]` | `f240e1fc50103ef26acfea887c61529326f8758ecc81e16f8fda8b369c2c416b` |

L'opzione `--conserva-prodotti-modulari` conserva l'alternativa effettivamente
prodotta; non la riscrive nell'ordine canonico.

### 5.3 Collegamento

Il collegatore pubblico usa il contratto PNT-0333: per ogni rilocazione legge
il simbolo indicato, confronta il nome con le definizioni del TALO libreria e
calcola la destinazione dalla definizione trovata. I due TALO principali
producono lo stesso Mach-O pre-firma da 20.480 byte con SHA-256
`abdf5b32b49f4ecfc55cb381d9b67fdecd1985190def2a6bfa4ae18af42fd354`.

### 5.4 Diagnostica

Restano i codici TFD1 PNT-0428. Un importo duplicato o mancante produce
`TALE-E-TALEC-INTERFACCIA-PRINCIPALE-001`; una TALI incoerente produce
`TALE-E-TALEC-INTERFACCIA-TALI-001`; un TALO estraneo, troncato o con
nome/rilocazione incoerenti produce
`TALE-E-TALELD-INTERFACCIA-OGGETTI-001`.

## 6. Proprietà

- l'ordine sorgente degli importi è conservato nel TALO;
- gli indici delle rilocazioni seguono i nomi chiamati;
- la posizione dei record TALI non determina la posizione dei simboli TALO;
- il collegamento produce la stessa immagine per entrambe le permutazioni;
- TALI e i due TALO restano confini osservabili e conservabili;
- l'involucro ospitante non analizza né normalizza sorgente, TALI o TALO;
- il percorso canonico PNT-0428 resta byte-identico.

## 7. Verifica

1. Compilare due volte ciascun ordine con il comando pubblico.
2. Confrontare TALI e TALO libreria con gli oracoli PNT-0331/PNT-0332.
3. Confrontare i due TALO principali con l'oracolo indipendente PNT-0333.
4. Verificare tabella dei nomi e rilocazioni `[0,1]`/`[1,0]`.
5. Verificare che i Mach-O pre-firma siano byte-identici e che quello firmato
   termini con stato `42`.
6. Rifiutare sorgenti, TALI e TALO ostili, inclusa una rilocazione nuovamente
   associata per posizione.
7. Eseguire i quattro stadi e la permutazione sulla macchina Seed.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore TALI Seed corrente | 10.611 byte |
| Compilatore TALO libreria Seed corrente | 8.691 byte |
| Compilatore TALO principale per nome Seed corrente | 10.088 byte |
| Collegatore pubblico per nome Seed corrente | 12.560 byte |
| TALI / TALO libreria / TALO principale | 87 / 216 / 320 byte |
| Mach-O pre-firma | 20.480 byte |

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-pubblica.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/principale.tale` e
`principale-importi-invertiti.tale`; prova ↔
`strumenti/verifica-interfaccia-pubblica-tale.py`; macchina Seed ↔
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il collegatore continua ad associare per posizione | Permutazioni incrociate e TALO ostile con rilocazione posizionale |
| Il TALO viene normalizzato e perde l'ordine sorgente | Confronto integrale con due oracoli distinti |
| PNT-0429 viene confusa con un nuovo profilo | Nessun selettore o formato; PNT-0333 resta l'autorità Accettata |
| Il percorso canonico regredisce | Impronte e prove PNT-0428 conservate |

## 9. Evoluzione e compatibilità

PNT-0430 porta nello stesso comando il piano iterato PNT-0334, ammettendo uno o
due importi con layout TALO derivato. Conserva TALI/TALO separati e non richiede
un nuovo profilo. Gli involucri originali PNT-0429 misuravano 7.278 e 9.314
byte; le dimensioni correnti includono le estensioni PNT-0430…PNT-0433.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0331](PNT-0331-interfaccia-modulo-due-simboli.md)
- [PNT-0332](PNT-0332-interfaccia-binaria-parametrica-moduli.md)
- [PNT-0333](PNT-0333-codegen-collegamento-guidati-interfaccia.md)
- [PNT-0428](PNT-0428-interfaccia-tali-invocazione-comune.md)
- [PNT-0430](PNT-0430-piano-importi-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
