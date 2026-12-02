package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.dto.JoinPlanRequest;
import com.neusoft.healthmanager.dto.PlanStatusRequest;
import com.neusoft.healthmanager.entity.InterventionPlan;
import com.neusoft.healthmanager.entity.PlanLibrary;
import com.neusoft.healthmanager.entity.PlanTask;
import com.neusoft.healthmanager.service.PlanService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;
import java.util.List;
import java.util.Map;

@RestController
@RequiredArgsConstructor
public class PlanController {

    private final PlanService planService;

    @GetMapping("/api/plans/mine")
    public Result<List<Map<String, Object>>> mine() {
        return Result.ok(planService.mine(SecurityUtils.getCurrentUserId()));
    }

    @PostMapping("/api/plans")
    public Result<Void> join(@RequestBody JoinPlanRequest req) {
        planService.joinPlan(SecurityUtils.getCurrentUserId(), req);
        return Result.ok();
    }

    @GetMapping("/api/plans/{id}/tasks")
    public Result<List<PlanTask>> tasks(@PathVariable Long id) {
        return Result.ok(planService.tasks(SecurityUtils.getCurrentUserId(), id));
    }

    @PutMapping("/api/plans/tasks/{taskId}")
    public Result<Void> toggleTask(@PathVariable Long taskId) {
        planService.toggleTask(SecurityUtils.getCurrentUserId(), taskId);
        return Result.ok();
    }

    @PutMapping("/api/plans/{id}/status")
    public Result<Void> updateStatus(@PathVariable Long id, @Valid @RequestBody PlanStatusRequest req) {
        planService.updateStatus(SecurityUtils.getCurrentUserId(), id, req);
        return Result.ok();
    }

    @GetMapping("/api/plans/{id}/effect")
    public Result<Map<String, Object>> effect(@PathVariable Long id) {
        return Result.ok(planService.effect(SecurityUtils.getCurrentUserId(), id));
    }

    @GetMapping("/api/plan-library")
    public Result<List<PlanLibrary>> library() {
        return Result.ok(planService.library());
    }
}
