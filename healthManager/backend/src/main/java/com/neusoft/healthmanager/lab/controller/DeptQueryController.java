package com.neusoft.healthmanager.lab.controller;

import com.neusoft.healthmanager.common.Result;
import com.neusoft.healthmanager.lab.entity.Dept;
import com.neusoft.healthmanager.lab.service.DeptQueryService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 实验接口：部门-员工 一对多关联查询
 * GET /api/lab/depts  返回所有部门，每个部门内嵌其员工列表
 */
@RestController
@RequestMapping("/api/lab")
@RequiredArgsConstructor
public class DeptQueryController {

    private final DeptQueryService deptQueryService;

    @GetMapping("/depts")
    public Result<List<Dept>> listDepts() {
        return Result.ok(deptQueryService.listAllWithEmps());
    }
}
