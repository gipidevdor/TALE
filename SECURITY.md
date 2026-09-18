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
proporzionato alla gravità. Il progetto non pubblica ancora rilasci versionati
della catena degli strumenti e non ha una politica pubblica per gli
identificativi CVE.

## Segreti e accesso

Non committare chiavi, token, `.env` o credenziali. In caso di leak accidentale:
ruotare immediatamente i segreti e avvisare i maintainer.

## Catena di fornitura

Sono configurati in [`.github/workflows/`](.github/workflows/): CodeQL
(Python e GitHub Actions), Dependency Review sulle richieste di integrazione e
OpenSSF Scorecard. Dependabot aggiorna settimanalmente le azioni GitHub
([`.github/dependabot.yml`](.github/dependabot.yml)). SBOM e attestazioni sugli
artefatti saranno valutati quando esisterà una catena di strumenti
rilasciabile: vedi [`docs/RELEASE.md`](docs/RELEASE.md).
