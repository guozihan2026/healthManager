package com.neusoft.healthmanager.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;
@Data
@TableName("message")
public class Message {
    @TableId(type = IdType.AUTO)
    private Long msgId;
    private Long userId;
    private String title;
    private String content;
    private String msgType;
    private String icon;
    private String color;
    private String bg;
    private Integer isRead;
    private LocalDateTime createTime;
}
