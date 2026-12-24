#include "common.h"
/* decoys only: writes name.locked with XORed data, then removes the original decoy */
int main(void){guard();EACH({for(size_t j=0;j<n;j++)b[j]^=(uint8_t)(0x5a+j*7+(j>>8)*13);char q[320];snprintf(q,320,"%s.locked",p);FILE*o=fopen(q,"wb");if(o){fwrite(b,1,n,o);fclose(o);unlink(p);}})return 0;}
