# SPDX-License-Identifier: Apache-2.0
"""Scambio binario con un programma persistente per il calcolo a lotti."""

import os
import select
import selectors
import subprocess
import time
from struct import pack, unpack_from


_LIMITE = 1 << 20
LIMITE_BYTE = 16 * _LIMITE
_ATTESA = 30


class CanaleInterrotto(ValueError):
    """La prossima richiesta richiede un nuovo processo."""


class RifiutoLotto(CanaleInterrotto):
    """Il programma ha respinto una riga con il codice nativo 65."""


class Canale:
    """Una richiesta alla volta. Un errore di trasporto invalida il processo."""

    def __init__(self, percorso_binario, impostazioni: bytes = b"", *, ingressi=2, uscite=1):
        if not (1 <= ingressi <= 256 and 1 <= uscite <= 128):
            raise ValueError("Il canale richiede da 1 a 256 parole in ingresso e da 1 a 128 in uscita.")
        self.byte_ingresso = ingressi * 8
        self.byte_uscita = uscite * 8
        self.percorso = percorso_binario
        self.impostazioni = impostazioni
        self.processo = None
        self.diagnosi = b""

    def __enter__(self):
        if self.processo is not None:
            raise ValueError("Il canale è già aperto.")
        if len(self.impostazioni) >= 1 << 32:
            raise ValueError("Le impostazioni superano la lunghezza ammessa.")
        self.diagnosi = b""
        try:
            self.processo = subprocess.Popen(
                [self.percorso], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, bufsize=0,
            )
            p = self.processo
            for flusso in (p.stdin, p.stdout, p.stderr):
                os.set_blocking(flusso.fileno(), False)
            if self.impostazioni:
                self.richiesta(self.impostazioni, 0)
        except OSError as errore:
            self._chiudi()
            raise ValueError(f"Impossibile aprire il canale: {errore}") from errore
        return self

    def _chiudi(self):
        p = self.processo
        if p is None:
            return
        self.processo = None
        with p:
            p.stdin.close()
            try:
                p.wait(timeout=0.25)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            self.diagnosi = (self.diagnosi + (p.stderr.read() or b""))[-4096:]

    def __exit__(self, tipo, valore, traccia):
        self._chiudi()

    def esegui(self, dati: bytes) -> bytes:
        if self.processo is None:
            raise ValueError("Il canale è chiuso.")
        righe, resto = divmod(len(dati), self.byte_ingresso)
        if (self.byte_ingresso, self.byte_uscita) == (16, 8) and (resto or righe > _LIMITE):
            raise ValueError("Un lotto ammette al massimo 1048576 coppie complete di interi.")
        if resto:
            raise ValueError(f"Serve una riga completa di {self.byte_ingresso // 8} interi.")
        if max(len(dati), righe * self.byte_uscita) > LIMITE_BYTE or righe > _LIMITE:
            raise ValueError("Il lotto supera il limite di 16 MiB per direzione o 1048576 righe.")
        return self.richiesta(dati, righe * self.byte_uscita, numero=righe)

    def richiesta(self, dati: bytes, attesi: int, numero=None, *, variabile=False) -> bytes:
        """Con lunghezza variabile il conteggio iniziale deve rispettare il massimo atteso."""
        if self.processo is None:
            raise ValueError("Il canale è chiuso.")
        # I risultati possono riempire il tubo prima che sia terminato l’invio.
        # Si sorvegliano insieme i tre canali, comprese le note di Core ML.
        p = self.processo
        termine = time.monotonic() + _ATTESA
        numero = len(dati) if numero is None else numero
        intestazione = pack("<I", numero)
        # Le richieste brevi al nucleo entrano in una sola scrittura.
        if len(dati) <= 512:
            invio = memoryview(intestazione + dati)
            corpo = None
        else:
            invio = memoryview(intestazione)
            corpo = memoryview(dati)
        ricevuti = bytearray()
        try:
            # La posizione del lettore e le riduzioni di una sola riga
            # entrano in una scrittura. Se il tubo non è pronto o la
            # risposta è parziale, riprendi dagli stessi byte e scadenza.
            if (not variabile and corpo is None and 0 < attesi <= 512
                    and max(p.stdout.fileno(), p.stderr.fileno()) < 1024):
                try:
                    invio = invio[os.write(p.stdin.fileno(), invio):]
                    if not invio:
                        pronti, _, _ = select.select([p.stdout, p.stderr], [], [], _ATTESA)
                        if p.stdout in pronti:
                            ricevuti.extend(os.read(p.stdout.fileno(), 65536))
                            if len(ricevuti) == attesi:
                                return bytes(ricevuti)
                            if len(ricevuti) > attesi:
                                raise ValueError("Risposta del lotto troppo lunga.")
                except BlockingIOError:
                    pass
            if variabile:
                massimo = attesi
                attesi = 4
            with selectors.DefaultSelector() as eventi:
                if invio:
                    eventi.register(p.stdin, selectors.EVENT_WRITE)
                eventi.register(p.stdout, selectors.EVENT_READ)
                eventi.register(p.stderr, selectors.EVENT_READ)
                while invio or len(ricevuti) < attesi:
                    residuo = termine - time.monotonic()
                    if residuo <= 0:
                        raise ValueError("Tempo di attesa del lotto esaurito.")
                    for chiave, _ in eventi.select(residuo):
                        flusso = chiave.fileobj
                        try:
                            if flusso is p.stdin:
                                n = os.write(chiave.fd, invio[:65536])
                                if not n:
                                    raise ValueError("Invio del lotto interrotto.")
                                invio = invio[n:]
                                if not invio:
                                    invio, corpo = corpo, None
                                    if not invio:
                                        eventi.unregister(flusso)
                            elif flusso is p.stderr:
                                nota = os.read(chiave.fd, 65536)
                                if not nota:
                                    eventi.unregister(flusso)
                                self.diagnosi = (self.diagnosi + nota)[-4096:]
                            else:
                                parte = os.read(chiave.fd, 65536)
                                if not parte:
                                    raise ValueError("Risposta del lotto incompleta.")
                                ricevuti.extend(parte)
                                if variabile and len(ricevuti) >= 4:
                                    attesi, = unpack_from("<I", ricevuti)
                                    if attesi > massimo:
                                        raise ValueError("Risposta del nucleo oltre la dimensione prevista.")
                                    del ricevuti[:4]
                                    variabile = False
                                if len(ricevuti) > attesi:
                                    raise ValueError("Risposta del lotto troppo lunga.")
                        except BlockingIOError:
                            continue
        except (OSError, ValueError) as errore:
            self._chiudi()
            nota = self.diagnosi.decode("utf-8", "replace").strip()
            if p.returncode == 65:
                raise RifiutoLotto(f"Riga fuori dominio. {nota}".strip()) from errore
            if isinstance(errore, BrokenPipeError):
                messaggio = "Il programma ha chiuso il canale durante l’invio."
                raise CanaleInterrotto(f"{messaggio} {nota}".strip()) from errore
            raise CanaleInterrotto(f"{errore} {nota}".strip()) from errore
        return bytes(ricevuti)
