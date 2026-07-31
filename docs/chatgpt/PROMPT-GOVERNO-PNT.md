# Prompt — Governo normativo PNT

Prompt di governo normativo per Codex / ChatGPT / agenti che aprono, discutono o applicano Proposte Normative TALE (PNT).

**Canone di processo:** [PNT-0000](../normativa/proposte/PNT-0000-processo.md) (Accettata).  
**Fondativo:** [PNT-0001](../normativa/proposte/PNT-0001-documento-fondativo.md) (Accettata / Fondativa).  
**Stati ufficiali:** [INDICE.md](../normativa/INDICE.md).  
**Template:** [template.md](../normativa/template.md).

Questo file **non** sostituisce PNT-0000. In caso di conflitto, prevalgono PNT-0000 e INDICE.

---

## Canone vigente (sintesi PNT-0000)

### Tipi

| Tipo | Effetto |
| --- | --- |
| **Standard** | Vincola implementazioni e documenti correlati nell’ambito dichiarato |
| **Informativa** | Non vincola da sola; orienta e documenta |
| **Processo** | Vincola il ciclo di vita e la forma delle PNT |

### Stati ammessi

Bozza · In discussione · Accettata · Respinta · Sostituita · Ritirata

Transizioni e significato: PNT-0000 §6. Non inventare stati.

### Numerazione e file

- Numeri a quattro cifre, monotoni; **non** si riutilizzano.
- **PNT-0000** riservata al processo; **PNT-0001** riservata al documento fondativo.
- Percorso: `docs/normativa/proposte/PNT-NNNN-titolo-breve-kebab-case.md`.
- Elenco ufficiale: `docs/normativa/INDICE.md`.
- Modello obbligatorio: `docs/normativa/template.md` (frontmatter YAML allineato ai metadati nel corpo).

### Scrivere / discutere / approvare

Seguire PNT-0000 §7–§9: bozza completa → discussione → accettazione solo con obiezioni bloccanti risolte, verifica/profili adeguati, INDICE aggiornato, accettazione secondo governance del repository.

Skill operativa (Cursor): `.cursor/skills/pnt/SKILL.md` · playbook: [`playbook-pnt.md`](../agentic/playbook-pnt.md).

---

## Autorità

| Regola | Implicazione |
| --- | --- |
| Codice ≠ norma | L’implementazione si verifica rispetto alle PNT Accettate; il codice non crea norma da solo |
| Bozza ≠ Accettata | Una Bozza (o In discussione) **non** vincola; non trattarla come canone |
| PNT-0001 Fondativa | Prevale sul resto del canone di prodotto; non duplicarne il corpo fuori da quel file |
| Specifica consolidata / PNT Accettata | Prevale sul codice in caso di divergenza: correggere il codice o aprire una PNT |
| §50 di PNT-0001 | Resta aperto finché non esiste PNT dedicata Accettata |

Prima di elevare una proposta ad Accettata o di chiudere una questione del §50, verificare INDICE e processo.

---

## Tracciabilità operativa

Collegare, senza inventare ID formali non esistenti nel progetto:

| Collegamento | Evidenza tipica |
| --- | --- |
| PNT ↔ stato | Riga in `INDICE.md` + frontmatter del file |
| PNT ↔ codice | Percorsi e componenti citati nella PNT / playbook |
| PNT ↔ prove | Target `make` / prove documentati nella PNT o in policy |
| Affermazione ↔ evidenza | [`policy-evidenze.md`](../agentic/policy-evidenze.md) |

Vietato: dichiarare «Accettata» senza INDICE; inventare output di comandi non eseguiti; trattare oracoli ospite come prodotto (PNT-0005).

---

## Fuori canone (resto non adottato)

Le voci seguenti restano **non adottate** salvo nuova PNT (PNT-0015 §5.8):

- stati PNT aggiuntivi rispetto a Bozza / In discussione / Accettata / Respinta /
  Sostituita / Ritirata;
- classi PNT estese oltre Standard / Informativa / Processo;
- albero fisico `normativa/accettate/…`, `respinte/…` (canone: `proposte/` + INDICE);
- `talenorma` come **gate obbligatorio distinto** da `docs-check` (controllo sì,
  già in `make docs-check` / `make talenorma`; obbligo di gate separato no);
- rinumerazione o «prime PNT» diverse da 0000 = processo e 0001 = fondativo;
- sistema RQ completo a ID formali.

**Adottato** da [PNT-0015](../normativa/proposte/PNT-0015-evoluzione-governo-pnt.md)
(**Accettata**): grado opzionale, annotazione attuativa fuori INDICE,
tracciabilità leggera, `talenorma` ospite come controllo (non autorità).
PNT-0000 resta canone di ciclo di vita.
