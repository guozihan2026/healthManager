package com.neusoft.healthmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.neusoft.healthmanager.common.BusinessException;
import com.neusoft.healthmanager.entity.HealthReport;
import com.neusoft.healthmanager.mapper.HealthReportMapper;
import com.neusoft.healthmanager.service.ReportService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class ReportServiceImpl implements ReportService {

    private final HealthReportMapper reportMapper;

    @Override
    public List<HealthReport> list(Long userId, String type, Integer archived) {
        LambdaQueryWrapper<HealthReport> wrapper = new LambdaQueryWrapper<HealthReport>()
                .eq(HealthReport::getUserId, userId);
        if (type != null && !type.isEmpty()) {
            wrapper.eq(HealthReport::getReportType, type);
        }
        if (archived != null) {
            wrapper.eq(HealthReport::getIsArchived, archived);
        }
        return reportMapper.selectList(wrapper.orderByDesc(HealthReport::getReportDate));
    }

    @Override
    public HealthReport detail(Long userId, Long reportId) {
        HealthReport report = reportMapper.selectById(reportId);
        if (report == null || !report.getUserId().equals(userId)) {
            throw new BusinessException(404, "报告不存在");
        }
        return report;
    }

    @Override
    public byte[] download(Long userId, Long reportId, String uploadDir) {
        HealthReport report = detail(userId, reportId);
        String fileUrl = report.getFileUrl();
        if (fileUrl == null || fileUrl.trim().isEmpty()) {
            throw new BusinessException(404, "该报告暂无 PDF 文件");
        }
        // 库里 fileUrl 形如 /files/xxx.pdf，这里只取文件名，避免与 uploadDir 叠加成 files/files/xxx.pdf
        String name = fileUrl.replace("\\", "/");
        int idx = name.lastIndexOf('/');
        if (idx >= 0) {
            name = name.substring(idx + 1);
        }
        if (name.isEmpty()) {
            throw new BusinessException(404, "报告文件不存在或已被清理");
        }
        Path base = Paths.get(uploadDir).toAbsolutePath().normalize();
        Path target = base.resolve(name).normalize();
        if (!target.startsWith(base)) {
            throw new BusinessException(403, "非法的文件路径");
        }
        if (!Files.isRegularFile(target)) {
            throw new BusinessException(404, "报告文件不存在或已被清理");
        }
        try {
            return Files.readAllBytes(target);
        } catch (IOException e) {
            throw new BusinessException(404, "报告文件读取失败");
        }
    }

    @Override
    public void archive(Long userId, Long reportId, Integer archived) {
        HealthReport report = detail(userId, reportId);
        report.setIsArchived(archived != null && archived == 1 ? 1 : 0);
        reportMapper.updateById(report);
    }

    @Override
    public Map<String, Object> assessmentLatest(Long userId) {
        List<HealthReport> reports = reportMapper.selectList(new LambdaQueryWrapper<HealthReport>()
                .eq(HealthReport::getUserId, userId)
                .eq(HealthReport::getReportType, "健康评估报告")
                .orderByDesc(HealthReport::getReportDate)
                .last("LIMIT 12"));
        List<HealthReport> asc = reports.stream()
                .sorted(java.util.Comparator.comparing(HealthReport::getReportDate))
                .collect(Collectors.toList());
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("dates", asc.stream().map(r -> r.getReportDate().toString()).collect(Collectors.toList()));
        result.put("scores", asc.stream().map(r -> r.getScore() == null ? 0 : r.getScore()).collect(Collectors.toList()));
        if (!asc.isEmpty()) {
            HealthReport latest = asc.get(asc.size() - 1);
            result.put("score", latest.getScore());
            result.put("title", latest.getTitle());
            result.put("status", latest.getStatus());
            result.put("levelText", levelText(latest.getScore()));
            // 环比：与上一条评估的分数差（正数为上升）
            Integer prev = asc.size() >= 2 ? asc.get(asc.size() - 2).getScore() : null;
            result.put("delta", (latest.getScore() == null || prev == null)
                    ? null : latest.getScore() - prev);
        } else {
            result.put("score", null);
            result.put("title", null);
            result.put("status", null);
            result.put("levelText", null);
            result.put("delta", null);
        }
        return result;
    }

    private String levelText(Integer score) {
        if (score == null) return null;
        if (score >= 80) return "良好";
        if (score >= 60) return "一般";
        return "需关注";
    }
}
