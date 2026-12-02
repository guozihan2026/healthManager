package com.neusoft.healthmanager.vo;

import lombok.Data;

@Data
public class LoginVO {
    private String token;
    private Long userId;
    private String name;
    private String role;
}
