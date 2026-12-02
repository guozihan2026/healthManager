package com.neusoft.healthmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.entity.RiskAssessment;
import org.apache.ibatis.annotations.Mapper;

/** risk_assessment 表 Mapper，通用 CRUD 由 BaseMapper 提供 */
@Mapper
public interface RiskAssessmentMapper extends BaseMapper<RiskAssessment> {
}
