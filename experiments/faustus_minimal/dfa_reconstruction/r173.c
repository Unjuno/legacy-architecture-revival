#include <stdint.h>
typedef float vec __attribute__((vector_size(16)));
void learned(const vec *t, const char *x, unsigned n, uint8_t *out) {
    for (unsigned i=0; i<64; ++i) {
        vec h = {1,0,0,0};
        for (unsigned j=0; j<n; ++j) {
            const vec *w = t + 4*(*x++=='b');
            h = (w[0]*h[0]+w[1]*h[1]) + (w[2]*h[2]+w[3]*h[3]);
        }
        vec y = h*t[8];
        out[i] = (y[0]+y[1])+(y[2]+y[3])>=0.5f;
    }
}
