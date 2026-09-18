# Profilo nucleo di controllo (`talec-funzioni*`)

Questa pagina descrive il **profilo canone nominato** del primo `talec` per il
nucleo di controllo, aggregati, possesso e prestiti call-scoped Accettati.
Non sostituisce le PNT Accettate né il profilo aritmetico F2–F3km.

Il canone vigente è [PNT-0318](../normativa/proposte/PNT-0318-funzioni-intere-minime.md)…
[PNT-0322](../normativa/proposte/PNT-0322-iterazione-limitata-riduzione.md)
(**Accettate**, [#347](https://github.com/gpicchiarelli/TALE/issues/347)),
[PNT-0323](../normativa/proposte/PNT-0323-coppia-indicizzabile-totalizzata.md)…
[PNT-0325](../normativa/proposte/PNT-0325-passaggio-vettore-per-valore.md)
(**Accettate**, [#348](https://github.com/gpicchiarelli/TALE/issues/348)) e
[PNT-0326](../normativa/proposte/PNT-0326-vettore-posseduto-nel-frame.md)…
[PNT-0328](../normativa/proposte/PNT-0328-doppio-prestito-immutabile.md)
(**Accettate**, [#349](https://github.com/gpicchiarelli/TALE/issues/349)).

## Due linee canoniche, un comando candidato

| Profilo | Moduli Seed | Norma | Uscita tipica |
| --- | --- | --- | --- |
| Aritmetico F2–F3km | `talec.seed` / `talec.seedbc` | PNT-0317 | testo A64 → TALO → Mach-O; uscita `0…255` |
| Nucleo di controllo | `talec-funzioni*.seed` / `*.seedbc` (+ `talec-dati*`, `talec-aggregati*`, `talec-passaggio-aggregati*`, `talec-memoria*`, `talec-prestiti*`, `talec-doppio-prestito*`) | PNT-0318…0328 | TALE-0 `T0F1`…`T0B1` → TALO → Mach-O; uscita 42 nei vettori |

La separazione è deliberata: le catene di abbassamento e i limiti `FILE_CAP`
di `abbassa-talec` non ammettono oggi la fusione fisica in un solo
`talec.seed` senza regressione del profilo aritmetico. Il profilo
`talec-funzioni*` **non** è uno strumento «ombra»: è il prodotto ufficiale
del nucleo Accettato, invocato con i target Makefile dedicati.

Questa separazione normativa e fisica non compare nell'interfaccia candidata:
PNT-0414…0427 Bozze espongono un solo `talec` senza `--profilo`, portano i
grafi funzionali scalari, inclusi legami dipendenti, iterazione finita e visita
totalizzata della coppia, un vettore nominato conservato nella visita
dinamica e il suo passaggio per valore a una procedura, il vettore posseduto
nel frame con accesso e lunghezza, uno o due prestiti immutabili limitati alla
chiamata, due composizioni e la prima coppia modulo in RIG1; conservano RIM1 come
ripiego interno per le capacità non ancora migrate.

## Capacità Accettate

1. **Procedure intere** (`T0F1`): firme esplicite, parametri, chiamata,
   restituzione.
2. **Legami locali immutabili** (`T0V1`): `sia` nel corpo, frame AArch64.
3. **Selezione pura** (`T0S1`): confronto di uguaglianza e `CSET`/`CSEL`
   (valutazione eager di entrambi i rami).
4. **Ambiti e controllo** (`T0C1`): due blocchi terminali, solo il ramo
   scelto eseguito.
5. **Iterazione limitata** (`T0I1`): riduzione su intervallo semiaperto,
   `B.HS` e arco all'indietro.
6. **Coppia indicizzabile** (`T0D1`): `coppia` letterale, `lunghezza` e
   `elemento` con ripiego; selezione totalizzata senza lettura indicizzata.
7. **Vettore nominabile** (`T0A1`): `sia … : Vettore = vettore(…)`,
   descrittore `u64` da 1…3 elementi nel frame, accesso totalizzato.
8. **Passaggio per valore** (`T0P1`): un parametro `Vettore` in `X0`,
   inoltro e accesso totalizzato; risultato `Intero`.
9. **Possesso nel frame** (`T0M1`): vettore da quattro membri posseduto
   esclusivamente dal frame, senza alias né cessione.
10. **Prestito call-scoped** (`T0R1`): `presta(dati)`, durata limitata alla
    chiamata, puntatore di sola lettura in `X0`.
11. **Doppio prestito** (`T0B1`): due proprietari distinti, puntatori di sola
    lettura in `X0`/`X1`.

Le capacità oltre 0328 restano nei target dedicati; PNT-0329…0332 sono
**Accettate** ([#350](https://github.com/gpicchiarelli/TALE/issues/350))
(nucleo moduli fino a TALI v1) e PNT-0333…0336 sono **Accettate**
([#351](https://github.com/gpicchiarelli/TALE/issues/351)) (interfaccia e firme TALI)
e PNT-0337…0344 / 0345…0349 sono **Accettate**
([#352](https://github.com/gpicchiarelli/TALE/issues/352)/[#353](https://github.com/gpicchiarelli/TALE/issues/353)/[#354](https://github.com/gpicchiarelli/TALE/issues/354)),
fuori dal profilo `T0F1`…`T0B1`. PNT-0350…0358 sono **Accettate** e rendono
RIM1 un confine canonico; la coda PNT-0359+ resta candidata.

## Comandi

```bash
make verifica-funzioni-tale
make prova-talec-funzioni-vm
# alias: verifica-{variabili,selezione,controllo,iterazione,dati,aggregati,passaggio-aggregati,memoria,prestiti,doppio-prestito}-tale
# alias VM: prova-talec-{dati,aggregati,passaggio-aggregati}-vm
```

Regressione del profilo aritmetico (invariato):

```bash
make verifica-onda-f-host
```
