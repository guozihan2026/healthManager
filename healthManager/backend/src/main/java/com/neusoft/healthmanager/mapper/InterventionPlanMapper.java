package com.neusoft.healthmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.entity.InterventionPlan;
import org.apache.ibatis.annotations.Mapper;

/** intervention_plan 表 Mapper，通用 CRUD 由 BaseMapper 提供 */
@Mapper
public interface InterventionPlanMapper extends BaseMapper<InterventionPlan> {
}
