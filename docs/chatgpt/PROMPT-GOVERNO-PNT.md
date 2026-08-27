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

## Fuori canone (dal prompt ricostruito)

Ipotesi presenti in materiali ricostruiti **non** sono vincolanti finché non
esiste PNT di processo Accettata che le adotti. Elenco esplicito:

| Ipotesi (non canone operativo da sola) | Nota |
| --- | --- |
| Gradi 0–4 come stati o gate obbligatori | Confondere grado e `stato` INDICE è vietato |
| Stati PNT oltre Bozza / In discussione / Accettata / Respinta / Sostituita / Ritirata | Solo i sei di PNT-0000 |
| Classi PNT oltre Standard / Informativa / Processo | Solo i tre di PNT-0000 |
| Albero fisico `normativa/accettate/…`, `respinte/…` | Canone: `proposte/` + INDICE |
| `talenorma` come gate obbligatorio distinto da `docs-check` | Controllo sì (`make docs-check` / `make talenorma`); gate separato no |
| Rinumerazione o «prime PNT» diverse da 0000 = processo e 0001 = fondativo | Numerazione reale resta 0000/0001 |
| Sistema RQ completo a ID formali | Non inventare ID RQ assenti dal deposito |

**Adottato** da [PNT-0015](../normativa/proposte/PNT-0015-evoluzione-governo-pnt.md)
(**Accettata**): `grado` **opzionale** informativo G0–G4 (non sostituisce lo
stato), annotazione attuativa fuori INDICE, tracciabilità leggera, `talenorma`
ospite come controllo (non autorità). PNT-0000 resta canone di ciclo di vita.
Vietato trattare G0–G4 o altre voci della tabella come obblighi di processo
ulteriori rispetto a PNT-0000 + PNT-0015.
