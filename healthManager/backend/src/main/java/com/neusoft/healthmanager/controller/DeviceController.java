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
