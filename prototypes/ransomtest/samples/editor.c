#include "common.h"
/* legitimate mass edit: appends a line to text files only */
int main(void){guard();EACH({size_t l=strlen(p);if(l>4&&!strcmp(p+l-4,".txt")){FILE*o=fopen(p,"ab");if(o){fputs("edited\n",o);fclose(o);}}})return 0;}
