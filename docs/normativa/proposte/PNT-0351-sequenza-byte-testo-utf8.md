---
pnt: 0351
titolo: "Sequenza immutabile di byte incorporata e testo UTF-8"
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
  - 0001
  - 0005
  - 0013
  - 0318
  - 0322
  - 0323
  - 0350
grado: G2
---

# PNT-0351 — Sequenza immutabile di byte incorporata e testo UTF-8

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0351 |
| Titolo | Sequenza immutabile di byte incorporata e testo UTF-8 |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0013, PNT-0318, PNT-0322, PNT-0323, PNT-0350 |
| Grado | G2 |
| Stato attuativo | Accettata; `T0Q1` e RIM1 profilo 6; UTF-8 canonico; VM → uscita 42 |

## 2. Abstract

La proposta introduce una sequenza immutabile incorporata di uno…tre byte e
un costruttore di testo che accetta soltanto una codifica UTF-8 canonica. Il
valore è compatto, passato per valore, privo di allocazione e interrogabile con
lunghezza e accesso totalizzato. È il primo passo qualitativo verso le tabelle
lessicali del compilatore; non costituisce ancora una sequenza di ingresso di
lunghezza arbitraria.

## 3. Motivazione

La coppia intera di PNT-0323 dimostra l'indicizzazione, ma non distingue byte e
testo né convalida UTF-8. Un compilatore deve rappresentare parole chiave e
classificare unità lessicali senza affidare la validità della codifica
all'ambiente ospitante. Il limite compatto rende osservabile il contratto senza
anticipare allocazione dinamica, durata o mutazione.

### 3.1 Avanzamento verso l'autocompilazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Programmi che incorporano brevi sequenze di byte e testo UTF-8 validato e vi accedono in modo totale |
| Nuova proprietà del compilatore | La parte anteriore distingue valori byte, convalida UTF-8 e serializza la capacità in TALE-0 e RIM1 |
| Avvicinamento a `talec` in TALE | Parole chiave e frammenti testuali brevi diventano dati tipizzati invece di eccezioni dell'ambiente ospitante |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Riutilizzare la coppia intera | Non definisce il dominio byte né la validità UTF-8 |
| Introdurre subito sequenze dinamiche | Richiede allocazione, proprietà, durata e gestione dell'esaurimento non ancora generali |
| Memorizzare puntatore e lunghezza impliciti | Introduce alias e provenienza della memoria non dichiarati |
| Descrittore compatto per valore | Deterministico, senza alias e sufficiente a provare tipi, testo e accesso sicuro |

## 5. Specifica / soluzione

### 5.1 Sintassi candidata

```text
SequenzaByte ::= 'sequenza' '(' Byte (',' Byte){0,2} ')'
Testo        ::= 'testo' '(' Byte (',' Byte){0,2} ')'
Lunghezza    ::= 'lunghezza' '(' (SequenzaByte | Testo) ')'
Elemento     ::= 'elemento' '(' (SequenzaByte | Testo) ',' Espressione ',' Espressione ')'
Byte         ::= Letterale nell'intervallo 0…255
```

I costruttori compaiono in questo profilo soltanto come operandi di
`lunghezza` ed `elemento`; non sono ancora dichiarazioni locali autonome.

### 5.2 Semantica

1. `sequenza` conserva esattamente da uno a tre byte.
2. `testo` conserva gli stessi byte e li accetta soltanto se costituiscono una
   sequenza UTF-8 canonica completa.
3. `lunghezza` restituisce il numero di byte, non il numero di punti di codice.
4. `elemento` restituisce il byte all'indice indicato oppure il ripiego quando
   l'indice è fuori intervallo.
5. Costruzione, lunghezza e accesso sono puri e deterministici.

La validazione UTF-8 rifiuta continuazioni isolate, sequenze troncate, forme
sovralunghe e codifiche di surrogati. Nel limite corrente sono rappresentabili
ASCII, un punto di codice a due o tre byte e combinazioni che occupano al
massimo tre byte.

### 5.3 Rappresentazione e memoria

Il valore usa un descrittore `u64`: tre corsie `u16` contengono byte
normalizzati e la corsia alta contiene la lunghezza. I bit non usati sono zero.
Il descrittore è passato e copiato per valore; non possiede indirizzo
osservabile, non alloca memoria, non crea alias e non richiede rilascio.

Questo contratto è deliberatamente distinto dalla futura sequenza variabile,
che dovrà definire proprietà, capacità, durata, errori di allocazione e accesso
a ingressi non incorporati.

### 5.4 TALE-0 e RIM1

La firma `T0Q1` conserva i record delle capacità precedenti e usa le operazioni
compatte già codificate come `22` costruzione, `23` lunghezza e `24` accesso
totalizzato. La firma rende tipizzato il significato byte/testo e impedisce di
interpretare altre forme come questo profilo. RIM1 usa il profilo `6` e
conserva direttamente le stesse operazioni validate.

### 5.5 Diagnostica

- un membro fuori `0…255` produce la diagnostica semantica numerica esistente;
- UTF-8 malformato produce `TALE-E-TALEC-TESTO-UTF8-001`;
- arità, punteggiatura o costruttori incompleti producono la diagnostica
  sintattica del profilo;
- forme TALE-0 o RIM1 corrotte sono rifiutate prima della generazione.

## 6. Proprietà

Sono garantiti immutabilità, accesso totale, validazione UTF-8 indipendente
dall'ambiente ospitante, assenza di allocazione e alias, serializzazione
deterministica e attraversamento diretto di RIM1.

Non sono garantiti sequenze vuote, più di tre byte, concatenazione, slicing,
mutazione, ingresso/uscita, normalizzazione Unicode, conteggio dei punti di
codice, allocazione o proprietà di memoria dinamica.

## 7. Verifica

Le prove coprono sequenza e testo validi, ASCII e UTF-8 multibyte, accesso
entro e fuori limite, byte fuori dominio, continuazione isolata, forma
sovralunga, sequenza troncata, TALE-0/RIM1 corrotte, confronto byte per byte e
catena `sorgente → T0Q1 → RIM1 → TALO → Mach-O → uscita 42`.

Tracciabilità: proposta ↔ `src/seed/talec-funzioni-frontend.seed` ↔
`src/seed/talec-funzioni.seed` ↔ `strumenti/verifica-ri-minima-tale.py` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il limite compatto viene presentato come testo generale | Limiti e capacità escluse sono espliciti |
| Byte e punti di codice vengono confusi | Lunghezza e accesso sono definiti in byte |
| UTF-8 illecito raggiunge la RI | La parte anteriore convalida prima della serializzazione; i vettori negativi fissano la diagnostica |
| Il descrittore introduce alias nascosti | Valore `u64` senza indirizzo osservabile o allocazione |
| La Bozza viene trattata come canone | Firma distinta e stato ripetuto nell'indice e nella documentazione |

## 9. Evoluzione e compatibilità

Le firme e i profili precedenti restano invariati. Una sequenza variabile o
indirizzabile richiederà una nuova proposta e una rappresentazione distinta;
non potrà reinterpretare il descrittore compatto come puntatore.

## 10. Profili

Profilo candidato del compilatore TALE per Apple Silicon/AArch64/Mach-O;
escluso dai profili Accettati finché questa proposta resta Bozza.

## 11. Domande aperte

1. Contratto di proprietà e capacità per sequenze di ingresso variabili.
2. Rappresentazione di viste e intervalli senza alias impliciti.
3. Distinzione futura fra testo validato, byte arbitrari e unità Unicode.

## 12. Riferimenti

PNT-0000; PNT-0001 §§19, 24, 40–42, 50.5; PNT-0005; PNT-0013;
PNT-0318, PNT-0322, PNT-0323 e PNT-0350 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/progetto/PIANO-DELLE-CAPACITA.md`.
