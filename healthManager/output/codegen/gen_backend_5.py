# -*- coding: utf-8 -*-
"""生成全部 Controller + 打卡定时提醒任务"""
import os

ROOT = r"D:\healthManager\backend\src\main\java\com\neusoft\healthmanager"

def w(path, content):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.strip() + "\n")
    print("W", path)

w("controller/AuthController.java", """
package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.dto.LoginRequest;
import com.neusoft.healthmanager.dto.RegisterRequest;
import com.neusoft.healthmanager.dto.SmsLoginRequest;
import com.neusoft.healthmanager.service.AuthService;
import com.neusoft.healthmanager.vo.LoginVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;

@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;

    @PostMapping("/login")
    public Result<LoginVO> login(@Valid @RequestBody LoginRequest req) {
        return Result.ok(authService.login(req));
    }

    @PostMapping("/sms-login")
    public Result<LoginVO> smsLogin(@Valid @RequestBody SmsLoginRequest req) {
        return Result.ok(authService.smsLogin(req));
    }

    /** 开发环境未接入短信通道：验证码直接随响应返回，便于联调 */
    @PostMapping("/sms-code")
    public Result<String> smsCode(@RequestParam String phone) {
        return Result.ok(authService.sendSmsCode(phone));
    }

    @PostMapping("/register")
    public Result<Void> register(@Valid @RequestBody RegisterRequest req) {
        authService.register(req);
        return Result.ok();
    }

    @PostMapping("/logout")
    public Result<Void> logout() {
        authService.logout(SecurityUtils.getCurrentUserId());
        return Result.ok();
    }
}
""")

w("controller/HomeController.java", """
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
    public Result<Boolean> punchStatus() {
        return Result.ok(homeService.punchStatus(SecurityUtils.getCurrentUserId()));
    }
}
""")

w("controller/SignController.java", """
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
""")

w("controller/DeviceController.java", """
package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.dto.DeviceUpdateRequest;
import com.neusoft.healthmanager.entity.Device;
import com.neusoft.healthmanager.service.SignService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/devices")
@RequiredArgsConstructor
public class DeviceController {

    private final SignService signService;

    @GetMapping
    public Result<List<Device>> list() {
        return Result.ok(signService.devices(SecurityUtils.getCurrentUserId()));
    }

    @PutMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @RequestBody DeviceUpdateRequest req) {
        signService.updateDevice(SecurityUtils.getCurrentUserId(), id, req);
        return Result.ok();
    }
}
""")

w("controller/ReportController.java", """
package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.dto.ArchiveRequest;
import com.neusoft.healthmanager.entity.HealthReport;
import com.neusoft.healthmanager.service.ReportService;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;
import java.net.URLEncoder;
import java.util.List;
import java.util.Map;

@RestController
@RequiredArgsConstructor
public class ReportController {

    private final ReportService reportService;

    @Value("${hm.upload-dir}")
    private String uploadDir;

    @GetMapping("/api/reports")
    public Result<List<HealthReport>> list(@RequestParam(required = false) String type,
                                           @RequestParam(required = false) Integer archived) {
        return Result.ok(reportService.list(SecurityUtils.getCurrentUserId(), type, archived));
    }

    @GetMapping("/api/reports/{id}")
    public Result<HealthReport> detail(@PathVariable Long id) {
        return Result.ok(reportService.detail(SecurityUtils.getCurrentUserId(), id));
    }

    @GetMapping("/api/reports/{id}/download")
    public ResponseEntity<byte[]> download(@PathVariable Long id) {
        byte[] bytes = reportService.download(SecurityUtils.getCurrentUserId(), id, uploadDir);
        String fileName;
        try {
            fileName = URLEncoder.encode("健康报告-" + id + ".pdf", "UTF-8");
        } catch (Exception e) {
            fileName = "report-" + id + ".pdf";
        }
        return ResponseEntity.status(HttpStatus.OK)
                .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename*=UTF-8''" + fileName)
                .contentType(MediaType.APPLICATION_PDF)
                .body(bytes);
    }

    @PutMapping("/api/reports/{id}/archive")
    public Result<Void> archive(@PathVariable Long id, @Valid @RequestBody ArchiveRequest req) {
        reportService.archive(SecurityUtils.getCurrentUserId(), id, req.getArchived());
        return Result.ok();
    }

    @GetMapping("/api/assessment/latest")
    public Result<Map<String, Object>> assessmentLatest() {
        return Result.ok(reportService.assessmentLatest(SecurityUtils.getCurrentUserId()));
    }
}
""")

w("controller/AnalysisController.java", """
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
""")

w("controller/PlanController.java", """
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
""")

w("controller/MessageController.java", """
package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.entity.Message;
import com.neusoft.healthmanager.service.MessageService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/messages")
@RequiredArgsConstructor
public class MessageController {

    private final MessageService messageService;

    @GetMapping
    public Result<List<Message>> list(@RequestParam(required = false) String type) {
        return Result.ok(messageService.list(SecurityUtils.getCurrentUserId(), type));
    }

    @GetMapping("/unread-count")
    public Result<Long> unreadCount() {
        return Result.ok(messageService.unreadCount(SecurityUtils.getCurrentUserId()));
    }

    @PutMapping("/{id}/read")
    public Result<Void> markRead(@PathVariable Long id) {
        messageService.markRead(SecurityUtils.getCurrentUserId(), id);
        return Result.ok();
    }

    @PutMapping("/read-all")
    public Result<Void> readAll() {
        messageService.readAll(SecurityUtils.getCurrentUserId());
        return Result.ok();
    }
}
""")

w("controller/UserController.java", """
package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.dto.PreferenceRequest;
import com.neusoft.healthmanager.dto.ProfileUpdateRequest;
import com.neusoft.healthmanager.dto.ThemeRequest;
import com.neusoft.healthmanager.entity.Achievement;
import com.neusoft.healthmanager.entity.SysUser;
import com.neusoft.healthmanager.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/user")
@RequiredArgsConstructor
public class UserController {

    private final UserService userService;

    @GetMapping("/profile")
    public Result<SysUser> profile() {
        return Result.ok(userService.profile(SecurityUtils.getCurrentUserId()));
    }

    @PutMapping("/profile")
    public Result<Void> updateProfile(@Valid @RequestBody ProfileUpdateRequest req) {
        userService.updateProfile(SecurityUtils.getCurrentUserId(), req);
        return Result.ok();
    }

    @GetMapping("/preferences")
    public Result<Map<String, Object>> preferences() {
        return Result.ok(userService.preferences(SecurityUtils.getCurrentUserId()));
    }

    @PutMapping("/preferences")
    public Result<Map<String, Object>> savePreferences(@RequestBody PreferenceRequest req) {
        return Result.ok(userService.savePreferences(SecurityUtils.getCurrentUserId(), req));
    }

    @PutMapping("/theme")
    public Result<Void> saveTheme(@Valid @RequestBody ThemeRequest req) {
        userService.saveTheme(SecurityUtils.getCurrentUserId(), req.getTheme());
        return Result.ok();
    }

    @GetMapping("/achievements")
    public Result<List<Achievement>> achievements() {
        return Result.ok(userService.achievements(SecurityUtils.getCurrentUserId()));
    }
}
""")

w("task/DailyRemindTask.java", """
package com.neusoft.healthmanager.task;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.neusoft.healthmanager.entity.InterventionPlan;
import com.neusoft.healthmanager.mapper.InterventionPlanMapper;
import com.neusoft.healthmanager.service.MessageService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.List;

/** 每日 20:00 计划任务提醒（见详细设计 6.2.5） */
@Slf4j
@Component
@RequiredArgsConstructor
public class DailyRemindTask {

    private final InterventionPlanMapper planMapper;
    private final MessageService messageService;

    @Scheduled(cron = "0 0 20 * * ?")
    public void remind() {
        List<InterventionPlan> plans = planMapper.selectList(new LambdaQueryWrapper<InterventionPlan>()
                .eq(InterventionPlan::getStatus, "进行中"));
        for (InterventionPlan plan : plans) {
            try {
                messageService.push(plan.getUserId(), "计划任务提醒",
                        "今日任务：「" + plan.getPlanName() + "」还有未完成项，请记得完成打卡。",
                        "提醒", "clipboard-list", "#fa8c16", "#fff3e0");
            } catch (Exception e) {
                log.error("发送计划提醒失败 planId={}", plan.getPlanId(), e);
            }
        }
        log.info("每日计划提醒完成，共 {} 条", plans.size());
    }
}
""")

print("DONE part5 controllers")
