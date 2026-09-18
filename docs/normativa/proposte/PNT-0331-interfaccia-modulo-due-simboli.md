---
pnt: 0331
titolo: "Interfaccia di modulo ordinata con due simboli"
stato: Accettata
tipo: Standard
creata: 2026-08-11
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/350"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0003
  - 0004
  - 0005
  - 0013
  - 0318
  - 0329
  - 0330
grado: G2
---

# PNT-0331 — Interfaccia di modulo ordinata con due simboli

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0331 |
| Titolo | Interfaccia di modulo ordinata con due simboli |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#350](https://github.com/gpicchiarelli/TALE/issues/350) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0013, PNT-0318, PNT-0329, PNT-0330 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: due esportazioni/usi, due `CALL26`, Mach-O uscita 42 |

## 2. Abstract

La proposta estende il profilo sorgente PNT-0330 a un'interfaccia ordinata di
due procedure. La libreria esporta `incrementa` e `raddoppia`; il principale
usa entrambe e le compone. Il compilatore conserva ordine e identità in due
simboli esterni e due rilocazioni `AARCH64_CALL26`, risolte verso destinazioni
distinte senza collisioni.

## 3. Motivazione

### 3.1 Problema

Una sola esportazione non esercita ordinamento, indici di simbolo, collisioni
né associazione fra più rilocazioni e più definizioni. Un linker potrebbe
ignorare il nome e collegare ogni chiamata alla prima funzione continuando a
superare PNT-0330.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Ordine dell'interfaccia, identità dei nomi, risoluzione qualificata e mapping
rilocazione-simbolo sono contratti osservabili del compilatore e del linker.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli che pubblicano e compongono più operazioni tipate |
| Nuova proprietà del compilatore | Due riferimenti esterni restano distinti fino al collegamento e raggiungono due offset diversi |
| Avanzamento verso `talec` in TALE | Permette a un modulo del compilatore di dipendere da più servizi della stessa interfaccia |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Duplicare due volte `_incrementa` | Non verifica identità né destinazioni distinte |
| Risolvere per posizione senza nome | Fragile e incompatibile con il modello simbolico TALO |
| Ordinare alfabeticamente implicitamente | Nasconde una trasformazione e diverge dall'ordine sorgente |
| Introdurre subito un formato d'interfaccia autonomo | Prematuro prima di verificare la semantica multi-simbolo |
| Ordine dichiarativo esplicito | Deterministico, semplice e falsificabile |

## 5. Specifica / soluzione

### 5.1 Sintassi candidata

Il profilo conserva token e spaziatura PNT-0330 e aggiunge una seconda
esportazione e un secondo uso, nell'ordine seguente:

```text
modulo matematica.
esporta procedura incrementa(x: Intero) restituisce Intero.
restituisce x più 1.
esporta procedura raddoppia(x: Intero) restituisce Intero.
restituisce x più x.
```

```text
modulo applicazione.
usa matematica.incrementa.
usa matematica.raddoppia.
procedura principale() restituisce Intero.
restituisce raddoppia(incrementa(20)).
```

L'interfaccia è la sequenza dichiarativa
`[incrementa(Intero) → Intero, raddoppia(Intero) → Intero]`. Duplicati,
omissioni, inversioni o firme discordanti sono rifiutati nel profilo.

### 5.2 Semantica e abbassamento

`incrementa(20)` produce `21`; `raddoppia(21)` produce `42`. Le chiamate sono
valutate dall'interno verso l'esterno secondo la normale semantica delle
espressioni, senza fusione o calcolo anticipato.

La libreria TALO contiene codice e simboli, in ordine dichiarativo:

| Simbolo | Offset CODICE | Corpo AArch64 |
| --- | ---: | --- |
| `_incrementa` | 0 | `ADD X0, X0, #1`; `RET` |
| `_raddoppia` | 8 | `ADD X0, X0, X0`; `RET` |

Il principale contiene gli esterni `_incrementa`, `_raddoppia`, quindi
`_inizio`. Le rilocazioni, nello stesso ordine degli usi, sono:

| Offset chiamata | Indice simbolo | Tipo |
| ---: | ---: | --- |
| 4 | 0 | `AARCH64_CALL26` |
| 8 | 1 | `AARCH64_CALL26` |

Il linker colloca prima il codice principale, poi la libreria. Risolve la
prima `BL` dall'offset 4 alla destinazione 20 (`+4` parole) e la seconda
dall'offset 8 alla destinazione 28 (`+5` parole). Non è ammessa risoluzione per
la sola posizione nella tabella senza confronto dell'interfaccia profilata.

### 5.3 Formati osservabili

- TALO libreria: 216 byte, 16 byte codice, 2 simboli.
- TALO principale: 320 byte, 20 byte codice, 3 simboli e 2 rilocazioni.
- TALO collegato: 201 byte, 36 byte codice e `_inizio` a offset zero.
- Mach-O pre-firma: deterministico, 20.480 byte, esito `42` su macOS arm64.

L'ordine sorgente è l'ordine canonico di simboli, usi e rilocazioni. Questa
regola evita dipendenza da hash map o ordinamenti locali.

### 5.4 Rifiuti obbligatori

Devono essere rifiutati prima dell'accesso al codice: esportazione duplicata,
seconda esportazione assente, ordine esportazioni invertito, secondo uso
assente, ordine usi invertito, chiamata associata al simbolo errato, indice di
rilocazione duplicato, definizione mancante e oggetto troncato.

## 6. Proprietà

### 6.1 Proprietà garantite

- Due nomi pubblici distinti e tipati.
- Ordine dichiarativo deterministico attraverso sorgente, simboli e rilocazioni.
- Associazione uno-a-uno fra ogni uso e la relativa definizione.
- Due destinazioni macchina differenti, verificate byte per byte.
- Compilazione separata ed esecuzione a stato `42` sulla Seed VM.

### 6.2 Proprietà non garantite

Non definisce quantità arbitraria di simboli, ordinamento indipendente dalle
dichiarazioni, sovraccarico, alias, più moduli dipendenti, cicli, file di
interfaccia, archivi o codifica generale anti-collisione. PNT-0009 resta
distinta e invariata.

## 7. Verifica

1. I due sorgenti producono oggetti validi da 216 e 320 byte.
2. Simboli, stringhe e rilocazioni coincidono con l'oracolo indipendente.
3. Il corpus di §5.4 è rifiutato dal frontend o dal linker appropriato.
4. Il payload collegato contiene `BL +4` e `BL +5` agli offset prescritti.
5. Gli artefatti seedbc sono riproducibili e sotto `FILE_CAP`.
6. La VM Seed produce i due TALO e un Mach-O che termina con `42`.

Collegamenti: PNT ↔ `src/seed/taleld-moduli-multipli.seed` e
`src/seed/talec-moduli-multipli-sorgente.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/`; oracolo ↔
`strumenti/verifica-moduli-multipli-tale.py`; VM ↔
`strumenti/prova-talec-moduli-multipli-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Due simboli scambiati senza errore | Confronto integrale di nomi, indici, offset e rilocazioni |
| Ordine dipendente dall'implementazione | Ordine dichiarativo normato nel profilo |
| Confondere profilo moduli e canone aritmetico | Target e artefatti dedicati; stato Accettata nell'indice |
| Profilo numerico scambiato per generalità | Limiti espliciti in §6.2 |

## 9. Evoluzione e compatibilità

La generalizzazione successiva deve sostituire le sequenze chiuse con una
tabella d'interfaccia parametrica, mantenendo determinismo, univocità e
associazione per nome. Nessun profilo Accettato viene reinterpretato.

## 10. Profili

Profilo prodotto dell'interfaccia di modulo a due simboli; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti formato serializzato dell'interfaccia, codifica generale dei
nomi e quantità parametrica di simboli.

## 12. Riferimenti

PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0004; PNT-0009; PNT-0013;
PNT-0318; PNT-0329; PNT-0330; `docs/agentic/policy-evidenze.md`.
