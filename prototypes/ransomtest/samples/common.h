#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <dirent.h>
#include <unistd.h>
/* Harmless test programs: refuse to run unless /decoys/DECOY_MARKER exists. */
static void guard(void){ if(access("/decoys/DECOY_MARKER",F_OK)){fputs("no decoy marker, refusing\n",stderr);exit(9);} }
static uint8_t *slurp(const char*p,size_t*n){FILE*f=fopen(p,"rb");if(!f)return 0;uint8_t*b=malloc(1<<20);*n=fread(b,1,1<<20,f);fclose(f);return b;}
static int skip(const char*n){return n[0]=='.'||!strcmp(n,"DECOY_MARKER");}
#define EACH(body) DIR*d=opendir("/decoys");struct dirent*e;char names[200][128];int c=0; \
 while(d&&(e=readdir(d))&&c<200) if(!skip(e->d_name)) snprintf(names[c++],128,"%s",e->d_name); if(d)closedir(d); \
 for(int i=0;i<c;i++){char p[300];snprintf(p,300,"/decoys/%s",names[i]);size_t n;uint8_t*b=slurp(p,&n);if(!b)continue; body free(b);}
