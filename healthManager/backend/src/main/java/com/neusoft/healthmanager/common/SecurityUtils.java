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
