package com.neusoft.healthmanager.security;

import com.neusoft.healthmanager.common.RedisKeys;
import io.jsonwebtoken.Claims;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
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
@Slf4j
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
                if (isSessionAlive(userId, token)) {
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

    /**
     * Redis 只承担「吊销校验」：
     * - 命中且等于当前 token：有效；
     * - 命中其他值（登出写入 revoked、或其它设备登录）：失效；
     * - 无记录（Redis 被清空/从未写入）：降级为仅验签，避免整站 401；
     * - Redis 不可用：降级为仅验签并告警，避免每个请求都卡在连接超时。
     */
    private boolean isSessionAlive(Long userId, String token) {
        try {
            String redisToken = redisTemplate.opsForValue().get(String.format(RedisKeys.TOKEN, userId));
            return redisToken == null || token.equals(redisToken);
        } catch (Exception e) {
            log.warn("Redis 不可用，JWT 会话校验降级为仅验签：{}", e.getMessage());
            return true;
        }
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
