// SPDX-License-Identifier: Apache-2.0
// Il generatore aggiunge le funzioni pure e la definizione di calcola.
#include <arm_neon.h>
#include <stdint.h>
#include <stdio.h>

typedef uint64x2_t V;
static V calcola(V x, V y);

// Il prodotto delle due metà alte è multiplo di 2^64.
// Le due corsie restano indipendenti anche per ingressi negativi.
static inline V prodotto(V a, V b) {
    uint32x2_t basso_a = vmovn_u64(a), basso_b = vmovn_u64(b);
    uint32x2_t alto_a = vshrn_n_u64(a, 32), alto_b = vshrn_n_u64(b, 32);
    uint32x2_t misto = vmla_u32(vmul_u32(alto_a, basso_b), basso_a, alto_b);
    return vaddq_u64(vmull_u32(basso_a, basso_b), vshll_n_u32(misto, 32));
}

static int esegui(uint32_t n) {
    uint64_t dati[2048], risultati[1024];
    while (n) {
        size_t quanti = n > 1024 ? 1024 : n;
        if (fread(dati, 16, quanti, stdin) != quanti) return 65;
        size_t i = 0;
        for (; i + 1 < quanti; i += 2) {
            uint64x2x2_t coppie = vld2q_u64(dati + 2*i);
            vst1q_u64(risultati + i, calcola(coppie.val[0], coppie.val[1]));
        }
        if (i < quanti) {
            V x = vdupq_n_u64(dati[2*i]);
            V y = vdupq_n_u64(dati[2*i+1]);
            risultati[i] = vgetq_lane_u64(calcola(x, y), 0);
        }
        if (fwrite(risultati, 8, quanti, stdout) != quanti) return 65;
        n -= quanti;
    }
    return fflush(stdout) == 0 ? 0 : 65;
}

int main(void) {
    for (;;) {
        uint32_t n;
        size_t letti = fread(&n, 1, sizeof n, stdin);
        if (!letti && feof(stdin) && !ferror(stdin)) return 0;
        if (letti != sizeof n || n > (1u << 20) || esegui(n)) return 65;
    }
}
