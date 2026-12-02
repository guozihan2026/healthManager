package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.common.RedisKeys;
import com.neusoft.healthmanager.dto.LoginRequest;
import com.neusoft.healthmanager.dto.RegisterRequest;
import com.neusoft.healthmanager.dto.SmsLoginRequest;
import com.neusoft.healthmanager.entity.SysUser;
import com.neusoft.healthmanager.mapper.SysUserMapper;
import com.neusoft.healthmanager.security.JwtTokenProvider;
import com.neusoft.healthmanager.service.AuthService;
import com.neusoft.healthmanager.vo.LoginVO;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.security.MessageDigest;
import java.time.Duration;
import java.util.Random;
import java.util.concurrent.TimeUnit;

@Slf4j
@Service
@RequiredArgsConstructor
public class AuthServiceImpl implements AuthService {

    private final SysUserMapper userMapper;
    private final StringRedisTemplate redisTemplate;
    private final JwtTokenProvider tokenProvider;
    private final PasswordEncoder passwordEncoder;

    @Override
    public LoginVO login(LoginRequest req) {
        // 登录失败锁定：5 次锁 10 分钟（Redis 不可用时降级为不做锁定，不阻塞登录）
        String failKey = String.format(RedisKeys.LOGIN_FAIL, req.getPhone());
        String fails = null;
        try {
            fails = redisTemplate.opsForValue().get(failKey);
        } catch (Exception e) {
            log.warn("Redis 不可用，跳过登录失败次数校验：{}", e.getMessage());
        }
        if (fails != null && Integer.parseInt(fails) >= 5) {
            throw new BusinessException("失败次数过多，账号已锁定，请 10 分钟后再试");
        }
        SysUser user = findByPhone(req.getPhone());
        // 不区分「账号不存在/密码错误」，防止账号枚举
        if (user == null || !checkAndUpgradePassword(user, req.getPassword())) {
            try {
                redisTemplate.opsForValue().increment(failKey);
                redisTemplate.expire(failKey, Duration.ofMinutes(10));
            } catch (Exception e) {
                log.warn("Redis 不可用，跳过失败次数写入：{}", e.getMessage());
            }
            throw new BusinessException(401, "手机号或密码错误");
        }
        if (user.getStatus() == null || user.getStatus() != 1) {
            throw new BusinessException("账号已被禁用，请联系管理员");
        }
        try {
            redisTemplate.delete(failKey);
        } catch (Exception e) {
            log.warn("Redis 不可用，跳过失败计数清理：{}", e.getMessage());
        }
        return issue(user);
    }

    @Override
    public LoginVO smsLogin(SmsLoginRequest req) {
        String codeKey = String.format(RedisKeys.SMS_CODE, req.getPhone());
        String cached;
        try {
            cached = redisTemplate.opsForValue().get(codeKey);
        } catch (Exception e) {
            log.error("读取短信验证码失败（Redis 不可用）", e);
            throw new BusinessException(503, "认证服务暂不可用，请稍后重试");
        }
        if (cached == null || !cached.equals(req.getCode())) {
            throw new BusinessException("验证码错误或已过期");
        }
        try {
            redisTemplate.delete(codeKey); // 一次性验证码
        } catch (Exception ignore) { }
        SysUser user = findByPhone(req.getPhone());
        if (user == null) {
            throw new BusinessException("账号不存在，请先注册");
        }
        if (user.getStatus() == null || user.getStatus() != 1) {
            throw new BusinessException("账号已被禁用，请联系管理员");
        }
        return issue(user);
    }

    @Override
    public String sendSmsCode(String phone) {
        String limitKey = String.format(RedisKeys.SMS_LIMIT, phone);
        Boolean ok;
        try {
            ok = redisTemplate.opsForValue().setIfAbsent(limitKey, "1", 60, TimeUnit.SECONDS);
        } catch (Exception e) {
            log.error("写入短信限流标记失败（Redis 不可用）", e);
            throw new BusinessException(503, "认证服务暂不可用，请稍后重试");
        }
        if (!Boolean.TRUE.equals(ok)) {
            throw new BusinessException("发送过于频繁，请 60 秒后再试");
        }
        String code = String.format("%06d", new Random().nextInt(1_000_000));
        redisTemplate.opsForValue().set(String.format(RedisKeys.SMS_CODE, phone), code, 5, TimeUnit.MINUTES);
        // 未接入真实短信通道：开发环境把验证码写日志并直接返回给前端展示
        log.info("短信验证码 phone={} code={}", phone, code);
        return code;
    }

    @Override
    public void register(RegisterRequest req) {
        if (findByPhone(req.getPhone()) != null) {
            throw new BusinessException("该手机号已注册");
        }
        SysUser user = new SysUser();
        user.setPhone(req.getPhone());
        user.setUsername(req.getPhone());
        user.setPassword(passwordEncoder.encode(req.getPassword()));
        user.setName(req.getName());
        user.setGender("男");
        user.setRole("普通用户");
        user.setStatus(1);
        userMapper.insert(user);
    }

    @Override
    public void logout(Long userId) {
        try {
            // 写入吊销标记而不是删除：删除会让「无记录」被当作未吊销
            redisTemplate.opsForValue().set(String.format(RedisKeys.TOKEN, userId), "revoked",
                    tokenProvider.getExpireMinutes(), TimeUnit.MINUTES);
        } catch (Exception e) {
            log.warn("Redis 不可用，登出未能写入吊销标记：{}", e.getMessage());
        }
    }

    // ---------- 内部方法 ----------

    private SysUser findByPhone(String phone) {
        return userMapper.selectOne(new LambdaQueryWrapper<SysUser>().eq(SysUser::getPhone, phone));
    }

    /** BCrypt 比对；存量 MD5 数据兼容比对并在登录成功后升级为 BCrypt */
    private boolean checkAndUpgradePassword(SysUser user, String raw) {
        String stored = user.getPassword();
        boolean ok;
        if (stored != null && stored.matches("^[a-fA-F0-9]{32}$")) {
            ok = stored.equalsIgnoreCase(md5(raw));
            if (ok) {
                SysUser upd = new SysUser();
                upd.setUserId(user.getUserId());
                upd.setPassword(passwordEncoder.encode(raw));
                userMapper.updateById(upd);
                log.info("用户 {} 密码已从 MD5 升级为 BCrypt", user.getUserId());
            }
        } else {
            ok = passwordEncoder.matches(raw, stored);
        }
        return ok;
    }

    /** 签发 JWT 并写入 Redis 会话（支持登出吊销） */
    private LoginVO issue(SysUser user) {
        String token = tokenProvider.createToken(user.getUserId(), user.getRole());
        try {
            redisTemplate.opsForValue().set(String.format(RedisKeys.TOKEN, user.getUserId()), token,
                    tokenProvider.getExpireMinutes(), TimeUnit.MINUTES);
        } catch (Exception e) {
            log.error("登录会话写入 Redis 失败", e);
            throw new BusinessException(503, "认证服务暂不可用，请稍后重试");
        }
        LoginVO vo = new LoginVO();
        vo.setToken(token);
        vo.setUserId(user.getUserId());
        vo.setName(user.getName());
        vo.setRole(user.getRole());
        return vo;
    }

    private String md5(String input) {
        try {
            MessageDigest md = MessageDigest.getInstance("MD5");
            byte[] bytes = md.digest(input.getBytes("UTF-8"));
            StringBuilder sb = new StringBuilder();
            for (byte b : bytes) {
                sb.append(String.format("%02x", b));
            }
            return sb.toString();
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }
}
