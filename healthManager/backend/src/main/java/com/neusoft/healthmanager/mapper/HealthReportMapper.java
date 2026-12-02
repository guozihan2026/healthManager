package com.neusoft.healthmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.entity.HealthReport;
import org.apache.ibatis.annotations.Mapper;

/** health_report 表 Mapper，通用 CRUD 由 BaseMapper 提供 */
@Mapper
public interface HealthReportMapper extends BaseMapper<HealthReport> {
}
