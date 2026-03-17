<template>
  <div class="h-full w-full overflow-hidden bg-transparent p-6 sm:p-10 pt-32 sm:pt-36 font-sans text-[#1d1d1f] transition-opacity duration-700">
    <!-- Header: Refined with tighter tracking -->
    <div class="max-w-screen-xl mx-auto mb-10 flex flex-col md:flex-row md:items-end justify-between gap-6">
      <div class="animate-in fade-in slide-in-from-left duration-700">
        <h2 class="text-xl font-medium text-white mb-2 tracking-wide">{{ greeting }}</h2>
        <h1 class="text-6xl font-bold tracking-tighter text-white">{{ userName || '旅行者' }}</h1>
      </div>
      <div class="text-right hidden md:block opacity-60 hover:opacity-100 transition-opacity animate-in fade-in duration-1000">
        <p class="text-sm font-medium text-white bg-white/10 px-4 py-2 rounded-full border border-white shadow-sm inline-block backdrop-blur-sm">
          由 DeepSeek & 高德地图 强力驱动
        </p>
      </div>
    </div>

    <!-- Apple-Style Bento Grid (Asymmetrical 1-2-1 Layout) -->
    <div class="max-w-screen-xl mx-auto grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 auto-rows-auto">
      
      <!-- Column 1 (Left): News Feed (Vertical) -->
      <router-link 
        to="/news" 
        class="group lg:col-span-1 lg:row-span-2 bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 rounded-[2.5rem] p-8
               shadow-[0_12px_36px_rgba(15,23,42,0.45)] border border-white/40 backdrop-blur-2xl
               hover:shadow-[0_24px_50px_-12px_rgba(148,163,184,0.35)] hover:-translate-y-1
               active:scale-[0.98] transition-all duration-500 cubic-bezier(0.16, 1, 0.3, 1)
               relative overflow-hidden flex flex-col h-full min-h-[580px]"
      >
        <div class="relative z-10 flex flex-col h-full">
          <div class="flex items-center gap-3 mb-6">
            <div class="w-10 h-10 bg-white/10 text-white/80 rounded-xl flex items-center justify-center shadow-sm group-hover:bg-slate-600 group-hover:text-white transition-all duration-500 group-hover:scale-110 group-hover:rotate-6 group-hover:shadow-lg group-hover:shadow-[rgba(148,163,184,0.45)]">
               <img src="../assets/ic_newspaper3.svg" alt="News" class="w-6 h-6 [filter:brightness(0)_invert(1)] group-hover:[filter:brightness(0)_invert(1)] transition-all duration-500" />
            </div>
            <h3 class="text-xl font-bold tracking-tight text-white">每日资讯</h3>
          </div>
          
          <!-- Mini News Grid -->
          <div class="flex-1 grid grid-cols-1 gap-3 content-start">
             <div v-for="(item, index) in newsItems" :key="index" class="group/item bg-white/5 hover:bg-white/10 rounded-2xl p-4 border border-white/10 hover:border-white/20 shadow-sm hover:shadow-md transition-all duration-300 flex flex-row items-center gap-0 h-24 relative overflow-hidden">
                <!-- Decoration -->
                <div class="absolute -bottom-6 -right-2 w-16 h-16 bg-white/10 rounded-full opacity-0 scale-50 group-hover/item:opacity-50 group-hover/item:scale-150 transition-all duration-500"></div>
                
                <div class="flex-1 min-w-0 relative z-10 flex flex-col justify-center">
                  <div class="text-xs font-bold text-white/70 leading-snug group-hover/item:text-white transition-colors line-clamp-2">
                    {{ item.title }}
                  </div>
                </div>
             </div>
             <!-- Skeleton Loader if no news -->
             <div v-if="newsItems.length === 0" class="col-span-1 space-y-4">
                <div class="grid grid-cols-1 gap-3">
                   <div v-for="i in 4" :key="i" class="h-24 bg-slate-50 rounded-2xl animate-pulse border border-slate-100"></div>
                </div>
             </div>
          </div>
          
          <div class="mt-auto pt-6 flex items-center justify-start opacity-0 translate-y-8 group-hover:opacity-100 group-hover:translate-y-0 transition-all duration-700 ease-out delay-100">
             <div class="inline-flex items-center gap-2 px-6 py-3 bg-white/10 backdrop-blur-md rounded-full text-white/80 font-bold shadow-[0_4px_6px_-1px_rgba(148,163,184,0.2),0_2px_4px_-1px_rgba(148,163,184,0.08)] border border-white/25 hover:shadow-[0_10px_15px_-3px_rgba(148,163,184,0.35),0_4px_6px_-2px_rgba(148,163,184,0.16)] hover:-translate-y-0.5 active:translate-y-0 active:shadow-sm transition-all duration-200">
               <span>查看全部</span>
               <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
             </div>
          </div>
        </div>

        <div class="absolute bottom-0 left-0 w-32 h-32 bg-white/10 rounded-tr-[100px] -z-10 opacity-0 scale-50 origin-bottom-left group-hover:opacity-100 group-hover:scale-100 transition-all duration-700 ease-out"></div>
      </router-link>

      <!-- Column 2 & 3 (Center): Main Planner & Diary -->
      <div class="lg:col-span-2 lg:row-span-2 flex flex-col gap-6">
         <!-- 2.1 Planner Card (Large Hero) -->
        <router-link 
         to="/planner"
         class="group flex-1 bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 rounded-[3rem] p-8 
                shadow-[0_12px_36px_rgba(15,23,42,0.45)] border border-white/40 backdrop-blur-2xl
                hover:shadow-[0_32px_80px_-20px_rgba(148,163,184,0.35)] hover:scale-[1.01]
                active:scale-[0.98] transition-all duration-500 cubic-bezier(0.16, 1, 0.3, 1)
                relative overflow-hidden min-h-[380px]"
       >
         <div class="relative z-10 h-full w-full">
           <div class="absolute top-0 left-0">
            <div class="w-24 h-24 lg:w-28 lg:h-28 bg-white/10 border-2 border-white/30 rounded-[2rem] flex items-center justify-center 
                        shadow-sm group-hover:shadow-xl group-hover:shadow-blue-500/25
                        group-hover:bg-blue-500 group-hover:border-blue-400 group-hover:scale-110 group-hover:rotate-6 
                         transition-all duration-500 ease-out">
               <img src="../assets/ic_planning_coaching.svg" alt="Planning" 
                    class="w-14 h-14 lg:w-16 lg:h-16 drop-shadow-sm group-hover:drop-shadow-none 
                           [filter:brightness(0)_saturate(100%)_invert(29%)_sepia(90%)_saturate(4120%)_hue-rotate(210deg)_brightness(92%)_contrast(99%)] group-hover:[filter:brightness(0)_invert(1)] transition-all duration-500" />
             </div>
           </div>
           
          <div class="absolute bottom-4 left-0 text-white">
             <h3 class="text-3xl lg:text-4xl font-bold mb-4 tracking-tighter group-hover:text-blue-300 transition-colors">开始规划</h3>
             <p class="text-base text-white/70 font-medium leading-relaxed">
               通过多智能体协作系统，为您打造完美行<br>程。体验人工智能与地理大数据的极致融合
             </p>
           </div>
           
           <div class="absolute bottom-0 right-0 opacity-0 translate-y-6 translate-x-6 group-hover:opacity-100 group-hover:translate-y-0 group-hover:translate-x-0 transition-all duration-700 ease-out delay-100">
             <div class="inline-flex items-center gap-2 px-6 py-3 bg-white/10 backdrop-blur-md rounded-full text-blue-200 font-bold shadow-[0_4px_6px_-1px_rgba(59,130,246,0.2),0_2px_4px_-1px_rgba(59,130,246,0.06)] border border-white/25 hover:shadow-[0_10px_15px_-3px_rgba(59,130,246,0.35),0_4px_6px_-2px_rgba(59,130,246,0.12)] hover:-translate-y-0.5 active:translate-y-0 active:shadow-sm transition-all duration-200">
                <span class="drop-shadow-sm">立即开始</span>
                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="drop-shadow-sm"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>
              </div>
           </div>
         </div>
        <div class="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-bl-[100px] -z-10 opacity-0 scale-50 origin-top-right group-hover:opacity-100 group-hover:scale-100 transition-all duration-700 ease-out"></div>
       </router-link>

        <!-- 2.2 Diary Card (Wide Bar) -->
        <router-link 
          to="/diary" 
          class="group h-44 bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 rounded-[2.5rem] p-8 flex items-center justify-between
                 shadow-[0_12px_36px_rgba(15,23,42,0.45)] border border-white/40 backdrop-blur-2xl
                 hover:shadow-[0_24px_50px_-12px_rgba(148,163,184,0.35)] hover:-translate-y-1
                 active:scale-[0.98] transition-all duration-500 cubic-bezier(0.16, 1, 0.3, 1)
                 relative overflow-hidden"
        >
          <div class="flex items-center gap-6 z-10">
             <div class="w-20 h-20 bg-white/10 text-white/80 rounded-2xl flex items-center justify-center shadow-inner group-hover:bg-pink-500 group-hover:text-white transition-all duration-500 group-hover:scale-110 group-hover:rotate-6 group-hover:shadow-lg group-hover:shadow-[rgba(248,113,113,0.35)]">
                <img src="../assets/ic_gallery_discover.svg" alt="Diary" class="w-10 h-10 [filter:brightness(0)_saturate(100%)_invert(62%)_sepia(20%)_saturate(1520%)_hue-rotate(305deg)_brightness(95%)_contrast(96%)] group-hover:[filter:brightness(0)_invert(1)] transition-all duration-500" />
             </div>
             <div>
               <h3 class="text-2xl font-bold text-white mb-1">旅行日记</h3>
               <p class="text-white/70 font-medium">记录每个感动瞬间</p>
             </div>
          </div>
          
          <!-- Stat Box -->
          <div class="relative z-10 opacity-0 translate-y-6 translate-x-6 group-hover:opacity-100 group-hover:translate-y-0 group-hover:translate-x-0 transition-all duration-700 ease-out delay-100">
            <div class="relative bg-white/10 backdrop-blur-md rounded-xl px-4 py-4 border border-white/20 shadow-sm min-w-[110px] text-center before:content-[''] before:absolute before:inset-[-10px] before:rounded-[14px] before:bg-[rgba(248,113,113,0.18)] before:blur-xl before:opacity-0 group-hover:before:opacity-100 before:transition-opacity before:duration-500 before:z-[-1]">
              <div class="text-[10px] font-bold text-white/70 uppercase tracking-wider mb-1">已经种下</div>
              <div class="text-lg font-bold text-white">{{ diaries.length }} <span class="text-xs text-white/60 font-medium">棵</span></div>
            </div>
          </div>
          <div class="absolute bottom-0 right-0 w-28 h-28 bg-white/10 rounded-tl-[100px] -z-10 opacity-0 scale-50 origin-bottom-right group-hover:opacity-100 group-hover:scale-100 transition-all duration-700 ease-out"></div>
        </router-link>
      </div>

      <!-- Column 4 (Right): Profile & History (Stacked) -->
      <div class="lg:col-span-1 lg:row-span-2 flex flex-col gap-6">
        
        <!-- 3.1 Profile Card -->
        <router-link 
          to="/profile" 
          class="group flex-1 bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 rounded-[2.5rem] p-8
                 shadow-[0_12px_36px_rgba(15,23,42,0.45)] border border-white/40 backdrop-blur-2xl
                 hover:shadow-[0_24px_50px_-12px_rgba(148,163,184,0.35)] hover:-translate-y-1
                 active:scale-[0.98] transition-all duration-500 cubic-bezier(0.16, 1, 0.3, 1)
                 relative overflow-hidden flex flex-col justify-between"
        >
           <div class="relative z-10">
              <div class="mb-6">
                 <div class="w-12 h-12 bg-white/10 rounded-xl overflow-hidden flex items-center justify-center shadow-inner transition-all duration-500 group-hover:scale-110 group-hover:rotate-6 group-hover:shadow-lg group-hover:shadow-[rgba(45,212,191,0.35)] group-hover:ring-2 group-hover:ring-teal-300/70">
                    <img :src="avatarSrc" alt="Profile" class="w-full h-full object-cover" />
                 </div>
              </div>
             <h3 class="text-xl font-bold mb-2 text-white">个人中心</h3>
             <p class="text-white/70 text-sm font-medium">看山看水看自己</p>
           </div>
           <div class="absolute bottom-6 left-6 opacity-0 -translate-x-6 translate-y-6 group-hover:opacity-100 group-hover:translate-x-0 group-hover:translate-y-0 transition-all duration-700 ease-out delay-100">
             <div class="inline-flex items-center gap-2 px-4 py-2 bg-white/10 text-teal-200 text-xs font-black rounded-xl tracking-wide border border-white/25 shadow-sm backdrop-blur-md">
               <span>LV.{{ userLevel }}</span>
               <span class="text-teal-200/70">·</span>
               <span>{{ userLevelTitle }}</span>
             </div>
           </div>
           <div class="absolute top-0 right-0 w-28 h-28 bg-white/10 rounded-bl-[100px] -z-10 opacity-0 scale-50 origin-top-right group-hover:opacity-100 group-hover:scale-100 transition-all duration-700 ease-out"></div>
        </router-link>

        <!-- 3.2 History Card -->
        <router-link 
          to="/history" 
          class="group flex-1 bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 rounded-[2.5rem] p-8
                 shadow-[0_12px_36px_rgba(15,23,42,0.45)] border border-white/40 backdrop-blur-2xl
                 hover:shadow-[0_24px_50px_-12px_rgba(148,163,184,0.35)] hover:-translate-y-1
                 active:scale-[0.98] transition-all duration-500 cubic-bezier(0.16, 1, 0.3, 1)
                 relative overflow-hidden flex flex-col justify-between"
        >
           <div class="relative z-10">
             <div class="w-12 h-12 bg-white/10 text-white/80 rounded-xl flex items-center justify-center shadow-inner group-hover:bg-purple-500 group-hover:text-white transition-all duration-500 group-hover:scale-110 group-hover:rotate-6 group-hover:shadow-lg group-hover:shadow-[rgba(168,85,247,0.35)] mb-6">
                <img src="../assets/ic_public_calendar.svg" alt="History" class="w-6 h-6 [filter:brightness(0)_saturate(100%)_invert(49%)_sepia(65%)_saturate(1800%)_hue-rotate(256deg)_brightness(95%)_contrast(97%)] group-hover:[filter:brightness(0)_invert(1)] transition-all duration-500" />
              </div>
             <h3 class="text-xl font-bold mb-1 text-white">历史行程</h3>
             <p class="text-white/70 text-sm font-medium">回顾走过的足迹</p>
           </div>
           
          <div class="relative z-10 mt-2">
            <div v-if="historyPoints.length > 0" class="relative bg-white/10 backdrop-blur-md rounded-xl p-3 border border-white/20 shadow-sm mt-2 opacity-0 translate-y-6 group-hover:opacity-100 group-hover:translate-y-0 transition-all duration-700 ease-out delay-100 before:content-[''] before:absolute before:inset-[-10px] before:rounded-[14px] before:bg-[rgba(168,85,247,0.18)] before:blur-xl before:opacity-0 group-hover:before:opacity-100 before:transition-opacity before:duration-500 before:z-[-1]">
                <div class="text-[10px] font-bold text-white/70 uppercase tracking-wider mb-1">最近行程</div>
                <div class="text-sm font-bold text-white truncate">{{ historyPoints[0].city || '未知地点' }}</div>
                <div class="text-xs text-white/60 mt-0.5">{{ formatDate(historyPoints[0].date) }}</div>
              </div>
             <div v-else class="text-3xl font-bold text-white tracking-tighter mt-4">0 <span class="text-sm text-white/60 font-medium">次</span></div>
           </div>
           <div class="absolute bottom-0 right-0 w-28 h-28 bg-white/10 rounded-tl-[100px] -z-10 opacity-0 scale-50 origin-bottom-right group-hover:opacity-100 group-hover:scale-100 transition-all duration-700 ease-out"></div>
        </router-link>
      </div>

    </div>
    
    <!-- Footer: Clean & Subtle -->
    <div class="max-w-screen-xl mx-auto mt-16 text-center">
      <div class="w-12 h-1 px-1 bg-white/30 mx-auto rounded-full mb-6"></div>
      <p class="text-white/60 text-xs font-medium tracking-wide">
        &copy; 2026 智能旅游规划系统 · Designed by Apple Aesthetic
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { calculateLevel, getLevelTitle, getLevelProgress } from '../utils/level'

const userName = ref('')
const userAvatar = ref('')
const diaries = ref([])
const historyPoints = ref([])
const newsItems = ref([])

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1'

const userLevel = computed(() => calculateLevel(diaries.value.length))
const userLevelTitle = computed(() => getLevelTitle(userLevel.value))
const userLevelProgress = computed(() => getLevelProgress(diaries.value.length))

const avatarModules = import.meta.glob('../assets/touxiang/*.png', { eager: true })
const avatarList = Object.entries(avatarModules).map(([path, module]) => {
  return {
    name: path.split('/').pop(),
    path: module.default
  }
})
const getAvatarUrl = (avatarName) => {
  if (!avatarName) return ''
  if (avatarName.startsWith('http')) return avatarName
  const found = avatarList.find(a => a.name === avatarName)
  return found ? found.path : ''
}
const avatarSrc = computed(() => getAvatarUrl(userAvatar.value || '1.png') || avatarList[0]?.path || '')

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour >= 5 && hour < 11) return '早上好 😉'
  if (hour >= 11 && hour < 13) return '中午好 🥳'
  if (hour >= 13 && hour < 18) return '下午好 🤗'
  if (hour >= 18 && hour < 24) return '晚上好 ☺️'
  return '熬夜要保重 🌃'
})

const fetchHomeData = async () => {
  try {
    const token = localStorage.getItem('token')
    if (!token) return
    
    // Fetch diaries and history in parallel
    const [diaryRes, historyRes, newsRes, userRes] = await Promise.all([
      axios.get(`${API_URL}/diaries`, {
        headers: { Authorization: `Bearer ${token}` }
      }),
      axios.get(`${API_URL}/history/`, {
        headers: { Authorization: `Bearer ${token}` }
      }),
      axios.get(`${API_URL}/news/`, {
        headers: { Authorization: `Bearer ${token}` }
      }),
      axios.get(`${API_URL}/user/me`, {
        headers: { Authorization: `Bearer ${token}` }
      })
    ])
    
    diaries.value = diaryRes.data
    // Sort history by date descending to get the latest trip first
    historyPoints.value = historyRes.data.sort((a, b) => new Date(b.date) - new Date(a.date))
    // Get top 4 news items for the grid
    newsItems.value = newsRes.data.slice(0, 4)
    userName.value = userRes.data?.Name || userName.value
    userAvatar.value = userRes.data?.avatar || '1.png'
  } catch (error) {
    console.error('Failed to fetch home stats', error)
  }
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return `${date.getMonth() + 1}月${date.getDate()}日`
}

onMounted(() => {
  userName.value = localStorage.getItem('userName')
  fetchHomeData()
})
</script>

<style scoped>
/* SF style font smoothing */
.font-sans {
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Custom Scrollbar */
::-webkit-scrollbar {
  width: 10px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: #E2E8F0;
  border-radius: 10px;
  border: 3px solid #F5F5F7;
}
::-webkit-scrollbar-thumb:hover {
  background: #CBD5E1;
}

/* Animation utilities for entrance */
@keyframes fade-in { from { opacity: 0; } to { opacity: 1; } }
@keyframes slide-in-from-left { from { transform: translateX(-20px); } to { transform: translateX(0); } }

.animate-in {
  animation-duration: 0.5s;
  animation-fill-mode: both;
}
.fade-in { animation-name: fade-in; }
.slide-in-from-left { animation-name: slide-in-from-left; }
.animation-delay-200 { animation-delay: 0.2s; }
.animation-delay-500 { animation-delay: 0.5s; }
</style>
