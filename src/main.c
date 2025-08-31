#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <time.h>
#include <string.h>
#include <unistd.h>
#include <getopt.h>
#include <math.h>
#include "linkedlist.h"

typedef struct {
    char op; // 'M', 'I', 'D'
    int val;
} operation_t;

operation_t* generate_operations(int m, double mm, double mi, double md, int *op_count);

typedef struct {
    operation_t *ops;
    int start, end;
    sync_mode_t mode;
} thread_arg_t;

void* thread_func(void *arg) {
    thread_arg_t *targ = (thread_arg_t*)arg;
    for(int i=targ->start;i<targ->end;i++){
        switch(targ->ops[i].op){
            case 'M': Member(targ->ops[i].val,targ->mode); break;
            case 'I': Insert(targ->ops[i].val,targ->mode); break;
            case 'D': Delete(targ->ops[i].val,targ->mode); break;
        }
    }
    return NULL;
}

void print_usage(const char *prog_name) {
    printf("Usage: %s -n <initial_elements> -m <operations> -mm <member_fraction> -mi <insert_fraction> -md <delete_fraction> -t <threads> -mode <serial|mutex|rwlock> [-s <seed>]\n", prog_name);
    printf("Example: %s -n 1000 -m 10000 -mm 0.99 -mi 0.005 -md 0.005 -t 4 -mode mutex -s 12345\n", prog_name);
}

int main(int argc, char *argv[]) {
    int n = 1000, m = 10000, n_threads = 1;
    double mm = 0.8, mi = 0.1, md = 0.1;
    char *mode_s = "serial";
    unsigned int seed = 0;
    int opt;
    
    while ((opt = getopt(argc, argv, "n:m:t:s:h")) != -1) {
        switch (opt) {
            case 'n': n = atoi(optarg); break;
            case 'm': m = atoi(optarg); break;
            case 't': n_threads = atoi(optarg); break;
            case 's': seed = atoi(optarg); break;
            case 'h': print_usage(argv[0]); return 0;
            default: print_usage(argv[0]); return 1;
        }
    }
    
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "-mm") == 0 && i + 1 < argc) {
            mm = atof(argv[i + 1]);
        } else if (strcmp(argv[i], "-mi") == 0 && i + 1 < argc) {
            mi = atof(argv[i + 1]);
        } else if (strcmp(argv[i], "-md") == 0 && i + 1 < argc) {
            md = atof(argv[i + 1]);
        }
    }
    
    for (int i = optind; i < argc; i++) {
        if (strstr(argv[i], "-mode") == argv[i]) {
            if (i + 1 < argc) mode_s = argv[i + 1];
            break;
        }
    }
    
    if (n <= 0 || m <= 0 || n_threads <= 0 || mm < 0 || mi < 0 || md < 0) {
        fprintf(stderr, "Error: Invalid parameters\n");
        return 1;
    }
    
    if (fabs(mm + mi + md - 1.0) > 0.001) {
        fprintf(stderr, "Error: mm + mi + md must equal 1.0 (got %.3f)\n", mm + mi + md);
        return 1;
    }
    
    sync_mode_t mode = SERIAL;
    if(strcmp(mode_s,"mutex")==0) mode=MUTEX;
    if(strcmp(mode_s,"rwlock")==0) mode=RWLOCK;
    
    if (seed == 0) {
        seed = time(NULL);
    }
    srand(seed);

    set_locks();
    initialize_list();

    for(int i=0;i<n;i++){
        int val;
        do { val=rand()%65536; } while(!Insert(val,SERIAL)); // use serial insert to guarantee uniqueness
    }

    int op_count;
    operation_t *ops = generate_operations(m,mm,mi,md,&op_count);

    pthread_t threads[n_threads];
    thread_arg_t targs[n_threads];
    int chunk = op_count / n_threads;

    struct timespec start, end;
    clock_gettime(CLOCK_MONOTONIC,&start);

    for(int i=0;i<n_threads;i++){
        targs[i].ops = ops;
        targs[i].start = i*chunk;
        targs[i].end = (i==n_threads-1)? op_count : (i+1)*chunk;
        targs[i].mode = mode;
        pthread_create(&threads[i],NULL,thread_func,&targs[i]);
    }

    for(int i=0;i<n_threads;i++) pthread_join(threads[i],NULL);

    clock_gettime(CLOCK_MONOTONIC,&end);
    double elapsed = (end.tv_sec - start.tv_sec) + (end.tv_nsec - start.tv_nsec)/1e9;
    
    printf("%s,%d,%d,%d,%d,%d,%d,%u,%.6f\n", 
           mode_s, n, m, (int)(m*mm), (int)(m*mi), (int)(m*md), n_threads, seed, elapsed);

    free(ops);
    free_list();
    destroy_locks();
    return 0;
}
