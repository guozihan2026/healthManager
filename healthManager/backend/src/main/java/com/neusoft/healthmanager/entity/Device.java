package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;
@Data
@TableName("device")
public class Device {
    @TableId(type = IdType.AUTO)
    private Long deviceId;
    private Long userId;
    private String deviceName;
    private String deviceType;
    private String status;
    private Integer battery;
    private LocalDateTime bindTime;
}
