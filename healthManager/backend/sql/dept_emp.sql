-- 实验：部门-员工 一对多关联查询
-- 用法：mysql -uroot -p123456 health_manager --default-character-set=utf8mb4 < backend/sql/dept_emp.sql
-- 说明：题目给的建表语句少了 emp_gender、entry_time 两列（INSERT 里却用到了），这里补全并去掉多余逗号。

DROP TABLE IF EXISTS emp;
DROP TABLE IF EXISTS dept;

CREATE TABLE dept (
    dept_id   BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '部门ID',
    dept_name VARCHAR(50) NOT NULL COMMENT '部门名称'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='部门表';

CREATE TABLE emp (
    emp_id     BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '员工ID',
    emp_name   VARCHAR(50) NOT NULL COMMENT '员工姓名',
    emp_gender VARCHAR(10) COMMENT '性别',
    dept_id    BIGINT COMMENT '所属部门ID',
    entry_time DATETIME COMMENT '入职时间',
    KEY idx_emp_dept (dept_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='员工表';

INSERT INTO dept (dept_name) VALUES ('研发部'), ('人事部'), ('财务部');

INSERT INTO emp (emp_name, emp_gender, dept_id, entry_time) VALUES
('张三', '男', 1, '2023-01-10 00:00:00'),
('李四', '女', 1, '2023-02-15 00:00:00'),
('王五', '男', 2, '2023-03-20 00:00:00'),
('赵六', '女', 3, '2023-04-25 00:00:00'),
('孙七', '男', NULL, '2023-05-30 00:00:00');
