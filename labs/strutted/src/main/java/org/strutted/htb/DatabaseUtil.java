package org.strutted.htb;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.sql.Statement;

public final class DatabaseUtil {
    private static final Path DATA_DIR = Paths.get(System.getProperty("strutted.data.dir", "/var/lib/strutted/data"));
    private static final Path DATABASE = DATA_DIR.resolve("url_mappings.db");
    static {
        try {
            Class.forName("org.sqlite.JDBC");
            initializeDatabase();
        } catch (Exception exception) {
            throw new ExceptionInInitializerError(exception);
        }
    }
    private DatabaseUtil() {}
    public static Connection getConnection() throws SQLException {
        try { Files.createDirectories(DATA_DIR); }
        catch (IOException exception) { throw new SQLException("Unable to create Strutted data directory", exception); }
        return DriverManager.getConnection("jdbc:sqlite:" + DATABASE);
    }
    private static void initializeDatabase() throws SQLException {
        try (Connection connection = getConnection(); Statement statement = connection.createStatement()) {
            statement.execute("PRAGMA journal_mode=WAL");
            statement.execute("PRAGMA busy_timeout=5000");
            statement.execute("CREATE TABLE IF NOT EXISTS URL_MAPPING (SHORT_ID TEXT PRIMARY KEY, IMAGE_PATH TEXT NOT NULL, CREATED_AT TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)");
        }
    }
}
