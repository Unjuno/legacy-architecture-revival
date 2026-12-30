#include <stdint.h>
typedef float vec __attribute__((vector_size(16)));

void indexed(const uint8_t *t, const char *x, unsigned n, uint8_t *out) {
    for (unsigned i=0; i<64; ++i) {
        unsigned h = 0;
        for (unsigned j=0; j<n; ++j) h = t[2*h + (*x++=='b')];
        out[i] = (t[8]>>h)&1;
    }
}

void sparse(const uint8_t *t, const char *x, unsigned n, uint8_t *out) {
    for (unsigned i=0; i<64; ++i) {
        unsigned h = 1;
        for (unsigned j=0; j<n; ++j) h = t[2*h + (*x++=='b')];
        out[i] = !!(t[18]&h);
    }
}

// Two row-major 4x4 matrices and a four-element linear readout.
void recurrent(const vec *t, const char *x, unsigned n, uint8_t *out) {
    for (unsigned i=0; i<64; ++i) {
        vec h = {1,0,0,0};
        for (unsigned j=0; j<n; ++j) {
            const vec *w = t + 4*(*x++=='b');
            h = (w[0]*h[0]+w[1]*h[1]) + (w[2]*h[2]+w[3]*h[3]);
        }
        vec y = h*t[8];
        out[i] = (uint8_t)(y[0]+y[1]+y[2]+y[3]);
    }
}
