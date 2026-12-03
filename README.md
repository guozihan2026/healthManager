# 东软居民健康管理慢病干预平台（healthManager）

前后端分离的慢病健康管理演示项目：体征记录与趋势、健康评估、风险分析、干预计划、消息通知，
并包含一个「部门-员工 一对多关联查询」的教学实验接口。

- 后端：Spring Boot 2.7.18 + MyBatis-Plus 3.5.3.1 + Spring Security(JWT) + MySQL 8 + Redis
- 前端：Vue 3 + Vite 5 + Pinia + Vue Router + ECharts 5
- 端口：后端 **8080**，前端 **5173**（前端开发服务器把 `/api` 代理到 8080）

> 代码在 `healthManager/` 子目录里，不是仓库根目录。下文路径均以仓库根为起点。

## 一、目录结构

```
healthManager/
├── backend/                 Spring Boot 服务端
│   ├── src/main/java/com/neusoft/healthmanager/
│   │   ├── controller/      接口层
│   │   ├── service/         业务层
│   │   ├── mapper/          数据访问层
│   │   ├── entity/          实体
│   │   ├── security/        JWT 过滤器等
│   │   └── lab/             实验：部门-员工 一对多关联查询
│   ├── src/main/resources/
│   │   ├── application.yml  端口、数据库、Redis、JWT 配置
│   │   └── mapper/          MyBatis XML（含 DeptMapper.xml）
│   ├── sql/dept_emp.sql     实验用 dept/emp 建表与数据
│   └── files/               报告 PDF 样例
├── frontend/                Vue 3 前端
├── output/codegen/          初始化 SQL 与代码生成脚本
│   ├── health_manager.sql   主库建表 + 演示数据
│   └── refresh_demo_data.sql 把演示数据整体平移到"今天"
├── deploy/nginx.conf.example 生产部署反代示例
├── tools/dev/redis-dev.py   没装 Redis 时的本地开发版
└── start-all.bat / start-backend.bat / start-frontend.bat / start-redis.bat
```

## 二、环境要求

| 依赖 | 版本 | 说明 |
|---|---|---|
| JDK | 8+，推荐 17 | 后端运行 |
| Maven | 3.6+ | 仓库自带 `output/codegen/tools/apache-maven-3.9.9` |
| Node.js | 18+ | 前端构建 |
| MySQL | 8.0 | 默认库名 `health_manager`，账号 `root/123456` |
| Redis | 5+ | **必需**（登录会话、打卡防重、缓存）；没装可用 `tools/dev/redis-dev.py` |

## 三、快速开始

### 1）初始化数据库（**不需要手动执行任何 SQL**）

**推荐：直接双击 `healthManager\start-all.bat`**

首次运行时脚本会自动完成：建库 → 建表 → 导入演示数据（日期平移到当天 + 补齐 90 天历史体征）→ 启动 Redis → 启动后端 → 启动前端。整个过程不需要输入任何东西。

> 前提：本机 MySQL 已启动，账号密码是 `root / 123456`（与你 `application.yml` 里的一致）；如果账号不同，改 `start-backend.bat` 里的两处 `-uroot -p123456` 即可。

**如果想手动执行**（等价于脚本里的动作）：

```bash
mysql -uroot -p123456 --default-character-set=utf8mb4 < healthManager/output/codegen/health_manager.sql

# 实验用的部门 / 员工表
mysql -uroot -p123456 --default-character-set=utf8mb4 health_manager < healthManager/backend/sql/dept_emp.sql
```

> 导入完成后，`sign_record` 每个体征有 90 天记录，「近 30 天 / 近 90 天」曲线直接可用。
>
> ⚠️ 该脚本会 `DROP TABLE` 后重建，**重复执行会重置演示数据**。首次初始化用它；日常只刷新日期请用下面的脚本。
>
> **每天演示前**再执行一次下面的脚本即可把日期平移到当天（会跳过已存在的记录，可重复执行）：
>
> ```bash
> mysql -uroot -p123456 --default-character-set=utf8mb4 health_manager < healthManager/output/codegen/refresh_demo_data.sql
> ```

数据库账号密码在 `healthManager/backend/src/main/resources/application.yml` 里，本机不同请自行修改。

### 2）启动 Redis

```bash
redis-server                      # 已安装真实 Redis
# 或（没装 Redis，需要 Python 3）
python healthManager/tools/dev/redis-dev.py
```

### 3）启动后端（必须 8080）

```bash
cd healthManager/backend
mvn -DskipTests package
java -jar target/health-manager-1.1.0.jar --server.port=8080
```

### 4）启动前端

```bash
cd healthManager/frontend
npm install
npm run dev        # http://localhost:5173
```

### 一键启动（Windows）

双击 `healthManager/start-all.bat`：自动检测 Redis（没有就用开发版）、检查 jar（缺了就构建）、启动后端与前端。

### IDEA 运行

1. **打开 `healthManager` 子目录**（不是仓库根），`.run` 里的运行配置依赖这个工程根；
2. 右上角选 **「后端 8080 (jar)」** → ▶；
3. 选 **「前端 5173 (npm)」** → ▶；
4. 浏览器打开 <http://localhost:5173>。

> 运行配置里有本机绝对路径（`ALTERNATIVE_JRE_PATH`、`node-interpreter`），换机器需要改成自己的 JDK / Node 路径，或直接用上面的命令行方式。

## 四、测试账号

| 手机号 | 密码 | 角色 |
|---|---|---|
| 13812341234 | 123456 | 普通用户（张三） |
| 13900000000 | 123456 | 管理员（李四） |

## 五、接口约定

- 统一响应体 `{ code, message, data }`；
- 业务错误同步 HTTP 状态码：400 参数错误、401 未登录、403 越权、404 不存在、500 服务异常、503 依赖不可用；
- 除 `/api/auth/**` 与 `/api/lab/**` 外，`/api/**` 均需 `Authorization: Bearer <token>`。

### 实验接口（部门-员工 一对多）

```
GET http://localhost:8080/api/lab/depts
```

返回所有部门，每个部门内嵌 `emps` 员工列表（LEFT JOIN + `<collection>` 映射，无所属部门的员工不出现）：

```json
{"code":200,"message":"success","data":[
  {"deptId":1,"deptName":"研发部","emps":[{"empId":1,"empName":"张三"},{"empId":2,"empName":"李四"}]},
  {"deptId":2,"deptName":"人事部","emps":[{"empId":3,"empName":"王五"}]},
  {"deptId":3,"deptName":"财务部","emps":[{"empId":4,"empName":"赵六"}]}
]}
```

相关代码：

| 文件 | 说明 |
|---|---|
| `backend/src/main/java/com/neusoft/healthmanager/lab/entity/Dept.java` | 部门实体，`List<Emp> emps` 用 `@TableField(exist=false)` 标注 |
| `.../lab/entity/Emp.java` | 员工实体 |
| `.../lab/mapper/DeptMapper.java` | `selectAllWithEmps()` |
| `backend/src/main/resources/mapper/DeptMapper.xml` | `<collection>` 一对多映射 + LEFT JOIN |
| `.../lab/service/DeptQueryService.java` | 查询服务 |
| `.../lab/controller/DeptQueryController.java` | `GET /api/lab/depts` |
| `backend/sql/dept_emp.sql` | 建表与样例数据 |

## 六、常见问题

| 现象 | 原因与处理 |
|---|---|
| 首页四项指标都是 `--` | 演示数据不是"今天"的，执行 `refresh_demo_data.sql` 后再刷新 |
| 登录返回 503「认证服务暂不可用」 | Redis 没启动，先起 Redis |
| 所有接口都没反应 | 后端端口不是 8080，或前端不是用 `npm run dev` 起的（`/api` 代理只在 dev 生效） |
| 图表空白 | 开发服务器依赖缓存异常，删掉 `frontend/node_modules/.vite` 后重启 `npm run dev` |
| IDEA 点 ▶ 报"工作目录不存在" | 打开的是仓库根目录而不是 `healthManager` 子目录 |

## 七、部署

`npm run build` 后把 `frontend/dist` 交给 Nginx，并参考 `healthManager/deploy/nginx.conf.example` 反代 `/api` 到 `127.0.0.1:8080`。
