# Sicurezza — TALE

Grazie per l’attenzione alla sicurezza del progetto TALE (linguaggio, toolchain,
runtime e documentazione normativa).

## Ambito

Sono in scope, a titolo esemplificativo:

- vulnerabilità nel compilatore, linker, runtime o formati intermedi;
- problemi di sicurezza della memoria o di integrità del modello di linguaggio;
- esposizione accidentale di segreti o materiale proprietario;
- difetti nella CI o nella gestione del repository che possano compromettere
  la catena di fornitura interna.

La documentazione normativa (PNT) non è un vettore di esecuzione; resta però
utile segnalare errori che inducano implementazioni insicure.

## Come segnalare (privato)

Questo è un **repository privato proprietario**. Non aprire issue pubbliche
per vulnerabilità sfruttabili.

1. Contattare i maintainer tramite canale privato (messaggio diretto GitHub
   all’owner [`gpicchiarelli`](https://github.com/gpicchiarelli), o il canale
   interno del team se già definito).
2. Includere: descrizione, impatto, passi di riproduzione, versione/commit,
   eventuali patch o mitigazioni proposte.
3. Evitare di allegare exploit completi se non strettamente necessari; preferire
   PoC minimi e non distruttivi.

## Tempi di risposta

Obiettivo interno: riconoscimento entro **7 giorni** lavorativi e piano di
mitigazione proporzionato alla gravità. Non è ancora pubblicata una policy
CVE/advisory pubblica (progetto pre-rilascio).

## Segreti e accesso

Non committare chiavi, token, `.env` o credenziali. In caso di leak accidentale:
ruotare immediatamente i segreti e avvisare i maintainer.
