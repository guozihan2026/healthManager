package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;
@Data
@TableName("punch_record")
public class PunchRecord {
    @TableId(type = IdType.AUTO)
    private Long punchId;
    private Long userId;
    private LocalDate punchDate;
    private LocalDateTime createTime;
}
