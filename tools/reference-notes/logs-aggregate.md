先区分日志条数与请求数；count() 统计匹配日志行。groupBy 限制按分组数生效，不支持 offset 自动续页。

time_series 使用 meta.backend.stepIntervals 中的实际步长，后端可能提高请求值。functions 除 timeShift 外仅对 time_series 生效。
