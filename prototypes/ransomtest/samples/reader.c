#include "common.h"
int main(void){guard();unsigned s=0;EACH({for(size_t j=0;j<n;j++)s=s*31+b[j];})printf("checksum %08x\n",s);return 0;}
