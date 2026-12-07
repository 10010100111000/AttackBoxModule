package com.trytopwn.principal.security;

public record AuthenticatedUser(String username, String role) {
    public boolean hasRole(String expected) {
        return expected.equals(role);
    }

    public boolean isAdministrator() {
        return hasRole("ROLE_ADMIN");
    }

    public boolean canViewDirectory() {
        return isAdministrator() || hasRole("ROLE_MANAGER");
    }
}
