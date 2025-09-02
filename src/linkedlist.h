#ifndef LINKEDLIST_H
#define LINKEDLIST_H

#include <pthread.h>

typedef struct node {
    int val;
    struct node *next;
} node_t;

typedef enum { SERIAL, MUTEX, RWLOCK } sync_mode_t;

void initialize_list();
void free_list();
int Member(int value, sync_mode_t mode);
int Insert(int value, sync_mode_t mode);
int Delete(int value, sync_mode_t mode);

void set_locks();   // initialize mutex/rwlock
void destroy_locks();

extern node_t *head;
extern pthread_mutex_t list_mutex;
extern pthread_rwlock_t list_rwlock;

#endif
