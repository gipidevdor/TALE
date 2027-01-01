# SPDX-License-Identifier: Apache-2.0
"""Proprietà verificabili anche su macchine diverse dalla destinazione."""

from contextlib import contextmanager
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from tale.dimostra import dimostra, ErroreProva, _risolvi
from tale.modello import leggi, Errore


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"


class Dimostrazioni(unittest.TestCase):
    def test_nuclei_con_domande_isolate_e_stesso_piano(self):
        from tale.moduli import leggi_modulo

        for nome in ("avvio", "utf8", "unicode", "ordina", "espandi", "componi"):
            with self.subTest(nome=nome):
                fonte = ESEMPI.parent / "compilatore" / (nome + ".tale")
                programma, _ = leggi_modulo(fonte, fonte.read_bytes())
                self.assertEqual(dimostra(programma, nucleo=True), dimostra(programma))

    def test_precedenza_usa_una_sessione_dal_dominio_alla_tesi(self):
        fonte = ESEMPI.parent / "compilatore/precedenza.tale"
        programma = leggi(fonte.read_text(encoding="utf-8"))
        piano = dimostra(programma)
        self.assertEqual(dimostra(programma, nucleo=True), piano)

        risposte = ["unsat"] * piano.count("(check-sat)")
        risposte[-1] = "unknown"
        with patch("tale.dimostra._sessione_z3") as sessione:
            invia = sessione.return_value.__enter__.return_value
            invia.side_effect = ["sat", "sat ((dato 0) (dato2 0))", "\n".join(risposte)]
            with self.assertRaisesRegex(ErroreProva, "inconclusa.*unknown"):
                dimostra(programma, nucleo=True)
            sessione.assert_called_once_with()
            self.assertEqual(invia.call_count, 3)

    def test_la_sessione_nativa_conserva_obblighi_e_rifiuti(self):
        testo = (ESEMPI / "quadrato.tale").read_text(encoding="utf-8")
        programma = leggi(testo)
        piano = dimostra(programma)
        self.assertEqual(dimostra(programma, eseguibile=True), piano)
        with patch("tale.dimostra._sessione_z3") as sessione:
            invia = sessione.return_value.__enter__.return_value
            esiti = ["unsat"] * piano.count("(check-sat)")
            esiti[-1] = "unknown"
            invia.side_effect = ["sat", "sat ((dato 0))", "\n".join(esiti)]
            with self.assertRaisesRegex(ErroreProva, "inconclusa.*unknown"):
                dimostra(programma, eseguibile=True)
            sessione.assert_called_once_with(per_domanda=True)
        for condizione, diagnosi in [
            ("lato < 0", "Nessun valore"),
            ("lato <= 3037000500", "64 bit"),
        ]:
            errato = leggi(testo.replace("lato <= 3037000499", condizione))
            for nativo in (False, True):
                with self.subTest(condizione=condizione, nativo=nativo):
                    with self.assertRaisesRegex(ErroreProva, diagnosi):
                        dimostra(errato, eseguibile=nativo)

    def test_contesto_vuoto_dopo_un_rifiuto_e_risposta_inconclusa(self):
        from tale.dimostra import _sessione_z3

        with _sessione_z3() as invia:
            self.assertEqual(invia("(assert false)\n(check-sat)"), "unsat")
            self.assertEqual(invia("(check-sat)"), "sat")
        programma = leggi((ESEMPI.parent / "compilatore/utf8.tale").read_text(encoding="utf-8"))
        with patch("tale.dimostra._sessione_z3") as sessione:
            sessione.return_value.__enter__.return_value = lambda testo: "unknown"
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                dimostra(programma, nucleo=True)

    def test_domande_identiche_nella_sola_dimostrazione_corrente(self):
        from tale.dimostra import _domande_comuni

        with patch("tale.dimostra._risolvi", side_effect=["unsat", "sat", "unknown"]) as invia:
            risolvi = _domande_comuni()
            chiusa = "(assert false)\n(check-sat)"
            self.assertEqual(risolvi(chiusa), "unsat")
            self.assertEqual(risolvi(chiusa), "unsat")
            self.assertEqual(risolvi("(assert true)\n(check-sat)"), "sat")
            self.assertEqual(_domande_comuni()(chiusa), "unknown")
            self.assertEqual(invia.call_count, 3)

    def test_incrementale_separa_le_ipotesi_e_scarta_esiti_inconclusi(self):
        from tale.dimostra import prove_incrementali

        chiusa = "(assert false)\n(check-sat)"
        aperta = "(assert true)\n(check-sat)"
        with patch("tale.dimostra._esegui_z3", side_effect=["unsat", "unknown", "sat", "unsat"]) as invia:
            with prove_incrementali():
                self.assertEqual(_risolvi(chiusa), "unsat")
                self.assertEqual(_risolvi(chiusa), "unsat")
                self.assertEqual(_risolvi(aperta), "unknown")
                self.assertEqual(_risolvi(aperta), "sat")
            self.assertEqual(_risolvi(chiusa), "unsat")
            self.assertEqual(invia.call_count, 4)

    def test_incrementale_rilegge_il_modello_e_ricontrolla_la_garanzia_modificata(self):
        from tale.dimostra import _sessione_z3, prove_incrementali

        fonte = (ESEMPI / "quadrato.tale").read_text(encoding="utf-8")
        originale = leggi(fonte)
        errato = leggi(fonte.replace("risultato == lato * lato", "risultato == lato + lato"))
        richieste = []

        @contextmanager
        def osserva(**opzioni):
            with _sessione_z3(**opzioni) as invia:
                def registra(testo):
                    richieste.append(testo)
                    return invia(testo)
                yield registra

        with prove_incrementali(), patch("tale.dimostra._sessione_z3", osserva):
            dimostra(originale, eseguibile=True)
            richieste.clear()
            revisione = leggi("// revisione\n" + fonte)
            piano = dimostra(revisione, eseguibile=True)
            self.assertEqual(len(richieste), 1)
            self.assertIn("(get-value", richieste[0])
            with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
                dimostra(errato, eseguibile=True)
        self.assertEqual(piano, dimostra(revisione))

    def test_incrementale_ripete_la_domanda_dopo_un_modello_discordante(self):
        from tale.dimostra import _esempio, prove_incrementali

        with prove_incrementali(), patch("tale.dimostra._esegui_z3",
                                         side_effect=["sat", "unsat", "unsat"]) as invia:
            with self.assertRaisesRegex(ErroreProva, "esempio intero"):
                _esempio("(assert false)", ("dato",))
            self.assertIsNone(_esempio("(assert false)", ("dato",)))
            self.assertEqual(invia.call_args_list[0], invia.call_args_list[2])

    def test_incrementale_scarto_dopo_una_chiusura_errata_di_z3(self):
        from tale.dimostra import _sessione_nativa, prove_incrementali

        @contextmanager
        def interrotta(**opzioni):
            yield lambda domanda: "unsat"
            raise ErroreProva("Chiusura inattesa")

        domanda = "(assert false)\n(check-sat)"
        with prove_incrementali():
            with patch("tale.dimostra._sessione_z3", interrotta):
                with self.assertRaisesRegex(ErroreProva, "Chiusura inattesa"):
                    with _sessione_nativa() as invia:
                        self.assertEqual(invia(domanda), "unsat")
            with patch("tale.dimostra._esegui_z3", return_value="unknown") as invia:
                self.assertEqual(_risolvi(domanda), "unknown")
                invia.assert_called_once_with(domanda)

    def test_incrementale_non_svuota_la_tabella_al_primo_testo_grande(self):
        from tale.dimostra import prove_incrementali

        grande = "; " + "x" * 65536 + "\n(check-sat)"
        altre = [f"; {n}\n(check-sat)" for n in range(128)]
        with prove_incrementali(), patch("tale.dimostra._esegui_z3", return_value="sat") as invia:
            _risolvi(grande)
            for domanda in altre[:-1]:
                _risolvi(domanda)
            _risolvi(grande)
            _risolvi(altre[-1])
            _risolvi(grande)
            self.assertEqual(invia.call_count, 129)
            _risolvi(altre[0])
            self.assertEqual(invia.call_count, 130)

    def test_incrementale_conta_anche_la_risposta_e_scarta_i_lotti_incompleti(self):
        from tale.dimostra import prove_incrementali

        coda = "\n(check-sat)"
        limite = 8 << 20
        esatta = ";" + "x" * (limite - len(coda) - len(";sat")) + coda
        eccessiva = esatta + " "
        lotto = "(check-sat)\n(check-sat)"
        with prove_incrementali(), patch("tale.dimostra._esegui_z3", return_value="sat") as invia:
            for domanda in (esatta, eccessiva, eccessiva, lotto, lotto, esatta):
                _risolvi(domanda)
            self.assertEqual(invia.call_count, 5)

    def test_incrementale_ripete_la_memoria_quando_cambia_la_cornice(self):
        from tale.dimostra import _esegui_z3, prove_incrementali
        from tale.memoria_sospese import verifica_memoria

        with prove_incrementali(), patch("tale.dimostra._esegui_z3", wraps=_esegui_z3) as invia:
            piano = verifica_memoria(32)
            domande = invia.call_count
            self.assertGreater(domande, 0)
            self.assertEqual(verifica_memoria(32), piano)
            self.assertEqual(invia.call_count, domande)
            self.assertNotEqual(verifica_memoria(32, 48, (4,)), piano)
            self.assertGreater(invia.call_count, domande)

    def test_verifica_in_un_solo_invio_dopo_il_testimone(self):
        programma = leggi((ESEMPI / "quadrato.tale").read_text(encoding="utf-8"))
        with patch("tale.dimostra._risolvi", wraps=_risolvi) as risolvi:
            formule = dimostra(programma)
        self.assertEqual(risolvi.call_count, 3)
        self.assertEqual(risolvi.call_args.args[0], formule)
        risposte = ["unsat"] * formule.count("(check-sat)")
        for variante in (risposte[:-1], risposte + ["unsat"], ["unknown"] + risposte[1:],
                         ["sat"] + risposte[1:]):
            with self.subTest(variante=variante):
                with patch("tale.dimostra._risolvi", side_effect=[
                    "sat", "sat ((dato 0))", "\n".join(variante), "unsat",
                ]):
                    with self.assertRaises(ErroreProva):
                        dimostra(programma)

    def test_passi_in_ordine(self):
        testo = (ESEMPI / "dispari.tale").read_text(encoding="utf-8")
        formule = dimostra(leggi(testo))
        risposte = subprocess.check_output(
            ["z3", "-in", "-smt2"], input=formule, text=True, timeout=10,
        )
        self.assertEqual(risposte.splitlines(), ["unsat"] * 6)
        falso = testo.replace("n * n == 0", "n * n == 1")
        self.assertNotEqual(testo, falso)
        with self.assertRaisesRegex(ErroreProva, "Passo di prova falso alla riga 6"):
            dimostra(leggi(falso))

    def test_garanzia_condizionata_non_restringe_il_dominio(self):
        testo = (ESEMPI / "gradino.tale").read_text(encoding="utf-8")
        falso = testo.replace("se indice < 6", "se indice < 5")
        self.assertNotEqual(testo, falso)
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata alla riga 4.*indice = 5"):
            dimostra(leggi(falso))

    def test_accenti_equivalenti(self):
        testo = (ESEMPI / "gradino.tale").read_text(encoding="utf-8").replace("indice", "unità")
        separato = testo.replace("à", "a\u0300")
        self.assertNotEqual(testo, separato)
        self.assertEqual(dimostra(leggi(testo)), dimostra(leggi(separato)))

    def test_tipo_del_passo_e_dell_ipotesi(self):
        testo = (ESEMPI / "modulo.tale").read_text(encoding="utf-8")
        ipotesi = testo.replace("richiede { x > -9223372036854775808 }", "richiede { x }")
        passo = testo.replace("\n{\n", "\n    dimostra { x }\n{\n")
        for errato, clausola in [(ipotesi, "richiede"), (passo, "dimostra")]:
            with self.subTest(clausola=clausola):
                self.assertNotEqual(testo, errato)
                with self.assertRaisesRegex(Errore, f"«{clausola}»"):
                    leggi(errato)

    def test_la_specifica_usa_interi_matematici(self):
        testo = (ESEMPI / "modulo.tale").read_text(encoding="utf-8")
        dimostra(leggi(testo))
        # Il quadrato nella garanzia può essere molto più grande di 2^63.
        # Negare il minimo nel corpo produrrebbe invece un errore in macchina.
        with self.assertRaisesRegex(ErroreProva, "x = -9223372036854775808"):
            dimostra(leggi(testo.replace("x > -", "x >= -")))
