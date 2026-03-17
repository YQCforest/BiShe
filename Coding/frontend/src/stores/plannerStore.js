import { defineStore } from 'pinia';
import { ref, watch, computed } from 'vue';

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1';

export const usePlannerStore = defineStore('planner', () => {
  // Chat State
  const messages = ref([]);
  const isLoading = ref(false);
  const loadingStatus = ref('');
  const progressPercent = ref(0);

  // Thinking State
  const thinkingOpen = ref(false);
  const thinkingSteps = ref([]);
  const currentDetailStep = ref('');
  const currentStage = ref('');

  // Map State
  const currentMapData = ref(null);

  // Simulation Interval (kept in store to survive view changes if we want to support background processing eventually)
  let simulationInterval = null;

  const microThoughts = {
    intent: [
      "正在分析用户语义...",
      "提取关键时间实体...",
      "识别目标地理位置...",
      "解析用户预算偏好...",
      "确认出行方式偏好...",
      "构建意图上下文..."
    ],
    scout: [
      "正在连接POI数据库...",
      "检索区域候选地点...",
      "计算地点热度评分...",
      "过滤低评分/无效数据...",
      "获取实时营业时间...",
      "分析用户历史评价...",
      "生成候选地点列表..."
    ],
    traffic: [
      "正在构建区域路网图...",
      "计算多点最优路径...",
      "估算各段通行时间...",
      "检查实时路况信息...",
      "优化公交换乘方案...",
      "生成交通建议概览..."
    ],
    guide: [
      "正在整合图文信息...",
      "生成地图标记数据...",
      "渲染Markdown格式...",
      "最终排版优化...",
      "准备输出回复..."
    ]
  };

  const stepLabelMap = {
    intent: '意图核对完成',
    scout: '地点检索完成',
    traffic: '路线规划完成',
    guide: '攻略整理完成'
  };

  const formatTime = () => new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });

  // Actions
  function setMapData(data) {
    currentMapData.value = data;
  }

  function clearMapData() {
    currentMapData.value = null;
  }

  function addMessage(msg) {
    messages.value.push(msg);
  }

  function resetChat() {
    messages.value = [];
    thinkingSteps.value = [];
    currentMapData.value = null;
    isLoading.value = false;
    progressPercent.value = 0;
    thinkingOpen.value = false;
    currentDetailStep.value = '';
    currentStage.value = '';
    if (simulationInterval) clearInterval(simulationInterval);
  }

  // Logic Helpers
  const sanitizeJsonText = (jsonText) => {
    return jsonText
      .replace(/,\s*([}\]])/g, '$1')      // Remove trailing commas: {a:1,} -> {a:1}
      .replace(/([{\[])\s*,/g, '$1');     // Remove leading commas: { ,a:1} -> {a:1}
  };

  const findJsonBlock = (text) => {
    const blocks = [];
    const locationsRegex = /["']locations["']/g;
    let match;

    while ((match = locationsRegex.exec(text)) !== null) {
      const lastIndex = match.index;
      let start = text.lastIndexOf('{', lastIndex);
      if (start === -1) continue;

      let depth = 0;
      let inString = false;
      let stringChar = '';
      let escaped = false;

      for (let i = start; i < text.length; i++) {
        const ch = text[i];
        if (inString) {
          if (escaped) { escaped = false; }
          else if (ch === '\\') { escaped = true; }
          else if (ch === stringChar) { inString = false; }
          continue;
        }
        if (ch === '"' || ch === "'") {
          inString = true;
          stringChar = ch;
          continue;
        }
        if (ch === '{') depth++;
        if (ch === '}') {
          depth--;
          if (depth === 0) {
            blocks.push({ jsonText: text.slice(start, i + 1), start, end: i + 1 });
            break;
          }
        }
      }
    }
    return blocks.length > 0 ? blocks[blocks.length - 1] : null;
  };

  const removeAllJsonBlocks = (text) => {
    if (!text) return "";
    let result = text;
    result = result.replace(/```json[\s\S]*?```/g, '');
    let safetyCounter = 0;
    while (safetyCounter < 5) {
      const block = findJsonBlock(result);
      if (!block) break;
      result = result.slice(0, block.start) + result.slice(block.end);
      safetyCounter++;
    }
    result = result.replace(/\{[^{}]*"location"\s*:\s*"[^"]*"[^{}]*\}/g, '');
    return result.trim();
  };

  const extractMapData = (text) => {
    const jsonBlockRegex = /```json([\s\S]*?)```/;
    const match = text.match(jsonBlockRegex);
    if (match) {
      try {
        return JSON.parse(sanitizeJsonText(match[1]));
      } catch (e) {
        console.warn("Markdown block parse failed", e);
      }
    }

    const jsonBlock = findJsonBlock(text);
    if (jsonBlock) {
      try {
        return JSON.parse(sanitizeJsonText(jsonBlock.jsonText));
      } catch (e) {
        console.warn("JSON block parse failed", e);
      }
    }

    const individualLocRegex = /\{[^{}]*"location"\s*:\s*"[^"]*"[^{}]*\}/g;
    const matches = text.match(individualLocRegex);
    if (matches && matches.length > 0) {
      const locations = [];
      for (const m of matches) {
        try {
          const loc = JSON.parse(sanitizeJsonText(m));
          if (loc.location) {
            if (!loc.name) loc.name = "未知地点";
            locations.push(loc);
          }
        } catch (e) {
          console.warn("Individual location parse failed", e);
        }
      }
      if (locations.length > 0) {
        return { locations };
      }
    }
    return null;
  };

  const normalizeLocations = (mapData) => {
    if (!mapData) return [];
    let locations = Array.isArray(mapData) ? mapData : mapData.locations;
    if (typeof locations === 'string') {
      try {
        locations = JSON.parse(sanitizeJsonText(locations));
      } catch {
        return [];
      }
    }
    locations = Array.isArray(locations) ? locations : [];
    if (locations.length === 0) return [];

    const parseDayValue = (value) => {
      if (typeof value === 'number') return value;
      if (typeof value === 'string') {
        const match = value.match(/\d+/);
        if (match) return Number(match[0]);
      }
      return NaN;
    };

    const looksLikeDayGroups = locations[0]?.day !== undefined && Array.isArray(locations[0]?.locations);
    if (looksLikeDayGroups) {
      return locations.map(group => {
        const dayValue = parseDayValue(group.day);
        const normalizedDay = Number.isFinite(dayValue) && dayValue > 0 ? dayValue : 1;
        return { ...group, day: normalizedDay };
      });
    }

    let currentDay = 1;
    return locations.map(loc => {
      const dayValue = parseDayValue(loc.day);
      if (Number.isFinite(dayValue) && dayValue > 0) {
        currentDay = dayValue;
        return { ...loc, day: dayValue };
      }
      return { ...loc, day: currentDay };
    });
  };

  const simulateThinking = (stage) => {
    if (simulationInterval) clearInterval(simulationInterval);

    const thoughts = microThoughts[stage] || [];
    let index = 0;

    simulationInterval = setInterval(() => {
      if (index >= thoughts.length) {
        clearInterval(simulationInterval);
        return;
      }

      const message = thoughts[index];
      currentDetailStep.value = message;

      thinkingSteps.value.push({
        type: 'detail',
        message: message,
        time: formatTime()
      });

      index++;
    }, 800 + Math.random() * 500);
  };

  async function sendMessage(userMsg) {
    if (!userMsg.trim() || isLoading.value) return;

    messages.value.push({ role: 'user', content: userMsg });

    isLoading.value = true;
    loadingStatus.value = '连接天外大脑...';
    progressPercent.value = 5;
    thinkingSteps.value = [];
    thinkingOpen.value = false;
    currentStage.value = '';
    currentDetailStep.value = '';
    if (simulationInterval) clearInterval(simulationInterval);

    const assistantMsgIndex = messages.value.push({
      role: 'assistant',
      content: '',
      loading: true,
      streaming: true
    }) - 1;

    let fullContent = '';
    let mapDataReceived = false;

    try {
      const history = messages.value.slice(0, -1).slice(-10).map(m => ({
        role: m.role,
        content: m.content
      }));

      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMsg,
          history: history
        })
      });

      if (!response.ok) throw new Error(`Server returned ${response.status}`);

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        buffer += chunk;

        const events = buffer.split('\n\n');
        buffer = events.pop();

        for (const event of events) {
          if (!event.trim()) continue;

          const lines = event.split('\n');
          let data = '';
          let eventType = 'message';

          for (const line of lines) {
            if (line.startsWith('event:')) eventType = line.replace('event:', '').trim();
            if (line.startsWith('data:')) data = line.replace('data:', '').trim();
          }

          if (!data) continue;

          try {
            const parsed = JSON.parse(data);

            if (eventType === 'map_data') {
              // Dedicated map data channel — immediately parse and set
              console.log('[plannerStore] Received map_data event:', parsed.content?.substring(0, 100));
              const mapPayload = extractMapData(parsed.content);
              const locs = normalizeLocations(mapPayload);
              if (locs.length > 0) {
                console.log('[plannerStore] ✅ Map data set from map_data event:', locs.length, 'locations');
                setMapData(locs);
                messages.value[assistantMsgIndex].hasMap = true;
                mapDataReceived = true;
              }
            } else if (eventType === 'text') {
              fullContent += parsed.content;
              let displayContent = fullContent;
              displayContent = displayContent.replace(/```json[\s\S]*?(?:```|$)/g, '⏳ _正在生成地图数据..._');
              displayContent = displayContent.replace(/\{[\s\S]*?"locations"[\s\S]*?(?:\}|$)/g, '⏳ _地理位置解析中..._');

              messages.value[assistantMsgIndex].content = displayContent;
              messages.value[assistantMsgIndex].loading = false;
            } else if (eventType === 'progress') {
              const node = parsed.node;
              const statusMap = {
                'intent': '正在核对您的意图...',
                'scout': '正在检索最佳地点...',
                'traffic': '正在规划出行路线...',
                'guide': '正在整理终极攻略...'
              };
              if (statusMap[node]) {
                loadingStatus.value = statusMap[node];
                progressPercent.value = node === 'intent' ? 20 : (node === 'scout' ? 45 : (node === 'traffic' ? 75 : 90));
                currentStage.value = node;
                const stepLabel = stepLabelMap[node];

                const lastMajor = thinkingSteps.value.filter(s => s.type === 'major').pop();
                if (stepLabel && (!lastMajor || lastMajor.message !== stepLabel)) {
                  thinkingSteps.value.push({
                    type: 'major',
                    status: 'done',
                    message: stepLabel,
                    time: formatTime()
                  });
                }

                simulateThinking(node);
              }
            } else if (eventType === 'end') {
              if (simulationInterval) clearInterval(simulationInterval);
              currentDetailStep.value = '';
              progressPercent.value = 100;
              loadingStatus.value = '规划完成';
              currentStage.value = 'guide';
              thinkingSteps.value.push({ type: 'major', status: 'done', message: '规划完成', time: formatTime() });
            }
          } catch (e) {
            console.warn("JSON parse error in stream line", e);
          }
        }
      }

      messages.value[assistantMsgIndex].loading = false;
      messages.value[assistantMsgIndex].streaming = false;

      if (fullContent) {
        // Only extract map data from fullContent if not already received via map_data event
        if (!mapDataReceived) {
          console.log('[plannerStore] Attempting map data extraction from fullContent (len=' + fullContent.length + ')');
          const mapData = extractMapData(fullContent);
          const locations = normalizeLocations(mapData);
          if (locations.length > 0) {
            console.log('[plannerStore] ✅ Found map data in fullContent:', locations.length, 'locations');
            setMapData(locations);
            messages.value[assistantMsgIndex].hasMap = true;
          } else {
            console.warn('[plannerStore] ⚠️ No map data found in fullContent');
          }
        } else {
          console.log('[plannerStore] Map data already received via map_data event, skipping extraction');
        }

        let cleanedContent = removeAllJsonBlocks(fullContent);
        if (cleanedContent.endsWith(',')) {
          cleanedContent = cleanedContent.slice(0, -1).trim();
        }
        messages.value[assistantMsgIndex].content = cleanedContent;
      } else {
        messages.value[assistantMsgIndex].content = "未收到有效回复，请重试。";
      }

    } catch (error) {
      console.error("Streaming error", error);
      messages.value[assistantMsgIndex].content = "抱歉，连接服务器或处理请求时出现了错误。";
      messages.value[assistantMsgIndex].loading = false;
      thinkingSteps.value.push({ type: 'major', status: 'error', message: '连接异常', time: formatTime() });
    } finally {
      isLoading.value = false;
      if (simulationInterval) clearInterval(simulationInterval);
      setTimeout(() => { progressPercent.value = 0; }, 1000);
    }
  }

  // Persistence Logic
  const savedState = localStorage.getItem('planner-state');
  if (savedState) {
    try {
      const parsed = JSON.parse(savedState);
      messages.value = parsed.messages || [];
      isLoading.value = false;
      loadingStatus.value = '';
      progressPercent.value = 0;
      thinkingOpen.value = parsed.thinkingOpen || false;
      thinkingSteps.value = parsed.thinkingSteps || [];
      currentMapData.value = parsed.currentMapData || null;
    } catch (e) {
      console.error('Failed to load planner state', e);
    }
  }

  watch(
    [messages, thinkingOpen, thinkingSteps, currentMapData],
    () => {
      const stateToSave = {
        messages: messages.value,
        thinkingOpen: thinkingOpen.value,
        thinkingSteps: thinkingSteps.value,
        currentMapData: currentMapData.value
      };
      localStorage.setItem('planner-state', JSON.stringify(stateToSave));
    },
    { deep: true }
  );

  return {
    messages,
    isLoading,
    loadingStatus,
    progressPercent,
    thinkingOpen,
    thinkingSteps,
    currentDetailStep,
    currentStage,
    currentMapData,
    setMapData,
    clearMapData,
    addMessage,
    resetChat,
    sendMessage
  };
});
