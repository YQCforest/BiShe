
import numpy as np
import math
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

# Re-use POI definition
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

class ORToolsRoutePlanner:
    """
    基于 Google OR-Tools (VRPTW) 的路线规划器
    支持:
    1. 多天行程规划 (Vehicles = Days)
    2. 时间窗约束 (Open/Close Time)
    3. 软时间窗偏好 (Best Visit Time)
    4. 最大每日时长约束
    5. 回家/酒店通勤时间
    """

    def __init__(self, verbose: bool = False):
        self.earth_radius = 6371000
        self.verbose = verbose
        # Default start time: 9:00 AM = 540 minutes
        self.start_time_min = 9 * 60
        # Time penalty scale
        self.time_penalty_scale = 100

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
        hour = (minutes // 60) % 24
        minute = minutes % 60
        return f"{hour:02d}:{minute:02d}"

    def haversine(self, p1: POI, p2: POI) -> float:
        lat1, lng1 = math.radians(p1.lat), math.radians(p1.lng)
        lat2, lng2 = math.radians(p2.lat), math.radians(p2.lng)
        dlat, dlng = lat2 - lat1, lng2 - lng1
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
        return self.earth_radius * 2 * math.asin(math.sqrt(a))

    def _travel_minutes(self, distance_m: float) -> int:
        # Default speed 30km/h
        return int(distance_m / 1000 / 30 * 60)

    def _parse_best_visit_time(self, best_time_str: Optional[str]) -> List[Tuple[int, int]]:
        """
        解析最佳游览时间，返回 [(start_min, end_min), ...]
        支持格式: "Morning", "Afternoon", "Evening", "18:00-20:00"
        """
        if not best_time_str:
            return []
        
        windows = []
        lower = best_time_str.lower()
        
        if "morning" in lower:
            windows.append((8 * 60, 12 * 60))
        elif "afternoon" in lower:
            windows.append((12 * 60, 18 * 60))
        elif "evening" in lower or "night" in lower:
            windows.append((18 * 60, 23 * 60))
        elif "-" in best_time_str and ":" in best_time_str:
            # Try parsing "HH:MM-HH:MM"
            try:
                parts = best_time_str.split("-")
                start = self._parse_time(parts[0].strip())
                end = self._parse_time(parts[1].strip())
                if start is not None and end is not None:
                    windows.append((start, end))
            except:
                pass
                
        return windows

    def plan(self, pois: List[POI],
             start_poi: Optional[POI] = None,
             end_poi: Optional[POI] = None,
             max_daily: int = 6,
             max_daily_time: int = 720,  # minutes
             real_dist_matrix: Optional[np.ndarray] = None,
             real_duration_matrix: Optional[np.ndarray] = None,
             home_poi: Optional[POI] = None,
             home_to_pois_dist: Optional[List[float]] = None,
             home_to_pois_dur: Optional[List[float]] = None,
             pois_to_home_dist: Optional[List[float]] = None,
             pois_to_home_dur: Optional[List[float]] = None) -> Dict:
        
        if not pois:
            return {'days': []}

        # 1. Prepare Nodes
        # Node 0 is Depot (Home/Start).
        # Nodes 1..N are POIs.
        # If home_poi is None, we create a dummy depot with 0 distance to everyone (or specific logic)
        # But VRP needs a depot.
        
        # Handle start_poi and end_poi
        # If start_poi/end_poi are provided, we should use them as Depot or constrain start/end.
        # However, standard VRP assumes start=end=depot.
        # If start != end (e.g. Airport -> Hotel), it's Open VRP or different Start/End.
        # OR-Tools supports different start/end nodes.
        # Let's simplify:
        # If home_poi is provided, we use it as Depot (Start & End).
        # If start_poi is provided, we can force the first visit to be start_poi? 
        # Or better: make start_poi the Depot?
        # But 'pois' list contains places to visit. start_poi might be one of them or a pure start point.
        # Logic:
        # Depot = home_poi if exists, else start_poi if exists, else "Virtual Node".
        
        # Let's stick to current logic: Depot = home_poi (or Virtual).
        # And we handle start_poi/end_poi as special constraints if needed.
        # Actually, if user says "Start at Airport", then Day 1 starts at Airport. 
        # But Day 2 starts at Home.
        # This is mixed fleet VRP. Too complex.
        # Assumption: All days start/end at Home.
        # Exception: "start_poi" usually means "First POI to visit" or "Starting location".
        # If it's "Starting Location", then Day 1 Start is start_poi. Other days Start is Home.
        # For simplicity, we assume Start/End = Home for ALL days.
        # If start_poi is in the POI list, it's just a POI.
        
        # Mapping:
        # Index 0: Depot (Home)
        # Index 1..N: POIs in order of input list
        
        n_pois = len(pois)
        depot_idx = 0
        
        # Build Duration Matrix (N+1 x N+1)
        # Row 0: Home -> POIs
        # Col 0: POIs -> Home
        # Inner: POI -> POI
        
        dim = n_pois + 1
        time_matrix = np.zeros((dim, dim), dtype=int)
        dist_matrix_out = np.zeros((dim, dim), dtype=float) # For output calculation
        
        # Helper to get POI-POI time
        def get_poi_poi_time(i, j):
            # i, j are indices in `pois` list (0-based)
            if real_duration_matrix is not None:
                return int(real_duration_matrix[i][j] / 60)
            return self._travel_minutes(self.haversine(pois[i], pois[j]))

        def get_poi_poi_dist(i, j):
            if real_dist_matrix is not None:
                return real_dist_matrix[i][j]
            return self.haversine(pois[i], pois[j])

        # Fill Matrix
        # 1. Depot -> POIs (Row 0)
        # We need to decide what Depot is.
        # If start_poi is provided and distinct from home_poi?
        # Let's use home_poi as the standard Depot.
        # If no home_poi, use a virtual node with 0 cost to everything.
        
        depot_node = home_poi
        
        for j in range(n_pois):
            if home_to_pois_dist and j < len(home_to_pois_dist):
                d_val = home_to_pois_dist[j]
            elif depot_node:
                d_val = self.haversine(depot_node, pois[j])
            else:
                d_val = 0
            
            if home_to_pois_dur and j < len(home_to_pois_dur):
                val = int(home_to_pois_dur[j] / 60)
            elif home_to_pois_dist and j < len(home_to_pois_dist):
                val = self._travel_minutes(home_to_pois_dist[j])
            elif depot_node:
                val = self._travel_minutes(d_val)
            else:
                val = 0
                
            time_matrix[0][j+1] = val
            dist_matrix_out[0][j+1] = d_val

        # 2. POIs -> Depot (Col 0)
        for i in range(n_pois):
            if pois_to_home_dist and i < len(pois_to_home_dist):
                d_val = pois_to_home_dist[i]
            elif depot_node:
                d_val = self.haversine(depot_node, pois[i])
            else:
                d_val = 0
            
            if pois_to_home_dur and i < len(pois_to_home_dur):
                val = int(pois_to_home_dur[i] / 60)
            elif pois_to_home_dist and i < len(pois_to_home_dist):
                val = self._travel_minutes(pois_to_home_dist[i])
            elif depot_node:
                val = self._travel_minutes(d_val)
            else:
                val = 0
                
            time_matrix[i+1][0] = val
            dist_matrix_out[i+1][0] = d_val

        # 3. POI -> POI
        for i in range(n_pois):
            for j in range(n_pois):
                if i == j: 
                    # Self-loop cost is 0
                    time_matrix[i+1][j+1] = 0
                    dist_matrix_out[i+1][j+1] = 0
                    continue
                    
                # Robust get time/dist
                try:
                    t_val = get_poi_poi_time(i, j)
                except Exception:
                    # Fallback
                    t_val = self._travel_minutes(self.haversine(pois[i], pois[j]))
                    
                try:
                    d_val = get_poi_poi_dist(i, j)
                except Exception:
                    d_val = self.haversine(pois[i], pois[j])
                    
                time_matrix[i+1][j+1] = t_val
                dist_matrix_out[i+1][j+1] = d_val

        # 2. Create Routing Manager
        # Number of vehicles = max_daily (days)
        # Depot = 0
        manager = pywrapcp.RoutingIndexManager(dim, max_daily, depot_idx)
        routing = pywrapcp.RoutingModel(manager)
        
        # Handle start_poi constraint if provided
        # If start_poi is specified (and it's one of the POIs, not Home), we might want to force 
        # the first day to start at start_poi or visit it first.
        # But 'start_poi' argument in plan() is a POI object.
        # If it matches one of the 'pois', we can force it.
        # If it's just a coordinate (like Airport), we treated it as Depot in current logic if no home.
        # If both home_poi and start_poi exist, and start_poi is in 'pois' list:
        # We can use routing.solver().Add(routing.NextVar(routing.Start(0)) == manager.NodeToIndex(start_poi_index))
        # But we need to find the index.
        
        if start_poi:
             # Check if start_poi.id is in our pois list
             start_node_idx = -1
             for i, p in enumerate(pois):
                 if p.id == start_poi.id:
                     start_node_idx = i + 1 # Node index (0 is Depot)
                     break
             
             if start_node_idx != -1:
                 # Force vehicle 0 (Day 1) to visit start_poi immediately after Start
                 # Note: routing.Start(0) is the start node of vehicle 0.
                 # routing.NextVar(routing.Start(0)) is the first node visited.
                 # We force it to be start_node_idx.
                 routing.solver().Add(
                     routing.NextVar(routing.Start(0)) == manager.NodeToIndex(start_node_idx)
                 )

        # 3. Create Transit Callback (Time)
        # Transit time should include service time (duration) to accurately model time usage.
        # This ensures CumulVar includes duration of visit at 'to' node.
        # to_node 0 is Depot, duration 0.
        # to_node > 0 is POI, duration = pois[to_node-1].duration
        def time_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            
            duration = 0
            if to_node > 0:
                duration = pois[to_node - 1].duration
                
            return int(time_matrix[from_node][to_node] + duration)

        transit_callback_index = routing.RegisterTransitCallback(time_callback)
        
        # Define cost of each arc (time)
        # Using time_callback (with duration) ensures minimizing (Travel + Service) time
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

        # 4. Add Time Dimension
        dimension_name = 'Time'
        routing.AddDimension(
            transit_callback_index, # Reuse the same callback
            3000,  # allow waiting time (slack)
            24 * 60 * 2,  # capacity
            False,  # fix_start_cumul_to_zero
            dimension_name
        )
        time_dimension = routing.GetDimensionOrDie(dimension_name)
        
        # Add Service Time to Dimension
        # The transit callback above ALREADY includes service time of 'from_node'.
        # However, for accurate time windows (arrival time vs departure time),
        # standard practice is: Dimension tracks ARRIVAL time.
        # So transit should be just Travel Time.
        # And we use AddVariableMinimizedByFinalizer or similar?
        # NO, OR-Tools VRP standard:
        # If we want CumulVar to be Arrival Time:
        #   Transit(i, j) = Travel(i, j) + Service(i)
        #   Then Cumul(j) = Cumul(i) + Transit(i, j) + Slack(i)
        #   So Cumul(j) = Cumul(i) + Travel(i, j) + Service(i) + Wait(i)
        #   This means Cumul(j) IS Arrival at j.
        #   AND Cumul(i) IS Arrival at i.
        #   Wait, if Cumul(i) is Arrival at i, then Service(i) happens AFTER Arrival.
        #   So Departure(i) = Arrival(i) + Service(i) + Wait(i)
        #   Arrival(j) = Departure(i) + Travel(i, j)
        #   Substitute: Arrival(j) = Arrival(i) + Service(i) + Wait(i) + Travel(i, j)
        #   This matches the transit callback logic: return Travel(i, j) + Service(i).
        #   So the current implementation is CORRECT for CumulVar = Arrival Time.
        #   We just need to ensure Service Time is added.
        
        # But wait, does OR-Tools automatically handle "Service Time" separately?
        # No, unless we use AddConstantDimension for service and link them?
        # Or simpler: The callback we wrote `total_time_callback` returns `time + service`.
        # This effectively models: "Cost to move from A to B includes processing A".
        # This is the standard way to model VRP with service times in OR-Tools.
        pass

        # 5. Set Time Windows
        for vehicle_id in range(max_daily):
            # Set Start Time Window (e.g. 9:00 - 10:00)
            time_dimension.CumulVar(routing.Start(vehicle_id)).SetRange(self.start_time_min, self.start_time_min + 60)
            
            # Set Duration Limit (End - Start <= max_daily_time)
            # Simplification: End Time <= Latest Start + max_daily_time
            # Latest Start = self.start_time_min + 60
            # So End Time <= self.start_time_min + 60 + max_daily_time
            # max_end_time = self.start_time_min + 60 + max_daily_time
            # time_dimension.CumulVar(routing.End(vehicle_id)).SetMax(max_end_time)
            
            # More accurate duration limit:
            # We want EndCumul - StartCumul <= max_daily_time
            # We can use a solver constraint for this exact relationship.
            # Note on Wait Time:
            # OR-Tools VRP with Time Windows implicitly handles wait time.
            # CumulVar represents "Arrival Time" (or Service Start).
            # If arrival < window.start, we wait.
            # The "End" CumulVar is the arrival time at the final Depot node.
            # So (End - Start) includes: Travel + Service + Wait (if any) + Return Travel.
            # This correctly enforces the total day duration including idle time.
            routing.solver().Add(
                time_dimension.CumulVar(routing.End(vehicle_id)) - 
                time_dimension.CumulVar(routing.Start(vehicle_id)) <= max_daily_time
            )
            
            # Allow 1h flexible start? 9:00-10:00.
            
            # End must be before 23:00?
            # time_dimension.CumulVar(routing.End(vehicle_id)).SetMax(23 * 60)

        # Node Time Windows
        for i in range(n_pois):
            index = manager.NodeToIndex(i + 1)
            p = pois[i]
            
            open_m = self._parse_time(p.open_time)
            close_m = self._parse_time(p.close_time)
            
            if open_m is not None:
                start_window = open_m + p.duration
            else:
                start_window = 0
            end_window = close_m if close_m is not None else 24 * 60
            
            # If no close time, assume late night?
            if end_window < start_window: end_window = 24 * 60 # Handle cross midnight? unlikely
            
            time_dimension.CumulVar(index).SetRange(start_window, end_window)
            
            # Add Best Visit Time Soft Penalty
            # This is the Key Feature requested!
            best_windows = self._parse_best_visit_time(p.best_visit_time)
            if best_windows:
                # We want to encourage visiting WITHIN these windows.
                # OR-Tools doesn't have "Soft Inside Window" directly, it has "Soft Upper/Lower Bound".
                # We can add a penalty for deviation.
                # If multiple windows, it's tricky. Let's take the first one or merge.
                # For simplicity, handle the first window.
                target_start, target_end = best_windows[0]
                
                # Penalty for being early
                # We want: if time < target_start, cost += (target_start - time) * penalty
                # if time > target_end, cost += (time - target_end) * penalty
                
                # However, OR-Tools SetSoftLowerBound adds cost if var < bound.
                # SetSoftUpperBound adds cost if var > bound.
                
                # This works perfectly!
                time_dimension.SetCumulVarSoftLowerBound(index, target_start, self.time_penalty_scale)
                time_dimension.SetCumulVarSoftUpperBound(index, target_end, self.time_penalty_scale)

        # 6. Search Parameters
        # Add Span Cost Coefficient to minimize total time (including wait time)
        # This is crucial: without this, the solver only minimizes travel time (Arc Cost),
        # potentially ignoring wait time optimization within the max_daily_time constraint.
        time_dimension.SetSpanCostCoefficientForAllVehicles(1)

        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = 5  # Limit search time
        search_parameters.solution_limit = 100 # Add solution limit to avoid long search in dense space
        search_parameters.log_search = self.verbose

        # 7. Solve
        solution = routing.SolveWithParameters(search_parameters)

        # 8. Extract Solution
        if not solution:
            self._log("OR-Tools failed to find a solution.")
            # Fallback suggestion logic or simplified message
            return {'days': [], 'warnings': ["无法找到满足所有约束的行程方案。请尝试放松时间窗限制、增加天数或减少景点数量（可尝试增加 max_daily_time 以包含路程和等待时间）。"]}

        result_days = []
        
        for vehicle_id in range(max_daily):
            index = routing.Start(vehicle_id)
            if routing.IsEnd(solution.Value(routing.NextVar(index))):
                continue # Empty route
                
            day_pois = []
            route_indices = []
            
            # Metrics
            day_dist = 0
            day_travel_time = 0
            day_wait_time = 0
            
            # Start time of the day
            start_time = solution.Min(time_dimension.CumulVar(index))
            
            # Iterate
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                next_index = solution.Value(routing.NextVar(index))
                next_node = manager.IndexToNode(next_index)
                
                # Time at current node (Arrival)
                arrival = solution.Min(time_dimension.CumulVar(index))
                
                if node_index != 0: # Skip Depot in POI list
                    poi_idx = node_index - 1
                    p = pois[poi_idx]
                    
                    # Wait time?
                    # arrival is when service starts. 
                    # If we arrived earlier than open time, the solver handled waiting?
                    # The CumulVar represents the time service STARTS.
                    # So if we arrived at 8:00 but open is 9:00, CumulVar is 9:00.
                    # The difference is wait time.
                    # But we don't have explicit "Arrival Time" variable, only "Service Start".
                    # We can infer wait time if we track previous departure.
                    
                    # Departure from previous
                    # prev_departure = prev_arrival + prev_service + travel
                    # wait = current_arrival - prev_departure
                    
                    # Let's store raw info first
                    day_pois.append({
                        'poi': p,
                        'arrival_min': arrival
                    })
                    route_indices.append(poi_idx)
                
                # Accumulate distance/time for metrics
                dist = dist_matrix_out[node_index][next_node]
                travel = time_matrix[node_index][next_node]
                
                day_dist += dist
                day_travel_time += travel
                
                index = next_index
                
            # Process POI details (format times)
            formatted_pois = []
            
            # Re-simulate to calculate exact arrival and wait times
            # OR-Tools gives us the service start time (arrival_min), but we need to know
            # if we arrived early and waited.
            # Start from the depot start time
            current_time = start_time
            # Re-calculate travel time to verify
            recalc_travel_time = 0
            recalc_wait_time = 0
            
            # The route includes Depot -> POI 1 -> ... -> POI N -> Depot
            # But day_pois only has POIs.
            # We need to trace the path again properly.
            
            # Let's use the indices we collected: route_indices (POI indices 0..N-1)
            # Node sequence: Depot(0) -> POI(route_indices[0]+1) -> ... -> Depot(0)
            
            prev_node_idx = 0 # Depot
            
            for i, poi_idx in enumerate(route_indices):
                curr_node_idx = poi_idx + 1
                p = pois[poi_idx]
                
                # Travel from prev to current
                travel = time_matrix[prev_node_idx][curr_node_idx]
                current_time += travel
                recalc_travel_time += travel
                
                # Arrival time at POI (physical arrival)
                arrival_at_poi = current_time
                
                # Check open time constraint
                # Service start time must be >= open_time
                # Also OR-Tools solution gave us the enforced service start time: item['arrival_min']
                # Let's use OR-Tools solution as the source of truth for "Service Start",
                # and derive wait time from that.
                
                service_start = day_pois[i]['arrival_min'] - p.duration
                if service_start < 0:
                    service_start = 0
                
                # Wait time
                wait = 0
                if service_start > arrival_at_poi:
                    wait = service_start - arrival_at_poi
                
                recalc_wait_time += wait
                
                # Verify best_visit_time
                best_windows = self._parse_best_visit_time(p.best_visit_time)
                warning = None
                if best_windows:
                    # Check if service_start overlaps with any window
                    # Simple check: is service_start within [start, end]?
                    # Or maybe partially overlaps? duration is p.duration
                    service_end = service_start + p.duration
                    
                    # We only check if we *start* within window or strictly inside?
                    # Usually "Best Visit Time" means "Be there during this time".
                    # Let's check if there is overlap.
                    is_good = False
                    for (w_start, w_end) in best_windows:
                        # Overlap: max(start, w_start) < min(end, w_end)
                        if max(service_start, w_start) < min(service_end, w_end):
                            is_good = True
                            break
                    
                    if not is_good:
                        # Format window for message
                        w_strs = []
                        for (s, e) in best_windows:
                             w_strs.append(f"{self._format_time(s)}-{self._format_time(e)}")
                        warning = f"未能安排在最佳时间 ({', '.join(w_strs)})"

                formatted_pois.append({
                    'id': p.id,
                    'name': p.name,
                    'lng': p.lng,
                    'lat': p.lat,
                    'duration': p.duration,
                    'open_time': p.open_time,
                    'close_time': p.close_time,
                    'best_visit_time': p.best_visit_time,
                    'arrival_time': self._format_time(service_start), # Display Service Start as Arrival for user
                    'leave_time': self._format_time(service_start + p.duration),
                    'time_window_ok': True,
                    'warning': warning
                })
                
                # Advance time: Service Start + Duration
                current_time = service_start + p.duration
                prev_node_idx = curr_node_idx

            # Return to Depot
            travel_home = time_matrix[prev_node_idx][0]
            current_time += travel_home
            recalc_travel_time += travel_home
            
            # Total time includes Travel + Wait + Visit
            # visit_time = sum(p.duration)
            visit_time = sum(p.duration for p in [x['poi'] for x in day_pois])
            total_time_final = recalc_travel_time + recalc_wait_time + visit_time
            
            result_days.append({
                'day': len(result_days) + 1,
                'pois': formatted_pois,
                'daily_distance': round(day_dist, 1),
                'travel_time': recalc_travel_time,
                'visit_time': visit_time,
                'wait_time': recalc_wait_time,
                'total_time': total_time_final,
                'geometry': [(p['lng'], p['lat']) for p in formatted_pois] # Simplified
            })

        result = {
            'days': result_days,
            'metrics': {'total_pois': n_pois}
        }
        
        # Global warnings for best visit time
        global_warnings = []
        missed_pois = []
        total_wait_time_all = 0
        max_wait_val = -1
        max_wait_day = None
        
        for day in result_days:
            w = day.get('wait_time', 0)
            total_wait_time_all += w
            if w > max_wait_val:
                max_wait_val = w
                max_wait_day = day['day']
                
            for p in day['pois']:
                if p.get('warning'):
                    missed_pois.append(p['name'])
        
        if missed_pois:
            # Deduplicate
            unique_missed = sorted(list(set(missed_pois)))
            count = len(unique_missed)
            
            if count > 3:
                names_str = "、".join(unique_missed[:3]) + f" 等 {count} 个"
            else:
                names_str = "、".join(unique_missed)
                
            msg = f"以下景点未能在最佳时间游览：{names_str}。这可能是由于行程时间紧张或开放时间冲突导致的，建议调整行程天数或放宽约束。"
            global_warnings.append(msg)

        if total_wait_time_all >= 60:
            hours = round(total_wait_time_all / 60, 1)
            msg = f"行程总等待时间较长（约 {hours} 小时）"
            
            # If wait time is concentrated in one day (> 60% of total)
            if max_wait_val > 0 and (max_wait_val / total_wait_time_all) > 0.6:
                msg += f"，主要集中在第 {max_wait_day} 天"
            
            msg += "，建议调整出发时间或景点顺序以优化效率。"
            # Suggest relaxing max_daily_time if it seems tight?
            # Or just general advice.
            # But user specifically asked for max_daily_time hint if they expected pure activity time.
            msg += "（注：每日最大时长约束包含路程与等待，如需更多游玩时间请尝试放宽 max_daily_time）"
            global_warnings.append(msg)
            
        if global_warnings:
            result['warnings'] = global_warnings
            
        return result
