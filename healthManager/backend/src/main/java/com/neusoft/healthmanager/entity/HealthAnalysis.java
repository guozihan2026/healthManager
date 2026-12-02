package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;
@Data
@TableName("health_analysis")
public class HealthAnalysis {
    @TableId(type = IdType.AUTO)
    private Long analysisId;
    private Long userId;
    private String analysisType;
    private LocalDate analysisDate;
    private String content;
    private String conclusion;
    private LocalDateTime createTime;
}
