# Makefile — documentazione + fondazione binaria Fase 1 (C99 in src/)
.PHONY: help docs-check agent-check test clean all

CC ?= cc
CFLAGS ?= -std=c99 -Wall -Wextra -Werror -O2 -Isrc
BUILD := build
PROVA := $(BUILD)/prova_fase1
LIB_SRCS := src/fondazione/le.c src/aarch64/encode.c src/talo/talo.c src/macho/macho.c

help:
	@echo "Target disponibili:"
	@echo "  make docs-check   — valida documentazione"
	@echo "  make agent-check  — verifica ambiente agentic"
	@echo "  make test         — prove Fase 1 sotto src/"
	@echo "  make clean        — rimuove build/"

docs-check:
	@chmod +x strumenti/valida-docs.sh
	./strumenti/valida-docs.sh

agent-check:
	@chmod +x strumenti/agent-check.sh
	./strumenti/agent-check.sh

all: test

$(BUILD):
	mkdir -p $(BUILD)

$(PROVA): $(LIB_SRCS) src/prove/prova_fase1.c | $(BUILD)
	$(CC) $(CFLAGS) -o $@ $(LIB_SRCS) src/prove/prova_fase1.c

test: $(PROVA)
	$(PROVA)

clean:
	rm -rf $(BUILD)
