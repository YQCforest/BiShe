import numpy as np
import math
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from itertools import permutations
import httpx
from app.core.config import settings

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

    def _is_time_window_feasible(self, route: List[int], pois: List[POI], dist_matrix: Optional[np.ndarray] = None,
                                 home_poi: Optional[POI] = None) -> bool:
        """
        检查路线的时间窗可行性
        返回: True=所有景点都能在开放时间内游览完
        """
        if not route:
            return True
        current = 9 * 60  # 9:00开始（分钟）
        if home_poi and route:
            first_poi = pois[route[0]]
            current += self._travel_minutes(self.haversine(home_poi, first_poi))
        prev_idx = None
        for idx in route:
            poi = pois[idx]
            # 计算从上一个景点到当前景点的旅行时间
            if prev_idx is not None:
                if dist_matrix is not None:
                    travel_dist = dist_matrix[prev_idx][idx]
                else:
                    travel_dist = self.haversine(pois[prev_idx], poi)
                
                travel_time = self._travel_minutes(travel_dist)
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
        a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlng/2)**2
        return self.earth_radius * 2 * math.asin(math.sqrt(a))
    
    def build_distance_matrix(self, pois: List[POI]) -> np.ndarray:
        """构建距离矩阵"""
        n = len(pois)
        matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i+1, n):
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
                dist = sum(dist_matrix[route[i]][route[i+1]] for i in range(len(route)-1))
                if dist < min_dist:
                    min_dist = dist
                    best_route = route
            return best_route
            
        nodes = [i for i in range(n) if i != start and i != end]
        min_dist = float('inf')
        best_route = []
        
        for perm in permutations(nodes):
            route = [start] + list(perm) + [end]
            dist = sum(dist_matrix[route[i]][route[i+1]] for i in range(len(route)-1))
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
        for i in range(1, n-2):
            for j in range(i+1, n):
                if j == n-1 and i == 1: continue
                before = dist_matrix[route[i-1]][route[i]] + dist_matrix[route[j-1]][route[j]]
                after = dist_matrix[route[i-1]][route[j-1]] + dist_matrix[route[i]][route[j]]
                if after < before - 1:
                    route[i:j] = route[i:j][::-1]
                    improved = True
                    self._log(f"2-opt {i}-{j}")
                    return route, improved
        return route, improved

    def _route_distance(self, route: List[int], dist_matrix: np.ndarray) -> float:
        total = 0.0
        for i in range(len(route) - 1):
            total += dist_matrix[route[i]][route[i+1]]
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
                       dist_matrix: Optional[np.ndarray] = None,
                       home_poi: Optional[POI] = None) -> List[List[int]]:
        """
        在全局最优路径上切分天数
        """
        n = len(route)
        if n <= max_daily:
            return [route]
        self._log(f"Split days start n={n} max_daily={max_daily}")
        dp_days = self._split_into_days_dp(route, pois, max_daily, max_daily_distance, dist_matrix, home_poi)
        if not dp_days:
            dp_days = self._split_into_days_greedy(route, pois, max_daily, max_daily_distance, dist_matrix, home_poi)
        days = self._merge_close_adjacent_days(dp_days, pois, max_daily, dist_matrix)
        self._log(f"Split days done count={len(days)}")
        return days

    def _split_into_days_greedy(self, route: List[int], pois: List[POI], 
                                max_daily: int, max_daily_distance: float,
                                dist_matrix: Optional[np.ndarray] = None,
                                home_poi: Optional[POI] = None) -> List[List[int]]:
        days = []
        current_day = [route[0]]
        current_dist = 0
        current_count = 1

        def day_total_with_home(day_route: List[int], path_dist: float) -> float:
            if not home_poi or not day_route:
                return path_dist
            first_poi = pois[day_route[0]]
            last_poi = pois[day_route[-1]]
            return path_dist + self.haversine(home_poi, first_poi) + self.haversine(home_poi, last_poi)
        
        for i in range(1, len(route)):
            poi = pois[route[i]]
            prev_poi = pois[route[i-1]]
            if dist_matrix is not None:
                step_dist = dist_matrix[route[i-1]][route[i]]
            else:
                step_dist = self.haversine(prev_poi, poi)
            
            must_cut = current_count >= max_daily
            is_close = step_dist < 1500
            projected_dist = current_dist + step_dist
            too_long = day_total_with_home(current_day + [route[i]], projected_dist) > max_daily_distance
            
            if must_cut or too_long:
                if is_close and not too_long and current_count < max_daily + 1:
                    current_day.append(route[i])
                    current_count += 1
                    current_dist += step_dist
                else:
                    days.append(current_day)
                    current_day = [route[i]]
                    current_count = 1
                    current_dist = 0
            else:
                current_day.append(route[i])
                current_count += 1
                current_dist += step_dist
        
        if current_day:
            days.append(current_day)
        return days

    def _split_into_days_dp(self, route: List[int], pois: List[POI], 
                        max_daily: int, max_daily_distance: float,
                        dist_matrix: Optional[np.ndarray] = None,
                        home_poi: Optional[POI] = None) -> List[List[int]]:
        """
        使用动态规划最优分割天数，带时间窗软约束和记忆化缓存
        """
        n = len(route)
        if n == 0:
            return []

        # 预计算前缀距离数组
        prefix = [0.0] * n
        for i in range(1, n):
            if dist_matrix is not None:
                prefix[i] = prefix[i-1] + dist_matrix[route[i-1]][route[i]]
            else:
                prefix[i] = prefix[i-1] + self.haversine(pois[route[i-1]], pois[route[i]])

        def segment_distance(start_idx: int, end_idx: int) -> float:
            """计算route[start_idx:end_idx]的总距离"""
            if end_idx <= start_idx:
                return 0.0
            return prefix[end_idx] - prefix[start_idx]

        def segment_distance_with_home(start_idx: int, end_idx: int) -> float:
            dist = segment_distance(start_idx, end_idx)
            if not home_poi or end_idx <= start_idx:
                return dist
            first_poi = pois[route[start_idx]]
            last_poi = pois[route[end_idx - 1]]
            return dist + self.haversine(home_poi, first_poi) + self.haversine(home_poi, last_poi)

        # 记忆化缓存：避免重复计算时间窗
        time_window_cache = {}
        
        def check_time_window(start_idx: int, end_idx: int) -> bool:
            """缓存版本的时间窗检查"""
            key = (start_idx, end_idx)
            if key not in time_window_cache:
                time_window_cache[key] = self._is_time_window_feasible(
                    route[start_idx:end_idx], pois, dist_matrix, home_poi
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
                dist = segment_distance_with_home(j, i)
                if dist > max_daily_distance:
                    continue  # 距离超限，不可行
                
                # 使用时间窗缓存
                time_feasible = check_time_window(j, i)
                time_penalty = 0 if time_feasible else 1000
                new_cost = dp[j] + 1 + time_penalty
                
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
    
    def _merge_close_adjacent_days(self, days: List[List[int]], 
                                   pois: List[POI], 
                                   max_daily: int,
                                   dist_matrix: Optional[np.ndarray] = None) -> List[List[int]]:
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
                if not days[i] or not days[i+1]: continue
                last_poi = pois[days[i][-1]]
                first_next = pois[days[i+1][0]]
                if dist_matrix is not None:
                    dist = dist_matrix[days[i][-1]][days[i+1][0]]
                else:
                    dist = self.haversine(last_poi, first_next)
                
                if dist < 1500:
                    if len(days[i]) < max_daily:
                        days[i].append(days[i+1].pop(0))
                        if not days[i+1]: days.pop(i+1)
                        improved = True
                        break
                    elif len(days[i+1]) < max_daily:
                        days[i+1].insert(0, days[i].pop())
                        if not days[i]: days.pop(i)
                        improved = True
                        break
        return days
    
    def plan(self, pois: List[POI], 
            start_poi: Optional[POI] = None,
            end_poi: Optional[POI] = None,
            max_daily: int = 6,
            real_dist_matrix: Optional[np.ndarray] = None,
            home_poi: Optional[POI] = None) -> Dict:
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
        tsp_matrix = self.build_time_penalized_matrix(all_pois, dist_matrix)
        global_route = self.solve_tsp_lkh(all_pois, tsp_matrix, start_idx, end_idx)
        self._log(f"Global route ready len={len(global_route)}")
        daily_routes = self.split_into_days(global_route, all_pois, max_daily, dist_matrix=dist_matrix, home_poi=home_poi)
        self._log(f"Daily routes ready count={len(daily_routes)}")
        
        result = {'days': [], 'metrics': {'total_pois': len(pois)}}
        for i, day_route in enumerate(daily_routes):
            day_pois = [all_pois[idx] for idx in day_route]
            
            # Calculate distance using the matrix we used for planning (real or haversine)
            # Note: The matrix indices map to all_pois indices
            day_dist = 0
            for j in range(len(day_pois)-1):
                u, v = day_route[j], day_route[j+1]
                day_dist += dist_matrix[u][v]
            if home_poi and day_pois:
                day_dist += self.haversine(home_poi, day_pois[0]) + self.haversine(home_poi, day_pois[-1])
            
            # Estimate time: if real distance (driving), average speed might be higher/lower depending on city
            # Let's assume average 30km/h for city driving/sightseeing travel
            travel_time = int(day_dist / 1000 / 30 * 60)
            visit_time = sum(p.duration for p in day_pois if p.id not in ['start', 'end'])

            schedule_times = []
            current = 9 * 60
            if home_poi and day_route:
                current += self._travel_minutes(self.haversine(home_poi, all_pois[day_route[0]]))
            prev_idx = None
            for idx in day_route:
                poi = all_pois[idx]
                if prev_idx is not None:
                    current += self._travel_minutes(dist_matrix[prev_idx][idx])
                open_min = self._parse_time(poi.open_time)
                close_min = self._parse_time(poi.close_time)
                if open_min is not None and current < open_min:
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

            result['days'].append({
                'day': i + 1,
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
                'travel_time': travel_time,
                'visit_time': visit_time,
                'total_time': travel_time + visit_time,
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
        return result

from app.mcp.tools.amap import amap_driving_direction
import asyncio

# Re-exporting for compatibility with existing code
POI = POI
TravelRouteOptimizer = SmartRoutePlanner

class AgentRouteTool:
    def __init__(self, amap_key: Optional[str] = None):
        self.planner = SmartRoutePlanner(amap_key)

    async def _fetch_real_distance(self, p1: POI, p2: POI) -> float:
        """Fetch real driving distance between two POIs"""
        start = f"{p1.lng},{p1.lat}"
        end = f"{p2.lng},{p2.lat}"
        res = await amap_driving_direction(start, end)
        if "error" not in res and "distance" in res:
            try:
                return float(res["distance"])
            except:
                pass
        # Fallback to Haversine if API fails
        return self.planner.haversine(p1, p2)
        
    async def _fetch_real_distance_safe(self, p1: POI, p2: POI, sem: asyncio.Semaphore) -> float:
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
        print(f"🛣️ [Optimizer] Calculating real driving distances for {n} points...")
        real_dist_matrix = np.zeros((n, n))
        
        # Limit concurrency to avoid flooding API and "dead loop" appearance
        sem = asyncio.Semaphore(10)

        h_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i+1, n):
                h_dist = self.planner.haversine(all_pois[i], all_pois[j])
                h_matrix[i][j] = h_matrix[j][i] = h_dist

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
            for j in range(i+1, n):
                h_dist = h_matrix[i][j]
                if h_dist > 20000 or (i, j) not in candidate_pairs:
                    real_dist_matrix[i][j] = real_dist_matrix[j][i] = h_dist * 1.4
                else:
                    fetch_pairs.append((i, j))
        
        if fetch_pairs:
            batch_size = 80
            for start in range(0, len(fetch_pairs), batch_size):
                batch = fetch_pairs[start:start + batch_size]
                tasks = [self._fetch_real_distance_safe(all_pois[i], all_pois[j], sem) for i, j in batch]
                distances = await asyncio.gather(*tasks)
                for (i, j), dist in zip(batch, distances):
                    real_dist_matrix[i][j] = real_dist_matrix[j][i] = dist
        
        print(f"✅ [Optimizer] Distance matrix built using real road data (optimized).")

        result = self.planner.plan(
            pois=processed_pois,
            start_poi=start_poi,
            end_poi=end_poi,
            max_daily=constraints.get('max_daily', 6),
            real_dist_matrix=real_dist_matrix,
            home_poi=home_poi
        )

        # Skip detailed path geometry fetch as frontend now handles it via AMap.Driving
        # This saves significant API calls and time
        for day in result['days']:
            day['detailed_path'] = ""

        output = {
            'days': result['days'],
            'metrics': {
                'total_distance': sum(d['daily_distance'] for d in result['days']),
                'total_time': sum(d['total_time'] for d in result['days'])
            }
        }
        return output
