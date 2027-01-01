# SPDX-License-Identifier: Apache-2.0
"""Rilegge le parole AArch64 della funzione, senza usare il codificatore.

Si assume corretta la conversione di ogni dato in x10. Il riscontro
verifica l’assegnazione ai registri nell’ordine dei parametri. Ogni
espressione lascia il valore in x0 e ripristina la pila.
Un salto verso un gestore d'errore è un'uscita senza ritorno.
"""

from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from functools import lru_cache, partial
from struct import calcsize, unpack_from

from .dimostra import processi_disponibili
from . import macchina
from .modello import Programma, _PAROLE_SOSPESE
from .registri import (verifica_accumulazione, verifica_blocco, verifica_chiamate, verifica_coda,
                       verifica_coordinate, verifica_firma_pubblica, verifica_lotto, verifica_parole)
from .unita import piano_unita


def testo_immagine(dati, firmata=False):
    """Accetta solo il profilo Mach-O di TALE. Restituisce la sezione senza riempimento."""
    def esigi(condizione):
        if not condizione:
            raise ValueError("Immagine Mach-O incoerente con il profilo di TALE.")

    pagina = 16384
    base = 1 << 32
    esigi(len(dati) >= pagina)
    numero, dimensione = (8, 448) if firmata else (7, 432)
    esigi(unpack_from("<8I", dati) ==
          (0xFEEDFACF, 0x100000C, 0, 2, numero, dimensione, 0x200085, 0))
    posizione = 32

    def comando(tipo, formato):
        nonlocal posizione
        identificatore, ampiezza = unpack_from("<II", dati, posizione)
        esigi(identificatore == tipo and ampiezza == 8 + calcsize(formato))
        campi = unpack_from(formato, dati, posizione + 8)
        posizione += ampiezza
        return campi

    # Le dimensioni dei comandi sono fisse. Nessun campo del file decide
    # la lunghezza di una lettura o il numero di comandi da attraversare.
    segmento = "<16s4Q4I"
    esigi(comando(0x19, segmento) == (b"__PAGEZERO".ljust(16, b"\0"), 0, base, 0, 0, 0, 0, 0, 0))
    testo = comando(0x19, segmento + "16s16sQQ8I")
    sezione, contenitore, indirizzo, quanti, inizio, *attributi = testo[9:]
    esigi(sezione == b"__text".ljust(16, b"\0") and contenitore == b"__TEXT".ljust(16, b"\0"))
    esigi(inizio == pagina and indirizzo == base + inizio and quanti > 0 and quanti % 4 == 0)
    esigi(attributi == [2, 0, 0, 0x400, 0, 0, 0])
    fine = inizio + quanti
    limite = (fine + pagina - 1) // pagina * pagina
    esigi(limite <= len(dati) and not any(dati[fine:limite]))
    esigi(testo[:9] == (contenitore, base, limite, 0, limite, 5, 5, 1, 0))
    coda = comando(0x19, segmento)
    firma = len(dati) - limite
    memoria = max(pagina, (firma + pagina - 1) // pagina * pagina)
    esigi(coda == (b"__LINKEDIT".ljust(16, b"\0"), base + limite, memoria, limite, firma, 1, 1, 0, 0))
    esigi(comando(0xE, "<I20s") == (12, b"/usr/lib/dyld".ljust(20, b"\0")))
    esigi(comando(0xC, "<4I32s") ==
          (24, 0, 65536, 65536, b"/usr/lib/libSystem.B.dylib".ljust(32, b"\0")))
    esigi(comando(0x32, "<4I") == (1, 0xB0000, 0xB0000, 0))
    ingresso, pila = comando(0x80000028, "<QQ")
    esigi(ingresso == inizio and pila == 0)
    if firmata:
        esigi(firma > 0 and comando(0x1D, "<II") == (limite, firma))
    else:
        esigi(firma == 0)
    esigi(posizione == 32 + dimensione and not any(dati[posizione:inizio]))
    return dati[ingresso:fine]


def _meta_diretta(origine, parola):
    """Un salto B o BL usa come PC l'indirizzo della propria istruzione."""
    return origine + (parola & 0x1FFFFFF) - (parola & 0x2000000)


def _richiede_estensione(origine, meta):
    # Togliendo la B aggiunta, un bersaglio in avanti arretra di una
    # parola. Il campo immediato con segno è [-262144, 262143].
    distanza = meta - origine
    return distanza < -262144 or distanza > 262144


def controlla_salti(testo, *, messaggi, parole_chiave=False):
    """Delimita il codice e i testi delle diagnosi a partire dai byte letti."""
    if len(testo) % 4:
        raise ValueError("Istruzione ARM64 incompleta.")
    parole = memoryview(testo).cast("I")
    destinazioni = set()
    interne = set()
    dati = set()
    i = 0
    gestori = []
    while i < len(parole):
        parola = parole[i]
        if parola & 0x7C000000 == 0x14000000:  # B e BL, in parole con segno
            destinazioni.add(_meta_diretta(i, parola))
        elif parola >> 24 == 0x54:  # B.cond
            if parola & 16 or (parola & 15) >= 14:
                raise ValueError("Condizione di salto Mach-O non prevista.")
            destinazioni.add(i + ((parola >> 5) & 0x3FFFF) - ((parola >> 5) & 0x40000))
            if (parola & 0xFFFFFFF0 == 0x54000040 and i + 1 < len(parole)
                    and parole[i + 1] >> 26 == 5):
                destinazione = _meta_diretta(i + 1, parole[i + 1])
                if _richiede_estensione(i, destinazione):
                    # Nessun ingresso laterale alla seconda parola, neppure
                    # da una BL o da un altro ramo esteso.
                    interne.add(i + 1)
        elif parola & 0x9F000000 == 0x10000000 and not parole_chiave:
            # Nel profilo con parole l'unico ADR viene controllato nella
            # scansione. Qui ADR x1 introduce invece un testo in linea.
            # write(2, indirizzo, lunghezza) seguito da exit(65).
            # La lunghezza è l’unico immediato variabile della sequenza.
            if (not messaggi or parola != 0x100000E1 or i < 1 or i + 7 >= len(parole)
                    or parole[i - 1] != 0xD2800040 or parole[i + 1] & 0xFFE0001F != 0xD2800002
                    or tuple(parole[i + 2:i + 7]) != (0xD2800090, 0xD4001001, 0xD2800820,
                                                       0xD2800030, 0xD4001001)):
                raise ValueError("Gestore di errore Mach-O incoerente.")
            lunghezza = (parole[i + 1] >> 5) & 65535
            inizio = i + 7
            fine = inizio + (lunghezza + 3) // 4
            if (fine > len(parole) or not lunghezza or testo[4 * inizio + lunghezza - 1] != 10
                    or any(testo[4 * inizio + lunghezza:4 * fine])):
                raise ValueError("Messaggio Mach-O incoerente.")
            if fine != len(parole) and (fine + 1 >= len(parole) or parole[fine + 1] != 0x100000E1):
                raise ValueError("Diagnosi Mach-O incoerenti: codice estraneo fra i messaggi.")
            dati.update(range(inizio, fine))
            gestori.append(i - 1)
            i = fine
            continue
        i += 1
    if len(gestori) != (4 if messaggi else 0):
        raise ValueError("Numero di diagnosi Mach-O incoerente.")
    if any(meta < 0 or meta >= len(parole) or meta in dati for meta in destinazioni):
        raise ValueError("Salto Mach-O incoerente: la destinazione è fuori dal codice.")
    if not destinazioni.isdisjoint(interne):
        raise ValueError("Salto Mach-O incoerente: la destinazione entra in un salto esteso.")
    return gestori


# Da NZCV al confronto con segno espresso nel sorgente.
_CONDIZIONI = {0: "=", 1: "!=", 10: ">=", 11: "<", 12: ">", 13: "<="}


class _Lettura:
    def __init__(self, testo, inizio, fine, limite, parametri, *, estendi=False):
        self.testo = testo
        # Come nella lettura dei salti, ogni istruzione ARM64 occupa 4 byte.
        self.parole = memoryview(testo).cast("I")
        self.indice = inizio
        self.fine = fine
        self.limite = limite
        self.estendi = estendi
        self.parametri(parametri)
        self.coppie = []
        self.funzioni = {}
        self.occupata = 0
        self.massimo = 0

    def parametri(self, nomi, aggregati=False, *, sospese=False):
        # La ripresa legge anche gli esiti interni, entro le parole della cornice.
        limite = _PAROLE_SOSPESE if sospese and aggregati else 256
        self.esigi(1 <= len(nomi) <= limite and len(set(nomi)) == len(nomi))
        self.estesi = aggregati or len(nomi) > 2
        self.registri = {} if self.estesi else dict(zip(nomi, (19, 21)))
        self.posizioni = {nome: indice for indice, nome in enumerate(nomi)}

    def secondo(self, nodo, *ripristino):
        # Il primo valore occupa 16 byte anche durante le chiamate del secondo.
        self.attendi(0xF81F0FE0)
        self.occupata += 16
        self.massimo = max(self.massimo, self.occupata)
        self.espressione(nodo)
        self.attendi(*ripristino)
        self.occupata -= 16

    def esigi(self, condizione):
        if not condizione:
            raise ValueError(f"Codice nativo incoerente presso l’istruzione {self.indice}.")

    def leggi(self):
        self.esigi(self.indice < self.fine)
        parola = self.parole[self.indice]
        self.indice += 1
        return parola

    def attendi(self, *parole):
        for parola in parole:
            self.esigi(self.indice < self.fine and self.parole[self.indice] == parola)
            self.indice += 1

    def salto(self, condizione=None):
        origine = self.indice
        parola = self.leggi()
        if condizione is None:
            self.esigi(parola >> 26 == 5)  # B
            return _meta_diretta(origine, parola)
        self.esigi(0 <= condizione < 14)
        if parola & 0xFF00001F == 0x54000000 | condizione:
            immediato = parola >> 5
            return origine + (immediato & 0x3FFFF) - (immediato & 0x40000)
        # Con la condizione complementare si riprende a PC+8. Nel caso
        # vero si esegue B dal secondo PC, senza scrivere x30 o NZCV.
        self.esigi(self.estendi and parola == 0x54000040 | (condizione ^ 1))
        seconda = self.leggi()
        self.esigi(seconda >> 26 == 5)
        meta = _meta_diretta(origine + 1, seconda)
        self.esigi(_richiede_estensione(origine, meta))
        return meta

    def collegamento(self, ingresso):
        # BL modifica x30. La continuazione è la parola immediatamente successiva.
        origine = self.indice
        parola = self.leggi()
        self.esigi(parola >> 26 == 0b100101)
        distanza = (parola & 0x3FFFFFF) - (1 << 26)
        self.esigi(origine + distanza == ingresso)

    def ingressi(self, uscite=0, *, catena=False):
        # La prima lettura parte da argv oppure da stdin. I due percorsi
        # devono convergere sullo stesso riconoscitore di segno e cifre.
        quanti = len(self.posizioni)
        due = quanti == 2 and not uscite
        self.attendi(0xD10003FF | self.spazio << 10, 0xD2800014)
        if uscite:
            self.numero_in(21, quanti)
            self.attendi(0xD2800016, 0x910083F7)
        elif due:
            self.attendi(0xD2800015, 0xD2800016)
        if catena:
            self.attendi(0xF1000417)
            prepara = self.salto(0)
            self.attendi(0x91002036)
            self.argomento = self.indice
            self.attendi(0xF84086D4, 0xF10006F7)
        else:
            self.attendi(0xF100041F)
            prepara = self.salto(0)
            self.attendi(0xF100001F | (quanti + 1) << 10)
            errore = self.salto(1)
            if uscite:
                self.attendi(0x91002036)
                argomento = self.indice
                self.attendi(0xF84086D4)
            else:
                self.attendi(0xF9400434)
            if due:
                self.attendi(0xF9400836)
        self.esigi(self.indice == prepara)
        if catena:
            self.prepara = prepara
            self.attendi(0xD280001A)
        # Azzera valore, segno e conteggio. Carica 10 e il prefisso limite.
        self.attendi(0xD280000A, 0xD2800004, 0xD2800005, 0xD2800146,
                     0xD2999987, 0xF2B99987, 0xF2D99987, 0xF2E19987)
        lettura = self.indice
        self.attendi(0xF100029F)
        riga = self.salto(0)
        self.attendi(0x38401688, 0xF100011F)
        fine = self.salto(0)
        carattere = self.salto()
        self.esigi(self.indice == riga)
        self.attendi(0xD2800000, 0x910003E1, 0xD2800022, 0xD2800070, 0xD4001001)
        if catena:
            errore = self.salto(2)
        else:
            self.esigi(self.salto(2) == errore)
        self.attendi(0xF100001F)
        self.esigi(self.salto(0) == fine)
        self.attendi(0x394003E8, 0xF100291F)
        self.esigi(self.salto(0) == fine)
        if catena:
            self.attendi(0xF100811F)
            self.esigi(self.salto(1) == carattere)
            self.attendi(0xD280003A)
            self.esigi(self.salto() == fine)
        elif due or uscite:
            self.attendi(0xF100811F)
            self.esigi(self.salto(1) == carattere)
            self.attendi(0xF10006BF if uscite else 0xF10002BF)
            self.esigi(self.salto(0 if uscite else 1) == errore)
            self.esigi(self.salto() == fine)
        self.esigi(self.indice == carattere)
        self.attendi(0xF100B51F)
        cifra = self.salto(1)
        self.attendi(0xAB05009F)
        self.esigi(self.salto(1) == errore)
        self.attendi(0xD2800024)
        self.esigi(self.salto() == lettura)
        self.esigi(self.indice == cifra)
        # Sulla soglia di 2⁶³ si confronta anche l’ultima cifra col limite.
        self.attendi(0xD100C108, 0xF100251F)
        self.esigi(self.salto(8) == errore)
        self.attendi(0xEB07015F)
        self.esigi(self.salto(8) == errore)
        accumula = self.salto(3)
        self.attendi(0x91001C89, 0xEB09011F)
        self.esigi(self.salto(8) == errore)
        self.esigi(self.indice == accumula)
        self.attendi(0x9B06214A, 0xD2800025)
        self.esigi(self.salto() == lettura)
        self.esigi(self.indice == fine)
        self.attendi(0xF10000BF)
        self.esigi(self.salto(0) == errore)
        self.attendi(0xF100009F, 0xDA8A054A)
        if catena:
            return errore
        if uscite:
            # Il cursore salva esattamente un valore per iterazione.
            self.attendi(0xF80086EA, 0xF10006B5)
            pronto = self.salto(0)
            self.attendi(0xF10002DF)
            self.esigi(self.salto(1) == argomento)
            self.esigi(self.salto() == prepara)
            self.esigi(self.indice == pronto)
            self.attendi(0x910083F4)
            return errore
        if due:
            self.attendi(0xF10002BF)
            secondo = self.salto(1)
        self.attendi(0xAA0A03F3)
        if due:
            self.attendi(0xD2800035, 0xAA1603F4)
            self.esigi(self.salto() == prepara)
            self.esigi(self.indice == secondo)
            self.attendi(0xAA0A03F5)
        return errore

    def stampa(self, ripeti, uscite=0, posizione=0):
        if uscite:
            self.numero_in(21, uscite)
            self.attendi(0x910003F7 | posizione << 10)
            componente = self.indice
            self.attendi(0xF84086E0)
        self.attendi(0x91007FE1, 0xD2800022, 0xD2800143)
        if uscite:
            # Se restano elementi, termina con uno spazio. L'ultimo usa LF.
            self.attendi(0xD2800407, 0xF10006B5, 0x9A870067, 0x39000027)
        else:
            self.attendi(0x39000023)
        self.attendi(0xF100001F, 0x9A9FA7E4, 0xDA80A400)
        decimale = self.indice
        self.attendi(0x9AC30805, 0x9B0380A6, 0x9100C0C6, 0x381FFC26,
                     0x91000442, 0xAA0503E0, 0xF100001F)
        self.esigi(self.salto(1) == decimale)
        self.attendi(0xF100009F)
        stampa = self.salto(0)
        self.attendi(0xD28005A6, 0x381FFC26, 0x91000442)
        self.esigi(self.indice == stampa)
        self.attendi(0xD2800020, 0xD2800090, 0xD4001001)
        errore = self.salto(2)
        self.attendi(0xEB02001F)
        self.esigi(self.salto(1) == errore)
        if uscite:
            self.attendi(0xF10002BF)
            self.esigi(self.salto(1) == componente)
        if ripeti:
            self.attendi(0x910003FF | self.spazio << 10, 0xD2800020)
            self.esigi(self.salto() == 0)
        else:
            self.attendi(0xD2800000, 0xD2800030, 0xD4001001)
        return errore

    def trasferimento(self, fase, errore):
        # read/write: dopo un trasferimento parziale si riparte dalla stessa
        # operazione. Solo il conteggio distingue EOF pulito e richiesta troncata.
        origine = self.indice
        scrive = fase == "scrittura"
        self.attendi(0xD2800020 if scrive else 0xD2800000, 0xAA1403E1, 0xAA1603E2,
                     0xD2800090 if scrive else 0xD2800070, 0xD4001001)
        self.esigi(self.salto(2) == errore)
        self.attendi(0xF100001F)
        termine = None
        if fase == "conteggio":
            avanza = self.salto(1)
            self.attendi(0xF10012DF)
            termine = self.salto(0)
            self.esigi(self.salto() == errore)
            self.esigi(self.indice == avanza)
        else:
            self.esigi(self.salto(0) == errore)
        self.attendi(0x8B000294, 0xEB0002D6)
        self.esigi(self.salto(1) == origine)
        return termine

    def lotto(self, ingresso, errore, richiesta, uscite):
        self.attendi(0xF10002FF)
        self.esigi(self.salto(0) == richiesta)
        quanti = len(self.posizioni)
        if uscite:
            self.attendi(0xD2800018, 0xF2A00218, 0xEB1802FF)
            self.esigi(self.salto(8) == errore)
        blocco = self.indice
        # In 16 KiB le righe composte sono separate dai loro risultati.
        # Per gli scalari x26 può sovrascrivere una coppia già letta.
        capacita = 16384 // (8 * quanti + 8 * uscite) if uscite else 1024
        self.attendi(0xD2800018 | capacita << 5, 0xEB1802FF, 0x9A9832F8,
                     0xCB1802F7, 0x910003F4)
        if uscite:
            self.attendi(0xD2800016 | (8 * quanti) << 5, 0x9B167F16)
        else:
            self.attendi(0xD37CEF16)
        self.trasferimento("lettura", errore)
        self.attendi(0x910003F9, 0xAA1403FA if uscite else 0x910003FA, 0xAA1803FB)
        coppia = self.indice
        self.attendi(0xAA1903F4 if uscite else 0xA8C15733)
        if len(self.registri) == 1:
            self.attendi(0xF10002BF)
            self.esigi(self.salto(1) == errore)
        self.collegamento(ingresso)
        if uscite:
            self.attendi(0x91000339 | (8 * quanti) << 10, 0x9100035A | (8 * uscite) << 10)
        else:
            self.attendi(0xF8008740)
        self.attendi(0xF100077B)
        self.esigi(self.salto(1) == coppia)
        if uscite:
            self.attendi(0xD2800016 | (8 * uscite) << 5, 0x9B167F16, 0xCB160354)
        else:
            self.attendi(0x910003F4, 0xD37DF316)
        self.trasferimento("scrittura", errore)
        self.attendi(0xF10002FF)
        self.esigi(self.salto(1) == blocco)
        self.esigi(self.salto() == richiesta)

    def tabella_parole(self, parole):
        # Ricava l'unico arco entrante di ogni prefisso dalla sua grafia.
        # Tutte le altre celle, incluse le righe inutilizzate, devono dare zero.
        prefissi = {nome[:i] for nome in parole for i in range(1, len(nome))}
        nomi = [*parole, *sorted(prefissi.difference(parole))]
        self.esigi(1 <= len(parole) <= 63 and len(nomi) <= 254)
        stati = {nome: i for i, nome in enumerate(nomi, 1)}
        stati[""] = 255
        tabella = self.testo[4 * self.fine:]
        self.esigi(len(tabella) == 65536 and tabella.count(0) == 65536 - len(nomi))
        for nome in nomi:
            self.esigi(tabella[256 * stati[nome[:-1]] + ord(nome[-1])] == stati[nome])

    def coordinate(self, ciclo):
        # Le richieste fino a 262144 mantengono il protocollo ordinario.
        self.attendi(0xB94003E2, 0xF141005F)  # LDR w2,[sp] e CMP x2,#64,LSL #12
        esci = self.salto(9)
        self.attendi(0xA940D7F3, 0xEB0302DF)  # LDP x19,x21,[sp,#8] e CMP x22,x3
        passo = self.salto(0)
        # Se x22 è avanzato si depositano gli indici a base zero dell'unità.
        self.attendi(0xD1000662, 0xD10006A3, 0xAA034042, 0xB80046C2)
        if ciclo.parole:
            # Soltanto un decimale o un superamento (x1 <= 1) con segno
            # iniziale consuma un secondo campo. Il segno isolato non basta.
            self.attendi(0xF100043F)  # CMP x1,1
            self.esigi(self.salto(8) == passo)
            self.attendi(0xF100AF7F)  # CMP x27,'+'
            cifra = self.salto(0)
            self.attendi(0xF100B77F)  # CMP x27,'-'
            self.esigi(self.salto(1) == passo)
            self.esigi(self.indice == cifra)
            self.attendi(0x91000683, 0xEB03035F)  # ADD x3,x20,1 e CMP x26,x3
            self.esigi(self.salto(9) == passo)
            self.attendi(0x11404042, 0xB80046C2)  # ADD w2,w2,#16,LSL #12 e STR w2,[x22],4
        self.esigi(self.indice == passo)
        self.attendi(0x38746B38)  # LDRB w24,[x25,x20]
        # Le due espressioni ricevono un solo contatore ciascuna. Le coppie
        # dirette hanno un proprio piano perché qui x19 e x21 cambiano ruolo.
        registri, coppie = self.registri, self.coppie
        self.campi_coordinate = []
        self.esigi(len(ciclo.coordinate) == 2)
        for nome, registro, nodo in zip(("riga", "colonna"), (19, 21), ciclo.coordinate):
            self.registri = {nome: registro, "byte": 24}
            self.coppie = []
            inizio = self.indice
            self.espressione(nodo)
            self.esigi(self.occupata == 0)
            self.campi_coordinate.append((self.registri, self.coppie, self.indice - inizio))
            self.attendi(0xAA0003E0 | registro)  # MOV contatore,x0
        self.registri, self.coppie = registri, coppie
        self.attendi(0x91000694, 0xEB1A029F)  # ADD x20,x20,1 e CMP x20,x26
        self.esigi(self.salto(3) == passo)
        self.attendi(0xA900D7F3)
        self.esigi(self.indice == esci)

    def scansione(self, ingresso, errore, richiesta, ciclo):
        # I due protocolli condividono la risposta. Solo la selezione di
        # un registro entra dalla BL pubblica. Il resto segue l’albero TALE.
        self.esigi(ciclo is not None)
        con_vista = ciclo.accetta is not None
        self.attendi(0xD2800018, 0xF2A00038, 0xEB1802FF)
        if con_vista:
            normale = self.salto(9)  # LS: richiesta diretta fino a 65536 byte.
            self.attendi(0xCB1802F7, 0xEB1802FF)
            oltre_documento = self.salto(8)
            self.attendi(0xD280001A)
            carica = self.salto()
            self.esigi(self.indice == oltre_documento)
            self.attendi(0xCB1802FA, 0xEB18035F)
            vista = self.salto(9)
            self.attendi(0xCB180357, 0xEB1802FF)
            if ciclo.coordinate:
                senza_coordinate = self.salto(9)
                self.attendi(0xCB1802F7, 0xEB1802FF)
            self.esigi(self.salto(8) == errore)
            self.esigi(self.indice == carica)
            if ciclo.coordinate:
                self.esigi(senza_coordinate == carica)
            # La lunghezza salvata diventa disponibile alla fine del trasferimento.
            self.attendi(0x910083F4, 0xAA1703F6)
            self.trasferimento("sorgente", errore)
            self.attendi(0xF9000FF7, 0xF100035F)
            self.esigi(self.salto(0) == richiesta)
            # x22 scorre la risposta dopo la vista e l'intestazione di 4 byte.
            self.attendi(0xD2800014, 0x910083F9, 0x91404336, 0x910012D6)
            if ciclo.coordinate:
                self.attendi(0xD2800022, 0xA9008BE2)  # STP x2,x2,[sp,#8] : (1,1)
            dal_documento = self.salto()
            self.esigi(self.indice == vista)
            self.attendi(0xD100075A, 0xF9400FF7, 0xEB17035F)
            self.esigi(self.salto(2) == errore)  # HS: vista vuota o oltre la fine.
            self.attendi(0xAA1A03F4, 0x910083F9)  # x20 è la base, x25 l'origine.
            dalla_vista = self.salto()
            self.esigi(self.indice == normale)
            self.attendi(0xF9000FFF, 0x910083F4)
        else:
            self.esigi(self.salto(8) == errore)
            self.attendi(0x910003F4)
        self.attendi(0xD2800216, 0xF10002FF, 0x9A9702D6)
        self.trasferimento("lettura", errore)
        if con_vista:
            self.attendi(0x910083F9, 0xD2800014)
        else:
            self.attendi(0x910003F9)
        self.attendi(0xF10002FF)
        iniziale = self.salto(1)
        if con_vista:
            self.esigi(dal_documento == dalla_vista == iniziale)
        self.attendi(0xA9405733, 0xF100027F)
        self.esigi(self.salto(13) == errore)
        self.collegamento(ingresso)
        if con_vista:
            self.attendi(0xD280001A)  # La selezione non consuma byte.
        self.attendi(0xD2800001)
        invia = self.salto()
        self.esigi(self.indice == iniziale)
        self.registri = {"lunghezza": 23, "primo": 27, "direzione": 24,
                         "prefisso": 19, "indice": 26, "byte": 21}
        self.inizio_ciclo = self.indice
        if con_vista:
            self.registri["base"] = 20
            self.attendi(0x38746B3B)  # LDRB w27, [x25, x20]
        else:
            self.attendi(0x3940033B)
        self.espressione(ciclo.direzione)
        self.attendi(0xAA0003F8)
        if ciclo.parole:
            self.tabella_parole(ciclo.parole)
            self.attendi(0xD2801FFC)  # MOVZ x28, 255 dopo il ritorno pubblico
        self.espressione(ciclo.inizio)
        self.attendi(0xAA0003FA)
        self.espressione(ciclo.iniziale)
        self.attendi(0xAA0003F3)
        prova = self.indice
        self.espressione(ciclo.guardia)
        self.attendi(0xF100001F)
        fine = self.salto(0)
        self.attendi(0x387A6B35)
        if con_vista:
            # Un byte rifiutato raggiunge la stessa uscita senza avanzare x26.
            self.espressione(ciclo.accetta)
            self.attendi(0xF100001F)
            self.esigi(self.salto(0) == fine)
        if ciclo.parole:
            # Il byte rifiutato ha già saltato il cambio di stato.
            # ADR punta alla tabella con una distanza positiva in parole.
            self.esigi(0 < self.fine - self.indice < (1 << 18))
            self.attendi(0x10000002 | (self.fine - self.indice) << 5)
            self.attendi(0x8B1C2042, 0x3875685C)  # ADD x2,x2,x28,LSL #8 e LDRB w28,[x2,x21]
        self.espressione(ciclo.passo)
        self.attendi(0xAA0003F3, 0x9100075A)
        self.esigi(self.salto() == prova)
        self.esigi(self.indice == fine)
        self.espressione(ciclo.stato)
        self.attendi(0xAA0003F5 if con_vista else 0xAA0003F6)
        self.espressione(ciclo.valore)
        self.attendi(0xAA1503E1 if con_vista else 0xAA1603E1)
        if con_vista:
            self.attendi(0xF10002DF)
            singola = self.salto(0)
            if ciclo.coordinate:
                self.attendi(0xAA1603E3)  # x3 conserva il cursore prima dell'eventuale record
            # Un rifiuto immediato avanza di un byte senza produrre intervalli.
            self.attendi(0xEB14035F)
            self.esigi(self.salto(3) == errore)
            avanza_byte = self.salto(0)
            self.attendi(0xEB17035F)
            self.esigi(self.salto(8) == errore)
            if ciclo.parole:
                # Lo stato 4 premette il codice del segno agli estremi.
                # Il salto riusa soltanto il deposito dell'intervallo.
                self.attendi(0xF100103F)  # CMP x1,4
                prova_superamento = self.salto(1)
                self.attendi(0xD29FFFE2, 0x33103C02, 0xB80046C2)  # BFI w2,w0,#16,#16
                estremi_segno = self.salto()
                self.esigi(self.indice == prova_superamento)
                # Lo stato 1 distingue il superamento (65535,1) dalla costante (65535,0).
                self.attendi(0xF100043F)  # CMP x1,1
                non_segno = self.salto(1)
                self.attendi(0xD29FFFE2, 0xF2A00022, 0xB80046C2)
                estremi_superamento = self.salto()
                self.esigi(self.indice == non_segno)
                self.attendi(0xF1000C3F)
                ordinario = self.salto(1)
                self.attendi(0xF100039F | len(ciclo.parole) << 10)
                self.esigi(self.salto(8) == ordinario)
                self.attendi(0xF100039F)
                self.esigi(self.salto(0) == ordinario)
                self.attendi(0xD29FF802, 0xEB02029F)  # x20 >= 65472
                coda = self.salto(2)
                self.attendi(0x2A3C03E2, 0x33103E82)  # MVN w2,w28 e BFI w2,w20,#16,#16
                invia_parola = self.salto()
                self.esigi(self.indice == coda)
                self.attendi(0xD29FFFE2, 0xCB140042, 0x8B021B82, 0x91000442, 0x53103C42, 0x32003C42)
                self.esigi(self.indice == invia_parola)
                self.attendi(0xB80046C2)
                dopo_parola = self.salto()
                self.esigi(self.indice == ordinario)
            # Lo stato 3 scrive soltanto gli estremi inclusivi. Lo stato 0
            # li precede con 65535 e li segue con l'intero a 64 bit.
            self.attendi(0xF1000C3F)
            intervallo = self.salto(0)
            self.attendi(0xF100003F)
            prosegui = self.salto(1)
            self.attendi(0xD29FFFE2, 0xB80046C2)
            self.esigi(self.indice == intervallo)
            if ciclo.parole:
                self.esigi(estremi_segno == estremi_superamento == intervallo)
            self.attendi(0xD1000742, 0xAA024282, 0xB80046C2)
            # Con i segni solo lo stato zero ha un valore a 64 bit da inviare.
            if ciclo.parole:
                self.attendi(0xF100003F)
                self.esigi(self.salto(1) == prosegui)
            else:
                self.attendi(0xF1000C3F)
                self.esigi(self.salto(0) == prosegui)
            self.attendi(0xF80086C0)
            self.esigi(self.salto() == prosegui)
            self.esigi(self.indice == avanza_byte)
            self.attendi(0x9100075A)
            self.esigi(self.indice == prosegui)
            if ciclo.parole:
                self.esigi(dopo_parola == prosegui)
            if ciclo.coordinate:
                self.coordinate(ciclo)
            self.attendi(0xAA1A03F4, 0xEB17029F)
            self.esigi(self.salto(3) == iniziale)
            if ciclo.coordinate:
                self.attendi(0xB94003E2, 0xF141005F)
                senza_coda = self.salto(9)
                self.attendi(0x288156D3)  # STP w19,w21,[x22],#8 conserva anche 65537
                self.esigi(self.indice == senza_coda)
            # Il conteggio esclude i propri quattro byte. La scrittura li include.
            self.attendi(0x91404334, 0xCB1402D6, 0xD10012D6, 0xB9000296, 0x910012D6)
            tabella = self.salto()
            self.esigi(self.indice == singola)
        self.fine_ciclo = self.indice
        self.esigi(self.occupata == 0)
        self.esigi(self.indice == invia)
        self.attendi(0xA90007E0)
        if con_vista:
            self.attendi(0xF9000BFA)  # STR x26, [sp, #16]
        self.attendi(0x910003F4, 0xD2800316 if con_vista else 0xD2800216)
        if con_vista:
            self.esigi(self.indice == tabella)
        self.trasferimento("scrittura", errore)
        self.esigi(self.salto() == richiesta)

    def persistente(self, avvio, rifiuto, ciclo, scansione, ingresso, uscite, *, nastro=False):
        # Nessun ingresso laterale al corpo. Ogni BL del ciclo raggiunge
        # il salvataggio di x30 in x28 e ogni uscita normale passa da RET x28.
        self.attendi(0xD65F0380)  # RET x28
        self.esigi(self.indice == ciclo)
        self.attendi(0xD14043FF if avvio else 0xD14013FF)
        if nastro:
            self.attendi(0xD15003FF)
        if avvio and scansione is not None and scansione.accetta is not None:
            # Al massimo 16 o 20 byte per passo esterno, oltre alla vista.
            # I 48 byte coprono i controlli, il conteggio e l'eventuale coda.
            self.attendi(0xD14503FF if scansione.coordinate else 0xD14403FF, 0xD100C3FF, 0xF9000FFF)
        richiesta = self.indice
        self.attendi(0x910003F4, 0xD2800096)
        termine = self.trasferimento("conteggio", self.limite)
        self.attendi(0xB94003F7)
        if nastro:
            from .riscontro_nastro import riscontra_nastro
            riscontra_nastro(self, ingresso, self.limite, richiesta, uscite)
        elif avvio:
            self.scansione(ingresso, self.limite, richiesta, scansione)
        else:
            self.lotto(ingresso, self.limite, richiesta, uscite)
        self.esigi(self.indice == termine)
        self.attendi(0xD2800000)
        esci = self.salto()
        self.esigi(self.indice == rifiuto)
        self.esigi(self.salto() == self.limite)
        self.esigi(self.indice == self.limite)
        self.attendi(0xD2800820)
        self.esigi(self.indice == esci)
        self.attendi(0xD2800030, 0xD4001001)
        self.esigi(self.indice == self.fine)

    def numero_in(self, registro, valore):
        self.esigi(1 <= valore <= 256)
        self.attendi(0xD2800000 | valore << 5 | registro)

    def numero(self, atteso):
        prima = self.leggi()
        self.esigi(prima & 0xFFE0001F == 0xD2800000)  # MOVZ x0
        valore = (prima >> 5) & 65535
        while self.indice < self.fine:
            parola, = unpack_from("<I", self.testo, self.indice * 4)
            if parola & 0xFF80001F != 0xF2800000:  # MOVK x0
                break
            self.indice += 1
            posizione = 16 * ((parola >> 21) & 3)
            parte = (parola >> 5) & 65535
            valore = (valore & ~(65535 << posizione)) | (parte << posizione)
        self.esigi(valore == atteso % (1 << 64))

    def registro(self, nodo):
        self.esigi(nodo.op == "nome" and nodo.valore in self.registri)
        return self.registri[nodo.valore]

    def diretto(self, nodo):
        return (not self.estesi and nodo.op in _CONDIZIONI.values()
                and all(a.op == "nome" for a in nodo.argomenti))

    def confronto(self, nodo):
        # CMP tra registri a 64 bit, senza spostamento, risultato scartato.
        parola = self.leggi()
        self.esigi(parola & 0xFFE0FC1F == 0xEB00001F)
        sinistro, destro = nodo.argomenti
        self.esigi((parola >> 5) & 31 == self.registro(sinistro))
        self.esigi((parola >> 16) & 31 == self.registro(destro))

    def condizione(self, op, selezione=None):
        parola = self.leggi()
        codice = (parola >> 12) & 15
        if selezione is None:
            # CSET è CSINC x0, xzr, xzr con la condizione inversa.
            self.esigi(parola & 0xFFFF0FFF == 0x9A9F07E0)
            codice ^= 1
        else:
            # CSEL x0 prende il primo registro se il confronto è vero.
            self.esigi(parola & 0xFFE00C1F == 0x9A800000)
            vero, falso = selezione
            self.esigi((parola >> 5) & 31 == self.registro(vero))
            self.esigi((parola >> 16) & 31 == self.registro(falso))
        self.esigi(_CONDIZIONI.get(codice) == op)

    def privata(self, funzione):
        # La funzione diventa raggiungibile soltanto dopo la verifica del RET.
        ingresso = self.indice
        self.parametri(funzione.parametri)
        self.attendi(0xA9BF7BFD, 0x910003FD)  # salva cornice e indirizzo di ritorno
        if self.estesi:
            self.attendi(0xA9BF53F3, 0xAA0003F4)  # conserva x19 e x20, riceve la base in x0
        else:
            self.attendi(0xA9BF57F3, 0xAA0003F3)  # salva i registri e assegna x19
        if len(self.registri) == 2:
            self.attendi(0xAA0103F5)
        terzo = funzione.accumulazione is not None and len(funzione.parametri) == 2
        if terzo:
            self.attendi(0xA9BF7FF6)  # salva x22, xzr prima di inizializzare l'accumulatore
        corpo = self.indice
        cornice = 48 if terzo else 32
        self.occupata = self.massimo = cornice
        self.corpo(funzione)
        fine = self.indice
        self.esigi(self.occupata == cornice)
        if terzo:
            self.attendi(0xA8C17FF6)
        self.attendi(0xA8C153F3 if self.estesi else 0xA8C157F3, 0xA8C17BFD, 0xD65F03C0)
        self.funzioni[funzione.nome] = (ingresso, len(funzione.parametri), self.massimo)
        self.occupata = self.massimo = 0
        return corpo, fine

    def accumulazione(self, funzione):
        # Confronta il piano con la sorgente anche quando i byte concordano
        # con il piano. I termini restano gli stessi nei due alberi.
        piano = funzione.accumulazione
        self.esigi(funzione.misura is not None and piano.iniziale in (0, 1))
        self.esigi(piano.parametri == (*funzione.parametri, "accumulato$"))

        def ramo(prima, dopo):
            if prima.op == "se":
                self.esigi(dopo.op == "se" and len(dopo.argomenti) == 3)
                self.esigi(prima.argomenti[0] == dopo.argomenti[0])
                for origine, nuovo in zip(prima.argomenti[1:], dopo.argomenti[1:]):
                    ramo(origine, nuovo)
                return
            if dopo.op == "chiamata":
                self.esigi(dopo.valore == funzione.nome and prima.op in ("+", "-", "*"))
                self.esigi(piano.iniziale == int(prima.op == "*"))
                a, b = prima.argomenti
                if a.op != "chiamata":
                    self.esigi(prima.op != "-")
                    a, b = b, a
                self.esigi(a.op == "chiamata" and a.valore == funzione.nome)
                self.esigi(a.argomenti == dopo.argomenti[:-1])
                operazione, termine, calcolo = prima.op, b, dopo.argomenti[-1]
            else:
                operazione = "*" if piano.iniziale else "+"
                termine, calcolo = prima, dopo
            self.esigi(calcolo.op == operazione and len(calcolo.argomenti) == 2)
            sinistro, destro = calcolo.argomenti
            self.esigi(sinistro.op == "nome" and sinistro.valore == "accumulato$" and destro == termine)

        ramo(funzione.corpo, piano.corpo)
        registro = 21 if len(funzione.parametri) == 1 else 22
        self.registri["accumulato$"] = registro
        self.attendi(0xD2800000 | piano.iniziale << 5 | registro)
        return piano.corpo

    def corpo(self, funzione):
        # La ripresa esclude sia le riserve della funzione privata sia
        # il controllo del requisito pubblico. SP deve coincidere a ogni giro.
        coda = None
        corpo = funzione.corpo
        if funzione.accumulazione is not None:
            corpo = self.accumulazione(funzione)
        if funzione.misura is not None:
            self.esigi(not self.estesi and not funzione.componenti)
            coda = (funzione.nome, self.indice, self.occupata)
        self.espressione(corpo, coda=coda)

    def chiamata(self, nodo, coda):
        ricorre = coda is not None and nodo.valore == coda[0]
        if ricorre:
            quanti = len(self.registri)
        else:
            self.esigi(nodo.valore in self.funzioni)
            ingresso, quanti, consumo = self.funzioni[nodo.valore]
        self.esigi(len(nodo.argomenti) == quanti)
        if ricorre and quanti == 3:
            # Il terzo valore può chiamare funzioni che distruggono x0 e x1.
            # Le due celle temporanee devono sparire prima della ripresa.
            self.espressione(nodo.argomenti[0])
            self.attendi(0xF81F0FE0)
            self.occupata += 16
            self.massimo = max(self.massimo, self.occupata)
            self.espressione(nodo.argomenti[1])
            self.secondo(nodo.argomenti[2], 0xAA0003E2, 0xF84107E1, 0xF84107E0)
            self.occupata -= 16
            self.attendi(0xAA0003F3, 0xAA0103F5, 0xAA0203F6)
            self.esigi(self.occupata == coda[2] and self.salto() == coda[1])
            return
        if quanti > 2:
            # Un'area separata e allineata conserva gli argomenti fino al RET.
            byte = 16 * ((quanti + 1) // 2)
            self.attendi(0xD10003FF | byte << 10)
            self.occupata += byte
            for indice, argomento in enumerate(nodo.argomenti):
                self.espressione(argomento)
                self.attendi(0xF90003E0 | indice << 10)
            self.attendi(0x910003E0)
            self.collegamento(ingresso)
            self.massimo = max(self.massimo, self.occupata + consumo)
            self.attendi(0x910003FF | byte << 10)
            self.occupata -= byte
            return
        self.espressione(nodo.argomenti[0])
        if quanti == 2 and not self.estesi and all(arg.op == "nome" for arg in nodo.argomenti):
            secondo = self.registro(nodo.argomenti[1])
            self.attendi(0xAA0003E1 | secondo << 16)
        elif quanti == 2:
            self.secondo(nodo.argomenti[1], 0xAA0003E1, 0xF84107E0)
        if ricorre:
            # Entrambi i nuovi valori sono disponibili prima di toccare
            # i vecchi parametri. B, a differenza di BL, lascia intatto x30.
            self.attendi(0xAA0003F3)
            if quanti == 2:
                self.attendi(0xAA0103F5)
            self.esigi(self.occupata == coda[2] and self.salto() == coda[1])
            return
        self.collegamento(ingresso)
        # I due rami di una scelta e le chiamate successive si escludono
        # sulla pila. Si somma soltanto ciò che è vivo all’istruzione BL.
        self.massimo = max(self.massimo, self.occupata + consumo)

    def espressione(self, nodo, *, coda=None):
        op = nodo.op
        figli = nodo.argomenti
        if op == "numero":
            self.numero(nodo.valore)
            return
        if op == "nome":
            if self.estesi:
                self.esigi(nodo.valore in self.posizioni)
                parola = self.posizioni[nodo.valore]
                if parola < 4096:
                    self.attendi(0xF9400280 | parola << 10)
                else:
                    self.numero(8 * parola)
                    self.attendi(0xF8606A80)  # LDR x0, [x20, x0]
            else:
                self.attendi(0xAA0003E0 | self.registro(nodo) << 16)
            return
        if op == "chiamata":
            self.chiamata(nodo, coda)
            return
        if op == "*" and not self.estesi and all(figlio.op == "nome" for figlio in figli):
            # Rileggi separatamente entrambi i fattori di ciascuna metà.
            for codice in (0x9B407C02, 0x9B007C00):
                parola = self.leggi()
                self.esigi(parola & 0xFFE0FC1F == codice)
                self.esigi((parola >> 5) & 31 == self.registro(figli[0]))
                self.esigi((parola >> 16) & 31 == self.registro(figli[1]))
            self.attendi(0xEB80FC5F)
            self.esigi(self.salto(1) == self.limite)
            return

        scelta = op == "se" and self.diretto(figli[0]) and all(a.op == "nome" for a in figli[1:])
        if scelta or self.diretto(nodo):
            inizio = self.indice
            confronto = figli[0] if scelta else nodo
            self.confronto(confronto)
            self.condizione(confronto.op, figli[1:] if scelta else None)
            parole = unpack_from("<II", self.testo, inizio * 4)
            self.coppie.append((inizio, nodo, *parole))
            return

        self.espressione(figli[0])
        if op == "neg":
            self.attendi(0xEB0003E0)
            self.esigi(self.salto(6) == self.limite)
        elif op == "non":
            self.attendi(0xD2400000)
        elif op in ("se", "e", "o"):
            self.attendi(0xF100001F)  # confronto con zero
            destinazione = self.salto(1 if op == "o" else 0)
            self.espressione(figli[1], coda=coda if op == "se" else None)
            if op == "se":
                fine = self.salto()
                self.esigi(self.indice == destinazione)
                self.espressione(figli[2], coda=coda)
                destinazione = fine
            self.esigi(self.indice == destinazione)
        else:
            # La pila custodisce il sinistro. Dopo il caricamento il sinistro
            # è in x1, il destro in x0. Anche la sottrazione segue quest'ordine.
            self.secondo(figli[1], 0xF84107E1)
            if op in ("+", "-"):
                self.attendi(0xAB000020 if op == "+" else 0xEB000020)
                self.esigi(self.salto(6) == self.limite)
            elif op == "*":
                self.attendi(0x9B407C22, 0x9B007C20, 0xEB80FC5F)
                self.esigi(self.salto(1) == self.limite)
            else:
                self.attendi(0xEB00003F)
                self.condizione(op)


def controlla(testo: bytes, programma: Programma, inizio: int, fine: int,
              rifiuto: int, limite: int, *, profilo="decimale"):
    """Gli indirizzi sono indici di parole a partire dall'inizio di __text."""
    persistente = profilo in ("lotto", "avvio", "nastro")
    parole = profilo == "avvio" and programma.ciclo is not None and bool(programma.ciclo.parole)
    # La coda in sola lettura non contiene istruzioni e nessun salto può
    # raggiungerla. L'indice di fine resta indipendente dal generatore.
    codice = testo[:-65536] if parole else testo
    if not 0 <= inizio < fine < rifiuto < limite < len(codice) // 4:
        raise ValueError("Estremi del codice nativo incoerenti.")
    gestori = controlla_salti(codice, messaggi=not persistente, parole_chiave=parole)
    lettura = _Lettura(testo, 0, fine, limite, programma.parametri)
    if persistente:
        ciclo = lettura.salto()
        ingresso_pubblico = lettura.indice
        lettura.attendi(0xAA1E03FC)  # salva in x28 la continuazione della chiamata esterna
        lettura.esigi(lettura.salto() == inizio)
    else:
        lettura.esigi(profilo in ("decimale", "ripeti"))
    uscite = 1 + len(programma.componenti) if programma.aggregati else 0
    posizione = 0
    lettura.spazio = 32
    if uscite:
        lettura.esigi(profilo != "avvio" and uscite <= 128)
        # 32 byte di testo, poi ingressi e risultati in due aree distinte.
        posizione = 32 + 16 * ((len(programma.parametri) + 1) // 2)
        lettura.spazio = posizione + 16 * ((uscite + 1) // 2)
    else:
        lettura.esigi(len(programma.parametri) <= 2 and not programma.componenti)
    ingresso = lettura.ingressi(uscite)
    lettura.esigi(lettura.indice == inizio)
    blocchi = []
    if programma.funzioni:
        pubblica = lettura.salto()
        for funzione in programma.funzioni:
            corpo, termine = lettura.privata(funzione)
            blocchi.append((funzione, lettura.coppie, corpo, termine))
            lettura.coppie = []
        lettura.esigi(lettura.indice == pubblica)
    lettura.parametri(programma.parametri, programma.aggregati)
    lettura.espressione(programma.richiede)
    lettura.attendi(0xF100001F)
    lettura.esigi(lettura.salto(0) == rifiuto)
    inizio_corpo = lettura.indice
    lettura.esigi(not uscite or programma.misura is None)
    for indice, risultato in enumerate((programma.corpo, *programma.componenti)):
        if uscite:
            lettura.espressione(risultato)
        else:
            lettura.corpo(programma)
        lettura.esigi(lettura.occupata == 0)
        if uscite:
            if persistente:
                lettura.attendi(0xF9000340 | indice << 10)
            else:
                lettura.attendi(0xF90003E0 | (posizione // 8 + indice) << 10)
    lettura.esigi(lettura.indice == fine)
    lettura.esigi(lettura.occupata == 0)
    blocchi.append((programma, lettura.coppie, inizio_corpo, fine))
    lettura.coppie = []
    lettura.fine = len(codice) // 4
    if persistente:
        lettura.esigi(ingresso == limite)
        # Il protocollo trasporta i soli parametri pubblici. L'accumulatore
        # è interno al corpo e non occupa una colonna aggiuntiva nel lotto.
        lettura.parametri(programma.parametri, programma.aggregati)
        lettura.persistente(profilo == "avvio", rifiuto, ciclo, programma.ciclo, ingresso_pubblico, uscite, nastro=profilo == "nastro")
    else:
        uscita = lettura.stampa(profilo == "ripeti", uscite, posizione)
        lettura.esigi(lettura.indice == ingresso)
        lettura.esigi(gestori == [ingresso, rifiuto, limite, uscita])
    pila = f"; Pila massima: {lettura.massimo} byte\n"
    parti = []
    risolvi = lru_cache(maxsize=32)(macchina._risolvi)
    for funzione, coppie, corpo, termine in blocchi:
        titolo = f"; Funzione {funzione.nome}\n" if programma.funzioni else ""
        dati = testo[corpo * 4:termine * 4]
        accumulo = funzione.accumulazione
        piano = piano_unita(dati, ricorsiva=funzione.misura is not None, accumulo=accumulo is not None)
        parametri = funzione.parametri
        if accumulo:
            parametri = dict(zip(accumulo.parametri, (19, 21, 22)))
        parti.append(titolo + piano + macchina.verifica(parametri, coppie, termine - corpo, risolvi=risolvi))
    controlli = []
    if profilo == "avvio":
        lunghezza = lettura.fine_ciclo - lettura.inizio_ciclo
        parti.append("; Scansione dei byte\n" + macchina.verifica(lettura.registri, lettura.coppie, lunghezza))
        if programma.ciclo.coordinate:
            for registri, coppie, istruzioni in lettura.campi_coordinate:
                parti.append(macchina.verifica(registri, coppie, istruzioni))
            controlli.append(verifica_coordinate)
        if parole:
            controlli.append(verifica_parole)
    if any(f.misura is not None for f in (*programma.funzioni, programma)):
        controlli.append(verifica_coda)
    if any(f.accumulazione is not None for f in (*programma.funzioni, programma)):
        controlli.append(verifica_accumulazione)
    if any(len(f.parametri) <= 2 for f in programma.funzioni):
        controlli.append(verifica_chiamate)
    if any(len(f.parametri) > 2 for f in programma.funzioni):
        controlli.append(verifica_blocco)
    if profilo == "nastro":
        from .riscontro_nastro import verifica_nastro
        controlli.append(partial(verifica_nastro, len(programma.parametri) - 5))
    elif uscite and persistente:
        controlli.append(partial(verifica_lotto, len(programma.parametri), uscite))
    elif uscite:
        controlli.append(verifica_firma_pubblica)
    # Le proprietà del canale, della scansione e delle chiamate usano
    # modelli indipendenti. Il piano le riporta sempre in ordine di lettura.
    if len(controlli) > 1:
        with ThreadPoolExecutor(max_workers=min(len(controlli), processi_disponibili())) as gruppo:
            esiti = [gruppo.submit(copy_context().run, controllo) for controllo in controlli]
            parti.extend(esito.result() for esito in esiti)
    elif controlli:
        parti.append(controlli[0]())
    return pila + "(reset)\n".join(parti)
