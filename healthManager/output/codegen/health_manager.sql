/* =========================================================================
 * 东软居民健康管理慢病干预平台  数据库脚本
 * 数据库：MySQL 8.0    存储引擎：InnoDB    字符集：utf8mb4
 *
 * 【表与表之间的关联关系】（逻辑关联，未建立外键约束与索引）
 *
 *   sys_user (用户)
 *     │
 *     ├─→ device.user_id            → 设备（1:N）
 *     ├─→ sign_record.user_id       → 体征记录（1:N）
 *     ├─→ health_report.user_id     → 健康报告（1:N）
 *     ├─→ health_analysis.user_id   → 健康分析（1:N）
 *     ├─→ risk_assessment.user_id   → 风险评估（1:N）
 *     ├─→ intervention_plan.user_id → 干预计划（1:N）
 *     ├─→ message.user_id           → 消息通知（1:N）
 *     ├─→ achievement.user_id       → 成就（1:N）
 *     └─→ punch_record.user_id      → 健康打卡（1:N）
 *
 *   device (设备)
 *     └─→ sign_record.device_id     → 体征记录的数据来源设备（1:N）
 *
 *   plan_library (计划库模板)
 *     └─→ intervention_plan.source_lib_id → 用户加入计划后生成的干预计划（1:N）
 *
 *   intervention_plan (干预计划)
 *     └─→ plan_task.plan_id         → 计划任务清单（1:N）
 *
 *   说明：
 *     1. 以上仅为表之间的逻辑关联说明，脚本未创建 FOREIGN KEY 外键约束。
 *     2. 未创建任何普通索引（KEY）与唯一索引（UNIQUE KEY），仅保留各表主键。
 *     3. 关联列仍带中文注释说明其引用含义，便于在代码层维护关联关系。
 * ========================================================================= */

-- 创建数据库（若已存在则先删除重建，保证环境干净；库级删除会级联清除所有表）
DROP DATABASE IF EXISTS health_manager;
CREATE DATABASE health_manager
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_general_ci;
USE health_manager;

/* =========================================================================
 * 1. sys_user  用户表（登录账号 + 个人资料）
 *    对应页面：登录页 / 系统设置-个人资料 / 健康服务-资料卡
 * ========================================================================= */
CREATE TABLE sys_user (
  user_id     BIGINT       NOT NULL AUTO_INCREMENT COMMENT '用户ID，主键',
  username    VARCHAR(50)  NOT NULL                COMMENT '登录账号',
  password    VARCHAR(100) NOT NULL                COMMENT '登录密码（加密存储）',
  name        VARCHAR(50)  NOT NULL                COMMENT '真实姓名',
  phone       VARCHAR(20)  NOT NULL                COMMENT '手机号',
  email       VARCHAR(100) DEFAULT NULL            COMMENT '邮箱',
  gender      VARCHAR(10)  DEFAULT '男'            COMMENT '性别：男/女',
  birth_date  DATE         DEFAULT NULL            COMMENT '出生日期',
  address     VARCHAR(200) DEFAULT NULL            COMMENT '居住地址',
  role        VARCHAR(20)  NOT NULL DEFAULT '普通用户' COMMENT '角色：普通用户/医生/管理员',
  avatar      VARCHAR(255) DEFAULT NULL            COMMENT '头像URL',
  status      TINYINT      NOT NULL DEFAULT 1      COMMENT '账号状态：0禁用 1启用',
  create_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表（登录账号与个人资料）';

/* =========================================================================
 * 2. device  设备表（已绑定的健康监测设备）
 *    对应页面：我的健康-设备管理
 *    关联：device.user_id → sys_user.user_id
 * ========================================================================= */
CREATE TABLE device (
  device_id   BIGINT       NOT NULL AUTO_INCREMENT COMMENT '设备ID，主键',
  user_id     BIGINT       NOT NULL                COMMENT '所属用户ID，关联 sys_user.user_id',
  device_name VARCHAR(50)  NOT NULL                COMMENT '设备名称，如智能手环',
  device_type VARCHAR(30)  NOT NULL                COMMENT '设备类型：手环/血压计/体重秤/血糖仪',
  status      VARCHAR(20)  NOT NULL DEFAULT '已连接' COMMENT '连接状态：已连接/未连接',
  battery     INT          NOT NULL DEFAULT 0      COMMENT '设备电量百分比 0-100',
  bind_time   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '绑定时间',
  PRIMARY KEY (device_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='健康监测设备表';

/* =========================================================================
 * 3. sign_record  体征记录表（用户每次测量的体征数据）
 *    对应页面：我的健康-体征数据 / 趋势分析 / 首页指标卡
 *    关联：sign_record.user_id → sys_user.user_id
 *          sign_record.device_id → device.device_id（数据来源设备，可空）
 * ========================================================================= */
CREATE TABLE sign_record (
  record_id   BIGINT         NOT NULL AUTO_INCREMENT COMMENT '记录ID，主键',
  user_id     BIGINT         NOT NULL                COMMENT '用户ID，关联 sys_user.user_id',
  sign_type   VARCHAR(20)    NOT NULL                COMMENT '体征类型：heart心率/bp血压/glucose血糖/weight体重/spo2血氧/sleep睡眠/steps步数',
  value       DECIMAL(10,2)  NOT NULL                COMMENT '测量主值（如心率值、收缩压、血糖值）',
  value2      DECIMAL(10,2)  DEFAULT NULL            COMMENT '测量次值（如血压舒张压，仅血压类型使用）',
  unit        VARCHAR(20)    NOT NULL                COMMENT '单位，如 次/分、mmHg、mmol/L',
  measure_time DATETIME      NOT NULL                COMMENT '测量时间',
  source      VARCHAR(20)    NOT NULL DEFAULT '手动' COMMENT '数据来源：手动录入/设备同步',
  device_id   BIGINT         DEFAULT NULL            COMMENT '来源设备ID，关联 device.device_id（手动录入为空）',
  create_time DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  PRIMARY KEY (record_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='体征测量记录表';

/* =========================================================================
 * 4. health_report  健康报告表（体检报告 / 健康评估报告 / 归档报告）
 *    对应页面：健康报告-体检报告 / 健康评估 / 报告归档
 *    关联：health_report.user_id → sys_user.user_id
 * ========================================================================= */
CREATE TABLE health_report (
  report_id   BIGINT       NOT NULL AUTO_INCREMENT COMMENT '报告ID，主键',
  user_id     BIGINT       NOT NULL                COMMENT '用户ID，关联 sys_user.user_id',
  report_type VARCHAR(30)  NOT NULL                COMMENT '报告类型：体检报告/健康评估报告',
  title       VARCHAR(100) NOT NULL                COMMENT '报告标题',
  report_date DATE         NOT NULL                COMMENT '报告日期',
  status      VARCHAR(20)  NOT NULL DEFAULT '正常' COMMENT '报告结论：正常/良好/异常',
  score       INT          DEFAULT NULL            COMMENT '健康评分 0-100（健康评估报告使用）',
  file_url    VARCHAR(255) DEFAULT NULL            COMMENT '报告文件下载地址（PDF）',
  is_archived TINYINT      NOT NULL DEFAULT 0      COMMENT '是否归档：0否 1是',
  create_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (report_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='健康报告表';

/* =========================================================================
 * 5. health_analysis  健康分析表（趋势分析 / 健康画像结果记录）
 *    对应页面：健康分析-健康趋势 / 健康画像
 *    关联：health_analysis.user_id → sys_user.user_id
 * ========================================================================= */
CREATE TABLE health_analysis (
  analysis_id   BIGINT       NOT NULL AUTO_INCREMENT COMMENT '分析ID，主键',
  user_id       BIGINT       NOT NULL                COMMENT '用户ID，关联 sys_user.user_id',
  analysis_type VARCHAR(30)  NOT NULL                COMMENT '分析类型：trend趋势分析/portrait健康画像',
  analysis_date DATE         NOT NULL                COMMENT '分析日期',
  content       TEXT         DEFAULT NULL            COMMENT '分析结果内容（JSON，存多维度数值等）',
  conclusion    VARCHAR(500) DEFAULT NULL            COMMENT '分析结论/健康建议',
  create_time   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (analysis_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='健康分析结果表';

/* =========================================================================
 * 6. risk_assessment  慢病风险评估表
 *    对应页面：健康分析-风险评估网格
 *    关联：risk_assessment.user_id → sys_user.user_id
 * ========================================================================= */
CREATE TABLE risk_assessment (
  risk_id     BIGINT       NOT NULL AUTO_INCREMENT COMMENT '风险评估ID，主键',
  user_id     BIGINT       NOT NULL                COMMENT '用户ID，关联 sys_user.user_id',
  disease     VARCHAR(30)  NOT NULL                COMMENT '评估疾病：高血压/糖尿病/高血脂/冠心病',
  risk_level  VARCHAR(20)  NOT NULL                COMMENT '风险等级：低风险/中风险/高风险',
  score       INT          NOT NULL                COMMENT '风险分数 0-100',
  advice      VARCHAR(200) DEFAULT NULL            COMMENT '健康建议',
  assess_date DATE         NOT NULL                COMMENT '评估日期',
  create_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (risk_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='慢病风险评估表';

/* =========================================================================
 * 7. plan_library  计划库表（系统预设的干预计划模板）
 *    对应页面：干预计划-计划库
 *    说明：模板表，不关联用户；用户加入后在 intervention_plan 生成记录
 * ========================================================================= */
CREATE TABLE plan_library (
  lib_id      BIGINT       NOT NULL AUTO_INCREMENT COMMENT '计划库模板ID，主键',
  plan_name   VARCHAR(100) NOT NULL                COMMENT '计划名称',
  description VARCHAR(500) DEFAULT NULL            COMMENT '计划描述',
  tags        VARCHAR(100) DEFAULT NULL            COMMENT '标签，多个用逗号分隔，如 饮食,控糖',
  create_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (lib_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='干预计划库模板表';

/* =========================================================================
 * 8. intervention_plan  用户干预计划表
 *    对应页面：干预计划-我的计划
 *    关联：intervention_plan.user_id → sys_user.user_id
 *          intervention_plan.source_lib_id → plan_library.lib_id（来源模板，可空）
 * ========================================================================= */
CREATE TABLE intervention_plan (
  plan_id        BIGINT       NOT NULL AUTO_INCREMENT COMMENT '计划ID，主键',
  user_id        BIGINT       NOT NULL                COMMENT '用户ID，关联 sys_user.user_id',
  source_lib_id  BIGINT       DEFAULT NULL            COMMENT '来源计划库模板ID，关联 plan_library.lib_id（自定义计划为空）',
  plan_name      VARCHAR(100) NOT NULL                COMMENT '计划名称',
  tag            VARCHAR(50)  DEFAULT NULL            COMMENT '计划标签，如 专项饮食',
  description    VARCHAR(500) DEFAULT NULL            COMMENT '计划描述',
  start_date     DATE         NOT NULL                COMMENT '计划开始日期',
  end_date       DATE         NOT NULL                COMMENT '计划结束日期',
  progress       INT          NOT NULL DEFAULT 0      COMMENT '完成进度百分比 0-100',
  status         VARCHAR(20)  NOT NULL DEFAULT '进行中' COMMENT '计划状态：进行中/已完成/已停止',
  create_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (plan_id),
  CONSTRAINT chk_plan_progress CHECK (progress BETWEEN 0 AND 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户干预计划表';

/* =========================================================================
 * 9. plan_task  计划任务表（某个干预计划下的任务清单）
 *    对应页面：干预计划-我的计划-任务清单
 *    关联：plan_task.plan_id → intervention_plan.plan_id
 * ========================================================================= */
CREATE TABLE plan_task (
  task_id    BIGINT       NOT NULL AUTO_INCREMENT COMMENT '任务ID，主键',
  plan_id    BIGINT       NOT NULL                COMMENT '所属计划ID，关联 intervention_plan.plan_id',
  task_text  VARCHAR(200) NOT NULL                COMMENT '任务内容',
  frequency  VARCHAR(20)  NOT NULL DEFAULT '每日' COMMENT '执行频率：每日/每周',
  is_done    TINYINT      NOT NULL DEFAULT 0      COMMENT '是否完成：0未完成 1已完成',
  sort       INT          NOT NULL DEFAULT 0      COMMENT '排序号',
  create_time DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (task_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='干预计划任务清单表';

/* =========================================================================
 * 10. message  消息通知表
 *     对应页面：消息通知
 *     关联：message.user_id → sys_user.user_id
 * ========================================================================= */
CREATE TABLE message (
  msg_id      BIGINT       NOT NULL AUTO_INCREMENT COMMENT '消息ID，主键',
  user_id     BIGINT       NOT NULL                COMMENT '接收用户ID，关联 sys_user.user_id',
  title       VARCHAR(100) NOT NULL                COMMENT '消息标题',
  content     VARCHAR(500) NOT NULL                COMMENT '消息内容',
  msg_type    VARCHAR(30)  DEFAULT NULL            COMMENT '消息类型：报告/提醒/系统/成就',
  icon        VARCHAR(30)  DEFAULT NULL            COMMENT '图标名称',
  color       VARCHAR(20)  DEFAULT NULL            COMMENT '图标颜色',
  bg          VARCHAR(20)  DEFAULT NULL            COMMENT '图标背景色',
  is_read     TINYINT      NOT NULL DEFAULT 0      COMMENT '是否已读：0未读 1已读',
  create_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '消息时间',
  PRIMARY KEY (msg_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='消息通知表';

/* =========================================================================
 * 11. achievement  成就表
 *     对应页面：健康服务-成就横幅
 *     关联：achievement.user_id → sys_user.user_id
 * ========================================================================= */
CREATE TABLE achievement (
  achievement_id BIGINT       NOT NULL AUTO_INCREMENT COMMENT '成就ID，主键',
  user_id        BIGINT       NOT NULL                COMMENT '用户ID，关联 sys_user.user_id',
  title          VARCHAR(100) NOT NULL                COMMENT '成就标题',
  description    VARCHAR(500) DEFAULT NULL            COMMENT '成就描述',
  icon           VARCHAR(30)  DEFAULT NULL            COMMENT '成就图标',
  unlock_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '解锁时间',
  PRIMARY KEY (achievement_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户成就表';

/* =========================================================================
 * 12. punch_record  健康打卡表
 *     对应页面：首页-健康打卡
 *     关联：punch_record.user_id → sys_user.user_id
 * ========================================================================= */
CREATE TABLE punch_record (
  punch_id    BIGINT   NOT NULL AUTO_INCREMENT COMMENT '打卡ID，主键',
  user_id     BIGINT   NOT NULL                COMMENT '用户ID，关联 sys_user.user_id',
  punch_date  DATE     NOT NULL                COMMENT '打卡日期',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '打卡时间',
  PRIMARY KEY (punch_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='健康打卡记录表';

/* =========================================================================
 * ===================== 测试数据 =====================
 * 以下数据贴合原型页面展示内容
 * ========================================================================= */

-- 1. 用户：张三（普通用户，主演示账号）、李四（管理员）
INSERT INTO sys_user (user_id, username, password, name, phone, email, gender, birth_date, address, role, status) VALUES
(1, 'zhangsan', 'e10adc3949ba59abbe56e057f20f883e', '张三', '13812341234', 'zhangsan@example.com', '男', '1985-06-12', '河南省郑州市金水区', '普通用户', 1),
(2, 'lisi',     'e10adc3949ba59abbe56e057f20f883e', '李四', '13900000000', 'lisi@example.com',     '男', '1988-03-20', '河南省郑州市中原区', '管理员',   1);

-- 2. 设备：张三绑定的 4 台设备
INSERT INTO device (device_id, user_id, device_name, device_type, status, battery, bind_time) VALUES
(1, 1, '智能手环',   '手环',   '已连接', 78, '2025-09-01 09:00:00'),
(2, 1, '血压计',     '血压计', '已连接', 62, '2025-09-02 10:00:00'),
(3, 1, '智能体重秤', '体重秤', '未连接',  0, '2025-09-05 14:00:00'),
(4, 1, '血糖仪',     '血糖仪', '已连接', 45, '2025-09-10 11:00:00');

-- 3. 体征记录：张三近 7 天的体征数据（对应首页指标卡 & 我的健康趋势图）
INSERT INTO sign_record (record_id, user_id, sign_type, value, value2, unit, measure_time, source, device_id) VALUES
-- 心率（近7天）
(1, 1, 'heart', 72, NULL, '次/分', '2025-10-28 08:00:00', '设备同步', 1),
(2, 1, 'heart', 75, NULL, '次/分', '2025-10-29 08:00:00', '设备同步', 1),
(3, 1, 'heart', 78, NULL, '次/分', '2025-10-30 08:00:00', '设备同步', 1),
(4, 1, 'heart', 71, NULL, '次/分', '2025-10-31 08:00:00', '设备同步', 1),
(5, 1, 'heart', 68, NULL, '次/分', '2025-11-01 08:00:00', '设备同步', 1),
(6, 1, 'heart', 70, NULL, '次/分', '2025-11-02 08:00:00', '设备同步', 1),
(7, 1, 'heart', 74, NULL, '次/分', '2025-11-03 08:00:00', '设备同步', 1),
-- 血压（收缩压/舒张压）
(8,  1, 'bp', 118, 76, 'mmHg', '2025-10-28 08:10:00', '设备同步', 2),
(9,  1, 'bp', 120, 78, 'mmHg', '2025-10-29 08:10:00', '设备同步', 2),
(10, 1, 'bp', 122, 80, 'mmHg', '2025-10-30 08:10:00', '设备同步', 2),
(11, 1, 'bp', 119, 77, 'mmHg', '2025-10-31 08:10:00', '设备同步', 2),
(12, 1, 'bp', 116, 75, 'mmHg', '2025-11-01 08:10:00', '设备同步', 2),
(13, 1, 'bp', 118, 76, 'mmHg', '2025-11-02 08:10:00', '设备同步', 2),
(14, 1, 'bp', 121, 79, 'mmHg', '2025-11-03 08:10:00', '设备同步', 2),
-- 血糖
(15, 1, 'glucose', 5.6, NULL, 'mmol/L', '2025-10-28 07:30:00', '设备同步', 4),
(16, 1, 'glucose', 5.8, NULL, 'mmol/L', '2025-10-29 07:30:00', '设备同步', 4),
(17, 1, 'glucose', 5.9, NULL, 'mmol/L', '2025-10-30 07:30:00', '设备同步', 4),
(18, 1, 'glucose', 5.7, NULL, 'mmol/L', '2025-10-31 07:30:00', '设备同步', 4),
(19, 1, 'glucose', 5.5, NULL, 'mmol/L', '2025-11-01 07:30:00', '设备同步', 4),
(20, 1, 'glucose', 5.8, NULL, 'mmol/L', '2025-11-02 07:30:00', '设备同步', 4),
(21, 1, 'glucose', 5.6, NULL, 'mmol/L', '2025-11-03 07:30:00', '设备同步', 4),
-- 体重
(22, 1, 'weight', 68.0, NULL, 'kg', '2025-10-28 07:00:00', '设备同步', 3),
(23, 1, 'weight', 68.0, NULL, 'kg', '2025-10-29 07:00:00', '设备同步', 3),
(24, 1, 'weight', 67.5, NULL, 'kg', '2025-10-30 07:00:00', '设备同步', 3),
(25, 1, 'weight', 67.5, NULL, 'kg', '2025-10-31 07:00:00', '设备同步', 3),
(26, 1, 'weight', 67.0, NULL, 'kg', '2025-11-01 07:00:00', '设备同步', 3),
(27, 1, 'weight', 67.0, NULL, 'kg', '2025-11-02 07:00:00', '设备同步', 3),
(28, 1, 'weight', 66.5, NULL, 'kg', '2025-11-03 07:00:00', '设备同步', 3),
-- 血氧
(29, 1, 'spo2', 97, NULL, '%', '2025-10-28 22:00:00', '设备同步', 1),
(30, 1, 'spo2', 98, NULL, '%', '2025-10-29 22:00:00', '设备同步', 1),
(31, 1, 'spo2', 97, NULL, '%', '2025-10-30 22:00:00', '设备同步', 1),
(32, 1, 'spo2', 98, NULL, '%', '2025-10-31 22:00:00', '设备同步', 1),
(33, 1, 'spo2', 99, NULL, '%', '2025-11-01 22:00:00', '设备同步', 1),
(34, 1, 'spo2', 98, NULL, '%', '2025-11-02 22:00:00', '设备同步', 1),
(35, 1, 'spo2', 97, NULL, '%', '2025-11-03 22:00:00', '设备同步', 1),
-- 睡眠
(36, 1, 'sleep', 7.2, NULL, '小时', '2025-10-28 23:00:00', '设备同步', 1),
(37, 1, 'sleep', 7.5, NULL, '小时', '2025-10-29 23:00:00', '设备同步', 1),
(38, 1, 'sleep', 6.8, NULL, '小时', '2025-10-30 23:00:00', '设备同步', 1),
(39, 1, 'sleep', 7.8, NULL, '小时', '2025-10-31 23:00:00', '设备同步', 1),
(40, 1, 'sleep', 7.0, NULL, '小时', '2025-11-01 23:00:00', '设备同步', 1),
(41, 1, 'sleep', 7.3, NULL, '小时', '2025-11-02 23:00:00', '设备同步', 1),
(42, 1, 'sleep', 7.5, NULL, '小时', '2025-11-03 23:00:00', '设备同步', 1),
-- 步数（近7天，首页今日6823）
(43, 1, 'steps', 6200, NULL, '步', '2025-10-28 20:00:00', '设备同步', 1),
(44, 1, 'steps', 7100, NULL, '步', '2025-10-29 20:00:00', '设备同步', 1),
(45, 1, 'steps', 5800, NULL, '步', '2025-10-30 20:00:00', '设备同步', 1),
(46, 1, 'steps', 6500, NULL, '步', '2025-10-31 20:00:00', '设备同步', 1),
(47, 1, 'steps', 7300, NULL, '步', '2025-11-01 20:00:00', '设备同步', 1),
(48, 1, 'steps', 6900, NULL, '步', '2025-11-02 20:00:00', '设备同步', 1),
(49, 1, 'steps', 6823, NULL, '步', '2025-11-03 20:00:00', '设备同步', 1);

-- 4. 健康报告：3 份体检报告 + 1 份健康评估 + 3 份归档
INSERT INTO health_report (report_id, user_id, report_type, title, report_date, status, score, file_url, is_archived) VALUES
(1, 1, '体检报告',   '2025年度健康体检报告', '2025-05-20', '正常', NULL, '/files/report_2025.pdf', 0),
(2, 1, '体检报告',   '2024年度健康体检报告', '2024-05-18', '良好', NULL, '/files/report_2024.pdf', 0),
(3, 1, '体检报告',   '2023年度健康体检报告', '2023-05-15', '良好', NULL, '/files/report_2023.pdf', 0),
(4, 1, '健康评估报告', '2025年11月健康评估',  '2025-11-03', '良好', 82,   '/files/assess_11.pdf',  0),
(5, 1, '体检报告',   '2022年度健康体检报告', '2022-06-01', '良好', NULL, '/files/report_2022.pdf', 1),
(6, 1, '体检报告',   '2021年度健康体检报告', '2021-05-28', '正常', NULL, '/files/report_2021.pdf', 1),
(7, 1, '体检报告',   '2020年度健康体检报告', '2020-05-20', '正常', NULL, '/files/report_2020.pdf', 1);

-- 5. 健康分析：趋势分析 + 健康画像（content 存 JSON）
INSERT INTO health_analysis (analysis_id, user_id, analysis_type, analysis_date, content, conclusion) VALUES
(1, 1, 'trend',    '2025-11-03', '{"heart":[72,75,78,71,68,70,74],"bp":[118,120,122,119,116,118,121],"glucose":[56,58,59,57,55,58,56]}', '近7天体征平稳，血压、血糖控制良好。'),
(2, 1, 'portrait', '2025-11-03', '{"bp":85,"glucose":88,"heart":80,"sleep":72,"sport":65,"diet":78}', '整体健康状况良好，运动维度有待加强。');

-- 6. 风险评估：4 种慢病风险（对应健康分析-风险评估网格）
INSERT INTO risk_assessment (risk_id, user_id, disease, risk_level, score, advice, assess_date) VALUES
(1, 1, '高血压', '低风险', 18, '继续保持健康饮食', '2025-11-03'),
(2, 1, '糖尿病', '低风险', 12, '血糖控制良好',     '2025-11-03'),
(3, 1, '高血脂', '中风险', 45, '建议低脂饮食',     '2025-11-03'),
(4, 1, '冠心病', '低风险', 10, '定期有氧运动',     '2025-11-03');

-- 7. 计划库模板：4 个（对应干预计划-计划库）
INSERT INTO plan_library (lib_id, plan_name, description, tags) VALUES
(1, '糖尿病饮食管理计划', '科学控糖，定制专属饮食方案', '饮食,控糖'),
(2, '减脂塑形运动计划',   '循序渐进，健康减脂不反弹',   '运动,减脂'),
(3, '睡眠改善干预计划',   '改善睡眠质量，恢复精力',     '睡眠,调理'),
(4, '高血压低盐干预计划', '控制钠盐，平稳降压',         '饮食,降压');

-- 8. 用户干预计划：张三的高血压干预计划（来源计划库模板4）
INSERT INTO intervention_plan (plan_id, user_id, source_lib_id, plan_name, tag, description, start_date, end_date, progress, status) VALUES
(1, 1, 4, '高血压干预计划', '专项饮食', '控制钠盐摄入，平稳降压，结合运动与药物管理。', '2025-10-01', '2025-12-31', 60, '进行中');

-- 9. 计划任务：高血压干预计划下的 5 个任务
INSERT INTO plan_task (task_id, plan_id, task_text, frequency, is_done, sort) VALUES
(1, 1, '每日监测血压，记录数据',             '每日', 1, 1),
(2, 1, '控制钠盐摄入，每日不超过 5g',        '每日', 1, 2),
(3, 1, '适度运动，每周 3-5 次，每次 30 分钟', '每周', 1, 3),
(4, 1, '按时服用降压药物',                   '每日', 0, 4),
(5, 1, '每周复核血压记录并反馈医生',         '每周', 0, 5);

-- 10. 消息通知：5 条（对应消息通知页面，3 未读 2 已读）
INSERT INTO message (msg_id, user_id, title, content, msg_type, icon, color, bg, is_read, create_time) VALUES
(1, 1, '健康报告已生成', '您的 2025 年度健康体检报告已生成，点击查看详情。',     '报告', 'file-text',     '#1668ed', '#eaf2ff', 0, '2025-11-03 09:24:00'),
(2, 1, '血压异常提醒',   '您今日血压测量值偏高（145/95 mmHg），建议及时监测并就医。', '提醒', 'heart',         '#ff4d4f', '#fff1f0', 0, '2025-11-03 08:10:00'),
(3, 1, '干预计划提醒',   '今日任务：每日监测血压，记录数据。请记得完成打卡。',     '提醒', 'clipboard-list','#52c41a', '#f6ffed', 1, '2025-11-02 20:00:00'),
(4, 1, '系统维护通知',   '平台将于本周日凌晨 02:00-04:00 进行系统维护升级，届时暂停服务。', '系统', 'bell', '#fa8c16', '#fff7e6', 1, '2025-11-02 15:30:00'),
(5, 1, '健康成就解锁',   '恭喜您连续健康打卡 30 天，获得「坚持之星」成就徽章！',   '成就', 'trophy',        '#722ed1', '#f9f0ff', 0, '2025-10-31 10:00:00');

-- 11. 成就：连续打卡 30 天
INSERT INTO achievement (achievement_id, user_id, title, description, icon, unlock_time) VALUES
(1, 1, '坚持之星', '连续健康打卡 30 天，坚持就是胜利！', 'trophy', '2025-10-31 10:00:00');

-- 12. 健康打卡：张三近几日打卡记录
INSERT INTO punch_record (punch_id, user_id, punch_date) VALUES
(1, 1, '2025-11-01'),
(2, 1, '2025-11-02'),
(3, 1, '2025-11-03');

/* =========================================================================
 * 验证查询（可选执行）
 * ========================================================================= */
-- 查看各表数据量
-- SELECT 'sys_user' tbl, COUNT(*) cnt FROM sys_user
-- UNION ALL SELECT 'device', COUNT(*) FROM device
-- UNION ALL SELECT 'sign_record', COUNT(*) FROM sign_record
-- UNION ALL SELECT 'health_report', COUNT(*) FROM health_report
-- UNION ALL SELECT 'health_analysis', COUNT(*) FROM health_analysis
-- UNION ALL SELECT 'risk_assessment', COUNT(*) FROM risk_assessment
-- UNION ALL SELECT 'plan_library', COUNT(*) FROM plan_library
-- UNION ALL SELECT 'intervention_plan', COUNT(*) FROM intervention_plan
-- UNION ALL SELECT 'plan_task', COUNT(*) FROM plan_task
-- UNION ALL SELECT 'message', COUNT(*) FROM message
-- UNION ALL SELECT 'achievement', COUNT(*) FROM achievement
-- UNION ALL SELECT 'punch_record', COUNT(*) FROM punch_record;

-- =========================================================================
-- 演示数据刷新：导入本脚本后即可直接演示，无需再执行其他 SQL
--   1) 把种子数据的日期整体平移到"今天"（否则首页指标全是 --）
--   2) 补齐 8~90 天前的体征记录（否则「近 30 天 / 近 90 天」曲线只有 7 个点）
-- 可重复执行：已存在同日同类型的记录会跳过
-- =========================================================================
SET @shift = IFNULL(DATEDIFF(CURDATE(), (SELECT MAX(DATE(measure_time)) FROM sign_record)), 0);

UPDATE sign_record       SET measure_time  = measure_time  + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE punch_record      SET punch_date    = punch_date    + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE message           SET create_time   = create_time   + INTERVAL @shift DAY;
UPDATE health_report     SET report_date   = report_date   + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE health_analysis   SET analysis_date = analysis_date + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE risk_assessment   SET assess_date   = assess_date   + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE intervention_plan SET start_date    = start_date    + INTERVAL @shift DAY,
                             end_date      = end_date      + INTERVAL @shift DAY,
                             create_time   = create_time   + INTERVAL @shift DAY;
UPDATE plan_task         SET create_time   = create_time   + INTERVAL @shift DAY;
UPDATE plan_library      SET create_time   = create_time   + INTERVAL @shift DAY;
UPDATE achievement       SET unlock_time   = unlock_time   + INTERVAL @shift DAY;
UPDATE device            SET bind_time     = bind_time     + INTERVAL @shift DAY;

INSERT INTO sign_record (user_id, sign_type, value, value2, unit, measure_time, source)
WITH RECURSIVE days AS (
    SELECT 8 AS d
    UNION ALL
    SELECT d + 1 FROM days WHERE d < 90
),
t AS (
    SELECT 'heart'   AS sign_type, '次/分'  AS unit, 8  AS h
    UNION ALL SELECT 'bp',      'mmHg',   8
    UNION ALL SELECT 'glucose', 'mmol/L', 7
    UNION ALL SELECT 'weight',  'kg',     7
    UNION ALL SELECT 'spo2',    '%',      22
    UNION ALL SELECT 'sleep',   '小时',    23
    UNION ALL SELECT 'steps',   '步',      20
)
-- 数值由「距今天的天数 d」通过正弦函数确定，不依赖 RAND()：
-- 同一个 d 永远得到同一个值，重复导入结果完全一致，但相邻日期之间有自然的起伏
SELECT 1,
       t.sign_type,
       CASE t.sign_type
            WHEN 'heart'   THEN ROUND(74 + 9 * SIN(days.d / 4.5) + 3 * SIN(days.d / 1.7))
            WHEN 'bp'      THEN ROUND(119 + 7 * SIN(days.d / 5.5) + 2 * SIN(days.d / 2.1))
            WHEN 'glucose' THEN ROUND(5.4 + 0.7 * SIN(days.d / 3.7) + 0.25 * SIN(days.d / 1.3), 1)
            WHEN 'weight'  THEN ROUND(69 + 1.3 * SIN(days.d / 8.0) + 0.3 * SIN(days.d / 2.5), 1)
            WHEN 'spo2'    THEN ROUND(96.5 + 1.4 * SIN(days.d / 5.0))
            WHEN 'sleep'   THEN ROUND(7.0 + 0.9 * SIN(days.d / 4.2) + 0.3 * SIN(days.d / 1.9), 1)
            ELSE ROUND(6800 + 1800 * SIN(days.d / 3.5) + 500 * SIN(days.d / 1.2))
       END,
       CASE WHEN t.sign_type = 'bp'
            THEN ROUND(78 + 4 * SIN(days.d / 5.5) + 1 * SIN(days.d / 2.1))
            ELSE NULL END,
       t.unit,
       TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL days.d DAY), MAKETIME(t.h, 0, 0)),
       '手动'
FROM days CROSS JOIN t
WHERE NOT EXISTS (
    SELECT 1
    FROM sign_record s
    WHERE s.user_id = 1
      AND s.sign_type = t.sign_type
      AND DATE(s.measure_time) = DATE_SUB(CURDATE(), INTERVAL days.d DAY)
);

SELECT @shift AS shifted_days, CURDATE() AS today,
       (SELECT COUNT(DISTINCT DATE(measure_time)) FROM sign_record WHERE user_id = 1 AND sign_type = 'heart') AS heart_days;