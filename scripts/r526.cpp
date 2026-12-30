#define R516
#define R519
#define R520
#define R521
#define R524
#define R526
#include "r517.cpp"

struct Case { Task task; Output expected; };
enum Mode {TableByte,TableIndex,Find,MaskByte,MaskIndex};

template<bool full,bool fixed,Mode mode>
Output evaluate(const Case& c,int length){
    int n=fixed?64:length;
    Output out{};
    if constexpr(full) out=acquire_rule(c.task,3,0);
    else out.rule=c.expected.rule;
    auto p=c.task.groups[3].data();
    if constexpr(mode>=MaskByte){
        for(auto& w:out.winners){
            Byte index=chunk_index(out.rule,p,n);
            w=mode==MaskIndex?index:p[index];
            p+=n;
        }
    }else{
        Nibbles table(out.rule);
        VectorScores vec(table);
        for(auto& w:out.winners){
            Byte index=vec.winner_index(p,n);
            if constexpr(mode==TableIndex) w=index;
            if constexpr(mode==TableByte) w=p[index];
            if constexpr(mode==Find) w=find(p,p+n,p[index])-p;
            p+=n;
        }
    }
    return out;
}

struct Arm {
    string name;
    Mode mode;
    Output (*fn)(const Case&,int);
};
template<bool full,bool fixed>
void append(vector<Arm>& arms){
    string prefix=string(full?"full_":"given_")+(fixed?"fixed_":"dynamic_");
    arms.push_back({prefix+"tb",TableByte,evaluate<full,fixed,TableByte>});
    arms.push_back({prefix+"ti",TableIndex,evaluate<full,fixed,TableIndex>});
    arms.push_back({prefix+"find",Find,evaluate<full,fixed,Find>});
    arms.push_back({prefix+"mb",MaskByte,evaluate<full,fixed,MaskByte>});
    arms.push_back({prefix+"mi",MaskIndex,evaluate<full,fixed,MaskIndex>});
}
int main(int argc,char** argv){
    assert(argc==5);
    int n=stoi(argv[4]);
    assert(n==64);
    mt19937 rng(stoi(argv[3]));
    for(int i=0;i<8;i++) logs[i]=log2(sizes[i]);
    ifstream model(argv[1],ios::binary),input(argv[2],ios::binary);
    model.read(reinterpret_cast<char*>(&m),sizeof(m));
    assert(model && model.get()==EOF);
    vector<Case> cases(512);
    for(auto& c:cases){
        auto& t=c.task;
        for(auto& r:t.rank) r=input.get();
        for(auto& s:t.sign) s=2*input.get()-1;
        for(auto& [i,j]:t.pairs){i=input.get();j=input.get();assert(i<j);}
        for(int k=0;k<8;k++){
            auto& group=t.groups[k];
            group.resize(sizes[k]*8);
            input.read(reinterpret_cast<char*>(group.data()),group.size());
        }
    }
    for(auto& c:cases) input.read(reinterpret_cast<char*>(&c.expected),17);
    assert(input && input.get()==EOF);
    shuffle(cases.begin(),cases.end(),rng);
    vector<Arm> arms;
    append<false,false>(arms);
    append<false,true>(arms);
    append<true,false>(arms);
    append<true,true>(arms);
    shuffle(arms.begin(),arms.end(),rng);
    for(auto& a:arms){
        for(auto& c:cases){
            auto out=a.fn(c,n);
            assert(out.rule==c.expected.rule);
            if(a.name.find("full")==0) assert(out.question==c.expected.question);
            for(int j=0;j<8;j++){
                int v=out.winners[j];
                if(a.mode!=TableByte && a.mode!=MaskByte){
                    assert(v<n);
                    v=c.task.groups[3][j*n+v];
                }
                assert(v==c.expected.winners[j]);
            }
        }
        auto start=chrono::steady_clock::now();
        uint64_t sum=0;
        for(int rep=0;rep<8;rep++) for(auto& c:cases)
            for(Byte v:a.fn(c,n).winners) sum+=v;
        auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
        cout<<a.name<<" "<<ns<<" "<<sum<<"\n";
    }
}
