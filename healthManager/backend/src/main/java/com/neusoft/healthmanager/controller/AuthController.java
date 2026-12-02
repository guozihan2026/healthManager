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
