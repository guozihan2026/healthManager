package com.neusoft.healthmanager.lab.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.util.List;

/**
 * 部门实体（实验：部门-员工 一对多关联查询）
 * dept 表中的一行对应一个部门，emps 是关联查询出来的员工列表，不是表字段。
 */
@Data
@TableName("dept")
public class Dept {

    @TableId(type = IdType.AUTO)
    private Long deptId;

    private String deptName;

    /** 一对多：一个部门下的员工列表；exist=false 表示该属性在 dept 表中没有对应列 */
    @TableField(exist = false)
    private List<Emp> emps;
}
