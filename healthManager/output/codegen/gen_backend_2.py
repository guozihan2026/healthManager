# -*- coding: utf-8 -*-
"""生成主启动类、pom.xml 和 DTO"""
import os

ROOT = r"D:\healthManager\backend\src\main\java\com\neusoft\healthmanager"
BACK = r"D:\healthManager\backend"

def w(path, content, base=ROOT):
    p = os.path.join(base, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.strip() + "\n")
    print("W", path)

w("HealthManagerApplication.java", """
package com.neusoft.healthmanager;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@MapperScan("com.neusoft.healthmanager.mapper")
@EnableScheduling
public class HealthManagerApplication {
    public static void main(String[] args) {
        SpringApplication.run(HealthManagerApplication.class, args);
    }
}
""", base=BACK + r"\src\main\java\com\neusoft\healthmanager")

w("pom.xml", """
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>2.7.18</version>
        <relativePath/>
    </parent>

    <groupId>com.neusoft</groupId>
    <artifactId>health-manager</artifactId>
    <version>1.1.0</version>
    <name>health-manager</name>
    <description>东软居民健康管理慢病干预平台</description>

    <properties>
        <java.version>1.8</java.version>
        <mybatis-plus.version>3.5.3.1</mybatis-plus.version>
        <jjwt.version>0.11.5</jjwt.version>
    </properties>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-security</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-validation</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-data-redis</artifactId>
        </dependency>
        <dependency>
            <groupId>com.baomidou</groupId>
            <artifactId>mybatis-plus-boot-starter</artifactId>
            <version>${mybatis-plus.version}</version>
        </dependency>
        <dependency>
            <groupId>mysql</groupId>
            <artifactId>mysql-connector-java</artifactId>
            <version>8.0.33</version>
        </dependency>
        <dependency>
            <groupId>io.jsonwebtoken</groupId>
            <artifactId>jjwt-api</artifactId>
            <version>${jjwt.version}</version>
        </dependency>
        <dependency>
            <groupId>io.jsonwebtoken</groupId>
            <artifactId>jjwt-impl</artifactId>
            <version>${jjwt.version}</version>
            <scope>runtime</scope>
        </dependency>
        <dependency>
            <groupId>io.jsonwebtoken</groupId>
            <artifactId>jjwt-jackson</artifactId>
            <version>${jjwt.version}</version>
            <scope>runtime</scope>
        </dependency>
        <dependency>
            <groupId>org.projectlombok</groupId>
            <artifactId>lombok</artifactId>
            <optional>true</optional>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>
""", base=BACK)

DTOS = {
    "LoginRequest": """
@Data
public class LoginRequest {
    @NotBlank(message = "手机号不能为空")
    @Pattern(regexp = "^1\\\\d{10}$", message = "手机号格式不正确")
    private String phone;
    @NotBlank(message = "密码不能为空")
    private String password;
}
""",
    "SmsLoginRequest": """
@Data
public class SmsLoginRequest {
    @NotBlank(message = "手机号不能为空")
    @Pattern(regexp = "^1\\\\d{10}$", message = "手机号格式不正确")
    private String phone;
    @NotBlank(message = "验证码不能为空")
    @Pattern(regexp = "^\\\\d{6}$", message = "验证码为 6 位数字")
    private String code;
}
""",
    "RegisterRequest": """
@Data
public class RegisterRequest {
    @NotBlank(message = "手机号不能为空")
    @Pattern(regexp = "^1\\\\d{10}$", message = "手机号格式不正确")
    private String phone;
    @NotBlank(message = "密码不能为空")
    private String password;
    @NotBlank(message = "姓名不能为空")
    private String name;
}
""",
    "SignAddRequest": """
@Data
public class SignAddRequest {
    @NotBlank(message = "体征类型不能为空")
    private String signType;
    @NotNull(message = "测量值不能为空")
    private BigDecimal value;
    private BigDecimal value2;
    private LocalDateTime measureTime;
}
""",
    "DeviceUpdateRequest": """
@Data
public class DeviceUpdateRequest {
    private String status;
    private Integer battery;
}
""",
    "ProfileUpdateRequest": """
@Data
public class ProfileUpdateRequest {
    private String name;
    @Pattern(regexp = "^1\\\\d{10}$", message = "手机号格式不正确")
    private String phone;
    private String email;
    private String gender;
    private LocalDate birthDate;
    private String address;
}
""",
    "PreferenceRequest": """
@Data
public class PreferenceRequest {
    private Boolean reportNotify;
    private Boolean alertNotify;
    private Boolean planNotify;
    private Boolean achievementNotify;
}
""",
    "ThemeRequest": """
@Data
public class ThemeRequest {
    @NotBlank(message = "主题不能为空")
    private String theme;
}
""",
    "JoinPlanRequest": """
@Data
public class JoinPlanRequest {
    private Long libId;
    private String planName;
    private String tag;
    private String description;
    private LocalDate startDate;
    private LocalDate endDate;
}
""",
    "PlanStatusRequest": """
@Data
public class PlanStatusRequest {
    @NotBlank(message = "状态不能为空")
    private String status;
}
""",
    "ArchiveRequest": """
@Data
public class ArchiveRequest {
    @NotNull(message = "归档标记不能为空")
    private Integer archived;
}
""",
}

for name, body in DTOS.items():
    w("dto/%s.java" % name, """
package com.neusoft.healthmanager.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;
import javax.validation.constraints.Pattern;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

""" + body)

# LoginVO 放 vo 包
w("vo/LoginVO.java", """
package com.neusoft.healthmanager.vo;

import lombok.Data;

@Data
public class LoginVO {
    private String token;
    private Long userId;
    private String name;
    private String role;
}
""")

print("DONE part2")
