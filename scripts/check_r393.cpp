using Byte=unsigned char;
#include "r393.hpp"
extern "C" void expand393(const Byte* bank,Byte* out) {
    for(int i=0;i<1024;i++) votes393(bank+12*i,out+512*i);
}
