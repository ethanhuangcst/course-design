# 预约单

## 电脑端

| 项目 | 填写内容 | 必填 |
| --- | --- | --- |
| 设备 | {{equipment_name}}（{{equipment_id}}） | 是 |
| 预约人 | {{person_name}} | 是 |
| 起始日期 | {{start_date}} | 是 |
| 起始时段 | {{start_slot}} | 是 |
| 结束日期 | {{end_date}} | 是 |
| 结束时段 | {{end_slot}} | 是 |
| 用途 | {{purpose}} | 否 |

## 微信端

- 设备：{{equipment_name}}（{{equipment_id}}）
- 预约人：{{person_name}}
- 起始：{{start_date}} {{start_slot}}
- 结束：{{end_date}} {{end_slot}}
- 用途（选填）：{{purpose}}

## 填写规则

日期用 `YYYY-MM-DD`，时段用「上午」或「下午」。只差哪项就问哪项。只订半天时，起止日期和时段相同；同一天订全天时，从上午到下午。用途填了就保存到预约台账，并在预约详情里显示。
