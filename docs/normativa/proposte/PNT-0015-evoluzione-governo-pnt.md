---
pnt: 0015
titolo: "Evoluzione incrementale del governo normativo PNT"
stato: Accettata
tipo: Processo
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/36
sostituisce: null
sostituita_da: null
richiede:
  - 0000
  - 0001
---

# PNT-0015 — Evoluzione incrementale del governo normativo PNT

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0015 |
| Titolo | Evoluzione incrementale del governo normativo PNT |
| Stato | Accettata |
| Tipo | Processo |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/36 |
| Sostituisce | — (non sostituisce PNT-0000) |
| Sostituita da | — |
| Richiede | PNT-0000, PNT-0001 |
| Stato attuativo | Attuata in parte — template/playbook; `talenorma` ospite in `docs-check` |

## 2. Abstract

Questa proposta di tipo **Processo**, **Accettata**, adotta un’evoluzione
**incrementale** del governo PNT compatibile con PNT-0000 e PNT-0001: grado
normativo opzionale, distinzione stato normativo vs annotazione attuativa,
tracciabilità leggera PNT↔codice↔prove↔evidenze, perimetro minimo futuro di
`talenorma` (controlli; niente approvazione automatica), regole di
consolidamento senza rinumerare 0000/0001 né alberi per stato. **PNT-0000 resta
il canone di ciclo di vita** (`sostituisce: null`).

## 3. Motivazione

### 3.1 Problema

Il canone vigente (PNT-0000) è sufficiente per scrivere e accettare proposte.
Materiali satelliti esponevano ipotesi (gradi, stati extra, alberi file,
`talenorma`, RQ) che, se usate come regole operative senza PNT, confondevano
ipotesi e canone. Serviva una PNT Processo che selezioni il minimo utile.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Il governo delle PNT appartiene al **processo normativo** (PNT-0000 §3).
`talenorma` futuro rientra negli strumenti ufficiali solo dopo PNT dedicata e,
per PNT-0005, eventuale implementazione in TALE.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Non fare nulla | Ipotesi «fuori canone» senza sede |
| Sostituire subito PNT-0000 | Prematuro; `sostituisce: null` |
| Stati o tipi PNT aggiuntivi | PNT-0000 §4/§6 già adeguati |
| Albero fisico per stato | Duplica `proposte/` + INDICE |
| Sistema RQ completo | Prematuro; solo tracciabilità leggera |
| Gradi come stati vincolanti | Confonde maturità e ciclo di vita |
| `talenorma` obbligatorio ora | Solo perimetro futuro; gate = docs-check |
| Rinumerare 0000/0001 | Vietato da PNT-0000 §5 |

## 5. Specifica / soluzione

### 5.1 Principi

1. **PNT-0000 resta canone** di stati, tipi, numerazione e layout.
2. Questa PNT **non** sostituisce PNT-0000.
3. **Non** si rinumerano 0000/0001; layout `proposte/` + INDICE invariato.
4. **Nessun** nuovo valore di `stato` o `tipo` rispetto a PNT-0000.
5. Annotazioni di grado/attuazione sono **informative**, non stati PNT.

### 5.2 Grado normativo (opzionale)

Campo opzionale di metadati, **non** uno stato PNT:

| Grado | Significato (informativo) |
| --- | --- |
| G0 | Idea / appunti; template incompleto |
| G1 | Bozza completa di sezioni; non ancora In discussione |
| G2 | In discussione o Accettata recente; attuazione assente/parziale |
| G3 | Accettata con attuazione verificabile (codice/prove/evidenze) |
| G4 | Accettata e consolidata (§5.6) |

Regole: il grado non sostituisce `stato` in INDICE; assenza = non dichiarato;
vietato Accettata «solo perché G alto» o G3/G4 senza evidenza §5.4.

**Decisione (§5.10):** `grado` resta **facoltativo** nel template anche dopo
Accettazione (non obbligatorio).

### 5.3 Stato normativo vs annotazione attuativa

| Piano | Cosa | Fonte |
| --- | --- | --- |
| **Normativo** | Ciclo di vita PNT | `stato` + INDICE (PNT-0000) |
| **Attuativo** | Allineamento implementazione/prove | Corpo PNT / playbook — **non** colonna INDICE |

Per PNT **Accettate**, annotazione opzionale nel corpo (riga metadati
«Stato attuativo») o in docs agentic:

- **non attuata** / **attuata in parte** / **attuata** / **divergente**

**Decisione (§5.10):** annotazione attuativa **non** in INDICE.

### 5.4 Tracciabilità leggera

Dove applicabile, sezione Verifica o Riferimenti dichiara:

| Collegamento | Minimo |
| --- | --- |
| PNT ↔ stato | INDICE + frontmatter |
| PNT ↔ codice | Percorsi previsti / toccati |
| PNT ↔ prove | Target `make` / script |
| Affermazione ↔ evidenza | [`policy-evidenze.md`](../../agentic/policy-evidenze.md) |

Vietato: inventare output non eseguiti; Accettata senza INDICE; oracoli ospite
come prodotto (PNT-0005). Catalogo RQ completo: fuori ambito.

### 5.5 Perimetro minimo futuro di `talenorma`

Strumento futuro, **non** gate obbligatorio oggi. Perimetro ammesso:

1. Ingresso: path PNT o INDICE.
2. Controlli meccanici: frontmatter, allineamento INDICE, `richiede`/`sostituisce`,
   stati/tipi ∈ PNT-0000, sezioni template.
3. Uscita: rapporto deterministico; exit ≠ 0 su errore.
4. Non fa: accettare/respingere; modificare INDICE; sostituire governance umana.

**Decisione (§5.10):** prima implementazione = script ospite
[`strumenti/talenorma.py`](../../../strumenti/talenorma.py) invocato da
`valida-docs.sh` / `make docs-check` (e `make talenorma`). Controlla, non
approva. Strumento in TALE solo con PNT dedicata (PNT-0005).

### 5.6 Consolidamento

Informativo (legato a G4): Accettata/Fondativa; riferimenti stabili; niente
divergenze attuative non gestite; emendamenti via nuova PNT, non riscrittura
silenziosa. Non è uno stato PNT.

### 5.7 Estensione del template (adottata)

Campi **opzionali** ammessi nel template (non obbligatori):

- `grado` (YAML + riga metadati; §5.2);
- riga «Stato attuativo» nella tabella metadati (solo informative; §5.3);
- in Verifica: sotto-elenco collegamenti §5.4 se applicabili.

### 5.8 Fuori canone (resta)

Salvo nuova PNT:

- stati/tipi oltre PNT-0000;
- albero fisico per stato;
- sistema RQ completo;
- obbligo di `talenorma` come gate;
- rinumerazione 0000/0001.

### 5.9 Decisione su `sostituisce: 0000`

**Decisione (§5.10):** nessuna PNT `sostituisce: 0000` in questo passo.
Eventuale consolidamento 0000+0015 solo con PNT Processo dedicata futura.

### 5.10 Decisioni chiuse (ex §11)

1. `grado`: **facoltativo** sempre.
2. Annotazione attuativa: corpo/playbook; **non** INDICE.
3. `sostituisce: 0000`: differito; non ora.
4. `talenorma`: prima ospite documentale; TALE solo con PNT dedicata.

## 6. Proprietà

### 6.1 Proprietà garantite

- Separazione ciclo di vita (stati) vs maturità/attuazione (annotazioni).
- Tracciabilità leggera senza RQ.
- Perimetro `talenorma` come controllo, non autorità.
- Invarianti 0000/0001, layout, stati/tipi PNT-0000.

### 6.2 Proprietà non garantite

- `talenorma` in TALE (PNT-0005) o gate distinto da `docs-check`.
- Chiusura §50 PNT-0001.
- Sostituzione di PNT-0000.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5 compiuta; §5.10 chiuso
- [x] `sostituisce: null`; nessun nuovo stato/tipo
- [x] INDICE = Accettata; template/playbook/prompt aggiornati
- [x] `make docs-check` / `agent-check`
- [x] #36 chiudibile

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere grado e stato | §5.2 |
| Scope creep RQ/alberi | §5.8 |
| Sostituire 0000 troppo presto | §5.9 |
| Trattare Bozza come canone | N/A post-Accettazione; resta Bozza≠Accettata per altre PNT |

## 9. Evoluzione e compatibilità

- PNT esistenti senza `grado` restano valide.
- Emendamento obbligatorio di PNT-0000 solo via futura PNT `sostituisce: 0000`.

## 10. Profili

Obbligatoria per autori PNT e maintainer governance. Non impone profili di
linguaggio.

## 11. Domande aperte

Nessuna. Decisioni in §5.10.

## 12. Riferimenti

- [PNT-0000](PNT-0000-processo.md) (Accettata; canone ciclo di vita).
- [PNT-0001](PNT-0001-documento-fondativo.md).
- [INDICE.md](../INDICE.md); [template.md](../template.md).
- [PROMPT-GOVERNO-PNT.md](../../chatgpt/PROMPT-GOVERNO-PNT.md).
- [policy-evidenze.md](../../agentic/policy-evidenze.md).
- [AGENTS.md](../../../AGENTS.md) §19–§21.
- Issue: https://github.com/gpicchiarelli/TALE/issues/36
