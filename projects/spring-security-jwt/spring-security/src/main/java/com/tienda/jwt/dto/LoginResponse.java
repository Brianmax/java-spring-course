package com.tienda.jwt.dto;

public class LoginResponse {
    private String accessToken;
    private String tokenType;
    private String expiresIn;

    public LoginResponse(String accessToken, String tokenType, String expiresIn) {
        this.accessToken = accessToken;
        this.tokenType = tokenType;
        this.expiresIn = expiresIn;
    }

    public String getAccessToken() {
        return accessToken;
    }

    public String getTokenType() {
        return tokenType;
    }

    public String getExpiresIn() {
        return expiresIn;
    }
}
