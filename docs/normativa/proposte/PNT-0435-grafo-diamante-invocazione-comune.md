---
pnt: 0435
titolo: "Grafo a diamante nell'invocazione comune"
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
  - 0337
  - 0338
  - 0339
  - 0414
  - 0428
  - 0429
  - 0430
  - 0431
  - 0432
  - 0433
  - 0434
grado: G2
---

# PNT-0435 — Grafo a diamante nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0435 |
| Titolo | Grafo a diamante nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329…0339, PNT-0414, PNT-0428…0434 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta integra nello stesso `talec` il grafo a diamante Accettato
PNT-0339. L'invocazione riceve quattro sorgenti ordinati: `algebra`,
`matematica`, `calcolo` e `applicazione`. I due rami consumano esplicitamente
la stessa TALI di `algebra`; il principale consuma soltanto le TALI derivate di
`matematica` e `calcolo`; il collegatore riceve quattro TALO distinti.

Non viene aggiunto un profilo, un comando, un contenitore di interfacce o un
formato. Gli stadi pubblici Seed già introdotti da PNT-0428…0434 vengono
estesi per riconoscere il quarto ruolo e conservano invariati TALI e TALO v1.

## 3. Motivazione

PNT-0434 rende osservabile una dipendenza transitiva, ma non una dipendenza
condivisa. Un compilatore stratificato deve poter alimentare due fasi sorelle
con lo stesso contratto di una libreria fondamentale e collegarle una sola
volta, senza duplicare la dipendenza né ricostruire il grafo nell'ospite.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Applicazioni composte da due librerie che condividono una dipendenza |
| Nuova proprietà del compilatore | Una TALI alimenta due compilazioni indipendenti e quattro TALO convergono sulla stessa definizione |
| Avvicinamento a `talec` in TALE | Fasi sorelle del compilatore possono riusare servizi comuni mantenendo confini separati e verificabili |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo o comando `diamante` | Reintrodurrebbe la frammentazione che la serie PNT-0428…0434 elimina; respinta |
| Invocare il prodotto monolitico PNT-0339 | Nasconderebbe il riuso della TALI e i sette prodotti modulari; respinta |
| Fondere le tre TALI o i quattro TALO | Creerebbe un formato estraneo al canone Accettato; respinta |
| Estendere gli stadi pubblici per ruolo | Mantiene i prodotti v1 e rende osservabile ogni arco del diamante; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso e dipendenze

L'invocazione è:

```text
talec algebra.tale matematica.tale calcolo.tale applicazione.tale -o programma
```

Gli ingressi sono ordinati e devono appartenere alla famiglia PNT-0339:

1. `algebra` produce una TALI e un TALO;
2. `matematica` e `calcolo` producono ciascuna una TALI, consumano entrambi la
   stessa TALI di `algebra` e producono due TALO non foglia;
3. `applicazione` consuma, in quest'ordine, le sole TALI di `matematica` e
   `calcolo` e produce il quarto TALO;
4. il collegatore convalida la famiglia completa e risolve sette `CALL26`.

### 5.2 Prodotti conservabili

`--conserva-prodotti-modulari DIRECTORY` conserva:

| Percorso | Prodotto | Dimensione |
| --- | --- | ---: |
| `algebra.tali` | interfaccia di `algebra` | 62 byte |
| `matematica.tali` | interfaccia unaria `duevolte` | 63 byte |
| `calcolo.tali` | interfaccia unaria `trevolte` | 60 byte |
| `algebra.talo` | oggetto foglia | 173 byte |
| `matematica.talo` | ramo con due rilocazioni | 303 byte |
| `calcolo.talo` | ramo con tre rilocazioni | 327 byte |
| `applicazione.talo` | principale con due rilocazioni | 317 byte |

Il collegatore produce il TALO collegato PNT-0339 da 273 byte e il Mach-O
pre-firma da 20.480 byte con uscita nativa `42`.

### 5.3 Responsabilità e rifiuti

La selezione dei ruoli, la validazione delle identità e firme TALI, il consumo
della TALI condivisa e la validazione della famiglia TALO appartengono agli
stadi Seed. Il coordinatore ospite materializza byte, invoca gli stadi e
verifica solo forma e dimensione esterne dei prodotti.

Sono rifiutati sorgenti fuori posizione o troncati, TALI scambiate o corrotte,
oggetti alterati, rilocazioni modificate e incroci con le famiglie PNT-0337 o
PNT-0338. `--conserva-ri` non si applica alla catena TALI/TALO.

## 6. Proprietà

- la stessa sequenza di byte della TALI di `algebra` attraversa due stadi di
  compilazione distinti;
- le TALI dei due rami restano autonome e non incorporano la dipendenza comune;
- il principale non riceve implicitamente la TALI di `algebra`;
- i sette prodotti modulari sono deterministici e byte-identici a PNT-0339;
- il collegamento converge su una sola definizione `_incrementa`;
- le invocazioni da una a tre unità restano compatibili;
- non viene definito un grafo arbitrario né un nuovo profilo pubblico.

## 7. Verifica

1. Confrontare le tre TALI, i quattro TALO e il Mach-O con PNT-0339.
2. Provare nell'interprete e nella macchina Seed che i due rami ricevano la
   stessa TALI di `algebra` e che il principale riceva le sole TALI derivate.
3. Ripetere il comando e confrontare byte per byte prodotti e pre-firma.
4. Firmare ed eseguire il Mach-O, ottenendo stato `42`.
5. Rifiutare sorgenti troncati o scambiati, TALI scambiate/corrotte, oggetti
   alterati e famiglie incompatibili.
6. Rieseguire le regressioni PNT-0331…0339 e PNT-0428…0434.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore TALI pubblico SeedBC | 12.085 byte; SHA-256 `9724bad64a2d0f9a6aa7a80c38874bc71e0fa0de1313b7587a4108b6ad45c04e` |
| Compilatore comune dei rami SeedBC | 7.131 byte; SHA-256 `44eafd2be7b51926a575b4720338079e004c8f58f173b019115bc156f49a0292` |
| Compilatore principale del diamante SeedBC | 5.783 byte; SHA-256 `eefd7cdd1a8a71774af8a3a776631466f8b4081e38bc6185da5ad4403d8c21bb` |
| Collegatore a quattro TALO SeedBC | 12.219 byte; SHA-256 `01db50a49c512692d4d08d98d5dd978f7df4b14b6da752b10201fd76ace8fdc1` (artefatto condiviso evoluto da PNT-0436) |
| TALI `algebra` / `matematica` / `calcolo` | 62 / 63 / 60 byte; SHA-256 `c60c1d60b33d15da5a677cdaeaf4a8f4db6991f95b02a9f939288e34002883bd` / `003f6f45da0219a3deb0002ceefafd6ddd8402f3b08a312789fc12ebc52e99ff` / `bd81c25171d8dd5c11edf886f9b465c2667254fb4787f40f954305a775b257cd` |
| TALO `algebra` / `matematica` / `calcolo` / `applicazione` | 173 / 303 / 327 / 317 byte; SHA-256 `10fd7e790ea1163c4589480c3ab94c11a11964d15e5254dbba48b5a77e9ec28f` / `7d3426f6ebb7765e1ad3e1e3577c5f193eccf115a6be0e60e598b65cee02eeac` / `f447145a0bb1fa654c36c938388f552bd2d23a7eed69d2ac4d26742bd520721e` / `e888231e8e033c4353f5589ee5cb682d5528d9717f0c4f5b69ec3a827fdf3155` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `a771c88d506dc309dc0d7ddf6c96d6100d3984b4a08ed44f1017b2f6ca02a7b6` |

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-pubblica.seed` e
`src/seed/talec-grafo-diamante.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-algebra,libreria-matematica-transitiva,libreria-calcolo-diamante,principale-diamante}.tale`;
prova ↔ `strumenti/verifica-interfaccia-pubblica-tale.py`; macchina Seed ↔
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| L'ospite duplica o ricostruisce la dipendenza comune | I due compilatori Seed ricevono esplicitamente la medesima TALI |
| Il principale riceve dipendenze non dichiarate | Lo stadio Seed accetta soltanto TALI `matematica` e `calcolo` |
| TALI dei rami scambiate | Identità, simbolo e firma sono convalidati per posizione in Seed |
| Famiglie incompatibili vengono collegate | Il linker Seed accetta soltanto la quaterna canonica PNT-0339 |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile è integrare PNT-0340, rendendo il collegamento
indipendente dall'ordine dei quattro TALO senza modificare il loro formato.
PNT-0435 non definisce quantità variabili, rilevamento dei cicli o scoperta
automatica delle unità.

## 10. Profili

Non viene definito alcun nuovo profilo pubblico.

## 11. Riferimenti

- [PNT-0339](PNT-0339-grafo-diamante-moduli.md)
- [PNT-0434](PNT-0434-dipendenza-transitiva-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
