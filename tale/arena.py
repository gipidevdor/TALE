# SPDX-License-Identifier: Apache-2.0
"""Eventi del lettore e riscontro delle richieste e delle celle prodotte da TALE."""

from struct import Struct


_CELLA = Struct("<4q")
_VUOTA = bytes(_CELLA.size)
_LIMITE = 65535
_ULTIMO = (1 << 32) - 1


# Codici dei nodi nel lotto di compilatore/nodi.tale. Il segno «-»
# può produrre una sottrazione o la negazione di un solo operando.
CODICI = {"+": 43, "-": 45, "*": 42, "<": 60, ">": 62,
                "=": 61, "!=": 33, "<=": 316, ">=": 318,
                "e": 101, "o": 111, "neg": 126, "non": 110}
# I letterali e le chiamate conservano i codici di impliciti.tale.
CODICI.update({"numero": 1, "chiamata": 2, "nome": 3, "se": 63, "campo": 46,
               "struttura": 4, "variante": 5, "istanza": 6, "vincolo": 7, "esamina": 8})
NOMI = {codice: nome for nome, codice in CODICI.items()}


class Arena:
    """Una foresta per lettura. Ogni richiesta può usare solo indici precedenti."""

    def __init__(self, prepara, esegui):
        self.prepara = prepara
        self.esegui = esegui
        self.eventi = bytearray(_VUOTA)
        self.posizioni = [0]
        self.riferimenti = [None]
        self.valori = [None]
        self.immagine = None

    def oltre_meta(self):
        return len(self.eventi) // _CELLA.size > _LIMITE // 2

    def prosegui(self):
        successiva = Arena(self.prepara, self.esegui)
        self.pubblica()
        return successiva

    def aggiungi(self, classe, origine, op, figli, valore):
        # Il lettore registra la posizione originale e i riferimenti logici.
        # TALE riconosce dove termina la sequenza dei figli di ogni nodo.
        if len(self.eventi) // _CELLA.size + len(figli) > _LIMITE:
            raise ValueError("L'arena sintattica supera 65535 comandi.")
        codice = CODICI[op]
        if op == "numero":
            dato = valore
        elif valore is None:
            dato = 0
        else:
            dato = len(self.valori)
            self.valori.append(valore)

        self.posizioni.append(len(self.eventi))
        self.eventi.extend(_CELLA.pack(codice, dato, origine.riga, origine.colonna))
        for figlio in figli:
            if getattr(figlio, "_arena", None) is not self:
                raise ValueError("Un figlio appartiene a un'altra arena sintattica.")
            self.eventi.extend(_CELLA.pack(figlio._indice, 0, 0, 0))
        indice = len(self.riferimenti)
        vista = classe.da_arena(self, indice)
        self.riferimenti.append(vista)
        return vista

    def verifica_richieste(self, comandi, n):
        """Confronta ogni richiesta con gli eventi prima di inviarla all’arena."""
        if len(comandi) != len(self.eventi) or _CELLA.unpack_from(comandi) != (n, 0, 0, 0):
            raise ValueError("Intestazione delle richieste dell’arena incoerente.")
        for indice in range(1, len(self.riferimenti)):
            base = self.posizioni[indice]
            fine = self.posizioni[indice + 1] if indice + 1 < len(self.posizioni) else len(self.eventi)
            codice, dato, riga, colonna = _CELLA.unpack_from(self.eventi, base)
            op, valore, luogo, arita = _CELLA.unpack_from(comandi, base)
            if (op != codice or valore != dato or luogo >> 32 != riga or luogo & _ULTIMO != colonna
                    or arita != (fine - base) // _CELLA.size - 1):
                raise ValueError("Richiesta di nodo dell’arena diversa dal sorgente.")
            for posto in range(base + _CELLA.size, fine, _CELLA.size):
                figlio = _CELLA.unpack_from(self.eventi, posto)[0]
                if not 0 < figlio < indice or _CELLA.unpack_from(comandi, posto) != (0, figlio, 0, 0):
                    raise ValueError("Richiesta di arco dell’arena diversa dal sorgente.")

    def pubblica(self):
        """Convalida l'intera risposta prima di rendere visibili gli indirizzi."""
        if not self.eventi or len(self.eventi) == _CELLA.size:
            return
        n = len(self.eventi) // _CELLA.size - 1
        comandi = self.prepara(bytes(self.eventi))
        self.verifica_richieste(comandi, n)
        risposta = self.esegui(comandi + _VUOTA * n)
        quanti = len(self.riferimenti) - 1
        if (len(risposta) != (2 * n + 1) * _CELLA.size
                or _CELLA.unpack_from(risposta) != (quanti, n - quanti, n, 0)
                or risposta[_CELLA.size:len(comandi)] != comandi[_CELLA.size:]):
            raise ValueError("Conteggio o comandi dell’arena incoerenti.")
        # Riscontro indipendente in postordine, senza seguire puntatori
        # della risposta prima di avere controllato entrambi i fronti.
        fine = 2 * n + 1
        arco = n + 1
        for indice in range(1, quanti + 1):
            base = self.posizioni[indice]
            op, dato, luogo, arita = _CELLA.unpack_from(comandi, base)
            padre = fine - indice
            if _CELLA.unpack_from(risposta, padre * _CELLA.size) != (op, dato, luogo, arco if arita else 0):
                raise ValueError("Nodo dell’arena diverso dalla richiesta.")
            for ordine in range(1, arita + 1):
                _, figlio, _, _ = _CELLA.unpack_from(comandi, base + ordine * _CELLA.size)
                atteso = fine - figlio, arco + 1 if ordine < arita else 0, padre, ordine
                if not 0 < figlio < indice or _CELLA.unpack_from(risposta, arco * _CELLA.size) != atteso:
                    raise ValueError("Arco dell’arena incoerente con i figli richiesti.")
                arco += 1
        if arco != fine - quanti:
            raise ValueError("I due fronti dell’arena non coincidono.")
        # Libera i comandi e il canale. Le viste trattengono soltanto i record
        # assegnati da TALE e i valori simbolici del sorgente.
        self.immagine = memoryview(risposta[len(comandi):]).cast("q")
        self.eventi = self.posizioni = self.prepara = self.esegui = None

    def campo(self, indice, nome):
        if self.immagine is None:
            # «sia» e i predicati possono consultare gli eventi ancora in attesa.
            base = self.posizioni[indice]
            op, dato, riga, colonna = _CELLA.unpack_from(self.eventi, base)
            if nome == "argomenti":
                fine = self.posizioni[indice + 1] if indice + 1 < len(self.posizioni) else len(self.eventi)
                return tuple(self.riferimenti[_CELLA.unpack_from(self.eventi, posto)[0]]
                             for posto in range(base + _CELLA.size, fine, _CELLA.size))
            if nome == "riga":
                return riga
            if nome == "colonna":
                return colonna
        else:
            celle = self.immagine
            base = len(celle) - 4 * indice
            op, dato, luogo, arco = celle[base:base + 4]
            if nome == "argomenti":
                figli = []
                inizio = len(celle) // 4 + 1
                while arco:
                    posto = (arco - inizio) * 4
                    figli.append(self.riferimenti[2 * inizio - 1 - celle[posto]])
                    arco = celle[posto + 1]
                return tuple(figli)
            if nome == "riga":
                return luogo >> 32
            if nome == "colonna":
                return luogo & _ULTIMO
        if nome == "op":
            return NOMI[op]
        if nome == "valore":
            return dato if NOMI[op] == "numero" else self.valori[dato]

        raise AttributeError(nome)
