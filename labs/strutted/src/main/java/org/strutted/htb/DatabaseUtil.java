package org.strutted.htb;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public final class DatabaseUtil {
    private static final Path DATA_DIR = Paths.get(System.getProperty("strutted.data.dir", "/var/lib/strutted/data"));
    private static final Path DATABASE = DATA_DIR.resolve("url_mappings.db");
    private static final Path WEB_FLAG_SEED = Paths.get("/etc/strutted/web.flag");

    static {
        try {
            Class.forName("org.sqlite.JDBC");
            initializeDatabase();
        } catch (Exception exception) {
            throw new ExceptionInInitializerError(exception);
        }
    }

    private DatabaseUtil() {
    }

    public static Connection getConnection() throws SQLException {
        try {
            Files.createDirectories(DATA_DIR);
        } catch (IOException exception) {
            throw new SQLException("Unable to create Strutted data directory", exception);
        }
        return DriverManager.getConnection("jdbc:sqlite:" + DATABASE);
    }

    private static void initializeDatabase() throws SQLException {
        try (Connection connection = getConnection()) {
            try (Statement statement = connection.createStatement()) {
                statement.execute("PRAGMA journal_mode=WAL");
                statement.execute("PRAGMA busy_timeout=5000");
                statement.execute(
                    "CREATE TABLE IF NOT EXISTS URL_MAPPING (" +
                    "SHORT_ID TEXT PRIMARY KEY, IMAGE_PATH TEXT NOT NULL, " +
                    "CREATED_AT TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
                );
                statement.execute(
                    "CREATE TABLE IF NOT EXISTS APP_CONFIG (" +
                    "CONFIG_KEY TEXT PRIMARY KEY, CONFIG_VALUE TEXT NOT NULL)"
                );
            }
            seedWebFlag(connection);
        }
    }

    private static void seedWebFlag(Connection connection) throws SQLException {
        try (PreparedStatement query = connection.prepareStatement(
                "SELECT 1 FROM APP_CONFIG WHERE CONFIG_KEY = ?")) {
            query.setString(1, "web_flag");
            try (ResultSet result = query.executeQuery()) {
                if (result.next()) {
                    try {
                        Files.deleteIfExists(WEB_FLAG_SEED);
                    } catch (IOException exception) {
                        throw new SQLException("Unable to remove initialized Web Flag seed", exception);
                    }
                    return;
                }
            }
        }

        final String flag;
        try {
            flag = Files.readString(WEB_FLAG_SEED).trim();
        } catch (IOException exception) {
            throw new SQLException("Web Flag seed is missing before database initialization", exception);
        }
        if (!flag.matches("TTP\\{[a-z2-7]{16}\\}")) {
            throw new SQLException("Web Flag seed format is invalid");
        }

        try (PreparedStatement insert = connection.prepareStatement(
                "INSERT INTO APP_CONFIG (CONFIG_KEY, CONFIG_VALUE) VALUES (?, ?)")) {
            insert.setString(1, "web_flag");
            insert.setString(2, flag);
            insert.executeUpdate();
        }
        try {
            Files.deleteIfExists(WEB_FLAG_SEED);
        } catch (IOException exception) {
            throw new SQLException("Unable to remove initialized Web Flag seed", exception);
        }
    }
}
