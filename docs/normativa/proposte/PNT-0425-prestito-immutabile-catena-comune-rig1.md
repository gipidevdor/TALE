---
pnt: 0425
titolo: "Prestito immutabile nella catena comune RIG1"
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
  - 0005
  - 0007
  - 0013
  - 0316
  - 0327
  - 0364
  - 0365
  - 0366
  - 0424
grado: G2
---

# PNT-0425 — Prestito immutabile nella catena comune RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0425 |
| Titolo | Prestito immutabile nella catena comune RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0327, PNT-0364…0366, PNT-0424 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta fonde il prestito immutabile call-scoped PNT-0327 nella catena
comune `TALE → T0Z1 → RIG1 → TALO → Mach-O`. Il chiamante presta direttamente
una cella `VettorePosseduto[Intero;4]`; la RIG nomina proprietario e parametro
prestato ma non contiene indirizzi. Il backend materializza l'indirizzo soltanto
durante la chiamata e il validatore impedisce copia, conservazione, inoltro e
restituzione. `T0R1` resta un ingresso storico di migrazione e non diventa un
profilo pubblico.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Una procedura può visitare una tabella posseduta dal chiamante senza copiarla né trasferirla |
| Nuova proprietà del compilatore | La durata del riferimento coincide strutturalmente con una chiamata e viene verificata prima del backend |
| Avvicinamento a `talec` in TALE | Analizzatori e abbassatori possono consultare tabelle di fase tramite ausiliarie di sola lettura |

PNT-0424 rende concreta la cella di frame ma la confina alla procedura
proprietaria. La capacità successiva non è un altro profilo: è la composizione
di quella stessa cella con una chiamata tipata.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Copiare la parola `u64` nella chiamata | Perderebbe identità, durata e proprietà del prestito; respinta |
| Inserire un indirizzo come valore T0Z1/RIG1 | Renderebbe il riferimento copiabile e osservabile; respinta |
| Conservare soltanto il percorso `T0R1`/RIM1 | Manterrebbe la frammentazione che questa serie deve eliminare; respinta |
| Conversione proprietario→prestito nel solo arco di chiamata | Rende la durata strutturale e verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Sorgente candidato

Si applicano sintassi e diagnosi della PNT-0327 Accettata: una procedura può
ricevere esattamente un parametro `PrestitoVettore`, restituisce `Intero` e usa
soltanto `lunghezza` o `elemento`; `presta(nome)` è ammesso esclusivamente come
argomento diretto, con `nome` proprietario di quattro membri. Il primo corpus
comune conserva anche il caso in cui il chiamante possiede due celle distinte e
presta la prima. Omissione di `presta` e descrittore compatto restano rifiutati.

### 5.2 T0Z1 candidata

Il tipo `7` denota `PrestitoImmutabile[VettorePosseduto[Intero;4]]` ed è
ammesso soltanto come parametro di procedura. La chiamata ordinaria `12`
registra tipo formale `7`, mentre il suo argomento è il riferimento locale di
tipo `6`: questa coppia è la conversione call-scoped e non costruisce un valore
prestito copiabile. L'etichetta `26` produce un `Intero` mediante accesso
totalizzato a parametro prestato, indice e ripiego dimensionati. `lunghezza`
viene normalizzata nel letterale quattro. Il riferimento locale proprietario e
il parametro prestato restano tipi distinti.

### 5.3 RIG1 candidata

Il tipo `7` conserva il significato prestato ed è ammesso soltanto nella firma
di un parametro. L'operazione `25`,
`elemento_prestito_immutabile_totalizzato`, contiene destinazione `Intero`,
parametro prestato, indice e ripiego. Una chiamata può soddisfare un parametro
formale `7` soltanto con un proprietario `6`; nessun altro adattamento di tipo è
ammesso. Il tipo `7` può essere definito soltanto dall'operazione parametro e
usato soltanto dall'operazione `25`; è vietato in risultati, blocchi, archi,
altre chiamate e operazioni aritmetiche.

### 5.4 Stadi e ABI

La parte anteriore scalare produce materialmente `T0Z1`; il trasformatore Seed
separato produce quindi `RIG1`. La separazione è interna al comando unico,
mantiene entrambi gli stadi sotto `FILE_CAP` e rende osservabile il confine
semantico senza introdurre selettori o profili.

Nel chiamante AArch64 l'argomento formale `7` materializza in `X0` l'indirizzo
della cella proprietaria. Il chiamato conserva quel valore nel proprio slot,
lo ricarica per la sola `LDR` indiretta e non lo espone. Il frame proprietario
resta attivo fino al ritorno.

## 6. Proprietà

- possesso conservato dal chiamante;
- una sola vista immutabile e durata limitata alla chiamata;
- nessun indirizzo in T0Z1 o RIG1;
- nessuna copia, fuga, restituzione, conservazione o inoltro;
- accesso totalizzato e lunghezza quattro;
- `T0R1` incorporata soltanto come migrazione;
- nessun profilo o selettore pubblico nuovo.

## 7. Verifica

Le prove coprono accesso, lunghezza e scelta del primo fra due proprietari,
confrontano byte per byte percorso sorgente diretto e migrazione `T0R1`, quindi
attraversano RIG1, TALO, Mach-O ed esecuzione nativa con stato `42`.

| Vettore | T0Z1 | RIG1 | TALO | SHA-256 Mach-O pre-firma |
| --- | ---: | ---: | ---: | --- |
| `accesso-prestato.tale` | 127 | 135 | 419 | `009e49a368840bf77cccb69312bd4f9f574ac651b14dcd8804b84e1686f45062` |
| `lunghezza-prestata.tale` | 121 | 134 | 387 | `60378646bcd5f913e21c6ca0f4c6f04f6f4a384417d2a711d1501efd0907da06` |
| `due-proprietari.tale` | 148 | 146 | 434 | `dfcb72a353318e6dd38ce34da30e355113f2c355a16dde6cca78eb3bdf53c8ad` |

Gli artefatti Seed separati misurano 48.990 byte per la parte anteriore
scalare, 19.376 per il trasformatore T0Z1→RIG1, 57.802 per il validatore e
54.303 per la parte posteriore; restano tutti sotto `FILE_CAP = 65.536`.
L'ingresso scalare massimo di 485 byte produce un involucro misurato da 49.604
byte.

I negativi Accettati conservano omissione dell'operatore e prestito di un
descrittore compatto. Cinque mutazioni RIG1 coprono parametro prestato fuori
firma, chiamata senza proprietario, uso incompatibile, inoltro e accesso con
tipo incompatibile: l'oracolo le rifiuta e il prodotto Seed restituisce TRG1.
La suite complessiva rifiuta inoltre 243 T0Z1 ostili e 81 ingressi T0Z1 della
prova RIG1.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Trattare il prestito come valore copiabile | Non esiste un'operazione RIG1 che lo costruisca nel chiamante |
| Passare la parola invece dell'indirizzo | Il backend consulta il tipo formale `7` e materializza la cella |
| Fuga dal chiamato | Tipo `7` escluso da risultati, archi e chiamate |
| Nascondere la crescita dentro un artefatto oltre limite | Parte anteriore T0Z1 e trasformatore RIG1 restano prodotti Seed separati |

## 9. Evoluzione e compatibilità

PNT-0327 resta il canone Accettato del comportamento. Le nuove codifiche sono
candidate finché questa proposta resta Bozza e non modificano `T0R1`, RIM1 o i
prodotti Accettati. Prestiti multipli PNT-0328, mutazione e durate oltre la
chiamata sono esclusi da questo incremento.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0327](PNT-0327-prestito-immutabile-call-scoped.md)
- [PNT-0364](PNT-0364-ri-generale-a-blocchi-v1.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0424](PNT-0424-vettore-posseduto-catena-comune-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
