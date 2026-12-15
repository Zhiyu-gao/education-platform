-- 学生成绩管理模块权限分配脚本（幂等版）
-- 将学生成绩管理相关的权限分配给管理员角色(role_id=1)
-- 可重复执行：已分配的权限自动跳过，不会再出现主键冲突

INSERT INTO sys_role_menu (role_id, menu_id)
SELECT 1, m.menu_id
FROM sys_menu m
WHERE m.perms LIKE 'student:performance:%'
  AND NOT EXISTS (
    SELECT 1 FROM (SELECT role_id, menu_id FROM sys_role_menu WHERE role_id = 1) rm
    WHERE rm.menu_id = m.menu_id
  );

-- 提示：执行完成后，刷新页面或重新登录系统即可生效
-- 如果需要为其他角色分配权限，请修改role_id的值（例如普通角色的role_id通常为2）