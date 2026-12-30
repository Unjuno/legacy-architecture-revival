#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

/* Scaled forward-backward Baum-Welch for a byte-symbol WFA. */
int bw_fit(const uint8_t *data, const uint64_t *offsets, size_t nseq,
           int states, int alphabet, int iterations, double pseudocount,
           double *pi, double *stop, double *trans, double *trace) {
    if (!data || !offsets || states < 1 || alphabet < 1 || iterations < 1) return 1;
    size_t ss=(size_t)states*states, as=(size_t)alphabet*ss;
    double *ic=calloc((size_t)states,sizeof(double));
    double *sc=calloc((size_t)states,sizeof(double));
    double *tc=calloc(as,sizeof(double));
    if (!ic || !sc || !tc) { free(ic); free(sc); free(tc); return 2; }
    for (int it=0; it<iterations; ++it) {
        memset(ic,0,(size_t)states*sizeof(double));
        memset(sc,0,(size_t)states*sizeof(double));
        memset(tc,0,as*sizeof(double));
        double ll=0.0;
        for (size_t q=0; q<nseq; ++q) {
            size_t begin=(size_t)offsets[q], end=(size_t)offsets[q+1], len=end-begin;
            double *f=malloc((len+1)*(size_t)states*sizeof(double));
            double *scale=malloc((len+1)*sizeof(double));
            if (!f || !scale) { free(f); free(scale); free(ic); free(sc); free(tc); return 3; }
            memcpy(f,pi,(size_t)states*sizeof(double)); scale[0]=1.0;
            for (size_t t=0; t<len; ++t) {
                int sym=(int)data[begin+t];
                double z=0.0;
                for (int j=0;j<states;++j) {
                    double v=0.0;
                    for (int i=0;i<states;++i) v += f[t*(size_t)states+i]*trans[(size_t)sym*ss+(size_t)i*states+j];
                    f[(t+1)*(size_t)states+j]=v; z+=v;
                }
                if (!(z>0.0) || !isfinite(z)) { free(f); free(scale); free(ic); free(sc); free(tc); return 4; }
                scale[t+1]=z; ll+=log(z);
                for (int j=0;j<states;++j) f[(t+1)*(size_t)states+j]/=z;
            }
            double term=0.0;
            for (int i=0;i<states;++i) term+=f[len*(size_t)states+i]*stop[i];
            if (!(term>0.0) || !isfinite(term)) { free(f); free(scale); free(ic); free(sc); free(tc); return 5; }
            ll+=log(term);
            for (int i=0;i<states;++i) sc[i]+=f[len*(size_t)states+i]*stop[i]/term;
            double *bnext=malloc((size_t)states*sizeof(double));
            double *bprev=malloc((size_t)states*sizeof(double));
            if (!bnext || !bprev) { free(f); free(scale); free(bnext); free(bprev); free(ic); free(sc); free(tc); return 6; }
            memcpy(bnext,stop,(size_t)states*sizeof(double));
            for (size_t rev=0; rev<len; ++rev) {
                size_t t=len-1-rev; int sym=(int)data[begin+t]; double z=scale[t+1];
                for (int i=0;i<states;++i) {
                    double v=0.0;
                    for (int j=0;j<states;++j) {
                        size_t ai=(size_t)sym*ss+(size_t)i*states+j;
                        double xi=f[t*(size_t)states+i]*trans[ai]*bnext[j]/(z*term);
                        tc[ai]+=xi;
                        v+=trans[ai]*bnext[j];
                    }
                    bprev[i]=v/z;
                }
                double *tmp=bnext; bnext=bprev; bprev=tmp;
            }
            for (int i=0;i<states;++i) ic[i]+=pi[i]*bnext[i]/term;
            free(f); free(scale); free(bnext); free(bprev);
        }
        trace[it]=ll;
        double isum=0.0;
        for (int i=0;i<states;++i) isum+=ic[i];
        if (!(isum>0.0) || !isfinite(isum)) { free(ic); free(sc); free(tc); return 7; }
        for (int i=0;i<states;++i) pi[i]=ic[i]/isum;
        for (int i=0;i<states;++i) {
            double denom=sc[i];
            for (int sym=0;sym<alphabet;++sym)
                for (int j=0;j<states;++j) denom+=tc[(size_t)sym*ss+(size_t)i*states+j];
            double prior=pseudocount*((double)alphabet*(double)states+1.0);
            if (!(denom+prior>0.0) || !isfinite(denom+prior)) { free(ic); free(sc); free(tc); return 8; }
            stop[i]=(sc[i]+pseudocount)/(denom+prior);
            for (int sym=0;sym<alphabet;++sym)
                for (int j=0;j<states;++j) {
                    size_t ai=(size_t)sym*ss+(size_t)i*states+j;
                    trans[ai]=(tc[ai]+pseudocount)/(denom+prior);
                }
        }
    }
    double final_ll=0.0;
    for (size_t q=0;q<nseq;++q) {
        size_t begin=(size_t)offsets[q],end=(size_t)offsets[q+1],len=end-begin;
        double *v=malloc((size_t)states*sizeof(double)); if (!v) { free(ic);free(sc);free(tc);return 9; }
        memcpy(v,pi,(size_t)states*sizeof(double));
        double logscale=0.0;
        for(size_t t=0;t<len;++t){int sym=data[begin+t];double z=0.0;
            for(int j=0;j<states;++j){double x=0.0;for(int i=0;i<states;++i)x+=v[i]*trans[(size_t)sym*ss+(size_t)i*states+j];v[j]=x;z+=x;}
            if(!(z>0.0)||!isfinite(z)){free(v);free(ic);free(sc);free(tc);return 10;}
            for(int j=0;j<states;++j)v[j]/=z;logscale+=log(z);
        }
        double term=0.0;for(int i=0;i<states;++i)term+=v[i]*stop[i];
        if(!(term>0.0)||!isfinite(term)){free(v);free(ic);free(sc);free(tc);return 11;}
        final_ll+=logscale+log(term);free(v);
    }
    trace[iterations]=final_ll;
    free(ic);free(sc);free(tc);return 0;
}
