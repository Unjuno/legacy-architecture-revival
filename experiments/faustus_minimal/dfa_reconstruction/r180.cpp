#include "shortlist.hpp"
#include <string>
int main(int argc, char** argv) {
    if (argc==2 && string(argv[1])=="wide") return decode<40,1024>();
    if (argc==2 && string(argv[1])=="40") return decode<40,256>();
    if (argc==2 && string(argv[1])=="48") return decode<48,256>();
    return 2;
}
