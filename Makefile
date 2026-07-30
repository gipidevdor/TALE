# Makefile — target di supporto (nessun build compilatore finché manca prodotto TALE)
.PHONY: help docs-check agent-check exit42-ref verifica-vettori verifica-decode verifica-talo verifica-negativi verifica-seed verifica-onda-c prova-taleas-exit42 prova-taleas-catalogo prova-taleld-exit42 prova-exit42-run verifica-seedbc verifica-seed-lower verifica-seed-lower-prodotto verifica-seed-lower-hex-e2 verifica-abbassa-host seed-run-taleas seed-run-taleld

# Contratto smoke ↔ seed-vm (C3b VMmacho; stile path fissi come writer-* in nucleo):
#   VM pre-firma:  src/bootstrap/nucleo/seed-vm.macho.pre.bin
#   Seedbc ingresso (NUL path in VM): /tmp/tale-seed-vm.seedbc
#   Uscita HALT (buffer Elenco[Byte]): /tmp/tale-seed-vm.out
#   Exit status processo VM: 0 su halt OK; ≠0 su trappola
# Host (questo target): stage seedbc → path fisso; firma ad hoc; esegue; cmp vs golden.
SEED_VM_PRE      := src/bootstrap/nucleo/seed-vm.macho.pre.bin
SEEDBC_TALEAS    := src/seed/taleas.seedbc.bin
GOLDEN_TALO      := docs/normativa/vettori/exit42.talo.bin
SEED_VM_RUN      := build/seed-vm-run
SEED_VM_SEEDBC   := /tmp/tale-seed-vm.seedbc
SEED_VM_OUT      := /tmp/tale-seed-vm.out

help:
	@echo "Target disponibili:"
	@echo "  make docs-check        — valida documentazione"
	@echo "  make agent-check       — completezza ambiente agentic"
	@echo "  make verifica-vettori  — coerenza golden TALO/A64"
	@echo "  make verifica-decode   — encode↔decode A64 (catalogo / exit42)"
	@echo "  make verifica-talo     — validatore TALO v1 + corpus negativo (PNT-0002)"
	@echo "  make verifica-negativi — corpus negativo A64/TALO/Mach-O"
	@echo "  make verifica-seed     — lessico TALE-Seed nei .seed (non esegue Seed)"
	@echo "  make verifica-seedbc   — formato seedbc header/opcode (non esegue VM)"
	@echo "  make verifica-seed-lower — oracolo .seed→seedbc ≡ golden (D4; non taleas/taleld)"
	@echo "  make verifica-seed-lower-prodotto — abbassa@seed-vm ≡ taleas.seedbc (E4/E5; macOS arm64)"
	@echo "  make verifica-seed-lower-hex-e2 — nuclei hex E2 intermedio (deprecato; macOS arm64)"
	@echo "  make verifica-abbassa-host — ponte host: Abbassa(taleas) ≡ golden (E3; NON prodotto)"
	@echo "  make verifica-onda-c   — esegue Seed exit42 vs golden (oracolo; non taleas/taleld)"
	@echo "  make seed-run-taleas   — VM + taleas.seedbc → cmp exit42.talo.bin (macOS arm64)"
	@echo "  make seed-run-taleld   — VM + taleld.seedbc → cmp macho pre + run 42 (macOS arm64)"
	@echo "  make prova-taleas-exit42 — ramo taleas → exit42.talo.bin (oracolo)"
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
