package com.neusoft.healthmanager.lab.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.neusoft.healthmanager.lab.entity.Dept;
import org.apache.ibatis.annotations.Mapper;

import java.util.List;

/**
 * 部门 Mapper（实验：部门-员工 一对多关联查询）
 * 通用 CRUD 由 BaseMapper 提供；关联查询的方法在 resources/mapper/DeptMapper.xml 中实现。
 */
@Mapper
public interface DeptMapper extends BaseMapper<Dept> {

    /**
     * 查询所有部门，并带出每个部门下的员工列表（一条 LEFT JOIN 完成，避免 N+1 查询）
     */
    List<Dept> selectAllWithEmps();
}
