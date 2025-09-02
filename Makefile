CC = gcc
CFLAGS = -O2 -Wall -Wextra -pthread
TARGET = linkedlist_test
SOURCES = src/main.c src/linkedlist.c src/utils.c
HEADERS = src/linkedlist.h

all: $(TARGET)

$(TARGET): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) -o $(TARGET) $(SOURCES)

clean:
	rm -f $(TARGET)

test: $(TARGET)
	@echo "Testing basic functionality..."
	@echo "Serial mode:"
	./$(TARGET) -n 100 -m 1000 -mm 0.8 -mi 0.1 -md 0.1 -t 1 -mode serial
	@echo "Mutex mode:"
	./$(TARGET) -n 100 -m 1000 -mm 0.8 -mi 0.1 -md 0.1 -t 4 -mode mutex
	@echo "RWLock mode:"
	./$(TARGET) -n 100 -m 1000 -mm 0.8 -mi 0.1 -md 0.1 -t 4 -mode rwlock

.PHONY: all clean test
