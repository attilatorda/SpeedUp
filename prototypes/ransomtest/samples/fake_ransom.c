#include "common.h"
/* homemade position-dependent XOR on decoys only; argv[1] = seconds to sleep first */
int main(int a,char**v){guard();if(a>1)sleep(atoi(v[1]));
 EACH({for(size_t j=0;j<n;j++)b[j]^=(uint8_t)(0x5a+j*7+(j>>8)*13);FILE*o=fopen(p,"wb");if(o){fwrite(b,1,n,o);fclose(o);}})
 return 0;}
