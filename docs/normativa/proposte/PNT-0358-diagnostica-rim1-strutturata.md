---
pnt: 0358
titolo: "Diagnostica strutturata della parte posteriore RIM1"
stato: Accettata
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/355"
sostituisce: null
sostituita_da: null
richiede:
  - 0005
  - 0013
  - 0350
  - 0357
grado: G2
---

# PNT-0358 — Diagnostica strutturata della parte posteriore RIM1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0358 |
| Titolo | Diagnostica strutturata della parte posteriore RIM1 |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0005, PNT-0013, PNT-0350, PNT-0357 |
| Grado | G2 |
| Stato attuativo | Accettata; diagnostica TRD1 su ingressi ostili della parte posteriore RIM1 |

## 2. Abstract

La proposta sostituisce il rifiuto vuoto della parte posteriore RIM1 con la
diagnostica binaria `TRD1`. Il risultato conserva il codice già candidato
`TALE-E-TALEC-RI-FORMA-001` e aggiunge la posizione del primo byte illecito o
mancante determinabile in sicurezza. Gli ingressi validi continuano a produrre
il Mach-O storico senza involucro e senza differenze di byte.

## 3. Motivazione

Il confine esterno di PNT-0357 distingue fisicamente i due stadi, ma un file
illecito produce soltanto un elenco vuoto. Ciò non permette al chiamante di
distinguere un errore di forma né di localizzarlo, e lascia incompleto il
contratto negativo della rappresentazione intermedia.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna nuova sintassi; gli strumenti possono trattare deterministicamente gli errori RIM1 |
| Nuova proprietà del compilatore | La parte posteriore restituisce un errore classificato e posizionato invece di un rifiuto opaco |
| Avvicinamento a `talec` in TALE | I due stadi dispongono di un confine positivo e negativo verificabile senza interpretazione ospitante |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare `[]` | Non trasporta classe né posizione dell'errore |
| Usare testo libero | Non offre campi autodelimitanti né confronto binario stabile |
| Avvolgere anche il Mach-O valido | Rompe inutilmente il prodotto positivo già verificato |
| Aggiungere `TRD1` soltanto agli errori | Conserva il successo byte-identico e rende il rifiuto osservabile; soluzione proposta |

## 5. Specifica / soluzione

### 5.1 Formato TRD1

Gli interi multibyte sono senza segno e little-endian.

| Offset | Dimensione | Campo |
| ---: | ---: | --- |
| 0 | 4 | magia ASCII `TRD1` |
| 4 | 2 | lunghezza `L` del codice diagnostico UTF-8 |
| 6 | `L` | codice diagnostico |
| `6 + L` | 4 | posizione byte nell'ingresso RIM1 |

Il formato deve essere consumato esattamente. In questo profilo `L` vale 25 e
il codice è `TALE-E-TALEC-RI-FORMA-001`.

### 5.2 Posizione

La posizione è il primo byte difforme per magia, profilo o riservato. Per un
file troncato indica il primo byte mancante; per byte residui indica il primo
byte eccedente. Se la testata è coerente ma i record tipizzati sono illeciti,
indica l'inizio dei record, offset 12. La posizione non supera la dimensione
dell'ingresso.

### 5.3 Risultato della parte posteriore

Un RIM1 valido produce il Mach-O pre-firma storico senza involucro. Un RIM1
illecito produce esattamente una diagnostica `TRD1` e non raggiunge la
generazione TALO/AArch64. L'involucro ospitante continua a copiare soltanto
byte e dimensione e non costruisce né interpreta la diagnostica.

## 6. Proprietà

### 6.1 Garantite nel candidato

- codice diagnostico stabile e autodelimitante;
- posizione deterministica e sicura;
- consumo esatto di 35 byte nel profilo iniziale;
- Mach-O valido byte-identico al prodotto precedente;
- produzione e classificazione nel prodotto Seed.

### 6.2 Non garantite

La proposta non introduce più codici RIM1, severità, messaggi localizzati,
righe e colonne sorgente, capacità dinamica o un involucro comune di successo.
Non promuove PNT-0350…0357.

## 7. Verifica

1. Tutte le venti corruzioni RIM1 interne producono un `TRD1` valido.
2. File vuoto, magia corrotta, troncamento e byte residuo producono sulla
   macchina di fondazione posizioni rispettivamente 0, 0, 420 e 421.
3. Il codice diagnostico e la dimensione sono confrontati byte per byte.
4. Il caso valido continua a coincidere col Mach-O monolitico e termina 42.
5. Il prodotto SeedBC resta entro `FILE_CAP` ed è riproducibile.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Accesso fuori limite durante la diagnosi | Testata controllata prima di indicizzare; il troncamento termina alla dimensione ricevuta |
| Semantica duplicata nell'ambiente ospitante | Il prodotto Seed genera tutti i campi; l'oracolo li confronta soltanto |
| Confusione fra Mach-O e diagnosi | Le magie `Mach-O` e `TRD1` sono disgiunte |
| Trattare la Bozza come canone | Stato ripetuto nell'indice e nella documentazione di progetto |

## 9. Evoluzione e compatibilità

Il successo resta compatibile byte per byte. I consumatori che assumevano
`[]` per un errore candidato devono riconoscere `TRD1`; non esiste un contratto
Accettato sostituito. Nuovi codici o campi richiedono una proposta successiva.

## 10. Profili

Profilo candidato della parte posteriore Seed per RIM1 su Apple
Silicon/AArch64/Mach-O; escluso dai profili Accettati finché la proposta resta
Bozza.

## 11. Domande aperte

1. Tassonomia di errori RIM1 più precisa del codice di forma generale.
2. Collegamento della provenienza RIM1 a riga e colonna del sorgente.
3. Eventuale risultato discriminato comune per tutti gli strumenti Seed.

## 12. Riferimenti

PNT-0001 §§35–36, 40, 50.5; PNT-0005; PNT-0013; PNT-0350; PNT-0357
(Bozze); `docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/agentic/policy-evidenze.md`.
