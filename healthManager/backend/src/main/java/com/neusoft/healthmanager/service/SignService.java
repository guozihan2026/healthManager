package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.dto.DeviceUpdateRequest;
import com.neusoft.healthmanager.dto.SignAddRequest;
import com.neusoft.healthmanager.entity.Device;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

public interface SignService {
    Map<String, Object> trend(Long userId, String signType, String range, LocalDate begin, LocalDate end);
    Map<String, Object> stats(Long userId, String signType, String range, LocalDate begin, LocalDate end);
    Map<String, Object> compare(Long userId);
    void addSign(Long userId, SignAddRequest req);
    List<Device> devices(Long userId);
    void updateDevice(Long userId, Long deviceId, DeviceUpdateRequest req);
}
