#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown 旅游规划优化器
将 Markdown 格式的旅游内容转换为结构化、可视化的旅游规划
"""

import re
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import html


class TravelPlanner:
    """Markdown 旅游规划解析与优化器"""
    
    def __init__(self):
        self.raw_content = ""
        self.parsed_data = {}
        self.itinerary = []
        
    def load_markdown(self, content: str) -> 'TravelPlanner':
        """加载 Markdown 内容"""
        self.raw_content = content
        return self
    
    def load_from_file(self, filepath: str) -> 'TravelPlanner':
        """从文件加载 Markdown"""
        with open(filepath, 'r', encoding='utf-8') as f:
            self.raw_content = f.read()
        return self
    
    def parse(self) -> Dict:
        """
        解析 Markdown 内容，提取旅游相关信息
        """
        data = {
            'title': self._extract_title(),
            'destination': self._extract_destination(),
            'dates': self._extract_dates(),
            'budget': self._extract_budget(),
            'days': [],
            'tips': [],
            'transport': [],
            'accommodation': []
        }
        
        # 按天解析行程
        data['days'] = self._parse_itinerary_days()
        
        # 提取实用信息
        data['tips'] = self._extract_tips()
        data['transport'] = self._extract_transport()
        data['accommodation'] = self._extract_accommodation()
        
        self.parsed_data = data
        return data
    
    def _extract_title(self) -> str:
        """提取标题"""
        # 匹配 # 标题
        match = re.search(r'^#\s+(.+)$', self.raw_content, re.MULTILINE)
        return match.group(1).strip() if match else "未命名旅游规划"
    
    def _extract_destination(self) -> str:
        """提取目的地"""
        # 匹配 ## 目的地 或包含城市/地点的文本
        patterns = [
            r'##\s*目的地[：:]\s*(.+)',
            r'##\s*(.+?)旅游',
            r'目的地[：:]\s*(.+)',
            r'前往(.+?)[，。]',
        ]
        for pattern in patterns:
            match = re.search(pattern, self.raw_content)
            if match:
                return match.group(1).strip()
        return "未知目的地"
    
    def _extract_dates(self) -> Dict:
        """提取日期信息"""
        dates = {'start': None, 'end': None, 'duration': None}
        
        # 匹配日期格式
        date_patterns = [
            r'(\d{4}年\d{1,2}月\d{1,2}日).{0,10}(\d{4}年\d{1,2}月\d{1,2}日)',
            r'(\d{4}-\d{2}-\d{2}).{0,10}(\d{4}-\d{2}-\d{2})',
            r'(\d{1,2}月\d{1,2}日).{0,10}(\d{1,2}月\d{1,2}日)',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, self.raw_content)
            if match:
                dates['start'] = match.group(1)
                dates['end'] = match.group(2)
                break
        
        # 提取天数
        duration_match = re.search(r'(\d+)\s*天', self.raw_content)
        if duration_match:
            dates['duration'] = int(duration_match.group(1))
        
        return dates
    
    def _extract_budget(self) -> Dict:
        """提取预算信息"""
        budget = {'total': None, 'per_person': None, 'currency': 'CNY'}
        
        # 匹配预算格式
        patterns = [
            r'预算[：:]\s*约?\s*(\d+)\s*元',
            r'人均[：:]\s*约?\s*(\d+)\s*元',
            r'总预算[：:]\s*约?\s*(\d+)\s*元',
            r'费用[：:]\s*约?\s*(\d+)\s*元',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, self.raw_content)
            if match:
                amount = int(match.group(1))
                if '人均' in pattern or 'per' in pattern:
                    budget['per_person'] = amount
                else:
                    budget['total'] = amount
        
        return budget
    
    def _parse_itinerary_days(self) -> List[Dict]:
        """解析每日行程"""
        days = []
        
        # 匹配 ## 第X天 或 ### Day X 等格式
        day_patterns = [
            r'##\s*第\s*(\d+)\s*天[：:\s]*([^\n]*)',
            r'###\s*Day\s*(\d+)[：:\s]*([^\n]*)',
            r'##\s*Day\s*(\d+)[：:\s]*([^\n]*)',
        ]
        
        for pattern in day_patterns:
            day_headers = list(re.finditer(pattern, self.raw_content, re.IGNORECASE))
            
            for i, match in enumerate(day_headers):
                day_num = int(match.group(1))
                day_title = match.group(2).strip()
                
                # 提取当天内容
                start_pos = match.end()
                end_pos = day_headers[i + 1].start() if i + 1 < len(day_headers) else len(self.raw_content)
                day_content = self.raw_content[start_pos:end_pos]
                
                day_data = {
                    'day_number': day_num,
                    'title': day_title,
                    'activities': self._parse_activities(day_content),
                    'meals': self._extract_meals(day_content),
                    'transport': self._extract_day_transport(day_content),
                    'accommodation': self._extract_day_accommodation(day_content)
                }
                days.append(day_data)
            
            if days:
                break  # 如果找到天数，跳出循环
        
        return sorted(days, key=lambda x: x['day_number'])
    
    def _parse_activities(self, content: str) -> List[Dict]:
        """解析当天的活动"""
        activities = []
        
        # 匹配 - 或 * 开头的列表项
        activity_pattern = r'(?:^|\n)[\s]*[-*]\s*([^\n]+)'
        matches = re.finditer(activity_pattern, content)
        
        for match in matches:
            text = match.group(1).strip()
            if not text:
                continue
                
            # 提取时间
            time_match = re.match(r'(\d{1,2}[：:]\d{2})\s*[~-]\s*(\d{1,2}[：:]\d{2})', text)
            time_range = None
            if time_match:
                time_range = f"{time_match.group(1)}-{time_match.group(2)}"
                text = text[time_match.end():].strip()
            
            # 提取地点（【地点】或 (地点)）
            location_match = re.search(r'[【\[]([^】\]]+)[】\]]', text)
            location = location_match.group(1) if location_match else None
            
            # 提取标签（#标签）
            tags = re.findall(r'#(\S+)', text)
            
            activities.append({
                'time': time_range,
                'description': text,
                'location': location,
                'tags': tags
            })
        
        return activities
    
    def _extract_meals(self, content: str) -> Dict:
        """提取餐饮信息"""
        meals = {'breakfast': None, 'lunch': None, 'dinner': None}
        
        patterns = {
            'breakfast': [r'早餐[：:]\s*([^\n]+)', r'早[：:]\s*([^\n]+)'],
            'lunch': [r'午餐[：:]\s*([^\n]+)', r'午[：:]\s*([^\n]+)'],
            'dinner': [r'晚餐[：:]\s*([^\n]+)', r'晚[：:]\s*([^\n]+)']
        }
        
        for meal_type, meal_patterns in patterns.items():
            for pattern in meal_patterns:
                match = re.search(pattern, content)
                if match:
                    meals[meal_type] = match.group(1).strip()
                    break
        
        return meals
    
    def _extract_day_transport(self, content: str) -> List[str]:
        """提取当天交通"""
        transport = []
        pattern = r'交通[：:]\s*([^\n]+)'
        matches = re.findall(pattern, content)
        for match in matches:
            transport.extend([t.strip() for t in match.split('→')])
        return transport
    
    def _extract_day_accommodation(self, content: str) -> Optional[str]:
        """提取当天住宿"""
        patterns = [
            r'住宿[：:]\s*([^\n]+)',
            r'酒店[：:]\s*([^\n]+)',
            r'住[：:]\s*([^\n]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_tips(self) -> List[str]:
        """提取实用贴士"""
        tips = []
        # 匹配 ### 贴士 或 ## 注意事项 后的列表
        tip_section_patterns = [
            r'##\s*贴士[：:\s]*\n(.*?)(?=##|$)',
            r'##\s*注意事项[：:\s]*\n(.*?)(?=##|$)',
            r'##\s*温馨提示[：:\s]*\n(.*?)(?=##|$)',
        ]
        
        for pattern in tip_section_patterns:
            match = re.search(pattern, self.raw_content, re.DOTALL)
            if match:
                section = match.group(1)
                # 提取列表项
                items = re.findall(r'[-*]\s*([^\n]+)', section)
                tips.extend([item.strip() for item in items if item.strip()])
        
        return tips
    
    def _extract_transport(self) -> List[Dict]:
        """提取大交通信息"""
        transport = []
        # 匹配往返交通
        patterns = [
            r'去程[：:]\s*([^\n]+)',
            r'返程[：:]\s*([^\n]+)',
            r'大交通[：:]\s*([^\n]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, self.raw_content)
            if match:
                transport.append({
                    'type': '去程' if '去' in pattern else '返程',
                    'info': match.group(1).strip()
                })
        return transport
    
    def _extract_accommodation(self) -> List[Dict]:
        """提取住宿信息"""
        hotels = []
        pattern = r'[-*]\s*([^：:]+酒店|[^：:]+民宿|[^：:]+客栈)[：:]\s*([^\n]+)'
        matches = re.finditer(pattern, self.raw_content)
        for match in matches:
            hotels.append({
                'name': match.group(1).strip(),
                'info': match.group(2).strip()
            })
        return hotels
    
    def optimize(self) -> Dict:
        """
        优化旅游规划，添加智能建议
        """
        if not self.parsed_data:
            self.parse()
        
        optimized = self.parsed_data.copy()
        
        # 添加优化建议
        optimized['suggestions'] = self._generate_suggestions()
        
        # 计算时间分配
        optimized['time_analysis'] = self._analyze_time_allocation()
        
        # 预算分解
        if optimized.get('budget'):
            optimized['budget_breakdown'] = self._estimate_budget_breakdown()
        
        # 生成地图标记点
        optimized['map_points'] = self._extract_map_points()
        
        return optimized
    
    def _generate_suggestions(self) -> List[str]:
        """生成智能建议"""
        suggestions = []
        days = self.parsed_data.get('days', [])
        
        # 检查行程密度
        if days:
            avg_activities = sum(len(d['activities']) for d in days) / len(days)
            if avg_activities > 6:
                suggestions.append("⚠️ 每日活动较多（{}项），建议适当删减避免过度疲劳".format(round(avg_activities, 1)))
            elif avg_activities < 2:
                suggestions.append("💡 每日活动较少，可以考虑增加一些体验项目")
        
        # 检查餐饮安排
        has_meals = any(d.get('meals') and any(d['meals'].values()) for d in days)
        if not has_meals:
            suggestions.append("🍽️ 未找到餐饮安排，建议补充当地特色美食推荐")
        
        # 检查住宿
        has_accommodation = any(d.get('accommodation') for d in days)
        if not has_accommodation:
            suggestions.append("🏨 未找到住宿信息，建议提前预订酒店")
        
        # 检查交通
        if not self.parsed_data.get('transport'):
            suggestions.append("🚗 未找到大交通信息，建议补充往返航班/高铁信息")
        
        return suggestions
    
    def _analyze_time_allocation(self) -> Dict:
        """分析时间分配"""
        analysis = {'total_days': 0, 'activity_days': 0, 'rest_days': 0}
        
        days = self.parsed_data.get('days', [])
        analysis['total_days'] = len(days)
        
        for day in days:
            activity_count = len(day.get('activities', []))
            if activity_count == 0:
                analysis['rest_days'] += 1
            else:
                analysis['activity_days'] += 1
        
        return analysis
    
    def _estimate_budget_breakdown(self) -> Dict:
        """估算预算分解"""
        budget = self.parsed_data.get('budget', {})
        total = budget.get('total') or budget.get('per_person', 0) * 2  # 假设2人
        
        if not total:
            return {}
        
        # 典型旅游预算比例
        breakdown = {
            '交通（30%）': round(total * 0.30),
            '住宿（25%）': round(total * 0.25),
            '餐饮（20%）': round(total * 0.20),
            '门票/活动（15%）': round(total * 0.15),
            '购物/其他（10%）': round(total * 0.10),
            '总计': total
        }
        
        return breakdown
    
    def _extract_map_points(self) -> List[Dict]:
        """提取地图标记点"""
        points = []
        seen = set()
        
        for day in self.parsed_data.get('days', []):
            for activity in day.get('activities', []):
                location = activity.get('location')
                if location and location not in seen:
                    points.append({
                        'name': location,
                        'day': day['day_number'],
                        'type': 'attraction'
                    })
                    seen.add(location)
        
        return points
    
    def to_html(self, optimized: bool = True) -> str:
        """
        生成美观的 HTML 旅游规划
        """
        data = self.optimize() if optimized else self.parsed_data
        
        html_template = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(data.get('title', '旅游规划'))}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #333;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: rgba(255,255,255,0.95);
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 3px solid #667eea;
        }}
        .header h1 {{
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        .meta-info {{
            display: flex;
            justify-content: center;
            gap: 30px;
            flex-wrap: wrap;
            margin-top: 20px;
        }}
        .meta-item {{
            background: #f0f4ff;
            padding: 10px 20px;
            border-radius: 20px;
            font-size: 0.9em;
            color: #667eea;
        }}
        .day-card {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            border-left: 5px solid #667eea;
        }}
        .day-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}
        .day-title {{
            font-size: 1.5em;
            color: #667eea;
            font-weight: bold;
        }}
        .activity {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 10px;
            border-left: 3px solid #764ba2;
        }}
        .activity-time {{
            color: #667eea;
            font-weight: bold;
            font-size: 0.9em;
        }}
        .activity-location {{
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 2px 10px;
            border-radius: 10px;
            font-size: 0.8em;
            margin-left: 10px;
        }}
        .tag {{
            display: inline-block;
            background: #e3f2fd;
            color: #1976d2;
            padding: 2px 8px;
            border-radius: 5px;
            font-size: 0.75em;
            margin-right: 5px;
        }}
        .info-section {{
            background: #fff3e0;
            border-radius: 10px;
            padding: 20px;
            margin: 20px 0;
        }}
        .info-section h3 {{
            color: #e65100;
            margin-bottom: 10px;
        }}
        .suggestion {{
            background: #e8f5e9;
            border-left: 4px solid #4caf50;
            padding: 10px 15px;
            margin: 10px 0;
            border-radius: 0 5px 5px 0;
        }}
        .budget-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }}
        .budget-table td {{
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }}
        .budget-table td:first-child {{
            font-weight: bold;
            color: #667eea;
        }}
        .budget-table tr:last-child td {{
            border-top: 2px solid #667eea;
            border-bottom: none;
            font-weight: bold;
            font-size: 1.1em;
        }}
        @media print {{
            body {{ background: white; }}
            .container {{ box-shadow: none; max-width: 100%; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌍 {html.escape(data.get('title', '旅游规划'))}</h1>
            <div class="meta-info">
                <div class="meta-item">📍 {html.escape(data.get('destination', '未知目的地'))}</div>
                <div class="meta-item">📅 {html.escape(str(data.get('dates', {}).get('duration', '?')))} 天</div>
                {f'<div class="meta-item">💰 ¥{data["budget"].get("total", data["budget"].get("per_person", "?"))}</div>' if data.get('budget') else ''}
            </div>
        </div>
        
        {self._render_days_html(data.get('days', []))}
        
        {self._render_suggestions_html(data.get('suggestions', []))}
        
        {self._render_budget_html(data.get('budget_breakdown', {}))}
        
        {self._render_tips_html(data.get('tips', []))}
    </div>
</body>
</html>"""
        
        return html_template
    
    def _render_days_html(self, days: List[Dict]) -> str:
        """渲染每日行程 HTML"""
        if not days:
            return "<p>暂无行程数据</p>"
        
        html_parts = []
        for day in days:
            activities_html = ""
            for act in day.get('activities', []):
                time_str = f'<div class="activity-time">⏰ {html.escape(act["time"])}</div>' if act.get('time') else ''
                location_str = f'<span class="activity-location">📍 {html.escape(act["location"])}</span>' if act.get('location') else ''
                tags_str = ''.join([f'<span class="tag">#{html.escape(tag)}</span>' for tag in act.get('tags', [])])
                
                activities_html += f"""
                <div class="activity">
                    {time_str}
                    <div>{html.escape(act['description'])}{location_str}</div>
                    <div style="margin-top:5px;">{tags_str}</div>
                </div>"""
            
            meals = day.get('meals', {})
            meals_str = ""
            if any(meals.values()):
                meals_str = "<div style='margin-top:10px; font-size:0.9em; color:#666;'>"
                if meals.get('breakfast'): meals_str += f"🍳 早：{html.escape(meals['breakfast'])} "
                if meals.get('lunch'): meals_str += f"🍜 午：{html.escape(meals['lunch'])} "
                if meals.get('dinner'): meals_str += f"🍽️ 晚：{html.escape(meals['dinner'])}"
                meals_str += "</div>"
            
            html_parts.append(f"""
            <div class="day-card">
                <div class="day-header">
                    <div class="day-title">第 {day['day_number']} 天</div>
                    <div style="color:#999;">{html.escape(day.get('title', ''))}</div>
                </div>
                {activities_html}
                {meals_str}
                {f"<div style='margin-top:10px; color:#667eea;'>🏨 住宿：{html.escape(day['accommodation'])}</div>" if day.get('accommodation') else ''}
            </div>""")
        
        return '\n'.join(html_parts)
    
    def _render_suggestions_html(self, suggestions: List[str]) -> str:
        """渲染建议 HTML"""
        if not suggestions:
            return ""
        
        items = ''.join([f'<div class="suggestion">{html.escape(s)}</div>' for s in suggestions])
        return f"""
        <div class="info-section">
            <h3>💡 智能优化建议</h3>
            {items}
        </div>"""
    
    def _render_budget_html(self, budget: Dict) -> str:
        """渲染预算 HTML"""
        if not budget:
            return ""
        
        rows = ''.join([f'<tr><td>{k}</td><td>¥{v:,}</td></tr>' for k, v in budget.items()])
        return f"""
        <div class="info-section" style="background:#e8f5e9;">
            <h3 style="color:#2e7d32;">💰 预算分解建议</h3>
            <table class="budget-table">{rows}</table>
        </div>"""
    
    def _render_tips_html(self, tips: List[str]) -> str:
        """渲染贴士 HTML"""
        if not tips:
            return ""
        
        items = ''.join([f'<li style="margin:8px 0;">{html.escape(t)}</li>' for t in tips])
        return f"""
        <div class="info-section" style="background:#e3f2fd;">
            <h3 style="color:#1565c0;">📝 实用贴士</h3>
            <ul style="padding-left:20px;">{items}</ul>
        </div>"""
    
    def to_json(self, optimized: bool = True) -> str:
        """导出为 JSON"""
        data = self.optimize() if optimized else self.parsed_data
        return json.dumps(data, ensure_ascii=False, indent=2)
    
    def to_text(self, optimized: bool = True) -> str:
        """生成优化后的文本版本"""
        data = self.optimize() if optimized else self.parsed_data
        
        lines = [
            f"🌍 {data.get('title', '旅游规划')}",
            f"📍 目的地：{data.get('destination', '未知')}",
            f"📅 行程：{data.get('dates', {}).get('duration', '?')} 天",
            "=" * 50,
            ""
        ]
        
        for day in data.get('days', []):
            lines.append(f"第 {day['day_number']} 天 - {day.get('title', '')}")
            lines.append("-" * 30)
            
            for act in day.get('activities', []):
                time_str = f"[{act['time']}] " if act.get('time') else ""
                loc_str = f" @{act['location']}" if act.get('location') else ""
                lines.append(f"  {time_str}{act['description']}{loc_str}")
            
            meals = day.get('meals', {})
            if any(meals.values()):
                lines.append(f"  🍽️ 餐饮：早-{meals.get('breakfast','?')} 午-{meals.get('lunch','?')} 晚-{meals.get('dinner','?')}")
            
            if day.get('accommodation'):
                lines.append(f"  🏨 住宿：{day['accommodation']}")
            
            lines.append("")
        
        if data.get('suggestions'):
            lines.append("💡 优化建议：")
            for s in data['suggestions']:
                lines.append(f"  • {s}")
        
        return '\n'.join(lines)


# ==================== 使用示例 ====================

def demo():
    """演示：解析 Markdown 旅游规划"""
    
    sample_md = """# 杭州三日深度游

## 目的地：杭州
## 时间：2024年5月1日 - 5月3日（3天）
## 预算：人均 2000 元

### 大交通
- 去程：高铁 G1234 上海虹桥-杭州东 08:00-09:30
- 返程：高铁 G5678 杭州东-上海虹桥 18:00-19:30

### 住宿
- 西湖国宾馆：西湖区杨公堤18号，近西湖景区
- 全季酒店（西湖店）：龙翔桥附近，交通便利

---

## 第1天：西湖环湖游

**上午**
- 09:30-11:00 【断桥残雪】漫步白堤，欣赏西湖晨景 #西湖十景 #摄影
- 11:00-12:30 【平湖秋月】参观浙江省博物馆 #文化 #博物馆

**下午**
- 14:00-16:00 【雷峰塔】登塔俯瞰西湖全景 #地标 #观景
- 16:30-18:00 【苏堤春晓】骑行苏堤，感受西湖春意 #骑行 #自然风光

**晚上**
- 19:00-20:30 宋城千古情演出 #演出 #文化

餐饮：
- 早：酒店自助
- 午：楼外楼（西湖醋鱼、东坡肉）
- 晚：知味观（小笼包、猫耳朵）

住宿：西湖国宾馆

---

## 第2天：灵隐寺与茶文化

**上午**
- 08:00-11:00 【灵隐寺】祈福参禅，参观飞来峰石窟 #佛教文化 #古迹
- 11:30-12:30 【永福寺】品素斋，赏茶园风光

**下午**
- 14:00-16:00 【龙井村】体验采茶、炒茶，品明前龙井 #茶文化 #体验
- 16:30-18:00 【九溪烟树】徒步九溪十八涧 #徒步 #自然风光

餐饮：
- 早：灵隐寺素斋
- 午：龙井菜馆（龙井虾仁、叫化鸡）
- 晚：外婆家（杭帮菜）

住宿：西湖国宾馆

---

## 第3天：西溪湿地与河坊街

**上午**
- 09:00-12:00 【西溪湿地】乘船游览，感受城市湿地 #湿地 #生态

**下午**
- 14:00-16:00 【河坊街】逛南宋御街，购买特产 #购物 #古街
- 16:30-17:30 【南宋御街】品尝杭州小吃

餐饮：
- 早：酒店自助
- 午：西溪湿地内餐厅
- 晚：河坊街小吃（葱包桧、定胜糕）

---

## 贴士

- 西湖景区建议租公共自行车或乘坐观光车，步行较累
- 灵隐寺需购买两道门票（飞来峰+灵隐寺）
- 龙井村买茶注意辨别真伪，建议到正规茶庄
- 五一期间人流量大，建议提前预订酒店和门票
- 杭州地铁支持支付宝乘车码，无需购买实体票
"""
    
    # 创建规划器实例
    planner = TravelPlanner()
    planner.load_markdown(sample_md)
    
    # 解析并优化
    print("=" * 60)
    print("原始数据解析结果（JSON）：")
    print("=" * 60)
    print(planner.to_json(optimized=False))
    
    print("\n" + "=" * 60)
    print("优化后的旅游规划：")
    print("=" * 60)
    print(planner.to_text(optimized=True))
    
    # 生成 HTML 文件
    html_output = planner.to_html(optimized=True)
    with open('travel_plan.html', 'w', encoding='utf-8') as f:
        f.write(html_output)
    
    print("\n✅ HTML 文件已生成：travel_plan.html")
    print("   请在浏览器中打开查看可视化旅游规划")


if __name__ == "__main__":
    demo()