package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.dto.SignAddRequest;
import com.neusoft.healthmanager.service.SignService;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;
import java.time.LocalDate;
import java.util.Map;

@RestController
@RequestMapping("/api/signs")
@RequiredArgsConstructor
public class SignController {

    private final SignService signService;

    @GetMapping("/trend")
    public Result<Map<String, Object>> trend(@RequestParam String signType,
                                             @RequestParam(defaultValue = "7d") String range,
                                             @RequestParam(required = false)
                                             @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate begin,
                                             @RequestParam(required = false)
                                             @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate end) {
        return Result.ok(signService.trend(SecurityUtils.getCurrentUserId(), signType, range, begin, end));
    }

    @GetMapping("/stats")
    public Result<Map<String, Object>> stats(@RequestParam String signType,
                                             @RequestParam(defaultValue = "7d") String range,
                                             @RequestParam(required = false)
                                             @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate begin,
                                             @RequestParam(required = false)
                                             @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate end) {
        return Result.ok(signService.stats(SecurityUtils.getCurrentUserId(), signType, range, begin, end));
    }

    @GetMapping("/compare")
    public Result<Map<String, Object>> compare() {
        return Result.ok(signService.compare(SecurityUtils.getCurrentUserId()));
    }

    @PostMapping
    public Result<Void> add(@Valid @RequestBody SignAddRequest req) {
        signService.addSign(SecurityUtils.getCurrentUserId(), req);
        return Result.ok();
    }
}
