#define R420_LIBRARY
#include "r419.cpp"
int main(){
    array<double,3> x;
    while(cin.read(reinterpret_cast<char*>(&x),sizeof(x))){
        Policy p;
        build_rates(80,x,p,{});
        cout.write(reinterpret_cast<const char*>(&p),sizeof(p));
    }
    assert(cin.eof() && !cin.gcount());
}
