---
pnt: 0332
titolo: "Interfaccia binaria parametrica dei moduli"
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
  - 0005
  - 0013
  - 0318
  - 0329
  - 0330
  - 0331
grado: G2
---

# PNT-0332 — Interfaccia binaria parametrica dei moduli

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0332 |
| Titolo | Interfaccia binaria parametrica dei moduli |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#350](https://github.com/gpicchiarelli/TALE/issues/350) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0318, PNT-0329, PNT-0330, PNT-0331 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: TALI v1 parametrica prodotta e consumata sulla VM → uscita 42 |

## 2. Abstract

La proposta introduce TALI v1, un artefatto binario autonomo che descrive il
nome di un modulo e una quantità parametrica di procedure esportate. La
libreria `matematica` produce TALI; la compilazione separata del principale la
valida e risolve per nome `incrementa` e `raddoppia` prima di emettere TALO.
L'interfaccia non è più solo conoscenza incorporata nel frontend.

## 3. Motivazione

### 3.1 Problema

PNT-0331 dimostra due simboli distinti, ma il compilatore del principale ne
conosce ancora l'interfaccia senza ricevere un prodotto della compilazione
della libreria. Non esiste quindi un confine serializzato da riprodurre,
archiviare, validare contro ingressi ostili o estendere oltre due record.

### 3.2 Perché nella catena degli strumenti

Il formato dell'interfaccia, la sua impronta, le firme pubbliche e le regole di
rifiuto sono comportamento osservabile fra compilazioni separate.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli compilati contro un'interfaccia prodotta separatamente dalla libreria |
| Nuova proprietà del compilatore | Produzione e consumo deterministici di una tabella serializzata con conteggio parametrico |
| Avanzamento verso `talec` in TALE | Rende esplicito il contratto fra unità del futuro compilatore invece di incorporarlo in ogni frontend |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare due nomi cablati nel frontend | Non realizza compilazione contro un contratto esterno |
| Riutilizzare direttamente la tabella simboli TALO | Mescola interfaccia tipata e dettagli dell'oggetto macchina |
| Formato testuale | Più semplice da ispezionare, ma meno adatto a limiti, offset e riproducibilità byte per byte |
| TALI con record fissi e tabella stringhe | Confine piccolo, deterministico, estensibile per versione e validabile prima dell'uso |

## 5. Specifica / soluzione

### 5.1 TALI v1

TALI usa little-endian. La testata occupa 32 byte:

| Offset | Tipo | Significato |
| ---: | --- | --- |
| 0 | 4 byte | magia ASCII `TALI` |
| 4 | `u16` | versione `1` |
| 6 | `u16` | flag, zero |
| 8 | `u16` | numero di record, `1…16` |
| 10 | `u16` | lunghezza nome modulo, `1…63` |
| 12 | `u16` | dimensione record, `12` |
| 14 | `u16` | riservato, zero |
| 16 | `u32` | dimensione tabella stringhe, massimo 1024 |
| 20 | `u32` | dimensione totale |
| 24 | `u32` | CRC-32 ISO-HDLC con questo campo azzerato |
| 28 | `u32` | riservato, zero |

Seguono il nome modulo senza terminatore, i record e la tabella stringhe. I
nomi del profilo sono ASCII minuscoli `a…z`, non vuoti. Ogni record occupa 12
byte:

| Offset nel record | Tipo | Significato |
| ---: | --- | --- |
| 0 | `u32` | offset del nome nella tabella stringhe |
| 4 | `u16` | lunghezza nome, `1…63` |
| 6 | `u8` | arità, `1` |
| 7 | `u8` | tipo risultato, `1` = `Intero` |
| 8 | `u8` | tipo primo parametro, `1` = `Intero` |
| 9 | `u8` | flag, zero |
| 10 | `u16` | riservato, zero |

I nomi sono NUL-terminati, contigui e nell'ordine dichiarativo: il primo offset
è zero e ogni offset successivo segue immediatamente il terminatore precedente.
Non sono ammessi duplicati. La dimensione totale deve essere esattamente
`32 + lunghezza_modulo + 12 × record + dimensione_stringhe`.

### 5.2 Interfaccia candidata `matematica`

La libreria PNT-0331 produce due record, `incrementa` e `raddoppia`, entrambi
`(Intero) → Intero`. Il TALI canonico misura 87 byte: 32 di testata, 10 di nome
modulo, 24 di record e 21 di stringhe.

Il compilatore del principale riceve esplicitamente TALI, ne verifica struttura
e CRC, controlla il modulo `matematica` e cerca per nome entrambe le procedure.
Può accettare record pubblici ulteriori: una TALI valida con un terzo simbolo
`identita` conserva lo stesso risultato per il principale corrente. Se una
procedura richiesta manca, la compilazione fallisce senza produrre TALO.

### 5.3 Catena osservabile

1. sorgente libreria → TALI v1 da 87 byte;
2. sorgente principale + TALI → TALO principale da 320 byte;
3. sorgente libreria → TALO libreria da 216 byte;
4. i due TALO → TALO collegato da 201 byte → Mach-O pre-firma da 20.480 byte;
5. l'eseguibile termina con stato `42` su macOS arm64.

TALI è distinta da TALO e non modifica i moduli sorgente Seed di PNT-0009.

### 5.4 Rifiuti obbligatori

Il consumatore deve rifiutare prima di interpretare record variabili: testata
troncata, magia o versione ignota, conteggio fuori limite, dimensione record
errata, totale incoerente, campi riservati non nulli e CRC errato. Dopo i
controlli di estensione deve rifiutare offset non contigui o fuori intervallo,
NUL assente, nomi invalidi o duplicati, firme non supportate e simboli richiesti
assenti.

## 6. Proprietà

### 6.1 Proprietà garantite

- Confine binario autonomo fra produttore e consumatore.
- Conteggio parametrico da uno a sedici record senza dipendenza da hash map.
- Identità per nome e firme minime esplicite.
- Validazione dimensionale e CRC prima del consumo semantico.
- Uscita riproducibile byte per byte e catena eseguita sulla Seed VM.

### 6.2 Proprietà non garantite

Non definisce più parametri, altri tipi, alias, sovraccarico, visibilità,
versioni semantiche, dipendenze transitive, più moduli importati, cicli,
archivi, caricamento dinamico o codegen sorgente arbitrario. Il produttore
candidato emette ancora il profilo sorgente chiuso di PNT-0331.

## 7. Verifica

1. Il prodotto Seed genera TALI identica a un oracolo indipendente.
2. Un'interfaccia valida con tre record è accettata dal compilatore corrente.
3. Almeno i rifiuti di §5.4 sono esercitati con CRC ricalcolato quando serve.
4. L'assenza di `raddoppia` impedisce la produzione dell'oggetto principale.
5. I tre artefatti seedbc sono riproducibili e sotto `FILE_CAP`.
6. La VM Seed produce TALI, TALO e Mach-O; quest'ultimo termina con `42`.

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-moduli.seed`; sorgenti ↔
`docs/normativa/vettori/moduli-multipli/`; oracolo ↔
`strumenti/verifica-interfaccia-moduli-tale.py`; VM ↔
`strumenti/prova-talec-interfaccia-moduli-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Accesso fuori intervallo da TALI ostile | Limiti e totale verificati prima di record e stringhe |
| Due nomi collidono o sono duplicati | Confronto byte per byte e rifiuto quadratico entro 16 record |
| TALI confusa con un oggetto collegabile | Magia e responsabilità distinte da TALO |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

Il passo successivo può rendere parametrici parsing, codegen e linker rispetto
ai record TALI, senza cambiare la versione finché i campi v1 bastano. Nuove
firme o regole osservabili richiedono una proposta e, se incompatibili, una
nuova versione. Nessun profilo Accettato viene reinterpretato.

## 10. Profili

Profilo prodotto dell'interfaccia binaria parametrica TALI v1; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperte la codifica di firme generali, l'identità di modulo fra pacchetti,
le dipendenze transitive e il formato di eventuali archivi di interfacce.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0009;
PNT-0013; PNT-0318; PNT-0329; PNT-0330; PNT-0331;
`docs/agentic/policy-evidenze.md`.
