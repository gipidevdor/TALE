# Sicurezza — TALE

Grazie per l’attenzione alla sicurezza del progetto TALE (linguaggio, toolchain,
runtime e documentazione normativa).

## Ambito

Sono in ambito, a titolo esemplificativo:

- vulnerabilità nel compilatore, linker, runtime o formati intermedi;
- problemi di sicurezza della memoria o di integrità del modello di linguaggio;
- esposizione accidentale di segreti o credenziali;
- difetti nella CI o nella gestione del repository che possano compromettere
  la catena di fornitura.

La documentazione normativa (PNT) non è un vettore di esecuzione; resta però
utile segnalare errori che inducano implementazioni insicure.

## Come segnalare (divulgazione coordinata)

Preferire canali privati per vulnerabilità sfruttabili:

1. Contattare i maintainer in privato (messaggio diretto GitHub all’owner
   [`gpicchiarelli`](https://github.com/gpicchiarelli), o il canale interno
   del team se già definito).
2. Se disponibile sul repository, usare **GitHub Security Advisories** /
   *Report a vulnerability*.
3. Includere: descrizione, impatto, passi di riproduzione, versione/commit,
   eventuali patch o mitigazioni proposte.
4. Evitare exploit completi se non strettamente necessari; preferire PoC minimi
   e non distruttivi.

Non aprire issue ordinarie per vulnerabilità sfruttabili.

## Tempi di risposta

Obiettivo: riconoscimento entro **7 giorni** lavorativi e piano di mitigazione
proporzionato alla gravità. Non è ancora pubblicata una policy CVE pubblica
(progetto in fase fondativa / pre-compilatore).

## Segreti e accesso

Non committare chiavi, token, `.env` o credenziali. In caso di leak accidentale:
ruotare immediatamente i segreti e avvisare i maintainer.

## Catena di fornitura

Sono previsti (quando Actions è disponibile): CodeQL, Dependency Review,
OpenSSF Scorecard. SBOM e attestazioni sugli artefatti saranno valutati quando
esisterà una toolchain rilasciabile — vedi [docs/RELEASE.md](docs/RELEASE.md).
