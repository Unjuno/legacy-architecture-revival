// Trusted R419 training text in, one selected schedule per leaf out.
#define R420_LIBRARY
#include "r419.cpp"
#include <sstream>

using Rates459 = array<double,3>;

double work459(const Rates459& x,const double* powers,const Policy& p){
    double s=x[0]/100,l=x[1]/100,price=x[2]/100;
    double v[81][3]={};
    for(int n=79;n>=0;--n) for(int e=(n==79);e<=min(1,n);++e){
        int k=p[slot(n,e,80)];
        assert(k>=1 && k<=80-n);
        int early=min(k,max(0,64-n)),late=k-early;
        double zero=powers[early]*powers[65+late];
        double one=zero*(early*s/(1-s)+late*l/(1-l));
        v[n][e]=k+10*price+zero*v[n+k][e]+one*v[n+k][e+1];
    }
    return v[0][0];
}

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    array<Rates459,256> x;
    array<Policy,256> y;
    array<array<double,82>,256> powers;
    for(auto buf:{make_pair((char*)x.data(),sizeof(x)),make_pair((char*)y.data(),sizeof(y)),
                  make_pair((char*)powers.data(),sizeof(powers))})
        cin.read(buf.first,buf.second);
    int count=0;
    cin>>count;
    assert(cin && count>0 && count<=511);
    vector<Node> nodes(count);
    vector<string> text(count);
    vector<vector<int>> groups(count);
    string line;
    getline(cin,line);
    for(int i=0;i<count;++i){
        getline(cin,text[i]);
        istringstream row(text[i]);
        auto& u=nodes[i];
        row>>u.col>>u.left>>u.right>>u.cut;
        assert(row);
        if(u.col<0){
            text[i].resize(row.tellg());
            for(auto& b:u.leaf){
                int k;
                row>>k;
                assert(row && k>0 && k<=80);
                b=k;
            }
        }else assert(u.col<3 && u.left>i && u.right>i && u.left<count && u.right<count);
    }
    for(int r=0;r<256;r++){
        int i=0;
        while(nodes[i].col>=0){
            auto& u=nodes[i];
            i=x[r][u.col]<=u.cut?u.left:u.right;
        }
        groups[i].push_back(r);
    }
    cout<<count<<'\n';
    for(int i=0;i<count;i++){
        auto& u=nodes[i];
        if(u.col>=0){cout<<text[i]<<'\n';continue;}
        auto& rows=groups[i];
        assert(rows.size()>=2);
        auto loss=[&](const Policy& p){
            double sum=0;
            for(int r:rows) sum+=work459(x[r],powers[r].data(),p);
            return sum/rows.size();
        };
        const Policy* best=&u.leaf;
        double value=loss(*best);
        for(int r:rows){
            double cost=loss(y[r]);
            if(cost<value){best=&y[r];value=cost;}
        }
        cout<<text[i];
        for(auto k:*best) cout<<" "<<int(k);
        cout<<'\n';
    }
}
