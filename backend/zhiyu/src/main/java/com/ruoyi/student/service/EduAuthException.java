package com.ruoyi.student.service;

/** Expected authentication/registration failure safe to return to the caller. */
public class EduAuthException extends RuntimeException {
    public EduAuthException(String message) {
        super(message);
    }
}
