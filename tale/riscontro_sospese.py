# SPDX-License-Identifier: Apache-2.0
"""Ricostruzione delle sospensioni e delle riprese senza etichette del generatore."""

from .macchina import verifica
from .memoria_sospese import verifica_memoria
from .riscontro import _Lettura, controlla_salti


def _ordine(l, programma):
    """Associa ogni esito alla chiamata che occupa quella posizione nel sorgente."""
    piano = programma.sospese
    parametro, = programma.parametri
    l.esigi(piano.cornice == 32 and len(piano.decrementi) in (1, 2))
    l.esigi(programma.corpo.op == "se")
    prova, vero, falso = programma.corpo.argomenti
    if piano.guardia == prova:
        l.esigi(piano.base == vero)
        ramo = falso
    else:
        l.esigi(piano.guardia.op == "non" and piano.guardia.argomenti == (prova,))
        l.esigi(piano.base == falso)
        ramo = vero
    chiamate = []

    def termine(fonte, trasformato):
        if fonte.op == "chiamata":
            l.esigi(fonte.valore == programma.nome and len(fonte.argomenti) == 1)
            calcolo, = fonte.argomenti
            l.esigi(calcolo.op == "-" and len(calcolo.argomenti) == 2)
            nome, passo = calcolo.argomenti
            l.esigi(nome.op == "nome" and nome.valore == parametro and passo.op == "numero")
            l.esigi(1 <= passo.valore < 2**63)
            chiamate.append(passo.valore)
            l.esigi(trasformato.op == "nome" and trasformato.valore == f"figlio{len(chiamate)}$")
            return
        l.esigi(fonte.op == trasformato.op and fonte.valore == trasformato.valore)
        l.esigi(len(fonte.argomenti) == len(trasformato.argomenti))
        for prima, dopo in zip(fonte.argomenti, trasformato.argomenti):
            termine(prima, dopo)

    termine(ramo, piano.passo)
    l.esigi(tuple(chiamate) == piano.decrementi)


def controlla_sospese(testo, programma):
    errore, requisito, limite, uscita = controlla_salti(testo, messaggi=True)
    l = _Lettura(testo, 0, errore, limite, programma.parametri)
    _ordine(l, programma)
    piano = programma.sospese
    parti = []

    def calcolo(nome, espressione):
        inizio = l.indice
        l.espressione(espressione)
        l.esigi(l.occupata == 0)
        parti.append(f"; {nome}\n" + verifica(l.registri, l.coppie, l.indice - inizio))
        l.coppie = []

    def discesa(decremento):
        l.numero(decremento)
        l.attendi(0xEB000273)  # SUBS x19, x19, x0
        l.esigi(l.salto(3) == errore)
        l.esigi(l.salto() == visita)

    l.spazio = 32
    l.esigi(l.ingressi() == errore)
    l.numero((1 << 58) - 2)
    l.attendi(0xEB00027F)
    l.esigi(l.salto(8) == errore)
    calcolo("Dominio iniziale", programma.richiede)
    l.attendi(0xF100001F)
    l.esigi(l.salto(0) == requisito)

    # x24 è la lunghezza arrotondata a celle di 32 byte. L'area è anonima,
    # privata, leggibile e scrivibile. Escludi errore e riporto prima degli STP.
    l.attendi(0x91000678, 0xD37BEB18, 0xD2800000, 0xAA1803E1, 0xD2800062, 0xD2820043,
              0x92800004, 0xD2800005, 0xD28018B0, 0xD4001001)
    l.esigi(l.salto(2) == errore)
    l.attendi(0xAA0003FB, 0xAA0003F9, 0xAB18037C)
    l.esigi(l.salto(2) == errore)

    visita = l.indice
    calcolo("Guardia terminale", piano.guardia)
    l.attendi(0xF100001F)
    sospendi = l.salto(0)
    calcolo("Caso terminale", piano.base)
    ritorno = l.salto()
    l.esigi(l.indice == sospendi)
    l.attendi(0xCB190380, 0xF100801F)
    l.esigi(l.salto(3) == errore)
    l.attendi(0xA8817F33, 0xA8817F3F)
    discesa(piano.decrementi[0])

    # La radice esce senza leggere la cima. Il ripristino del padre
    # precede ogni uso del parametro nel passo o nella seconda discesa.
    l.esigi(l.indice == ritorno)
    l.attendi(0xCB1B0321, 0xF100003F)
    radice = l.salto(0)
    l.attendi(0xF100803F)
    l.esigi(l.salto(3) == errore)
    l.attendi(0xD1008339, 0xA9405733)
    l.registri["figlio1$"] = 21
    if len(piano.decrementi) == 2:
        l.attendi(0xF9400B36, 0xF10002DF)
        unisci = l.salto(1)
        l.attendi(0xF9000720, 0xD2800036, 0xF9000B36, 0x91008339)
        discesa(piano.decrementi[1])
        l.esigi(l.indice == unisci)
        l.attendi(0xAA0003F6)
        l.registri["figlio2$"] = 22
    else:
        l.attendi(0xAA0003F5)
    calcolo("Ripresa del padre", piano.passo)
    l.esigi(l.salto() == ritorno)

    l.esigi(l.indice == radice)
    l.attendi(0xAA0003F3, 0xAA1B03E0, 0xAA1803E1, 0xD2800930, 0xD4001001)
    l.esigi(l.salto(2) == errore)
    l.attendi(0xAA1303E0)
    l.esigi(l.stampa(False) == uscita)
    l.esigi(l.indice == errore)
    parti.append(verifica_memoria(l.massimo))
    titolo = (
        f"; Pila massima: {32 + l.massimo} byte, inclusi 32 byte di testo.\n"
        "; Memoria privata: 32 × (misura iniziale + 1) byte. CPU scalare ARM64.\n"
        "; x19 parametro, x21 primo esito, x22 fase o secondo esito. x24 spazio,\n"
        "; x25 prima libera, x27 base, x28 limite escluso. SP allineato e ripristinato.\n"
        "; x0…x10, x16 e NZCV per lettura, calcolo e sistema. x20 cursore.\n"
        "; Nessun BL ricorsivo. x18, x30 e registri vettoriali preservati.\n"
    )
    return titolo + "(reset)\n".join(parti)
