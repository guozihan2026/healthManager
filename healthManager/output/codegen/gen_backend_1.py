# -*- coding: utf-8 -*-
"""生成后端工程：实体、Mapper、公共层、配置、安全组件"""
import os

ROOT = r"D:\healthManager\backend\src\main\java\com\neusoft\healthmanager"
RES = r"D:\healthManager\backend\src\main\resources"

def w(path, content):
    p = os.path.join(ROOT, path) if not path.startswith("res:") else os.path.join(RES, path[4:])
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.strip() + "\n")
    print("W", path)

HDR = """package com.neusoft.healthmanager.%s;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
"""

ENT_TMPL = """package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

%IMPORTS%
@Data
@TableName("%TABLE%")
public class %CLASS% {
%FIELDS%
}
"""

TABLES = [
    ("sys_user", "SysUser", [
        ("Long userId", "userId"), ("String username", "username"), ("String password", "password"),
        ("String name", "name"), ("String phone", "phone"), ("String email", "email"),
        ("String gender", "gender"), ("LocalDate birthDate", "birthDate"), ("String address", "address"),
        ("String role", "role"), ("String avatar", "avatar"), ("Integer status", "status"),
        ("LocalDateTime createTime", "createTime"), ("LocalDateTime updateTime", "updateTime")]),
    ("device", "Device", [
        ("Long deviceId", "deviceId"), ("Long userId", "userId"), ("String deviceName", "deviceName"),
        ("String deviceType", "deviceType"), ("String status", "status"), ("Integer battery", "battery"),
        ("LocalDateTime bindTime", "bindTime")]),
    ("sign_record", "SignRecord", [
        ("Long recordId", "recordId"), ("Long userId", "userId"), ("String signType", "signType"),
        ("BigDecimal value", "value"), ("BigDecimal value2", "value2"), ("String unit", "unit"),
        ("LocalDateTime measureTime", "measureTime"), ("String source", "source"),
        ("Long deviceId", "deviceId"), ("LocalDateTime createTime", "createTime")]),
    ("health_report", "HealthReport", [
        ("Long reportId", "reportId"), ("Long userId", "userId"), ("String reportType", "reportType"),
        ("String title", "title"), ("LocalDate reportDate", "reportDate"), ("String status", "status"),
        ("Integer score", "score"), ("String fileUrl", "fileUrl"), ("Integer isArchived", "isArchived"),
        ("LocalDateTime createTime", "createTime")]),
    ("health_analysis", "HealthAnalysis", [
        ("Long analysisId", "analysisId"), ("Long userId", "userId"), ("String analysisType", "analysisType"),
        ("LocalDate analysisDate", "analysisDate"), ("String content", "content"),
        ("String conclusion", "conclusion"), ("LocalDateTime createTime", "createTime")]),
    ("risk_assessment", "RiskAssessment", [
        ("Long riskId", "riskId"), ("Long userId", "userId"), ("String disease", "disease"),
        ("String riskLevel", "riskLevel"), ("Integer score", "score"), ("String advice", "advice"),
        ("LocalDate assessDate", "assessDate"), ("LocalDateTime createTime", "createTime")]),
    ("plan_library", "PlanLibrary", [
        ("Long libId", "libId"), ("String planName", "planName"), ("String description", "description"),
        ("String tags", "tags"), ("LocalDateTime createTime", "createTime")]),
    ("intervention_plan", "InterventionPlan", [
        ("Long planId", "planId"), ("Long userId", "userId"), ("Long sourceLibId", "sourceLibId"),
        ("String planName", "planName"), ("String tag", "tag"), ("String description", "description"),
        ("LocalDate startDate", "startDate"), ("LocalDate endDate", "endDate"),
        ("Integer progress", "progress"), ("String status", "status"), ("LocalDateTime createTime", "createTime")]),
    ("plan_task", "PlanTask", [
        ("Long taskId", "taskId"), ("Long planId", "planId"), ("String taskText", "taskText"),
        ("String frequency", "frequency"), ("Integer isDone", "isDone"), ("Integer sort", "sort"),
        ("LocalDateTime createTime", "createTime")]),
    ("message", "Message", [
        ("Long msgId", "msgId"), ("Long userId", "userId"), ("String title", "title"),
        ("String content", "content"), ("String msgType", "msgType"), ("String icon", "icon"),
        ("String color", "color"), ("String bg", "bg"), ("Integer isRead", "isRead"),
        ("LocalDateTime createTime", "createTime")]),
    ("achievement", "Achievement", [
        ("Long achievementId", "achievementId"), ("Long userId", "userId"), ("String title", "title"),
        ("String description", "description"), ("String icon", "icon"), ("LocalDateTime unlockTime", "unlockTime")]),
    ("punch_record", "PunchRecord", [
        ("Long punchId", "punchId"), ("Long userId", "userId"), ("LocalDate punchDate", "punchDate"),
        ("LocalDateTime createTime", "createTime")]),
]

for table, cls, fields in TABLES:
    needs_bd = any("BigDecimal" in f[0] for f in fields)
    needs_ld = any("LocalDate " in f[0] and "LocalDateTime" not in f[0] for f in fields)
    needs_ldt = any("LocalDateTime" in f[0] for f in fields)
    imports = []
    if needs_bd: imports.append("import java.math.BigDecimal;")
    if needs_ld: imports.append("import java.time.LocalDate;")
    if needs_ldt: imports.append("import java.time.LocalDateTime;")
    body = "\n".join(
        "    @TableId(type = IdType.AUTO)\n    private %s;" % f[0] if i == 0
        else "    private %s;" % f[0]
        for i, f in enumerate(fields))
    w("entity/%s.java" % cls,
      ENT_TMPL.replace("%IMPORTS%", "\n".join(imports)).replace("%TABLE%", table).replace("%CLASS%", cls).replace("%FIELDS%", body))

# ---------- Mapper ----------
for table, cls, _ in TABLES:
    w("mapper/%sMapper.java" % cls, """
package com.neusoft.healthmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.entity.%s;
import org.apache.ibatis.annotations.Mapper;

/** %s 表 Mapper，通用 CRUD 由 BaseMapper 提供 */
@Mapper
public interface %sMapper extends BaseMapper<%s> {
}
""" % (cls, table, cls, cls))

# ---------- common ----------
w("common/Result.java", """
package com.neusoft.healthmanager.common;

import lombok.Data;

/** 统一响应体：{ code, message, data } */
@Data
public class Result<T> {
    private int code;
    private String message;
    private T data;

    public static <T> Result<T> ok(T data) {
        Result<T> r = new Result<>();
        r.code = 200;
        r.message = "success";
        r.data = data;
        return r;
    }

    public static <T> Result<T> ok() { return ok(null); }

    public static <T> Result<T> error(int code, String message) {
        Result<T> r = new Result<>();
        r.code = code;
        r.message = message;
        return r;
    }
}
""")

w("common/BusinessException.java", """
package com.neusoft.healthmanager.common;

import lombok.Getter;

/** 业务异常：携带 HTTP 语义 code 与中文提示 */
@Getter
public class BusinessException extends RuntimeException {
    private final int code;

    public BusinessException(String message) { this(400, message); }

    public BusinessException(int code, String message) {
        super(message);
        this.code = code;
    }
}
""")

w("common/GlobalExceptionHandler.java", """
package com.neusoft.healthmanager.common;

import lombok.extern.slf4j.Slf4j;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/** 全局异常兜底：业务异常原样返回；未知异常返回 500「系统繁忙」，细节写日志 */
@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(BusinessException.class)
    public Result<Void> handleBusiness(BusinessException e) {
        return Result.error(e.getCode(), e.getMessage());
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public Result<Void> handleValid(MethodArgumentNotValidException e) {
        FieldError fe = e.getBindingResult().getFieldError();
        String msg = fe == null ? "参数校验失败" : fe.getDefaultMessage();
        return Result.error(400, msg);
    }

    @ExceptionHandler(Exception.class)
    public Result<Void> handleOther(Exception e) {
        log.error("系统异常", e);
        return Result.error(500, "系统繁忙，请稍后重试");
    }
}
""")

w("common/RedisKeys.java", """
package com.neusoft.healthmanager.common;

/** Redis Key 设计总表（见详细设计 6.2.6） */
public final class RedisKeys {
    private RedisKeys() {}

    public static final String SMS_CODE = "sms:%s";            // 验证码，TTL 5min，一次性
    public static final String SMS_LIMIT = "sms:limit:%s";     // 发送频控 60s
    public static final String TOKEN = "token:%d";             // 登录会话，TTL 与 JWT 一致
    public static final String LOGIN_FAIL = "login:fail:%s";   // 登录失败计数，5 次锁 10min
    public static final String SIGN_TREND = "sign:trend:%d:%s:%s"; // 体征趋势缓存 TTL 10min
    public static final String PUNCH = "punch:%d:%s";          // 打卡防重 SETNX
    public static final String PUNCH_STREAK = "punch:streak:%d"; // 连续打卡天数 TTL 1h
    public static final String UNREAD = "unread:%d";           // 未读角标 TTL 60s
    public static final String PREF = "pref:%d";               // 通知偏好/主题（JSON，无 TTL）
}
""")

w("common/SecurityUtils.java", """
package com.neusoft.healthmanager.common;

import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;

/** 从 SecurityContext 取当前登录用户（user_id 由 JWT 解析而来，接口层不可传） */
public final class SecurityUtils {
    private SecurityUtils() {}

    public static Long getCurrentUserId() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth == null || auth.getPrincipal() == null) {
            throw new BusinessException(401, "未登录或登录已过期");
        }
        return (Long) auth.getPrincipal();
    }
}
""")

# ---------- config ----------
w("config/MybatisPlusConfig.java", """
package com.neusoft.healthmanager.config;

import com.baomidou.mybatisplus.annotation.DbType;
import com.baomidou.mybatisplus.core.handlers.MetaObjectHandler;
import com.baomidou.mybatisplus.extension.plugins.MybatisPlusInterceptor;
import com.baomidou.mybatisplus.extension.plugins.inner.PaginationInnerInterceptor;
import org.apache.ibatis.reflection.MetaObject;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;

@Configuration
public class MybatisPlusConfig {

    /** 分页插件 */
    @Bean
    public MybatisPlusInterceptor mybatisPlusInterceptor() {
        MybatisPlusInterceptor interceptor = new MybatisPlusInterceptor();
        interceptor.addInnerInterceptor(new PaginationInnerInterceptor(DbType.MYSQL));
        return interceptor;
    }

    /** createTime / updateTime 自动填充 */
    @Component
    public static class FillHandler implements MetaObjectHandler {
        @Override
        public void insertFill(MetaObject metaObject) {
            this.strictInsertFill(metaObject, "createTime", LocalDateTime.class, LocalDateTime.now());
            this.strictInsertFill(metaObject, "updateTime", LocalDateTime.class, LocalDateTime.now());
        }

        @Override
        public void updateFill(MetaObject metaObject) {
            this.strictUpdateFill(metaObject, "updateTime", LocalDateTime.class, LocalDateTime.now());
        }
    }
}
""")

w("config/RedisConfig.java", """
package com.neusoft.healthmanager.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.data.redis.serializer.GenericJackson2JsonRedisSerializer;
import org.springframework.data.redis.serializer.StringRedisSerializer;

@Configuration
public class RedisConfig {

    /** key 用 String 序列化，value 用 JSON 序列化（见详细设计 6.2.6） */
    @Bean
    public RedisTemplate<String, Object> redisTemplate(RedisConnectionFactory factory) {
        RedisTemplate<String, Object> template = new RedisTemplate<>();
        template.setConnectionFactory(factory);
        StringRedisSerializer keySer = new StringRedisSerializer();
        GenericJackson2JsonRedisSerializer valSer = new GenericJackson2JsonRedisSerializer();
        template.setKeySerializer(keySer);
        template.setHashKeySerializer(keySer);
        template.setValueSerializer(valSer);
        template.setHashValueSerializer(valSer);
        template.afterPropertiesSet();
        return template;
    }
}
""")

w("config/SecurityConfig.java", """
package com.neusoft.healthmanager.config;

import com.neusoft.healthmanager.security.JwtAuthenticationFilter;
import com.neusoft.healthmanager.security.RestAccessDeniedHandler;
import com.neusoft.healthmanager.security.RestAuthenticationEntryPoint;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.method.configuration.EnableGlobalMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;

import java.util.Arrays;
import java.util.Collections;

/**
 * Spring Security 配置：无状态 JWT 方案（见详细设计 6.3）
 * 放行 /api/auth/**，其余 /api/** 需认证；CSRF 关闭；CORS 放开本地开发端口。
 */
@Configuration
@EnableWebSecurity
@EnableGlobalMethodSecurity(prePostEnabled = true)
@RequiredArgsConstructor
public class SecurityConfig {

    private final JwtAuthenticationFilter jwtAuthenticationFilter;
    private final RestAuthenticationEntryPoint entryPoint;
    private final RestAccessDeniedHandler accessDeniedHandler;

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        http.csrf().disable()
            .cors().configurationSource(corsSource()).and()
            .sessionManagement().sessionCreationPolicy(SessionCreationPolicy.STATELESS).and()
            .exceptionHandling()
                .authenticationEntryPoint(entryPoint)
                .accessDeniedHandler(accessDeniedHandler).and()
            .authorizeRequests()
                .antMatchers("/api/auth/**", "/error").permitAll()
                .antMatchers("/api/**").authenticated()
                .anyRequest().permitAll()
            .and()
            .addFilterBefore(jwtAuthenticationFilter, UsernamePasswordAuthenticationFilter.class);
        return http.build();
    }

    @Bean
    public CorsConfigurationSource corsSource() {
        CorsConfiguration config = new CorsConfiguration();
        config.setAllowedOrigins(Arrays.asList("http://localhost:5173", "http://127.0.0.1:5173"));
        config.setAllowedMethods(Collections.singletonList("*"));
        config.setAllowedHeaders(Collections.singletonList("*"));
        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/**", config);
        return source;
    }
}
""")

# ---------- security ----------
w("security/JwtTokenProvider.java", """
package com.neusoft.healthmanager.security;

import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;
import java.security.Key;
import java.util.Date;

/** JWT 签发与解析（JJWT 0.11，HS256），role 写入 claims 供过滤器装载权限 */
@Component
public class JwtTokenProvider {

    @Value("${hm.jwt.secret}")
    private String secret;

    @Value("${hm.jwt.expire-minutes:120}")
    private long expireMinutes;

    private Key key() {
        return Keys.hmacShaKeyFor(secret.getBytes(StandardCharsets.UTF_8));
    }

    public String createToken(Long userId, String role) {
        Date now = new Date();
        Date exp = new Date(now.getTime() + expireMinutes * 60_000);
        return Jwts.builder()
                .setSubject(String.valueOf(userId))
                .claim("role", role)
                .setIssuedAt(now)
                .setExpiration(exp)
                .signWith(key(), SignatureAlgorithm.HS256)
                .compact();
    }

    /** 解析失败抛 JwtException/IllegalArgumentException，由过滤器捕获后直接放行（匿名） */
    public Claims parse(String token) {
        return Jwts.parserBuilder().setSigningKey(key()).build()
                .parseClaimsJws(token).getBody();
    }

    public long getExpireMinutes() { return expireMinutes; }
}
""")

w("security/JwtAuthenticationFilter.java", """
package com.neusoft.healthmanager.security;

import com.neusoft.healthmanager.common.RedisKeys;
import io.jsonwebtoken.Claims;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import javax.servlet.FilterChain;
import javax.servlet.ServletException;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/**
 * JWT 认证过滤器：签名校验 + Redis 会话校验双因子（token:{userId} 必须等于请求头中的 token，
 * 支持登出吊销）。认证通过后 user_id 作为 principal 写入 SecurityContext。
 */
@Component
@RequiredArgsConstructor
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    private final JwtTokenProvider tokenProvider;
    private final StringRedisTemplate redisTemplate;

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String header = request.getHeader("Authorization");
        if (StringUtils.hasText(header) && header.startsWith("Bearer ")) {
            String token = header.substring(7);
            try {
                Claims claims = tokenProvider.parse(token);
                Long userId = Long.valueOf(claims.getSubject());
                String redisToken = redisTemplate.opsForValue().get(String.format(RedisKeys.TOKEN, userId));
                if (token.equals(redisToken)) {
                    List<SimpleGrantedAuthority> authorities =
                            Collections.singletonList(new SimpleGrantedAuthority(toRole(claims.get("role", String.class))));
                    UsernamePasswordAuthenticationToken auth =
                            new UsernamePasswordAuthenticationToken(userId, null, authorities);
                    SecurityContextHolder.getContext().setAuthentication(auth);
                }
            } catch (Exception ignore) {
                // token 无效/过期：保持匿名，由后续授权环节返回 401
            }
        }
        chain.doFilter(request, response);
    }

    private String toRole(String role) {
        if (role == null) return "ROLE_USER";
        switch (role) {
            case "医生": return "ROLE_DOCTOR";
            case "管理员": return "ROLE_ADMIN";
            default: return "ROLE_USER";
        }
    }
}
""")

w("security/RestAuthenticationEntryPoint.java", """
package com.neusoft.healthmanager.security;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.neusoft.healthmanager.common.Result;
import org.springframework.http.MediaType;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.stereotype.Component;

import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import java.io.IOException;

/** 未认证时输出统一 JSON 401 */
@Component
public class RestAuthenticationEntryPoint implements AuthenticationEntryPoint {
    private final ObjectMapper mapper = new ObjectMapper();

    @Override
    public void commence(HttpServletRequest request, HttpServletResponse response,
                         AuthenticationException e) throws IOException {
        response.setStatus(401);
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);
        response.setCharacterEncoding("UTF-8");
        response.getWriter().write(mapper.writeValueAsString(Result.error(401, "未登录或登录已过期")));
    }
}
""")

w("security/RestAccessDeniedHandler.java", """
package com.neusoft.healthmanager.security;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.neusoft.healthmanager.common.Result;
import org.springframework.http.MediaType;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.web.access.AccessDeniedHandler;
import org.springframework.stereotype.Component;

import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import java.io.IOException;

/** 权限不足时输出统一 JSON 403 */
@Component
public class RestAccessDeniedHandler implements AccessDeniedHandler {
    private final ObjectMapper mapper = new ObjectMapper();

    @Override
    public void handle(HttpServletRequest request, HttpServletResponse response,
                       AccessDeniedException e) throws IOException {
        response.setStatus(403);
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);
        response.setCharacterEncoding("UTF-8");
        response.getWriter().write(mapper.writeValueAsString(Result.error(403, "无权限访问")));
    }
}
""")

# ---------- resources ----------
w("res:application.yml", """
server:
  port: 8080

spring:
  datasource:
    url: jdbc:mysql://localhost:3306/health_manager?useUnicode=true&characterEncoding=UTF-8&serverTimezone=Asia/Shanghai&useSSL=false&allowPublicKeyRetrieval=true
    username: root
    password: root
    driver-class-name: com.mysql.cj.jdbc.Driver
  redis:
    host: localhost
    port: 6379
    database: 0
  servlet:
    multipart:
      max-file-size: 10MB

mybatis-plus:
  configuration:
    map-underscore-to-camel-case: true
    log-impl: org.apache.ibatis.logging.stdout.StdOutImpl
  global-config:
    banner: false

hm:
  jwt:
    secret: health-manager-jwt-secret-2026-please-change-to-a-long-random-string
    expire-minutes: 120
  upload-dir: ./files
""")

w("res:HealthManagerApplication.java".replace("res:", "") if False else "ApplicationPlaceholder.java", "")
os.remove(os.path.join(ROOT, "ApplicationPlaceholder.java"))

print("DONE part1")
