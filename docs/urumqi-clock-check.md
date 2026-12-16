# Why can one Ürümqi birth time yield three different hour pillars?

[中文说明](#乌鲁木齐出生记录上的时间是哪一种时间) · [Seven more calculator checks](https://paintedfate.com/bazi-calculator-test-cases) · [BaZiBench](https://paintedfate.com/bazibench)

A birth record says 13:30 on June 15, 1990 in Ürümqi. Which clock did the person writing it use? Even if two calculators agree on longitude and solar correction, they can assign different instants to that reading.

We repeated the 14:30 example described in [FateForge’s calculator comparison](https://fateforge.me/guides/compare/best-bazi-calculator), choosing 87.62° E as a fixed example longitude. We then moved the time one hour earlier. At 14:30 the last two settings give the same pillar despite a full hour of difference. At **13:30 the three settings give three distinct pillars**.

| Clock assumption on that date | UTC offset | Correction | 14:30 → solar time and pillar | 13:30 → solar time and pillar |
| --- | --- | ---: | --- | --- |
| Asia/Urumqi | +06:00 | −10 min | 14:20 · 乙未 | 13:20 · 乙未 |
| Fixed UTC+8 | +08:00 | −130 min | 12:20 · 甲午 | 11:20 · 甲午 |
| Asia/Shanghai with historical daylight saving | +09:00 | −190 min | 11:20 · 甲午 | 10:20 · 癸巳 |

All six runs yield 庚午 / 壬午 / 辛亥 for the year, month and day. The entries represent alternative readings of the same wall-clock label. They describe different instants. Ask which clock the family or hospital used before choosing a result. If you cannot confirm, retain the alternatives.

## 乌鲁木齐出生记录上的时间是哪一种时间

假设出生记录写着 1990 年 6 月 15 日 13:30。先问一句，记录人看的是新疆时间、固定东八区的钟，还是当年实行夏令时的北京时间？

按东经 87.62 度计算，三种假设分别得到 13:20、11:20 和 10:20，对应乙未、甲午和癸巳。表里的固定东八区是一组对照条件。仅凭出生城市，无法断定当时那块钟怎么走。

如果只用 14:30 测试，后两种设定换算后都落在午时。两个排盘结果一样，也可能采用了不同的时区规则。建议同时检查工具显示的出生时区、偏移量和换算后时间。

## Reproduce both tests / 复现

Use the [repository installation instructions](../README.md) with Python 3.11+, paintedfate-bazi 0.7.0, lunar-python 1.4.8 and an installed IANA time zone database. The engine rounds corrections to whole minutes. In IANA naming, Etc/GMT-8 means UTC+8.

```python
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from paintedfate_bazi.engine import compute_chart, solar_offset_minutes

for hour in (14, 13):
    clock = datetime(1990, 6, 15, hour, 30)
    for zone in ("Asia/Urumqi", "Etc/GMT-8", "Asia/Shanghai"):
        hours = clock.replace(tzinfo=ZoneInfo(zone)).utcoffset().total_seconds() / 3600
        correction = solar_offset_minutes(87.62, hours, clock.date())
        solar = clock + timedelta(minutes=correction)
        chart = compute_chart(clock.date(), clock.time(), lon=87.62, tz_offset_hours=hours)
        print(zone, hours, correction, solar.strftime("%H:%M"),
              *(p.ganzhi for p in chart.pillars))
```

[Time zone rules](https://data.iana.org/time-zones/tzdb/asia) · [Calculation code](../paintedfate_bazi/engine.py)

Painted Fate maintains this engine. These synthetic tests vary a single input assumption in our own code. We did not run other vendors’ software or grade AI models. 本例由浮生命书团队使用模拟数据复算，仅检验时间设定对排盘的影响。
