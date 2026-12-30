#define _POSIX_C_SOURCE 200809L

#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include <sqlite3.h>

typedef struct {
    char *data;
    size_t length;
    size_t capacity;
} Buffer;

static int append(Buffer *buffer, const char *data, size_t length) {
    if (length > SIZE_MAX - buffer->length - 1) {
        return 0;
    }

    size_t required = buffer->length + length + 1;
    if (required > buffer->capacity) {
        size_t capacity = buffer->capacity ? buffer->capacity : 4096;
        while (capacity < required) {
            capacity = capacity > SIZE_MAX / 2 ? required : capacity * 2;
        }
        char *resized = realloc(buffer->data, capacity);
        if (!resized) {
            return 0;
        }
        buffer->data = resized;
        buffer->capacity = capacity;
    }
    memcpy(buffer->data + buffer->length, data, length);
    buffer->length += length;
    buffer->data[buffer->length] = '\0';
    return 1;
}

static int read_sql(FILE *stream, Buffer *buffer) {
    char chunk[8192];
    size_t count;
    while ((count = fread(chunk, 1, sizeof chunk, stream)) > 0) {
        if (!append(buffer, chunk, count)) {
            return 0;
        }
    }
    if (ferror(stream)) {
        return 0;
    }
    return buffer->data != NULL || append(buffer, "", 0);
}

static int append_row(void *context, int count, char **values, char **names) {
    (void) names;
    Buffer *output = context;
    for (int index = 0; index < count; ++index) {
        const char *value = values[index] ? values[index] : "";
        if ((index > 0 && !append(output, "|", 1)) || !append(output, value, strlen(value))) {
            return 1;
        }
    }
    return append(output, "\n", 1) ? 0 : 1;
}

static uint64_t monotonic_ns(void) {
    struct timespec timestamp;
    if (clock_gettime(CLOCK_MONOTONIC, &timestamp) != 0) {
        return 0;
    }
    return (uint64_t) timestamp.tv_sec * UINT64_C(1000000000) + (uint64_t) timestamp.tv_nsec;
}

int main(int argc, char **argv) {
    if (argc != 4 || strcmp(argv[1], "--bench") != 0 || strcmp(argv[3], ":memory:") != 0) {
        fprintf(stderr, "Usage: sqlite_timer --bench SETUP.sql :memory:\n");
        return EXIT_FAILURE;
    }

    FILE *setup_file = fopen(argv[2], "rb");
    if (!setup_file) {
        perror("Opening benchmark setup SQL");
        return EXIT_FAILURE;
    }

    Buffer setup = {0};
    Buffer script = {0};
    Buffer output = {0};
    sqlite3 *database = NULL;
    int status = EXIT_FAILURE;

    int setup_read = read_sql(setup_file, &setup);
    fclose(setup_file);
    if (!setup_read || !read_sql(stdin, &script)) {
        fprintf(stderr, "Could not read benchmark SQL\n");
        goto cleanup;
    }

    if (sqlite3_open(":memory:", &database) != SQLITE_OK) {
        fprintf(stderr, "Could not open in-memory SQLite database\n");
        goto cleanup;
    }
    if (sqlite3_exec(database, setup.data, NULL, NULL, NULL) != SQLITE_OK) {
        fprintf(stderr, "SQLite setup failed: %s\n", sqlite3_errmsg(database));
        goto cleanup;
    }

    uint64_t start = monotonic_ns();
    int result = sqlite3_exec(database, script.data, append_row, &output, NULL);
    uint64_t end = monotonic_ns();
    if (result != SQLITE_OK) {
        fprintf(stderr, "SQLite execution failed: %s\n", sqlite3_errmsg(database));
        goto cleanup;
    }
    if (start == 0 || end <= start) {
        fprintf(stderr, "Could not measure SQLite execution time\n");
        goto cleanup;
    }
    if ((output.length && fwrite(output.data, 1, output.length, stdout) != output.length)
        || fflush(stdout) != 0) {
        fprintf(stderr, "Could not write SQLite benchmark results\n");
        goto cleanup;
    }
    fprintf(stderr, "elapsed_ns=%" PRIu64 "\n", end - start);
    status = EXIT_SUCCESS;

cleanup:
    sqlite3_close(database);
    free(setup.data);
    free(script.data);
    free(output.data);
    return status;
}
