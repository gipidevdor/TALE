# SPDX-License-Identifier: Apache-2.0
.PHONY: prova esempi compilatore unita

COMPILATORE := talec $(wildcard tale/*.py compilatore/*.tale)

prova:
	python3 -B -m unittest discover -s prove -v

esempi: $(patsubst esempi/%.tale,build/%,$(wildcard esempi/*.tale))

compilatore: $(patsubst compilatore/%.tale,build/compilatore/%,$(wildcard compilatore/*.tale))

build/%: esempi/%.tale $(COMPILATORE)
	@mkdir -p "$(@D)"
	./talec "$<" -o "$@"

build/compilatore/%: compilatore/%.tale $(COMPILATORE)
	@mkdir -p "$(@D)"
	./talec "$<" -o "$@"

unita:
	swift strumenti/unita.swift
