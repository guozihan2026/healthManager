package com.neusoft.healthmanager.lab.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 员工实体（实验：部门-员工 一对多关联查询）
 * 多的一方，通过 dept_id 关联到 dept 表。
 */
@Data
@TableName("emp")
public class Emp {

    @TableId(type = IdType.AUTO)
    private Long empId;

    private String empName;

    private String empGender;

    /** 所属部门 ID，可为空（表示还未分配部门） */
    private Long deptId;

    private LocalDateTime entryTime;
}
