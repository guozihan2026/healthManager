package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.service.HomeService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/home")
@RequiredArgsConstructor
public class HomeController {

    private final HomeService homeService;

    @GetMapping("/summary")
    public Result<List<Map<String, Object>>> summary() {
        return Result.ok(homeService.summary(SecurityUtils.getCurrentUserId()));
    }

    @PostMapping("/punch")
    public Result<Map<String, Object>> punch() {
        return Result.ok(homeService.punch(SecurityUtils.getCurrentUserId()));
    }

    @GetMapping("/punch/status")
    public Result<Map<String, Object>> punchStatus() {
        return Result.ok(homeService.punchStatus(SecurityUtils.getCurrentUserId()));
    }
}
