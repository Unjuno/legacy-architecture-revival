#include "closures_r511.hpp"
map<unsigned,Row> witness;
int main(){
    auto store=[](Row in,const auto& keys,int count,int){
        for(int j=0;j<count;j++) witness.emplace(keys[j],in);
    };
    visit(0,{},store);
    cout<<total<<" "<<valid<<" "<<witness.size()<<"\n";
    for(auto [key,row]:witness){
        cout<<key;
        for(int a:row) cout<<" "<<a;
        cout<<"\n";
    }
}
