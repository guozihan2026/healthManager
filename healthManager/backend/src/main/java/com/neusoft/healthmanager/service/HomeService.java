package com.neusoft.healthmanager.service;

import java.util.List;
import java.util.Map;

public interface HomeService {
    List<Map<String, Object>> summary(Long userId);
    Map<String, Object> punch(Long userId);
    /** 今日打卡状态：{punched, streak} */
    Map<String, Object> punchStatus(Long userId);
}
