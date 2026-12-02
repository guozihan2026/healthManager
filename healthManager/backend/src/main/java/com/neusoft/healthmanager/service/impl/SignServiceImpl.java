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
                .map(SignRecord::getValue)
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
