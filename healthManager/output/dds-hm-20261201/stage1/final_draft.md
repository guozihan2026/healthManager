# 东软居民健康管理慢病干预平台 详细设计说明书

## 1 引言

### 1.1 编写目的

本文档在《东软居民健康管理慢病干预平台》需求分析与概要设计的基础上，对系统的总体架构、数据库结构、接口定义、前端页面与后端模块进行详细设计，作为编码实现、系统测试与项目验收的直接依据。

预期读者：本项目开发人员、测试人员、指导教师及项目评审人员。

### 1.2 项目背景

随着慢性病（高血压、糖尿病、高血脂等）成为影响居民健康的主要因素，居民对日常体征监测、健康评估与个性化干预的需求日益增长。本平台面向居民用户，提供健康数据采集、体征趋势分析、慢病风险评估、干预计划管理与健康消息通知等服务，帮助用户"科学管理健康，享受品质生活"。

本项目为综合实训项目，当前阶段交付内容为：前端原型（HTML + Vue + ECharts）、数据库脚本（MySQL 8.0），以及本文档描述的前后端详细设计方案。正式实现确定技术路线为：前端 **Vue 3**（Vite 构建 + Vue Router + Pinia），后端 **Spring Boot + MyBatis-Plus + Redis + Spring Security**。

### 1.3 术语与缩略语

| 术语 | 说明 |
|------|------|
| 体征（Sign） | 用户测量的生理指标，含心率、血压、血糖、体重、血氧、睡眠、步数 7 类 |
| 干预计划 | 针对慢病风险制定的阶段性健康任务方案，含计划库模板与用户计划两层 |
| 健康画像 | 从血压、血糖、心率、睡眠、运动、饮食 6 个维度对用户健康的量化评分 |
| 慢病风险评估 | 对高血压、糖尿病、高血脂、冠心病 4 类疾病的风险等级评定 |
| MVVM | Model-View-ViewModel，Vue 采用的前端数据绑定模式 |
| REST | 表述性状态传递，本系统后端接口设计风格 |
| Pinia | Vue 3 官方推荐的状态管理库，管理登录态、用户信息与未读消息数 |
| MyBatis-Plus | MyBatis 增强工具，内置通用 CRUD、条件构造器与分页插件 |
| Redis | 内存键值数据库，本系统用于缓存、验证码、会话 token 与防重 |
| Spring Security | Spring 官方安全框架，本系统基于过滤器链 + JWT 实现认证与授权 |

### 1.4 参考资料

1. 素材包 `healthManager/` 前端原型（9 个 HTML 页面、style.css、img 图片资源）
2. 素材包 `health_manager.sql` 数据库脚本（12 张表 + 测试数据）
3. Vue.js 3.x 官方文档、Vite / Vue Router 4 / Pinia 2 官方文档、ECharts 5 官方文档、axios 使用文档
4. Spring Boot 2.7.x 参考手册、Spring Security 5.7 参考手册、MyBatis-Plus 3.5.x 官方文档、Redis 官方文档
5. MySQL 8.0 参考手册、GB/T 8567《计算机软件文档编制规范》

## 2 总体设计

### 2.1 系统架构

系统采用前后端分离的 B/S 架构，分三层：

```
┌─────────────────────────────────────────────┐
│  表现层（前端，Vue 3 工程）                  │
│  Vue 3 + Vite + Vue Router + Pinia          │
│  ECharts 5 + axios                          │
│  视图：登录/首页/我的健康/报告/分析/         │
│  计划/服务/消息/设置（路由懒加载）           │
└──────────────────┬──────────────────────────┘
                   │ HTTP / JSON（REST API，JWT）
┌──────────────────▼──────────────────────────┐
│  业务层（后端）                              │
│  Spring Security 过滤器链（认证/授权）       │
│  Controller → Service → Mapper(MyBatis-Plus)│
│  8 个业务模块（见 2.3 节）                   │
└──────────┬───────────────────┬──────────────┘
           │ JDBC              │ Redis 客户端
┌──────────▼──────────┐ ┌──────▼─────────────┐
│  MySQL 8.0          │ │  Redis 6.x         │
│  health_manager 库  │ │  缓存/验证码/      │
│  12 张表            │ │  会话/防重         │
│  本地文件（报告PDF）│ │                    │
└─────────────────────┘ └────────────────────┘
```

前端原型当前以页面内写死的示例数据 + localStorage 模拟数据交互；正式实现按第 5 章设计将原型升级为 Vue 3 单页应用（SPA），由 Vue Router 承接页面导航、Pinia 管理全局状态，axios 请求指向后端 REST API，由后端读写 MySQL 完成真实数据闭环，热点数据经 Redis 缓存加速。

### 2.2 技术选型

| 层次 | 技术 | 版本 | 选型理由 |
|------|------|------|---------|
| 前端框架 | Vue 3（Composition API + `<script setup>`） | 3.4.x | 组合式 API 逻辑复用性好；`<script setup>` 减少模板代码 |
| 构建工具 | Vite | 5.x | 秒级冷启动与热更新，原生 ESM 开发体验 |
| 路由 | Vue Router | 4.x | SPA 路由 + 导航守卫做登录拦截 |
| 状态管理 | Pinia | 2.x | Vue 3 官方推荐，管理用户/消息/偏好全局状态 |
| 图表库 | ECharts | 5.x | 折线图、仪表盘、雷达图开箱即用，主题可定制 |
| HTTP 客户端 | axios | 1.x | 基于 Promise，拦截器统一注入 token、处理 401 |
| 后端框架 | Spring Boot | 2.7.x | 内嵌容器、自动装配，快速开发 REST 服务 |
| 安全框架 | Spring Security + JJWT | 5.7 / 0.11.x | 过滤器链统一认证授权，方法级注解控权 |
| 持久层 | MyBatis-Plus | 3.5.x | 通用 CRUD 免 XML，Lambda 条件构造器类型安全，分页插件开箱即用 |
| 缓存/中间件 | Redis（Spring Data Redis + Lettuce） | 6.x | 验证码 TTL、会话 token、接口防重与热点缓存 |
| 数据库 | MySQL | 8.0 | InnoDB 事务支持，utf8mb4 字符集 |
| 密码加密 | BCrypt（Spring Security 内置） | — | 自带盐值与慢哈希；存量 MD5 数据登录时兼容并引导重置 |

### 2.3 功能模块划分

| 编号 | 模块 | 对应页面 | 主要职责 |
|------|------|---------|---------|
| M01 | 登录认证模块 | index.html | 账号登录、验证码登录、记住账号、会话保持 |
| M02 | 首页概览模块 | home.html | 今日体征指标卡、健康打卡 |
| M03 | 体征监测模块 | health.html | 体征趋势图（6 类体征 × 4 种时间范围）、综合趋势对比、设备管理 |
| M04 | 健康报告模块 | report.html | 体检报告列表、健康评估（评分趋势 + 仪表盘）、报告归档与下载 |
| M05 | 健康分析模块 | analysis.html | 血压趋势分析、糖尿病风险仪表盘、慢病风险网格、健康画像雷达图 |
| M06 | 干预计划模块 | plan.html | 我的计划（进度 + 任务清单勾选）、计划库浏览与加入、干预成效展示 |
| M07 | 消息通知模块 | message.html | 消息分类筛选、未读标记、已读回执 |
| M08 | 系统设置模块 | service.html / settings.html | 资料卡展示、个人资料编辑、通知偏好、主题设置、退出登录 |

### 2.4 运行环境

| 项目 | 要求 |
|------|------|
| 客户端 | Chrome / Edge 等现代浏览器，分辨率建议 1280×800 以上 |
| Web 服务器 | Nginx（静态资源）或 Spring Boot 内嵌 Tomcat |
| 应用服务 | JDK 1.8+，Spring Boot 2.7.x |
| 数据库服务 | MySQL 8.0，存储引擎 InnoDB，字符集 utf8mb4 |
| 缓存服务 | Redis 6.x（单机即可，生产建议开启 AOF 持久化） |
| 文件存储 | 服务器本地目录 `/files`（报告 PDF），建议生产环境替换为对象存储 |

## 3 数据库设计

### 3.1 数据库概况

- 库名：`health_manager`，字符集 `utf8mb4`，排序规则 `utf8mb4_general_ci`，存储引擎 InnoDB。
- 共 12 张表；按设计约定**未建外键约束与普通索引**，表间关联由应用层维护（关联列均有注释说明）。
- 主键统一采用 `BIGINT AUTO_INCREMENT`。

### 3.2 实体关系（ER）说明

```
sys_user（用户，核心实体）
 ├─1:N─ device              设备
 ├─1:N─ sign_record         体征记录（另关联 device.device_id 作为数据来源）
 ├─1:N─ health_report       健康报告
 ├─1:N─ health_analysis     健康分析（趋势/画像）
 ├─1:N─ risk_assessment     慢病风险评估
 ├─1:N─ intervention_plan   干预计划
 ├─1:N─ message             消息通知
 ├─1:N─ achievement         成就
 └─1:N─ punch_record        健康打卡

plan_library（计划库模板，不关联用户）
 └─1:N─ intervention_plan.source_lib_id（用户加入模板后生成；自定义计划为 NULL）

intervention_plan
 └─1:N─ plan_task           计划任务清单
```

### 3.3 表结构详细设计

#### 3.3.1 sys_user 用户表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| user_id | BIGINT | 否 | 自增 | 主键 |
| username | VARCHAR(50) | 否 | — | 登录账号 |
| password | VARCHAR(100) | 否 | — | 密码（加密存储，测试数据为 MD5） |
| name | VARCHAR(50) | 否 | — | 真实姓名 |
| phone | VARCHAR(20) | 否 | — | 手机号（登录凭据之一） |
| email | VARCHAR(100) | 是 | NULL | 邮箱 |
| gender | VARCHAR(10) | 是 | '男' | 性别：男/女 |
| birth_date | DATE | 是 | NULL | 出生日期 |
| address | VARCHAR(200) | 是 | NULL | 居住地址 |
| role | VARCHAR(20) | 否 | '普通用户' | 角色：普通用户/医生/管理员 |
| avatar | VARCHAR(255) | 是 | NULL | 头像 URL |
| status | TINYINT | 否 | 1 | 账号状态：0 禁用 1 启用 |
| create_time | DATETIME | 否 | 当前时间 | 创建时间 |
| update_time | DATETIME | 否 | 当前时间（自动更新） | 更新时间 |

#### 3.3.2 device 设备表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| device_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 所属用户，逻辑关联 sys_user |
| device_name | VARCHAR(50) | 否 | — | 设备名称，如"智能手环" |
| device_type | VARCHAR(30) | 否 | — | 类型：手环/血压计/体重秤/血糖仪 |
| status | VARCHAR(20) | 否 | '已连接' | 连接状态：已连接/未连接 |
| battery | INT | 否 | 0 | 电量百分比 0-100 |
| bind_time | DATETIME | 否 | 当前时间 | 绑定时间 |

#### 3.3.3 sign_record 体征记录表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| record_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 用户，逻辑关联 sys_user |
| sign_type | VARCHAR(20) | 否 | — | heart/bp/glucose/weight/spo2/sleep/steps |
| value | DECIMAL(10,2) | 否 | — | 测量主值（心率值、收缩压、血糖值等） |
| value2 | DECIMAL(10,2) | 是 | NULL | 测量次值（仅血压类型存舒张压） |
| unit | VARCHAR(20) | 否 | — | 单位：次/分、mmHg、mmol/L、kg、%、小时、步 |
| measure_time | DATETIME | 否 | — | 测量时间 |
| source | VARCHAR(20) | 否 | '手动' | 数据来源：手动录入/设备同步 |
| device_id | BIGINT | 是 | NULL | 来源设备（手动录入为空） |
| create_time | DATETIME | 否 | 当前时间 | 记录创建时间 |

设计要点：血压的收缩压/舒张压共用一行，收缩压存 `value`、舒张压存 `value2`，避免拆表；其余体征 `value2` 置 NULL。

#### 3.3.4 health_report 健康报告表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| report_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 用户，逻辑关联 sys_user |
| report_type | VARCHAR(30) | 否 | — | 体检报告/健康评估报告 |
| title | VARCHAR(100) | 否 | — | 报告标题 |
| report_date | DATE | 否 | — | 报告日期 |
| status | VARCHAR(20) | 否 | '正常' | 结论：正常/良好/异常 |
| score | INT | 是 | NULL | 健康评分 0-100（健康评估报告使用） |
| file_url | VARCHAR(255) | 是 | NULL | 报告 PDF 下载地址 |
| is_archived | TINYINT | 否 | 0 | 是否归档：0 否 1 是 |
| create_time | DATETIME | 否 | 当前时间 | 创建时间 |

#### 3.3.5 health_analysis 健康分析表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| analysis_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 用户，逻辑关联 sys_user |
| analysis_type | VARCHAR(30) | 否 | — | trend 趋势分析 / portrait 健康画像 |
| analysis_date | DATE | 否 | — | 分析日期 |
| content | TEXT | 是 | NULL | 分析结果（JSON 格式，存多维度数值） |
| conclusion | VARCHAR(500) | 是 | NULL | 分析结论/健康建议 |
| create_time | DATETIME | 否 | 当前时间 | 创建时间 |

`content` JSON 约定：trend 型存 `{"heart":[...],"bp":[...],"glucose":[...]}`（血糖数值 ×10 取整存储）；portrait 型存六维评分 `{"bp":85,"glucose":88,"heart":80,"sleep":72,"sport":65,"diet":78}`。

#### 3.3.6 risk_assessment 慢病风险评估表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| risk_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 用户，逻辑关联 sys_user |
| disease | VARCHAR(30) | 否 | — | 评估疾病：高血压/糖尿病/高血脂/冠心病 |
| risk_level | VARCHAR(20) | 否 | — | 低风险/中风险/高风险 |
| score | INT | 否 | — | 风险分数 0-100 |
| advice | VARCHAR(200) | 是 | NULL | 健康建议 |
| assess_date | DATE | 否 | — | 评估日期 |
| create_time | DATETIME | 否 | 当前时间 | 创建时间 |

#### 3.3.7 plan_library 计划库模板表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| lib_id | BIGINT | 否 | 自增 | 主键 |
| plan_name | VARCHAR(100) | 否 | — | 计划名称 |
| description | VARCHAR(500) | 是 | NULL | 计划描述 |
| tags | VARCHAR(100) | 是 | NULL | 标签，逗号分隔，如"饮食,控糖" |
| create_time | DATETIME | 否 | 当前时间 | 创建时间 |

#### 3.3.8 intervention_plan 用户干预计划表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| plan_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 用户，逻辑关联 sys_user |
| source_lib_id | BIGINT | 是 | NULL | 来源模板，逻辑关联 plan_library（自定义计划为 NULL） |
| plan_name | VARCHAR(100) | 否 | — | 计划名称 |
| tag | VARCHAR(50) | 是 | NULL | 计划标签，如"专项饮食" |
| description | VARCHAR(500) | 是 | NULL | 计划描述 |
| start_date | DATE | 否 | — | 开始日期 |
| end_date | DATE | 否 | — | 结束日期 |
| progress | INT | 否 | 0 | 完成进度 0-100，含 CHECK 约束 |
| status | VARCHAR(20) | 否 | '进行中' | 进行中/已完成/已停止 |
| create_time | DATETIME | 否 | 当前时间 | 创建时间 |

#### 3.3.9 plan_task 计划任务表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| task_id | BIGINT | 否 | 自增 | 主键 |
| plan_id | BIGINT | 否 | — | 所属计划，逻辑关联 intervention_plan |
| task_text | VARCHAR(200) | 否 | — | 任务内容 |
| frequency | VARCHAR(20) | 否 | '每日' | 执行频率：每日/每周 |
| is_done | TINYINT | 否 | 0 | 0 未完成 1 已完成 |
| sort | INT | 否 | 0 | 排序号 |
| create_time | DATETIME | 否 | 当前时间 | 创建时间 |

#### 3.3.10 message 消息通知表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| msg_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 接收用户，逻辑关联 sys_user |
| title | VARCHAR(100) | 否 | — | 消息标题 |
| content | VARCHAR(500) | 否 | — | 消息内容 |
| msg_type | VARCHAR(30) | 是 | NULL | 报告/提醒/系统/成就 |
| icon | VARCHAR(30) | 是 | NULL | 图标名称（对应前端 ICONS 库） |
| color | VARCHAR(20) | 是 | NULL | 图标颜色 |
| bg | VARCHAR(20) | 是 | NULL | 图标背景色 |
| is_read | TINYINT | 否 | 0 | 0 未读 1 已读 |
| create_time | DATETIME | 否 | 当前时间 | 消息时间 |

#### 3.3.11 achievement 成就表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| achievement_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 用户，逻辑关联 sys_user |
| title | VARCHAR(100) | 否 | — | 成就标题，如"坚持之星" |
| description | VARCHAR(500) | 是 | NULL | 成就描述 |
| icon | VARCHAR(30) | 是 | NULL | 成就图标 |
| unlock_time | DATETIME | 否 | 当前时间 | 解锁时间 |

#### 3.3.12 punch_record 健康打卡表

| 字段 | 类型 | 允许空 | 默认值 | 说明 |
|------|------|--------|--------|------|
| punch_id | BIGINT | 否 | 自增 | 主键 |
| user_id | BIGINT | 否 | — | 用户，逻辑关联 sys_user |
| punch_date | DATE | 否 | — | 打卡日期 |
| create_time | DATETIME | 否 | 当前时间 | 打卡时间 |

约束：同一用户同一 `punch_date` 只允许一条记录（应用层先查后插，或建议增加 `UNIQUE(user_id, punch_date)` 唯一索引）。

### 3.4 索引与性能建议

当前脚本仅保留主键。随数据量增长，建议补充以下索引：

| 表 | 建议索引 | 支撑查询 |
|----|---------|---------|
| sign_record | (user_id, sign_type, measure_time) | 体征趋势按类型与时间范围查询 |
| message | (user_id, is_read) | 未读数角标统计 |
| punch_record | UNIQUE (user_id, punch_date) | 打卡防重 |
| intervention_plan | (user_id, status) | 我的计划列表 |
| sys_user | UNIQUE (username)、UNIQUE (phone) | 登录查询与注册防重 |

## 4 接口设计

### 4.1 接口约定

- 风格：REST，统一前缀 `/api`；数据格式 JSON，编码 UTF-8。
- 认证：Spring Security 过滤器链 + JWT。登录成功后签发 token，除 `/api/auth/**` 公开接口外均需携带请求头 `Authorization: Bearer <token>`；JwtAuthenticationFilter 校验签名并检查 Redis 中 token 是否有效（支持主动注销），认证通过后将用户信息写入 SecurityContext。后端据此解析 user_id，前端不再传用户 ID，防止越权。
- 验证码与会话：短信验证码存 Redis（key `sms:{phone}`，TTL 5 分钟）；登录 token 存 Redis（key `token:{userId}`，TTL 与 JWT 有效期一致），登出即删除，实现可吊销会话。
- 统一响应结构：

```json
{ "code": 200, "message": "success", "data": { } }
```

| code | 含义 |
|------|------|
| 200 | 成功 |
| 400 | 参数校验失败 |
| 401 | 未登录或 token 失效 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

### 4.2 接口清单

#### M01 登录认证

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/auth/login | POST | 账号（手机号）+密码登录；成功返回 token 与用户信息 |
| /api/auth/sms-login | POST | 手机号 + 短信验证码登录 |
| /api/auth/sms-code | POST | 发送短信验证码（60 秒倒计时防重发） |
| /api/auth/register | POST | 注册（原型中"立即注册"入口） |
| /api/auth/logout | POST | 退出登录，注销 token |

请求示例（POST /api/auth/login）：

```json
{ "phone": "13812341234", "password": "123456" }
```

响应 data 示例：

```json
{ "token": "eyJhbGciOi...", "userId": 1, "name": "张三", "role": "普通用户" }
```

处理逻辑：按手机号查 sys_user → 校验 status=1 → BCrypt（兼容旧 MD5）密码比对 → 签发 JWT 并写入 Redis → 返回 token 与用户信息。失败统一返回 401 与"手机号或密码错误"，不区分错误类型以防账号枚举。验证码登录：先比对 Redis 中 `sms:{phone}` 的验证码，命中即删（一次性），再走同一签发流程。

#### M02 首页概览

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/home/summary | GET | 今日指标卡：心率、血压（收缩/舒张）、血糖、今日步数 + 正常范围文案 |
| /api/home/punch | POST | 健康打卡（当日唯一，重复打卡返回提示） |
| /api/home/punch/status | GET | 查询今日是否已打卡 |

今日指标取值规则：各体征类型取**当日最新一条** sign_record；步数取当日记录的 value；无数据时对应指标卡显示 `--`。

#### M03 体征监测

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/signs/trend | GET | 单体征趋势。参数：signType、range（7d/30d/90d/custom）、begin、end；返回日期序列与数值序列 |
| /api/signs/stats | GET | 单体征统计：平均值/最大值/最小值（参数同上） |
| /api/signs/compare | GET | 综合趋势对比：一次返回心率、收缩压、血糖三序列（血糖 ×10 归一化） |
| /api/signs | POST | 手动录入体征记录（值域校验见 6.2 节） |
| /api/devices | GET | 当前用户设备列表 |
| /api/devices/{id} | PUT | 更新设备状态/电量（设备同步场景） |

#### M04 健康报告

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/reports | GET | 报告列表。参数：type（体检报告/健康评估报告）、archived（0/1） |
| /api/reports/{id} | GET | 报告详情 |
| /api/reports/{id}/download | GET | 下载报告 PDF（文件流） |
| /api/reports/{id}/archive | PUT | 归档/取消归档 |
| /api/assessment/latest | GET | 最新健康评估：评分趋势序列 + 当前评分（仪表盘） |

#### M05 健康分析

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/analysis/bp-trend | GET | 血压趋势（收缩压/舒张压双序列） |
| /api/analysis/diabetes-risk | GET | 糖尿病风险评估（分数 + 等级 + 较上次变化） |
| /api/analysis/risks | GET | 4 类慢病风险列表（等级、分数、建议） |
| /api/analysis/portrait | GET | 健康画像六维评分 + 结论 |
| /api/analysis/refresh | POST | 触发重新分析（重算 trend/portrait/risk 并落库） |

#### M06 干预计划

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/plans/mine | GET | 我的计划列表（含进度、状态、任务清单） |
| /api/plans | POST | 加入计划库模板生成用户计划（source_lib_id 记录来源，并按模板初始化任务清单）；自定义计划传 planName 等字段 |
| /api/plans/{id}/tasks | GET | 计划任务清单 |
| /api/plans/tasks/{taskId} | PUT | 勾选/取消任务；服务端重算 progress = 已完成任务数 ÷ 总任务数 × 100 |
| /api/plans/{id}/status | PUT | 更新计划状态（进行中/已完成/已停止） |
| /api/plans/{id}/effect | GET | 干预成效：计划期内体征对比（如收缩压均值较干预前下降值） |
| /api/plan-library | GET | 计划库模板列表 |

干预成效计算规则：取 start_date 前 7 天收缩压均值 A 与计划期内收缩压均值 B，返回 `A - B`；数据不足 7 天时返回提示"数据不足，暂无法评估"。

#### M07 消息通知

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/messages | GET | 消息列表，参数 type（全部/报告/提醒/系统/成就） |
| /api/messages/unread-count | GET | 未读数（顶栏角标轮询，建议 60 秒一次） |
| /api/messages/{id}/read | PUT | 标记单条已读 |
| /api/messages/read-all | PUT | 全部标记已读 |

#### M08 用户与设置

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/user/profile | GET | 获取个人资料 |
| /api/user/profile | PUT | 修改个人资料（姓名、手机号、邮箱、性别、出生日期、地址） |
| /api/user/preferences | GET/PUT | 通知开关偏好（报告通知/异常提醒/计划提醒/成就通知） |
| /api/user/theme | PUT | 主题设置（默认蓝/护眼绿/深色） |
| /api/user/achievements | GET | 成就列表（健康服务页成就横幅） |

## 5 前端详细设计

### 5.1 页面结构总览

正式实现将 9 个原型页改造为 Vue 3 路由视图（路径 = 原页面名，路由懒加载），公共骨架抽为布局组件：

| 路由路径 | 视图组件 | 核心组件/视图 |
|---------|--------|--------------|
| /login | LoginView | 左侧品牌区（login-hero）+ 右侧登录卡（账号/验证码双 Tab） |
| /home | HomeView | 横幅（含打卡卡）+ 4 张体征指标卡 |
| /health | HealthView | 三 Tab：体征数据（左导航 + 趋势图 + 统计卡）、趋势分析、设备管理 |
| /report | ReportView | 三 Tab：体检报告列表、健康评估（折线 + 仪表盘）、报告归档 |
| /analysis | AnalysisView | 三 Tab：健康趋势（血压图 + 风险仪表盘 + 建议卡）、风险评估网格、健康画像雷达图 |
| /plan | PlanView | 两 Tab：我的计划（计划卡 + 任务清单 + 干预成效）、计划库 |
| /service | ServiceView | 资料卡 + 快捷入口宫格 + 成就横幅 |
| /message | MessageView | 类型 Tab + 消息列表（未读高亮，点击标已读） |
| /settings | SettingsView | 个人资料表单卡 + 通知偏好/主题/退出登录卡 |

### 5.2 全局布局与公共机制

- **工程结构**：Vite + Vue 3 SFC（`<script setup>`）。`src/` 下划分 `views/`（9 个路由视图）、`components/`（AppShell、Icon、MetricCard、ChartPanel、TaskItem 等复用组件）、`stores/`（Pinia）、`router/`、`api/`（axios 封装）、`utils/`、`assets/`。
- **路由与守卫**：Vue Router 4，`/login` 无需认证；全局前置守卫 `router.beforeEach` 校验 Pinia 中的 token，未登录访问业务页重定向 `/login`；登录成功后跳转来源页。
- **AppShell 布局组件**：顶栏（logo、平台名、消息铃铛 + 未读角标、用户徽章、退出按钮）+ 左侧导航（8 个菜单项，当前路由高亮，`<router-view>` 渲染主内容区）。各业务视图嵌套在 AppShell 子路由下。
- **Pinia 全局状态**：`useUserStore`（token、用户信息、角色）、`useMessageStore`（消息列表、未读数，轮询刷新）、`usePreferenceStore`（通知开关、主题）。组件内一律通过 store 读写，替代原型中的 localStorage。
- **icon 图标组件**：原型内联 SVG path 字典（ICONS 对象）改造为 `<BaseIcon name="...">` 组合式组件，约 30 个图标按名称引用，零外部依赖。
- **图表工具函数**：`baseGrid()` 生成统一坐标轴样式；`useChart()` 组合式函数封装 ECharts 初始化/复用（重复渲染前 dispose）、`onMounted` 挂载、`onUnmounted` 释放实例并解绑 resize 监听，防止内存泄漏。
- **配色规范**：主色 `#1668ed`；语义色——红 `#ff4d4f`（心率/高风险）、橙 `#fa8c16`（血糖/中风险）、绿 `#52c41a`（良好/低风险）、紫 `#722ed1`（成就/睡眠）、青 `#13c2c2`（体重）；文字色 `#1f2937 / #4b5563 / #8a94a6` 三级。
- **过渡方案**：原型数据写死在 Vue data 中（如 home 指标卡、health 六类体征序列、plan 任务清单），消息列表使用 localStorage 持久化；正式实现统一替换为 axios（`src/api/` 统一封装）调用第 4 章接口，并通过请求拦截器注入 token、响应拦截器统一处理 401 清除 Pinia 登录态并跳转登录页。

### 5.3 关键页面交互设计

#### 5.3.1 登录页（index.html）

| 交互 | 设计 |
|------|------|
| 双 Tab 登录 | 账号登录（手机号 + 密码，密码可明文切换）/ 验证码登录（手机号 + 6 位验证码） |
| 验证码倒计时 | 点击"获取验证码"后 60 秒倒计时，期间禁止重复发送 |
| 记住账号 | 勾选后手机号写入 localStorage（键 `hm_phone`），下次进入自动回填 |
| 表单校验 | 手机号非空、密码非空，前端 alert 提示；正式版增加 11 位手机号正则校验 |

#### 5.3.2 我的健康——体征数据 Tab（health.html）

- 左侧体征导航：心率（红）、血压（蓝）、血糖（橙）、体重（青）、血氧（紫）、睡眠（紫）6 项，点击切换。
- 主区：趋势折线图（平滑曲线 + 渐变面积），Y 轴范围 = 该体征统计最小值 −5 ~ 最大值 +5；下方三张统计卡（平均/最高/最低）。
- 时间范围切换：近 7 天 / 近 30 天 / 近 90 天 / 自定义，切换后重新请求 `/api/signs/trend` 与 `/api/signs/stats`。
- 血压类型同时绘制收缩压与舒张压双序列（value/value2）。

#### 5.3.3 健康分析（analysis.html）

- 血压趋势：收缩压（蓝）与舒张压（绿）双折线，X 轴为近 7 天日期。
- 糖尿病风险仪表盘：gauge 分段着色 0-30 绿（低）、30-70 黄（中）、70-100 红（高），指针色随等级，附"较上次无变化/上升/下降"文案。
- 健康画像：六维雷达图（血压/血糖/心率/睡眠/运动/饮食，各维满分 100），面积填充半透明主色。
- 底部建议卡：灯泡图标 + 分析结论文案（来自 health_analysis.conclusion）。

#### 5.3.4 干预计划（plan.html）

- 我的计划卡：计划名 + 标签 + 起止日期 + 状态徽章；进度条按 progress 百分比渲染。
- 任务清单：每项含圆形勾选框，点击切换完成态（划线样式），前端即时更新后调 `PUT /api/plans/tasks/{taskId}`，由后端重算进度。
- 干预成效卡：趋势图标 + "血压下降 X mmHg" 文案 + 90px 迷你趋势图（计划期内收缩压序列）。
- 计划库：模板卡片（名称、描述、标签），点击"加入计划"调 `POST /api/plans`，成功后切回"我的计划"。

#### 5.3.5 消息通知（message.html）

- Tab 筛选：全部/报告/提醒/系统/成就，前端 computed 过滤。
- 未读消息标题加粗 + 左侧强调；点击消息项立即调已读接口并更新角标。
- 空态：居中"暂无消息"。

## 6 后端模块详细设计

### 6.1 分层与包结构

```
com.neusoft.healthmanager
├── controller      // REST 接口层：参数校验、组装响应
├── service         // 业务层：核心逻辑、跨表事务
│   └── impl        // 继承 ServiceImpl<M, T> 获得通用 CRUD
├── mapper          // 继承 BaseMapper<T>，复杂查询用 XML 补充
├── entity          // 与 12 张表一一对应，@TableName/@TableId 注解
├── dto / vo        // 请求/响应对象
├── common          // 统一响应体、全局异常处理、常量、RedisKey 常量
├── config          // SecurityConfig、MybatisPlusConfig（分页插件）、
│                   // RedisConfig（序列化）、Web/跨域配置
├── security        // JwtAuthenticationFilter、UserDetailsServiceImpl、
│                   // JwtTokenProvider、AccessDeniedHandler
└── util            // 日期工具、脱敏工具
```

框架约定：Service/Mapper 一律继承 MyBatis-Plus 的 `IService`/`BaseMapper`，单表 CRUD 与简单条件查询（LambdaQueryWrapper）免写 SQL；趋势统计、成效对比等复杂查询写在 Mapper XML 中；分页统一走 MyBatis-Plus 分页插件（`PaginationInnerInterceptor`）。

### 6.2 关键业务逻辑

#### 6.2.1 体征趋势统计（M03）

1. 按 user_id + sign_type + 时间范围查询 sign_record（LambdaQueryWrapper + between(measure_time)），按 measure_time 升序；范围查询建议走 Mapper XML 聚合。
2. 趋势序列：日期数组（去重的测量日期，格式 MM/dd）+ 数值数组；血压同时返回 value、value2 双数组。
3. 统计值：AVG / MAX / MIN（血压按收缩压计算，保留 1 位小数）。
4. 范围参数映射：7d → CURDATE() − 6 天；30d / 90d 同理；custom → begin/end 必填且 begin ≤ end。
5. Redis 缓存：key `sign:trend:{userId}:{signType}:{range}`，TTL 10 分钟；体征录入/设备同步成功后按 user_id 失效相关缓存。

#### 6.2.2 慢病风险评估规则（M05）

风险分 score ∈ [0, 100]，等级映射：score < 30 → 低风险；30 ≤ score < 70 → 中风险；score ≥ 70 → 高风险。

示例基线（可配置为规则表，后续由医生角色维护）：

| 疾病 | 主要输入 | 打分参考 |
|------|---------|---------|
| 高血压 | 近 30 天收缩压均值、高血压史 | 均值 <120 记 10-20 分；120-139 记 30-45；≥140 记 60+ |
| 糖尿病 | 近 30 天空腹血糖均值 | <6.1 记 10-20；6.1-7.0 记 35-50；>7.0 记 65+ |
| 高血脂 | 体检报告血脂项（人工/导入） | 按报告结论映射 |
| 冠心病 | 年龄、血压、心率变异性 | 综合加权 |

每次评估生成 risk_assessment 记录，"较上次变化"取同 disease 上一次记录的 score 差值。

#### 6.2.3 干预计划进度与成效（M06）

- 任务勾选：更新 plan_task.is_done → 事务内 `progress = ROUND(100 * SUM(is_done) / COUNT(*))` 回写 intervention_plan → 全部完成时 status 置"已完成"并发成就/消息。
- 加入模板：复制 plan_library 的名称与描述到 intervention_plan（source_lib_id 记录来源），并插入该模板默认任务集（模板任务配置可存于 plan_library 扩展表或后端常量）。
- 成效计算见 4.2 节 M06 规则。

#### 6.2.4 健康打卡与成就（M02 / M08）

1. 打卡防重：Redis `SETNX punch:{userId}:{yyyyMMdd}`，TTL 至当日 24 点；设置成功才插入 punch_record，未命中（已打卡）直接返回提示——避免先查后插的并发窗口。
2. 连续打卡天数：按 punch_date 倒序遍历，中断即止，得到 streak；结果缓存 Redis（key `punch:streak:{userId}`，TTL 1 小时），打卡后失效。
3. 成就解锁：streak 达到阈值（30 天 → "坚持之星"）时插入 achievement，并同步写入 message（msg_type=成就），前端角标 +1。

#### 6.2.5 消息生成时机（M07）

| 触发事件 | 消息类型 | 示例文案 |
|---------|---------|---------|
| 健康评估报告生成 | 报告 | "您的 X 月健康评估已生成，点击查看详情。" |
| 体征越界（收缩压 ≥140 或空腹血糖 >7.0 等） | 提醒 | "您今日血压测量值偏高（145/95 mmHg），建议及时监测并就医。" |
| 每日计划任务提醒（定时任务 20:00） | 提醒 | "今日任务：……请记得完成打卡。" |
| 成就解锁 | 成就 | "恭喜您连续健康打卡 30 天，获得「坚持之星」成就徽章！" |
| 管理员发布 | 系统 | 维护公告等 |

体征越界检测在体征录入/设备同步入口处同步执行；定时提醒用 Spring @Scheduled。

#### 6.2.6 Redis Key 设计总表

| Key 模式 | 类型 | TTL | 用途 |
|---------|------|-----|------|
| sms:{phone} | String | 5 分钟 | 短信验证码，一次性（命中即删） |
| sms:limit:{phone} | String | 60 秒 | 验证码发送频控（60 秒 1 条） |
| token:{userId} | String | 2 小时（可刷新） | 登录会话，登出即删，支持主动吊销 |
| login:fail:{phone} | String | 10 分钟 | 登录失败计数（5 次锁定） |
| sign:trend:{userId}:{signType}:{range} | String(JSON) | 10 分钟 | 体征趋势/统计缓存 |
| punch:{userId}:{yyyyMMdd} | String | 当日 24 点 | 打卡防重（SETNX） |
| punch:streak:{userId} | String | 1 小时 | 连续打卡天数缓存 |
| unread:{userId} | String | 60 秒 | 顶栏未读角标缓存 |

序列化约定：值统一用 JSON 字符串（Jackson），RedisTemplate 配置 StringRedisSerializer（key）+ GenericJackson2JsonRedisSerializer（value）。

### 6.3 权限与角色（Spring Security）

SecurityConfig 配置要点：

- 放行 `/api/auth/**`（登录/注册/验证码）与静态资源；其余 `/api/**` 需认证。
- `SessionCreationPolicy.STATELESS`，禁用 CSRF（纯 token API），开启 CORS 配置。
- `addFilterBefore(JwtAuthenticationFilter, UsernamePasswordAuthenticationFilter)`。
- 角色映射：sys_user.role → `ROLE_USER` / `ROLE_DOCTOR` / `ROLE_ADMIN`（UserDetailsServiceImpl 装载）。
- 方法级控权：管理端接口加 `@PreAuthorize("hasRole('ADMIN')")`；医生端加 `hasAnyRole('DOCTOR','ADMIN')`。

| 角色 | 权限 |
|------|------|
| 普通用户（ROLE_USER） | 本人全部数据读写 |
| 医生（ROLE_DOCTOR） | 查看绑定患者的体征/报告/计划，可维护风险评估规则与建议 |
| 管理员（ROLE_ADMIN） | 用户管理（启用/禁用）、计划库模板维护、系统公告发布 |

数据权限在 Service 层强制校验"资源属主 = SecurityContext 用户"，杜绝横向越权；认证/授权失败由自定义 AccessDeniedHandler 与 AuthenticationEntryPoint 输出统一 JSON（403/401）。

## 7 出错处理与安全设计

### 7.1 出错处理

- 全局异常处理器（@RestControllerAdvice）兜底：业务异常返回对应 code 与中文 message；未知异常返回 500 与"系统繁忙"，细节写日志不外泄。
- 参数校验：JSR-303 注解（@NotNull、@Pattern、@Min/@Max）+ 体征值域白名单（心率 30-220、收缩压 60-260、舒张压 40-160、血糖 1.0-33.3、血氧 50-100、睡眠 0-24 小时、步数 0-100000），越界值拒收并提示。
- 前端：axios 响应拦截器统一处理——401 清除本地 token 跳登录页；400 弹出 message；网络异常提示"网络连接失败，请稍后重试"。
- 文件下载：报告不存在或无权限时返回 404/403 JSON，前端不触发保存。

### 7.2 安全设计

| 项 | 设计 |
|----|------|
| 密码存储 | BCryptPasswordEncoder（自带盐值慢哈希）；存量 MD5 测试数据登录时兼容比对并引导重置 |
| 认证授权 | Spring Security 过滤器链统一入口；JWT 签名校验 + Redis 有效期校验双因子，注销可吊销 |
| 越权防护 | 所有按 id 的读写先校验属主；user_id 一律取自 SecurityContext，接口层不可信 |
| SQL 注入 | MyBatis-Plus 预编译参数与 Lambda 条件构造器，禁用字符串拼接 |
| XSS | 前端插值默认转义（Vue 模板）；富文本字段入库前过滤 |
| 敏感数据 | 手机号展示脱敏（138****1234）；健康数据接口仅限本人/授权医生 |
| 接口防刷 | 验证码接口 Redis 限流（60 秒 1 条）；登录失败 5 次锁定 10 分钟（Redis 计数） |
| 传输安全 | 生产环境强制 HTTPS；token 仅存内存 + localStorage，过期自动刷新 |

## 8 系统部署与测试要点

### 8.1 部署步骤

1. 执行 `health_manager.sql` 初始化数据库（脚本含 DROP 重建，注意仅用于开发环境）。
2. 启动 Redis 6.x（默认 6379，生产建议开启 AOF）；后端配置 application.yml（MySQL 连接、Redis 连接、JWT 密钥与有效期、文件存储路径），打包为可执行 jar 部署。
3. 前端 `npm run build` 产出 dist 静态资源，由 Nginx 托管；`/api` 反向代理至后端 8080 端口，History 路由需配置 `try_files ... /index.html` 回退。
4. 验证账号：zhangsan / 123456（普通用户），lisi / 123456（管理员）。

### 8.2 测试要点

| 类别 | 用例要点 |
|------|---------|
| 登录 | 正确/错误密码、禁用账号、验证码过期（Redis TTL）、重复发送限流、连续失败锁定 |
| 会话 | JWT 过期返回 401、登出后 token 立即失效（Redis 吊销）、未登录访问受保护路由重定向 /login |
| 体征 | 各类型值域边界拒收、7/30/90 天范围切换数据正确、血压双值展示、录入后趋势缓存失效 |
| 计划 | 任务全勾选后进度 100% 且状态自动完成、加入模板生成任务清单、成效数据不足提示 |
| 打卡 | 当日重复打卡拦截（Redis SETNX）、连续 30 天成就触发且消息生成 |
| 消息 | 未读角标与列表一致、单条/全部已读、类型筛选 |
| 安全 | 篡改 token 被拒（401/403）、越权访问他人资源被拒、SQL 注入用例、手机号脱敏展示 |
