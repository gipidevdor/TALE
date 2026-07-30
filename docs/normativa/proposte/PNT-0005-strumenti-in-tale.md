---
pnt: 0005
titolo: "Strumenti della catena scritti in TALE"
stato: In discussione
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Progetto TALE
discussione: https://github.com/gpicchiarelli/TALE/issues/4
sostituisce: null
sostituita_da: null
richiede:
  - 0001
---

# PNT-0005 — Strumenti della catena scritti in TALE

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0005 |
| Titolo | Strumenti della catena scritti in TALE |
| Stato | In discussione |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/4 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001 |

## 2. Abstract

Questa proposta impone che l’**implementazione ufficiale** di ogni strumento della catena TALE (`talec`, `taleas`, `taleld`, `talear`, `taleobj`, `taledis` e gli altri elencati in PNT-0001 §26) sia scritta in **sorgente TALE**, una volta disponibili TALE-Seed e il compilatore iniziale. Precisa il **bootstrap ammesso** (nucleo in codice macchina → assemblatore minimo → TALE-Seed → strumenti in TALE → autocompilazione), **vieta** LLVM/Clang/GCC come dipendenza di costruzione del prodotto, e **vieta** di reimplementare gli strumenti in linguaggi ospite (C/Zig/Rust/…), anche come «oracolo» o scaffold temporaneo.

## 3. Motivazione

### 3.1 Problema

PNT-0001 §49.28 afferma che «il compilatore deve infine essere scritto in TALE», e i §§26–27, §35–36 delineano strumenti propri e indipendenza dagli host esterni. Manca però un vincolo esplicito che:

1. estenda l’obbligo a **tutti** gli strumenti della catena (non solo `talec`);
2. distingua nettamente **prodotto ufficiale** da **materiale ospite temporaneo**;
3. impedisca che uno scaffold in C/Zig/altro sotto `src/` diventi, di fatto, l’implementazione di rilascio.

Senza questa precisazione, il repository rischia una toolchain ufficiale in linguaggio ospite, in contrasto con autonomia, autocompilazione e tracciabilità (PNT-0001 §3, §35, §40).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

La regola appartiene alla **catena di compilazione** e al processo di costruzione (PNT-0001 §§25–27, §35–36), non a un’applicazione utente. Fissa il linguaggio di implementazione degli strumenti normati in §26 e chiude un’ambiguità di bootstrap lasciata aperta in §50.23 («costruzione iniziale»).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Lascia `src/` libero a C/Zig; viola lo spirito di §49.28 e indebolisce l’autocompilazione. |
| Solo `talec` in TALE; resto in C | Spezza l’omogeneità della catena; `taleas`/`taleld` resterebbero host-permanenti. |
| Bootstrap permanente in C come «prodotto» | Contradice §27 e §36; LLVM/Clang/GCC resterebbero dipendenze di fatto. |
| Vietare qualsiasi codice host nel repository | Troppo ampio: restano ammessi vettori golden e ispezione esterna (§5.5); vietata la **reimplementazione** degli strumenti in ospite. |
| Scaffold C «solo per Fase 1» sotto `src/` o `prove/ospite/` | Diventa di fatto la toolchain; rifiutato dall’orientamento del progetto (strumenti in TALE). |

## 5. Specifica / soluzione

### 5.1 Ambito degli strumenti

Sono soggetti a questa PNT tutti i programmi della famiglia in PNT-0001 §26, inclusi (elenco non esaustivo rispetto a estensioni future nominate con prefisso `tale`):

`talec`, `taleas`, `taleld`, `talear`, `taleobj`, `taledis`, `talecheck`, `talefmt`, `taledoc`, `taletest`, `taleverify`, `talebuild`, `taledbg`, `talerun`.

### 5.2 Regola di implementazione ufficiale

1. L’**implementazione ufficiale** di ciascuno strumento è costituita da **sorgente TALE** (e artefatti derivati dalla catena TALE), dopo che esistono TALE-Seed e un compilatore iniziale sufficienti a compilare tale sorgente.
2. I binari di **rilascio** della catena devono essere prodotti dalla catena TALE (o dal bootstrap documentato al §5.3), **non** da una toolchain ospite C/Zig/Rust o da LLVM/Clang/GCC.
3. Il percorso di prodotto nel repository per tali sorgenti ufficiali è **`src/`** (ed eventuali sottoalberi esplicitamente dedicati al bootstrap macchina documentato). Materiale ospite **non** vive in `src/`.

### 5.3 Bootstrap ammesso

È ammesso e obbligatorio documentare un percorso minimo allineato a PNT-0001 §35:

```text
nucleo iniziale in codice macchina
→ assemblatore minimo
→ TALE-Seed
→ compilatore iniziale
→ strumenti della catena scritti in TALE
→ ricompilazioni successive / autocompilazione
→ confronto riproducibile
```

Vincoli sul bootstrap:

1. Il nucleo iniziale è **minimo**, ispezionabile, riproducibile e documentato.
2. L’assemblatore minimo e TALE-Seed esistono per **sbloccare** la scrittura degli strumenti in TALE; non sono un sostituto permanente degli strumenti ufficiali in linguaggio ospite.
3. Dopo la disponibilità di TALE-Seed + compilatore iniziale, i nuovi sviluppi ufficiali degli strumenti avvengono in TALE.
4. Una strategia contro il compilatore infedele (compilazioni diverse e confronto) resta obiettivo di progetto (PNT-0001 §35).

### 5.4 Divieto di dipendenza di costruzione esterna

In conformità a PNT-0001 §27 e §49.23, la costruzione del **prodotto** (strumenti ufficiali e artefatti di rilascio della catena) **non** deve dipendere da:

- LLVM;
- Clang;
- GCC;
- assemblatori esterni;
- collegatori esterni;
- GNU binutils come passo obbligatorio;
- generatori esterni di oggetti;
- ambienti di esecuzione di altri linguaggi come passo obbligatorio di build del prodotto.

### 5.5 Materiale esterno ammesso (non prodotto)

Sono ammessi **solo**:

- vettori golden documentali (testo, hex, binari di campione sotto `docs/normativa/vettori/`);
- strumenti di **ispezione** del sistema ospite (`otool`, `codesign -d`, ecc.) come oracoli di controllo (PNT-0001 §27);
- script di supporto al repository sotto `strumenti/` che **non** reimplementano `taleas`/`taleld`/… (es. validazione docs).

**Vietato:**

1. reimplementare gli strumenti della catena in C, Zig, Rust, C++ o altri linguaggi ospite, anche come «oracolo», «scaffold Fase 1» o «temporaneo»;
2. collocare tali reimplementazioni sotto `src/` o `prove/`;
3. presentare binari prodotti da host come `taleas` / `taleld` ufficiali.

Il bootstrap ammesso resta **codice macchina / esadecimale documentato** → TALE-Seed → strumenti in TALE (§5.3). Non è un permesso a costruire una seconda toolchain in C.

### 5.6 Primo traguardo e fasi

Il primo traguardo tecnico resta quello di PNT-0001 §36 (Mach-O AArch64 che restituisce 42 senza compilatori/assemblatori/collegatori esterni obbligatori). La presente PNT non lo sostituisce: chiarisce che, una volta oltre il nucleo di bootstrap, **`taleas` e `taleld` ufficiali** sono sorgenti TALE (via TALE-Seed), non programmi C permanenti.

### 5.7 Layout repository (normativo di principio)

| Percorso | Contenuto ammesso |
| --- | --- |
| `src/` | Sorgente ufficiale TALE / bootstrap macchina documentato |
| `docs/normativa/vettori/` | Vettori golden (non codice strumento) |
| `prove/` | Prove future in TALE (nessuna reimplementazione ospite) |
| `strumenti/` | Script di supporto al repository (docs, CI), non sostituti della catena |

## 6. Proprietà

### 6.1 Proprietà garantite

- Ogni strumento ufficiale della catena ha, a regime, sorgente TALE come implementazione di prodotto.
- LLVM/Clang/GCC non sono dipendenze di costruzione del prodotto.
- Il materiale ospite è riconoscibile per percorso e non confondibile con il rilascio.
- Il bootstrap resta tracciabile secondo §35.

### 6.2 Proprietà non garantite

- Non garantisce che TALE-Seed esista già al momento dell’accettazione di questa Bozza.
- Non specifica la sintassi completa di TALE-Seed (resta aperta / altre PNT).
- Non vieta l’uso occasionale di host per oracoli finché la catena completa non è autocontenuta.
- Non impone la rimozione immediata di ogni byte ospite già presente, purché riclassificato fuori da `src/` e non usato come rilascio.

## 7. Verifica

1. **Layout:** assenza sotto `src/` e `prove/` di sorgenti C/Zig/Rust/C++ che reimplementano gli strumenti; presenza eventuale solo di TALE / bootstrap macchina / documentazione.
2. **Rilascio:** checklist che i binari pubblicati come `tale*` derivino dalla catena TALE o dal bootstrap documentato.
3. **Build prodotto:** assenza di passi obbligatori che invocano `clang`/`gcc`/`llc` per produrre gli strumenti ufficiali.
4. **Documentazione:** README di `src/` e `prove/` allineati a questa PNT.
5. **Dopo TALE-Seed:** almeno uno strumento ufficiale (priorità: `taleas`) compilabile da sorgente TALE.
6. **CI:** `make docs-check` fallisce se compaiono `*.c`/`*.h`/… sotto `src/` o `prove/`.

## 8. Rischi e interazioni

| Rischio / interazione | Nota |
| --- | --- |
| Ritardo del traguardo 42 | Mitigato dal bootstrap macchina + assemblatore minimo; non dal prodotto C permanente. |
| Tentazione di «solo un altro file C» | Vietata esplicitamente al §5.5; agent e CONTRIBUTING citano questa PNT. |
| PNT-0002 / 0003 / 0004 | Restano specifiche di formato/ISA/Mach-O; non autorizzano implementazione ufficiale ospite. |
| CI | Nessun job che compila ospite C; `make docs-check` rifiuta `*.c` sotto `src/`/`prove/`; `TOOLCHAIN_READY` solo per prodotto TALE. |
| PNT-0001 §50.23 | Questa PNT chiude in parte «costruzione iniziale»; dettagli di TALE-Seed restano da PNT dedicate. |

## 9. Evoluzione e compatibilità

- **Versionamento:** regola stabile; estensioni future della famiglia `tale*` ereditano il vincolo senza nuova PNT salvo eccezioni motivate.
- **Migrazione:** eventuale codice ospite già presente va **eliminato** o ridotto a vettori golden / script di ispezione che non reimplementano gli strumenti; non si declassa a «oracolo C permanente».
- **Deprecazione:** nessun percorso di deprecazione verso «strumenti ufficiali in C»: non previsto.
- **Compatibilità:** non altera PNT-0002/0003/0004 sul piano del formato; altera solo il linguaggio di implementazione ammissibile per il prodotto.

## 10. Profili

| Profilo (PNT-0001 §24) | Applicabilità |
| --- | --- |
| TALE Generale | Obbligatoria (a regime) |
| TALE Deterministico | Obbligatoria |
| TALE ad Alta Integrità | Obbligatoria (coerente con evidenze e riproducibilità) |
| TALE Safety | Obbligatoria |
| TALE Autonomo | Obbligatoria (rafforza l’autonomia) |
| TALE Analizzabile Temporalmente | Obbligatoria |

Finché i profili non sono operativi nel codice, il vincolo vale per l’intero progetto toolchain.

## 11. Domande aperte

1. Forma esatta e grammatica minima di **TALE-Seed** (interazione con §50 e future PNT).
2. Quanta superficie dell’assemblatore minimo resta in codice macchina puro prima della prima riga TALE-Seed.
3. Quanto del bootstrap resta in esadecimale puro prima della prima riga TALE-Seed.

## 12. Riferimenti

- [PNT-0001](PNT-0001-documento-fondativo.md) §§26–27 (strumenti; indipendenza), §35–36 (bootstrap; traguardo 42), §49.28 (compilatore in TALE), §51 (metodo).
- [PNT-0000](PNT-0000-processo.md) — processo normativo.
- [PNT-0002](PNT-0002-talo-minimo.md), [PNT-0003](PNT-0003-aarch64-minimo.md), [PNT-0004](PNT-0004-mach-o-minimo.md) — specifiche minime di formato/ISA/Mach-O (già Accettate; non autorizzano prodotto ospite).
- Layout operativo: `src/README.md`, `prove/README.md`.
