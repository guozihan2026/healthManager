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
