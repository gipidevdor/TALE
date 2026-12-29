# SPDX-License-Identifier: Apache-2.0
"""Unità di esecuzione e registri dei corpi ARM64 già riscontrati."""

from struct import iter_unpack


def piano_unita(corpo: bytes, *, ricorsiva=False, accumulo=False) -> str:
    """Conta gli usi statici nei due rami. Ogni BL delimita il corpo chiamato."""
    salti = chiamate = scelte = pila = prodotti = componenti = riprese = 0
    letti, scritti = set(), set()
    for parola, in iter_unpack("<I", corpo):
        sinistro = (parola >> 5) & 31
        destro = (parola >> 16) & 31
        if parola >> 26 == 0b100101:                       # BL
            chiamate += 1
            scritti.add("x30")
        elif parola >> 26 == 0b000101:                     # B
            if parola & (1 << 25):
                riprese += 1
            continue
        elif parola & 0xFF000010 == 0x54000000:           # B.cond
            salti += 1
            letti.add("NZCV")
        elif parola & 0xFFE00C00 == 0x9A800000:            # CSEL
            scelte += 1
            letti.update(("NZCV", f"x{sinistro}", f"x{destro}"))
            scritti.add("x0")
        elif parola & 0xFFFF0FFF == 0x9A9F07E0:            # CSET
            scelte += 1
            letti.add("NZCV")
            scritti.add("x0")
        elif parola & 0xFFC003FF == 0xF9400280:             # LDR x0, [x20, indice*8]
            if (parola >> 10) & 4095 >= 256:
                raise ValueError("Lettura oltre il blocco dei parametri.")
            componenti += 1
            pila += 1
            letti.add("x20")
            scritti.add("x0")
        elif parola & 0xFFC003FF == 0xF9000340:             # STR x0, [x26, indice*8]
            if (parola >> 10) & 4095 >= 128:
                raise ValueError("Deposito oltre il blocco delle uscite.")
            componenti += 1
            letti.update(("x26", "x0"))
        elif parola & 0xFFC003FF == 0xF90003E0:             # STR x0, [sp, indice*8]
            if (parola >> 10) & 4095 >= 388:
                raise ValueError("Deposito oltre il limite della pila pubblica.")
            componenti += 1
            pila += 1
            letti.update(("SP", "x0"))
        elif parola & 0xFFC003FF in (0xD10003FF, 0x910003FF):
            spazio = (parola >> 10) & 4095
            if spazio % 16 or not 32 <= spazio <= 2048:
                raise ValueError("Riserva di argomenti non valida.")
            letti.add("SP")                                # SUB/ADD sp, sp, immediato
            scritti.add("SP")
        elif parola == 0x910003E0:                          # MOV x0, sp
            letti.add("SP")
            scritti.add("x0")
        elif parola in (0xF81F0FE0, 0xF84107E0, 0xF84107E1):
            pila += 1
            letti.add("SP")
            scritti.add("SP")
            if parola == 0xF81F0FE0:
                letti.add("x0")
            else:
                scritti.add(f"x{parola & 31}")
        elif parola & 0xFFE0FC1F == 0xEB00001F or parola == 0xEB80FC5F:
            letti.update((f"x{sinistro}", f"x{destro}"))
            scritti.add("NZCV")
        elif parola & 0xFFE0FC1F in (0x9B407C02, 0x9B007C00):
            letti.update((f"x{sinistro}", f"x{destro}"))
            scritti.add(f"x{parola & 31}")
            if (parola & 31) == 0:
                prodotti += 1
        elif parola in (0xAB000020, 0xEB000020, 0xEB0003E0):
            letti.add("x0")
            if parola != 0xEB0003E0:
                letti.add("x1")
            scritti.update(("x0", "NZCV"))
        elif parola == 0xF100001F:
            letti.add("x0")
            scritti.add("NZCV")
        elif parola & 0xFFE0FFE0 == 0xAA0003E0:            # MOV tra registri
            if (parola & 31) in (19, 21, 22):
                ammessi = (0xAA0003F3, 0xAA0103F5, 0xAA0203F6) if accumulo else (0xAA0003F3, 0xAA0103F5)
                if not ricorsiva or parola not in ammessi:
                    raise ValueError("Trasferimento non ammesso nei registri dei parametri.")
            letti.add(f"x{destro}")
            scritti.add(f"x{parola & 31}")
        elif accumulo and parola in (0xD2800015, 0xD2800016, 0xD2800035, 0xD2800036):
            scritti.add(f"x{parola & 31}")                  # MOVZ, neutro di somma o prodotto
        elif parola & 0xFFE0001F == 0xD2800000:            # MOVZ
            scritti.add("x0")
        elif parola & 0xFF80001F == 0xF2800000 or parola == 0xD2400000:
            letti.add("x0")
            scritti.add("x0")
        else:
            raise ValueError(f"Istruzione {parola:08x} priva di modello dei registri.")

    consentiti = {"x0", "x1", "x2", "x30", "NZCV", "SP"}
    if ricorsiva:
        consentiti.update(("x19", "x21"))
        if accumulo:
            consentiti.add("x22")
    if scritti - consentiti or "x18" in letti:
        raise ValueError("Accesso a un registro fuori dalla convenzione del corpo.")

    motivo = "interi con segno a 64 bit"
    if accumulo:
        motivo = f"ricorsione con accumulatore · riprese {riprese} · pila costante"
    elif riprese:
        motivo = f"ricorsione in coda · riprese {riprese} · pila costante"
    elif "x26" in letti:
        motivo = "componenti del lotto con base delle uscite in x26"
    elif componenti:
        motivo = "componenti scalari sulla pila con base degli ingressi in x20"
    elif chiamate:
        motivo = "chiamate scalari con risultato in x0"
    elif scelte and not salti:
        motivo = "scelta nei registri senza salti condizionati"
    elif prodotti:
        motivo = "prodotto intero con controllo della metà alta in x2"
    lotto = (
        "; Ricorsione in coda su CPU ARM64 anche con --compila --lotto.\n" if ricorsiva else
        "; Calcolo isolato su CPU. Con --compila --lotto e senza ricorsione confronto ARM64 scalare e NEON. "
        "GPU Metal e Neural Engine tramite Core ML dipendono dai dati.\n"
    )
    return (
        f"; Unità scelta: CPU scalare ARM64 · {motivo}.\n"
        f"; Corpo · salti condizionati {salti} · selezioni {scelte} · "
        f"chiamate {chiamate} · accessi alla pila {pila}.\n"
        f"; Letture esplicite: {', '.join(sorted(letti)) or 'nessuna'}. "
        f"Scritture esplicite: {', '.join(sorted(scritti))}.\n"
        f"{lotto}"
    )
