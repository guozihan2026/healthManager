package com.neusoft.healthmanager.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;
import javax.validation.constraints.Pattern;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;


@Data
public class PreferenceRequest {
    private Boolean reportNotify;
    private Boolean alertNotify;
    private Boolean planNotify;
    private Boolean achievementNotify;
}
