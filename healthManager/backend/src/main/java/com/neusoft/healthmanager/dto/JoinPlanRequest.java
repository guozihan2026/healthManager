package com.neusoft.healthmanager.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;
import javax.validation.constraints.Pattern;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;


@Data
public class JoinPlanRequest {
    private Long libId;
    private String planName;
    private String tag;
    private String description;
    private LocalDate startDate;
    private LocalDate endDate;
}
