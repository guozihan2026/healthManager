package com.neusoft.healthmanager.lab.service;

import com.neusoft.healthmanager.lab.entity.Dept;
import com.neusoft.healthmanager.lab.mapper.DeptMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;

/**
 * 部门关联查询服务（实验：部门-员工 一对多关联查询）
 */
@Service
@RequiredArgsConstructor
public class DeptQueryService {

    private final DeptMapper deptMapper;

    /** 所有部门 + 每个部门的员工列表 */
    public List<Dept> listAllWithEmps() {
        return deptMapper.selectAllWithEmps();
    }
}
