<template>
  <div class="h-full w-full overflow-y-auto bg-transparent p-6 sm:p-10 pt-32 sm:pt-36 font-sans text-white">
    <div class="max-w-7xl mx-auto">
      <!-- Header: App Store Style -->
      <div class="mb-12 border-b border-white/10 pb-8 animate-in fade-in slide-in-from-left duration-700">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="text-xs font-bold text-white/50 mb-1 tracking-widest uppercase">TODAY</h2>
            <h1 class="text-5xl font-extrabold tracking-tight text-white">
              Daily Picks
              <span class="text-white/50 font-medium ml-2 text-4xl">每日精选</span>
            </h1>
          </div>
          <div class="hidden md:block">
            <span class="inline-flex items-center justify-center w-10 h-10 rounded-full bg-white/10 text-white/60 border border-white/20">
               <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v20M2 12h20"/></svg>
            </span>
          </div>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="grid grid-cols-1 md:grid-cols-4 gap-8">
        <div v-for="i in 8" :key="i" class="apple-card p-8 h-64 animate-pulse flex flex-col justify-between bg-white/5 border border-white/10 backdrop-blur-2xl rounded-[2rem]">
          <div class="w-full h-4 bg-white/10 rounded-full mb-4"></div>
          <div class="w-3/4 h-4 bg-white/10 rounded-full mb-8"></div>
          <div class="space-y-3">
            <div class="w-full h-3 bg-white/10 rounded-full"></div>
            <div class="w-full h-3 bg-white/10 rounded-full"></div>
          </div>
        </div>
      </div>

      <!-- News Grid -->
      <div v-else class="pb-24">
        <!-- Featured Section (Top) -->
        <div v-if="newsItems.length > 0" class="mb-10">
          <a 
            :href="newsItems[0].link"
            target="_blank"
            class="group apple-card relative overflow-hidden transition-all duration-500 hover:scale-[1.01] hover:-translate-y-1 flex flex-col justify-between min-h-[400px] featured-card bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 border border-white/30 backdrop-blur-2xl"
          >
             <!-- Background Glows -->
             <div class="absolute inset-0 bg-gradient-to-br from-slate-900 to-slate-800 z-0">
                <div class="absolute top-0 right-0 w-[600px] h-[600px] bg-indigo-500/20 rounded-full blur-[120px] -translate-y-1/2 translate-x-1/3"></div>
                <div class="absolute bottom-0 left-0 w-[500px] h-[500px] bg-blue-500/10 rounded-full blur-[100px] translate-y-1/3 -translate-x-1/4"></div>
             </div>
             
             <div class="relative z-10 flex-1 flex flex-col p-8 md:p-12">
               <!-- Meta Header -->
               <div class="flex items-center gap-3 mb-6">
                 <span class="px-3 py-1 rounded-full bg-white/20 backdrop-blur-md text-white/90 text-[10px] font-bold tracking-widest uppercase border border-white/10 shadow-sm">
                   FEATURED
                 </span>
                 <span class="px-3 py-1 rounded-full text-[10px] font-bold tracking-widest uppercase border border-white/20 bg-transparent text-white/60">
                   {{ newsItems[0].source || 'AI NEWS' }}
                 </span>
               </div>
               
               <!-- Content -->
               <div class="flex-1 max-w-4xl">
                 <h3 class="font-bold leading-tight mb-6 transition-all duration-300 text-4xl md:text-6xl text-white tracking-tight drop-shadow-sm">
                   {{ newsItems[0].title }}
                 </h3>
                 
                 <p class="font-medium leading-relaxed text-lg md:text-xl text-white/70 line-clamp-3 max-w-3xl">
                   {{ newsItems[0].summary }}
                 </p>
               </div>
   
               <!-- Footer Action -->
               <div class="mt-10">
                 <span class="inline-flex items-center gap-2 px-8 py-4 rounded-full bg-white/90 text-slate-900 font-bold text-sm shadow-lg hover:bg-white hover:scale-105 active:scale-95 transition-all duration-300">
                     阅读全文
                     <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
                  </span>
               </div>
             </div>
          </a>
        </div>

        <!-- Waterfall Grid (Manual Flex Columns for Perfect Alignment) -->
         <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
           <div v-for="(colItems, colIndex) in newsColumns" :key="colIndex" class="flex flex-col gap-6">
             <div 
               v-for="(item, itemIndex) in colItems" 
               :key="item.id"
               class="relative"
               :class="[
                 (colIndex % 2 === 0 ? itemIndex % 2 === 0 : itemIndex % 2 !== 0) ? 'h-[400px]' : 'h-[260px]'
               ]"
               :style="item.shouldFloat ? {
                  animation: `float-slow-global ${item.floatDuration} ease-in-out infinite`,
                  animationDelay: item.floatDelay
                } : {}"
             >
              <a 
                 :href="item.link"
                 target="_blank"
                class="group apple-card block w-full h-full relative overflow-hidden transition-all duration-500 hover:scale-[1.02] hover:-translate-y-2 flex flex-col justify-between bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 border border-white/30 backdrop-blur-2xl hover:shadow-2xl"
               >
                 <!-- Decoration -->
                <div class="absolute -right-20 -bottom-20 w-48 h-48 bg-white/10 rounded-full blur-[60px] opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
       
                 <div class="relative z-10 flex-1 flex flex-col p-6 h-full overflow-hidden">
                   <!-- Meta Header -->
                   <div class="flex items-center justify-between mb-4 flex-shrink-0">
                    <span class="text-[10px] font-bold tracking-widest uppercase text-white/60 group-hover:text-blue-300 transition-colors">
                       {{ item.source || 'AI NEWS' }}
                     </span>
                    <span class="w-1.5 h-1.5 rounded-full bg-white/20 group-hover:bg-blue-400 transition-colors"></span>
                   </div>
                   
                   <!-- Content -->
                   <div class="flex-1 min-h-0 flex flex-col">
                    <h3 class="font-bold leading-tight mb-3 transition-all duration-300 text-lg text-white group-hover:text-blue-300 line-clamp-2 flex-shrink-0">
                       {{ item.title }}
                     </h3>
                     
                    <p class="font-medium leading-relaxed text-[13px] text-white/70 group-hover:text-white/80 transition-colors overflow-hidden text-ellipsis"
                        :class="(colIndex % 2 === 0 ? itemIndex % 2 === 0 : itemIndex % 2 !== 0) ? 'line-clamp-6' : 'line-clamp-3'"
                     >
                       {{ item.summary }}
                     </p>
                   </div>
       
                   <!-- Footer Action -->
                   <div class="mt-4 flex justify-end opacity-0 group-hover:opacity-100 transition-all duration-300 translate-y-2 group-hover:translate-y-0 flex-shrink-0">
                     <span class="text-xs font-bold text-blue-300 flex items-center gap-1">
                         Read More 
                         <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
                      </span>
                   </div>
                 </div>
               </a>
             </div>
           </div>
         </div>
      </div>

      
      <!-- Empty State -->
      <div v-if="!loading && newsItems.length === 0" class="text-center py-20 opacity-70">
        <p class="text-white/60 font-medium">暂时没有新闻数据，正在由 AI 搜集中...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import axios from 'axios';

const newsItems = ref([]);
const loading = ref(true);
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1';

// Calculate columns for perfect bottom alignment
const newsColumns = computed(() => {
  const items = newsItems.value.slice(1);
  const cols = [[], [], [], []];
  
  items.forEach((item, index) => {
    const colIndex = index % 4;
    cols[colIndex].push(item);
  });
  
  return cols;
});

const fetchNews = async () => {
  try {
    const token = localStorage.getItem('token');
    const response = await axios.get(`${API_URL}/news/`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    
    // Process items to add random float config
    newsItems.value = response.data.map(item => ({
      ...item,
      shouldFloat: Math.random() > 0.5, // 50% chance to float
      floatDuration: 4 + Math.random() * 4 + 's', // Random duration between 4-8s
      floatDelay: Math.random() * 2 + 's' // Random delay between 0-2s
    }));
  } catch (error) {
    console.error('Failed to fetch news:', error);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchNews();
});
</script>

<style>
@keyframes float-slow-global {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-12px); }
}
</style>

<style scoped>
.apple-card {
  border-radius: 1.5rem;
  box-shadow: 
    0 4px 6px -1px rgba(0, 0, 0, 0.02),
    0 2px 4px -1px rgba(0, 0, 0, 0.02),
    0 0 0 1px rgba(0, 0, 0, 0.05);
}

.featured-card {
  box-shadow: 
    0 20px 40px -10px rgba(0, 0, 0, 0.3),
    0 0 0 1px rgba(255, 255, 255, 0.1);
}
</style>
