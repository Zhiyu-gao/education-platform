package com.ruoyi.student.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;
import com.ruoyi.common.constant.Constants;
import com.ruoyi.common.core.controller.BaseController;
import com.ruoyi.common.core.domain.AjaxResult;
import com.ruoyi.student.domain.EduLoginBody;
import com.ruoyi.student.domain.EduRegisterBody;
import com.ruoyi.student.service.EduAuthException;
import com.ruoyi.student.service.EduAuthService;

/** Pad authentication endpoints; business rules live in EduAuthService. */
@RestController
public class EduAuthController extends BaseController {
    @Autowired
    private EduAuthService eduAuthService;

    @PostMapping("/student/performance/anonymous/education/login")
    public AjaxResult login(@RequestBody EduLoginBody loginBody) {
        try {
            AjaxResult result = AjaxResult.success();
            result.put(Constants.TOKEN, eduAuthService.login(loginBody));
            return result;
        } catch (EduAuthException ex) {
            return error(ex.getMessage());
        }
    }

    @PostMapping("/student/performance/anonymous/education/register")
    public AjaxResult register(@RequestBody EduRegisterBody registerBody) {
        try {
            eduAuthService.register(registerBody);
            return success();
        } catch (EduAuthException ex) {
            return error(ex.getMessage());
        }
    }
}
