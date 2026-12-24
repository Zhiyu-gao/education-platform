-- 学生成绩管理模块权限初始化SQL脚本（幂等版）
-- 使用前请确保已连接到RuoYi数据库（ry-vue）
-- 可在 MySQL 5.7+/8.0 上重复执行：已存在的菜单/权限点自动跳过
-- 说明：
--   1) 原脚本 INSERT ... VALUES((SELECT ... FROM sys_menu)) 会触发 MySQL 1093
--      （不能在插入同一张表时直接子查询该表），改为 INSERT ... SELECT ... WHERE NOT EXISTS；
--   2) 原脚本按钮权限的 parent_id 子查询条件写成 '2000'，与菜单实际插入的 '0' 不一致，
--      导致找不到父菜单，这里统一按 parent_id = 0 定位。

-- 1. 一级菜单：学生成绩管理
INSERT INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
SELECT '学生成绩管理', 0, 4, 'student', 'student/performance/index', 1, 0, 'C', '0', '0', 'student:performance:list', 'data-analysis', 'admin', NOW(), '', NULL, '学生成绩管理菜单'
WHERE NOT EXISTS (
  SELECT 1 FROM (SELECT menu_id FROM sys_menu WHERE menu_name = '学生成绩管理' AND parent_id = 0) t
);

-- 2. 列表权限
INSERT INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
SELECT '成绩列表', m.menu_id, 1, 'list', '', 1, 0, 'F', '0', '0', 'student:performance:list', '#', 'admin', NOW(), '', NULL, '查看学生成绩列表'
FROM (SELECT menu_id FROM sys_menu WHERE menu_name = '学生成绩管理' AND parent_id = 0 LIMIT 1) m
WHERE NOT EXISTS (
  SELECT 1 FROM (SELECT menu_id FROM sys_menu WHERE perms = 'student:performance:list' AND menu_type = 'F') t
);

-- 3. 查询详情权限
INSERT INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
SELECT '查询成绩', m.menu_id, 2, 'query', '', 1, 0, 'F', '0', '0', 'student:performance:query', '#', 'admin', NOW(), '', NULL, '查询学生成绩详情'
FROM (SELECT menu_id FROM sys_menu WHERE menu_name = '学生成绩管理' AND parent_id = 0 LIMIT 1) m
WHERE NOT EXISTS (
  SELECT 1 FROM (SELECT menu_id FROM sys_menu WHERE perms = 'student:performance:query' AND menu_type = 'F') t
);

-- 4. 新增权限
INSERT INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
SELECT '新增成绩', m.menu_id, 3, 'add', '', 1, 0, 'F', '0', '0', 'student:performance:add', '#', 'admin', NOW(), '', NULL, '新增学生成绩信息'
FROM (SELECT menu_id FROM sys_menu WHERE menu_name = '学生成绩管理' AND parent_id = 0 LIMIT 1) m
WHERE NOT EXISTS (
  SELECT 1 FROM (SELECT menu_id FROM sys_menu WHERE perms = 'student:performance:add' AND menu_type = 'F') t
);

-- 5. 修改权限
INSERT INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
SELECT '修改成绩', m.menu_id, 4, 'edit', '', 1, 0, 'F', '0', '0', 'student:performance:edit', '#', 'admin', NOW(), '', NULL, '修改学生成绩信息'
FROM (SELECT menu_id FROM sys_menu WHERE menu_name = '学生成绩管理' AND parent_id = 0 LIMIT 1) m
WHERE NOT EXISTS (
  SELECT 1 FROM (SELECT menu_id FROM sys_menu WHERE perms = 'student:performance:edit' AND menu_type = 'F') t
);

-- 6. 删除权限
INSERT INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
SELECT '删除成绩', m.menu_id, 5, 'remove', '', 1, 0, 'F', '0', '0', 'student:performance:remove', '#', 'admin', NOW(), '', NULL, '删除学生成绩信息'
FROM (SELECT menu_id FROM sys_menu WHERE menu_name = '学生成绩管理' AND parent_id = 0 LIMIT 1) m
WHERE NOT EXISTS (
  SELECT 1 FROM (SELECT menu_id FROM sys_menu WHERE perms = 'student:performance:remove' AND menu_type = 'F') t
);

-- 7. 导出权限
INSERT INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
SELECT '导出成绩', m.menu_id, 6, 'export', '', 1, 0, 'F', '0', '0', 'student:performance:export', '#', 'admin', NOW(), '', NULL, '导出学生成绩数据'
FROM (SELECT menu_id FROM sys_menu WHERE menu_name = '学生成绩管理' AND parent_id = 0 LIMIT 1) m
WHERE NOT EXISTS (
  SELECT 1 FROM (SELECT menu_id FROM sys_menu WHERE perms = 'student:performance:export' AND menu_type = 'F') t
);

-- 8. 导入权限
INSERT INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
SELECT '导入成绩', m.menu_id, 7, 'import', '', 1, 0, 'F', '0', '0', 'student:performance:import', '#', 'admin', NOW(), '', NULL, '导入学生成绩数据和下载模板'
FROM (SELECT menu_id FROM sys_menu WHERE menu_name = '学生成绩管理' AND parent_id = 0 LIMIT 1) m
WHERE NOT EXISTS (
  SELECT 1 FROM (SELECT menu_id FROM sys_menu WHERE perms = 'student:performance:import' AND menu_type = 'F') t
);

-- 提示：执行完成后，请使用管理员账号登录系统，在 系统管理->角色管理 中为相应角色分配以上权限
-- （也可直接执行同目录 student_permission_assign.sql 自动分配给管理员角色）。