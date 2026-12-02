package com.neusoft.healthmanager.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;
import javax.validation.constraints.Pattern;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;


@Data
public class SignAddRequest {
    @NotBlank(message = "体征类型不能为空")
    private String signType;
    @NotNull(message = "测量值不能为空")
    private BigDecimal value;
    private BigDecimal value2;
    private LocalDateTime measureTime;
}
