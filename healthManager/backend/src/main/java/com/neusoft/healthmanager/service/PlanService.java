package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.dto.JoinPlanRequest;
import com.neusoft.healthmanager.dto.PlanStatusRequest;
import com.neusoft.healthmanager.entity.InterventionPlan;
import com.neusoft.healthmanager.entity.PlanLibrary;
import com.neusoft.healthmanager.entity.PlanTask;

import java.util.List;
import java.util.Map;

public interface PlanService {
    List<Map<String, Object>> mine(Long userId);
    void joinPlan(Long userId, JoinPlanRequest req);
    List<PlanTask> tasks(Long userId, Long planId);
    void toggleTask(Long userId, Long taskId);
    void updateStatus(Long userId, Long planId, PlanStatusRequest req);
    Map<String, Object> effect(Long userId, Long planId);
    List<PlanLibrary> library();
}
