package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.dto.PreferenceRequest;
import com.neusoft.healthmanager.dto.ProfileUpdateRequest;
import com.neusoft.healthmanager.entity.Achievement;
import com.neusoft.healthmanager.entity.SysUser;

import java.util.List;
import java.util.Map;

public interface UserService {
    SysUser profile(Long userId);
    void updateProfile(Long userId, ProfileUpdateRequest req);
    Map<String, Object> preferences(Long userId);
    Map<String, Object> savePreferences(Long userId, PreferenceRequest req);
    void saveTheme(Long userId, String theme);
    List<Achievement> achievements(Long userId);
}
