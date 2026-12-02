# 东软居民健康管理慢病干预平台（healthManager）

前端 Vue3 + Vite，后端 Spring Boot 2.7 + MyBatis-Plus + Spring Security(JWT) + MySQL + Redis。

## 一、环境要求（缺一不可）

| 依赖 | 版本 | 说明 |
|---|---|---|
| JDK | 8+（推荐 17/21） | 后端运行 |
| Maven | 3.6+ | 构建后端；仓库内已带 `output/codegen/tools/apache-maven-3.9.9` |
| MySQL | 8.0 | 库名 `health_manager`，默认账号 root/123456（见 `backend/src/main/resources/application.yml`） |
| Redis | 5+ | **必需**：登录会话、打卡防重、缓存都依赖它 |
| Node.js | 18+ | 前端构建 |

> 没有启动 Redis 时：登录会返回 503「认证服务暂不可用」，其余已登录接口会退化为仅校验 JWT（不再挂起），
> 但打卡防重、消息角标缓存等能力会失效。**联调/验收前请先启动 Redis。**

## 二、启动步骤

```bash
# 1) 初始化数据库（仅首次）
mysql -uroot -p123456 -e "CREATE DATABASE IF NOT EXISTS health_manager DEFAULT CHARSET utf8mb4;"
mysql -uroot -p123456 health_manager --default-character-set=utf8mb4 -e "source output/codegen/health_manager.sql"

# 2) 启动 Redis（默认 127.0.0.1:6379）
redis-server

# 3) 后端：必须显式指定 8080
cd backend
mvn -DskipTests package
java -jar target/health-manager-1.1.0.jar --server.port=8080

# 4) 前端（开发模式，/api 由 vite 代理到 8080）
cd frontend
npm install
npm run dev      # http://localhost:5173
```

测试账号：

| 账号 | 密码 | 角色 |
|---|---|---|
| 13812341234 | 123456 | 普通用户（张三） |
| 13900000000 | 123456 | 管理员（李四） |

## 三、端口与部署注意事项

- 后端**不要用随机端口启动**（IDE 里出现过 `Tomcat started on port(s): 3069`），
  前端代理固定指向 `8080`，端口不一致会表现为「所有接口没反应」。
- `vite.config.js` 的 `/api` 代理只在 `npm run dev` 生效。
  生产部署 `dist` 时必须由 Nginx 反代，参考 [deploy/nginx.conf.example](deploy/nginx.conf.example)。
- 报告 PDF 放在 `backend/files/`（仓库内已带样例文件），`hm.upload-dir` 默认 `./files`。

## 四、接口约定

- 统一响应体 `{ code, message, data }`。
- **业务错误同步 HTTP 状态码**：400 参数错误、401 未登录/登录失败、403 越权、404 不存在、500 服务异常、503 依赖不可用。
- 前端 `api/request.js` 只在非 `/auth/**` 的 401 上做登出跳转，避免「密码输错」被误判成「登录已过期」。

## 五、常见「接口没反应」排查顺序

1. Redis 是否启动（`redis-cli ping` 应返回 PONG）；
2. 后端是否以 **8080** 端口启动（`curl http://127.0.0.1:8080/api/auth/login`）；
3. 生产环境是否配置了 `/api` 反向代理。

## 六、目录结构

```
backend/    Spring Boot 服务端（controller/service/mapper/entity/dto/security）
frontend/   Vue3 前端（views/components/stores/api/utils）
backend/files/  报告 PDF 样例
deploy/     部署配置样例
output/     代码生成脚本与初始化 SQL（不含运行依赖）
```
