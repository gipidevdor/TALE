# Makefile — target di supporto della catena TALE
.PHONY: FORCE help docs-check agent-check talenorma exit42-ref verifica-vettori verifica-decode verifica-talo verifica-negativi verifica-seed verifica-onda-c verifica-onda-f-host verifica-onda-f-vm verifica-funzioni-tale verifica-variabili-tale verifica-selezione-tale verifica-controllo-tale verifica-iterazione-tale verifica-dati-tale verifica-aggregati-tale verifica-passaggio-aggregati-tale verifica-memoria-tale verifica-prestiti-tale verifica-doppio-prestito-tale verifica-ri-minima-tale prova-talec-ri-minima-vm compila verifica-moduli-tale verifica-moduli-sorgente-tale verifica-moduli-multipli-tale verifica-interfaccia-moduli-tale verifica-codegen-interfaccia-tale verifica-importi-parametrici-tale verifica-firme-interfaccia-tale verifica-firme-binarie-tale verifica-tre-moduli-tale verifica-dipendenza-transitiva-tale verifica-grafo-diamante-tale verifica-ordine-oggetti-tale verifica-pacchetto-oggetti-tale verifica-pacchetto-parametrico-tale verifica-grafo-metadati-tale verifica-ordinamento-topologico-tale verifica-piano-parametrico-tale verifica-pacchetto-topologico-tale verifica-emissione-generale-tale verifica-frontend-funzioni-seed prova-talec-funzioni-vm prova-taleld-moduli-vm prova-talec-moduli-sorgente-vm prova-talec-moduli-multipli-vm prova-talec-interfaccia-moduli-vm prova-talec-codegen-interfaccia-vm prova-talec-importi-parametrici-vm prova-talec-firme-interfaccia-vm prova-talec-firme-binarie-vm prova-talec-tre-moduli-vm prova-talec-dipendenza-transitiva-vm prova-talec-grafo-diamante-vm prova-taleld-ordine-oggetti-vm prova-taleld-pacchetto-oggetti-vm prova-taleld-pacchetto-parametrico-vm prova-taleld-grafo-metadati-vm prova-taleld-ordinamento-topologico-vm prova-taleld-piano-parametrico-vm prova-taleld-pacchetto-topologico-vm prova-taleld-emissione-generale-vm prova-talec-variabili-vm prova-talec-selezione-vm prova-talec-controllo-vm prova-talec-iterazione-vm prova-talec-dati-vm prova-talec-aggregati-vm prova-talec-passaggio-aggregati-vm prova-taleas-exit42 prova-taleas-catalogo prova-taleld-exit42 prova-talec-exit42 prova-talec-catena-vm prova-talec-talo-catena-vm prova-talec-e2e-vm prova-exit42-run verifica-seedbc verifica-seed-lower verifica-seed-lower-prodotto verifica-seed-lower-talec verifica-seed-lower-taleld-strutturato verifica-seed-lower-hex-e2 verifica-abbassa-host verifica-exit42-tale verifica-profili-f3-tale verifica-talec-seedbc seed-run-taleas seed-run-taleld seed-run-taleld-strutturato seed-run-talec seed-run-talec-talo
.PHONY: verifica-terminologia verifica-funzionale-ricorsivo-tale verifica-nucleo-semantico-tale prova-nucleo-semantico-run verifica-tale0-semantica-seed prova-talec-tale0-semantica-vm verifica-rig1-seed prova-talec-rig1-vm verifica-norma verifica-bootstrap verifica-compilatore verifica-ri verifica-piattaforma verifica-end-to-end
.PHONY: verifica-interfaccia-pubblica-tale prova-talec-interfaccia-pubblica-vm

FORCE:

# Contratto smoke ↔ seed-vm (C3b VMmacho; stile path fissi come writer-* in nucleo):
#   VM pre-firma:  src/bootstrap/nucleo/seed-vm.macho.pre.bin
#   Seedbc ingresso (NUL path in VM): /tmp/tale-seed-vm.seedbc
#   Uscita HALT (buffer Elenco[Byte]): /tmp/tale-seed-vm.out
#   Exit status processo VM: 0 su halt OK; ≠0 su trappola
# Host (questo target): stage seedbc → path fisso; firma ad hoc; esegue; cmp vs golden.
SEED_VM_PRE      := src/bootstrap/nucleo/seed-vm.macho.pre.bin
SEEDBC_TALEAS    := src/seed/taleas.seedbc.bin
SEEDBC_TALEC     := src/seed/talec.seedbc.bin
SEEDBC_TALEC_TALO := src/seed/talec-talo.seedbc.bin
SEEDBC_TALELD_STRUTT := src/seed/taleld-strutturato.seedbc.bin
GOLDEN_TALO      := docs/normativa/vettori/exit42.talo.bin
GOLDEN_A64       := docs/normativa/vettori/exit42.a64.txt
GOLDEN_MACHO     := docs/normativa/vettori/exit42.macho.pre.bin
SEED_VM_RUN      := build/seed-vm-run
SEED_VM_SEEDBC   := /tmp/tale-seed-vm.seedbc
SEED_VM_OUT      := /tmp/tale-seed-vm.out

help:
	@echo "Target disponibili:"
	@echo "  make docs-check        — valida documentazione (include talenorma)"
	@echo "  make talenorma         — coerenza PNT ↔ INDICE (PNT-0015 §5.5; ospite)"
	@echo "  make verifica-terminologia — controlla repertorio, termini vietati e sigle"
	@echo "  make agent-check       — completezza ambiente agentic"
	@echo "  make verifica-vettori  — coerenza golden TALO/A64"
	@echo "  make verifica-decode   — encode↔decode A64 (catalogo / exit42)"
	@echo "  make verifica-talo     — validatore TALO v1 + corpus negativo (PNT-0002)"
	@echo "  make verifica-negativi — corpus negativo A64/TALO/Mach-O"
	@echo "  make verifica-seed     — lessico TALE-Seed nei .seed (non esegue Seed)"
	@echo "  make verifica-seedbc   — formato seedbc header/opcode (non esegue VM)"
	@echo "  make verifica-seed-lower — oracolo .seed→seedbc ≡ golden (D4; non taleas/taleld)"
	@echo "  make verifica-seed-lower-prodotto — abbassa@seed-vm ≡ taleas+taleld.seedbc (E4/E5; macOS arm64)"
	@echo "  make verifica-seed-lower-talec — abbassa-talec@seed-vm ≡ talec.seedbc (F2b-7; macOS arm64)"
	@echo "  make verifica-seed-lower-taleld-strutturato — fixture@seed-vm ≡ taleld-strutturato (F2b-11)"
	@echo "  make verifica-talec-seedbc — emit strutturato ≡ golden talec/talo/fixture (F2b-7…11)"
	@echo "  make verifica-seed-lower-hex-e2 — nuclei hex E2 intermedio (deprecato; macOS arm64)"
	@echo "  make verifica-abbassa-host — ponte host: Abbassa(taleas|taleld) ≡ golden (E3; NON prodotto)"
	@echo "  make verifica-exit42-tale — oracolo PNT-0016 exit42.tale + negativi (≠ talec)"
	@echo "  make verifica-profili-f3-tale — tutti i 299 oracoli PNT-0017…0315"
	@echo "  make verifica-f3X-tale — singolo profilo F3 (es. f3a, f3km)"
	@echo "  make verifica-onda-c   — esegue Seed exit42 vs golden (oracolo; non taleas/taleld)"
	@echo "  make verifica-onda-f-host — F2b/F3 host: oracoli tale + talec emit + prova-talec"
	@echo "  make verifica-onda-f-vm — F2b VM (macOS arm64): seed-run-* + lower fixture + e2e"
	@echo "  make verifica-funzioni-tale — PNT-0318…0328 prodotto Seed; include oracolo PNT-0360"
	@echo "  make verifica-funzionale-ricorsivo-tale — PNT-0360 Bozza: oracolo ricorsivo nativo; Seed/RIM1 esclusi"
	@echo "  make verifica-nucleo-semantico-tale — PNT-0361…0411: TALE-0/RI, ricorsione, prodotti, somme, risultati, dominanza, unione e osservazioni di fase"
	@echo "  make prova-nucleo-semantico-run — firma ed esegue Fibonacci 55, fattoriale 120 e unione 42"
	@echo "  make verifica-tale0-semantica-seed — PNT-0365/0367/0372…0411/0422…0426/0443…0479: profili storici o sorgente diretto → T0Z1"
	@echo "  make prova-talec-tale0-semantica-vm — esegue il produttore T0Z1 sulla macchina Seed"
	@echo "  make verifica-rig1-seed — PNT-0364/0366…0427/0443…0479: sorgente/T0Z1/RIG1 → TALO → Mach-O, con TRG1"
	@echo "  make prova-talec-rig1-vm — esegue produttore, validatore, backend e collegatore RIG1 sulla macchina Seed"
	@echo "  make verifica-norma — livello concettuale: documentazione, PNT e ambiente agentic"
	@echo "  make verifica-bootstrap — livello concettuale: fondazione, formati e macchina Seed"
	@echo "  make verifica-compilatore — livello concettuale: profilo aritmetico, catena RIM1 e nucleo semantico"
	@echo "  make verifica-ri — livello concettuale: RIM1 e RI generale"
	@echo "  make verifica-piattaforma — livello concettuale: AArch64, TALO e Mach-O minimo"
	@echo "  make verifica-end-to-end — livello concettuale: catene osservabili complete"
	@echo "  make verifica-variabili-tale — alias esplicito del profilo locale PNT-0319"
	@echo "  make verifica-selezione-tale — alias esplicito della selezione PNT-0320"
	@echo "  make verifica-controllo-tale — alias esplicito di ambiti e controllo PNT-0321"
	@echo "  make verifica-iterazione-tale — alias esplicito dell'iterazione limitata PNT-0322"
	@echo "  make verifica-dati-tale — alias esplicito della coppia indicizzabile PNT-0323"
	@echo "  make verifica-aggregati-tale — alias esplicito del vettore nominabile PNT-0324"
	@echo "  make verifica-passaggio-aggregati-tale — alias del passaggio per valore PNT-0325"
	@echo "  make verifica-memoria-tale — PNT-0326 Accettata: forma T0M1 e possesso nel frame"
	@echo "  make verifica-prestiti-tale — PNT-0327 Accettata: prestito immutabile T0R1"
	@echo "  make verifica-doppio-prestito-tale — PNT-0328 Accettata: due prestiti immutabili T0B1"
	@echo "  make verifica-ri-minima-tale — PNT-0350…0358 Accettate: RIM1/TRD1; PNT-0412…0479 Bozze: ingresso unico e RIG1 scalare/composta"
	@echo "  make prova-talec-ri-minima-vm — percorsi RIM1/RIG1 dal comando pubblico sulla macchina di fondazione"
	@echo "  make compila SORGENTE=file.tale USCITA=programma — compilatore candidato unificato PNT-0414…0479 su macOS arm64"
	@echo "  make verifica-moduli-tale — PNT-0329 Accettata: due oggetti TALO e CALL26 esterna"
	@echo "  make prova-taleld-moduli-vm — collegamento separato sulla VM Seed"
	@echo "  make verifica-moduli-sorgente-tale — PNT-0330 Accettata: esportazione/uso tra due sorgenti"
	@echo "  make prova-talec-moduli-sorgente-vm — due sorgenti → due TALO → Mach-O sulla VM Seed"
	@echo "  make verifica-moduli-multipli-tale — PNT-0331 Accettata: due simboli e due CALL26"
	@echo "  make prova-talec-moduli-multipli-vm — interfaccia a due simboli sulla VM Seed"
	@echo "  make verifica-interfaccia-moduli-tale — PNT-0332 Accettata: TALI parametrica"
	@echo "  make prova-talec-interfaccia-moduli-vm — produzione e consumo TALI sulla VM Seed"
	@echo "  make verifica-interfaccia-pubblica-tale — PNT-0428…0441 Bozze: TALP v2 e piano topologico parametrico N=2…4"
	@echo "  make prova-talec-interfaccia-pubblica-vm — stadi separati, arità 0/1/2 e TALP v2 N=2…4 sulla VM Seed"
	@echo "  make verifica-codegen-interfaccia-tale — PNT-0333 Accettata: simboli e linker per nome"
	@echo "  make prova-talec-codegen-interfaccia-vm — importi invertiti e linker per nome sulla VM"
	@echo "  make verifica-importi-parametrici-tale — PNT-0334 Accettata: piano iterato e layout dinamico"
	@echo "  make prova-talec-importi-parametrici-vm — uno/due importi sulla VM Seed"
	@echo "  make verifica-firme-interfaccia-tale — PNT-0335 Accettata: arità TALI zero/uno"
	@echo "  make prova-talec-firme-interfaccia-vm — firma nullaria sulla VM Seed"
	@echo "  make verifica-firme-binarie-tale — PNT-0336 Accettata: arità TALI due omogenea"
	@echo "  make prova-talec-firme-binarie-vm — firma binaria sulla VM Seed"
	@echo "  make verifica-tre-moduli-tale — PNT-0337 Accettata: due librerie e due TALI"
	@echo "  make prova-talec-tre-moduli-vm — tre moduli sulla VM Seed"
	@echo "  make verifica-dipendenza-transitiva-tale — PNT-0338 Accettata: libreria non foglia"
	@echo "  make prova-talec-dipendenza-transitiva-vm — dipendenza transitiva sulla VM Seed"
	@echo "  make verifica-grafo-diamante-tale — PNT-0339 Accettata: dipendenza condivisa"
	@echo "  make prova-talec-grafo-diamante-vm — grafo a diamante sulla VM Seed"
	@echo "  make verifica-ordine-oggetti-tale — PNT-0340 Accettata: ordine TALO indipendente"
	@echo "  make prova-taleld-ordine-oggetti-vm — oggetti permutati sulla VM Seed"
	@echo "  make verifica-pacchetto-oggetti-tale — PNT-0341 Accettata: contenitore TALP v1"
	@echo "  make prova-taleld-pacchetto-oggetti-vm — pacchetto TALP sulla VM Seed"
	@echo "  make verifica-pacchetto-parametrico-tale — PNT-0342 Accettata: TALP v2 da due a quattro TALO"
	@echo "  make prova-taleld-pacchetto-parametrico-vm — tre profili TALP v2 sulla VM Seed"
	@echo "  make verifica-grafo-metadati-tale — PNT-0343 Accettata: ruoli da SIMBOLI/STRINGHE"
	@echo "  make prova-taleld-grafo-metadati-vm — grafo derivato dai metadati sulla VM Seed"
	@echo "  make verifica-ordinamento-topologico-tale — PNT-0344 Accettata: piano stabile e cicli"
	@echo "  make prova-taleld-ordinamento-topologico-vm — piano topologico sulla VM Seed"
	@echo "  make verifica-piano-parametrico-tale — PNT-0345 Accettata: piano unico N=2…4"
	@echo "  make prova-taleld-piano-parametrico-vm — tre conteggi del piano sulla VM Seed"
	@echo "  make verifica-pacchetto-topologico-tale — PNT-0346/0349 Accettate: TALP v2 → piano N=2…5"
	@echo "  make prova-taleld-pacchetto-topologico-vm — quattro pacchetti topologici sulla VM Seed"
	@echo "  make verifica-emissione-generale-tale — PNT-0347/0348 Accettate: layout e CALL26 N=2…5"
	@echo "  make prova-taleld-emissione-generale-vm — emettitore generale N=2…5 sulla VM Seed"
	@echo "  make verifica-frontend-funzioni-seed — parser/TALE-0/semantica funzioni e locali nel prodotto Seed"
	@echo "  make prova-talec-funzioni-vm — catene funzioni e locali Seed su VM + Mach-O"
	@echo "  make seed-run-taleas   — VM + taleas.seedbc → cmp exit42.talo.bin (macOS arm64)"
	@echo "  make seed-run-talec    — VM + talec.seedbc → cmp exit42.a64.txt (F2b-1; macOS arm64)"
	@echo "  make seed-run-talec-talo — VM + talec-talo.seedbc → cmp exit42.talo.bin (F2b-6)"
	@echo "  make seed-run-taleld   — VM + taleld.seedbc C2 → cmp macho pre + run 42 (macOS arm64)"
	@echo "  make seed-run-taleld-strutturato — VM + TaleldExit42 strutturato ≡ macho (F2b-9)"
	@echo "  make prova-taleas-exit42 — ramo taleas → exit42.talo.bin (oracolo)"
	@echo "  make prova-talec-exit42  — F2b: talec.seed .tale→A64→TALO→Mach-O (oracolo; ≠ VM)"
	@echo "  make prova-talec-catena-vm — F2b-3: VM talec → host taleas/taleld ≡ golden"
	@echo "  make prova-talec-talo-catena-vm — F2b-6: VM TalecTalo → host Taleld ≡ macho"
	@echo "  make prova-talec-e2e-vm — F2b-10: VM talec+talo+taleld-strutturato + run 42"
	@echo "  make prova-taleas-catalogo — encode MOVK/RET/MOVZ-P3 in taleas.seed (Slice 3; oracolo)"
	@echo "  make prova-taleld-exit42 — Taleld Seed su TALO golden ≡ Mach-O pre (Binario F)"
	@echo "  make prova-exit42-run  — firma ad hoc + run su Mach-O pre (golden/Seed; macOS arm64)"
	@echo "  make exit42-ref        — oracolo Mach-O genera+firma+run exit 42 (macOS arm64)"
	@echo "  make help              — mostra questo messaggio"

docs-check:
	@chmod +x strumenti/valida-docs.sh
	./strumenti/valida-docs.sh
	@if find src prove -type f \( -name '*.c' -o -name '*.h' -o -name '*.cpp' -o -name '*.rs' -o -name '*.zig' \) 2>/dev/null | grep -q .; then \
		echo "FAIL: sorgenti ospite sotto src/ o prove/ (vietati — PNT-0005)"; \
		find src prove -type f \( -name '*.c' -o -name '*.h' -o -name '*.cpp' -o -name '*.rs' -o -name '*.zig' \) 2>/dev/null; \
		exit 1; \
	fi
	@echo "OK  nessun sorgente ospite C/Zig/Rust sotto src/ o prove/"

talenorma:
	@chmod +x strumenti/talenorma.py
	python3 strumenti/talenorma.py

verifica-terminologia:
	@chmod +x strumenti/verifica-terminologia.py
	python3 strumenti/verifica-terminologia.py --self-test
	python3 strumenti/verifica-terminologia.py

agent-check:
	@chmod +x strumenti/agent-check.sh
	./strumenti/agent-check.sh

verifica-vettori:
	@chmod +x strumenti/verifica-vettori.py
	python3 strumenti/verifica-vettori.py

verifica-decode:
	@chmod +x strumenti/verifica-decode.py
	python3 strumenti/verifica-decode.py

verifica-talo:
	@chmod +x strumenti/verifica-talo.py
	python3 strumenti/verifica-talo.py

verifica-negativi:
	@chmod +x strumenti/verifica-negativi.py
	python3 strumenti/verifica-negativi.py

# PNT-0016: oracolo sottoinsieme TALE F2 (≠ talec prodotto; PNT-0005).
verifica-exit42-tale:
	@chmod +x strumenti/verifica-exit42-tale.py
	python3 strumenti/verifica-exit42-tale.py

# PNT-0017…0315: oracolo consolidato F3 (≠ talec prodotto).
verifica-profili-f3-tale:
	python3 strumenti/verifica-profili-f3-tale.py --all

# Compatibilità: conserva ogni target pubblico verifica-f3a-tale…f3km-tale.
verifica-f3%-tale: FORCE
	python3 strumenti/verifica-profili-f3-tale.py --profile f3$*

verifica-seed:
	@test -f strumenti/verifica-seed.py || { \
		echo "FAIL: manca strumenti/verifica-seed.py (atteso da B3 LessicoVerifica)"; \
		exit 1; \
	}
	python3 strumenti/verifica-seed.py

verifica-seedbc:
	@test -f strumenti/verifica-seedbc.py || { \
		echo "FAIL: manca strumenti/verifica-seedbc.py (atteso da C2d VerificaSeedbc)"; \
		exit 1; \
	}
	python3 strumenti/verifica-seedbc.py

# Onda D4: oracolo lower .seed → seedbc flattened ≡ golden C2 (NON prodotto; PNT-0005).
verifica-seed-lower:
	@test -f strumenti/seed-lower.py || { \
		echo "FAIL: manca strumenti/seed-lower.py (atteso da Onda D4)"; \
		exit 1; \
	}
	python3 strumenti/seed-lower.py

# Onda E4/E5: cammino primario — abbassa.seedbc strutturato su seed-vm ≡ golden taleas.
verifica-seed-lower-prodotto:
	@test -f strumenti/verifica-seed-lower-prodotto.sh || { \
		echo "FAIL: manca strumenti/verifica-seed-lower-prodotto.sh (atteso da Onda E4/E5)"; \
		exit 1; \
	}
	@test -f src/seed/abbassa.seedbc.bin || { \
		echo "FAIL: manca src/seed/abbassa.seedbc.bin — python3 strumenti/seed-emit-strutturato.py --write"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-seed-lower-prodotto.sh
	./strumenti/verifica-seed-lower-prodotto.sh

# F2b-7: abbassa-talec@seed-vm ≡ talec.seedbc.bin (fixture; ≠ C2 taleas/taleld).
verifica-seed-lower-talec:
	@test -f strumenti/verifica-seed-lower-talec.sh || { \
		echo "FAIL: manca strumenti/verifica-seed-lower-talec.sh (F2b-7)"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-seed-lower-talec.sh
	./strumenti/verifica-seed-lower-talec.sh

# F2b-11: abbassa-taleld-strutturato@seed-vm ≡ taleld-strutturato.seedbc.bin.
verifica-seed-lower-taleld-strutturato:
	@test -f strumenti/verifica-seed-lower-taleld-strutturato.sh || { \
		echo "FAIL: manca strumenti/verifica-seed-lower-taleld-strutturato.sh (F2b-11)"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-seed-lower-taleld-strutturato.sh
	./strumenti/verifica-seed-lower-taleld-strutturato.sh

verifica-talec-seedbc:
	@test -f strumenti/verifica-talec-seedbc.py || { \
		echo "FAIL: manca strumenti/verifica-talec-seedbc.py (F2b-7)"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-talec-seedbc.py
	python3 strumenti/verifica-talec-seedbc.py

# Onda E2 (intermedio, deprecato come path primario): nuclei hex ≡ golden C2.
verifica-seed-lower-hex-e2:
	@test -f strumenti/verifica-seed-lower-hex-e2.sh || { \
		echo "FAIL: manca strumenti/verifica-seed-lower-hex-e2.sh"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-seed-lower-hex-e2.sh
	./strumenti/verifica-seed-lower-hex-e2.sh

# Onda E3 traccia C: ponte host abbassa.seed via interprete ≡ golden flattened.
# NON sostituisce verifica-seed-lower-prodotto (VM). NON è seed-vm / prodotto.
verifica-abbassa-host:
	@test -f strumenti/verifica-abbassa-host.py || { \
		echo "FAIL: manca strumenti/verifica-abbassa-host.py (atteso da Onda E3 / traccia C)"; \
		exit 1; \
	}
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	@test -f src/seed/abbassa.seed || { \
		echo "FAIL: manca src/seed/abbassa.seed"; \
		exit 1; \
	}
	python3 strumenti/verifica-abbassa-host.py

# Smoke C3c: esegue la VM macchina su taleas.seedbc (non reimplementa taleas — PNT-0005).
seed-run-taleas:
	@test -f "$(SEED_VM_PRE)" || { \
		echo "FAIL: manca $(SEED_VM_PRE) (atteso da C3b VMmacho; path fisso seedbc=$(SEED_VM_SEEDBC) uscita=$(SEED_VM_OUT))"; \
		exit 1; \
	}
	@test -f "$(SEEDBC_TALEAS)" || { \
		echo "FAIL: manca $(SEEDBC_TALEAS)"; \
		exit 1; \
	}
	@test -f "$(GOLDEN_TALO)" || { \
		echo "FAIL: manca $(GOLDEN_TALO)"; \
		exit 1; \
	}
	@case "$$(uname -s)-$$(uname -m)" in \
		Darwin-arm64|Darwin-aarch64) ;; \
		*) echo "FAIL: seed-run-taleas richiede macOS Darwin arm64 (ora $$(uname -s) $$(uname -m))"; exit 1 ;; \
	esac
	@mkdir -p build
	@cp "$(SEED_VM_PRE)" "$(SEED_VM_RUN)"
	@chmod +x "$(SEED_VM_RUN)"
	@codesign -s - --force "$(SEED_VM_RUN)"
	@cp "$(SEEDBC_TALEAS)" "$(SEED_VM_SEEDBC)"
	@rm -f "$(SEED_VM_OUT)"
	@"$(SEED_VM_RUN)"
	@test -f "$(SEED_VM_OUT)" || { \
		echo "FAIL: VM non ha scritto $(SEED_VM_OUT) (contratto C3b: path uscita HALT)"; \
		exit 1; \
	}
	@cmp "$(SEED_VM_OUT)" "$(GOLDEN_TALO)"
	@echo "OK  seed-run-taleas: $(SEED_VM_OUT) ≡ $(GOLDEN_TALO)"

# F2b-1: VM + talec.seedbc (TalecExit42) → testo A64 canone (≠ bump C2).
seed-run-talec:
	@test -f "$(SEED_VM_PRE)" || { \
		echo "FAIL: manca $(SEED_VM_PRE) (atteso da C3b VMmacho)"; \
		exit 1; \
	}
	@test -f "$(SEEDBC_TALEC)" || { \
		echo "FAIL: manca $(SEEDBC_TALEC) — esegui: python3 strumenti/seed-emit-strutturato.py --talec --write"; \
		exit 1; \
	}
	@test -f "$(GOLDEN_A64)" || { \
		echo "FAIL: manca $(GOLDEN_A64)"; \
		exit 1; \
	}
	@case "$$(uname -s)-$$(uname -m)" in \
		Darwin-arm64|Darwin-aarch64) ;; \
		*) echo "FAIL: seed-run-talec richiede macOS Darwin arm64 (ora $$(uname -s) $$(uname -m))"; exit 1 ;; \
	esac
	@mkdir -p build
	@cp "$(SEED_VM_PRE)" "$(SEED_VM_RUN)"
	@chmod +x "$(SEED_VM_RUN)"
	@codesign -s - --force "$(SEED_VM_RUN)"
	@cp "$(SEEDBC_TALEC)" "$(SEED_VM_SEEDBC)"
	@rm -f "$(SEED_VM_OUT)"
	@"$(SEED_VM_RUN)"
	@test -f "$(SEED_VM_OUT)" || { \
		echo "FAIL: VM non ha scritto $(SEED_VM_OUT)"; \
		exit 1; \
	}
	@cmp "$(SEED_VM_OUT)" "$(GOLDEN_A64)"
	@echo "OK  seed-run-talec: $(SEED_VM_OUT) ≡ $(GOLDEN_A64)"

# F2b-6: VM + talec-talo.seedbc (TalecTaloExit42) → TALO canone (≠ host taleas; ≠ bump C2).
seed-run-talec-talo:
	@test -f "$(SEED_VM_PRE)" || { \
		echo "FAIL: manca $(SEED_VM_PRE) (atteso da C3b VMmacho)"; \
		exit 1; \
	}
	@test -f "$(SEEDBC_TALEC_TALO)" || { \
		echo "FAIL: manca $(SEEDBC_TALEC_TALO) — esegui: python3 strumenti/seed-emit-strutturato.py --talec-talo --write"; \
		exit 1; \
	}
	@test -f "$(GOLDEN_TALO)" || { \
		echo "FAIL: manca $(GOLDEN_TALO)"; \
		exit 1; \
	}
	@case "$$(uname -s)-$$(uname -m)" in \
		Darwin-arm64|Darwin-aarch64) ;; \
		*) echo "FAIL: seed-run-talec-talo richiede macOS Darwin arm64 (ora $$(uname -s) $$(uname -m))"; exit 1 ;; \
	esac
	@mkdir -p build
	@cp "$(SEED_VM_PRE)" "$(SEED_VM_RUN)"
	@chmod +x "$(SEED_VM_RUN)"
	@codesign -s - --force "$(SEED_VM_RUN)"
	@cp "$(SEEDBC_TALEC_TALO)" "$(SEED_VM_SEEDBC)"
	@rm -f "$(SEED_VM_OUT)"
	@"$(SEED_VM_RUN)"
	@test -f "$(SEED_VM_OUT)" || { \
		echo "FAIL: VM non ha scritto $(SEED_VM_OUT)"; \
		exit 1; \
	}
	@cmp "$(SEED_VM_OUT)" "$(GOLDEN_TALO)"
	@echo "OK  seed-run-talec-talo: $(SEED_VM_OUT) ≡ $(GOLDEN_TALO)"

# F2b-9: VM + taleld-strutturato.seedbc (TaleldExit42, algoritmo CRC) ≡ macho canone.
# Affianca seed-run-taleld (C2 flattened); nessun bump taleld.seedbc.bin.
seed-run-taleld-strutturato:
	@test -f "$(SEED_VM_PRE)" || { \
		echo "FAIL: manca $(SEED_VM_PRE) (atteso da C3b VMmacho)"; \
		exit 1; \
	}
	@test -f "$(SEEDBC_TALELD_STRUTT)" || { \
		echo "FAIL: manca $(SEEDBC_TALELD_STRUTT) — esegui: python3 strumenti/seed-emit-strutturato.py --taleld-strutturato --write"; \
		exit 1; \
	}
	@test -f "$(GOLDEN_MACHO)" || { \
		echo "FAIL: manca $(GOLDEN_MACHO)"; \
		exit 1; \
	}
	@case "$$(uname -s)-$$(uname -m)" in \
		Darwin-arm64|Darwin-aarch64) ;; \
		*) echo "FAIL: seed-run-taleld-strutturato richiede macOS Darwin arm64 (ora $$(uname -s) $$(uname -m))"; exit 1 ;; \
	esac
	@mkdir -p build
	@cp "$(SEED_VM_PRE)" "$(SEED_VM_RUN)"
	@chmod +x "$(SEED_VM_RUN)"
	@codesign -s - --force "$(SEED_VM_RUN)"
	@cp "$(SEEDBC_TALELD_STRUTT)" "$(SEED_VM_SEEDBC)"
	@rm -f "$(SEED_VM_OUT)"
	@"$(SEED_VM_RUN)"
	@test -f "$(SEED_VM_OUT)" || { \
		echo "FAIL: VM non ha scritto $(SEED_VM_OUT)"; \
		exit 1; \
	}
	@cmp "$(SEED_VM_OUT)" "$(GOLDEN_MACHO)"
	@echo "OK  seed-run-taleld-strutturato: $(SEED_VM_OUT) ≡ $(GOLDEN_MACHO)"

verifica-onda-c:
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	python3 strumenti/seed-interprete.py

prova-taleas-exit42:
	@test -f strumenti/prova-taleas-exit42.py || { \
		echo "FAIL: manca strumenti/prova-taleas-exit42.py"; \
		exit 1; \
	}
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	python3 strumenti/prova-taleas-exit42.py

# Onda F2b-0: talec.seed canone → A64 → taleas → taleld (host; ≠ seedbc/VM; ≠ bump C2).
prova-talec-exit42:
	@test -f strumenti/prova-talec-exit42.py || { \
		echo "FAIL: manca strumenti/prova-talec-exit42.py (F2b)"; \
		exit 1; \
	}
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	@chmod +x strumenti/prova-talec-exit42.py
	python3 strumenti/prova-talec-exit42.py

# F2b-3: VM(talec) → host Taleas → Taleld ≡ golden Mach-O (macOS arm64).
prova-talec-catena-vm:
	@test -f strumenti/prova-talec-catena-vm.py || { \
		echo "FAIL: manca strumenti/prova-talec-catena-vm.py (F2b-3)"; \
		exit 1; \
	}
	@chmod +x strumenti/prova-talec-catena-vm.py
	python3 strumenti/prova-talec-catena-vm.py

# F2b-6: VM(TalecTaloExit42) → host Taleld ≡ golden Mach-O (senza taleas).
prova-talec-talo-catena-vm:
	@test -f strumenti/prova-talec-talo-catena-vm.py || { \
		echo "FAIL: manca strumenti/prova-talec-talo-catena-vm.py (F2b-6)"; \
		exit 1; \
	}
	@chmod +x strumenti/prova-talec-talo-catena-vm.py
	python3 strumenti/prova-talec-talo-catena-vm.py

# F2b-10: catena exit42 solo seed-vm (A64 + TALO + Mach-O strutturato + run 42).
prova-talec-e2e-vm:
	@test -f strumenti/prova-talec-e2e-vm.py || { \
		echo "FAIL: manca strumenti/prova-talec-e2e-vm.py (F2b-10)"; \
		exit 1; \
	}
	@chmod +x strumenti/prova-talec-e2e-vm.py
	python3 strumenti/prova-talec-e2e-vm.py

# F2b-12: aggregato host (nessuna VM; OK Ubuntu CI).
verifica-onda-f-host: verifica-exit42-tale verifica-profili-f3-tale verifica-talec-seedbc prova-talec-exit42
	@echo "verifica-onda-f-host OK"

# PNT-0318…0328 Accettate: frontend, backend, VM e oracolo Seed; l'oracolo include PNT-0360.
verifica-funzioni-tale: verifica-frontend-funzioni-seed
	@chmod +x strumenti/verifica-funzioni-tale.py
	python3 strumenti/verifica-funzioni-tale.py --run

verifica-funzionale-ricorsivo-tale:
	@chmod +x strumenti/verifica-funzioni-tale.py
	python3 strumenti/verifica-funzioni-tale.py --run

verifica-nucleo-semantico-tale:
	@chmod +x strumenti/verifica-nucleo-semantico-tale.py
	python3 strumenti/verifica-nucleo-semantico-tale.py

prova-nucleo-semantico-run:
	@chmod +x strumenti/verifica-nucleo-semantico-tale.py
	python3 strumenti/verifica-nucleo-semantico-tale.py --run

verifica-tale0-semantica-seed:
	@chmod +x strumenti/verifica-tale0-semantica-seed.py
	python3 strumenti/verifica-tale0-semantica-seed.py
	python3 strumenti/seed-emit-strutturato.py --talec-tale0-semantica --write

prova-talec-tale0-semantica-vm:
	@chmod +x strumenti/prova-talec-tale0-semantica-vm.py
	python3 strumenti/prova-talec-tale0-semantica-vm.py

verifica-rig1-seed:
	@chmod +x strumenti/verifica-rig1-seed.py
	python3 strumenti/verifica-rig1-seed.py
	python3 strumenti/seed-emit-strutturato.py --talec-rig1 --write
	python3 strumenti/seed-emit-strutturato.py --talec-rig1-validatore --write
	python3 strumenti/seed-emit-strutturato.py --talec-rig1-backend --write
	python3 strumenti/seed-emit-strutturato.py --taleld-rig1 --write

prova-talec-rig1-vm:
	@chmod +x strumenti/prova-talec-rig1-vm.py
	python3 strumenti/prova-talec-rig1-vm.py

# Livelli concettuali; i bersagli storici restano compatibili e componibili.
verifica-norma: docs-check agent-check

verifica-bootstrap: verifica-vettori verifica-decode verifica-talo verifica-negativi verifica-seed verifica-seedbc verifica-tale0-semantica-seed

verifica-compilatore: verifica-exit42-tale verifica-profili-f3-tale verifica-ri-minima-tale verifica-nucleo-semantico-tale verifica-tale0-semantica-seed verifica-rig1-seed verifica-moduli-sorgente-tale verifica-interfaccia-pubblica-tale

verifica-ri: verifica-ri-minima-tale verifica-nucleo-semantico-tale verifica-rig1-seed

verifica-piattaforma: verifica-vettori verifica-decode verifica-talo verifica-negativi

verifica-end-to-end: verifica-onda-f-host verifica-nucleo-semantico-tale

verifica-frontend-funzioni-seed:
	@chmod +x strumenti/verifica-frontend-funzioni-seed.py
	python3 strumenti/verifica-frontend-funzioni-seed.py

prova-talec-funzioni-vm:
	@chmod +x strumenti/prova-talec-funzioni-vm.py
	python3 strumenti/prova-talec-funzioni-vm.py

verifica-variabili-tale: verifica-funzioni-tale

prova-talec-variabili-vm: prova-talec-funzioni-vm

verifica-selezione-tale: verifica-funzioni-tale

prova-talec-selezione-vm: prova-talec-funzioni-vm

verifica-controllo-tale: verifica-funzioni-tale

prova-talec-controllo-vm: prova-talec-funzioni-vm

verifica-iterazione-tale: verifica-funzioni-tale

prova-talec-iterazione-vm: prova-talec-funzioni-vm

verifica-dati-tale: verifica-funzioni-tale

prova-talec-dati-vm: prova-talec-funzioni-vm

verifica-aggregati-tale: verifica-funzioni-tale

prova-talec-aggregati-vm: prova-talec-funzioni-vm

verifica-passaggio-aggregati-tale: verifica-funzioni-tale

verifica-memoria-tale: verifica-funzioni-tale

verifica-prestiti-tale: verifica-funzioni-tale

verifica-doppio-prestito-tale: verifica-funzioni-tale

verifica-moduli-tale:
	@chmod +x strumenti/verifica-moduli-tale.py
	python3 strumenti/verifica-moduli-tale.py

prova-taleld-moduli-vm:
	@chmod +x strumenti/prova-taleld-moduli-vm.py
	python3 strumenti/prova-taleld-moduli-vm.py

verifica-moduli-sorgente-tale:
	@chmod +x strumenti/verifica-moduli-sorgente-tale.py
	python3 strumenti/verifica-moduli-sorgente-tale.py

prova-talec-moduli-sorgente-vm:
	@chmod +x strumenti/prova-talec-moduli-sorgente-vm.py
	python3 strumenti/prova-talec-moduli-sorgente-vm.py

verifica-moduli-multipli-tale:
	@chmod +x strumenti/verifica-moduli-multipli-tale.py
	python3 strumenti/verifica-moduli-multipli-tale.py

prova-talec-moduli-multipli-vm:
	@chmod +x strumenti/prova-talec-moduli-multipli-vm.py
	python3 strumenti/prova-talec-moduli-multipli-vm.py

verifica-interfaccia-moduli-tale:
	@chmod +x strumenti/verifica-interfaccia-moduli-tale.py
	python3 strumenti/verifica-interfaccia-moduli-tale.py

prova-talec-interfaccia-moduli-vm:
	@chmod +x strumenti/prova-talec-interfaccia-moduli-vm.py
	python3 strumenti/prova-talec-interfaccia-moduli-vm.py

verifica-interfaccia-pubblica-tale:
	@chmod +x strumenti/verifica-interfaccia-pubblica-tale.py
	python3 strumenti/verifica-interfaccia-pubblica-tale.py

prova-talec-interfaccia-pubblica-vm:
	@chmod +x strumenti/prova-talec-interfaccia-pubblica-vm.py
	python3 strumenti/prova-talec-interfaccia-pubblica-vm.py

verifica-codegen-interfaccia-tale:
	@chmod +x strumenti/verifica-codegen-interfaccia-tale.py
	python3 strumenti/verifica-codegen-interfaccia-tale.py

prova-talec-codegen-interfaccia-vm:
	@chmod +x strumenti/prova-talec-codegen-interfaccia-vm.py
	python3 strumenti/prova-talec-codegen-interfaccia-vm.py

verifica-importi-parametrici-tale:
	@chmod +x strumenti/verifica-importi-parametrici-tale.py
	python3 strumenti/verifica-importi-parametrici-tale.py

prova-talec-importi-parametrici-vm:
	@chmod +x strumenti/prova-talec-importi-parametrici-vm.py
	python3 strumenti/prova-talec-importi-parametrici-vm.py

verifica-firme-interfaccia-tale:
	@chmod +x strumenti/verifica-firme-interfaccia-tale.py
	python3 strumenti/verifica-firme-interfaccia-tale.py

prova-talec-firme-interfaccia-vm:
	@chmod +x strumenti/prova-talec-firme-interfaccia-vm.py
	python3 strumenti/prova-talec-firme-interfaccia-vm.py

verifica-firme-binarie-tale:
	@chmod +x strumenti/verifica-firme-binarie-tale.py
	python3 strumenti/verifica-firme-binarie-tale.py

prova-talec-firme-binarie-vm:
	@chmod +x strumenti/prova-talec-firme-binarie-vm.py
	python3 strumenti/prova-talec-firme-binarie-vm.py

verifica-tre-moduli-tale:
	@chmod +x strumenti/verifica-tre-moduli-tale.py
	python3 strumenti/verifica-tre-moduli-tale.py

prova-talec-tre-moduli-vm:
	@chmod +x strumenti/prova-talec-tre-moduli-vm.py
	python3 strumenti/prova-talec-tre-moduli-vm.py

verifica-dipendenza-transitiva-tale:
	@chmod +x strumenti/verifica-dipendenza-transitiva-tale.py
	python3 strumenti/verifica-dipendenza-transitiva-tale.py

prova-talec-dipendenza-transitiva-vm:
	@chmod +x strumenti/prova-talec-dipendenza-transitiva-vm.py
	python3 strumenti/prova-talec-dipendenza-transitiva-vm.py

verifica-grafo-diamante-tale:
	@chmod +x strumenti/verifica-grafo-diamante-tale.py
	python3 strumenti/verifica-grafo-diamante-tale.py

prova-talec-grafo-diamante-vm:
	@chmod +x strumenti/prova-talec-grafo-diamante-vm.py
	python3 strumenti/prova-talec-grafo-diamante-vm.py

verifica-ordine-oggetti-tale:
	@chmod +x strumenti/verifica-ordine-oggetti-tale.py
	python3 strumenti/verifica-ordine-oggetti-tale.py

prova-taleld-ordine-oggetti-vm:
	@chmod +x strumenti/prova-taleld-ordine-oggetti-vm.py
	python3 strumenti/prova-taleld-ordine-oggetti-vm.py

verifica-pacchetto-oggetti-tale:
	@chmod +x strumenti/verifica-pacchetto-oggetti-tale.py
	python3 strumenti/verifica-pacchetto-oggetti-tale.py

prova-taleld-pacchetto-oggetti-vm:
	@chmod +x strumenti/prova-taleld-pacchetto-oggetti-vm.py
	python3 strumenti/prova-taleld-pacchetto-oggetti-vm.py

verifica-pacchetto-parametrico-tale:
	@chmod +x strumenti/verifica-pacchetto-parametrico-tale.py
	python3 strumenti/verifica-pacchetto-parametrico-tale.py

prova-taleld-pacchetto-parametrico-vm:
	@chmod +x strumenti/prova-taleld-pacchetto-parametrico-vm.py
	python3 strumenti/prova-taleld-pacchetto-parametrico-vm.py

verifica-grafo-metadati-tale:
	@chmod +x strumenti/verifica-grafo-metadati-tale.py
	python3 strumenti/verifica-grafo-metadati-tale.py

prova-taleld-grafo-metadati-vm:
	@chmod +x strumenti/prova-taleld-grafo-metadati-vm.py
	python3 strumenti/prova-taleld-grafo-metadati-vm.py

verifica-ordinamento-topologico-tale:
	@chmod +x strumenti/verifica-ordinamento-topologico-tale.py
	python3 strumenti/verifica-ordinamento-topologico-tale.py

prova-taleld-ordinamento-topologico-vm:
	@chmod +x strumenti/prova-taleld-ordinamento-topologico-vm.py
	python3 strumenti/prova-taleld-ordinamento-topologico-vm.py

verifica-piano-parametrico-tale:
	@chmod +x strumenti/verifica-piano-parametrico-tale.py
	python3 strumenti/verifica-piano-parametrico-tale.py

prova-taleld-piano-parametrico-vm:
	@chmod +x strumenti/prova-taleld-piano-parametrico-vm.py
	python3 strumenti/prova-taleld-piano-parametrico-vm.py

verifica-pacchetto-topologico-tale:
	@chmod +x strumenti/verifica-pacchetto-topologico-tale.py
	python3 strumenti/verifica-pacchetto-topologico-tale.py

prova-taleld-pacchetto-topologico-vm:
	@chmod +x strumenti/prova-taleld-pacchetto-topologico-vm.py
	python3 strumenti/prova-taleld-pacchetto-topologico-vm.py

verifica-emissione-generale-tale:
	@chmod +x strumenti/verifica-emissione-generale-tale.py
	python3 strumenti/verifica-emissione-generale-tale.py

verifica-ri-minima-tale:
	@chmod +x strumenti/verifica-ri-minima-tale.py
	python3 strumenti/verifica-ri-minima-tale.py

prova-talec-ri-minima-vm:
	@chmod +x strumenti/prova-talec-ri-minima-vm.py
	python3 strumenti/prova-talec-ri-minima-vm.py

compila:
	@test -n "$(SORGENTE)" || { echo "FAIL: specificare SORGENTE=file.tale"; exit 2; }
	@test -n "$(USCITA)" || { echo "FAIL: specificare USCITA=programma"; exit 2; }
	@test -z "$(PROFILO)" || { echo "FAIL: PROFILO non è più un'opzione: talec riconosce il sorgente"; exit 2; }
	python3 strumenti/talec.py "$(SORGENTE)" -o "$(USCITA)"

prova-taleld-emissione-generale-vm:
	@chmod +x strumenti/prova-taleld-emissione-generale-vm.py
	python3 strumenti/prova-taleld-emissione-generale-vm.py

prova-talec-passaggio-aggregati-vm: prova-talec-funzioni-vm

# F2b-12: aggregato seed-vm (richiede Darwin arm64).
verifica-onda-f-vm: seed-run-talec seed-run-talec-talo seed-run-taleld-strutturato \
	verifica-seed-lower-talec verifica-seed-lower-taleld-strutturato prova-talec-e2e-vm \
	prova-talec-ri-minima-vm
	@echo "verifica-onda-f-vm OK"

# Encode catalogo oltre exit42 in Seed (host). NON prodotto; NON bump C2.
prova-taleas-catalogo:
	@test -f strumenti/prova-taleas-catalogo.py || { \
		echo "FAIL: manca strumenti/prova-taleas-catalogo.py (Slice 3)"; \
		exit 1; \
	}
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	python3 strumenti/prova-taleas-catalogo.py

prova-taleld-exit42:
	@test -f strumenti/prova-taleld-exit42.py || { \
		echo "FAIL: manca strumenti/prova-taleld-exit42.py (Binario F)"; \
		exit 1; \
	}
	python3 strumenti/prova-taleld-exit42.py

prova-exit42-run:
	@chmod +x strumenti/prova-exit42-run.py
	python3 strumenti/prova-exit42-run.py

# Smoke C3d: VM macchina + taleld.seedbc → cmp golden; firma+run → 42.
# Fallisce con messaggio chiaro se manca seed-vm.macho.pre.bin (C3b).
seed-run-taleld:
	@test -f strumenti/seed-run-taleld.sh || { \
		echo "FAIL: manca strumenti/seed-run-taleld.sh (smoke C3d)"; \
		exit 1; \
	}
	@chmod +x strumenti/seed-run-taleld.sh
	./strumenti/seed-run-taleld.sh

exit42-ref:
	@chmod +x strumenti/macho42-ref.py
	python3 strumenti/macho42-ref.py --run
