# SPDX-License-Identifier: Apache-2.0
.PHONY: prova esempi compilatore rilettura unita

COMPILATORE := talec $(wildcard tale/*.py compilatore/*.tale)

prova:
	python3 -B -m unittest discover -s prove -v

esempi: $(patsubst esempi/%.tale,build/%,$(wildcard esempi/*.tale))

compilatore: $(patsubst compilatore/%.tale,build/compilatore/%,$(wildcard compilatore/*.tale))

rilettura:
	python3 -B -m tale.generazioni

build/%: esempi/%.tale $(COMPILATORE)
	@mkdir -p "$(@D)"
	./talec "$<" -o "$@"

build/compilatore/utf8 build/compilatore/espandi build/compilatore/ordina build/compilatore/componi \
build/compilatore/richieste build/compilatore/arena build/compilatore/confini: PROFILO := --nastro

build/compilatore/%: compilatore/%.tale $(COMPILATORE)
	@mkdir -p "$(@D)"
	./talec "$<" $(PROFILO) -o "$@"

unita:
	swift strumenti/unita.swift
