// Enumerate every multiset of nine oriented comparisons. Weight 19 per match.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
using Row = array<long long,48>;
Row factors[26];
int path[9];
long long visited;

void visit(const Row& w, int depth, int first) {
    if (depth==9) {
        ++visited;
        long long sum=0, best=0;
        int target=-1;
        for (int i=0;i<48;++i) {
            sum+=w[i];
            if(w[i]>best) {best=w[i]; target=i;}
        }
        if (2*best>99*(sum-best)) {
            for(int x:path) cout<<x<<' ';
            cout<<target<<' '<<best<<' '<<sum-best<<'\n';
        }
        return;
    }
    for(int x=first;x<26;++x) {
        Row next;
        for(int i=0;i<48;++i) next[i]=w[i]*factors[x][i];
        path[depth]=x;
        visit(next,depth+1,x);
    }
}

int main() {
    for(int x=0;x<26;++x) {
        int ternary=x<13?x:x+1;
        int v[]={ternary/9-1,ternary/3%3-1,ternary%3-1};
        array<int,3> perm={0,1,2};
        int i=0;
        do {
            for(int mask=0;mask<8;++mask) {
                for(int j=0;j<3;++j) if(v[perm[j]]) {
                    int sign=(mask&(4>>j))?1:-1;
                    factors[x][i++]=v[perm[j]]*sign>0?19:1;
                    break;
                }
            }
        } while(next_permutation(perm.begin(),perm.end()));
        assert(i==48);
    }
    Row start;
    start.fill(1);
    visit(start,0,0);
    cerr<<visited<<"\n";
}
