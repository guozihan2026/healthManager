package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;
@Data
@TableName("intervention_plan")
public class InterventionPlan {
    @TableId(type = IdType.AUTO)
    private Long planId;
    private Long userId;
    private Long sourceLibId;
    private String planName;
    private String tag;
    private String description;
    private LocalDate startDate;
    private LocalDate endDate;
    private Integer progress;
    private String status;
    private LocalDateTime createTime;
}
