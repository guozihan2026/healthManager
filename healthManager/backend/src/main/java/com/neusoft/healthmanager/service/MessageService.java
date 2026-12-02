package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.entity.Message;

import java.util.List;

public interface MessageService {
    List<Message> list(Long userId, String type, Integer read);
    long unreadCount(Long userId);
    void markRead(Long userId, Long msgId);
    void readAll(Long userId);
    void push(Long userId, String title, String content, String msgType,
              String icon, String color, String bg);
}
