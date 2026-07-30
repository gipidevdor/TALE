# Makefile — documentazione + fondazione binaria Fase 1 (C99)
.PHONY: help docs-check agent-check test clean all

CC ?= cc
CFLAGS ?= -std=c99 -Wall -Wextra -Werror -pedantic -O0 -g

BUILD := build
PROVA := $(BUILD)/prova_fase1

OBJS := \
	$(BUILD)/binario.o \
	$(BUILD)/codifica.o \
	$(BUILD)/intestazione.o \
	$(BUILD)/stub.o

help:
	@echo "Target disponibili:"
	@echo "  make docs-check   — valida documentazione"
	@echo "  make agent-check  — verifica ambiente agentic"
	@echo "  make test         — build + prove Fase 1"
	@echo "  make clean        — rimuove build/"
	@echo "  make help         — questo messaggio"

docs-check:
	@chmod +x strumenti/valida-docs.sh
	./strumenti/valida-docs.sh

agent-check:
	@chmod +x strumenti/agent-check.sh
	./strumenti/agent-check.sh

all: test

test: $(PROVA)
	$(PROVA)

$(BUILD):
	mkdir -p $(BUILD)

$(BUILD)/binario.o: src/fondazione/binario.c src/fondazione/binario.h | $(BUILD)
	$(CC) $(CFLAGS) -c -o $@ src/fondazione/binario.c

$(BUILD)/codifica.o: src/aarch64/codifica.c src/aarch64/codifica.h | $(BUILD)
	$(CC) $(CFLAGS) -c -o $@ src/aarch64/codifica.c

$(BUILD)/intestazione.o: src/talo/intestazione.c src/talo/intestazione.h src/fondazione/binario.h | $(BUILD)
	$(CC) $(CFLAGS) -c -o $@ src/talo/intestazione.c

$(BUILD)/stub.o: src/macho/stub.c src/macho/stub.h | $(BUILD)
	$(CC) $(CFLAGS) -c -o $@ src/macho/stub.c

$(PROVA): $(OBJS) src/prove/prova_fase1.c | $(BUILD)
	$(CC) $(CFLAGS) -o $@ src/prove/prova_fase1.c $(OBJS)

clean:
	rm -rf $(BUILD)
