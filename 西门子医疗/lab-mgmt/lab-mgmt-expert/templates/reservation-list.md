# 预约列表

## 电脑端

| 预约编号 | 设备名称 | 设备编号 | 预约人 | 部门 | 起始日期 | 起始时段 | 结束日期 | 结束时段 | 状态 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| {{reservation_id}} | {{equipment_name}} | {{equipment_id}} | {{person_name}} | {{department}} | {{start_date}} | {{start_slot}} | {{end_date}} | {{end_slot}} | {{status_label}} |

## 微信端

- {{reservation_id}}：{{equipment_name}}（{{equipment_id}}），{{person_name}}（{{department}}），{{start_date}} {{start_slot}} 至 {{end_date}} {{end_slot}}，{{status_label}}

## 日期和空结果

每笔预约占一行。日期用 `YYYY-MM-DD`，时段用「上午」或「下午」。查不到时显示「没有找到符合条件的预约」。
