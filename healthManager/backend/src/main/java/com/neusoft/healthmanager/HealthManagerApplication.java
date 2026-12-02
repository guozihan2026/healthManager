package com.neusoft.healthmanager;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@MapperScan({"com.neusoft.healthmanager.mapper", "com.neusoft.healthmanager.lab.mapper"})
@EnableScheduling
public class HealthManagerApplication {
    public static void main(String[] args) {
        SpringApplication.run(HealthManagerApplication.class, args);
    }
}
