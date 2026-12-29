// Independent flat census over all subsets of the 28 forward arcs.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
int count(unsigned x){return __builtin_popcount(x);}
static bool used[1<<23];
int main(){
    int total=0,valid=0,keys=0;
    for(unsigned m=0;m<(1u<<28);m++){
        int a[8]={},b[8]={},links=0;
        unsigned rest=m;
        bool ok=true;
        for(int i=1;i<8 && ok;i++){
            a[i]=rest&((1<<i)-1);
            rest>>=i;
            int indirect=0;
            for(int x=a[i];x;x&=x-1) indirect|=a[__builtin_ctz(x)];
            if(indirect&~a[i]) ok=false;
            links+=count(a[i]&~indirect);
        }
        if(!ok) continue;
        total++;
        if(count(m)<14 || links>14) continue;
        valid++;
        for(int i=0;i<8;i++) for(int j=0;j<i;j++) b[j]|=((a[i]>>j)&1)<<i;
        for(int i=0;i<8;i++) for(int j=i+1;j<8;j++){
            int rel=a[j]>>i&1;
            if(rel && (!(a[j]&b[i]) || count(m)==14)) continue;
            int x=abs(count(a[i])+count(b[j])-count(a[j])-count(b[i]));
            x=2*x+rel;
            for(int side=0;side<2;side++){
                int* p=side?b:a;
                x=8*x+count(p[i]|p[j]);
                x=8*x+count(p[i]&p[j]);
                x=8*x+abs(count(p[i])-count(p[j]));
            }
            if(!used[x]){keys++;used[x]=true;}
        }
    }
    printf("%d %d %d\n",total,valid,keys);
    for(int x=0;x<(1<<23);x++) if(used[x]){
        unsigned key=((x>>19)*16u+((x>>18)&1));
        for(int i=15;i>=0;i-=3) key=16*key+((x>>i)&7);
        printf("%u\n",key);
    }
}
