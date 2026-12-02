package com.neusoft.healthmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.entity.SysUser;
import org.apache.ibatis.annotations.Mapper;

/** sys_user 表 Mapper，通用 CRUD 由 BaseMapper 提供 */
@Mapper
public interface SysUserMapper extends BaseMapper<SysUser> {
}
