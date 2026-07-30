/* SPDX-License-Identifier: BSD-3-Clause */
#ifndef TALE_FONDAZIONE_LE_H
#define TALE_FONDAZIONE_LE_H

#include <stddef.h>
#include <stdint.h>

/* Lettura/scrittura little-endian e controlli overflow (Fase 1). */

int tale_le_u16_leggi(const uint8_t *buf, size_t len, size_t off, uint16_t *out);
int tale_le_u32_leggi(const uint8_t *buf, size_t len, size_t off, uint32_t *out);
int tale_le_u64_leggi(const uint8_t *buf, size_t len, size_t off, uint64_t *out);

int tale_le_u16_scrivi(uint8_t *buf, size_t len, size_t off, uint16_t v);
int tale_le_u32_scrivi(uint8_t *buf, size_t len, size_t off, uint32_t v);
int tale_le_u64_scrivi(uint8_t *buf, size_t len, size_t off, uint64_t v);

/* 1 se a+b supera il massimo del tipo (overflow); 0 altrimenti. */
int tale_overflow_add_u32(uint32_t a, uint32_t b, uint32_t *somma);
int tale_overflow_add_u64(uint64_t a, uint64_t b, uint64_t *somma);
int tale_overflow_add_size(size_t a, size_t b, size_t *somma);

#endif /* TALE_FONDAZIONE_LE_H */
