---
pnt: 0018
titolo: "Sottoinsieme TALE F3b — due binding sia e restituisce su nome"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/41
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0013
  - 0016
  - 0017
---

# PNT-0018 — Sottoinsieme TALE F3b — due binding `sia` e `restituisce` su nome

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0018 |
| Titolo | Sottoinsieme TALE F3b — due binding sia e restituisce su nome |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/41 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016, PNT-0017 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3b-codice: `talec.seed` analizza due `sia`; oracolo `verifica-f3b-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3a
([PNT-0017](PNT-0017-sottoinsieme-talec-f3-sia.md)): esattamente **due** binding
immutabili `sia nome: Intero = N.` e un `restituisce` su **uno** dei due nomi.
Nessuna espressione, nessuna mutabilità, nessuna RI. F2 e F3a restano ammessi.

## 3. Motivazione

### 3.1 Problema

PNT-0017 §5.10 ammetteva un solo binding; §6.2 rinviava «più binding» a PNT
successive. Serve un passo minimo oltre F3a senza aprire algebre o §50.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

I binding multipli sono norma di linguaggio (PNT-0001 §5, §49) e contratto di
ingresso di `talec` (PNT-0005), non convenzione di una sola prova.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| N binding arbitrari in un colpo | Scope creep; prova e LL(1) più pesanti |
| Espressioni (`più`, `meno`, …) | Oltre F3b minimo; PNT dedicata |
| Mutabilità / `mentre` / procedure | Fase 6+; fuori Onda F corta |
| Solo diagnostiche senza grammatica | Non avanza il sottoinsieme |
| Sinonimi di `sia` / `restituisce` | Vietati da PNT-0001 §5 |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3b)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3b (§5.2–§5.6);
2. `talec` → `taleas`/`taleld` → Mach-O con uscita = valore del binding
   referenziato da `restituisce` (canone di regressione: **42**);
3. F2 e F3a restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3b

Come F3a (PNT-0017 §5.2). Nessun token nuovo.

### 5.3 Grammatica LL(1) F3b

```text
ModuloF3b   ::= { Scarto } Binding { Scarto } Binding { Scarto } PeriodoNome { Scarto }
Binding     ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoNome ::= 'restituisce' Identificatore '.'
Identificatore ::= Lettera { Lettera }
```

Invarianti:

1. Esattamente **due** `Binding` e **un** `PeriodoNome` per modulo F3b.
2. I due identificatori di binding sono **distinti** (confronto letterale ASCII).
3. L’identificatore in `PeriodoNome` coincide con **uno** dei due binding;
   altrimenti `TALE-E-TALEC-SEMANTICA-002`.
4. Due binding con lo stesso nome → `TALE-E-TALEC-SEMANTICA-003`.
5. Moduli F2 e F3a restano ammessi (ingressi ⊆ profilo esteso).

### 5.4 Forma TALE-0 F3b

```text
Modulo
  binding1: BindingIntero
  binding2: BindingIntero   # nome ≠ binding1.nome
  corpo: RestituzioneNome   # nome ∈ {binding1.nome, binding2.nome}
```

Semantica: `RestituzioneProcesso(valore)` con `valore` del binding referenziato.
Nessuna RI; nessun uso del binding non referenziato oltre la presenza obbligatoria.

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 (solo `Intero`; letterale denotato in **0…255**).

### 5.6 Programma canone F3b

File normativo:

[`docs/normativa/vettori/exit42-due-sia.tale.txt`](../vettori/exit42-due-sia.tale.txt)

```text
sia inutilizzato: Intero = 0.
sia uscita: Intero = 42.
restituisce uscita.
```

Abbassamento obbligatorio: funzionale a exit42 (stessi vettori A64/TALO/Mach-O
del canone F2 quando il valore referenziato è 42).

Oracolo host (≠ solo prodotto VM): `make verifica-f3b-tale`.
Attuazione Seed: `AnalizzaTale` / `Talec` su ingresso F3b.

### 5.7 Diagnostiche

Eredita PNT-0016/0017. Aggiunge:

| Codice | Quando |
| --- | --- |
| `TALE-E-TALEC-SEMANTICA-003` | Due binding con lo stesso identificatore (codice Seed **1007**) |
| `TALE-E-TALEC-SINTASSI-002` | Forma F3b malformata (conteggio binding / periodi) |
| `TALE-E-TALEC-SEMANTICA-002` | `restituisce` su nome assente da entrambi i binding |

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3b in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3b-0 | Bozza + [#41](https://github.com/gpicchiarelli/TALE/issues/41) | **Fatto** |
| F3b-1 | Vettori + `verifica-f3b-tale` | **Fatto** |
| F3b-norma | Accettazione PNT-0018 | **Chiuso** — Accettata |
| F3b-codice | `talec` + prove canone F3b | §5.1 |

### 5.10 Decisioni chiuse (ex proposte)

1. Identificatori: come F3a (solo lettere ASCII).
2. Esattamente due binding in F3b; N>2 → PNT successive.
3. Binding non referenziato obbligatorio ma inutilizzato (nessun warning normativo).
4. Path canone: `docs/normativa/vettori/exit42-due-sia.tale.txt`.
5. SEMANTICA-003 → codice numerico Seed **1007**.
6. Ordine canone: inutilizzato **prima**, uscita **dopo** (§5.6).

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima, LL(1), lessico chiuso.
- F2 ⊆ F3a ⊆ F3b per accettazione ingressi.
- Nessuna chiusura §50 non dichiarata.

### 6.2 Proprietà non garantite

- Più di due binding: [PNT-0022](PNT-0022-sottoinsieme-talec-f3f-tre-sia.md) Accettata;
  altri operatori: [PNT-0019](PNT-0019-sottoinsieme-talec-f3c-piu.md)…[PNT-0021](PNT-0021-sottoinsieme-talec-f3e-per.md)
  Accettate; N arbitrario, mutabilità, procedure, tipi non-`Intero`, RI, Fase 7,
  parità byte con golden C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8 compiuti; §5.10 chiuso
- [x] Oracolo `verifica-f3b-tale` + vettori
- [x] Nessuna duplicazione di PNT-0001
- [x] Attuazione `talec.seed` F3b + `prova-talec-exit42`
- [x] Consenso maintainer; chiusura #41

Conformità: INDICE = Accettata; F3b-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3a e F3b in `AnalizzaTale` | Look-ahead secondo `sia` dopo il primo binding |
| Scope creep verso espressioni | §4 / §6.2 |
| Rompere F3a | F3a ⊆ ingressi (§5.3) |

## 9. Evoluzione e compatibilità

- F2 (0016) e F3a (0017) restano ammessi.
- Nessuna deprecazione.
- Accettazione non richiede bump C2.

## 10. Profili

Obbligatoria per il profilo `talec` F3b. Non applicabile a Seed v1 né a
concorrenza (PNT-0011 Bozza).

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0017](PNT-0017-sottoinsieme-talec-f3-sia.md), [PNT-0016](PNT-0016-sottoinsieme-talec-f2.md),
  [PNT-0013](PNT-0013-talec-fase6.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/41
