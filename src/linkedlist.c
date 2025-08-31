#include <stdio.h>
#include <stdlib.h>
#include "linkedlist.h"

node_t *head = NULL;
pthread_mutex_t list_mutex;
pthread_rwlock_t list_rwlock;

// Initialize locks
void set_locks() {
    pthread_mutex_init(&list_mutex, NULL);
    pthread_rwlock_init(&list_rwlock, NULL);
}

void destroy_locks() {
    pthread_mutex_destroy(&list_mutex);
    pthread_rwlock_destroy(&list_rwlock);
}

void initialize_list() { head = NULL; }

void free_list() {
    node_t *curr = head;
    while(curr) {
        node_t *tmp = curr;
        curr = curr->next;
        free(tmp);
    }
    head = NULL;
}

// SERIAL/MUTEX/RWLOCK wrappers
int Member(int value, sync_mode_t mode) {
    if(mode == MUTEX) pthread_mutex_lock(&list_mutex);
    if(mode == RWLOCK) pthread_rwlock_rdlock(&list_rwlock);

    node_t *curr = head;
    while(curr && curr->val < value) curr = curr->next;
    int found = (curr && curr->val == value);

    if(mode == MUTEX) pthread_mutex_unlock(&list_mutex);
    if(mode == RWLOCK) pthread_rwlock_unlock(&list_rwlock);

    return found;
}

int Insert(int value, sync_mode_t mode) {
    if(mode == MUTEX) pthread_mutex_lock(&list_mutex);
    if(mode == RWLOCK) pthread_rwlock_wrlock(&list_rwlock);

    node_t *pred = NULL, *curr = head;
    while(curr && curr->val < value) { pred = curr; curr = curr->next; }
    if(curr && curr->val == value) {
        if(mode == MUTEX) pthread_mutex_unlock(&list_mutex);
        if(mode == RWLOCK) pthread_rwlock_unlock(&list_rwlock);
        return 0;
    }
    node_t *new_node = malloc(sizeof(node_t));
    new_node->val = value;
    new_node->next = curr;
    if(pred) pred->next = new_node; else head = new_node;

    if(mode == MUTEX) pthread_mutex_unlock(&list_mutex);
    if(mode == RWLOCK) pthread_rwlock_unlock(&list_rwlock);
    return 1;
}

int Delete(int value, sync_mode_t mode) {
    if(mode == MUTEX) pthread_mutex_lock(&list_mutex);
    if(mode == RWLOCK) pthread_rwlock_wrlock(&list_rwlock);

    node_t *pred = NULL, *curr = head;
    while(curr && curr->val < value) { pred = curr; curr = curr->next; }
    if(!curr || curr->val != value) {
        if(mode == MUTEX) pthread_mutex_unlock(&list_mutex);
        if(mode == RWLOCK) pthread_rwlock_unlock(&list_rwlock);
        return 0;
    }
    if(pred) pred->next = curr->next; else head = curr->next;
    free(curr);

    if(mode == MUTEX) pthread_mutex_unlock(&list_mutex);
    if(mode == RWLOCK) pthread_rwlock_unlock(&list_rwlock);
    return 1;
}
