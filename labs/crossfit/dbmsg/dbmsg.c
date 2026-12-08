#define _DEFAULT_SOURCE
#include <mysql.h>
#include <zip.h>
#include <openssl/evp.h>
#include <dirent.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define DB_HOST "localhost"
#define DB_USER "crossfit"
#define DB_PASS "ClubDb-2026!"
#define DB_NAME "crossfit"
#define LOCAL_DIR "/var/local"
#define ZIP_PATH "/var/backups/mariadb/comments.zip"

static int md5_hex(const char *input, char output[33]) {
    unsigned char digest[EVP_MAX_MD_SIZE];
    unsigned int digest_len = 0;
    if (EVP_Digest(input, strlen(input), digest, &digest_len, EVP_md5(), NULL) != 1 || digest_len != 16) {
        return -1;
    }
    for (unsigned int i = 0; i < digest_len; i++) {
        snprintf(output + (i * 2), 3, "%02x", digest[i]);
    }
    output[32] = '\0';
    return 0;
}

static void cleanup_local(void) {
    DIR *dir = opendir(LOCAL_DIR);
    if (!dir) return;
    struct dirent *entry;
    while ((entry = readdir(dir)) != NULL) {
        if (strlen(entry->d_name) != 32) continue;
        int valid = 1;
        for (int i = 0; i < 32; i++) {
            char c = entry->d_name[i];
            if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'))) {
                valid = 0;
                break;
            }
        }
        if (!valid) continue;
        char path[512];
        snprintf(path, sizeof(path), "%s/%s", LOCAL_DIR, entry->d_name);
        unlink(path);
    }
    closedir(dir);
}

int main(void) {
    if (geteuid() != 0) {
        fprintf(stderr, "This program must be run as root.\n");
        return 1;
    }

    /* The original utility seeds before its database work; the next rand() is time-predictable. */
    time_t started = time(NULL);
    srand((unsigned int)started);
    fprintf(stderr, "dbmsg: started=%ld uid=%ld\n", (long)started, (long)geteuid());

    MYSQL *db = mysql_init(NULL);
    if (!db || !mysql_real_connect(db, DB_HOST, DB_USER, DB_PASS, DB_NAME, 0, NULL, 0)) {
        fprintf(stderr, "dbmsg: database connection failed\n");
        if (db) mysql_close(db);
        return 1;
    }
    if (mysql_query(db, "SELECT id,name,email,message FROM messages") != 0) {
        fprintf(stderr, "dbmsg: query failed\n");
        mysql_close(db);
        return 1;
    }

    MYSQL_RES *result = mysql_store_result(db);
    if (!result) {
        mysql_close(db);
        return 1;
    }

    int zip_error = 0;
    zip_t *archive = zip_open(ZIP_PATH, ZIP_CREATE, &zip_error);
    if (!archive) {
        zip_error_t error;
        zip_error_init_with_code(&error, zip_error);
        fprintf(stderr, "dbmsg: cannot open archive: %s\n", zip_error_strerror(&error));
        zip_error_fini(&error);
        mysql_free_result(result);
        mysql_close(db);
        return 1;
    }

    MYSQL_ROW row;
    int processed = 0;
    while ((row = mysql_fetch_row(result)) != NULL) {
        if (!row[0] || !row[1] || !row[2] || !row[3]) continue;

        char seed_input[64];
        char digest[33];
        int random_value = rand();
        snprintf(seed_input, sizeof(seed_input), "%d%s", random_value, row[0]);
        if (md5_hex(seed_input, digest) != 0) continue;
        fprintf(stderr, "dbmsg: row=%s rand=%d digest=%s\\n", row[0], random_value, digest);

        char path[512];
        snprintf(path, sizeof(path), "%s/%s", LOCAL_DIR, digest);

        /* fopen follows a pre-existing symlink; this is the privileged write boundary. */
        FILE *out = fopen(path, "w");
        if (!out) { perror("dbmsg: fopen"); continue; }
        fprintf(out, "%s %s %s", row[1], row[3], row[2]);
        fclose(out);

        zip_source_t *source = zip_source_file(archive, path, 0, -1);
        if (source) {
            if (zip_file_add(archive, digest, source, ZIP_FL_OVERWRITE | ZIP_FL_ENC_UTF_8) < 0) {
                zip_source_free(source);
            }
        }
        processed++;
    }

    fprintf(stderr, "dbmsg: processed=%d\\n", processed);
    if (processed > 0) {
        mysql_query(db, "DELETE FROM messages");
    }
    mysql_free_result(result);
    mysql_close(db);
    zip_close(archive);
    if (processed > 0) cleanup_local();
    return 0;
}
