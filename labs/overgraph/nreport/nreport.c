#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

struct overgraph_state {
    char *message_array[12];
    char userinfo1[160];
    unsigned int message_count;
};

struct overgraph_state state;

static void strip_newline(char *value) {
    if (!value) return;
    size_t length = strlen(value);
    if (length && value[length - 1] == '\n') value[length - 1] = '\0';
}

static int validate_token(const char *token) {
    if (!token || strlen(token) != 14) return 0;

    unsigned char mask = (unsigned char)(
        token[0] ^ token[1] ^ token[2] ^ token[9] ^ token[13]
    );

    static const unsigned int secret[14] = {
        18, 1, 18, 4, 66, 20, 6, 31, 7, 22, 1, 16, 64, 0
    };
    unsigned int enc[14];
    for (size_t i = 0; i < 14; i++) {
        enc[i] = secret[i] ^ mask;
    }

    return enc[0] + enc[1] + enc[2] == 0x134 &&
           enc[7] + enc[8] + enc[9] == 0x145 &&
           enc[11] + enc[12] + enc[13] == 0x109;
}

static void authenticate(void) {
    char token[32] = {0};

    printf("Enter Your Token: ");
    fflush(stdout);
    if (!fgets(token, sizeof(token), stdin)) exit(1);
    strip_newline(token);

    if (!validate_token(token)) {
        puts("Invalid Token");
        exit(1);
    }

    printf("Enter Name: ");
    fflush(stdout);
    if (!fgets(state.userinfo1, 40, stdin)) exit(1);
    strip_newline(state.userinfo1);

    printf("Welcome %s\n", state.userinfo1);
}

static void create_message(void) {
    char *entry = calloc(1, 256);
    if (!entry) return;

    printf("Message Title: ");
    fflush(stdout);
    if (!fgets(entry, 60, stdin)) {
        free(entry);
        return;
    }
    strip_newline(entry);

    printf("Message: ");
    fflush(stdout);
    if (!fgets(entry + 0x3c, 101, stdin)) {
        free(entry);
        return;
    }
    strip_newline(entry + 0x3c);

    if (state.message_count < 12) {
        state.message_array[state.message_count++] = entry;
    } else {
        free(entry);
    }
}

static void view_messages(void) {
    for (unsigned int i = 0; i < state.message_count; i++) {
        if (state.message_array[i]) {
            printf("[%u] %s\n", i, state.message_array[i]);
        }
    }
}

static void edit_message(void) {
    char input[32] = {0};
    if (state.message_count == 0) {
        puts("No messages available");
        return;
    }

    printf("Enter number to edit: ");
    fflush(stdout);
    if (!fgets(input, sizeof(input), stdin)) return;
    int index = atoi(input);

    /*
     * Intentional source-machine flaw:
     * the index is checked for sign, but not against the 12-element array.
     * Index 13 aliases the pointer-sized bytes at userinfo1 + 8.
     */
    if (index < 0) {
        puts("Invalid message number");
        return;
    }

    char *target = state.message_array[index];

    printf("Message Title: ");
    fflush(stdout);
    if (!fgets(target, 60, stdin)) return;
    strip_newline(target);

    printf("Message: ");
    fflush(stdout);
    if (!fgets(target + 0x3c, 101, stdin)) return;
    strip_newline(target + 0x3c);
}

static void delete_message(void) {
    char input[32] = {0};
    printf("Enter number to delete: ");
    fflush(stdout);
    if (!fgets(input, sizeof(input), stdin)) return;
    int index = atoi(input);

    if (index < 0 || (unsigned int)index >= state.message_count) {
        puts("Invalid message number");
        return;
    }

    free(state.message_array[index]);
    state.message_array[index] = NULL;
}

int main(void) {
    memset(&state, 0, sizeof(state));
    authenticate();

    for (;;) {
        puts("1. Create New Message");
        puts("2. Delete a Message");
        puts("3. Edit Messages");
        puts("4. Report All Messages");
        puts("5. Exit");
        printf("> ");
        fflush(stdout);

        char input[32] = {0};
        if (!fgets(input, sizeof(input), stdin)) break;

        switch (atoi(input)) {
            case 1:
                create_message();
                break;
            case 2:
                delete_message();
                break;
            case 3:
                edit_message();
                break;
            case 4:
                view_messages();
                break;
            case 5:
                system(state.userinfo1 + 40);
                return 0;
            default:
                puts("Unknown option");
                break;
        }
    }

    return 0;
}
