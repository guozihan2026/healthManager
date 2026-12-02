package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;
@Data
@TableName("health_report")
public class HealthReport {
    @TableId(type = IdType.AUTO)
    private Long reportId;
    private Long userId;
    private String reportType;
    private String title;
    private LocalDate reportDate;
    private String status;
    private Integer score;
    private String fileUrl;
    private Integer isArchived;
    private LocalDateTime createTime;
}
