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
