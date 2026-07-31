# Onda C — runtime Seed (bootstrap verificabile)

Questa directory documenta il **runtime Onda C** definito da
[PNT-0010](../../../docs/normativa/proposte/PNT-0010-onda-c-runtime-seed.md).

## Strategia scelta

**Interprete Seed minimo ispezionabile** (host Python, stdlib), non
abbassamento Seed→A64 (quest’ultimo resta evoluzione successiva).

| Cosa | Percorso |
| --- | --- |
| Interprete / oracolo | [`strumenti/seed-interprete.py`](../../../strumenti/seed-interprete.py) |
| Sorgenti eseguite | [`src/seed/taleas.seed`](../../seed/taleas.seed), [`taleld.seed`](../../seed/taleld.seed) |
| Verifica | `make verifica-onda-c` |

## Classificazione (PNT-0005)

- **Non** è `taleas` né `taleld`.
- **Non** abilita `.github/TOOLCHAIN_READY`.
- È un oracolo/bootstrap di verifica, analogo a `macho42-ref.py`: esegue le
  sorgenti Seed ufficiali e confronta i byte con i golden.

## Come eseguirlo

```bash
make verifica-onda-c
# oppure:
python3 strumenti/seed-interprete.py
```

Esito atteso: TALO da 177 byte e Mach-O pre-firma da 20480 byte **bit-identici**
ai file in `docs/normativa/vettori/`.

## Stato rispetto ai binari E/F/G e oltre

| Voce | Stato |
| --- | --- |
| **Binario E** | `make prova-taleas-exit42` — oracolo Onda C; non prodotto `taleas` |
| **Binario F** | `make prova-taleld-exit42` — oracolo Onda C; non prodotto `taleld` |
| **Binario G** | `make prova-exit42-run` · [`firma-e-run-exit42.md`](../../../docs/normativa/vettori/firma-e-run-exit42.md) — firma ad hoc + run (oracolo; non certificazione) |
| Oltre | Lower **prodotto** (Onda E); abbassamento Seed→hex/A64; marker `TOOLCHAIN_READY` solo con prodotto TALE riconosciuto (oltre il match oracolo) |