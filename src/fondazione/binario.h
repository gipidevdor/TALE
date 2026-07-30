#ifndef TALE_FONDAZIONE_BINARIO_H
#define TALE_FONDAZIONE_BINARIO_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

/* Lettura/scrittura little-endian con controllo limiti (PNT-0001 Fase 1). */

bool tale_legge_u16_le(const uint8_t *buf, size_t len, size_t off, uint16_t *out);
bool tale_legge_u32_le(const uint8_t *buf, size_t len, size_t off, uint32_t *out);
bool tale_legge_u64_le(const uint8_t *buf, size_t len, size_t off, uint64_t *out);

bool tale_scrive_u16_le(uint8_t *buf, size_t len, size_t off, uint16_t v);
bool tale_scrive_u32_le(uint8_t *buf, size_t len, size_t off, uint32_t v);
bool tale_scrive_u64_le(uint8_t *buf, size_t len, size_t off, uint64_t v);

/* Somma controllata: true se *acc += add non overflowa size_t. */
bool tale_somma_size(size_t *acc, size_t add);

#endif
