package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;
@Data
@TableName("plan_task")
public class PlanTask {
    @TableId(type = IdType.AUTO)
    private Long taskId;
    private Long planId;
    private String taskText;
    private String frequency;
    private Integer isDone;
    private Integer sort;
    private LocalDateTime createTime;
}
