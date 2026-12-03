/* PKWARE Data Compression Library (DCL) explode decoder for DATASUS .dbc files.
 * Clean standalone implementation following the public PKWARE DCL format (blast algorithm).
 * Exposes `dbc_explode(in, in_len, out, out_cap, out_len)` returning 0 on success.
 */
#include <stddef.h>
#include <stdint.h>

#define MAXBITS 13
#define MAXWIN 4096

typedef struct {
    const uint8_t *in;
    size_t in_len;
    size_t in_pos;
    int bitbuf;
    int bitcnt;
    uint8_t *out;
    size_t out_cap;
    size_t out_pos;
} state_t;

typedef struct {
    int16_t count[MAXBITS + 1];
    int16_t symbol[256];
} huffman_t;

static int bits(state_t *s, int need) {
    int val = s->bitbuf;
    while (s->bitcnt < need) {
        if (s->in_pos >= s->in_len) return -1;
        val |= (int)(s->in[s->in_pos++]) << s->bitcnt;
        s->bitcnt += 8;
    }
    s->bitbuf = val >> need;
    s->bitcnt -= need;
    return val & ((1 << need) - 1);
}

static int construct(huffman_t *h, const uint8_t *rep, int n) {
    int16_t length[256];
    int16_t offs[MAXBITS + 1];
    int symbol = 0;
    for (int i = 0; i < n; i++) {
        int len = rep[i] & 0xf;
        int cnt = (rep[i] >> 4) + 1;
        while (cnt--) length[symbol++] = (int16_t)len;
    }
    for (int len = 0; len <= MAXBITS; len++) h->count[len] = 0;
    for (int i = 0; i < symbol; i++) h->count[length[i]]++;
    if (h->count[0] == symbol) return 0;
    int left = 1;
    for (int len = 1; len <= MAXBITS; len++) {
        left <<= 1;
        left -= h->count[len];
        if (left < 0) return -1;
    }
    offs[1] = 0;
    for (int len = 1; len < MAXBITS; len++) {
        offs[len + 1] = offs[len] + h->count[len];
    }
    for (int i = 0; i < symbol; i++) {
        if (length[i] != 0) h->symbol[offs[length[i]]++] = (int16_t)i;
    }
    return left;
}

static int decode(state_t *s, const huffman_t *h) {
    int len = 1, code = 0, first = 0, index = 0;
    int bitbuf = s->bitbuf, left = s->bitcnt, next = 1;
    for (;;) {
        while (left--) {
            code |= (bitbuf & 1) ^ 1;
            bitbuf >>= 1;
            int count = h->count[next];
            if (code < first + count) {
                s->bitbuf = bitbuf;
                s->bitcnt = (s->bitcnt - len) & 7;
                return h->symbol[index + (code - first)];
            }
            index += count;
            first += count;
            first <<= 1;
            code <<= 1;
            len++;
            next++;
        }
        left = (MAXBITS + 1) - len;
        if (left == 0) break;
        if (s->in_pos >= s->in_len) return -1;
        bitbuf = s->in[s->in_pos++];
        if (left > 8) left = 8;
    }
    return -1;
}

static int emit_byte(state_t *s, uint8_t b) {
    if (s->out_pos >= s->out_cap) return -1;
    s->out[s->out_pos++] = b;
    return 0;
}

int dbc_explode(
    const uint8_t *in_buf,
    size_t in_len,
    uint8_t *out_buf,
    size_t out_cap,
    size_t *out_len
) {
    static const uint8_t litlen[] = {
        11, 124, 8, 7, 28, 7, 188, 13, 76, 4, 10, 8, 12, 10, 12, 10, 8, 23, 8,
        9, 7, 6, 7, 8, 7, 6, 55, 8, 23, 24, 12, 11, 7, 9, 11, 12, 6, 7, 22, 5,
        7, 24, 6, 11, 9, 6, 7, 22, 7, 11, 38, 7, 9, 8, 25, 11, 8, 11, 9, 12,
        8, 12, 5, 38, 5, 38, 5, 11, 7, 5, 6, 21, 6, 10, 53, 8, 7, 24, 10, 27,
        44, 253, 253, 253, 252, 252, 252, 13, 12, 45, 12, 45, 12, 61, 12, 45,
        44, 173
    };
    static const uint8_t lenlen[] = {2, 35, 36, 53, 38, 23};
    static const uint8_t distlen[] = {2, 20, 53, 230, 247, 151, 248};
    static const int16_t base[16] = {
        3, 2, 4, 5, 6, 7, 8, 9, 10, 12, 16, 24, 40, 72, 136, 264
    };
    static const uint8_t extra[16] = {
        0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8
    };

    if (in_len < 2) return -1;
    int lit = in_buf[0];
    int dict = in_buf[1];
    if (lit > 1 || dict < 4 || dict > 6) return -2;

    huffman_t litcode, lencode, distcode;
    construct(&litcode, litlen, sizeof(litlen));
    construct(&lencode, lenlen, sizeof(lenlen));
    construct(&distcode, distlen, sizeof(distlen));

    state_t s;
    s.in = in_buf + 2;
    s.in_len = in_len - 2;
    s.in_pos = 0;
    s.bitbuf = 0;
    s.bitcnt = 0;
    s.out = out_buf;
    s.out_cap = out_cap;
    s.out_pos = 0;

    for (;;) {
        int bit = bits(&s, 1);
        if (bit < 0) return -3;
        if (bit) {
            int symbol = decode(&s, &lencode);
            if (symbol < 0) return -4;
            int ex = extra[symbol];
            int eb = ex ? bits(&s, ex) : 0;
            if (eb < 0) return -3;
            int len = base[symbol] + eb;
            if (len == 519) break;

            int dsym = decode(&s, &distcode);
            if (dsym < 0) return -4;
            int dbits = (len == 2) ? 2 : dict;
            int dlow = bits(&s, dbits);
            if (dlow < 0) return -3;
            size_t dist = (size_t)((dsym << dbits) + dlow + 1);
            if (dist > s.out_pos || dist > MAXWIN) return -5;
            while (len--) {
                uint8_t b = s.out[s.out_pos - dist];
                if (emit_byte(&s, b) < 0) return -6;
            }
        } else {
            int symbol = lit ? decode(&s, &litcode) : bits(&s, 8);
            if (symbol < 0) return -3;
            if (emit_byte(&s, (uint8_t)symbol) < 0) return -6;
        }
    }

    *out_len = s.out_pos;
    return 0;
}
