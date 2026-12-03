package com.tienda.jwt.auth;

import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class ApiErrorHandler {
    @ExceptionHandler(HttpMessageNotReadableException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    Map<String, String> malformedJson() {
        return Map.of("error", "invalid_request");
    }

    @ExceptionHandler(AuthController.InvalidLoginRequest.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    Map<String, String> invalidLogin() {
        return Map.of("error", "invalid_request");
    }

    @ExceptionHandler(AuthController.InvalidCredentials.class)
    @ResponseStatus(HttpStatus.UNAUTHORIZED)
    Map<String, String> invalidCredentials() {
        return Map.of("error", "invalid_credentials");
    }
}
