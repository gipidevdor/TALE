# SPDX-License-Identifier: Apache-2.0
"""Ricava dai byte la disciplina di accesso alla pila di riduzione."""

from .alberi import _NODI, _DATI, _FIGLI, _MISURE
from .macchina import verifica
from .memoria_alberi import verifica_memoria
from .riscontro import _Lettura, controlla_salti


def controlla_albero(testo, albero):
    """I salti devono convergere sulle guardie prima di toccare una cella."""
    errore, requisito, limite, uscita = controlla_salti(testo, messaggi=True)
    l = _Lettura(testo, 0, errore, limite, (_NODI,))
    parti = []

    def calcolo(nome, espressione, registri):
        l.registri = registri
        inizio = l.indice
        l.espressione(espressione)
        l.esigi(l.occupata == 0)
        parti.append(f"; {nome}\n" + verifica(registri, l.coppie, l.indice - inizio))
        l.coppie = []

    l.attendi(0x92800018)
    l.spazio = 32
    l.esigi(l.ingressi(catena=True) == errore)
    l.attendi(0xF100031F)
    prefisso = l.salto(11)
    if albero.con_foglia:
        l.attendi(0xF1000A7F)
        terminale = l.salto(0)
    if albero.con_dato:
        l.attendi(0xF100027F)
        riduci = l.salto(1)
    l.attendi(0xF100015F)
    foglia = l.salto(0)
    l.attendi(0xF100055F)
    l.esigi(l.salto(1) == errore)
    if albero.con_dato:
        l.numero_in(19, 1)
        dato = l.salto()
    else:
        riduci = l.salto()

    l.esigi(l.indice == prefisso)
    l.numero((1 << 59) - 2)
    l.attendi(0xEB00015F)
    l.esigi(l.salto(8) == errore)
    l.attendi(0xAA0A03F3, 0xAA1303F8)
    calcolo("Dominio dell’albero", albero.requisito, {_NODI: 19})
    l.attendi(0xF100001F)
    l.esigi(l.salto(0) == requisito)
    # mmap senza indirizzo imposto, privato e anonimo, con sola lettura
    # e scrittura. Il riporto blocca sia un errore sia il riavvolgimento.
    l.attendi(0xD2800000, 0x91000701, 0xD37CEC21, 0xD2800062, 0xD2820043,
              0x92800004, 0xD2800005, 0xD28018B0, 0xD4001001)
    l.esigi(l.salto(2) == errore)
    l.attendi(0xAA0003FB, 0xAA0003F9, 0x91000701, 0xAB01137C)
    l.esigi(l.salto(2) == errore)
    prossimo = l.salto()

    l.esigi(l.indice == foglia)
    l.attendi(0xEB1C033F)
    l.esigi(l.salto(2) == errore)
    if albero.con_foglia:
        l.numero_in(19, 2)
        parola = l.salto()
        l.esigi(l.indice == terminale)
    l.attendi(0xD2800013)
    calcolo("Caso terminale", albero.base, {_NODI: 19, _DATI: 10} if albero.con_foglia else {_NODI: 19})
    l.attendi(0xD280000E)
    scrivi = l.salto()

    l.esigi(l.indice == riduci)
    l.attendi(0xF1000718)
    l.esigi(l.salto(3) == errore)
    l.attendi(0xCB1B0320, 0xF100801F)
    l.esigi(l.salto(3) == errore)
    # Le due letture precedono la sovrascrittura della prima cella.
    l.attendi(0xD1008339, 0xA9403333, 0xA9413735, 0x8B0D018E, 0x910005CE)
    calcolo("Risultati dei figli", albero.passo,
            dict(zip((*_FIGLI, _DATI, *_MISURE, _NODI), (19, 21, 10, 12, 13, 14))))
    l.esigi(l.indice == scrivi)
    l.attendi(0xA8813B20)
    l.esigi(l.indice == prossimo)
    l.attendi(0xD2800013, 0xAB1A02FF)
    fine = l.salto(0)
    if albero.con_foglia:
        l.esigi(l.indice == parola)
    if albero.con_dato:
        l.esigi(l.indice == dato)
    l.attendi(0xAB1A02FF)
    l.esigi(l.salto(0) == errore)
    l.attendi(0xF10002FF)
    l.esigi(l.salto(1) == l.argomento)
    l.esigi(l.salto() == l.prepara)

    l.esigi(l.indice == fine)
    l.attendi(0xF100031F)
    l.esigi(l.salto(1) == errore)
    l.attendi(0xCB1B0321, 0xF100403F)
    l.esigi(l.salto(1) == errore)
    l.attendi(0xF9400373, 0xAA1B03E0, 0xCB1B0381, 0xD2800930, 0xD4001001)
    l.esigi(l.salto(2) == errore)
    l.attendi(0xAA1303E0)
    l.esigi(l.stampa(False) == uscita)
    l.esigi(l.indice == errore)
    parti.append(verifica_memoria(l.massimo))
    piano = (
        f"; Pila massima: {32 + l.massimo} byte. Memoria privata: 16 × (nodi + 1) byte.\n"
        "; CPU ARM64, riduzione postfissa. x27 base, x25 prima libera, x28 limite escluso.\n"
        "; x24 misura residua, x19 e x21 risultati, x12…x14 misure, x10 valore del nodo.\n"
        "; x20, x22, x23, x26 lettura. x0…x10, x16 e NZCV per espressioni e sistema.\n"
        "; SP bilanciato. Nessuna chiamata con collegamento. x18, x30 e vettori preservati.\n"
    )
    return piano + "(reset)\n".join(parti)
