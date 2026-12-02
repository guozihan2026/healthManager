package com.neusoft.healthmanager.task;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.neusoft.healthmanager.entity.InterventionPlan;
import com.neusoft.healthmanager.mapper.InterventionPlanMapper;
import com.neusoft.healthmanager.service.MessageService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.List;

/** 每日 20:00 计划任务提醒（见详细设计 6.2.5） */
@Slf4j
@Component
@RequiredArgsConstructor
public class DailyRemindTask {

    private final InterventionPlanMapper planMapper;
    private final MessageService messageService;

    @Scheduled(cron = "0 0 20 * * ?")
    public void remind() {
        List<InterventionPlan> plans = planMapper.selectList(new LambdaQueryWrapper<InterventionPlan>()
                .eq(InterventionPlan::getStatus, "进行中"));
        for (InterventionPlan plan : plans) {
            try {
                messageService.push(plan.getUserId(), "计划任务提醒",
                        "今日任务：「" + plan.getPlanName() + "」还有未完成项，请记得完成打卡。",
                        "提醒", "clipboard-list", "#fa8c16", "#fff3e0");
            } catch (Exception e) {
                log.error("发送计划提醒失败 planId={}", plan.getPlanId(), e);
            }
        }
        log.info("每日计划提醒完成，共 {} 条", plans.size());
    }
}
