package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.common.RedisKeys;
import com.neusoft.healthmanager.dto.PreferenceRequest;
import com.neusoft.healthmanager.dto.ProfileUpdateRequest;
import com.neusoft.healthmanager.entity.Achievement;
import com.neusoft.healthmanager.entity.SysUser;
import com.neusoft.healthmanager.mapper.AchievementMapper;
import com.neusoft.healthmanager.mapper.SysUserMapper;
import com.neusoft.healthmanager.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class UserServiceImpl implements UserService {

    private final SysUserMapper userMapper;
    private final AchievementMapper achievementMapper;
    private final StringRedisTemplate redisTemplate;
    private final ObjectMapper objectMapper;
    private final PasswordEncoder passwordEncoder;

    @Override
    public SysUser profile(Long userId) {
        SysUser user = userMapper.selectById(userId);
        if (user == null) {
            throw new BusinessException(404, "用户不存在");
        }
        user.setPassword(null); // 不外泄
        return user;
    }

    @Override
    public void updateProfile(Long userId, ProfileUpdateRequest req) {
        SysUser user = userMapper.selectById(userId);
        if (user == null) {
            throw new BusinessException(404, "用户不存在");
        }
        if (req.getPhone() != null && !req.getPhone().equals(user.getPhone())) {
            Long count = userMapper.selectCount(new LambdaQueryWrapper<SysUser>()
                    .eq(SysUser::getPhone, req.getPhone()));
            if (count != null && count > 0) {
                throw new BusinessException("该手机号已被其他账号使用");
            }
            user.setPhone(req.getPhone());
        }
        if (req.getName() != null) user.setName(req.getName());
        if (req.getEmail() != null) user.setEmail(req.getEmail());
        if (req.getGender() != null) {
            if (!Arrays.asList("男", "女").contains(req.getGender())) {
                throw new BusinessException("性别仅支持：男/女");
            }
            user.setGender(req.getGender());
        }
        if (req.getBirthDate() != null) user.setBirthDate(req.getBirthDate());
        if (req.getAddress() != null) user.setAddress(req.getAddress());
        userMapper.updateById(user);
    }

    /** 通知偏好 + 主题：存 Redis JSON（pref:{userId}，无 TTL） */
    @Override
    public Map<String, Object> preferences(Long userId) {
        return readPref(userId);
    }

    @Override
    public Map<String, Object> savePreferences(Long userId, PreferenceRequest req) {
        Map<String, Object> pref = readPref(userId);
        if (req.getReportNotify() != null) pref.put("reportNotify", req.getReportNotify());
        if (req.getAlertNotify() != null) pref.put("alertNotify", req.getAlertNotify());
        if (req.getPlanNotify() != null) pref.put("planNotify", req.getPlanNotify());
        if (req.getAchievementNotify() != null) pref.put("achievementNotify", req.getAchievementNotify());
        writePref(userId, pref);
        return pref;
    }

    @Override
    public void saveTheme(Long userId, String theme) {
        if (!Arrays.asList("默认蓝", "护眼绿", "深色").contains(theme)) {
            throw new BusinessException("主题仅支持：默认蓝/护眼绿/深色");
        }
        Map<String, Object> pref = readPref(userId);
        pref.put("theme", theme);
        writePref(userId, pref);
    }

    @Override
    public List<Achievement> achievements(Long userId) {
        return achievementMapper.selectList(new LambdaQueryWrapper<Achievement>()
                .eq(Achievement::getUserId, userId)
                .orderByDesc(Achievement::getUnlockTime));
    }

    private Map<String, Object> readPref(Long userId) {
        String key = String.format(RedisKeys.PREF, userId);
        String cached = redisTemplate.opsForValue().get(key);
        if (cached != null) {
            try {
                return objectMapper.readValue(cached, Map.class);
            } catch (Exception ignore) { }
        }
        Map<String, Object> defaults = new LinkedHashMap<>();
        defaults.put("reportNotify", true);
        defaults.put("alertNotify", true);
        defaults.put("planNotify", true);
        defaults.put("achievementNotify", true);
        defaults.put("theme", "默认蓝");
        return defaults;
    }

    private void writePref(Long userId, Map<String, Object> pref) {
        try {
            redisTemplate.opsForValue().set(String.format(RedisKeys.PREF, userId),
                    objectMapper.writeValueAsString(pref));
        } catch (Exception e) {
            throw new BusinessException(500, "偏好保存失败");
        }
    }
}
