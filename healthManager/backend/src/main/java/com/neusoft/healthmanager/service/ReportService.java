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
