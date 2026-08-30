---
pnt: 0357
titolo: "Ingresso RIM1 esterno per la parte posteriore Seed"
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
  - 0007
  - 0013
  - 0350
  - 0356
grado: G2
---

# PNT-0357 — Ingresso RIM1 esterno per la parte posteriore Seed

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0357 |
| Titolo | Ingresso RIM1 esterno per la parte posteriore Seed |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0005, PNT-0007, PNT-0013, PNT-0350, PNT-0356 |
| Grado | G2 |
| Stato attuativo | Accettata; ingresso RIM1 esterno → parte posteriore Seed byte-identica |

## 2. Abstract

La proposta rende RIM1 un ingresso file osservabile della parte posteriore
Seed. Un involucro deterministico materializza i byte ricevuti mediante gli
opcode seedbc v1 già normati e invoca la parte posteriore con valore e
dimensione espliciti. La macchina Seed, il formato seedbc e RIM1 non cambiano;
la validazione semantica resta interamente nel prodotto Seed.

## 3. Motivazione

La separazione attuativa successiva a PNT-0356 ha prodotto due artefatti sotto
`FILE_CAP`, ma il secondo incorporava ancora il riferimento RIM1 canonico. Ciò
provava la divisione fisica senza provare un vero contratto d'ingresso.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna nuova sintassi utente; ogni RIM1 entro il limite dell'involucro può raggiungere la parte posteriore separata |
| Nuova proprietà del compilatore | Il confine RIM1 è fornito come file esterno, materializzato senza interpretazione ospitante e validato dal prodotto |
| Avvicinamento a `talec` in TALE | Parte anteriore e parte posteriore possono evolvere come prodotti distinti collegati da un artefatto serializzato |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un opcode di lettura file alla VM Seed | Modificherebbe inutilmente PNT-0007 e il nucleo macchina |
| Conservare il riferimento nel sorgente Seed | Non costituisce un ingresso esterno |
| Interpretare o convertire RIM1 nell'ambiente ospitante | Sposterebbe semantica di prodotto fuori da Seed |
| Materializzare byte non interpretati nell'involucro seedbc v1 | Riusa il contratto esistente e lascia validazione e generazione al prodotto; soluzione proposta |

## 5. Specifica / soluzione

### 5.1 Contratto dello strumento

L'emettitore dell'involucro accetta:

- un file di byte RIM1 fornito esplicitamente con `--ri-input`;
- una dimensione da zero a 4096 byte;
- il punto d'ingresso Seed parametrico
  `TalecRiMinimaBackendE2E(ri: Elenco[Byte], dim: Naturale64)`.

In assenza dell'opzione, la generazione riproducibile del vettore golden usa
`docs/normativa/vettori/ri-minima/controllo.rim1.hex`. L'assenza dell'opzione è
una comodità di costruzione del riferimento, non un ingresso implicito del
prodotto eseguito.

### 5.2 Involucro seedbc

L'involucro:

1. crea un `Elenco[Byte]` vuoto;
2. materializza ogni byte nell'ordine ricevuto con `push_u8`, `da_byte` e
   `concat`;
3. spinge la dimensione effettiva;
4. chiama la parte posteriore parametrica;
5. termina con `halt` sul risultato.

Non introduce opcode, sezioni o versioni seedbc. A parità di byte RIM1,
l'involucro è byte-identico.

### 5.3 Autorità di validazione

L'emettitore ospitante controlla soltanto il limite meccanico di 4096 byte e
non riconosce magia, profilo, record o provenienza RIM1. La parte posteriore
Seed invoca `ValidaRiMinima` prima della generazione. Un ingresso illecito
non raggiunge l'emettitore AArch64; PNT-0358 propone che l'attuazione corrente
produca in sua vece la diagnostica strutturata `TRD1`.

## 6. Proprietà

### 6.1 Garantite nel candidato

- ingresso RIM1 proveniente da un file esterno;
- nessuna semantica RIM1 nell'involucro ospitante;
- validazione Seed prima della generazione;
- riproducibilità dell'involucro;
- equivalenza byte per byte col prodotto monolitico sul canone;
- entrambi gli stadi sotto `FILE_CAP`.

### 6.2 Non garantite

La proposta non aggiunge streaming, file oltre 4096 byte, caricamento diretto di file dalla VM o
capacità dinamica nel linguaggio. Non promuove PNT-0350…0356.

## 7. Verifica

1. Il primo stadio eseguito dalla macchina produce la RIM1 canonica.
2. Quegli stessi byte, forniti all'involucro come ingresso esterno, riproducono
   il golden seedbc della parte posteriore.
3. Il Mach-O coincide col prodotto monolitico e termina con stato 42.
4. Ingressi vuoto, troncato, con magia corrotta o byte residuo sono rifiutati;
   PNT-0358 ne propone separatamente la diagnostica strutturata.
5. Un ingresso oltre 4096 byte è rifiutato prima della materializzazione.
6. Golden e prodotti restano sotto `FILE_CAP` e sono riproducibili.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| L'involucro diventa un validatore ospitante | Copia soltanto byte e dimensione; le prove ostili raggiungono `ValidaRiMinima` Seed |
| Confondere specializzazione seedbc e lettura file nella VM | Il contratto dichiara esplicitamente che il file viene materializzato prima dell'esecuzione |
| Duplicare il riferimento canonico | Il golden viene letto da un solo vettore e confrontato con l'uscita del primo stadio |
| Trattare la Bozza come canone | Stato ripetuto in indice e documentazione di progetto |

## 9. Evoluzione e compatibilità

PNT-0007, seedbc v1 e RIM1 restano invariati. Un futuro caricamento diretto
dalla VM, un formato di invocazione generale o una dimensione osservabile
diversa richiedono una proposta successiva. Gli artefatti monolitici restano
prove storiche compatibili.

## 10. Profili

Profilo candidato della catena di autocompilazione per Apple
Silicon/AArch64/Mach-O; escluso dai profili Accettati finché questa proposta
resta Bozza.

## 11. Domande aperte

1. Contratto generale degli ingressi binari per strumenti Seed diversi da RIM1.
2. Tassonomia diagnostica oltre l'errore di forma proposto da PNT-0358.
3. Passaggio futuro da involucro specializzato a lettura diretta controllata.

## 12. Riferimenti

PNT-0001 §§19, 35–36, 40, 50.5; PNT-0005; PNT-0007; PNT-0013;
PNT-0350…0356 e PNT-0358 (Bozze); `docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/agentic/policy-evidenze.md`.
