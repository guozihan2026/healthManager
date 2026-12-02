# -*- coding: utf-8 -*-
"""生成业务 Service（接口+实现）"""
import os

ROOT = r"D:\healthManager\backend\src\main\java\com\neusoft\healthmanager"

def w(path, content):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.strip() + "\n")
    print("W", path)

# ================= AuthService =================
w("service/AuthService.java", """
package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.dto.LoginRequest;
import com.neusoft.healthmanager.dto.RegisterRequest;
import com.neusoft.healthmanager.dto.SmsLoginRequest;
import com.neusoft.healthmanager.vo.LoginVO;

public interface AuthService {
    LoginVO login(LoginRequest req);
    LoginVO smsLogin(SmsLoginRequest req);
    String sendSmsCode(String phone);
    void register(RegisterRequest req);
    void logout(Long userId);
}
""")

w("service/impl/AuthServiceImpl.java", """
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
        // 登录失败锁定：5 次锁 10 分钟
        String failKey = String.format(RedisKeys.LOGIN_FAIL, req.getPhone());
        String fails = redisTemplate.opsForValue().get(failKey);
        if (fails != null && Integer.parseInt(fails) >= 5) {
            throw new BusinessException("失败次数过多，账号已锁定，请 10 分钟后再试");
        }
        SysUser user = findByPhone(req.getPhone());
        // 不区分「账号不存在/密码错误」，防止账号枚举
        if (user == null || !checkAndUpgradePassword(user, req.getPassword())) {
            redisTemplate.opsForValue().increment(failKey);
            redisTemplate.expire(failKey, Duration.ofMinutes(10));
            throw new BusinessException(401, "手机号或密码错误");
        }
        if (user.getStatus() == null || user.getStatus() != 1) {
            throw new BusinessException("账号已被禁用，请联系管理员");
        }
        redisTemplate.delete(failKey);
        return issue(user);
    }

    @Override
    public LoginVO smsLogin(SmsLoginRequest req) {
        String codeKey = String.format(RedisKeys.SMS_CODE, req.getPhone());
        String cached = redisTemplate.opsForValue().get(codeKey);
        if (cached == null || !cached.equals(req.getCode())) {
            throw new BusinessException("验证码错误或已过期");
        }
        redisTemplate.delete(codeKey); // 一次性验证码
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
        Boolean ok = redisTemplate.opsForValue().setIfAbsent(limitKey, "1", 60, TimeUnit.SECONDS);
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
        redisTemplate.delete(String.format(RedisKeys.TOKEN, userId));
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
        redisTemplate.opsForValue().set(String.format(RedisKeys.TOKEN, user.getUserId()), token,
                tokenProvider.getExpireMinutes(), TimeUnit.MINUTES);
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
""")

# ================= HomeService =================
w("service/HomeService.java", """
package com.neusoft.healthmanager.service;

import java.util.List;
import java.util.Map;

public interface HomeService {
    List<Map<String, Object>> summary(Long userId);
    Map<String, Object> punch(Long userId);
    boolean punchStatus(Long userId);
}
""")

w("service/impl/HomeServiceImpl.java", """
package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.neusoft.healthmanager.common.RedisKeys;
import com.neusoft.healthmanager.entity.Achievement;
import com.neusoft.healthmanager.entity.PunchRecord;
import com.neusoft.healthmanager.entity.SignRecord;
import com.neusoft.healthmanager.mapper.AchievementMapper;
import com.neusoft.healthmanager.mapper.PunchRecordMapper;
import com.neusoft.healthmanager.mapper.SignRecordMapper;
import com.neusoft.healthmanager.service.HomeService;
import com.neusoft.healthmanager.service.MessageService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.TimeUnit;

@Service
@RequiredArgsConstructor
public class HomeServiceImpl implements HomeService {

    private final SignRecordMapper signRecordMapper;
    private final PunchRecordMapper punchRecordMapper;
    private final AchievementMapper achievementMapper;
    private final MessageService messageService;
    private final StringRedisTemplate redisTemplate;

    private static final DateTimeFormatter DAY = DateTimeFormatter.ofPattern("yyyyMMdd");

    @Override
    public List<Map<String, Object>> summary(Long userId) {
        LocalDateTime begin = LocalDate.now().atStartOfDay();
        LocalDateTime end = begin.plusDays(1);
        List<Map<String, Object>> result = new ArrayList<>();
        result.add(card(userId, "heart", "心率", "次/分", "正常 60-100", begin, end, false));
        result.add(card(userId, "bp", "血压", "mmHg", "正常 <120/80", begin, end, true));
        result.add(card(userId, "glucose", "血糖", "mmol/L", "正常 3.9-6.1", begin, end, false));
        result.add(card(userId, "steps", "今日步数", "步", "目标 6000", begin, end, false));
        return result;
    }

    private Map<String, Object> card(Long userId, String type, String name, String unit,
                                     String rangeText, LocalDateTime begin, LocalDateTime end, boolean bp) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("type", type);
        m.put("name", name);
        m.put("unit", unit);
        m.put("range", rangeText);
        SignRecord r = latest(userId, type, begin, end);
        if (r == null) {
            m.put("value", null);
            m.put("value2", null);
        } else {
            m.put("value", r.getValue());
            m.put("value2", bp ? r.getValue2() : null);
        }
        return m;
    }

    private SignRecord latest(Long userId, String type, LocalDateTime begin, LocalDateTime end) {
        return signRecordMapper.selectOne(new LambdaQueryWrapper<SignRecord>()
                .eq(SignRecord::getUserId, userId)
                .eq(SignRecord::getSignType, type)
                .ge(SignRecord::getMeasureTime, begin)
                .lt(SignRecord::getMeasureTime, end)
                .orderByDesc(SignRecord::getMeasureTime)
                .last("LIMIT 1"));
    }

    @Override
    public Map<String, Object> punch(Long userId) {
        String today = LocalDate.now().format(DAY);
        String key = String.format(RedisKeys.PUNCH, userId, today);
        LocalDateTime midnight = LocalDate.now().plusDays(1).atTime(LocalTime.MIDNIGHT);
        long ttlSeconds = Duration.between(LocalDateTime.now(), midnight).getSeconds();
        Boolean first = redisTemplate.opsForValue().setIfAbsent(key, "1", ttlSeconds, TimeUnit.SECONDS);
        boolean already = !Boolean.TRUE.equals(first);

        int streak = getStreak(userId);
        if (!already) {
            PunchRecord record = new PunchRecord();
            record.setUserId(userId);
            record.setPunchDate(LocalDate.now());
            punchRecordMapper.insert(record);
            redisTemplate.delete(String.format(RedisKeys.PUNCH_STREAK, userId));
            streak = getStreak(userId);
            unlockPersistAchievement(userId, streak);
        }
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("punched", already);
        result.put("streak", streak);
        return result;
    }

    @Override
    public boolean punchStatus(Long userId) {
        Long count = punchRecordMapper.selectCount(new LambdaQueryWrapper<PunchRecord>()
                .eq(PunchRecord::getUserId, userId)
                .eq(PunchRecord::getPunchDate, LocalDate.now()));
        return count != null && count > 0;
    }

    /** 连续打卡天数：按 punch_date 倒序遍历，中断即止；结果缓存 1 小时 */
    public int getStreak(Long userId) {
        String cacheKey = String.format(RedisKeys.PUNCH_STREAK, userId);
        String cached = redisTemplate.opsForValue().get(cacheKey);
        if (cached != null) {
            return Integer.parseInt(cached);
        }
        List<PunchRecord> records = punchRecordMapper.selectList(new LambdaQueryWrapper<PunchRecord>()
                .eq(PunchRecord::getUserId, userId)
                .le(PunchRecord::getPunchDate, LocalDate.now())
                .orderByDesc(PunchRecord::getPunchDate));
        int streak = 0;
        LocalDate expect = LocalDate.now();
        for (PunchRecord r : records) {
            if (r.getPunchDate().equals(expect)) {
                streak++;
                expect = expect.minusDays(1);
            } else if (r.getPunchDate().isBefore(expect)) {
                break;
            }
        }
        redisTemplate.opsForValue().set(cacheKey, String.valueOf(streak), 1, TimeUnit.HOURS);
        return streak;
    }

    /** streak 达到 30 天解锁「坚持之星」并发成就消息 */
    private void unlockPersistAchievement(Long userId, int streak) {
        if (streak < 30) {
            return;
        }
        Long exists = achievementMapper.selectCount(new LambdaQueryWrapper<Achievement>()
                .eq(Achievement::getUserId, userId)
                .eq(Achievement::getTitle, "坚持之星"));
        if (exists != null && exists > 0) {
            return;
        }
        Achievement a = new Achievement();
        a.setUserId(userId);
        a.setTitle("坚持之星");
        a.setDescription("连续健康打卡 30 天，为你的坚持点赞！");
        a.setIcon("trophy");
        achievementMapper.insert(a);
        messageService.push(userId, "成就解锁", "恭喜您连续健康打卡 30 天，获得「坚持之星」成就徽章！",
                "成就", "trophy", "#722ed1", "#f6effb");
    }
}
""")

# ================= SignService =================
w("service/SignService.java", """
package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.dto.DeviceUpdateRequest;
import com.neusoft.healthmanager.dto.SignAddRequest;
import com.neusoft.healthmanager.entity.Device;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

public interface SignService {
    Map<String, Object> trend(Long userId, String signType, String range, LocalDate begin, LocalDate end);
    Map<String, Object> stats(Long userId, String signType, String range, LocalDate begin, LocalDate end);
    Map<String, Object> compare(Long userId);
    void addSign(Long userId, SignAddRequest req);
    List<Device> devices(Long userId);
    void updateDevice(Long userId, Long deviceId, DeviceUpdateRequest req);
}
""")

w("service/impl/SignServiceImpl.java", """
package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.common.RedisKeys;
import com.neusoft.healthmanager.dto.DeviceUpdateRequest;
import com.neusoft.healthmanager.dto.SignAddRequest;
import com.neusoft.healthmanager.entity.Device;
import com.neusoft.healthmanager.entity.SignRecord;
import com.neusoft.healthmanager.mapper.DeviceMapper;
import com.neusoft.healthmanager.mapper.SignRecordMapper;
import com.neusoft.healthmanager.service.MessageService;
import com.neusoft.healthmanager.service.SignService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class SignServiceImpl implements SignService {

    private final SignRecordMapper signRecordMapper;
    private final DeviceMapper deviceMapper;
    private final MessageService messageService;
    private final StringRedisTemplate redisTemplate;
    private final ObjectMapper objectMapper;

    /** 体征值域白名单（见详细设计 7.1） */
    private static final Map<String, BigDecimal[]> RANGE = new HashMap<>();
    private static final Map<String, String> UNIT = new HashMap<>();
    private static final Map<String, String> NAME = new HashMap<>();

    static {
        RANGE.put("heart", new BigDecimal[]{new BigDecimal("30"), new BigDecimal("220")});
        RANGE.put("bp", new BigDecimal[]{new BigDecimal("60"), new BigDecimal("260")});
        RANGE.put("glucose", new BigDecimal[]{new BigDecimal("1.0"), new BigDecimal("33.3")});
        RANGE.put("weight", new BigDecimal[]{new BigDecimal("20"), new BigDecimal("300")});
        RANGE.put("spo2", new BigDecimal[]{new BigDecimal("50"), new BigDecimal("100")});
        RANGE.put("sleep", new BigDecimal[]{new BigDecimal("0"), new BigDecimal("24")});
        RANGE.put("steps", new BigDecimal[]{new BigDecimal("0"), new BigDecimal("100000")});
        UNIT.put("heart", "次/分"); UNIT.put("bp", "mmHg"); UNIT.put("glucose", "mmol/L");
        UNIT.put("weight", "kg"); UNIT.put("spo2", "%"); UNIT.put("sleep", "小时"); UNIT.put("steps", "步");
        NAME.put("heart", "心率"); NAME.put("bp", "血压"); NAME.put("glucose", "血糖");
        NAME.put("weight", "体重"); NAME.put("spo2", "血氧"); NAME.put("sleep", "睡眠"); NAME.put("steps", "步数");
    }

    private static final DateTimeFormatter MD = DateTimeFormatter.ofPattern("MM/dd");

    private LocalDate[] resolveRange(String range, LocalDate begin, LocalDate end) {
        LocalDate today = LocalDate.now();
        LocalDate start;
        if ("7d".equals(range)) start = today.minusDays(6);
        else if ("30d".equals(range)) start = today.minusDays(29);
        else if ("90d".equals(range)) start = today.minusDays(89);
        else if ("custom".equals(range)) {
            if (begin == null || end == null || begin.isAfter(end)) {
                throw new BusinessException("自定义范围需要 begin/end 且 begin 不晚于 end");
            }
            return new LocalDate[]{begin, end};
        } else {
            throw new BusinessException("range 仅支持 7d/30d/90d/custom");
        }
        return new LocalDate[]{start, today};
    }

    @Override
    public Map<String, Object> trend(Long userId, String signType, String range, LocalDate begin, LocalDate end) {
        validateType(signType);
        LocalDate[] seg = resolveRange(range, begin, end);
        String cacheKey = String.format(RedisKeys.SIGN_TREND, userId, signType, range);
        try {
            String cached = redisTemplate.opsForValue().get(cacheKey);
            if (cached != null) {
                return objectMapper.readValue(cached, Map.class);
            }
        } catch (Exception ignore) { }

        List<SignRecord> records = listRange(userId, signType, seg[0], seg[1]);
        // 每日取当天最后一条，形成日期序列
        Map<LocalDate, SignRecord> byDay = new TreeMap<>();
        for (SignRecord r : records) {
            byDay.merge(r.getMeasureTime().toLocalDate(), r,
                    (a, b) -> a.getMeasureTime().isBefore(b.getMeasureTime()) ? b : a);
        }
        List<String> dates = byDay.keySet().stream().map(d -> d.format(MD)).collect(Collectors.toList());
        List<BigDecimal> values = byDay.values().stream().map(SignRecord::getValue).collect(Collectors.toList());
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("name", NAME.get(signType));
        result.put("unit", UNIT.get(signType));
        result.put("dates", dates);
        result.put("values", values);
        if ("bp".equals(signType)) {
            result.put("values2", byDay.values().stream().map(SignRecord::getValue2).collect(Collectors.toList()));
        }
        try {
            redisTemplate.opsForValue().set(cacheKey, objectMapper.writeValueAsString(result), 10, TimeUnit.MINUTES);
        } catch (Exception ignore) { }
        return result;
    }

    @Override
    public Map<String, Object> stats(Long userId, String signType, String range, LocalDate begin, LocalDate end) {
        validateType(signType);
        LocalDate[] seg = resolveRange(range, begin, end);
        List<SignRecord> records = listRange(userId, signType, seg[0], seg[1]);
        Map<String, Object> result = new LinkedHashMap<>();
        if (records.isEmpty()) {
            result.put("avg", null); result.put("max", null); result.put("min", null); result.put("unit", UNIT.get(signType));
            return result;
        }
        // 血压按收缩压（value）统计
        List<BigDecimal> nums = records.stream()
                .map("bp".equals(signType) ? SignRecord::getValue : SignRecord::getValue)
                .collect(Collectors.toList());
        BigDecimal avg = nums.stream().reduce(BigDecimal.ZERO, BigDecimal::add)
                .divide(new BigDecimal(nums.size()), 1, RoundingMode.HALF_UP);
        result.put("avg", avg);
        result.put("max", nums.stream().max(BigDecimal::compareTo).get());
        result.put("min", nums.stream().min(BigDecimal::compareTo).get());
        result.put("unit", UNIT.get(signType));
        return result;
    }

    @Override
    public Map<String, Object> compare(Long userId) {
        LocalDate[] seg = {LocalDate.now().minusDays(6), LocalDate.now()};
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("dates", dailyDates(userId, "heart", seg));
        result.put("heart", dailyValues(userId, "heart", seg, false));
        result.put("bp", dailyValues(userId, "bp", seg, false));
        // 血糖 ×10 归一化，便于与心率/血压同轴对比
        result.put("glucose", dailyValues(userId, "glucose", seg, true));
        return result;
    }

    private List<String> dailyDates(Long userId, String type, LocalDate[] seg) {
        Map<LocalDate, SignRecord> byDay = byDay(userId, type, seg);
        return byDay.keySet().stream().map(d -> d.format(MD)).collect(Collectors.toList());
    }

    private List<BigDecimal> dailyValues(Long userId, String type, LocalDate[] seg, boolean timesTen) {
        List<BigDecimal> list = byDay(userId, type, seg).values().stream()
                .map(SignRecord::getValue)
                .map(v -> timesTen ? v.multiply(BigDecimal.TEN) : v)
                .collect(Collectors.toList());
        return list;
    }

    private Map<LocalDate, SignRecord> byDay(Long userId, String type, LocalDate[] seg) {
        Map<LocalDate, SignRecord> byDay = new TreeMap<>();
        for (SignRecord r : listRange(userId, type, seg[0], seg[1])) {
            byDay.merge(r.getMeasureTime().toLocalDate(), r,
                    (a, b) -> a.getMeasureTime().isBefore(b.getMeasureTime()) ? b : a);
        }
        return byDay;
    }

    @Override
    public void addSign(Long userId, SignAddRequest req) {
        validateType(req.getSignType());
        BigDecimal[] range = RANGE.get(req.getSignType());
        if (req.getValue().compareTo(range[0]) < 0 || req.getValue().compareTo(range[1]) > 0) {
            throw new BusinessException(NAME.get(req.getSignType()) + " 值超出有效范围（"
                    + range[0] + " - " + range[1] + " " + UNIT.get(req.getSignType()) + "）");
        }
        if ("bp".equals(req.getSignType())) {
            if (req.getValue2() == null) {
                throw new BusinessException("血压需同时提供收缩压与舒张压");
            }
            if (req.getValue2().compareTo(new BigDecimal("40")) < 0
                    || req.getValue2().compareTo(new BigDecimal("160")) > 0) {
                throw new BusinessException("舒张压超出有效范围（40 - 160 mmHg）");
            }
        }
        SignRecord record = new SignRecord();
        record.setUserId(userId);
        record.setSignType(req.getSignType());
        record.setValue(req.getValue());
        record.setValue2(req.getValue2());
        record.setUnit(UNIT.get(req.getSignType()));
        record.setMeasureTime(req.getMeasureTime() == null ? LocalDateTime.now() : req.getMeasureTime());
        record.setSource("手动录入");
        signRecordMapper.insert(record);

        // 录入成功后失效该用户的趋势缓存
        Set<String> keys = redisTemplate.keys("sign:trend:" + userId + ":*");
        if (keys != null && !keys.isEmpty()) {
            redisTemplate.delete(keys);
        }
        // 体征越界提醒（见详细设计 6.2.5）
        if ("bp".equals(req.getSignType()) && req.getValue().compareTo(new BigDecimal("140")) >= 0) {
            messageService.push(userId, "血压偏高提醒",
                    "您今日血压测量值偏高（" + req.getValue().stripTrailingZeros().toPlainString()
                            + "/" + req.getValue2().stripTrailingZeros().toPlainString() + " mmHg），建议及时监测并就医。",
                    "提醒", "bell", "#fa8c16", "#fff3e0");
        } else if ("glucose".equals(req.getSignType()) && req.getValue().compareTo(new BigDecimal("7.0")) > 0) {
            messageService.push(userId, "血糖偏高提醒",
                    "您今日血糖测量值偏高（" + req.getValue().stripTrailingZeros().toPlainString()
                            + " mmol/L），建议控制饮食并复测。",
                    "提醒", "droplet", "#fa8c16", "#fff3e0");
        } else if ("heart".equals(req.getSignType()) && req.getValue().compareTo(new BigDecimal("120")) > 0) {
            messageService.push(userId, "心率偏快提醒",
                    "您今日静息心率偏快（" + req.getValue().stripTrailingZeros().toPlainString()
                            + " 次/分），请注意休息，持续偏高请就医。",
                    "提醒", "heart-pulse", "#ff4d4f", "#ffefe8");
        }
    }

    private void validateType(String type) {
        if (!RANGE.containsKey(type)) {
            throw new BusinessException("不支持的体征类型：" + type);
        }
    }

    private List<SignRecord> listRange(Long userId, String type, LocalDate start, LocalDate end) {
        return signRecordMapper.selectList(new LambdaQueryWrapper<SignRecord>()
                .eq(SignRecord::getUserId, userId)
                .eq(SignRecord::getSignType, type)
                .ge(SignRecord::getMeasureTime, start.atStartOfDay())
                .lt(SignRecord::getMeasureTime, end.plusDays(1).atStartOfDay())
                .orderByAsc(SignRecord::getMeasureTime));
    }

    @Override
    public List<Device> devices(Long userId) {
        return deviceMapper.selectList(new LambdaQueryWrapper<Device>()
                .eq(Device::getUserId, userId).orderByDesc(Device::getBindTime));
    }

    @Override
    public void updateDevice(Long userId, Long deviceId, DeviceUpdateRequest req) {
        Device device = deviceMapper.selectById(deviceId);
        if (device == null || !device.getUserId().equals(userId)) {
            throw new BusinessException(404, "设备不存在");
        }
        if (req.getStatus() != null) device.setStatus(req.getStatus());
        if (req.getBattery() != null) device.setBattery(req.getBattery());
        deviceMapper.updateById(device);
    }
}
""")

# ================= MessageService =================
w("service/MessageService.java", """
package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.entity.Message;

import java.util.List;

public interface MessageService {
    List<Message> list(Long userId, String type);
    long unreadCount(Long userId);
    void markRead(Long userId, Long msgId);
    void readAll(Long userId);
    void push(Long userId, String title, String content, String msgType,
              String icon, String color, String bg);
}
""")

w("service/impl/MessageServiceImpl.java", """
package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.common.RedisKeys;
import com.neusoft.healthmanager.entity.Message;
import com.neusoft.healthmanager.mapper.MessageMapper;
import com.neusoft.healthmanager.service.MessageService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.concurrent.TimeUnit;

@Service
@RequiredArgsConstructor
public class MessageServiceImpl implements MessageService {

    private final MessageMapper messageMapper;
    private final StringRedisTemplate redisTemplate;

    @Override
    public List<Message> list(Long userId, String type) {
        LambdaQueryWrapper<Message> wrapper = new LambdaQueryWrapper<Message>()
                .eq(Message::getUserId, userId);
        if (type != null && !type.isEmpty() && !"全部".equals(type)) {
            wrapper.eq(Message::getMsgType, type);
        }
        return messageMapper.selectList(wrapper.orderByDesc(Message::getCreateTime));
    }

    @Override
    public long unreadCount(Long userId) {
        // 顶栏角标 60 秒缓存
        String key = String.format(RedisKeys.UNREAD, userId);
        String cached = redisTemplate.opsForValue().get(key);
        if (cached != null) {
            return Long.parseLong(cached);
        }
        Long count = messageMapper.selectCount(new LambdaQueryWrapper<Message>()
                .eq(Message::getUserId, userId)
                .eq(Message::getIsRead, 0));
        long n = count == null ? 0 : count;
        redisTemplate.opsForValue().set(key, String.valueOf(n), 60, TimeUnit.SECONDS);
        return n;
    }

    @Override
    public void markRead(Long userId, Long msgId) {
        Message msg = messageMapper.selectById(msgId);
        if (msg == null || !msg.getUserId().equals(userId)) {
            throw new BusinessException(404, "消息不存在");
        }
        if (msg.getIsRead() == null || msg.getIsRead() == 0) {
            Message upd = new Message();
            upd.setMsgId(msgId);
            upd.setIsRead(1);
            messageMapper.updateById(upd);
            redisTemplate.delete(String.format(RedisKeys.UNREAD, userId));
        }
    }

    @Override
    public void readAll(Long userId) {
        messageMapper.update(null, new LambdaUpdateWrapper<Message>()
                .eq(Message::getUserId, userId)
                .eq(Message::getIsRead, 0)
                .set(Message::getIsRead, 1));
        redisTemplate.delete(String.format(RedisKeys.UNREAD, userId));
    }

    @Override
    public void push(Long userId, String title, String content, String msgType,
                     String icon, String color, String bg) {
        Message m = new Message();
        m.setUserId(userId);
        m.setTitle(title);
        m.setContent(content);
        m.setMsgType(msgType);
        m.setIcon(icon);
        m.setColor(color);
        m.setBg(bg);
        m.setIsRead(0);
        messageMapper.insert(m);
        redisTemplate.delete(String.format(RedisKeys.UNREAD, userId));
    }
}
""")

# ================= ReportService =================
w("service/ReportService.java", """
package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.entity.HealthReport;

import java.util.List;
import java.util.Map;

public interface ReportService {
    List<HealthReport> list(Long userId, String type, Integer archived);
    HealthReport detail(Long userId, Long reportId);
    byte[] download(Long userId, Long reportId, String uploadDir);
    void archive(Long userId, Long reportId, Integer archived);
    Map<String, Object> assessmentLatest(Long userId);
}
""")

w("service/impl/ReportServiceImpl.java", """
package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.entity.HealthReport;
import com.neusoft.healthmanager.mapper.HealthReportMapper;
import com.neusoft.healthmanager.service.ReportService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class ReportServiceImpl implements ReportService {

    private final HealthReportMapper reportMapper;

    @Override
    public List<HealthReport> list(Long userId, String type, Integer archived) {
        LambdaQueryWrapper<HealthReport> wrapper = new LambdaQueryWrapper<HealthReport>()
                .eq(HealthReport::getUserId, userId);
        if (type != null && !type.isEmpty()) {
            wrapper.eq(HealthReport::getReportType, type);
        }
        if (archived != null) {
            wrapper.eq(HealthReport::getIsArchived, archived);
        }
        return reportMapper.selectList(wrapper.orderByDesc(HealthReport::getReportDate));
    }

    @Override
    public HealthReport detail(Long userId, Long reportId) {
        HealthReport report = reportMapper.selectById(reportId);
        if (report == null || !report.getUserId().equals(userId)) {
            throw new BusinessException(404, "报告不存在");
        }
        return report;
    }

    @Override
    public byte[] download(Long userId, Long reportId, String uploadDir) {
        HealthReport report = detail(userId, reportId);
        if (report.getFileUrl() == null || report.getFileUrl().isEmpty()) {
            throw new BusinessException(404, "该报告暂无 PDF 文件");
        }
        try {
            return Files.readAllBytes(Paths.get(uploadDir, report.getFileUrl()));
        } catch (IOException e) {
            throw new BusinessException(404, "报告文件不存在或已被清理");
        }
    }

    @Override
    public void archive(Long userId, Long reportId, Integer archived) {
        HealthReport report = detail(userId, reportId);
        report.setIsArchived(archived != null && archived == 1 ? 1 : 0);
        reportMapper.updateById(report);
    }

    @Override
    public Map<String, Object> assessmentLatest(Long userId) {
        List<HealthReport> reports = reportMapper.selectList(new LambdaQueryWrapper<HealthReport>()
                .eq(HealthReport::getUserId, userId)
                .eq(HealthReport::getReportType, "健康评估报告")
                .orderByDesc(HealthReport::getReportDate)
                .last("LIMIT 12"));
        List<HealthReport> asc = reports.stream()
                .sorted(java.util.Comparator.comparing(HealthReport::getReportDate))
                .collect(Collectors.toList());
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("dates", asc.stream().map(r -> r.getReportDate().toString()).collect(Collectors.toList()));
        result.put("scores", asc.stream().map(r -> r.getScore() == null ? 0 : r.getScore()).collect(Collectors.toList()));
        if (!asc.isEmpty()) {
            HealthReport latest = asc.get(asc.size() - 1);
            result.put("score", latest.getScore());
            result.put("title", latest.getTitle());
            result.put("status", latest.getStatus());
        } else {
            result.put("score", null);
            result.put("title", null);
            result.put("status", null);
        }
        return result;
    }
}
""")

print("DONE part3")
