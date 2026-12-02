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
        result.put("levelText", levelText(latest.getRiskLevel()));
        result.put("delta", delta);
        result.put("advice", latest.getAdvice());
        result.put("assessDate", latest.getAssessDate().toString());
        return result;
    }

    /** 风险等级的中文说明文案，供前端直接展示 */
    private String levelText(String riskLevel) {
        if (riskLevel == null) return null;
        switch (riskLevel) {
            case "低风险": return "状态良好，继续保持";
            case "中风险": return "需要关注，建议调整生活方式";
            case "高风险": return "建议尽快就医复查";
            default: return riskLevel;
        }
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
