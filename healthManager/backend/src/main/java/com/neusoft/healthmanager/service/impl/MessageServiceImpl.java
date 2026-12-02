package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.common.RedisKeys;
import com.neusoft.healthmanager.entity.Message;
import com.neusoft.healthmanager.mapper.MessageMapper;
import com.neusoft.healthmanager.service.MessageService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.concurrent.TimeUnit;

@Service
@RequiredArgsConstructor
public class MessageServiceImpl implements MessageService {

    private final MessageMapper messageMapper;
    private final StringRedisTemplate redisTemplate;

    @Override
    public List<Message> list(Long userId, String type, Integer read) {
        LambdaQueryWrapper<Message> wrapper = new LambdaQueryWrapper<Message>()
                .eq(Message::getUserId, userId);
        if (type != null && !type.isEmpty() && !"全部".equals(type)) {
            wrapper.eq(Message::getMsgType, type);
        }
        if (read != null) {
            wrapper.eq(Message::getIsRead, read);
        }
        return messageMapper.selectList(wrapper.orderByDesc(Message::getCreateTime));
    }

    @Override
    public long unreadCount(Long userId) {
        // 顶栏角标 60 秒缓存
        String key = String.format(RedisKeys.UNREAD, userId);
        String cached = redisTemplate.opsForValue().get(key);
        if (cached != null) {
            return Long.parseLong(cached);
        }
        Long count = messageMapper.selectCount(new LambdaQueryWrapper<Message>()
                .eq(Message::getUserId, userId)
                .eq(Message::getIsRead, 0));
        long n = count == null ? 0 : count;
        redisTemplate.opsForValue().set(key, String.valueOf(n), 60, TimeUnit.SECONDS);
        return n;
    }

    @Override
    public void markRead(Long userId, Long msgId) {
        Message msg = messageMapper.selectById(msgId);
        if (msg == null || !msg.getUserId().equals(userId)) {
            throw new BusinessException(404, "消息不存在");
        }
        if (msg.getIsRead() == null || msg.getIsRead() == 0) {
            Message upd = new Message();
            upd.setMsgId(msgId);
            upd.setIsRead(1);
            messageMapper.updateById(upd);
            redisTemplate.delete(String.format(RedisKeys.UNREAD, userId));
        }
    }

    @Override
    public void readAll(Long userId) {
        messageMapper.update(null, new LambdaUpdateWrapper<Message>()
                .eq(Message::getUserId, userId)
                .eq(Message::getIsRead, 0)
                .set(Message::getIsRead, 1));
        redisTemplate.delete(String.format(RedisKeys.UNREAD, userId));
    }

    @Override
    public void push(Long userId, String title, String content, String msgType,
                     String icon, String color, String bg) {
        Message m = new Message();
        m.setUserId(userId);
        m.setTitle(title);
        m.setContent(content);
        m.setMsgType(msgType);
        m.setIcon(icon);
        m.setColor(color);
        m.setBg(bg);
        m.setIsRead(0);
        messageMapper.insert(m);
        redisTemplate.delete(String.format(RedisKeys.UNREAD, userId));
    }
}
