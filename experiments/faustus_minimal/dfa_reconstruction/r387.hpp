#pragma once
#include <fstream>
struct Head387 {
    float w[511][32],v[32][511],b[32],c[511];
    void load(const char* path) {
        std::ifstream in(path,std::ios::binary);
        in.read(reinterpret_cast<char*>(this),sizeof(*this));
        assert(in && in.peek()==EOF);
    }
    void predict(const int* trace,int* out) const {
        double h[32]={};
        for(int j=0;j<36;j++)
            for(int k=0;k<32;k++)
                h[k]+=(2*trace[2*j+1]-1)*double(w[trace[2*j]][k]);
        for(int q=0;q<511;q++){
            double score=c[q];
            for(int k=0;k<32;k++) score+=std::max(0.,h[k]+b[k])*v[k][q];
            out[q]=score>=0;
        }
        for(int j=0;j<36;j++) out[trace[2*j]]=-1;
    }
};

static int disagreement387(const unsigned char* row,const int* predictions) {
    unsigned char state[511]={};
    int errors=0;
    for(int q=0;q<511;q++){
        if(q) state[q]=row[1+2*state[(q-1)/2]+(q-1)%2];
        errors+=predictions[q]>=0 && predictions[q]!=((row[11]>>state[q])&1);
    }
    return errors;
}
