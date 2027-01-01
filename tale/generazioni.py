# SPDX-License-Identifier: Apache-2.0
"""Ricostruzione delle immagini del lettore da una fotografia privata dei sorgenti."""

from contextlib import ExitStack
from functools import wraps
from pathlib import Path
from struct import pack
from subprocess import check_output
from tempfile import TemporaryDirectory
from threading import Lock

from .canale import Canale
from .dimostra import ErroreProva, dimostra
from .interprete import interpreta
from .moduli import leggi_modulo


_AUSILIARI = {
    "carattere": (97, 0), "scorri": (-12, 51), "separa": (97, 0),
    "seleziona": (1, 2), "accoppia": (-4, 12), "accumula": (-12, 3), "coppia": (49, 50),
}

_SCELTA = """pubblica funzione scegli(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato >= primo }
    garantisce { risultato >= secondo }
{ se primo > secondo { primo } altrimenti { secondo } }
"""


def _esercita(canali, uscita):
    """Un sorgente nuovo deve attraversare anche il codificatore di scelta."""
    from .comando import pubblica
    from .nativo import immagine

    scansiona, seleziona = canali
    programma, _ = leggi_modulo(uscita.with_suffix(".tale"), _SCELTA.encode(), scansiona)
    dimostra(programma, eseguibile=True)
    richieste = []

    # Conserva anche il canale delle operazioni della stessa generazione.
    @wraps(seleziona)
    def scegli(vero, falso):
        richieste.append((vero, falso))
        return seleziona(vero, falso)

    dati = immagine(programma, seleziona=scegli)
    if not richieste:
        raise ValueError("Il nuovo programma non ha usato il selettore della generazione.")
    pubblica(uscita, dati, eseguibile=True)
    for a, b in ((-3, 5), (5, -3), (0, 0), (-(1 << 63), (1 << 63) - 1)):
        if check_output([uscita, str(a), str(b)], timeout=5) != f"{max(a, b)}\n".encode():
            raise ValueError("La scelta del nuovo programma non coincide con il confronto.")

    alterato = _SCELTA.replace("primo > secondo", "primo < secondo")
    errato, _ = leggi_modulo(uscita.with_suffix(".tale"), alterato.encode(), scansiona)
    try:
        dimostra(errato, eseguibile=True)
    except ErroreProva as errore:
        if "Garanzia violata" not in str(errore) or "Controesempio" not in str(errore):
            raise
    else:
        raise ValueError("Il programma alterato ha superato la verifica.")
    return dati


class Generazione:
    """Un solo scambio alla volta sui canali della generazione precedente."""

    def __init__(self, sorgenti, canali=None, precedente=None):
        self.sorgenti = sorgenti
        self.scansiona, self.seleziona = canali or (None, None)
        self.precedente = precedente
        self.letture = {}
        self.immagini = {}
        self.obblighi = {}
        self.blocco = Lock()

    def leggi(self, fonte):
        with self.blocco:
            programma, materiale = leggi_modulo(fonte, fonte.read_bytes(), self.scansiona)
            nome = fonte.stem
            if self.precedente is not None:
                iniziale, dati = self.precedente.letture[nome]
                if materiale != dati:
                    raise ValueError(f"{nome}: il sorgente o le importazioni sono cambiati.")
                if programma != iniziale:
                    raise ValueError(f"{nome}: albero diverso dopo la rilettura.")
            self.letture[nome] = programma, materiale
            return programma

    def genera(self, nome, programma, prepara):
        # La scelta delle istruzioni e la scansione usano lo stesso canale
        # di avvio. Evita che una richiesta cambi la vista di un altro file.
        with self.blocco:
            dati, piano = prepara(programma, seleziona=self.seleziona)
            if self.precedente is not None:
                originale, riscontro = self.precedente.immagini[nome]
                if piano != riscontro:
                    raise ValueError(f"{nome}: piano del riscontro diverso prima della firma.")
                if dati != originale:
                    raise ValueError(f"{nome}: immagine diversa prima della firma.")
            self.immagini[nome] = dati, piano
            return dati

    def registra(self, nome, obblighi):
        if self.precedente is not None and obblighi != self.precedente.obblighi[nome]:
            raise ValueError(f"{nome}: obblighi di prova diversi dopo la rilettura.")
        self.obblighi[nome] = obblighi

    def controlla(self):
        """Anche un canale facoltativo assente rende incompleta la generazione."""
        nomi = {f.stem for f in self.sorgenti.glob("*.tale")}
        for fase, esiti in (("lettura", self.letture), ("obblighi", self.obblighi), ("immagini", self.immagini)):
            if esiti.keys() != nomi:
                raise ValueError(f"Ricostruzione incompleta, {fase}: {sorted(nomi ^ esiti.keys())}.")


def ricostruisci():
    """Usa due volte i programmi appena firmati per leggere ed emettere i successivi."""
    from .comando import pubblica, strumenti
    from .lotto_nativo import prepara_lotto

    fonte = Path(__file__).resolve().parents[1] / "compilatore"
    with TemporaryDirectory(prefix="tale-rilettura-") as cartella, ExitStack() as servizi:
        copia = Path(cartella) / "compilatore"
        copia.mkdir()
        for file in fonte.glob("*.tale"):
            (copia / file.name).write_bytes(file.read_bytes())

        precedente = canali = None
        campione = None
        for numero in range(3):
            passo = Generazione(copia, canali, precedente)
            canali = servizi.enter_context(strumenti(generazione=passo))
            scansiona, _ = canali
            esito = _esercita(canali, Path(cartella) / f"scelta-{numero}")
            if campione is not None and esito != campione:
                raise ValueError("Immagine diversa per il programma di controllo.")
            campione = esito
            # Un nome composto e due accenti in ordine inverso attivano
            # anche la decomposizione, l'ordinamento e la ricomposizione.
            normale, _ = scansiona.unicode("é\u0315\u0300".encode())
            if normale != "é\u0300\u0315":
                raise ValueError("Il nuovo lettore ha alterato l’ordine degli accenti.")
            # La prima lettura delle firme deve attraversare anche il nastro
            # dei confini dell'immagine appena pubblicata.
            firma = copia / "fasi.tale"
            riletto, _ = leggi_modulo(firma, firma.read_bytes(), scansiona)
            if riletto != passo.letture["fasi"][0]:
                raise ValueError("La nuova generazione non sa rileggere il contratto di fasi.")
            # Quattro moduli di avvio e tre passi decimali hanno anche
            # un ingresso pubblico autonomo per l'esecuzione a lotti.
            for nome, argomenti in _AUSILIARI.items():
                programma = passo.leggi(copia / (nome + ".tale"))
                passo.registra(nome, dimostra(programma, nucleo=True))
                dati = passo.genera(nome, programma, prepara_lotto)
                binario = Path(cartella) / f"{nome}-{numero}"
                pubblica(binario, dati, eseguibile=True)
                ingresso = pack("<2q", *argomenti)
                with Canale(binario) as canale:
                    if canale.esegui(ingresso) != interpreta(programma, [ingresso]):
                        raise ValueError(f"{nome}: risultato nativo diverso dall’interprete.")
            passo.controlla()
            precedente = passo
        return {nome: len(dati) for nome, (dati, _) in sorted(passo.immagini.items())}


if __name__ == "__main__":
    immagini = ricostruisci()
    print(f"Tre generazioni del lettore, {len(immagini)} immagini identiche prima della firma, "
          f"{sum(immagini.values())} byte per generazione.")
