# Playbook — PNT

## Obiettivo

Aprire o aggiornare una Proposta Normativa TALE in modo conforme al processo.

## Passi

1. Applicare la skill [`.cursor/skills/pnt/SKILL.md`](../../.cursor/skills/pnt/SKILL.md).
2. Verificare il prossimo numero in [`../normativa/INDICE.md`](../normativa/INDICE.md).
3. Copiare [`../normativa/template.md`](../normativa/template.md).
4. Compilare frontmatter + sezioni; aggiornare l’indice.
5. `make docs-check` (include `talenorma`: frontmatter ↔ INDICE).
6. Aprire PR con tipo «Normativa (PNT)» e issue collegata se esiste.

## Regole d’oro

- PNT-0001 non si duplica.
- §50 non si chiude di nascosto.
- Stato iniziale tipico: **Bozza**.
- **Bozza ≠ Accettata** (PNT-0000; PNT-0015).
- `grado` / «Stato attuativo» sono **opzionali** (PNT-0015); non sono valori di
  `stato` e **non** vanno in INDICE come colonna attuativa.
- Ciclo di vita (`stato`, tipi, numerazione): canone **PNT-0000**.
- `talenorma` controlla, **non** accetta PNT (`make talenorma` o via docs-check).
- Candidato attuato ≠ canone: dopo PNT-0316/0317, il lotto semantico
  **PNT-0318…0322** è **Accettato** ([#347](https://github.com/gpicchiarelli/TALE/issues/347))
  e **PNT-0323…0325** sono **Accettate** ([#348](https://github.com/gpicchiarelli/TALE/issues/348));
  **PNT-0326…0328** sono **Accettate** ([#349](https://github.com/gpicchiarelli/TALE/issues/349));
  **PNT-0329…0332** sono **Accettate** ([#350](https://github.com/gpicchiarelli/TALE/issues/350))
  (nucleo moduli: collegamento, sorgente, due simboli, TALI);   **PNT-0333…0336** sono
  **Accettate** ([#351](https://github.com/gpicchiarelli/TALE/issues/351));
  **PNT-0337…0340** sono **Accettate**
  ([#352](https://github.com/gpicchiarelli/TALE/issues/352)); **PNT-0341…0344** **Accettate** ([#353](https://github.com/gpicchiarelli/TALE/issues/353)); **PNT-0345…0349** **Accettate** ([#354](https://github.com/gpicchiarelli/TALE/issues/354)); **PNT-0350…0358** sono **Accettate** e fissano RIM1 minima. Le Bozze successive (0359+) restano fuori canone finché non passano il processo. Stato e comandi:
  [`STATO.md`](../progetto/STATO.md) § Prossimo incremento utile.
