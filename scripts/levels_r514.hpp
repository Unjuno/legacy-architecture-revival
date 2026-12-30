#pragma once
#include <cstring>
// Trusted R513 payload. No per-fit index outside the serialized bytes.
vector<unsigned char> payload;
constexpr auto coefficients(){
    array<array<uint16_t,6>,12> c{};
    for(int i=1;i<12;i++) for(int j=0;j<6;j++)
        c[i][j]=c[i-1][j]+(j?c[i-1][j-1]:1);
    return c;
}
constexpr auto coeff=coefficients();

int address(const X& x){
    auto [gap,rel,a,b,c,d,e,f]=x;
    if(rel) return 924+((b*6+e)*6+c-2)*6+f-2;
    if(gap!=abs(c-f)) f=-f;
    int s=b+e;
    int t=a+e;
    return coeff[b][0]+coeff[s+1][1]+coeff[s+(a-b+c)/2+2][2]+
           coeff[t+3][3]+coeff[t+(d-e+f)/2+4][4]+coeff[a+d+5][5];
}
template<class T> T read_at(int pos){
    T v;
    assert(pos>=0 && size_t(pos)+sizeof(v)<=payload.size());
    memcpy(&v,payload.data()+pos,sizeof(v));
    return v;
}
int lookup_level(const X& x,int k){
    int id=address(x);
    int base=2+10*(id/64);
    uint64_t bitmap=read_at<uint64_t>(base+2);
    uint64_t bit=uint64_t(1)<<(id%64);
    if(!(bitmap&bit)) return 0;
    int row=read_at<uint16_t>(base)+__builtin_popcountll(bitmap&(bit-1));
    int mask=payload.at(352+row);
    if(!(mask>>k&1)) return 0;
    int n=read_at<uint16_t>(0);
    int start=352+n;
    int pos=read_at<uint16_t>(start+2*(row/16))+pop(mask&((1<<k)-1));
#ifdef R515
    // Count preceding masks in this 16-row chunk. Unused bytes
    // in the final chunk may overlap offsets and are masked out.
    int p=352+(row&~15);
    int shift=(row&7)*8;
    uint64_t prior=(uint64_t(1)<<shift)-1;
    uint64_t upper=uint64_t(0)-uint64_t((row>>3)&1);
    pos+=__builtin_popcountll(read_at<uint64_t>(p)&(prior|upper));
    pos+=__builtin_popcountll(read_at<uint64_t>(p+8)&(prior&upper));
#else
    for(int j=row&~15;j<row;j++) pos+=pop(payload[352+j]);
#endif
    int offset=7*pos;
    uint16_t val=read_at<uint16_t>(start+2*((n+15)/16)+offset/8);
    return 1+((val>>(offset%8))&127);
}
