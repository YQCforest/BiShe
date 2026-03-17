## optimizer_3 输入格式说明（对接版）

本说明用于后端直接调用算法或通过服务入口接入。所有时间单位默认分钟，距离默认米，除非明确标注为秒。

### 入口一：SmartRoutePlanner.plan（Python 内部调用）

函数签名：
```
plan(
    pois: List[POI],
    start_poi: Optional[POI] = None,
    end_poi: Optional[POI] = None,
    max_daily: int = 6,
    max_daily_time: int = 720,
    real_dist_matrix: Optional[np.ndarray] = None,
    real_duration_matrix: Optional[np.ndarray] = None,
    home_poi: Optional[POI] = None,
    home_to_pois_dist: Optional[List[float]] = None,
    home_to_pois_dur: Optional[List[float]] = None,
    pois_to_home_dist: Optional[List[float]] = None,
    pois_to_home_dur: Optional[List[float]] = None
) -> Dict
```

POI 字段结构：
```
id: str
name: str
lng: float
lat: float
duration: int = 60
category: str = 'sight'
open_time: Optional[str] = None
close_time: Optional[str] = None
best_visit_time: Optional[str] = None
```

字段要求与含义：
- id：必填，唯一标识（字符串）
- name：必填，展示名称
- lng/lat：必填，经纬度（WGS84/高德均可，但要保持一致）
- duration：游览时长（分钟）
- open_time/close_time：营业时间（HH:MM），为空表示不限
- best_visit_time：最佳游览时间，可空

输入约束含义：
- max_daily：每天最多景点数
- max_daily_time：每天最大总时长（分钟，包含路程/等待/游览/返程）
- real_dist_matrix：N×N 距离矩阵（单位：米）
- real_duration_matrix：N×N 时间矩阵（单位：秒）
- home_to_pois_dist / home_to_pois_dur / pois_to_home_dist / pois_to_home_dur：Home 与 POI 的单向距离/时间（单位同上）

start_poi / end_poi / home_poi 规则：
- start_poi：可作为“第一天起点”或“必须先访问的景点”使用
- end_poi：可作为“最后一天终点”
- home_poi：若提供，则每天的总时长与距离会包含 Home 往返

最小可用示例（Python）：
```
from backend.optimizer_3 import SmartRoutePlanner, POI

planner = SmartRoutePlanner()
pois = [
    POI(id="1", name="景点A", lng=121.47, lat=31.23, duration=60, open_time="09:00", close_time="18:00"),
    POI(id="2", name="景点B", lng=121.50, lat=31.24, duration=90)
]
result = planner.plan(
    pois=pois,
    max_daily=4,
    max_daily_time=600
)
```

### 入口二：AgentRouteTool.optimize_poi_selection（服务调用）

函数签名：
```
optimize_poi_selection(candidate_pois: List[Dict], constraints: Dict) -> Dict
```

candidate_pois 每个元素支持字段：
```
id 或 name
lng / lat 或 longitude / latitude
duration
open_time / close_time / best_visit_time
```

constraints 支持字段：
```
start / end / home / hotel
return_to_start
max_daily
max_daily_time
```

start/end/home/hotel 字段结构与 candidate_pois 一致。

最小可用示例（服务入口）：
```
candidate_pois = [
  {"id": "1", "name": "景点A", "lng": 121.47, "lat": 31.23, "duration": 60, "open_time": "09:00", "close_time": "18:00"},
  {"id": "2", "name": "景点B", "lng": 121.50, "lat": 31.24, "duration": 90}
]

constraints = {
  "max_daily": 4,
  "max_daily_time": 600,
  "start": {"name": "酒店", "lng": 121.46, "lat": 31.22},
  "home": {"name": "酒店", "lng": 121.46, "lat": 31.22}
}
```

返回内容包括 days、metrics 和 warnings，warnings 可能包含：
- 行程过满
- 单日时长过长
- 距离/时间为估算值的提示

### 输出结构（简要）

```
{
  "days": [
    {
      "day": 1,
      "pois": [ ... ],
      "daily_distance": float,
      "travel_time": int,
      "visit_time": int,
      "wait_time": int,
      "total_time": int,
      "geometry": [ [lng, lat], ... ]
    }
  ],
  "metrics": {
    "total_pois" / "total_distance" / "total_time"
  },
  "warnings": [ ... ]
}
```

输出字段说明：
- daily_distance：当天总距离（米）
- travel_time：当天路上时间（分钟）
- visit_time：当天游览时间（分钟）
- wait_time：因未开门导致的等待时间（分钟）
- total_time：travel_time + visit_time + wait_time

常见问题与注意点：
- real_duration_matrix 的单位必须是秒，不是分钟
- 不传 home_poi 时，时长与距离不包含往返
- 时间窗判定只识别 HH:MM 格式
- best_visit_time 仅影响排序偏好，不是硬约束
