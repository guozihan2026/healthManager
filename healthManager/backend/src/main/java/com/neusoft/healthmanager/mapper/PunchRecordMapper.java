package com.neusoft.healthmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.entity.PunchRecord;
import org.apache.ibatis.annotations.Mapper;

/** punch_record 表 Mapper，通用 CRUD 由 BaseMapper 提供 */
@Mapper
public interface PunchRecordMapper extends BaseMapper<PunchRecord> {
}
