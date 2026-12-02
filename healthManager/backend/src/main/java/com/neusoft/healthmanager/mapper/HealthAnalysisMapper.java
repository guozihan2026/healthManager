package com.neusoft.healthmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.entity.HealthAnalysis;
import org.apache.ibatis.annotations.Mapper;

/** health_analysis 表 Mapper，通用 CRUD 由 BaseMapper 提供 */
@Mapper
public interface HealthAnalysisMapper extends BaseMapper<HealthAnalysis> {
}
