<template>
  <!-- Offset the pt-24 from App.vue by using -top-24 and ensuring height covers the gap -->
  <div class="absolute inset-x-0 -top-24 bottom-0 bg-[#f8fafc] flex flex-col overflow-hidden">
    <!-- Sophisticated Background Pattern -->
    <div class="absolute inset-0 opacity-[0.03] pointer-events-none z-10">
      <div class="absolute inset-0" style="background-image: radial-gradient(#6366f1 1px, transparent 1px); background-size: 40px 40px;"></div>
    </div>

    <!-- Sidebar Info Overlay (Glassmorphism) -->
    <div class="absolute left-10 top-32 z-40 max-w-[320px] pointer-events-none">
      <div class="bg-white/40 backdrop-blur-3xl p-8 rounded-[3rem] shadow-[0_24px_80px_rgba(0,0,0,0.06)] border border-white/80 pointer-events-auto hover:bg-white/60 transition-all duration-500 animate-float">
        <div class="flex items-center gap-4 mb-6">
          <div class="w-12 h-12 bg-indigo-50 text-indigo-600 rounded-2xl flex items-center justify-center shadow-inner">
            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          </div>
          <div>
            <h2 class="text-2xl font-black text-slate-900 tracking-tight">历史轨迹</h2>
            <p class="text-xs font-bold text-slate-500 tracking-[0.2em] uppercase">旅程锦绣</p>
          </div>
        </div>
        
        <!-- Text Carousel -->
        <div class="h-20 flex items-center">
          <transition name="text-slide" mode="out-in">
            <p :key="currentQuoteIndex" class="text-sm text-slate-700 leading-relaxed font-bold">
              {{ travelQuotes[currentQuoteIndex] }}
            </p>
          </transition>
        </div>
      </div>
    </div>

    <!-- Amap Container -->
    <div id="history-map" class="absolute inset-0 bg-slate-100 z-0"></div>

    <!-- Stats Panel (Bottom Right) -->
    <div class="absolute bottom-10 right-10 z-40 bg-zinc-900/90 backdrop-blur-2xl p-6 rounded-[2.5rem] shadow-2xl border border-white/10 flex items-center gap-10 min-w-[300px]">
      <div class="flex flex-col text-left">
        <span class="text-[10px] font-black text-indigo-400 tracking-[0.2em] uppercase mb-1">探索足迹</span>
        <div class="text-4xl font-black text-white tracking-tighter">{{ destinationsCount }}</div>
      </div>
      <div class="h-10 w-px bg-white/10"></div>
      <div class="flex flex-col text-left">
        <span class="text-[10px] font-black text-slate-400 tracking-[0.2em] uppercase mb-1">探索等级</span>
        <div class="text-lg font-bold text-white italic">{{ userLevelTitle }}</div>
      </div>
    </div>

    <!-- Loading Overlay -->
    <transition name="fade">
      <div v-if="loading" class="absolute inset-0 z-[100] bg-white flex flex-col items-center justify-center">
        <div class="relative w-24 h-24 mb-6">
          <div class="absolute inset-0 rounded-full border-4 border-slate-100"></div>
          <div class="absolute inset-0 rounded-full border-4 border-indigo-600 border-t-transparent animate-spin"></div>
        </div>
        <p class="text-slate-400 font-bold tracking-widest uppercase text-xs animate-pulse">正在初始化世界地图...</p>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref, computed } from 'vue';
import axios from 'axios';
import AMapLoader from '@amap/amap-jsapi-loader';
import { calculateLevel, getLevelTitle } from '../utils/level';

const historyPoints = ref([]);
const diaries = ref([]);
const loading = ref(true);
const destinationsCount = computed(() => historyPoints.value.length);

const userLevel = computed(() => calculateLevel(diaries.value.length));
const userLevelTitle = computed(() => getLevelTitle(userLevel.value));

// Carousel Logic
const currentQuoteIndex = ref(0);
const travelQuotes = [
  "探索您曾在地球上留下的每一份感动，地理围栏已自动为您同步。",
  "每一张照片，每一段文字，都是岁月长河中闪烁的星辰。",
  "旅行的意义不在于目的地，而在于沿途的风景和看风景的心情。",
  "所有的足迹都已汇集成书，等待您在未来的某一天翻阅。",
  "世界是一本书，从不旅行的人仅读了其中一页。"
];

let carouselTimer = null;

const startCarousel = () => {
  carouselTimer = setInterval(() => {
    currentQuoteIndex.value = (currentQuoteIndex.value + 1) % travelQuotes.length;
  }, 10000);
};

let map = null;
let markers = [];

const fetchHistoryData = async () => {
  try {
    const token = localStorage.getItem('token');
    const API_URL = import.meta.env.VITE_API_URL;
    
    // Parallel fetch for history and diaries
    const [historyRes, diaryRes] = await Promise.all([
      axios.get(`${API_URL}/history/`, {
        headers: { Authorization: `Bearer ${token}` }
      }),
      axios.get(`${API_URL}/diaries`, {
        headers: { Authorization: `Bearer ${token}` }
      })
    ]);
    
    historyPoints.value = historyRes.data;
    diaries.value = diaryRes.data;
    
    console.log('History data loaded:', historyPoints.value);
    
    if (map) {
      drawMarkers();
    }
  } catch (error) {
    console.error('Failed to fetch data:', error);
  } finally {
    loading.value = false;
  }
};

const drawMarkers = () => {
  if (!map || historyPoints.value.length === 0) return;

  // Clear existing markers
  map.remove(markers);
  markers = [];

  historyPoints.value.forEach(point => {
    const marker = new window.AMap.Marker({
      position: [point.PlaceLng, point.PlaceLat],
      content: `
        <div class="group relative cursor-pointer interactive-marker">
          <!-- Animated Red Flag SVG -->
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" 
               class="w-10 h-10 drop-shadow-[0_4px_12px_rgba(239,68,68,0.4)] transition-all duration-300 group-hover:scale-125 group-hover:-translate-y-2 active:scale-95">
            <path d="M4 15c1-1 4-1 5 0s4 1 5 0l6-3V3c-3 1-6 1-7 0s-4-1-5 0-4 1-5 0v18" 
                  stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" 
                  fill="#ef4444" fill-opacity="1"/>
            <circle cx="4" cy="21" r="1" fill="#475569"/>
          </svg>
          
          <!-- Hover Label (Liquid Glass) -->
          <div class="absolute -top-14 left-1/2 -translate-x-1/2 scale-0 group-hover:scale-100 transition-all duration-300 origin-bottom z-[60]">
            <div class="bg-slate-900 shadow-[0_12px_40px_rgba(0,0,0,0.3)] border border-white/20 text-white px-5 py-2.5 rounded-2xl whitespace-nowrap text-xs font-black tracking-tight flex items-center gap-2">
              <span class="w-2 h-2 bg-red-500 rounded-full animate-pulse"></span>
              ${point['活动名称'] || point.ActivityName || '旅行记录'}
            </div>
            <!-- Tooltip Arrow -->
            <div class="w-3 h-3 bg-slate-900 border-r border-b border-white/20 rotate-45 absolute -bottom-1.5 left-1/2 -translate-x-1/2"></div>
          </div>
        </div>
      `,
      offset: new window.AMap.Pixel(-20, -40),
      anchor: 'bottom-center'
    });

    marker.on('click', () => {
      map.setZoomAndCenter(14, [point.PlaceLng, point.PlaceLat], false, 1200);
    });

    markers.push(marker);
  });


  map.add(markers);
  
  // Set view to cover all points if multiple
  if (markers.length > 1) {
    map.setFitView();
  } else if (markers.length === 1) {
    map.setCenter([historyPoints.value[0].PlaceLng, historyPoints.value[0].PlaceLat]);
  }
};

const initMap = async () => {
  try {
    const AMap = await AMapLoader.load({
      key: import.meta.env.VITE_AMAP_KEY,
      version: "2.0",
      plugins: ["AMap.ControlBar"],
    });

    map = new AMap.Map("history-map", {
      viewMode: "3D",
      zoom: 3,
      center: [105, 34], // Center of China conceptually
      mapStyle: 'amap://styles/blue', // High-detail boundaries style
      showLabel: true,
      labelRejectMask: true
    });

    // Add Control Bar (Moved lower to avoid navbar overlap)
    map.addControl(new AMap.ControlBar({
      position: { top: '120px', right: '30px' }
    }));

    console.log("History Map initialized");
    fetchHistoryData();
  } catch (e) {
    console.error("Map init failed", e);
  }
};

onMounted(() => {
  initMap();
  startCarousel();
});

onUnmounted(() => {
  if (map) map.destroy();
  if (carouselTimer) clearInterval(carouselTimer);
});
</script>

<style scoped>


.fade-enter-active, .fade-leave-active {
  transition: opacity 0.8s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}

/* Text Slide Animation */
.text-slide-enter-active, .text-slide-leave-active {
  transition: all 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}
.text-slide-enter-from {
  opacity: 0;
  transform: translateY(10px);
}
.text-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

.animate-float {
  animation: float-y 3.2s ease-in-out infinite;
}

@keyframes float-y {
  0% { transform: translateY(0); }
  50% { transform: translateY(-6px); }
  100% { transform: translateY(0); }
}

#history-map {
  width: 100%;
  height: 100%;
}

/* Marker Hover Effects are handled via inline content classes in JS */

/* Overrides for Amap default styles to remove ugly blue border */
:deep(.amap-marker-content) {
  background-color: transparent !important;
  border: none !important;
  padding: 0 !important;
  box-shadow: none !important;
  white-space: normal !important;
}

:deep(.amap-marker-label) {
  border: none !important;
  background-color: transparent !important;
}

</style>
