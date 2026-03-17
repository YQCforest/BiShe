import os
import sys
import math

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if root not in sys.path:
    sys.path.append(root)

from app.agents.utils.optimizer import SmartRoutePlanner, POI


def scenario_basic():
    planner = SmartRoutePlanner()
    planner.enable_verbose(False)
    print("scenario_basic:start", flush=True)
    pois = [
        POI(id="1", name="A", lng=118.7800, lat=32.0400, duration=60),
        POI(id="2", name="B", lng=118.7900, lat=32.0410, duration=90),
        POI(id="3", name="C", lng=118.8000, lat=32.0420, duration=60),
        POI(id="4", name="D", lng=118.8050, lat=32.0350, duration=120),
    ]
    mat = planner.build_distance_matrix(pois)
    route = planner.solve_tsp_lkh(pois, mat, start_idx=0, end_idx=None)
    days = planner.split_into_days(route, pois, max_daily=2, max_daily_distance=20000)
    result = planner.plan(pois=pois, max_daily=2)
    print("basic_route", route, flush=True)
    print("basic_days", days, flush=True)
    print("basic_day_pois", [p["name"] for p in result["days"][0]["pois"]], flush=True)


def scenario_time_window():
    planner = SmartRoutePlanner()
    planner.enable_verbose(False)
    print("scenario_time_window:start", flush=True)
    pois = [
        POI(id="1", name="早开景点", lng=118.7800, lat=32.0400, duration=60, open_time="08:00", close_time="10:30"),
        POI(id="2", name="常规景点", lng=118.7900, lat=32.0410, duration=90, open_time="09:00", close_time="18:00"),
        POI(id="3", name="晚开景点", lng=118.8050, lat=32.0350, duration=60, open_time="10:30", close_time="19:00"),
    ]
    result = planner.plan(pois=pois, max_daily=3)
    flags = [p["time_window_ok"] for p in result["days"][0]["pois"]]
    times = [(p["arrival_time"], p["leave_time"]) for p in result["days"][0]["pois"]]
    print("time_window_ok", flags, flush=True)
    print("time_window_times", times, flush=True)


def scenario_tight_time_window():
    planner = SmartRoutePlanner()
    planner.enable_verbose(False)
    print("scenario_tight_time_window:start", flush=True)
    pois = [
        POI(id="1", name="紧窗A", lng=118.7800, lat=32.0400, duration=80, open_time="09:30", close_time="10:30"),
        POI(id="2", name="紧窗B", lng=118.7810, lat=32.0405, duration=60, open_time="10:00", close_time="11:00"),
        POI(id="3", name="紧窗C", lng=118.7820, lat=32.0410, duration=70, open_time="11:00", close_time="12:00"),
        POI(id="4", name="紧窗D", lng=118.7830, lat=32.0415, duration=50, open_time="12:00", close_time="12:50"),
        POI(id="5", name="紧窗E", lng=118.7840, lat=32.0420, duration=60, open_time="13:00", close_time="14:00"),
    ]
    result = planner.plan(pois=pois, max_daily=5)
    flags = [p["time_window_ok"] for p in result["days"][0]["pois"]]
    times = [(p["arrival_time"], p["leave_time"]) for p in result["days"][0]["pois"]]
    print("tight_time_window_ok", flags, flush=True)
    print("tight_time_window_times", times, flush=True)
    days = [len(day["pois"]) for day in result["days"]]
    print("tight_time_window_days", days, flush=True)


def scenario_ultimate():
    planner = SmartRoutePlanner()
    planner.enable_verbose(True)
    print("scenario_ultimate:start", flush=True)
    start = POI(id="start", name="Start", lng=118.7700, lat=32.0380, duration=0, open_time="09:00", close_time="09:30")
    end = POI(id="end", name="End", lng=118.8200, lat=32.0600, duration=0, open_time="18:00", close_time="20:00")
    pois = [
        POI(id="1", name="早窗A", lng=118.7720, lat=32.0390, duration=60, open_time="09:00", close_time="10:00"),
        POI(id="2", name="早窗B", lng=118.7740, lat=32.0400, duration=80, open_time="09:30", close_time="11:00"),
        POI(id="3", name="常规C", lng=118.7800, lat=32.0420, duration=90, open_time="10:00", close_time="18:00"),
        POI(id="4", name="常规D", lng=118.7880, lat=32.0440, duration=60, open_time="10:00", close_time="18:00"),
        POI(id="5", name="午窗E", lng=118.7960, lat=32.0460, duration=70, open_time="12:00", close_time="13:30"),
        POI(id="6", name="午窗F", lng=118.8000, lat=32.0480, duration=60, open_time="12:30", close_time="14:00"),
        POI(id="7", name="紧窗G", lng=118.8060, lat=32.0500, duration=80, open_time="14:00", close_time="15:00"),
        POI(id="8", name="晚窗H", lng=118.8120, lat=32.0520, duration=60, open_time="16:00", close_time="17:00"),
        POI(id="9", name="晚窗I", lng=118.8180, lat=32.0560, duration=50, open_time="17:00", close_time="18:30"),
        POI(id="10", name="常规J", lng=118.7850, lat=32.0360, duration=80, open_time="10:00", close_time="18:00"),
        POI(id="11", name="紧窗K", lng=118.7920, lat=32.0340, duration=70, open_time="11:30", close_time="12:30"),
        POI(id="12", name="常规L", lng=118.7980, lat=32.0380, duration=60, open_time="10:00", close_time="18:00"),
    ]
    result = planner.plan(pois=pois, start_poi=start, end_poi=end, max_daily=4)
    for i, day in enumerate(result["days"], start=1):
        names = [p["name"] for p in day["pois"]]
        ok_flags = [p["time_window_ok"] for p in day["pois"]]
        print(f"ultimate_day_{i}_count", len(day["pois"]), flush=True)
        print(f"ultimate_day_{i}_names", names, flush=True)
        print(f"ultimate_day_{i}_ok", ok_flags, flush=True)
    metrics = result.get("metrics", {})
    if metrics:
        print("ultimate_metrics", metrics, flush=True)


def scenario_heuristic():
    planner = SmartRoutePlanner()
    planner.enable_verbose(True)
    print("scenario_heuristic:start", flush=True)
    base_lng = 118.7800
    base_lat = 32.0400
    pois = []
    n = int(os.getenv("HEURISTIC_N", "18"))
    for i in range(n):
        angle = 2 * math.pi * i / 18
        lng = base_lng + math.cos(angle) * 0.03
        lat = base_lat + math.sin(angle) * 0.03
        pois.append(POI(id=str(i + 1), name=f"P{i+1}", lng=lng, lat=lat, duration=60))
    mat = planner.build_distance_matrix(pois)
    route = planner.solve_tsp_lkh(pois, mat, start_idx=0, end_idx=None)
    dist = 0.0
    for i in range(len(route) - 1):
        dist += mat[route[i]][route[i + 1]]
    print("heuristic_count", len(route), flush=True)
    print("heuristic_distance_m", round(dist, 1), flush=True)


if __name__ == "__main__":
    print("optimizer_test:start", flush=True)
    scenario_basic()
    scenario_time_window()
    scenario_tight_time_window()
    scenario_ultimate()
    if os.getenv("SKIP_HEURISTIC") != "1":
        scenario_heuristic()
