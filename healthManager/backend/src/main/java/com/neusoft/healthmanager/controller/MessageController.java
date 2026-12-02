package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.entity.Message;
import com.neusoft.healthmanager.service.MessageService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/messages")
@RequiredArgsConstructor
public class MessageController {

    private final MessageService messageService;

    @GetMapping
    public Result<List<Message>> list(@RequestParam(required = false) String type,
                                      @RequestParam(required = false) Integer read) {
        return Result.ok(messageService.list(SecurityUtils.getCurrentUserId(), type, read));
    }

    @GetMapping("/unread-count")
    public Result<Long> unreadCount() {
        return Result.ok(messageService.unreadCount(SecurityUtils.getCurrentUserId()));
    }

    @PutMapping("/{id}/read")
    public Result<Void> markRead(@PathVariable Long id) {
        messageService.markRead(SecurityUtils.getCurrentUserId(), id);
        return Result.ok();
    }

    @PutMapping("/read-all")
    public Result<Void> readAll() {
        messageService.readAll(SecurityUtils.getCurrentUserId());
        return Result.ok();
    }
}
