"""Generate pointer variants of the existing two kernels without changing them."""
from pathlib import Path

base = Path(__file__).parent
single = (base/'r238.h').read_text()
wide = (base/'r248.c').read_text().split('#ifdef MEASURE')[0]
code = wide.replace('#include "r238.h"',single)
code = code.replace('const char *input','const char *const *input')
code = code.replace('input[(base+k)*70]', 'input[base+k][0]')
code = code.replace('input+(base+k)*70','input[base+k]')
code = code.replace('vote188','vote290')
print('#include <Python.h>')
print('\n'.join(line for line in code.splitlines() if 'execute235' not in line))
print("""
int direct290(int arm,const uint8_t *model,PyObject *words,uint8_t *out) {
    if(!PyList_CheckExact(words) || PyList_GET_SIZE(words)!=1024) return -3;
    for(int i=0;i<1024;i+=64) {
        const char *ptr[64];
        for(int j=0;j<64;j++) {
            PyObject *w=PyList_GET_ITEM(words,i+j);
            if(!PyBytes_CheckExact(w) || PyBytes_GET_SIZE(w)!=70) return -3;
            ptr[j]=PyBytes_AS_STRING(w);
        }
        int status=vote290(arm,model,ptr,out+i);
        if(status) return status;
    }
    return 0;
}
""")
