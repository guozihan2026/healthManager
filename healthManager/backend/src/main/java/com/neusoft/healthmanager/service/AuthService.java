package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.dto.LoginRequest;
import com.neusoft.healthmanager.dto.RegisterRequest;
import com.neusoft.healthmanager.dto.SmsLoginRequest;
import com.neusoft.healthmanager.vo.LoginVO;

public interface AuthService {
    LoginVO login(LoginRequest req);
    LoginVO smsLogin(SmsLoginRequest req);
    String sendSmsCode(String phone);
    void register(RegisterRequest req);
    void logout(Long userId);
}
