package com.ruoyi.student.service;

import java.util.Map;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import com.ruoyi.common.constant.UserConstants;
import com.ruoyi.common.core.domain.entity.SysRole;
import com.ruoyi.common.core.domain.entity.SysUser;
import com.ruoyi.common.core.domain.model.LoginUser;
import com.ruoyi.common.utils.DateUtils;
import com.ruoyi.common.utils.SecurityUtils;
import com.ruoyi.common.utils.StringUtils;
import com.ruoyi.framework.security.context.AuthenticationContextHolder;
import com.ruoyi.framework.web.service.SysLoginService;
import com.ruoyi.framework.web.service.TokenService;
import com.ruoyi.student.domain.EduLoginBody;
import com.ruoyi.student.domain.EduRegisterBody;
import com.ruoyi.student.mapper.EduPadMapper;
import com.ruoyi.system.mapper.SysRoleMapper;
import com.ruoyi.system.service.ISysUserService;

/** Shared Pad authentication rules; user and class profile are written atomically. */
@Service
public class EduAuthService {
    static final String ROLE_TEACHER = "teacher";
    static final String ROLE_STUDENT = "student";

    @Autowired private ISysUserService userService;
    @Autowired private SysRoleMapper roleMapper;
    @Autowired private AuthenticationManager authenticationManager;
    @Autowired private TokenService tokenService;
    @Autowired private SysLoginService loginService;
    @Autowired private EduPadMapper eduPadMapper;

    public String login(EduLoginBody body) {
        String username = StringUtils.trim(body.getUsername());
        String password = body.getPassword();
        Integer gradeNo = body.getGradeNo();
        Integer classNo = body.getClassNo();
        if (!isValidGradeClass(gradeNo, classNo)) {
            throw new EduAuthException("请选择正确的年级和班级（年级1-5，班级1-10）");
        }
        loginService.loginPreCheck(username, password);
        Authentication authentication;
        try {
            UsernamePasswordAuthenticationToken authenticationToken =
                    new UsernamePasswordAuthenticationToken(username, password);
            AuthenticationContextHolder.setContext(authenticationToken);
            authentication = authenticationManager.authenticate(authenticationToken);
        } catch (BadCredentialsException ex) {
            throw new EduAuthException("用户名或密码错误");
        } catch (Exception ex) {
            throw new EduAuthException(StringUtils.isEmpty(ex.getMessage()) ? "登录失败" : ex.getMessage());
        } finally {
            AuthenticationContextHolder.clearContext();
        }

        LoginUser loginUser = (LoginUser) authentication.getPrincipal();
        if (!validateClassOnLogin(loginUser.getUserId(), gradeNo, classNo)) {
            throw new EduAuthException("所选年级班级与账号不匹配，请确认后重试");
        }
        loginService.recordLoginInfo(loginUser.getUserId());
        return tokenService.createToken(loginUser);
    }

    @Transactional(rollbackFor = Exception.class)
    public void register(EduRegisterBody body) {
        String username = body.getUsername();
        String password = body.getPassword();
        String roleKey = normalizeRoleKey(body.getRoleKey());
        Integer gradeNo = body.getGradeNo();
        Integer classNo = body.getClassNo();
        if (StringUtils.isEmpty(username)) throw new EduAuthException("用户名不能为空");
        if (StringUtils.isEmpty(password)) throw new EduAuthException("用户密码不能为空");
        if (StringUtils.isEmpty(roleKey)) throw new EduAuthException("注册角色无效，仅支持 teacher 或 student");
        if (!isValidGradeClass(gradeNo, classNo)) {
            throw new EduAuthException("请选择正确的年级和班级（年级1-5，班级1-10）");
        }
        if (username.length() < UserConstants.USERNAME_MIN_LENGTH
                || username.length() > UserConstants.USERNAME_MAX_LENGTH) {
            throw new EduAuthException("账户长度必须在2到20个字符之间");
        }
        if (password.length() < UserConstants.PASSWORD_MIN_LENGTH
                || password.length() > UserConstants.PASSWORD_MAX_LENGTH) {
            throw new EduAuthException("密码长度必须在5到20个字符之间");
        }

        SysUser sysUser = new SysUser();
        sysUser.setUserName(username);
        if (!userService.checkUserNameUnique(sysUser)) {
            throw new EduAuthException("保存用户'" + username + "'失败，注册账号已存在");
        }
        SysRole role = roleMapper.checkRoleKeyUnique(roleKey);
        if (role == null) throw new EduAuthException("注册失败，系统未配置角色：" + roleKey);
        if (!"0".equals(role.getStatus())) throw new EduAuthException("注册失败，角色已停用：" + roleKey);

        sysUser.setNickName(username);
        sysUser.setPwdUpdateDate(DateUtils.getNowDate());
        sysUser.setPassword(SecurityUtils.encryptPassword(password));
        sysUser.setRoleIds(new Long[] { role.getRoleId() });
        if (!userService.registerUser(sysUser)) {
            throw new EduAuthException("注册失败,请联系系统管理人员");
        }
        SysUser created = userService.selectUserByUserName(username);
        if (created == null || created.getUserId() == null) {
            throw new EduAuthException("注册失败，无法获取用户信息");
        }
        int rows = eduPadMapper.upsertUserClassProfile(
                created.getUserId(), roleKey, gradeNo, classNo,
                buildClassName(gradeNo, classNo), ROLE_TEACHER.equals(roleKey) ? 1 : 0);
        if (rows <= 0) throw new EduAuthException("注册失败，班级信息写入失败");
    }

    private boolean validateClassOnLogin(Long userId, Integer gradeNo, Integer classNo) {
        Map<String, Object> profile = eduPadMapper.selectUserClassProfileByUserId(userId);
        if (profile == null || profile.isEmpty()) {
            String roleKey = resolveRoleKey(userId);
            if (StringUtils.isEmpty(roleKey)) return false;
            return eduPadMapper.upsertUserClassProfile(
                    userId, roleKey, gradeNo, classNo, buildClassName(gradeNo, classNo),
                    ROLE_TEACHER.equals(roleKey) ? 1 : 0) > 0;
        }
        Object profileGrade = profile.get("grade_no");
        Object profileClass = profile.get("class_no");
        return profileGrade instanceof Number && profileClass instanceof Number
                && ((Number) profileGrade).intValue() == gradeNo.intValue()
                && ((Number) profileClass).intValue() == classNo.intValue();
    }

    private String resolveRoleKey(Long userId) {
        for (SysRole role : roleMapper.selectRolePermissionByUserId(userId)) {
            if (ROLE_TEACHER.equalsIgnoreCase(role.getRoleKey())) return ROLE_TEACHER;
            if (ROLE_STUDENT.equalsIgnoreCase(role.getRoleKey())
                    || "role_default".equalsIgnoreCase(role.getRoleKey())) return ROLE_STUDENT;
        }
        return "";
    }

    static String normalizeRoleKey(String roleKey) {
        String normalized = StringUtils.trimToEmpty(roleKey).toLowerCase();
        return ROLE_TEACHER.equals(normalized) || ROLE_STUDENT.equals(normalized) ? normalized : "";
    }

    static boolean isValidGradeClass(Integer gradeNo, Integer classNo) {
        return gradeNo != null && classNo != null
                && gradeNo >= 1 && gradeNo <= 5 && classNo >= 1 && classNo <= 10;
    }

    static String buildClassName(Integer gradeNo, Integer classNo) {
        return "G" + gradeNo + "-C" + classNo;
    }
}
