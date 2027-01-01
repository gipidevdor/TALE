# SPDX-License-Identifier: Apache-2.0
"""Ricostruisce fuori linea gli intervalli delle composizioni canoniche."""

import argparse
from pathlib import Path
from runpy import run_path
import unicodedata


FONTE = Path(__file__).resolve().parents[1] / "tale" / "coppie_unicode.py"


def componibili():
    """Confronta ogni decomposizione diretta con l'oracolo NFC di Python."""
    for codice in range(0x110000):
        scalare = chr(codice)
        dati = unicodedata.decomposition(scalare)
        if not dati or dati.startswith("<"):
            continue
        parti = tuple(int(campo, 16) for campo in dati.split())
        if len(parti) != 2:
            continue
        if unicodedata.normalize("NFC", "".join(map(chr, parti))) == scalare:
            yield parti, codice


def intervalli(scalari):
    """Accorpa soltanto codici adiacenti, in ordine crescente."""
    gruppi = []
    for codice in scalari:
        if gruppi and gruppi[-1][1] + 1 == codice:
            gruppi[-1] = gruppi[-1][0], codice
        else:
            gruppi.append((codice, codice))
    return gruppi


def main():
    comando = argparse.ArgumentParser(description=__doc__)
    scelta = comando.add_mutually_exclusive_group()
    scelta.add_argument("--scrivi", action="store_true", help="aggiorna gli intervalli nel modulo")
    scelta.add_argument("--verifica", action="store_true", help="controlla la tabella senza scrivere (predefinito)")
    opzioni = comando.parse_args()
    attese = dict(componibili())
    gruppi = intervalli(attese.values())
    righe = [f'VERSIONE = "{unicodedata.unidata_version}"', "INTERVALLI = ("]
    campi = [f"(0x{primo:04X}, 0x{ultimo:04X})," for primo, ultimo in gruppi]
    for i in range(0, len(campi), 4):
        righe.append("    " + " ".join(campi[i:i + 4]))
    righe.append(")")

    testo = FONTE.read_text(encoding="utf-8")
    inizio = testo.index("VERSIONE = ")
    fine = testo.index("# Fine dei dati prodotti", inizio)
    aggiornato = testo[:inizio] + "\n".join(righe) + "\n" + testo[fine:]
    if aggiornato != testo:
        if not opzioni.scrivi:
            comando.error("intervalli diversi dalla banca dati locale, ripeti con --scrivi per aggiornarli.")
        FONTE.write_text(aggiornato, encoding="utf-8")
    modulo = run_path(str(FONTE))
    if modulo["coppie"]() != attese:
        comando.error("le coppie ricostruite non coincidono con le composizioni NFC.")
    print(f"Unicode {unicodedata.unidata_version}, {len(attese)} coppie in {len(gruppi)} intervalli.")


if __name__ == "__main__":
    main()
