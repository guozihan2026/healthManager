package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;
@Data
@TableName("sign_record")
public class SignRecord {
    @TableId(type = IdType.AUTO)
    private Long recordId;
    private Long userId;
    private String signType;
    private BigDecimal value;
    private BigDecimal value2;
    private String unit;
    private LocalDateTime measureTime;
    private String source;
    private Long deviceId;
    private LocalDateTime createTime;
}
