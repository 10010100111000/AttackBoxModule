package org.strutted.htb;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public final class URLMapping {
    public boolean saveMapping(String shortId, String imagePath) {
        String sql = "INSERT INTO URL_MAPPING (SHORT_ID, IMAGE_PATH) VALUES (?, ?)";
        try (Connection connection = DatabaseUtil.getConnection(); PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setString(1, shortId);
            statement.setString(2, imagePath);
            statement.executeUpdate();
            return true;
        } catch (SQLException exception) {
            exception.printStackTrace();
            return false;
        }
    }
    public String getImagePath(String shortId) {
        String sql = "SELECT IMAGE_PATH FROM URL_MAPPING WHERE SHORT_ID = ?";
        try (Connection connection = DatabaseUtil.getConnection(); PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setString(1, shortId);
            try (ResultSet result = statement.executeQuery()) {
                return result.next() ? result.getString("IMAGE_PATH") : null;
            }
        } catch (SQLException exception) {
            exception.printStackTrace();
            return null;
        }
    }
}
