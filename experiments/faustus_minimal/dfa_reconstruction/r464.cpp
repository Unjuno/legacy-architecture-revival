// Paired H-only timing diagnostic. Input and output format from R444.
#define R444_LIBRARY
#include "r443.cpp"

constexpr int rows = 250;
struct Arm {
    Buffer data;
    vector<Node> tree;
    vector<Policy> out;
    vector<Trace> trace;
    long long setup, ns = 0;
    int bypass = 0;

    void init(const char* grid, const char* count, const char* path) {
        auto start = Clock::now();
        out.resize(rows);
        trace.resize(rows);
        restore(grid, data, 267754);
        restore(path, tree, stoi(count));
        setup = elapsed(start);
    }

    void run(const vector<Rates>& grid, const vector<Tape>& tape) {
        auto start = Clock::now();
        for (int i=0; i<rows; ++i) {
            auto t = grid[i];
            if (t[0]<=3) build_rates(80,t,out[i],tree);
            else {
                auto k = quantize(t,'H');
                if (k[1]==10 || k[1]==27) {
                    ++bypass;
                    build_rates(80,k,out[i],{});
                } else {
                    int bin = k[1]==2 ? 0 : k[1]==9 ? 1 : 2;
                    decode443(data,(int((k[0]-3)*2)*3+bin)*59+int((k[2]-1)*2),out[i]);
                }
            }
            trace[i] = execute424(out[i],tape[i]);
        }
        ns += elapsed(start);
    }
};

int main(int argc, char** argv) {
    assert(argc==7);
    int h = stoi(argv[2]);
    assert(h==1 || h==2 || h==4);
    vector<Rates> grid(rows);
    vector<Tape> tape(rows);
    Arm arms[2];
    for (int i=0; i<2; ++i) arms[i].init(argv[1],argv[3+2*i],argv[4+2*i]);
    for (int b=0; b<320*h; ++b) {
        cin.read(reinterpret_cast<char*>(grid.data()),sizeof(Rates)*rows);
        cin.read(reinterpret_cast<char*>(tape.data()),sizeof(Tape)*rows);
        assert(cin);
        arms[b%2].run(grid,tape);
        arms[1-b%2].run(grid,tape);
        for (auto& arm : arms) {
            emit_rows(arm.out);
            emit_rows(arm.trace);
        }
    }
    for (auto& arm : arms) {
        auto start = Clock::now();
        Buffer().swap(arm.data);
        vector<Node>().swap(arm.tree);
        arm.ns += elapsed(start);
        cerr << arm.setup << " " << arm.ns << " " << arm.bypass << "\n";
    }
}
