package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.entity.RiskAssessment;

import java.util.List;
import java.util.Map;

public interface AnalysisService {
    Map<String, Object> bpTrend(Long userId);
    Map<String, Object> diabetesRisk(Long userId);
    List<RiskAssessment> risks(Long userId);
    Map<String, Object> portrait(Long userId);
    void refresh(Long userId);
}
