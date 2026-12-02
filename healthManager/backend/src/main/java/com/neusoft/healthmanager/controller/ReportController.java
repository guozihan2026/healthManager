package com.neusoft.healthmanager.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.common.SecurityUtils;
import com.neusoft.healthmanager.dto.ArchiveRequest;
import com.neusoft.healthmanager.entity.HealthReport;
import com.neusoft.healthmanager.service.ReportService;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;
import java.net.URLEncoder;
import java.util.List;
import java.util.Map;

@RestController
@RequiredArgsConstructor
public class ReportController {

    private final ReportService reportService;

    @Value("${hm.upload-dir}")
    private String uploadDir;

    @GetMapping("/api/reports")
    public Result<List<HealthReport>> list(@RequestParam(required = false) String type,
                                           @RequestParam(required = false) Integer archived) {
        return Result.ok(reportService.list(SecurityUtils.getCurrentUserId(), type, archived));
    }

    @GetMapping("/api/reports/{id}")
    public Result<HealthReport> detail(@PathVariable Long id) {
        return Result.ok(reportService.detail(SecurityUtils.getCurrentUserId(), id));
    }

    @GetMapping("/api/reports/{id}/download")
    public ResponseEntity<byte[]> download(@PathVariable Long id) {
        byte[] bytes = reportService.download(SecurityUtils.getCurrentUserId(), id, uploadDir);
        String fileName;
        try {
            fileName = URLEncoder.encode("健康报告-" + id + ".pdf", "UTF-8");
        } catch (Exception e) {
            fileName = "report-" + id + ".pdf";
        }
        return ResponseEntity.status(HttpStatus.OK)
                .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename*=UTF-8''" + fileName)
                .contentType(MediaType.APPLICATION_PDF)
                .body(bytes);
    }

    @PutMapping("/api/reports/{id}/archive")
    public Result<Void> archive(@PathVariable Long id, @Valid @RequestBody ArchiveRequest req) {
        reportService.archive(SecurityUtils.getCurrentUserId(), id, req.getArchived());
        return Result.ok();
    }

    @GetMapping("/api/assessment/latest")
    public Result<Map<String, Object>> assessmentLatest() {
        return Result.ok(reportService.assessmentLatest(SecurityUtils.getCurrentUserId()));
    }
}
