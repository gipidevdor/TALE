---
pnt: 0428
titolo: "Interfaccia TALI nell'invocazione comune del compilatore"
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
  - 0414
  - 0427
grado: G2
---

# PNT-0428 — Interfaccia TALI nell'invocazione comune del compilatore

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0428 |
| Titolo | Interfaccia TALI nell'invocazione comune del compilatore |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329…0332, PNT-0414, PNT-0427 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta porta il programma sorgente a due simboli PNT-0331 e il confine
binario TALI v1 PNT-0332 nella stessa invocazione pubblica di `talec`. Il
comando riconosce le due unità senza un selettore di profilo, produce la TALI
della libreria, compila libreria e principale in due TALO distinti e li collega
nel Mach-O finale. I tre prodotti intermedi possono essere conservati insieme
per rendere osservabile la compilazione separata.

TALI v1, i due layout TALO, le risoluzioni `CALL26` e il collegatore restano
quelli delle PNT Accettate. Non viene aggiunto alcun profilo, discriminante,
tipo, operatore o formato. La fusione riguarda l'invocazione e non sostituisce
la catena comune RIG1 candidata PNT-0427 né i prodotti separati Accettati.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Il comando pubblico compila due unità che espongono e consumano più simboli qualificati |
| Nuova proprietà del compilatore | Un'unica invocazione conserva un'interfaccia serializzata e due compilazioni oggetto distinte |
| Avvicinamento a `talec` in TALE | I futuri moduli del compilatore possono dipendere da più servizi senza eseguibili di profilo separati |

Le prove PNT-0331/PNT-0332 dimostrano già la semantica e i formati, ma sono
raggiungibili soltanto da prodotti Seed dedicati. Fondere i sorgenti in una
RIG1 monolitica perderebbe proprio il confine TALI che questo incremento deve
rendere concreto.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un'opzione di profilo | Mantiene la frammentazione pubblica; respinta |
| Normalizzare i due moduli in una sola RIG1 | Non conserva TALI né la compilazione separata; respinta |
| Scrivere TALI nello strumento ospitante | Sposta semantica e formato fuori dal prodotto Seed; respinta |
| Orchestrare i prodotti Seed PNT-0331/PNT-0332 invariati | Mantiene i confini binari e li rende raggiungibili; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso e riconoscimento

L'interfaccia resta:

```text
talec libreria.tale principale.tale -o programma
```

L'arità assegna i ruoli ordinati libreria/principale. Dopo il tentativo del
programma minimo PNT-0427, il prodotto Seed riconosce congiuntamente le forme
multi-simbolo PNT-0331. Non sono ammessi contenuti concatenati, euristiche sui
nomi dei file o analisi semantica nello strumento ospitante.

### 5.2 Stadi separati

| Stadio | Ingresso | Uscita canonica |
| --- | --- | --- |
| Produttore interfaccia Seed | sorgente libreria | TALI v1 da 87 byte |
| Compilatore libreria Seed | sorgente libreria | TALO da 216 byte |
| Compilatore principale Seed | sorgente principale + TALI | TALO da 320 byte |
| Collegatore Seed | i due TALO ordinati | Mach-O pre-firma da 20.480 byte |

Il principale deve consumare esattamente la TALI appena prodotta. Il
collegatore riceve gli oggetti appena prodotti; non sono ammesse sostituzioni
incorporate nel coordinatore ospitante.

### 5.3 Conservazione dei prodotti

L'opzione pubblica candidata
`--conserva-prodotti-modulari DIRECTORY` conserva, ciascuno con sostituzione
atomica:

- `matematica.tali`;
- `matematica.talo`;
- `applicazione.talo`.

L'opzione è ammessa soltanto per il percorso TALI multi-simbolo. I tre
percorsi devono essere distinti dagli ingressi e dall'uscita. `--conserva-ri`
non è applicabile: TALI e TALO non vengono reinterpretati come RI.

### 5.4 Diagnostica

I rifiuti sorgente producono TFD1 con codici
`TALE-E-TALEC-INTERFACCIA-LIBRERIA-001` e
`TALE-E-TALEC-INTERFACCIA-PRINCIPALE-001`. Una TALI incoerente produce
`TALE-E-TALEC-INTERFACCIA-TALI-001`; oggetti incoerenti producono
`TALE-E-TALELD-INTERFACCIA-OGGETTI-001`. Posizione, riga e colonna restano
`0`, `1`, `1` per i riconoscitori chiusi PNT-0331.

## 6. Proprietà

- TALI è prodotta dal sorgente libreria e consumata dal compilatore del principale;
- i due TALO sono prodotti e validati separatamente;
- i prodotti Accettati restano byte-identici ai rispettivi oracoli;
- nessun selettore pubblico di profilo o nuovo formato;
- nessuna analisi TALE nello strumento ospitante;
- diagnostica attribuita all'unità corretta;
- Mach-O pre-firma deterministico ed esito nativo `42` su macOS arm64.

## 7. Verifica

Le prove devono confrontare interprete e macchina Seed per ciascuno dei quattro
stadi, confrontare TALI/TALO con gli oracoli Accettati, esercitare tutti i
negativi PNT-0331, corrompere TALI e TALO prima del consumo, verificare la
conservazione atomica, ripetere l'invocazione e confrontare tutti i prodotti
byte per byte. Devono inoltre conservare le regressioni PNT-0427 e dimostrare
l'esecuzione nativa con stato `42`.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore TALI Seed corrente | 10.611 byte |
| Compilatore TALO libreria Seed corrente | 8.691 byte |
| Compilatore TALO principale Seed corrente | 10.088 byte |
| Collegatore Seed corrente | 12.560 byte |
| TALI / TALO libreria / TALO principale | 87 / 216 / 320 byte |
| Mach-O pre-firma | 20.480 byte |
| SHA-256 Mach-O pre-firma | `abdf5b32b49f4ecfc55cb381d9b67fdecd1985190def2a6bfa4ae18af42fd354` |

Gli involucri originali di questo varco misuravano 6.377 e 9.078 byte. Le
dimensioni correnti includono le estensioni PNT-0429…PNT-0433; i prodotti
canonici TALI, TALO e Mach-O restano byte-identici.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il coordinatore ricostruisce TALI o TALO | Confronto byte per byte con le uscite della macchina Seed |
| Un rifiuto multi-simbolo viene attribuito al profilo minimo | Il riconoscimento Seed considera valida l'altra unità per determinare la famiglia candidata |
| I prodotti conservati sovrascrivono ingressi | Verifica preventiva di tutti i percorsi e scrittura atomica |
| La Bozza viene scambiata per nuovo canone | PNT-0331/PNT-0332 restano l'autorità Accettata sui formati e sulla semantica |

## 9. Evoluzione e compatibilità

PNT-0429 porta nello stesso comando l'ordine degli importi indipendente e il
collegamento per nome PNT-0333. Questa proposta resta deliberatamente limitata
al percorso canonico PNT-0331/PNT-0332; PNT-0430 aggiunge il piano a uno o due
importi, PNT-0431/0432 le firme nullarie/binarie e PNT-0433 la seconda
libreria, senza modificarne i prodotti.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0331](PNT-0331-interfaccia-modulo-due-simboli.md)
- [PNT-0332](PNT-0332-interfaccia-binaria-parametrica-moduli.md)
- [PNT-0414](PNT-0414-ingresso-unificato-del-compilatore.md)
- [PNT-0427](PNT-0427-moduli-sorgente-catena-comune-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
