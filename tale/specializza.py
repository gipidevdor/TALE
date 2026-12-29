# SPDX-License-Identifier: Apache-2.0
"""Dalle firme con tipi concreti alle funzioni scalari del verificatore."""

from dataclasses import dataclass

from .modello import Nodo, Programma, _dimensione, _errore


def _nodo(dove, op, *figli, valore=None):
    return Nodo(op, figli, valore, dove.riga, dove.colonna)


def _numero(dove, n):
    return _nodo(dove, "numero", valore=n)


def _unisci(dove, condizioni):
    condizioni = list(condizioni)
    if not condizioni:
        return _nodo(dove, "=", _numero(dove, 0), _numero(dove, 0))
    # Mantieni il cortocircuito da sinistra a destra anche con 256 dati
    # logici, senza aggiungere un livello di profondità per ogni vincolo.
    while len(condizioni) > 1:
        coppie = [_nodo(a, "e", a, b) for a, b in zip(condizioni[::2], condizioni[1::2])]
        if len(condizioni) % 2:
            coppie.append(condizioni[-1])
        condizioni = coppie
    return condizioni[0]


@dataclass(frozen=True)
class Valore:
    tipo: str
    parti: tuple[Nodo, ...]

    def esigi(self, origine, tipo):
        if self.tipo != tipo:
            _errore(origine, f"qui serve «{tipo}», ho trovato «{self.tipo}».")
        return self

    def singolo(self, origine, tipo):
        return self.esigi(origine, tipo).parti[0]


def _ingressi(istanza):
    # Le parole d'ingresso viaggiano come interi. Per un valore logico
    # imponiamo esattamente il dominio della sua rappresentazione.
    modulo = istanza.modulo
    origine = istanza.firma.nome
    parametri = []
    condizioni = []
    dati = {}
    for nome, tipo in istanza.parametri.items():
        parti = []
        for registro, foglia in zip(modulo.percorsi(tipo, nome), modulo.foglie(tipo)):
            parametri.append(registro)
            valore = _nodo(origine, "nome", valore=registro)
            if foglia == "Logico":
                uno = _numero(origine, 1)
                condizioni.append(_nodo(origine, ">=", valore, _numero(origine, 0)))
                condizioni.append(_nodo(origine, "<=", valore, uno))
                valore = _nodo(origine, "=", valore, uno)
            parti.append(valore)
        dato = Valore(tipo, tuple(parti))
        dati[nome] = dato
        condizioni.extend(modulo.dominio(origine, dato))
    return tuple(parametri), dati, condizioni


def _controlla(programma):
    # Il limite del sorgente resta separato dal costo dei controlli
    # generati per 256 parole. Verifica ciascuna radice dopo l'espansione.
    for nodo in (programma.corpo, *programma.componenti, programma.richiede,
                 *programma.garantisce, *programma.passi):
        _dimensione(nodo, limite=4096)


def genera(istanza):
    """Genera una funzione per ogni componente del risultato richiesto."""
    modulo = istanza.modulo
    firma = istanza.firma
    origine = firma.nome
    parametri, dati, condizioni = _ingressi(istanza)

    def logica(parole):
        albero = istanza.albero(parole)
        if not _dimensione(albero)[1]:
            _errore(albero, "le chiamate sono ammesse solo nel corpo della funzione.")
        return istanza.valuta(albero, dati).singolo(albero, "Logico")

    capienza = []

    def raccogli(fase):
        for dove, percorso, verifica in istanza.obblighi:
            # L'obbligo riguarda la costruzione, anche se il chiamante
            # leggerà solo l'indice dell'alternativa o un campo isolato.
            pericolo = _nodo(dove, "non", verifica)
            attivo = _unisci(dove, (*percorso, pericolo))
            _dimensione(attivo, limite=4096)
            capienza.append((fase, attivo))
        istanza.obblighi.clear()

    condizioni.extend(logica(clausola) for clausola in firma.richiede)
    raccogli("requisito")
    requisito = _unisci(origine, condizioni)
    albero = istanza.albero(firma.corpo)
    corpo = istanza.valuta(albero, dati).esigi(albero, istanza.ritorno)
    raccogli("corpo")
    foglie = modulo.foglie(istanza.ritorno)
    risultati = tuple(_nodo(origine, "nome", valore=f"risultato${i}" if i else "risultato")
                      for i in range(len(foglie)))
    dati["risultato"] = Valore(istanza.ritorno, risultati)
    garanzie = tuple(logica(clausola) for clausola in firma.garantisce)
    passi = tuple(logica(clausola) for clausola in firma.passi)
    # La validità del risultato è un obbligo del produttore. Diventa una
    # proprietà utilizzabile da chi esamina il valore dopo la chiamata.
    garanzie += tuple(modulo.dominio(origine, dati["risultato"]))
    raccogli("contratto")
    aggregati = any(modulo.catalogo.forma(t) != "scalare"
                    for t in (*istanza.parametri.values(), istanza.ritorno))
    nome = origine.testo
    if firma.generico:
        nome += f"${len(modulo.istanze)}"
    # Mantieni un solo contratto di funzione. Il codice privato espone una
    # proiezione per registro di ritorno, il pubblico calcola tutte le uscite.
    istanza.nomi = [nome] if firma.pubblica else [
        f"{nome}${i}" if i else nome for i in range(len(foglie))]
    for indice, n in enumerate(istanza.nomi):
        programma = Programma(
            n, parametri, requisito, garanzie, corpo.parti[indice], passi,
            ritorno=foglie[indice], aggregati=aggregati,
            componenti=corpo.parti[1:] if firma.pubblica else (),
            tipi_uscita=foglie, capienza=tuple(capienza),
            proiezioni=tuple(istanza.nomi) if len(istanza.nomi) > 1 else (),
        )
        _controlla(programma)
        modulo.programmi.append((firma.pubblica, origine, programma))
