#include <stdlib.h>
#include <time.h>
#include "linkedlist.h"

typedef struct {
    char op; // 'M', 'I', 'D'
    int val;
} operation_t;

void shuffle(operation_t *arr, int n) {
    for(int i=n-1; i>0; i--) {
        int j = rand() % (i+1);
        operation_t tmp = arr[i];
        arr[i] = arr[j];
        arr[j] = tmp;
    }
}

operation_t* generate_operations(int m, double mm, double mi, double md, int *op_count) {
    int nM = (int)(m*mm), nI = (int)(m*mi), nD = m - nM - nI;
    *op_count = m;
    operation_t *ops = malloc(sizeof(operation_t)*m);
    int idx=0;

    for(int i=0;i<nM;i++){ ops[idx].op='M'; ops[idx++].val=rand()%65536; }
    for(int i=0;i<nI;i++){ ops[idx].op='I'; ops[idx++].val=rand()%65536; }
    for(int i=0;i<nD;i++){ ops[idx].op='D'; ops[idx++].val=rand()%65536; }

    shuffle(ops,m);
    return ops;
}
