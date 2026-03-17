import numpy as np
import math
from typing import List, Dict, Tuple, Optional,Any
from dataclasses import dataclass
from itertools import permutations
from sklearn.cluster import KMeans

try:
    from .optimizer_ortools import ORToolsRoutePlanner
    HAS_ORTOOLS = True
except ImportError:
    HAS_ORTOOLS = False

@dataclass
class POI:
    """景点数据结构"""
    id: str
    name: str
    lng: float
    lat: float
    duration: int = 60
    category: str = 'sight'
    open_time: Optional[str] = None
    close_time: Optional[str] = None
    best_visit_time: Optional[str] = None


class SmartRoutePlanner:
    """
    改进版路线规划器
    核心思路：先全局TSP保证邻近点相邻，再智能分割天数
    """

    def __init__(self, amap_key: Optional[str] = None):
        self.amap_key = amap_key
        self.earth_radius = 6371000
        self.verbose = False
        self.time_penalty_per_min = 500

    def enable_verbose(self, flag: bool = True):
        self.verbose = flag

    def _log(self, msg: str):
        if self.verbose:
            print(msg, flush=True)

    def _parse_time(self, time_str: Optional[str]) -> Optional[int]:
        if not time_str:
            return None
        parts = time_str.split(":")
        if len(parts) != 2:
            return None
        try:
            hour = int(parts[0])
            minute = int(parts[1])
        except ValueError:
            return None
        if hour < 0 or hour > 23 or minute < 0 or minute > 59:
            return None
        return hour * 60 + minute

    def _format_time(self, minutes: int) -> str:
        hour = minutes // 60
        minute = minutes % 60
        return f"{hour:02d}:{minute:02d}"

    def _travel_minutes(self, distance_m: float) -> int:
        return int(distance_m / 1000 / 30 * 60)

    def _get_travel_minutes(self, u_idx: int, v_idx: int, 
                           dist_matrix: Optional[np.ndarray], 
                           duration_matrix: Optional[np.ndarray]) -> int:
        """获取两点间的旅行时间（分钟），优先使用真实duration"""
        if duration_matrix is not None:
            # duration_matrix unit is seconds
            return int(duration_matrix[u_idx][v_idx] / 60)
        if dist_matrix is not None:
            return self._travel_minutes(dist_matrix[u_idx][v_idx])
        return 0

    def _is_time_window_feasible(self, route: List[int], pois: List[POI], 
                                 dist_matrix: Optional[np.ndarray] = None,
                                 duration_matrix: Optional[np.ndarray] = None,
                                 home_poi: Optional[POI] = None,
                                 home_to_pois_dur: Optional[List[float]] = None) -> bool:
        """
        检查路线的时间窗可行性
        返回: True=所有景点都能在开放时间内游览完
        """
        if not route:
            return True
        current = 9 * 60  # 9:00开始（分钟）
        
        # 处理从家出发的时间
        if home_poi and route:
            first_idx = route[0]
            if home_to_pois_dur:
                current += int(home_to_pois_dur[first_idx] / 60)
            else:
                first_poi = pois[first_idx]
                current += self._travel_minutes(self.haversine(home_poi, first_poi))
            
        prev_idx = None
        for idx in route:
            poi = pois[idx]
            # 计算从上一个景点到当前景点的旅行时间
            if prev_idx is not None:
                travel_time = self._get_travel_minutes(prev_idx, idx, dist_matrix, duration_matrix)
                current += travel_time
                
                # 调试日志（可选）
                if self.verbose:
                    prev_name = pois[prev_idx].name
                    curr_name = poi.name
                    arrive_time = self._format_time(current)
                    self._log(f"  Travel {prev_name} -> {curr_name}: {travel_time}min, arrive {arrive_time}")
            
            # 检查开放时间：如果到达太早，需要等待
            open_min = self._parse_time(poi.open_time)
            close_min = self._parse_time(poi.close_time)
            if open_min is not None and current < open_min:
                # 景点还没开门，等到开门时间
                current = open_min
            # 检查是否已经超过关闭时间（无法进入）
            if close_min is not None and current > close_min:
                return False
            # 游览景点
            current += poi.duration
            # 检查是否超过关闭时间（游览超时）
            if close_min is not None and current > close_min:
                return False
            prev_idx = idx
        return True

    def haversine(self, p1: POI, p2: POI) -> float:
        """计算两点间距离（米）"""
        lat1, lng1 = math.radians(p1.lat), math.radians(p1.lng)
        lat2, lng2 = math.radians(p2.lat), math.radians(p2.lng)
        dlat, dlng = lat2 - lat1, lng2 - lng1
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
        return self.earth_radius * 2 * math.asin(math.sqrt(a))

    def build_distance_matrix(self, pois: List[POI]) -> np.ndarray:
        """构建距离矩阵"""
        n = len(pois)
        matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                d = self.haversine(pois[i], pois[j])
                matrix[i][j] = matrix[j][i] = d
        return matrix

    def _time_penalty_distance(self, p1: POI, p2: POI) -> float:
        close_min = self._parse_time(p1.close_time)
        open_min = self._parse_time(p2.open_time)
        if close_min is None or open_min is None:
            return 0.0
        if close_min >= open_min:
            return 0.0
        gap_minutes = open_min - close_min
        return gap_minutes * self.time_penalty_per_min

    def build_time_penalized_matrix(self, pois: List[POI], base_matrix: np.ndarray) -> np.ndarray:
        n = len(pois)
        penalized = base_matrix.copy()
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                penalty = self._time_penalty_distance(pois[i], pois[j])
                if penalty > 0:
                    penalized[i][j] += penalty
        return penalized

    def solve_tsp_lkh(self, pois: List[POI], dist_matrix: np.ndarray,
                      start_idx: int = 0, end_idx: Optional[int] = None) -> List[int]:
        """
        使用LKH启发式求解TSP（精简版实现）
        针对n<30可用精确求解，n>30用启发式
        """
        n = len(pois)
        self._log(f"TSP start n={n}")
        if start_idx < 0:
            start_idx = start_idx % n
        if end_idx is not None and end_idx < 0:
            end_idx = None

        if n <= 8:
            route = self._solve_tsp_exact(dist_matrix, start_idx, end_idx)
            self._log(f"TSP exact done len={len(route)}")
            return route
        if n <= 15:
            route = self._solve_tsp_dp(dist_matrix, start_idx, end_idx)
            self._log(f"TSP dp done len={len(route)}")
            return route

        # 中等规模用LKH改进
        route = self._lkh_improved(pois, dist_matrix, start_idx, end_idx)
        self._log(f"TSP lkh done len={len(route)}")
        return route

    def _solve_tsp_exact(self, dist_matrix: np.ndarray,
                         start: int, end: Optional[int]) -> List[int]:
        """精确求解小TSP（遍历所有排列，n<=10时可行）"""
        n = len(dist_matrix)

        # Normalize start index
        if start < 0: start = start % n

        if end is None:
            nodes = [i for i in range(n) if i != start]
            if not nodes: return [start]
            best_route = []
            min_dist = float('inf')
            for perm in permutations(nodes):
                route = [start] + list(perm)
                dist = sum(dist_matrix[route[i]][route[i + 1]] for i in range(len(route) - 1))
                if dist < min_dist:
                    min_dist = dist
                    best_route = route
            return best_route

        nodes = [i for i in range(n) if i != start and i != end]
        min_dist = float('inf')
        best_route = []

        for perm in permutations(nodes):
            route = [start] + list(perm) + [end]
            dist = sum(dist_matrix[route[i]][route[i + 1]] for i in range(len(route) - 1))
            if dist < min_dist:
                min_dist = dist
                best_route = route

        return best_route if best_route else [start] + nodes + [end]

    def _solve_tsp_dp(self, dist_matrix: np.ndarray,
                      start: int, end: Optional[int]) -> List[int]:
        """精确求解中等规模TSP（Held-Karp动态规划）"""
        n = len(dist_matrix)
        if start < 0: start = start % n
        if end is not None and end < 0:
            end = None
        if n == 1:
            return [start]
        if end is not None and start == end:
            return [start]

        nodes = [i for i in range(n) if i != start and (end is None or i != end)]
        m = len(nodes)
        if m == 0:
            return [start] if end is None else [start, end]

        size = 1 << m
        dp = [dict() for _ in range(size)]
        parent = [dict() for _ in range(size)]
        for i in range(m):
            mask = 1 << i
            dp[mask][i] = dist_matrix[start][nodes[i]]
            parent[mask][i] = -1

        for mask in range(size):
            for i, cost in dp[mask].items():
                for j in range(m):
                    if mask & (1 << j):
                        continue
                    new_mask = mask | (1 << j)
                    new_cost = cost + dist_matrix[nodes[i]][nodes[j]]
                    if j not in dp[new_mask] or new_cost < dp[new_mask][j]:
                        dp[new_mask][j] = new_cost
                        parent[new_mask][j] = i

        full_mask = size - 1
        best_last = None
        best_cost = float('inf')
        if end is None:
            for i, cost in dp[full_mask].items():
                if cost < best_cost:
                    best_cost = cost
                    best_last = i
        else:
            for i, cost in dp[full_mask].items():
                total = cost + dist_matrix[nodes[i]][end]
                if total < best_cost:
                    best_cost = total
                    best_last = i

        if best_last is None:
            return [start] + nodes + ([] if end is None else [end])

        path = []
        mask = full_mask
        cur = best_last
        while cur != -1:
            path.append(nodes[cur])
            prev = parent[mask][cur]
            mask = mask ^ (1 << cur)
            cur = prev
        path.reverse()

        if end is None:
            return [start] + path
        return [start] + path + [end]

    def _lkh_improved(self, pois: List[POI], dist_matrix: np.ndarray,
                      start_idx: int, end_idx: Optional[int]) -> List[int]:
        """
        LKH改进算法：结合2-opt的局部搜索
        """
        n = len(pois)
        route = self._angle_nearest_neighbor(pois, dist_matrix, start_idx, end_idx)

        improved = True
        iteration = 0
        while improved and iteration < 100:
            improved = False
            iteration += 1
            self._log(f"LKH iter {iteration}")
            route, improved2 = self._two_opt(route, dist_matrix)
            improved |= improved2
            route, improved3 = self._three_opt(route, dist_matrix)
            improved |= improved3

        return route

    def _angle_nearest_neighbor(self, pois: List[POI], dist_matrix: np.ndarray,
                                start_idx: int, end_idx: Optional[int]) -> List[int]:
        """
        改进的最近邻：移除角度惩罚，只考虑距离
        """
        n = len(pois)
        # Normalize start index
        if start_idx < 0: start_idx = start_idx % n

        unvisited = set(range(n))
        route = [start_idx]
        unvisited.discard(start_idx)

        current = start_idx
        while unvisited:
            # Pick the closest node (pure greedy)
            candidates = sorted(unvisited, key=lambda x: dist_matrix[current][x])
            next_node = candidates[0]

            route.append(next_node)
            unvisited.remove(next_node)
            current = next_node

        if end_idx is not None and end_idx != start_idx and end_idx in route:
            route.remove(end_idx)
            route.append(end_idx)

        return route

    def _two_opt(self, route: List[int], dist_matrix: np.ndarray) -> Tuple[List[int], bool]:
        n = len(route)
        improved = False
        for i in range(1, n - 2):
            for j in range(i + 1, n):
                if j == n - 1 and i == 1: continue
                before = dist_matrix[route[i - 1]][route[i]] + dist_matrix[route[j - 1]][route[j]]
                after = dist_matrix[route[i - 1]][route[j - 1]] + dist_matrix[route[i]][route[j]]
                if after < before - 1:
                    route[i:j] = route[i:j][::-1]
                    improved = True
                    self._log(f"2-opt {i}-{j}")
                    return route, improved
        return route, improved

    def _route_distance(self, route: List[int], dist_matrix: np.ndarray) -> float:
        total = 0.0
        for i in range(len(route) - 1):
            total += dist_matrix[route[i]][route[i + 1]]
        return total

    def _three_opt(self, route: List[int], dist_matrix: np.ndarray) -> Tuple[List[int], bool]:
        n = len(route)
        best_route = route
        best_dist = self._route_distance(route, dist_matrix)
        improved = False
        for i in range(1, n - 3):
            self._log(f"3-opt i={i}")
            for j in range(i + 1, n - 2):
                for k in range(j + 1, n - 1):
                    a = route[:i]
                    b = route[i:j]
                    c = route[j:k]
                    d = route[k:]
                    candidates = [
                        a + list(reversed(b)) + c + d,
                        a + b + list(reversed(c)) + d,
                        a + list(reversed(b)) + list(reversed(c)) + d,
                        a + c + b + d,
                        a + list(reversed(c)) + b + d,
                        a + c + list(reversed(b)) + d,
                        a + list(reversed(c)) + list(reversed(b)) + d
                    ]
                    for cand in candidates:
                        cand_dist = self._route_distance(cand, dist_matrix)
                        if cand_dist + 1 < best_dist:
                            best_dist = cand_dist
                            best_route = cand
                            improved = True
                    if improved:
                        return best_route, True
        return best_route, improved

    def split_into_days(self, route: List[int], pois: List[POI],
                        max_daily: int, max_daily_distance: float = 30000,
                        max_daily_time: int = 720,  # 分钟
                        dist_matrix: Optional[np.ndarray] = None,
                        duration_matrix: Optional[np.ndarray] = None,
                        home_poi: Optional[POI] = None,
                        home_to_pois_dist: Optional[List[float]] = None,
                        home_to_pois_dur: Optional[List[float]] = None,
                        pois_to_home_dist: Optional[List[float]] = None,
                        pois_to_home_dur: Optional[List[float]] = None) -> List[List[int]]:
        """
        在全局最优路径上切分天数
        """
        n = len(route)
        # Don't return early based solely on count, as we might violate max_daily_time
        # if n <= max_daily:
        #    return [route]
            
        self._log(f"Split days start n={n} max_daily={max_daily}")
        dp_days = self._split_into_days_dp(route, pois, max_daily, max_daily_distance, max_daily_time,
                                          dist_matrix, duration_matrix, home_poi,
                                          home_to_pois_dur, pois_to_home_dur)
        if not dp_days:
            dp_days = self._split_into_days_greedy(route, pois, max_daily, max_daily_distance, 
                                                  dist_matrix=dist_matrix, home_poi=home_poi,
                                                  max_daily_time=max_daily_time,
                                                  duration_matrix=duration_matrix,
                                                  home_to_pois_dur=home_to_pois_dur,
                                                  pois_to_home_dur=pois_to_home_dur)
        days = self._merge_close_adjacent_days(dp_days, pois, max_daily, dist_matrix,
                                               max_daily_time=max_daily_time,
                                               duration_matrix=duration_matrix,
                                               home_poi=home_poi,
                                               home_to_pois_dur=home_to_pois_dur,
                                               pois_to_home_dur=pois_to_home_dur)
        self._log(f"Split days done count={len(days)}")
        return days

    def _split_into_days_greedy(self, route: List[int], pois: List[POI],
                                max_daily: int, max_daily_distance: float,
                                dist_matrix: Optional[np.ndarray] = None,
                                home_poi: Optional[POI] = None,
                                max_daily_time: int = 720,
                                duration_matrix: Optional[np.ndarray] = None,
                                home_to_pois_dur: Optional[List[float]] = None,
                                pois_to_home_dur: Optional[List[float]] = None) -> List[List[int]]:
        days = []
        current_day = [route[0]]
        current_dist = 0
        current_dur = pois[route[0]].duration  # Initial visit time
        current_count = 1

        def segment_total_duration_with_home(segment: List[int], path_duration_minutes: int,
                                            home_to_pois_dur, pois_to_home_dur, home_poi) -> int:
            if not segment:
                return 0
            if not home_poi:
                return path_duration_minutes
            
            first = segment[0]
            last = segment[-1]
            
            to_first_min = 0
            if home_to_pois_dur:
                to_first_min = int(home_to_pois_dur[first] / 60)
            else:
                to_first_min = self._travel_minutes(self.haversine(home_poi, pois[first]))
            
            from_last_min = 0
            if pois_to_home_dur:
                from_last_min = int(pois_to_home_dur[last] / 60)
            else:
                from_last_min = self._travel_minutes(self.haversine(home_poi, pois[last]))
            
            return to_first_min + path_duration_minutes + from_last_min

        def day_total_with_home(day_route: List[int], path_dist: float) -> float:
            if not home_poi or not day_route:
                return path_dist
            first_idx = day_route[0]
            last_idx = day_route[-1]
            first_poi = pois[first_idx]
            last_poi = pois[last_idx]
            return path_dist + self.haversine(home_poi, first_poi) + self.haversine(home_poi, last_poi)

        for i in range(1, len(route)):
            poi = pois[route[i]]
            prev_poi = pois[route[i - 1]]
            if dist_matrix is not None:
                step_dist = dist_matrix[route[i - 1]][route[i]]
            else:
                step_dist = self.haversine(prev_poi, poi)
                
            step_travel_time = self._get_travel_minutes(route[i-1], route[i], dist_matrix, duration_matrix)
            step_visit_time = poi.duration

            must_cut = current_count >= max_daily
            is_close = step_dist < 1500
            
            projected_dist = current_dist + step_dist
            projected_dur = current_dur + step_travel_time + step_visit_time
            
            total_dist_check = day_total_with_home(current_day + [route[i]], projected_dist)
            total_dur_check = segment_total_duration_with_home(
                current_day + [route[i]], projected_dur,
                home_to_pois_dur, pois_to_home_dur, home_poi
            )
            
            too_long = (total_dist_check > max_daily_distance) or (total_dur_check > max_daily_time)

            # Special case protection: If a day has very few POIs (<=2) but is flagged as too long mainly due to home travel,
            # we should NOT cut it if adding this POI doesn't make the *internal* path unreasonable.
            # Basically, if you live far away, you have to accept a long day. We shouldn't split 2 POIs into 1+1 just because commute is long.
            if too_long and current_count <= 2:
                 # Check if the *internal* part + visit is reasonable (e.g. < 70% of max time)
                 # If the internal part is small, it means the overflow comes from Home<->POI commute.
                 # In this case, cutting won't help (tomorrow you still have that commute).
                 # So we FORCE keep it together to avoid "1 POI per day" scenarios for distant users.
                 internal_dur = projected_dur # This is path travel + visits, no home commute
                 if internal_dur < max_daily_time * 0.7:
                     too_long = False

            if must_cut or too_long:
                if is_close and not too_long and current_count < max_daily + 1:
                    current_day.append(route[i])
                    current_count += 1
                    current_dist += step_dist
                    current_dur += step_travel_time + step_visit_time
                else:
                    days.append(current_day)
                    current_day = [route[i]]
                    current_count = 1
                    current_dist = 0
                    current_dur = poi.duration
            else:
                current_day.append(route[i])
                current_count += 1
                current_dist += step_dist
                current_dur += step_travel_time + step_visit_time

        if current_day:
            days.append(current_day)
        return days

    def _split_into_days_dp(self, route: List[int], pois: List[POI],
                            max_daily: int, max_daily_distance: float,
                            max_daily_time: int,
                            dist_matrix: Optional[np.ndarray] = None,
                            duration_matrix: Optional[np.ndarray] = None,
                            home_poi: Optional[POI] = None,
                            home_to_pois_dur: Optional[List[float]] = None,
                            pois_to_home_dur: Optional[List[float]] = None) -> List[List[int]]:
        """
        使用动态规划最优分割天数，带时间窗软约束和记忆化缓存
        """
        n = len(route)
        if n == 0:
            return []

        # 预计算前缀距离数组
        prefix = [0.0] * n
        # 预计算前缀旅行时间（点对点）
        prefix_time = [0.0] * n
        
        for i in range(1, n):
            if dist_matrix is not None:
                prefix[i] = prefix[i - 1] + dist_matrix[route[i - 1]][route[i]]
            else:
                prefix[i] = prefix[i - 1] + self.haversine(pois[route[i - 1]], pois[route[i]])
            
            prefix_time[i] = prefix_time[i - 1] + self._get_travel_minutes(route[i-1], route[i], dist_matrix, duration_matrix)

        def segment_distance(start_idx: int, end_idx: int) -> float:
            """计算route[start_idx:end_idx]的总距离"""
            if end_idx <= start_idx:
                return 0.0
            return prefix[end_idx - 1] - prefix[start_idx]
            
        def segment_travel_time(start_idx: int, end_idx: int) -> float:
            """计算route[start_idx:end_idx]的总旅行时间（不含游览）"""
            if end_idx <= start_idx:
                return 0.0
            return prefix_time[end_idx - 1] - prefix_time[start_idx]

        def segment_distance_with_home(start_idx: int, end_idx: int) -> float:
            dist = segment_distance(start_idx, end_idx)
            if not home_poi or end_idx <= start_idx:
                return dist
            first_poi = pois[route[start_idx]]
            last_poi = pois[route[end_idx - 1]]
            return dist + self.haversine(home_poi, first_poi) + self.haversine(home_poi, last_poi)
            
        def segment_total_time_with_home(start_idx: int, end_idx: int) -> float:
            """计算总耗时（旅行+游览+往返Home）"""
            if end_idx <= start_idx: return 0.0
            
            # 1. 景点间旅行时间
            travel = segment_travel_time(start_idx, end_idx)
            
            # 2. 游览时间
            visit = 0
            for k in range(start_idx, end_idx):
                visit += pois[route[k]].duration
                
            # 3. Home往返时间
            home_time = 0
            if home_poi:
                first = route[start_idx]
                last = route[end_idx - 1]
                
                # Home -> First
                if home_to_pois_dur:
                    home_time += int(home_to_pois_dur[first] / 60)
                else:
                    home_time += self._travel_minutes(self.haversine(home_poi, pois[first]))
                    
                # Last -> Home
                if pois_to_home_dur:
                    home_time += int(pois_to_home_dur[last] / 60)
                else:
                    home_time += self._travel_minutes(self.haversine(home_poi, pois[last]))
                    
            return travel + visit + home_time

        # 记忆化缓存：避免重复计算时间窗
        time_window_cache = {}

        def check_time_window(start_idx: int, end_idx: int) -> bool:
            """缓存版本的时间窗检查"""
            key = (start_idx, end_idx)
            if key not in time_window_cache:
                # 构造临时的 home_duration_vector 给 time window check 用
                # _is_time_window_feasible 目前只用了 start 的 home travel
                # 但它的接口没变，这里暂时无法直接传 vector 进去
                # 我们可以稍微 hack 或者改接口，但为简单起见，我们先用旧逻辑检查 window
                # 或者：修改 _is_time_window_feasible 让它支持从外部传入 first_leg_time
                # 既然我们已经有了 segment_total_time_with_home 的检查，
                # _is_time_window_feasible 主要负责检查 "open/close time" 约束
                # 我们可以暂时保持原样，或者稍后优化
                time_window_cache[key] = self._is_time_window_feasible(
                    route[start_idx:end_idx], pois, dist_matrix, duration_matrix, home_poi, home_to_pois_dur
                )
            return time_window_cache[key]

        # DP数组：dp[i] = 前i个景点的最小天数（含惩罚）
        dp = [float('inf')] * (n + 1)
        prev = [-1] * (n + 1)
        dp[0] = 0

        for i in range(1, n + 1):
            start = max(0, i - max_daily)
            if i % 5 == 0:
                self._log(f"DP i={i}")

            for j in range(start, i):
                # 检查距离上限
                dist = segment_distance_with_home(j, i)
                if dist > max_daily_distance:
                    continue
                    
                # 检查时间上限 (New)
                total_time = segment_total_time_with_home(j, i)
                
                if total_time > max_daily_time:
                    continue

                # 使用时间窗缓存
                time_feasible = check_time_window(j, i)
                time_penalty = 0 if time_feasible else 1000
                
                # 额外惩罚：如果总时长虽然小于 max_daily_time 但接近上限，给予软惩罚
                # 避免每天都排得太满
                load_ratio = total_time / max_daily_time
                load_penalty = 0
                if load_ratio > 0.9:
                    load_penalty = (load_ratio - 0.9) * 500  # 稍微满一点就罚分
                
                new_cost = dp[j] + 1 + time_penalty + load_penalty

                if new_cost < dp[i]:
                    dp[i] = new_cost
                    prev[i] = j

        if prev[n] == -1:
            self._log("DP split failed")
            return []

        # 回溯构建天数分割
        days = []
        idx = n
        while idx > 0:
            j = prev[idx]
            if j == -1:
                return []
            days.append(route[j:idx])
            idx = j

        days.reverse()
        self._log(f"DP split done days={len(days)} cost={dp[n]} cache_size={len(time_window_cache)}")
        return days

    def _calculate_day_duration(self, day_route: List[int], pois: List[POI],
                                dist_matrix: Optional[np.ndarray],
                                duration_matrix: Optional[np.ndarray],
                                home_poi: Optional[POI],
                                home_to_pois_dur: Optional[List[float]],
                                pois_to_home_dur: Optional[List[float]]) -> float:
        if not day_route: return 0
        
        total = 0
        # Visit & Travel
        for k in range(len(day_route)):
            idx = day_route[k]
            total += pois[idx].duration
            if k > 0:
                prev = day_route[k-1]
                total += self._get_travel_minutes(prev, idx, dist_matrix, duration_matrix)
        
        # Home
        if home_poi:
            first = day_route[0]
            last = day_route[-1]
            
            # Home -> First
            if home_to_pois_dur:
                total += int(home_to_pois_dur[first] / 60)
            else:
                total += self._travel_minutes(self.haversine(home_poi, pois[first]))
                
            # Last -> Home
            if pois_to_home_dur:
                total += int(pois_to_home_dur[last] / 60)
            else:
                total += self._travel_minutes(self.haversine(home_poi, pois[last]))
                
        return total

    def _merge_close_adjacent_days(self, days: List[List[int]],
                                   pois: List[POI],
                                   max_daily: int,
                                   dist_matrix: Optional[np.ndarray] = None,
                                   max_daily_time: int = 720,
                                   duration_matrix: Optional[np.ndarray] = None,
                                   home_poi: Optional[POI] = None,
                                   home_to_pois_dur: Optional[List[float]] = None,
                                   pois_to_home_dur: Optional[List[float]] = None) -> List[List[int]]:
        if len(days) <= 1:
            return days

        improved = True
        seen_states = set()
        iterations = 0
        while improved:
            state = tuple(tuple(day) for day in days)
            if state in seen_states:
                self._log("Merge days stopped due to repeat state")
                break
            seen_states.add(state)
            improved = False
            iterations += 1
            if iterations > 1000:
                self._log("Merge days stopped due to iteration cap")
                break
            for i in range(len(days) - 1):
                if not days[i] or not days[i + 1]: continue
                last_poi = pois[days[i][-1]]
                first_next = pois[days[i + 1][0]]
                if dist_matrix is not None:
                    dist = dist_matrix[days[i][-1]][days[i + 1][0]]
                else:
                    dist = self.haversine(last_poi, first_next)

                if dist < 1500:
                    # Check if we can move first of next day to current day
                    if len(days[i]) < max_daily:
                        candidate = days[i] + [days[i + 1][0]]
                        dur = self._calculate_day_duration(candidate, pois, dist_matrix, duration_matrix,
                                                           home_poi, home_to_pois_dur, pois_to_home_dur)
                        if dur <= max_daily_time:
                            days[i].append(days[i + 1].pop(0))
                            if not days[i + 1]: days.pop(i + 1)
                            improved = True
                            break
                    
                    # Check if we can move last of current day to next day
                    if i + 1 < len(days) and len(days[i + 1]) < max_daily:
                        candidate = [days[i][-1]] + days[i + 1]
                        dur = self._calculate_day_duration(candidate, pois, dist_matrix, duration_matrix,
                                                           home_poi, home_to_pois_dur, pois_to_home_dur)
                        if dur <= max_daily_time:
                            days[i + 1].insert(0, days[i].pop())
                            if not days[i]: days.pop(i)
                            improved = True
                            break
        return days

    def plan(self, pois: List[POI],
             start_poi: Optional[POI] = None,
             end_poi: Optional[POI] = None,
             max_daily: int = 6,
             max_daily_time: int = 720,  # 默认每天最大12小时 (分钟)
             real_dist_matrix: Optional[np.ndarray] = None,
             real_duration_matrix: Optional[np.ndarray] = None,
             home_poi: Optional[POI] = None,
             home_to_pois_dist: Optional[List[float]] = None,
             home_to_pois_dur: Optional[List[float]] = None,
             pois_to_home_dist: Optional[List[float]] = None,
             pois_to_home_dur: Optional[List[float]] = None) -> Dict:
        
        # 优先尝试 OR-Tools 规划器
        if HAS_ORTOOLS:
            self._log("Attempting to use OR-Tools Planner...")
            try:
                ortools_planner = ORToolsRoutePlanner()
                ortools_planner.enable_verbose(self.verbose)
                result = ortools_planner.plan(
                    pois=pois,
                    start_poi=start_poi,
                    end_poi=end_poi,
                    max_daily=max_daily,
                    max_daily_time=max_daily_time,
                    real_dist_matrix=real_dist_matrix,
                    real_duration_matrix=real_duration_matrix,
                    home_poi=home_poi,
                    home_to_pois_dist=home_to_pois_dist,
                    home_to_pois_dur=home_to_pois_dur,
                    pois_to_home_dist=pois_to_home_dist,
                    pois_to_home_dur=pois_to_home_dur
                )
                
                # Check if OR-Tools returned valid result (has days)
                # If warnings present and days empty, fallback.
                if result.get('days') and len(result['days']) > 0:
                    return result
                
                self._log("OR-Tools returned no valid routes (infeasible?). Falling back.")
                
            except Exception as e:
                self._log(f"OR-Tools Planner failed: {e}. Falling back to heuristic planner.")
                import traceback
                traceback.print_exc()

        if not pois:
            return {'days': []}

        all_pois = []
        # Default start_idx to 0 (first point) instead of -1 (last point)
        start_idx, end_idx = 0, -1
        if start_poi:
            all_pois.append(start_poi)
            # start_idx is 0, pointing to start_poi
        all_pois.extend(pois)
        if end_poi and (not start_poi or start_poi.id != end_poi.id):
            end_idx = len(all_pois)
            all_pois.append(end_poi)
        elif end_poi:
            end_idx = 0

        # Use real distance matrix if provided, otherwise fallback to haversine
        if real_dist_matrix is not None:
            dist_matrix = real_dist_matrix
        else:
            dist_matrix = self.build_distance_matrix(all_pois)

        self._log(f"Plan start total_pois={len(all_pois)}")
        
        # 智能选择策略：如果天数预估 > 1 且景点较多，尝试先聚类
        est_days = math.ceil(len(pois) / max_daily)
        if est_days > 1 and len(pois) > 8:
             self._log(f"Using Cluster-First Strategy: est_days={est_days}")
             daily_routes = self._plan_with_clustering(
                 all_pois, pois, dist_matrix, max_daily, est_days, start_idx, end_idx, home_poi,
                 max_daily_time=max_daily_time,
                 duration_matrix=real_duration_matrix,
                 home_to_pois_dur=home_to_pois_dur,
                 pois_to_home_dur=pois_to_home_dur
             )
        else:
             self._log("Using Global-TSP Strategy")
             tsp_matrix = self.build_time_penalized_matrix(all_pois, dist_matrix)
             global_route = self.solve_tsp_lkh(all_pois, tsp_matrix, start_idx, end_idx)
             self._log(f"Global route ready len={len(global_route)}")
             daily_routes = self.split_into_days(global_route, all_pois, max_daily, 
                                            max_daily_time=max_daily_time,
                                            dist_matrix=dist_matrix,
                                            duration_matrix=real_duration_matrix,
                                            home_poi=home_poi,
                                            home_to_pois_dist=home_to_pois_dist,
                                            home_to_pois_dur=home_to_pois_dur,
                                            pois_to_home_dist=pois_to_home_dist,
                                            pois_to_home_dur=pois_to_home_dur)
        
        self._log(f"Daily routes ready count={len(daily_routes)}")

        result = {'days': [], 'metrics': {'total_pois': len(pois)}}
        for i, day_route in enumerate(daily_routes):
            day_pois = [all_pois[idx] for idx in day_route]

            # Calculate distance using the matrix we used for planning (real or haversine)
            # Note: The matrix indices map to all_pois indices
            day_dist = 0
            day_travel_time = 0
            
            for j in range(len(day_pois) - 1):
                u, v = day_route[j], day_route[j + 1]
                day_dist += dist_matrix[u][v]
                day_travel_time += self._get_travel_minutes(u, v, dist_matrix, real_duration_matrix)
                
            if home_poi and day_pois:
                # Add home travel (use real duration if available)
                first_idx = day_route[0]
                last_idx = day_route[-1]
                
                # Home -> First
                if home_to_pois_dist and home_to_pois_dur:
                    h_start_dist = home_to_pois_dist[first_idx]
                    h_start_dur = int(home_to_pois_dur[first_idx] / 60)
                else:
                    h_start_dist = self.haversine(home_poi, day_pois[0])
                    h_start_dur = self._travel_minutes(h_start_dist)
                
                # Last -> Home
                if pois_to_home_dist and pois_to_home_dur:
                    h_end_dist = pois_to_home_dist[last_idx]
                    h_end_dur = int(pois_to_home_dur[last_idx] / 60)
                else:
                    h_end_dist = self.haversine(home_poi, day_pois[-1])
                    h_end_dur = self._travel_minutes(h_end_dist)
                    
                day_dist += h_start_dist + h_end_dist
                day_travel_time += h_start_dur + h_end_dur

            # Estimate time: if real distance (driving), average speed might be higher/lower depending on city
            # Let's assume average 30km/h for city driving/sightseeing travel if no duration matrix
            # If duration matrix is present, we used it above.
            
            visit_time = sum(p.duration for p in day_pois if p.id not in ['start', 'end'])

            schedule_times = []
            current = 9 * 60
            wait_time = 0
            
            # Initial travel from home
            if home_poi and day_route:
                first_idx = day_route[0]
                if home_to_pois_dur:
                    current += int(home_to_pois_dur[first_idx] / 60)
                else:
                    current += self._travel_minutes(self.haversine(home_poi, all_pois[first_idx]))
            
            prev_idx = None
            for idx in day_route:
                poi = all_pois[idx]
                if prev_idx is not None:
                    current += self._get_travel_minutes(prev_idx, idx, dist_matrix, real_duration_matrix)
                open_min = self._parse_time(poi.open_time)
                close_min = self._parse_time(poi.close_time)
                if open_min is not None and current < open_min:
                    wait_time += (open_min - current)
                    current = open_min
                arrival = current
                time_ok = True
                if close_min is not None and arrival > close_min:
                    time_ok = False
                current += poi.duration
                leave = current
                if close_min is not None and leave > close_min:
                    time_ok = False
                schedule_times.append((arrival, leave, time_ok))
                prev_idx = idx

            # BUGFIX: Ensure day value is always a valid integer starting from 1
            day_number = i + 1
            
            result['days'].append({
                'day': day_number,
                'pois': [
                    {
                        'id': p.id,
                        'name': p.name,
                        'lng': p.lng,
                        'lat': p.lat,
                        'duration': p.duration,
                        'open_time': p.open_time,
                        'close_time': p.close_time,
                        'best_visit_time': p.best_visit_time,
                        'arrival_time': self._format_time(schedule_times[idx][0]),
                        'leave_time': self._format_time(schedule_times[idx][1]),
                        'time_window_ok': schedule_times[idx][2],
                        'is_start': p.id == (start_poi.id if start_poi else None),
                        'is_end': p.id == (end_poi.id if end_poi else None)
                    }
                    for idx, p in enumerate(day_pois)
                ],
                'daily_distance': round(day_dist, 1),
                'travel_time': day_travel_time,
                'visit_time': visit_time,
                'wait_time': wait_time,
                'total_time': day_travel_time + visit_time + wait_time,
                'geometry': [(p.lng, p.lat) for p in day_pois]
            })
        visited = {p['id'] for day in result['days'] for p in day['pois'] if p.get('id')}
        expected = {p.id for p in pois}
        if start_poi:
            expected.add('start')
        if end_poi:
            expected.add('end')
        if visited != expected:
            missing = sorted(expected - visited)
            extra = sorted(visited - expected)
            result['metrics']['missing_poi_ids'] = missing
            result['metrics']['unexpected_poi_ids'] = extra
            
        # Sanity Check for total planned time
        total_planned_minutes = sum(day['total_time'] for day in result['days'])
        waking_hours = 16 * 60  # Assume 16 hours awake per day
        
        # Global Check
        if total_planned_minutes > len(result['days']) * waking_hours * 0.85:
            if 'warnings' not in result:
                result['warnings'] = []
            result['warnings'].append("行程安排较满，请考虑减少景点或延长天数")
            
        # Per-day Check
        if 'warnings' not in result:
             result['warnings'] = []
        for day in result['days']:
            if day['total_time'] > 14 * 60:
                result['warnings'].append(f"第 {day['day']} 天总时长 {day['total_time']//60}h 较长，建议减少景点或增加缓冲")
            
        return result

    def _plan_with_clustering(self, all_pois: List[POI], pois: List[POI], 
                             dist_matrix: np.ndarray, max_daily: int, 
                             n_clusters: int, start_idx: int, end_idx: int,
                             home_poi: Optional[POI] = None,
                             max_daily_time: int = 720,
                             duration_matrix: Optional[np.ndarray] = None,
                             home_to_pois_dur: Optional[List[float]] = None,
                             pois_to_home_dur: Optional[List[float]] = None) -> List[List[int]]:
        """
        基于K-Means聚类的多日规划策略
        1. 将景点按地理位置聚类成 n_clusters 天
        2. 对每一簇景点单独进行 TSP 规划
        3. 优化天与天之间的顺序（将离起点近的簇排在前面）
        """
        # 1. 准备聚类数据 (仅针对普通景点)
        # 找出 pois 在 all_pois 中的索引
        poi_indices = []
        poi_coords = []
        
        # 建立 all_pois 中 ID 到 index 的映射，防止重复点干扰
        id_to_idx = {p.id: i for i, p in enumerate(all_pois)}
        
        for p in pois:
             idx = id_to_idx.get(p.id)
             if idx is not None and idx != start_idx and idx != end_idx:
                 poi_indices.append(idx)
                 poi_coords.append([p.lng, p.lat])
        
        if not poi_indices:
            return []

        # 2. 执行 K-Means
        # 如果景点太少，没必要聚太多类
        actual_clusters = min(n_clusters, len(poi_indices))
        if actual_clusters < 1: actual_clusters = 1
        
        kmeans = KMeans(n_clusters=actual_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(poi_coords)
        
        # 3. 按簇分组
        clusters = {i: [] for i in range(actual_clusters)}
        for i, label in enumerate(labels):
            clusters[label].append(poi_indices[i])
            
        # 4. 簇排序：计算每个簇中心离 Start/Home 的距离
        cluster_centers = kmeans.cluster_centers_
        ref_point = all_pois[start_idx] if start_idx != -1 else (home_poi if home_poi else all_pois[0])
        
        center_dists = []
        for i in range(actual_clusters):
            center_poi = POI(id=f"center_{i}", name="center", lng=cluster_centers[i][0], lat=cluster_centers[i][1])
            dist = self.haversine(ref_point, center_poi)
            center_dists.append((dist, i))
            
        # 按离起点的距离排序天数
        center_dists.sort()
        sorted_cluster_indices = [x[1] for x in center_dists]
        
        # 5. 生成每日路线
        daily_routes = []
        for cluster_idx in sorted_cluster_indices:
            day_nodes = clusters[cluster_idx]
            if not day_nodes: continue
            
            # Unified logic: Run TSP then Split
            # This handles both count > max_daily AND time > max_daily_time
            
            # 1. Run TSP on strict day_nodes to get optimal order
            current_day_pois = [all_pois[i] for i in day_nodes]
            k = len(current_day_pois)
            local_matrix = np.zeros((k, k))
            for r in range(k):
                for c in range(k):
                    local_matrix[r][c] = dist_matrix[day_nodes[r]][day_nodes[c]]
            
            local_route_indices = self.solve_tsp_lkh(current_day_pois, local_matrix)
            global_day_route_sorted = [day_nodes[i] for i in local_route_indices]
            
            # 2. Split this cluster into sub-days if it exceeds constraints
            sub_days = self.split_into_days(
                route=global_day_route_sorted,
                pois=all_pois,
                max_daily=max_daily,
                max_daily_distance=30000,
                max_daily_time=max_daily_time,
                dist_matrix=dist_matrix,
                duration_matrix=duration_matrix,
                home_poi=home_poi,
                home_to_pois_dist=None,
                home_to_pois_dur=home_to_pois_dur,
                pois_to_home_dist=None,
                pois_to_home_dur=pois_to_home_dur
            )
            
            # Process each sub-route (Rotate optimization)
            for route_segment in sub_days:
                 # 优化：Rotate 路线，使得起点离 Home 最近
                if home_poi:
                    best_rotate_idx = 0
                    min_home_dist = float('inf')
                    for r_i, node_idx in enumerate(route_segment):
                        d = self.haversine(home_poi, all_pois[node_idx])
                        if d < min_home_dist:
                            min_home_dist = d
                            best_rotate_idx = r_i
                    
                    # Rotate list
                    if best_rotate_idx > 0:
                        route_segment = route_segment[best_rotate_idx:] + route_segment[:best_rotate_idx]
                
                daily_routes.append(route_segment)
            
        # 6. 处理 Start/End 节点的特殊情况
            
        # 6. 处理 Start/End 节点的特殊情况
        # 如果 start_poi 和 end_poi 显式存在且不是普通景点（如酒店），需要插入到路线中
        # 上面的逻辑主要是针对 sights 聚类。
        # 如果 start_poi 在 all_pois 中且不在 pois 中（例如单独的起点），通常作为第一天的开头
        
        # 简单修正：如果 start_idx 确实是一个独立的起点（如酒店），插入到第一天开头
        if start_idx != -1 and all_pois[start_idx].id not in [p.id for p in pois] and daily_routes:
             if start_idx not in daily_routes[0]:
                 daily_routes[0].insert(0, start_idx)
                 
        # 同理处理终点
        if end_idx != -1 and end_idx != start_idx and all_pois[end_idx].id not in [p.id for p in pois] and daily_routes:
             if end_idx not in daily_routes[-1]:
                 daily_routes[-1].append(end_idx)
                 
        return daily_routes


# from app.mcp.tools.amap import amap_driving_direction
import asyncio
import httpx

async def amap_driving_direction(origin: str, destination: str) -> Dict[str, Any]:
    """
    Get driving directions between two points with retry logic.
    """
    url = "https://restapi.amap.com/v3/direction/driving"
    params = {
        "key": "ea19763e23acf40a38a0432d4104b736",
        "origin": origin,
        "destination": destination,
        "strategy": 0,  # 0: fast
    }
    
    async with httpx.AsyncClient() as client:
        for attempt in range(3):
            try:
                resp = await client.get(url, params=params, timeout=10.0)
                data = resp.json()
                if data.get("status") == "1" and data.get("route", {}).get("paths"):
                    path = data["route"]["paths"][0]
                    return {
                        "distance": float(path.get("distance", 0)),
                        "duration": float(path.get("duration", 0)),
                        "steps": path.get("steps", [])
                    }
                # If status is 0, it might be an error (e.g. QPS limit), wait and retry
                if data.get("status") == "0":
                    if attempt < 2:
                        await asyncio.sleep(0.5 * (attempt + 1))
                        continue
                    return {"error": "API Error", "detail": data}
            except Exception as e:
                if attempt < 2:
                    await asyncio.sleep(0.5)
                    continue
                return {"error": str(e)}
        return {"error": "Max retries exceeded"}

# Re-exporting for compatibility with existing code
POI = POI
TravelRouteOptimizer = SmartRoutePlanner


class AgentRouteTool:
    def __init__(self, amap_key: Optional[str] = None):
        self.planner = SmartRoutePlanner(amap_key)

    async def _fetch_real_distance(self, p1: POI, p2: POI) -> Tuple[float, float]:
        """Fetch real driving distance and duration between two POIs"""
        start = f"{p1.lng},{p1.lat}"
        end = f"{p2.lng},{p2.lat}"
        res = await amap_driving_direction(start, end)
        if "error" not in res and "distance" in res:
            try:
                dist = float(res["distance"])
                dur = float(res.get("duration", 0))
                return dist, dur
            except:
                pass
        # Fallback to Haversine if API fails
        dist = self.planner.haversine(p1, p2)
        # Estimate duration (seconds) based on 30km/h
        dur = (dist / 1000 / 30) * 3600
        return dist, dur

    async def _fetch_real_distance_safe(self, p1: POI, p2: POI, sem: asyncio.Semaphore) -> Tuple[float, float]:
        async with sem:
            return await self._fetch_real_distance(p1, p2)

    async def _fetch_route_geometry(self, start_loc: str, end_loc: str) -> str:
        """Fetch driving route geometry between two points and simplify it"""
        try:
            result = await amap_driving_direction(start_loc, end_loc)
            if "error" in result:
                return ""

            # Extract steps and polylines
            steps = result.get("steps", [])
            full_points = []
            for step in steps:
                polyline = step.get("polyline", "")
                if polyline:
                    # Amap polyline is "lng1,lat1;lng2,lat2;..."
                    points = polyline.split(';')
                    full_points.extend(points)

            # Simplify path: AMap polylines are extremely dense.
            # For map display, we only need a fraction of points.
            # Keep every 5th point, but always keep start and end.
            if len(full_points) > 20:
                simplified = [full_points[0]]
                # Use a larger step for very long paths to keep token count low
                step = 5 if len(full_points) < 500 else 10
                for i in range(1, len(full_points) - 1, step):
                    simplified.append(full_points[i])
                simplified.append(full_points[-1])
                full_points = simplified

            return ";".join(full_points)
        except Exception as e:
            print(f"Error fetching route geometry: {e}")
            return ""

    async def optimize_poi_selection(self, candidate_pois: List[Dict],
                                     constraints: Dict) -> Dict:
        import time
        start_ts = time.monotonic()
        print(f"🚦 [Optimizer] Start optimize_poi_selection, candidates={len(candidate_pois)}")
        processed_pois = []
        for p in candidate_pois:
            lng = float(p.get('lng', p.get('longitude', 0)))
            lat = float(p.get('lat', p.get('latitude', 0)))
            processed_pois.append(POI(
                id=str(p.get('id', p.get('name', ''))),
                name=p.get('name', ''),
                lng=lng,
                lat=lat,
                duration=int(p.get('duration', 60)),
                open_time=p.get('open_time'),
                close_time=p.get('close_time'),
                best_visit_time=p.get('best_visit_time')
            ))

        start_poi = None
        if constraints.get('start'):
            s = constraints['start']
            start_poi = POI(
                id='start',
                name=s.get('name', 'Start'),
                lng=float(s.get('lng', s.get('longitude', 0))),
                lat=float(s.get('lat', s.get('latitude', 0))),
                open_time=s.get('open_time'),
                close_time=s.get('close_time'),
                best_visit_time=s.get('best_visit_time')
            )

        end_poi = None
        if constraints.get('end'):
            e = constraints['end']
            end_poi = POI(
                id='end',
                name=e.get('name', 'End'),
                lng=float(e.get('lng', e.get('longitude', 0))),
                lat=float(e.get('lat', e.get('latitude', 0))),
                open_time=e.get('open_time'),
                close_time=e.get('close_time'),
                best_visit_time=e.get('best_visit_time')
            )

        home_poi = None
        home_data = constraints.get('home') or constraints.get('hotel')
        if not home_data and constraints.get('return_to_start'):
            home_data = constraints.get('start')
        if home_data:
            home_poi = POI(
                id='home',
                name=home_data.get('name', 'Home'),
                lng=float(home_data.get('lng', home_data.get('longitude', 0))),
                lat=float(home_data.get('lat', home_data.get('latitude', 0))),
                open_time=home_data.get('open_time'),
                close_time=home_data.get('close_time'),
                best_visit_time=home_data.get('best_visit_time')
            )

        # Build complete list of POIs for distance matrix
        all_pois = []
        if start_poi: all_pois.append(start_poi)
        all_pois.extend(processed_pois)
        if end_poi and (not start_poi or start_poi.id != end_poi.id):
            all_pois.append(end_poi)

        # Asynchronously fetch real driving distances
        n = len(all_pois)
        fast_mode = constraints.get('fast_mode') is True
        print(f"🛣️ [Optimizer] Calculating real driving distances for {n} points, fast_mode={fast_mode}")
        real_dist_matrix = np.zeros((n, n))
        real_duration_matrix = np.zeros((n, n))

        # Limit concurrency to avoid flooding API and "dead loop" appearance
        sem = asyncio.Semaphore(10)

        h_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                h_dist = self.planner.haversine(all_pois[i], all_pois[j])
                h_matrix[i][j] = h_matrix[j][i] = h_dist

        if fast_mode:
            real_dist_matrix = h_matrix * 1.4
            real_duration_matrix = (real_dist_matrix / 1000 / 30) * 3600
        else:
            k = min(10, n - 1)
            candidate_pairs = set()
            for i in range(n):
                neighbors = sorted(
                    (j for j in range(n) if j != i),
                    key=lambda j: h_matrix[i][j]
                )[:k]
                for j in neighbors:
                    a, b = (i, j) if i < j else (j, i)
                    candidate_pairs.add((a, b))

            fetch_pairs = []
            for i in range(n):
                for j in range(i + 1, n):
                    h_dist = h_matrix[i][j]
                    if h_dist > 20000 or (i, j) not in candidate_pairs:
                        real_dist_matrix[i][j] = real_dist_matrix[j][i] = h_dist * 1.4
                        real_duration_matrix[i][j] = real_duration_matrix[j][i] = (h_dist * 1.4 / 1000 / 30) * 3600
                    else:
                        fetch_pairs.append((i, j))

            if fetch_pairs:
                print(f"📡 [Optimizer] Real distance fetch pairs={len(fetch_pairs)}")
                batch_size = 80
                for start in range(0, len(fetch_pairs), batch_size):
                    batch = fetch_pairs[start:start + batch_size]
                    print(f"📦 [Optimizer] Fetch batch {start + 1}-{start + len(batch)}")
                    tasks = [self._fetch_real_distance_safe(all_pois[i], all_pois[j], sem) for i, j in batch]
                    results = await asyncio.gather(*tasks)
                    for (i, j), (dist, dur) in zip(batch, results):
                        real_dist_matrix[i][j] = real_dist_matrix[j][i] = dist
                        real_duration_matrix[i][j] = real_duration_matrix[j][i] = dur
                    
        # -------------------------------------------------------------------------
        # Pre-calculate Home <-> POIs matrix if home_poi exists
        # -------------------------------------------------------------------------
        home_to_pois_dist = []
        home_to_pois_dur = []
        pois_to_home_dist = []
        pois_to_home_dur = []
        
        home_fallback_count = 0
        total_home_requests = 0
        
        if home_poi:
            print(f"🏠 [Optimizer] Calculating Home interactions for {n} points...")
            home_to_pois_dist = [0.0] * n
            home_to_pois_dur = [0.0] * n
            pois_to_home_dist = [0.0] * n
            pois_to_home_dur = [0.0] * n

            if fast_mode:
                for i in range(n):
                    dist = self.planner.haversine(home_poi, all_pois[i]) * 1.4
                    dur = (dist / 1000 / 30) * 3600
                    home_to_pois_dist[i] = dist
                    home_to_pois_dur[i] = dur
                    pois_to_home_dist[i] = dist
                    pois_to_home_dur[i] = dur
                total_home_requests = n * 2
            else:
                home_tasks = []
                for i in range(n):
                    home_tasks.append((0, i, home_poi, all_pois[i]))
                    home_tasks.append((1, i, all_pois[i], home_poi))

                total_home_requests = len(home_tasks)
                batch_size = 50
                for start in range(0, len(home_tasks), batch_size):
                    batch = home_tasks[start:start + batch_size]
                    print(f"🏠 [Optimizer] Home batch {start + 1}-{start + len(batch)}")
                    tasks = [self._fetch_real_distance_safe(t[2], t[3], sem) for t in batch]
                    results = await asyncio.gather(*tasks)

                    for k, (dist, dur) in enumerate(results):
                        if abs(dur - dist * 0.12) < 0.1:
                            home_fallback_count += 1

                        direction, idx, _, _ = batch[k]
                        if direction == 0:
                            home_to_pois_dist[idx] = dist
                            home_to_pois_dur[idx] = dur
                        else:
                            pois_to_home_dist[idx] = dist
                            pois_to_home_dur[idx] = dur
        
        print(f"✅ [Optimizer] Distance matrix built using real road data (optimized).")
        print(f"⏱️ [Optimizer] Matrix build time: {time.monotonic() - start_ts:.2f}s")

        plan_start_ts = time.monotonic()
        result = self.planner.plan(
            pois=processed_pois,
            start_poi=start_poi,
            end_poi=end_poi,
            max_daily=constraints.get('max_daily', 6),
            max_daily_time=constraints.get('max_daily_time', 720), # Allow passing max_daily_time
            real_dist_matrix=real_dist_matrix,
            real_duration_matrix=real_duration_matrix,
            home_poi=home_poi,
            home_to_pois_dist=home_to_pois_dist if home_poi else None,
            home_to_pois_dur=home_to_pois_dur if home_poi else None,
            pois_to_home_dist=pois_to_home_dist if home_poi else None,
            pois_to_home_dur=pois_to_home_dur if home_poi else None
        )
        print(f"⏱️ [Optimizer] Plan time: {time.monotonic() - plan_start_ts:.2f}s")

        # Skip detailed path geometry fetch as frontend now handles it via AMap.Driving
        # This saves significant API calls and time
        for day in result['days']:
            day['detailed_path'] = ""
            
        # Add warning if fallback usage was high for home travel
        if home_fallback_count > 0 and total_home_requests > 0:
            ratio = home_fallback_count / total_home_requests
            if ratio > 0.5:
                if 'warnings' not in result: result['warnings'] = []
                # Check if it's already there to avoid dupes? result is dict
                if isinstance(result, dict) and 'warnings' not in result:
                     result['warnings'] = []
                
                # Check duplicate
                msg = "部分交通时间为估算值（实时路况获取失败），实际通勤时间可能偏差较大"
                if msg not in result.get('warnings', []):
                    if 'warnings' not in result: result['warnings'] = []
                    result['warnings'].append(msg)

        output = {
            'days': result['days'],
            'metrics': {
                'total_distance': sum(d['daily_distance'] for d in result['days']),
                'total_time': sum(d['total_time'] for d in result['days'])
            }
        }
        if 'warnings' in result:
            output['warnings'] = result['warnings']
            
        print(f"🏁 [Optimizer] Total optimize time: {time.monotonic() - start_ts:.2f}s")
        return output
