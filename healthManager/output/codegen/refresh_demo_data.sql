-- 演示数据时间刷新 + 历史补齐（验收前执行，可重复运行）
-- 作用 1：把种子数据整体平移到「最近」，避免首页指标卡/趋势图因为数据停留在 2025-10~11 而全部为空。
-- 作用 2：补 8~90 天前的体征记录，让「近 30 天 / 近 90 天」区间有足够的数据点。
-- 用法：mysql -uroot -p123456 --default-character-set=utf8mb4 health_manager < output/codegen/refresh_demo_data.sql
-- 注意：只操作演示数据，不改业务逻辑；已存在的日期不会重复插入。

SET @shift = IFNULL(DATEDIFF(CURDATE(), (SELECT MAX(DATE(measure_time)) FROM sign_record)), 0);

UPDATE sign_record        SET measure_time = measure_time + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE punch_record       SET punch_date   = punch_date   + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE message            SET create_time  = create_time  + INTERVAL @shift DAY;
UPDATE health_report      SET report_date  = report_date  + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE health_analysis    SET analysis_date= analysis_date+ INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE risk_assessment    SET assess_date  = assess_date  + INTERVAL @shift DAY, create_time = create_time + INTERVAL @shift DAY;
UPDATE intervention_plan  SET start_date   = start_date   + INTERVAL @shift DAY,
                              end_date     = end_date     + INTERVAL @shift DAY,
                              create_time  = create_time  + INTERVAL @shift DAY;
UPDATE plan_task          SET create_time  = create_time  + INTERVAL @shift DAY;
UPDATE plan_library       SET create_time  = create_time  + INTERVAL @shift DAY;
UPDATE achievement        SET unlock_time  = unlock_time  + INTERVAL @shift DAY;
UPDATE device             SET bind_time    = bind_time    + INTERVAL @shift DAY;

-- 补 8~90 天前的体征记录（每个体征每天一条，已存在则跳过，可重复执行）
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

SELECT @shift AS shifted_days, CURDATE() AS today,
       (SELECT COUNT(DISTINCT DATE(measure_time)) FROM sign_record WHERE user_id = 1 AND sign_type = 'heart') AS heart_days;
