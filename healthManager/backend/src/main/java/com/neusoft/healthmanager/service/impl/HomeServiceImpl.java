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
    public Map<String, Object> punchStatus(Long userId) {
        Long count = punchRecordMapper.selectCount(new LambdaQueryWrapper<PunchRecord>()
                .eq(PunchRecord::getUserId, userId)
                .eq(PunchRecord::getPunchDate, LocalDate.now()));
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("punched", count != null && count > 0);
        result.put("streak", getStreak(userId));
        return result;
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
