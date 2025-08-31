LINKED LIST CONCURRENT PROGRAM - README
========================================

This program implements a concurrent linked list with three synchronization modes:
1. SERIAL - No locks (single-threaded)
2. MUTEX - Single global mutex for entire list
3. RWLOCK - Single global read-write lock for entire list

FILES
-----
- src/main.c          - Main program with argument parsing and experiment logic
- src/linkedlist.c    - Linked list operations (Member, Insert, Delete)
- src/linkedlist.h    - Header file with data structures and function declarations
- src/utils.c         - Utility functions for operation generation and shuffling
- run_experiments.py  - Python script to automate experiments and generate plots

COMPILATION
-----------
On Windows (using Command Prompt):
gcc -O2 -Wall -Wextra -pthread -o linkedlist_test.exe src/main.c src/linkedlist.c src/utils.c

On Linux/macOS:
gcc -O2 -Wall -Wextra -pthread -o linkedlist_test src/main.c src/linkedlist.c src/utils.c

BASIC USAGE
-----------
The program takes 7 command-line arguments:

linkedlist_test.exe <n> <m> <mm> <mi> <md> <threads> <mode>

Where:
- n        = Initial number of elements in the list (e.g., 1000)
- m        = Total number of operations to perform (e.g., 10000)
- mm       = Fraction of Member operations (e.g., 0.99)
- mi       = Fraction of Insert operations (e.g., 0.005)
- md       = Fraction of Delete operations (e.g., 0.005)
- threads  = Number of threads to use (e.g., 4)
- mode     = Synchronization mode: "serial", "mutex", or "rwlock"

Note: The program automatically generates a random seed for each run to ensure different results. The seed is logged in the output for reproducibility.

EXAMPLES
--------
1. Run with 1000 initial elements, 10000 operations, 99% Member, 0.5% Insert, 0.5% Delete, 4 threads, using mutex:
   linkedlist_test.exe 1000 10000 0.99 0.005 0.005 4 mutex

2. Run with 1000 initial elements, 10000 operations, 90% Member, 5% Insert, 5% Delete, 8 threads, using read-write lock:
   linkedlist_test.exe 1000 10000 0.90 0.05 0.05 8 rwlock

3. Run serial mode (single-threaded, no locks):
   linkedlist_test.exe 1000 10000 0.50 0.25 0.25 1 serial

OUTPUT FORMAT
-------------
The program outputs a single line in CSV format:
mode,n,m,member_count,insert_count,delete_count,threads,seed,execution_time

Where:
- mode = synchronization mode used (serial/mutex/rwlock)
- n = initial list size
- m = total operations performed
- member_count = actual number of Member operations executed
- insert_count = actual number of Insert operations executed
- delete_count = actual number of Delete operations executed
- threads = number of threads used
- seed = random seed used for reproducibility
- execution_time = time taken for operations in seconds

Example output:
mutex,1000,10000,9900,50,50,4,12345,0.045123

RANDOM SEED EXPLANATION
------------------------
The seed field is crucial for reproducibility:
- Each run uses a different random seed (based on current time)
- The seed controls:
  * Initial list population with random values
  * Operation generation and shuffling
  * All randomization in the program
- By logging the seed, you can reproduce exact results later
- The Python script automatically logs seeds for all experiment runs
- To reproduce a specific result, you can manually set the seed in the C code

RUNNING EXPERIMENTS
-------------------
For automated experiments with statistical analysis and plotting:

1. Make sure you have Python installed with required packages:
   pip install numpy matplotlib scipy

2. Run the experiment script:
   python run_experiments.py

This will:
- Run all three assignment cases with proper statistical sampling
- Generate performance graphs with error bars
- Save results to experiment_results.csv
- Create plots showing execution time vs threads for each case

ASSIGNMENT CASES
----------------
The Python script automatically runs these three cases:

Case 1 (Read-heavy):
- n=1000, m=10000, mMember=0.99, mInsert=0.005, mDelete=0.005
- Threads: Serial(1), Mutex(1,2,4,8), RWLock(1,2,4,8)

Case 2 (Balanced):
- n=1000, m=10000, mMember=0.90, mInsert=0.05, mDelete=0.05
- Threads: Serial(1), Mutex(1,2,4,8), RWLock(1,2,4,8)

Case 3 (Write-heavy):
- n=1000, m=10000, mMember=0.50, mInsert=0.25, mDelete=0.25
- Threads: Serial(1), Mutex(1,2,4,8), RWLock(1,2,4,8)
