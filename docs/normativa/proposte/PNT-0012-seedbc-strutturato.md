---
pnt: 0012
titolo: "Emissione seedbc strutturata per strumenti Seed"
stato: Bozza
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/24
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0006
  - 0007
  - 0008
  - 0009
---

# PNT-0012 — Emissione seedbc strutturata per strumenti Seed

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0012 |
| Titolo | Emissione seedbc strutturata per strumenti Seed |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/24 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0006, PNT-0007, PNT-0008, PNT-0009 |

## 2. Abstract

Questa proposta, in stato **Bozza**, apre il cammino normativo per l’emissione
**seedbc strutturata** (entry dedicate per procedura, opcode `call`/`ret`)
destinata agli strumenti Seed del lower prodotto (Onda E e successive). Non
sostituisce il layout **flattened** dei golden C2 né autorizza un bump
byte-identico silenzioso: fissa la relazione flattened↔strutturato già
documentata in [`SPEC-seed-lower.md`](../../../src/bootstrap/SPEC-seed-lower.md)
§5.3, l’equivalenza osservabile sulla VM (stesso `uscita` a `halt`) e i
**criteri** per un futuro bump golden, da applicare solo dopo Accettazione
esplicita di questa PNT (o di emendamento successivo).

## 3. Motivazione

### 3.1 Problema

Il profilo exit42 accettato (Onda C2 / D) collassa le `procedura` in un unico
stream da `_ingresso` a `halt`, senza `call`/`ret` verso etichette nominate
(`SPEC-seed-lower` §5). Quella forma è vincolante per la byte-identità con
`taleas.seedbc.bin` / `taleld.seedbc.bin`.

Il lower prodotto che **parsifica** `.seed` e gli strumenti Seed oltre il
profilo unico 42 richiedono layout con procedure disgiunte e ABI di chiamata
già descritta in `SPEC-seed-lower` §4.4. Senza PNT, un’emissione strutturata
potrebbe essere scambiata per regressione rispetto ai golden C2, oppure
introdurre un bump golden senza criteri verificabili.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

L’abbassamento `.seed` → seedbc appartiene alla **catena di bootstrap**
(PNT-0001 §35, PNT-0005, PNT-0007): non è una convenzione di un singolo
progetto applicativo. La scelta del layout di emissione condiziona MAPPA,
prove di riproducibilità, esecuzione su seed-vm e il lower scritto in Seed
(PNT-0005: niente C/Zig/Rust sotto `src/`).

Questa PNT **non** duplica né chiude voci del §50 di PNT-0001: non tratta
concorrenza, lessico TALE completo né `talec`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Blocca lower Seed strutturato su VM; forza forever flattened o bump improvvisato. |
| Bump immediato dei golden C2 a strutturato | Viola la preferenza normativa di `SPEC-seed-lower` §0; rompe oracolo D e CI senza criteri. |
| Solo flattened forever (anche per `abbassa.seed`) | Impedisce call/ret reali; non scala a moduli multi-procedura sul prodotto. |
| Nuovi opcode / header seedbc | Fuori ambito: §5.3 richiede seedbc v1 invariato finché non serve pool/sezioni. |
| Trattare questa Bozza come Accettata | Violerebbe PNT-0000; Bozza ≠ canone. |

## 5. Specifica / soluzione

### 5.1 Ambito e stato

1. Stato **Bozza**: non è canone; non autorizza da sola il cambio dei file
   `*.seedbc.bin` / `*.seedbc.hex` C2 in `src/seed/`.
2. Non introduce opcode, campi header o versioni seedbc nuove: resta seedbc v1
   (`seedbc-v1.md`, `seedbc-opcode.yml`, PNT-0007).
3. Non eleva oracoli host (`strumenti/seed-lower.py`, `seed-interprete.py`) a
   prodotto (PNT-0005).
4. Correlata a Onda E ([issue #21](https://github.com/gpicchiarelli/TALE/issues/21));
   non chiude da sola l’onda.

### 5.2 Definizione — layout strutturato

Un programma seedbc è in layout **strutturato** quando:

1. ogni `procedura` del modulo (visibilità PNT-0009) ha un **offset di entry**
   dedicato nella SezioneCodice (documentato in MAPPA);
2. le chiamate tra procedure usano `call` (`0x20`) con `rel32` conforme a
   `SPEC-seed-lower` §4.3 e ABI §4.4;
3. ogni procedura non-radice del profilo termina con percorso che esegue `ret`
   (`0x21`) secondo §4.4;
4. il frame radice del profilo termina con `halt` (`0xFE`), non con `ret` sul
   radice senza halt (`SPEC-seed-vm` / `TALE-E-SEEDVM-0005`).

Il layout **flattened** resta quello di `SPEC-seed-lower` §5.1–§5.2: stream
unico, procedure con offset `n/d` in MAPPA, nessun `call`/`ret` nominato.

### 5.3 Relazione flattened ↔ strutturato

Si adotta come riferimento normativo la tabella di
[`SPEC-seed-lower.md`](../../../src/bootstrap/SPEC-seed-lower.md) **§5.3**:

| Aspetto | Flattened (C2 / accettazione D) | Strutturato (questa PNT, futuro canone post-Accettazione) |
| --- | --- | --- |
| Entry procedure | `n/d` (solo `_ingresso`) | offset dedicati + `call`/`ret` |
| Byte vs golden C2 | **identici** obbligatori | solo dopo PNT Accettata e bump esplicito (§5.5) |
| Equivalenza VM | stesso `uscita` a `halt` | stesso `uscita` a `halt` |
| Opcode/header | seedbc v1 invariato | seedbc v1 invariato (finché non serve pool/sezioni) |

**Equivalenza osservabile (obbligatoria in Bozza e oltre):** dati stesso modulo
Seed di ingresso e stesso profilo, l’esecuzione sulla VM seedbc del binario
strutturato e del binario flattened di riferimento devono produrre lo stesso
buffer `uscita` al `halt`. La byte-identità tra strutturato e flattened **non**
è richiesta.

### 5.4 Uso ammissibile in Bozza (prima dell’Accettazione)

Finché questa PNT non è **Accettata**:

1. i golden `taleas.seedbc.bin` / `taleld.seedbc.bin` (e hex) **restano**
   flattened; nessun bump C2;
2. è ammesso produrre artefatti seedbc strutturati di **prova** (moduli piccoli,
   `abbassa` su host, vettori sotto path di sviluppo documentati) purché:
   - non sostituiscano i path di `verifica` che esigono byte-identità C2;
   - l’equivalenza `uscita` a `halt` sia dimostrabile dove dichiarato;
3. l’oracolo D continua a verificare flattened ≡ golden (§0 della SPEC lower).

### 5.5 Criteri di bump golden (post-Accettazione)

Un bump dei golden flattened → strutturato (o l’aggiunta di golden strutturati
ufficiali che sostituiscono il criterio byte-identico C2) è ammesso **solo** se
tutti i punti seguenti sono soddisfatti:

1. **Stato normativo:** questa PNT (o successore che la sostituisce) è
   **Accettata** secondo PNT-0000.
2. **Equivalenza VM:** per ogni modulo ufficialmente bumpato, `uscita` a `halt`
   del nuovo golden ≡ `uscita` del golden precedente (o vettore di riferimento
   documentato).
3. **Documentazione:** aggiornamento sincronizzato di
   `MAPPA-seedbc.md`, `SPEC-seed-lower.md` (§0 / §5 se il criterio di
   accettazione cambia), e nota in INDICE / onda pertinente.
4. **Prove:** CI / `make` di verifica lower e smoke VM aggiornati nello stesso
   cambiamento; nessun percorso che presenti oracolo host come prodotto.
5. **Determinismo:** a parità di UTF-8 in ingresso e di SPEC, l’emissione
   strutturata ufficiale resta unica (nessun timestamp/path nel seedbc).
6. **Formato:** seedbc v1 invariato salvo PNT distinta su opcode/header.

Fino a quel momento, la preferenza di `SPEC-seed-lower` §0 («byte-identico ai
golden C2») resta vigente per l’accettazione D / regressione flattened.

## 6. Proprietà

### 6.1 Proprietà garantite

- Distinzione normativa chiara flattened vs strutturato.
- Equivalenza osservabile (`uscita` a `halt`) come ponte tra i due layout.
- Criteri espliciti e verificabili per il bump golden.
- Nessuna modifica silenziosa a opcode/header seedbc v1 in questa PNT.
- Stato Bozza esplicito: non eleva canone.

### 6.2 Proprietà non garantite

- Accettazione o chiusura di Onda E.
- Implementazione di `abbassa.seed` o emissione strutturata nel tree (altre
  tracce / slice).
- Byte-identità strutturato ≡ flattened.
- Estensione oltre seedbc v1 (pool costanti, sezioni nuove).
- Grammatica TALE completa / `talec` / Onda F.
- Chiusura di PNT-0011 o di altre bozze.

## 7. Verifica

In stato Bozza:

1. `make docs-check` sulla PNT e sull’INDICE.
2. Revisione rispetto a `SPEC-seed-lower` §4.4 e §5.3 (nessuna contraddizione
   introdotta).
3. Checklist di discussione ([issue #24](https://github.com/gpicchiarelli/TALE/issues/24)):
   criteri di bump chiari; Bozza ≠ Accettata.

Post-Accettazione (fuori DoD di questa slice): prove VM di equivalenza
`uscita`; aggiornamento golden e MAPPA secondo §5.5; CI allineata.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Confondere Bozza con canone e bumpare C2 | §5.1, §5.4; SPEC §0 resta vigente |
| Divergenza oracolo D vs lower prodotto | flattened resta regressione D; strutturato su path distinti finché Accettata |
| Drift ABI call/ret | Ancoraggio a SPEC §4.4 e PNT-0007 |
| Interazione con PNT-0011 (concorrenza) | Nessuna: Seed v1 senza concorrenza (PNT-0006) |
| Violazione PNT-0005 (C sotto `src/`) | Fuori ambito; vietato indipendentemente |

## 9. Evoluzione e compatibilità

- **Versionamento:** bozza → discussione → eventuale Accettazione; bump golden
  solo con §5.5.
- **Compatibilità:** i binari flattened C2 restano validi seedbc v1; lo
  strutturato è lo stesso formato con layout diverso.
- **Deprecazione flattened:** non proposta qui; eventuale deprecazione richiede
  PNT/Accettazione e piano prove.

## 10. Profili

| Profilo | Applicabilità |
| --- | --- |
| exit42 flattened (C2 / D) | Obbligatorio invariato finché §5.5 non è soddisfatto |
| exit42 / Seed strumenti — emissione strutturata | Opzionale in Bozza (prove); obbligatorio per lower prodotto multi-procedura solo dopo Accettazione e criteri bump |
| TALE completo / talec | Non applicabile |

I profili TALE generali oltre Seed non sono ancora stabilizzati in PNT-0001 per
questa materia; l’ipotesi minima è limitata a seedbc v1 e strumenti Seed.

## 11. Domande aperte

1. Nome e path definitivi dei golden strutturati ufficiali (sostituzione vs
   affiancamento ai flattened) al momento del bump.
2. Se `taleas.seed` / `taleld.seed` resteranno forever flattened di regressione
   anche dopo Accettazione, con strutturato solo per moduli nuovi (`abbassa`, …).
3. Soglia minima di corpus negativo strutturato prima dell’Accettazione.

## 12. Riferimenti

- [`SPEC-seed-lower.md`](../../../src/bootstrap/SPEC-seed-lower.md) §4.4, §5, **§5.3**
- [`SPEC-seed-vm.md`](../../../src/bootstrap/SPEC-seed-vm.md)
- [PNT-0005](PNT-0005-strumenti-in-tale.md), [PNT-0006](PNT-0006-tale-seed.md),
  [PNT-0007](PNT-0007-seed-vm.md), [PNT-0008](PNT-0008-grammatica-ll1-seed.md),
  [PNT-0009](PNT-0009-forma-moduli-seed.md)
- [PNT-0000](PNT-0000-processo.md) (stati)
- Discussione: https://github.com/gpicchiarelli/TALE/issues/24
- Onda E: https://github.com/gpicchiarelli/TALE/issues/21
