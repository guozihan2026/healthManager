# -*- coding: utf-8 -*-
"""生成 AnalysisService / PlanService / UserService + 全部 Controller"""
import os

ROOT = r"D:\healthManager\backend\src\main\java\com\neusoft\healthmanager"

def w(path, content):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.strip() + "\n")
    print("W", path)

# ================= AnalysisService =================
w("service/AnalysisService.java", """
package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.entity.RiskAssessment;

import java.util.List;
import java.util.Map;

public interface AnalysisService {
    Map<String, Object> bpTrend(Long userId);
    Map<String, Object> diabetesRisk(Long userId);
    List<RiskAssessment> risks(Long userId);
    Map<String, Object> portrait(Long userId);
    void refresh(Long userId);
}
""")

w("service/impl/AnalysisServiceImpl.java", """
package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.entity.HealthAnalysis;
import com.neusoft.healthmanager.entity.HealthReport;
import com.neusoft.healthmanager.entity.RiskAssessment;
import com.neusoft.healthmanager.entity.SignRecord;
import com.neusoft.healthmanager.mapper.HealthAnalysisMapper;
import com.neusoft.healthmanager.mapper.HealthReportMapper;
import com.neusoft.healthmanager.mapper.RiskAssessmentMapper;
import com.neusoft.healthmanager.mapper.SignRecordMapper;
import com.neusoft.healthmanager.service.AnalysisService;
import com.neusoft.healthmanager.service.MessageService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
public class AnalysisServiceImpl implements AnalysisService {

    private final SignRecordMapper signRecordMapper;
    private final RiskAssessmentMapper riskMapper;
    private final HealthAnalysisMapper analysisMapper;
    private final HealthReportMapper reportMapper;
    private final MessageService messageService;
    private final ObjectMapper objectMapper;

    private static final DateTimeFormatter MD = DateTimeFormatter.ofPattern("MM/dd");
    private static final List<String> DISEASES = Arrays.asList("高血压", "糖尿病", "高血脂", "冠心病");

    @Override
    public Map<String, Object> bpTrend(Long userId) {
        LocalDate start = LocalDate.now().minusDays(6);
        List<SignRecord> records = listRange(userId, "bp", start, LocalDate.now());
        Map<LocalDate, SignRecord> byDay = new TreeMap<>();
        for (SignRecord r : records) {
            byDay.merge(r.getMeasureTime().toLocalDate(), r,
                    (a, b) -> a.getMeasureTime().isBefore(b.getMeasureTime()) ? b : a);
        }
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("dates", byDay.keySet().stream().map(d -> d.format(MD)).collect(Collectors.toList()));
        result.put("sys", byDay.values().stream().map(SignRecord::getValue).collect(Collectors.toList()));
        result.put("dia", byDay.values().stream().map(SignRecord::getValue2).collect(Collectors.toList()));
        return result;
    }

    @Override
    public Map<String, Object> diabetesRisk(Long userId) {
        List<RiskAssessment> list = riskMapper.selectList(new LambdaQueryWrapper<RiskAssessment>()
                .eq(RiskAssessment::getUserId, userId)
                .eq(RiskAssessment::getDisease, "糖尿病")
                .orderByDesc(RiskAssessment::getAssessDate)
                .last("LIMIT 2"));
        if (list.isEmpty()) {
            throw new BusinessException(404, "暂无评估数据，请先触发健康分析");
        }
        RiskAssessment latest = list.get(0);
        Integer delta = null;
        if (list.size() > 1 && list.get(1).getScore() != null) {
            delta = latest.getScore() - list.get(1).getScore();
        }
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("score", latest.getScore());
        result.put("riskLevel", latest.getRiskLevel());
        result.put("delta", delta);
        result.put("advice", latest.getAdvice());
        result.put("assessDate", latest.getAssessDate().toString());
        return result;
    }

    @Override
    public List<RiskAssessment> risks(Long userId) {
        List<RiskAssessment> all = riskMapper.selectList(new LambdaQueryWrapper<RiskAssessment>()
                .eq(RiskAssessment::getUserId, userId)
                .orderByDesc(RiskAssessment::getAssessDate));
        Map<String, RiskAssessment> latest = new LinkedHashMap<>();
        for (String disease : DISEASES) {
            all.stream().filter(r -> disease.equals(r.getDisease())).findFirst()
                    .ifPresent(r -> latest.put(disease, r));
        }
        return new ArrayList<>(latest.values());
    }

    @Override
    public Map<String, Object> portrait(Long userId) {
        HealthAnalysis latest = analysisMapper.selectOne(new LambdaQueryWrapper<HealthAnalysis>()
                .eq(HealthAnalysis::getUserId, userId)
                .eq(HealthAnalysis::getAnalysisType, "portrait")
                .orderByDesc(HealthAnalysis::getAnalysisDate)
                .last("LIMIT 1"));
        Map<String, Object> result = new LinkedHashMap<>();
        if (latest == null || latest.getContent() == null) {
            throw new BusinessException(404, "暂无健康画像，请先触发健康分析");
        }
        try {
            result.put("scores", objectMapper.readValue(latest.getContent(), Map.class));
        } catch (Exception e) {
            throw new BusinessException(500, "画像数据解析失败");
        }
        result.put("conclusion", latest.getConclusion());
        result.put("analysisDate", latest.getAnalysisDate().toString());
        return result;
    }

    @Override
    public void refresh(Long userId) {
        LocalDate today = LocalDate.now();
        LocalDate start30 = today.minusDays(29);
        BigDecimal sysMean = mean(userId, "bp", start30, today);
        BigDecimal diaMean = meanValue2(userId, "bp", start30, today);
        BigDecimal gluMean = mean(userId, "glucose", start30, today);
        BigDecimal heartMean = mean(userId, "heart", start30, today);
        BigDecimal sleepMean = mean(userId, "sleep", start30, today);
        BigDecimal stepsMean = mean(userId, "steps", start30, today);

        // ---- 慢病风险评估（打分规则见详细设计 6.2.2）----
        saveRisk(userId, "高血压", scoreBp(sysMean), today,
                "建议低盐饮食、规律作息，定期监测血压。");
        saveRisk(userId, "糖尿病", scoreGlucose(gluMean), today,
                "建议控制主食与糖分摄入，餐后适量运动。");
        saveRisk(userId, "高血脂", scoreLipid(userId), today,
                "建议少油少脂，多吃膳食纤维，定期复查血脂。");
        saveRisk(userId, "冠心病", scoreCoronary(sysMean, heartMean), today,
                "建议保持适度运动，避免熬夜与情绪波动。");

        // ---- 健康画像（六维评分）----
        Map<String, Object> portrait = new LinkedHashMap<>();
        portrait.put("bp", dim(sysMean, 110, 25));
        portrait.put("glucose", dim(gluMean, new BigDecimal("5.5"), new BigDecimal("2.5")));
        portrait.put("heart", dim(heartMean, new BigDecimal("75"), new BigDecimal("25")));
        portrait.put("sleep", dim(sleepMean, new BigDecimal("8"), new BigDecimal("4")));
        portrait.put("sport", stepsMean == null ? 60 : Math.min(100, stepsMean
                .divide(new BigDecimal("60"), 2, RoundingMode.HALF_UP).intValue()));
        portrait.put("diet", 78); // 饮食无直接体征来源，取基线分

        String conclusion = buildConclusion(sysMean, diaMean, gluMean, heartMean);

        HealthAnalysis pa = new HealthAnalysis();
        pa.setUserId(userId);
        pa.setAnalysisType("portrait");
        pa.setAnalysisDate(today);
        pa.setContent(toJson(portrait));
        pa.setConclusion(conclusion);
        analysisMapper.insert(pa);

        // ---- 趋势分析记录 ----
        Map<String, Object> trend = new LinkedHashMap<>();
        trend.put("heart", daily(userId, "heart", start30));
        trend.put("bp", daily(userId, "bp", start30));
        trend.put("glucose", daily(userId, "glucose", start30));
        HealthAnalysis ta = new HealthAnalysis();
        ta.setUserId(userId);
        ta.setAnalysisType("trend");
        ta.setAnalysisDate(today);
        ta.setContent(toJson(trend));
        ta.setConclusion("近 30 天体征趋势已更新");
        analysisMapper.insert(ta);

        messageService.push(userId, "健康评估已更新",
                "您的健康评估已生成，慢病风险与健康画像已刷新，点击查看详情。",
                "报告", "file-text", "#1668ed", "#e8f0fd");
    }

    private int scoreBp(BigDecimal sysMean) {
        if (sysMean == null) return 25;
        double v = sysMean.doubleValue();
        if (v < 120) return clamp(10 + (int) ((v - 90) * 0.33), 10, 20);
        if (v < 140) return clamp(30 + (int) ((v - 120) * 0.75), 30, 45);
        return clamp(60 + (int) (v - 140), 60, 90);
    }

    private int scoreGlucose(BigDecimal gluMean) {
        if (gluMean == null) return 20;
        double v = gluMean.doubleValue();
        if (v < 6.1) return clamp(10 + (int) ((v - 3.9) * 5), 10, 20);
        if (v <= 7.0) return clamp(35 + (int) ((v - 6.1) * 15), 35, 50);
        return clamp(65 + (int) ((v - 7.0) * 4), 65, 90);
    }

    /** 高血脂：依据最新体检报告结论映射（异常→较高风险） */
    private int scoreLipid(Long userId) {
        HealthReport report = reportMapper.selectOne(new LambdaQueryWrapper<HealthReport>()
                .eq(HealthReport::getUserId, userId)
                .eq(HealthReport::getReportType, "体检报告")
                .orderByDesc(HealthReport::getReportDate)
                .last("LIMIT 1"));
        if (report == null) return 20;
        return "异常".equals(report.getStatus()) ? 65 : 22;
    }

    /** 冠心病：血压与心率综合加权 */
    private int scoreCoronary(BigDecimal sysMean, BigDecimal heartMean) {
        int score = 18;
        if (sysMean != null) score += Math.max(0, sysMean.intValue() - 120) / 2;
        if (heartMean != null) score += Math.max(0, heartMean.intValue() - 80) / 2;
        return clamp(score, 15, 85);
    }

    private void saveRisk(Long userId, String disease, int score, LocalDate date, String advice) {
        RiskAssessment r = new RiskAssessment();
        r.setUserId(userId);
        r.setDisease(disease);
        r.setScore(score);
        r.setRiskLevel(level(score));
        r.setAdvice(advice);
        r.setAssessDate(date);
        riskMapper.insert(r);
    }

    private String level(int score) {
        if (score < 30) return "低风险";
        if (score < 70) return "中风险";
        return "高风险";
    }

    private String buildConclusion(BigDecimal sysMean, BigDecimal diaMean, BigDecimal gluMean, BigDecimal heartMean) {
        StringBuilder sb = new StringBuilder("综合分析：");
        if (sysMean != null) {
            sb.append("近 30 天平均血压 ").append(sysMean.stripTrailingZeros().toPlainString()).append("/");
            if (diaMean != null) sb.append(diaMean.stripTrailingZeros().toPlainString());
            sb.append(" mmHg，");
        }
        if (gluMean != null) {
            sb.append("平均血糖 ").append(gluMean.stripTrailingZeros().toPlainString()).append(" mmol/L，");
        }
        if (heartMean != null) {
            sb.append("平均心率 ").append(heartMean.stripTrailingZeros().toPlainString()).append(" 次/分。");
        }
        sb.append("整体状态平稳，建议继续保持规律作息与适度运动，按时完成干预计划任务。");
        return sb.toString();
    }

    private int dim(BigDecimal mean, Number target, Number tolerance) {
        if (mean == null) return 70;
        double diff = Math.abs(mean.doubleValue() - target.doubleValue());
        return clamp(100 - (int) (diff / tolerance.doubleValue() * 20), 40, 100);
    }

    private BigDecimal mean(Long userId, String type, LocalDate start, LocalDate end) {
        List<BigDecimal> values = listRange(userId, type, start, end).stream()
                .map(SignRecord::getValue).collect(Collectors.toList());
        if (values.isEmpty()) return null;
        return avg(values);
    }

    private BigDecimal meanValue2(Long userId, String type, LocalDate start, LocalDate end) {
        List<BigDecimal> values = listRange(userId, type, start, end).stream()
                .map(SignRecord::getValue2).filter(Objects::nonNull).collect(Collectors.toList());
        if (values.isEmpty()) return null;
        return avg(values);
    }

    private BigDecimal avg(List<BigDecimal> values) {
        return values.stream().reduce(BigDecimal.ZERO, BigDecimal::add)
                .divide(new BigDecimal(values.size()), 1, RoundingMode.HALF_UP);
    }

    private List<BigDecimal> daily(Long userId, String type, LocalDate start) {
        return listRange(userId, type, start, LocalDate.now()).stream()
                .map(SignRecord::getValue).collect(Collectors.toList());
    }

    private List<SignRecord> listRange(Long userId, String type, LocalDate start, LocalDate end) {
        return signRecordMapper.selectList(new LambdaQueryWrapper<SignRecord>()
                .eq(SignRecord::getUserId, userId)
                .eq(SignRecord::getSignType, type)
                .ge(SignRecord::getMeasureTime, start.atStartOfDay())
                .lt(SignRecord::getMeasureTime, end.plusDays(1).atStartOfDay()));
    }

    private int clamp(int v, int min, int max) {
        return Math.max(min, Math.min(max, v));
    }

    private String toJson(Object obj) {
        try {
            return objectMapper.writeValueAsString(obj);
        } catch (Exception e) {
            log.error("JSON 序列化失败", e);
            return "{}";
        }
    }
}
""")

# ================= PlanService =================
w("service/PlanService.java", """
package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.dto.JoinPlanRequest;
import com.neusoft.healthmanager.dto.PlanStatusRequest;
import com.neusoft.healthmanager.entity.InterventionPlan;
import com.neusoft.healthmanager.entity.PlanLibrary;
import com.neusoft.healthmanager.entity.PlanTask;

import java.util.List;
import java.util.Map;

public interface PlanService {
    List<Map<String, Object>> mine(Long userId);
    void joinPlan(Long userId, JoinPlanRequest req);
    List<PlanTask> tasks(Long userId, Long planId);
    void toggleTask(Long userId, Long taskId);
    void updateStatus(Long userId, Long planId, PlanStatusRequest req);
    Map<String, Object> effect(Long userId, Long planId);
    List<PlanLibrary> library();
}
""")

w("service/impl/PlanServiceImpl.java", """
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
""")

# ================= UserService =================
w("service/UserService.java", """
package com.neusoft.healthmanager.service;

import com.neusoft.healthmanager.dto.PreferenceRequest;
import com.neusoft.healthmanager.dto.ProfileUpdateRequest;
import com.neusoft.healthmanager.entity.Achievement;
import com.neusoft.healthmanager.entity.SysUser;

import java.util.List;
import java.util.Map;

public interface UserService {
    SysUser profile(Long userId);
    void updateProfile(Long userId, ProfileUpdateRequest req);
    Map<String, Object> preferences(Long userId);
    Map<String, Object> savePreferences(Long userId, PreferenceRequest req);
    void saveTheme(Long userId, String theme);
    List<Achievement> achievements(Long userId);
}
""")

w("service/impl/UserServiceImpl.java", """
package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.common.RedisKeys;
import com.neusoft.healthmanager.dto.PreferenceRequest;
import com.neusoft.healthmanager.dto.ProfileUpdateRequest;
import com.neusoft.healthmanager.entity.Achievement;
import com.neusoft.healthmanager.entity.SysUser;
import com.neusoft.healthmanager.mapper.AchievementMapper;
import com.neusoft.healthmanager.mapper.SysUserMapper;
import com.neusoft.healthmanager.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class UserServiceImpl implements UserService {

    private final SysUserMapper userMapper;
    private final AchievementMapper achievementMapper;
    private final StringRedisTemplate redisTemplate;
    private final ObjectMapper objectMapper;
    private final PasswordEncoder passwordEncoder;

    @Override
    public SysUser profile(Long userId) {
        SysUser user = userMapper.selectById(userId);
        if (user == null) {
            throw new BusinessException(404, "用户不存在");
        }
        user.setPassword(null); // 不外泄
        return user;
    }

    @Override
    public void updateProfile(Long userId, ProfileUpdateRequest req) {
        SysUser user = userMapper.selectById(userId);
        if (user == null) {
            throw new BusinessException(404, "用户不存在");
        }
        if (req.getPhone() != null && !req.getPhone().equals(user.getPhone())) {
            Long count = userMapper.selectCount(new LambdaQueryWrapper<SysUser>()
                    .eq(SysUser::getPhone, req.getPhone()));
            if (count != null && count > 0) {
                throw new BusinessException("该手机号已被其他账号使用");
            }
            user.setPhone(req.getPhone());
        }
        if (req.getName() != null) user.setName(req.getName());
        if (req.getEmail() != null) user.setEmail(req.getEmail());
        if (req.getGender() != null) {
            if (!Arrays.asList("男", "女").contains(req.getGender())) {
                throw new BusinessException("性别仅支持：男/女");
            }
            user.setGender(req.getGender());
        }
        if (req.getBirthDate() != null) user.setBirthDate(req.getBirthDate());
        if (req.getAddress() != null) user.setAddress(req.getAddress());
        userMapper.updateById(user);
    }

    /** 通知偏好：无对应表结构，存 Redis JSON（pref:{userId}，无 TTL） */
    @Override
    public Map<String, Object> preferences(Long userId) {
        Map<String, Object> pref = readPref(userId);
        pref.remove("theme");
        return pref;
    }

    @Override
    public Map<String, Object> savePreferences(Long userId, PreferenceRequest req) {
        Map<String, Object> pref = readPref(userId);
        if (req.getReportNotify() != null) pref.put("reportNotify", req.getReportNotify());
        if (req.getAlertNotify() != null) pref.put("alertNotify", req.getAlertNotify());
        if (req.getPlanNotify() != null) pref.put("planNotify", req.getPlanNotify());
        if (req.getAchievementNotify() != null) pref.put("achievementNotify", req.getAchievementNotify());
        writePref(userId, pref);
        pref.remove("theme");
        return pref;
    }

    @Override
    public void saveTheme(Long userId, String theme) {
        if (!Arrays.asList("默认蓝", "护眼绿", "深色").contains(theme)) {
            throw new BusinessException("主题仅支持：默认蓝/护眼绿/深色");
        }
        Map<String, Object> pref = readPref(userId);
        pref.put("theme", theme);
        writePref(userId, pref);
    }

    @Override
    public List<Achievement> achievements(Long userId) {
        return achievementMapper.selectList(new LambdaQueryWrapper<Achievement>()
                .eq(Achievement::getUserId, userId)
                .orderByDesc(Achievement::getUnlockTime));
    }

    private Map<String, Object> readPref(Long userId) {
        String key = String.format(RedisKeys.PREF, userId);
        String cached = redisTemplate.opsForValue().get(key);
        if (cached != null) {
            try {
                return objectMapper.readValue(cached, Map.class);
            } catch (Exception ignore) { }
        }
        Map<String, Object> defaults = new LinkedHashMap<>();
        defaults.put("reportNotify", true);
        defaults.put("alertNotify", true);
        defaults.put("planNotify", true);
        defaults.put("achievementNotify", true);
        defaults.put("theme", "默认蓝");
        return defaults;
    }

    private void writePref(Long userId, Map<String, Object> pref) {
        try {
            redisTemplate.opsForValue().set(String.format(RedisKeys.PREF, userId),
                    objectMapper.writeValueAsString(pref));
        } catch (Exception e) {
            throw new BusinessException(500, "偏好保存失败");
        }
    }
}
""")

print("DONE part4 services")
