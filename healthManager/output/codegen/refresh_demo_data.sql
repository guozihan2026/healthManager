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
    SELECT 'heart'   AS sign_type, '次/分'  AS unit, 8  AS h
    UNION ALL SELECT 'bp',      'mmHg',   8
    UNION ALL SELECT 'glucose', 'mmol/L', 7
    UNION ALL SELECT 'weight',  'kg',     7
    UNION ALL SELECT 'spo2',    '%',      22
    UNION ALL SELECT 'sleep',   '小时',    23
    UNION ALL SELECT 'steps',   '步',      20
)
SELECT 1,
       t.sign_type,
       CASE t.sign_type
            WHEN 'heart'   THEN 62 + FLOOR(RAND() * 26)
            WHEN 'bp'      THEN 110 + FLOOR(RAND() * 19)
            WHEN 'glucose' THEN ROUND(4.2 + RAND() * 2.6, 1)
            WHEN 'weight'  THEN ROUND(67.0 + RAND() * 4.0, 1)
            WHEN 'spo2'    THEN 94 + FLOOR(RAND() * 5)
            WHEN 'sleep'   THEN ROUND(5.8 + RAND() * 2.6, 1)
            ELSE 4200 + FLOOR(RAND() * 5600)
       END,
       CASE WHEN t.sign_type = 'bp' THEN 70 + FLOOR(RAND() * 16) ELSE NULL END,
       t.unit,
       TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL days.d DAY), MAKETIME(t.h, 0, 0)),
       '手动'
FROM days CROSS JOIN t
WHERE NOT EXISTS (
    SELECT 1
    FROM sign_record s
    WHERE s.user_id = 1
      AND s.sign_type = t.sign_type
      AND DATE(s.measure_time) = DATE_SUB(CURDATE(), INTERVAL days.d DAY)
);

SELECT @shift AS shifted_days, CURDATE() AS today,
       (SELECT COUNT(DISTINCT DATE(measure_time)) FROM sign_record WHERE user_id = 1 AND sign_type = 'heart') AS heart_days;
