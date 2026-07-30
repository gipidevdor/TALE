# Makefile — target di supporto (nessun build compilatore finché manca prodotto TALE)
.PHONY: help docs-check agent-check exit42-ref

help:
	@echo "Target disponibili:"
	@echo "  make docs-check   — valida documentazione (strumenti/valida-docs.sh)"
	@echo "  make agent-check  — completezza ambiente agentic"
	@echo "  make exit42-ref   — oracolo Mach-O exit 42 (richiede macOS arm64)"
	@echo "  make help         — mostra questo messaggio"

docs-check:
	@chmod +x strumenti/valida-docs.sh
	./strumenti/valida-docs.sh
	@if find src prove -type f \( -name '*.c' -o -name '*.h' -o -name '*.cpp' -o -name '*.rs' -o -name '*.zig' \) 2>/dev/null | grep -q .; then \
		echo "FAIL: sorgenti ospite sotto src/ o prove/ (vietati — PNT-0005: strumenti in TALE)"; \
		find src prove -type f \( -name '*.c' -o -name '*.h' -o -name '*.cpp' -o -name '*.rs' -o -name '*.zig' \) 2>/dev/null; \
		exit 1; \
	fi
	@echo "OK  nessun sorgente ospite C/Zig/Rust sotto src/ o prove/"

agent-check:
	@chmod +x strumenti/agent-check.sh
	./strumenti/agent-check.sh

exit42-ref:
	@chmod +x strumenti/macho42-ref.py
	python3 strumenti/macho42-ref.py --run
