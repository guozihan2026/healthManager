-- 演示数据时间刷新（可选，验收前执行）
-- 作用：把种子数据整体平移到「最近」，避免首页指标卡/趋势图因为数据停留在 2025-10~11 而全部为空。
-- 用法：mysql -uroot -p123456 health_manager < output/codegen/refresh_demo_data.sql
-- 注意：只平移演示数据时间，不改业务逻辑；执行前建议先备份。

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

SELECT @shift AS shifted_days, CURDATE() AS today;
