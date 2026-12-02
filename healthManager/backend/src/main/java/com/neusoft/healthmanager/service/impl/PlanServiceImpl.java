package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.dto.JoinPlanRequest;
import com.neusoft.healthmanager.dto.PlanStatusRequest;
import com.neusoft.healthmanager.entity.*;
import com.neusoft.healthmanager.mapper.AchievementMapper;
import com.neusoft.healthmanager.mapper.InterventionPlanMapper;
import com.neusoft.healthmanager.mapper.PlanLibraryMapper;
import com.neusoft.healthmanager.mapper.PlanTaskMapper;
import com.neusoft.healthmanager.mapper.SignRecordMapper;
import com.neusoft.healthmanager.service.MessageService;
import com.neusoft.healthmanager.service.PlanService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class PlanServiceImpl implements PlanService {

    private final InterventionPlanMapper planMapper;
    private final PlanTaskMapper taskMapper;
    private final PlanLibraryMapper libMapper;
    private final SignRecordMapper signRecordMapper;
    private final AchievementMapper achievementMapper;
    private final MessageService messageService;

    /** 加入模板时初始化的默认任务集（模板任务配置存于后端常量，见详细设计 6.2.3） */
    private static final List<String> DEFAULT_TASKS = Arrays.asList(
            "每日低盐低脂饮食，控油控糖",
            "每日 30 分钟有氧运动（快走/慢跑）",
            "每日 22:30 前入睡，保证 7 小时睡眠",
            "每日按时测量体征并记录");

    private static final DateTimeFormatter MD = DateTimeFormatter.ofPattern("MM/dd");

    @Override
    public List<Map<String, Object>> mine(Long userId) {
        List<InterventionPlan> plans = planMapper.selectList(new LambdaQueryWrapper<InterventionPlan>()
                .eq(InterventionPlan::getUserId, userId)
                .orderByDesc(InterventionPlan::getCreateTime));
        List<Map<String, Object>> result = new ArrayList<>();
        for (InterventionPlan plan : plans) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("planId", plan.getPlanId());
            m.put("planName", plan.getPlanName());
            m.put("tag", plan.getTag());
            m.put("description", plan.getDescription());
            m.put("startDate", plan.getStartDate().toString());
            m.put("endDate", plan.getEndDate().toString());
            m.put("progress", plan.getProgress());
            m.put("status", plan.getStatus());
            m.put("tasks", taskMapper.selectList(new LambdaQueryWrapper<PlanTask>()
                    .eq(PlanTask::getPlanId, plan.getPlanId())
                    .orderByAsc(PlanTask::getSort)));
            result.add(m);
        }
        return result;
    }

    @Override
    @Transactional
    public void joinPlan(Long userId, JoinPlanRequest req) {
        InterventionPlan plan = new InterventionPlan();
        plan.setUserId(userId);
        LocalDate today = LocalDate.now();
        if (req.getLibId() != null) {
            PlanLibrary lib = libMapper.selectById(req.getLibId());
            if (lib == null) {
                throw new BusinessException(404, "计划模板不存在");
            }
            // 幂等：同一模板同时只允许一个「进行中」计划，避免重复点击生成重复计划
            Long running = planMapper.selectCount(new LambdaQueryWrapper<InterventionPlan>()
                    .eq(InterventionPlan::getUserId, userId)
                    .eq(InterventionPlan::getSourceLibId, lib.getLibId())
                    .eq(InterventionPlan::getStatus, "进行中"));
            if (running != null && running > 0) {
                throw new BusinessException("该计划已在执行中，请勿重复加入");
            }
            plan.setSourceLibId(lib.getLibId());
            plan.setPlanName(lib.getPlanName());
            plan.setDescription(lib.getDescription());
            plan.setTag(firstTag(lib.getTags()));
        } else {
            if (req.getPlanName() == null || req.getPlanName().isEmpty()) {
                throw new BusinessException("自定义计划必须填写计划名称");
            }
            plan.setPlanName(req.getPlanName());
            plan.setTag(req.getTag());
            plan.setDescription(req.getDescription());
        }
        plan.setStartDate(req.getStartDate() == null ? today : req.getStartDate());
        plan.setEndDate(req.getEndDate() == null ? today.plusDays(30) : req.getEndDate());
        plan.setProgress(0);
        plan.setStatus("进行中");
        planMapper.insert(plan);

        int sort = 0;
        for (String text : DEFAULT_TASKS) {
            PlanTask task = new PlanTask();
            task.setPlanId(plan.getPlanId());
            task.setTaskText(text);
            task.setFrequency("每日");
            task.setIsDone(0);
            task.setSort(sort++);
            taskMapper.insert(task);
        }
    }

    private String firstTag(String tags) {
        if (tags == null || tags.isEmpty()) return "健康干预";
        return tags.split(",")[0];
    }

    @Override
    public List<PlanTask> tasks(Long userId, Long planId) {
        checkOwner(userId, planId);
        return taskMapper.selectList(new LambdaQueryWrapper<PlanTask>()
                .eq(PlanTask::getPlanId, planId).orderByAsc(PlanTask::getSort));
    }

    @Override
    @Transactional
    public void toggleTask(Long userId, Long taskId) {
        PlanTask task = taskMapper.selectById(taskId);
        if (task == null) {
            throw new BusinessException(404, "任务不存在");
        }
        InterventionPlan plan = checkOwner(userId, task.getPlanId());
        task.setIsDone(task.getIsDone() != null && task.getIsDone() == 1 ? 0 : 1);
        taskMapper.updateById(task);

        // 进度重算：progress = 已完成任务数 / 总任务数 * 100
        List<PlanTask> all = taskMapper.selectList(new LambdaQueryWrapper<PlanTask>()
                .eq(PlanTask::getPlanId, plan.getPlanId()));
        long done = all.stream().filter(t -> t.getIsDone() != null && t.getIsDone() == 1).count();
        int progress = all.isEmpty() ? 0 : (int) Math.round(100.0 * done / all.size());
        plan.setProgress(progress);
        boolean finished = done == all.size() && !all.isEmpty();
        if (finished) {
            plan.setStatus("已完成");
        }
        planMapper.updateById(plan);

        if (finished) {
            messageService.push(userId, "计划完成",
                    "恭喜您完成干预计划「" + plan.getPlanName() + "」，继续保持！",
                    "成就", "check-circle", "#52c41a", "#eef9ec");
            Long exists = achievementMapper.selectCount(new LambdaQueryWrapper<Achievement>()
                    .eq(Achievement::getUserId, userId)
                    .eq(Achievement::getTitle, "计划达人"));
            if (exists == null || exists == 0) {
                Achievement a = new Achievement();
                a.setUserId(userId);
                a.setTitle("计划达人");
                a.setDescription("完成一个完整干预计划，健康管理小能手！");
                a.setIcon("award");
                achievementMapper.insert(a);
            }
        }
    }

    @Override
    public void updateStatus(Long userId, Long planId, PlanStatusRequest req) {
        InterventionPlan plan = checkOwner(userId, planId);
        if (!Arrays.asList("进行中", "已完成", "已停止").contains(req.getStatus())) {
            throw new BusinessException("计划状态仅支持：进行中/已完成/已停止");
        }
        plan.setStatus(req.getStatus());
        planMapper.updateById(plan);
    }

    /** 干预成效：start_date 前 7 天收缩压均值 A 与计划期内均值 B，返回 A - B（见 4.2 M06） */
    @Override
    public Map<String, Object> effect(Long userId, Long planId) {
        InterventionPlan plan = checkOwner(userId, planId);
        Map<String, Object> result = new LinkedHashMap<>();
        LocalDate start = plan.getStartDate();
        LocalDate today = LocalDate.now();
        LocalDate end = plan.getEndDate().isAfter(today) ? today : plan.getEndDate();

        List<SignRecord> before = bpSys(userId, start.minusDays(7), start.minusDays(1));
        List<SignRecord> during = end.isBefore(start) ? Collections.emptyList()
                : bpSys(userId, start, end);

        if (before.size() < 3 || during.size() < 3) {
            result.put("evaluable", false);
            result.put("message", "数据不足，暂无法评估");
            return result;
        }
        BigDecimal a = meanOf(before);
        BigDecimal b = meanOf(during);
        result.put("evaluable", true);
        result.put("beforeAvg", a);
        result.put("duringAvg", b);
        result.put("diff", a.subtract(b));
        result.put("dates", during.stream()
                .map(r -> r.getMeasureTime().toLocalDate().format(MD)).collect(Collectors.toList()));
        result.put("values", during.stream().map(SignRecord::getValue).collect(Collectors.toList()));
        return result;
    }

    @Override
    public List<PlanLibrary> library() {
        return libMapper.selectList(new LambdaQueryWrapper<PlanLibrary>()
                .orderByAsc(PlanLibrary::getLibId));
    }

    private InterventionPlan checkOwner(Long userId, Long planId) {
        InterventionPlan plan = planMapper.selectById(planId);
        if (plan == null || !plan.getUserId().equals(userId)) {
            throw new BusinessException(404, "计划不存在");
        }
        return plan;
    }

    private List<SignRecord> bpSys(Long userId, LocalDate start, LocalDate end) {
        return signRecordMapper.selectList(new LambdaQueryWrapper<SignRecord>()
                .eq(SignRecord::getUserId, userId)
                .eq(SignRecord::getSignType, "bp")
                .ge(SignRecord::getMeasureTime, start.atStartOfDay())
                .lt(SignRecord::getMeasureTime, end.plusDays(1).atStartOfDay())
                .orderByAsc(SignRecord::getMeasureTime));
    }

    private BigDecimal meanOf(List<SignRecord> records) {
        BigDecimal sum = records.stream().map(SignRecord::getValue).reduce(BigDecimal.ZERO, BigDecimal::add);
        return sum.divide(new BigDecimal(records.size()), 1, RoundingMode.HALF_UP);
    }
}
