package com.ruoyi.student.service;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class EduAuthServiceTest {
    @Test
    void acceptsOnlySupportedRoles() {
        assertEquals("teacher", EduAuthService.normalizeRoleKey(" TEACHER "));
        assertEquals("student", EduAuthService.normalizeRoleKey("Student"));
        assertEquals("", EduAuthService.normalizeRoleKey("admin"));
        assertEquals("", EduAuthService.normalizeRoleKey(null));
    }

    @Test
    void validatesGradeAndClassBoundaries() {
        assertTrue(EduAuthService.isValidGradeClass(1, 1));
        assertTrue(EduAuthService.isValidGradeClass(5, 10));
        assertFalse(EduAuthService.isValidGradeClass(0, 1));
        assertFalse(EduAuthService.isValidGradeClass(6, 1));
        assertFalse(EduAuthService.isValidGradeClass(1, 11));
        assertFalse(EduAuthService.isValidGradeClass(null, 1));
    }

    @Test
    void buildsStableClassName() {
        assertEquals("G2-C3", EduAuthService.buildClassName(2, 3));
    }
}
