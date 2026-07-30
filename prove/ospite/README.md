# Prove ospite (non prodotto)

Materiale in **C99** ammesso **solo** come oracolo di confronto rispetto a
PNT-0002 / 0003 / 0004.

**Non** è l’implementazione ufficiale di `talec`, `taleas`, `taleld`.

Vincolo: [PNT-0005](../../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md).

```bash
make test
```

| Percorso | Ruolo |
| --- | --- |
| `fondazione/` | LE + overflow |
| `aarch64/` | Encode/decode minimo |
| `talo/` | Header TALO v1 |
| `macho/` | Stub header |
| `prove/prova_ospite.c` | Harness |
