package com.neusoft.healthmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.entity.PlanLibrary;
import org.apache.ibatis.annotations.Mapper;

/** plan_library 表 Mapper，通用 CRUD 由 BaseMapper 提供 */
@Mapper
public interface PlanLibraryMapper extends BaseMapper<PlanLibrary> {
}
