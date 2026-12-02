package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;
@Data
@TableName("achievement")
public class Achievement {
    @TableId(type = IdType.AUTO)
    private Long achievementId;
    private Long userId;
    private String title;
    private String description;
    private String icon;
    private LocalDateTime unlockTime;
}
