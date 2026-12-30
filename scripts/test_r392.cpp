// Exercise collisions, repeated reads and stamp reuse independent of DFS.
#define R367_LIBRARY
#define R391
#define R392
#include "r367.cpp"
int main() {
    Search s;
    Search::Slot slots[128]={};
    s.slots=slots;
    for(unsigned i=1;i<=256;i++) {
        s.visited=i;
        for(unsigned j=0;j<48;j++) {
            unsigned key=(i+j*53)%2560;
            auto& g=s.lookup(key);
            assert(g.stamp!=s.visited);
            g={s.visited,{int(key),int(j)}};
        }
        for(int j=47;j>=0;j--) {
            unsigned key=(i+j*53)%2560;
            const auto& g=s.lookup(key);
            assert(g.stamp==s.visited && g.weight[0]==int(key) && g.weight[1]==j);
        }
    }
}
