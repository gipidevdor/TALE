---
pnt: 0434
titolo: "Dipendenza transitiva nell'invocazione comune"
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
  - 0414
  - 0428
  - 0429
  - 0430
  - 0431
  - 0432
  - 0433
grado: G2
---

# PNT-0434 — Dipendenza transitiva nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0434 |
| Titolo | Dipendenza transitiva nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329…0338, PNT-0414, PNT-0428…0433 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta integra nello stesso `talec` la catena Accettata PNT-0338:
`applicazione` dipende da `matematica`, che a propria volta dipende da
`algebra`. La libreria intermedia consuma esplicitamente la TALI di `algebra`,
produce la propria TALI e un TALO non foglia ancora rilocabile; il principale
consuma soltanto la TALI di `matematica`.

Il comando, l'ordine delle tre sorgenti e i cinque percorsi conservabili restano
quelli di PNT-0433. Gli stessi stadi pubblici Seed riconoscono entrambe le
famiglie PNT-0337 e PNT-0338: non viene aggiunto un profilo, un comando o un
formato.

## 3. Motivazione

PNT-0433 porta tre unità nel comando comune, ma le due librerie sono foglie
indipendenti e soltanto il principale possiede rilocazioni. Per dare corpo a
una catena degli strumenti stratificabile serve che un'unità intermedia sia
insieme consumatrice di un'interfaccia, produttrice di un'interfaccia e
produttrice di un oggetto con riferimenti esterni.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Applicazioni costruite sopra due strati di libreria compilati separatamente |
| Nuova proprietà del compilatore | Una libreria consuma una TALI e conserva rilocazioni nel proprio TALO fino al collegamento |
| Avvicinamento a `talec` in TALE | Parte anteriore, verificatore e parte posteriore possono essere disposti in strati con dipendenze esplicite |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo o un comando dedicato | Continuerebbe la frammentazione dell'ingresso pubblico; respinta |
| Invocare il prodotto monolitico PNT-0338 | Nasconderebbe TALI, TALO e dipendenza intermedia; respinta |
| Far interpretare all'ospite firme e rilocazioni | Sposterebbe semantica fuori dal prodotto Seed; respinta |
| Estendere gli stadi pubblici esistenti | Conserva i confini e rende la scelta guidata dai sorgenti in Seed; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso e dipendenze

L'invocazione resta:

```text
talec algebra.tale matematica.tale applicazione.tale -o programma
```

Gli ingressi sono ordinati. `matematica` può appartenere alla famiglia
indipendente PNT-0337 oppure alla famiglia transitiva PNT-0338; la decisione è
presa dallo stadio Seed confrontando il sorgente. Nella famiglia transitiva:

1. `algebra` produce TALI e TALO;
2. `matematica` produce la propria TALI, consuma la TALI di `algebra` e produce
   il proprio TALO;
3. `applicazione` consuma la sola TALI di `matematica` e produce il terzo TALO;
4. il collegatore riceve e convalida i tre TALO come una famiglia indivisibile.

### 5.2 Prodotti conservabili

`--conserva-prodotti-modulari DIRECTORY` conserva gli stessi nomi di PNT-0433:

| Percorso | Prodotto transitivo | Dimensione |
| --- | --- | ---: |
| `algebra.tali` | interfaccia unaria di `algebra` | 62 byte |
| `matematica.tali` | interfaccia unaria `duevolte` | 63 byte |
| `algebra.talo` | oggetto foglia di `algebra` | 173 byte |
| `matematica.talo` | oggetto non foglia con due `CALL26` esterne | 303 byte |
| `applicazione.talo` | oggetto principale con una `CALL26` esterna | 259 byte |

Il collegatore risolve tre chiamate, produce il TALO collegato PNT-0338 da 225
byte e il Mach-O pre-firma da 20.480 byte con uscita nativa `42`.

### 5.3 Responsabilità e rifiuti

Gli stadi Seed riconoscono sorgenti, identità di modulo, firme, CRC, oggetti e
famiglie compatibili. Il coordinatore ospite trasporta byte e verifica soltanto
la forma esterna del prodotto: la dimensione esterna 60/63 della TALI seleziona
lo stadio del principale con due/una interfaccia, senza leggere nomi o firme.
Un incrocio fra gli oggetti PNT-0337 e PNT-0338 è rifiutato come oggetti
incompatibili.

Restano i codici diagnostici pubblici PNT-0433 per libreria, principale, TALI e
TALO. `--conserva-ri` continua a non applicarsi alla catena TALI/TALO.

## 6. Proprietà

- la TALI di `algebra` attraversa realmente il confine del compilatore della
  libreria intermedia;
- la TALI di `matematica` non incorpora quella di `algebra`;
- il principale non riceve implicitamente la TALI transitiva;
- il TALO intermedio conserva definizione e riferimenti esterni;
- i cinque prodotti restano autonomi, deterministici e byte-identici a
  PNT-0338;
- gli stadi PNT-0433 restano gli stessi e continuano ad accettare la famiglia
  indipendente;
- non viene definito alcun nuovo profilo pubblico né un grafo arbitrario.

## 7. Verifica

1. Confrontare le due TALI, i tre TALO e il Mach-O con PNT-0338.
2. Provare nell'interprete e nella macchina Seed il passaggio esplicito della
   TALI di `algebra` al compilatore di `matematica`.
3. Ripetere il comando e confrontare byte per byte prodotti e pre-firma.
4. Firmare ed eseguire il Mach-O, ottenendo stato `42`.
5. Rifiutare sorgenti troncati, TALI scambiate/corrotte, oggetti corrotti e
   famiglie PNT-0337/PNT-0338 incrociate.
6. Rieseguire le regressioni PNT-0331…0338 e PNT-0428…0433.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore TALI pubblico SeedBC | 12.085 byte; SHA-256 `9724bad64a2d0f9a6aa7a80c38874bc71e0fa0de1313b7587a4108b6ad45c04e` |
| Compilatore comune dei rami SeedBC | 7.131 byte; SHA-256 `44eafd2be7b51926a575b4720338079e004c8f58f173b019115bc156f49a0292` |
| Compilatore principale transitivo SeedBC | 4.864 byte; SHA-256 `4e13928ea24df8726209fc4ab61bc6597ea32f36a9507b9981b46742dbcad02c` |
| Collegatore a tre TALO SeedBC | 10.068 byte; SHA-256 `53ee742a0b5be09693244d3a6cb28387c692607565d6e0677a471e4f3c0092b3` |
| TALI `algebra` / `matematica` | 62 / 63 byte; SHA-256 `c60c1d60b33d15da5a677cdaeaf4a8f4db6991f95b02a9f939288e34002883bd` / `003f6f45da0219a3deb0002ceefafd6ddd8402f3b08a312789fc12ebc52e99ff` |
| TALO `algebra` / `matematica` / `applicazione` | 173 / 303 / 259 byte; SHA-256 `10fd7e790ea1163c4589480c3ab94c11a11964d15e5254dbba48b5a77e9ec28f` / `7d3426f6ebb7765e1ad3e1e3577c5f193eccf115a6be0e60e598b65cee02eeac` / `06f83aefc3b222ba52987a46eca24590ed7d04397c1674bec3185b52d7897437` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `20f256755214b3e06653faccd0fe43915614920810067d377cb9f306fcb5999d` |

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-pubblica.seed` e
`src/seed/talec-dipendenza-transitiva.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-algebra,libreria-matematica-transitiva,principale-transitivo}.tale`;
prova ↔ `strumenti/verifica-interfaccia-pubblica-tale.py`; macchina Seed ↔
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| La dipendenza transitiva viene ricostruita nell'ospite | La TALI è argomento osservabile dello stadio Seed intermedio |
| Il principale riceve dipendenze non dichiarate | Lo stadio transitivo valida soltanto la TALI di `matematica` |
| Famiglie incompatibili vengono collegate | Il linker Seed accetta soltanto terne canoniche complete |
| Regressione del caso PNT-0337 | Gli stessi ingressi pubblici vengono provati per entrambe le famiglie |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile è integrare il grafo a diamante PNT-0339, rendendo
osservabile una quarta unità senza fondere interfacce e oggetti. PNT-0434 non
definisce un grafo arbitrario, il rilevamento dei cicli o quantità variabili.

## 10. Profili

Non viene definito alcun nuovo profilo pubblico.

## 11. Riferimenti

- [PNT-0338](PNT-0338-dipendenza-transitiva-moduli.md)
- [PNT-0433](PNT-0433-tre-unita-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
