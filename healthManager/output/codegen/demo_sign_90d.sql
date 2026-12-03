-- 生成近 90 天的演示体征数据（每个体征每天一条）
-- 用途：种子数据只有 7 天，选「近 30 天 / 近 90 天」时曲线几乎不变，补上历史后才好看
-- 幂等：已存在当天记录的类型会被跳过，可以重复执行
-- 用法：mysql -uroot -p123456 --default-character-set=utf8mb4 health_manager < healthManager/output/codegen/demo_sign_90d.sql

INSERT INTO sign_record (user_id, sign_type, value, value2, unit, measure_time, source)
WITH RECURSIVE days AS (
    SELECT 8 AS d
    UNION ALL
    SELECT d + 1 FROM days WHERE d < 90
),
t AS (
    SELECT 'heart'   AS sign_type, '次/分'  AS unit, 64 + FLOOR(RAND() * 24) AS v1, CAST(NULL AS DECIMAL(10,2)) AS v2, 8  AS h
    UNION ALL
    SELECT 'bp',      'mmHg',   112 + FLOOR(RAND() * 15), 72 + FLOOR(RAND() * 13), 8
    UNION ALL
    SELECT 'glucose', 'mmol/L', ROUND(4.4 + RAND() * 2.1, 1), NULL, 7
    UNION ALL
    SELECT 'weight',  'kg',     ROUND(67.5 + RAND() * 3.0, 1), NULL, 7
    UNION ALL
    SELECT 'spo2',    '%',      95 + FLOOR(RAND() * 4), NULL, 22
    UNION ALL
    SELECT 'sleep',   '小时',    ROUND(6.1 + RAND() * 2.0, 1), NULL, 23
    UNION ALL
    SELECT 'steps',   '步',      4800 + FLOOR(RAND() * 4400), NULL, 20
)
SELECT 1,
       t.sign_type,
       t.v1,
       t.v2,
       t.unit,
       TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL days.d DAY), MAKETIME(t.h, 0, 0)),
       '手动'
FROM days
CROSS JOIN t
WHERE NOT EXISTS (
    SELECT 1
    FROM sign_record s
    WHERE s.user_id = 1
      AND s.sign_type = t.sign_type
      AND DATE(s.measure_time) = DATE_SUB(CURDATE(), INTERVAL days.d DAY)
);

SELECT COUNT(*) AS heart_days FROM sign_record WHERE user_id = 1 AND sign_type = 'heart';
