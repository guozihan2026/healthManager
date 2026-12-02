package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.entity.RiskAssessment;
import com.neusoft.healthmanager.service.AnalysisService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/analysis")
@RequiredArgsConstructor
public class AnalysisController {

    private final AnalysisService analysisService;

    @GetMapping("/bp-trend")
    public Result<Map<String, Object>> bpTrend() {
        return Result.ok(analysisService.bpTrend(SecurityUtils.getCurrentUserId()));
    }

    @GetMapping("/diabetes-risk")
    public Result<Map<String, Object>> diabetesRisk() {
        return Result.ok(analysisService.diabetesRisk(SecurityUtils.getCurrentUserId()));
    }

    @GetMapping("/risks")
    public Result<List<RiskAssessment>> risks() {
        return Result.ok(analysisService.risks(SecurityUtils.getCurrentUserId()));
    }

    @GetMapping("/portrait")
    public Result<Map<String, Object>> portrait() {
        return Result.ok(analysisService.portrait(SecurityUtils.getCurrentUserId()));
    }

    @PostMapping("/refresh")
    public Result<Void> refresh() {
        analysisService.refresh(SecurityUtils.getCurrentUserId());
        return Result.ok();
    }
}
