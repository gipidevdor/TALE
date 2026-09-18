---
pnt: 0427
titolo: "Moduli sorgente nella catena comune RIG1"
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
  - 0364
  - 0365
  - 0366
  - 0414
grado: G2
---

# PNT-0427 — Moduli sorgente nella catena comune RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0427 |
| Titolo | Moduli sorgente nella catena comune RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329, PNT-0330, PNT-0364…0366, PNT-0414 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come regressione candidata; PNT-0438 usa i due TALO separati nell'invocazione comune |

## 2. Abstract

La proposta porta le due unità sorgente minime PNT-0330 nell'ingresso
operativo comune di `talec`. Il compilatore riceve nell'ordine libreria e
principale, convalida separatamente identità, esportazione e uso qualificato,
risolve l'unico legame ammesso e produce una sola `RIG1` ordinaria con le
procedure `incrementa` e `principale`. Da quel confine in poi usa senza
varianti la catena comune `RIG1 → TALO → Mach-O`.

Non viene aggiunto un profilo, un discriminante, un tipo o un'operazione. Il
prodotto Accettato PNT-0330 continua a dimostrare la compilazione separata in
due TALO e il collegamento `CALL26`; il percorso qui definito è una candidata
di fusione del frontend modulare nel compilatore comune e non lo sostituisce.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Il comando pubblico compila un programma formato da due unità modulo dichiarate |
| Nuova proprietà del compilatore | Risoluzione qualificata e codice ordinario convergono nella stessa RIG1 verificata |
| Avvicinamento a `talec` in TALE | Il compilatore può essere suddiviso in unità sorgente senza scegliere un eseguibile di profilo diverso |

PNT-0330 possiede già sintassi, semantica e prova della compilazione separata,
ma il comando operativo comune accetta finora un solo file e non raggiunge
quel prodotto. Mantenere due ingressi pubblici distinti prolungherebbe la
frammentazione che la serie PNT-0414…0426 sta eliminando.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un'opzione o un eseguibile di profilo | Espone ancora la selezione storica; respinta |
| Concatenare i due testi prima dell'analisi | Perde identità, ruoli e uso qualificato; respinta |
| Cambiare RIG1 con record modulari | Non serve al minimo programma già risolto; respinta |
| Convalidare le unità, risolvere il legame e produrre procedure RIG1 ordinarie | Riusa integralmente gli stadi comuni; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso pubblico

`talec` accetta uno o due percorsi sorgente posizionali. Un solo percorso
conserva il comportamento PNT-0414…0426. Due percorsi selezionano per arità,
non per opzione o profilo, il programma modulare minimo e hanno ruoli ordinati:

```text
talec libreria.tale principale.tale -o programma
```

I percorsi devono essere file regolari, distinti fra loro, dall'uscita e
dall'eventuale RI conservata. Più di due ingressi sono rifiutati.

### 5.2 Analisi e risoluzione

Si applicano senza estensione la grammatica e le regole PNT-0330. Le due unità
sono analizzate separatamente; il testo non viene concatenato. Soltanto dopo
la convalida completa, il legame dichiarato
`matematica.incrementa` viene risolto nella procedura `incrementa` e il
frontend Seed emette il programma semantico normalizzato nella RI comune.

Il risultato candidato è la normale `RIG1` a due procedure già rappresentabile
da PNT-0366. La provenienza modulare non sopravvive nella RI perché, dopo la
risoluzione chiusa dell'unico uso, non cambia tipizzazione, controllo,
generazione del codice o collegamento. Non sono ammessi nomi impliciti.

### 5.3 Diagnostica

Un errore nell'unità libreria produce `TFD1` con codice
`TALE-E-TALEC-MODULO-LIBRERIA-001`; un errore nell'unità principale produce
`TALE-E-TALEC-MODULO-PRINCIPALE-001`. Posizione, riga e colonna sono `0`, `1`
e `1`: il validatore PNT-0330 è un riconoscitore chiuso dell'intera unità e non
espone ancora l'offset del primo token discordante. Il comando associa la
diagnostica al percorso corretto.

### 5.4 Stadi osservabili

| Stadio | Ingresso | Uscita | Proprietà |
| --- | --- | --- | --- |
| Parte anteriore modulare Seed | due sequenze UTF-8 ordinate | `RIG1` oppure `TFD1` | deterministica, limite per unità 512 byte |
| Parte posteriore comune Seed | `RIG1` | TALO | invariata e ostile-validante |
| Collegatore comune Seed | TALO | Mach-O pre-firma | invariato e deterministico |

Il comando può conservare la RIG1 con `--conserva-ri`. L'artefatto pre-firma è
byte-identico a parità di ingressi.

## 6. Proprietà

- ruoli e identità delle unità verificati prima della risoluzione;
- esportazione e uso qualificato non impliciti;
- nessuna concatenazione dei testi in ingresso;
- nessun selettore pubblico di profilo;
- nessuna nuova codifica T0Z1, RIG1 o TALO;
- backend, validatore RIG1 e collegatore comuni invariati;
- percorso separato PNT-0330 preservato come prodotto Accettato e regressione;
- uscita nativa canonica `42` su macOS arm64.

## 7. Verifica

Le prove devono coprire il vettore positivo PNT-0330, la variante con spazi e
commenti, tutti i negativi modulari Accettati, i ruoli invertiti, i percorsi
non distinti, l'arità dell'interfaccia pubblica e il limite di ingresso. Devono
confrontare interprete e artefatto Seed, convalidare la RIG1, attraversare TALO
e Mach-O, eseguire il programma con stato `42` e confrontare due pre-firma
byte per byte.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Frontend modulare Seed canonico | 3.069 byte |
| Frontend con entrambe le unità al limite di 512 byte | 4.565 byte |
| RIG1 | 131 byte |
| TALO comune | 383 byte |
| Mach-O pre-firma | 20.480 byte |
| SHA-256 Mach-O pre-firma | `bcaca719337957466c3fc205e099fae71ef25bf47ef4958b5ef43ab5e84d61c1` |

Interprete e macchina Seed producono byte identici. Tutti i nove negativi
PNT-0330 ricevono la diagnostica dell'unità corretta; ruoli invertiti e tre
ingressi sono rifiutati. Due invocazioni pubbliche producono RIG1 e Mach-O
pre-firma byte-identici, e l'eseguibile firmato ad hoc termina con stato `42`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| La fusione maschera un uso assente | I validatori PNT-0330 precedono sempre la normalizzazione |
| L'ordine dei file diventa euristico | L'API assegna ruoli posizionali e rifiuta l'inversione |
| La RI perde informazione necessaria | Il profilo chiuso ha un solo legame, già risolto e provato dal prodotto separato |
| La candidata viene scambiata per sostituzione del canone | PNT-0330 e i suoi due TALO restano invariati e obbligatori nelle regressioni |

## 9. Evoluzione e compatibilità

PNT-0438 sostituisce nell'invocazione comune l'appiattimento qui descritto con
i due TALO separati PNT-0330 e TALP v2 `N=2`; la presente attuazione resta una
regressione candidata. La proposta non generalizza il sistema dei moduli. Più esportazioni, più unità,
interfacce, dipendenze transitive e compilazione RIG1 separata restano regolate
dalle PNT Accettate successive e richiedono incrementi dedicati per convergere
nella catena comune. Finché la proposta resta Bozza, il nuovo percorso è una
candidata attuativa e non modifica il canone PNT-0330.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0329](PNT-0329-collegamento-due-oggetti-talo.md)
- [PNT-0330](PNT-0330-moduli-sorgente-minimi.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0414](PNT-0414-ingresso-unificato-del-compilatore.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
