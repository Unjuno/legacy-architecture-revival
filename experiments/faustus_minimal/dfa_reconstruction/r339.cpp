#include "r336.cpp"

// A committed question list needs no adaptive vote table.
extern "C" int fixed339(const unsigned char* rows, const int* questions,
                         int (*ask)(int)) {
    int replies[12];
    for (int j=0; j<12; ++j) replies[j] = ask(questions[j]);
    int winner = -1, best = 49;
    for (int i=0; i<1024; ++i) {
        auto row = rows+12*i;
        int loss = row[0];
        if (loss>=best) continue;
        for (int j=0; j<12; ++j) {
            unsigned word = questions[j]+1;
            int state = 0;
            for (unsigned bit=(1u<<(31-__builtin_clz(word)))>>1; bit; bit>>=1)
                state = row[1+2*state+bool(word&bit)];
            loss += ((row[11]>>state)&1)!=replies[j];
        }
        if (loss<best) {
            winner = i;
            best = loss;
        }
    }
    return winner;
}
