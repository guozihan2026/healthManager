package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;
@Data
@TableName("plan_library")
public class PlanLibrary {
    @TableId(type = IdType.AUTO)
    private Long libId;
    private String planName;
    private String description;
    private String tags;
    private LocalDateTime createTime;
}
