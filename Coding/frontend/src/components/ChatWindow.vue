<template>
  <div class="flex flex-col h-full bg-transparent text-white">
    <!-- Dynamic Island Container -->
    <div 
      class="absolute top-4 left-1/2 -translate-x-1/2 z-50 flex flex-col items-center pointer-events-none w-full max-w-[500px]"
    >
      <div 
        @mouseenter="handleIslandMouseEnter"
        @mouseleave="handleIslandMouseLeave"
        @click="toggleIsland"
        class="pointer-events-auto bg-[#0a0a0a]/90 backdrop-blur-2xl border border-white/10 shadow-2xl flex flex-col overflow-hidden transition-all duration-[400ms] ease-[cubic-bezier(0.23,1,0.32,1)] cursor-pointer ring-1 ring-white/5 will-change-transform"
        :class="[
          isIslandExpanded ? 'rounded-[2rem] w-full p-4' : 'rounded-full w-auto py-2 px-4 shadow-black/50 hover:bg-black/90'
        ]"
      >
        
        <!-- Collapsed / Header View -->
        <div class="flex items-center gap-3 w-full" :class="[isIslandExpanded ? 'justify-between' : 'justify-center min-w-[120px]']">
          <div class="flex items-center gap-2">
            <!-- Icon -->
            <div class="relative flex items-center justify-center w-5 h-5 shrink-0">
              <span class="absolute w-full h-full rounded-full border-2 border-white/20"></span>
              <span v-if="isLoading" class="absolute w-full h-full rounded-full border-2 border-indigo-400 border-t-transparent animate-spin"></span>
              <svg v-else xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" class="text-white" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
            </div>
            
            <!-- Dynamic Text -->
            <div class="flex flex-col min-w-0 justify-center h-5" :class="isIslandExpanded ? 'flex-1' : ''">
              <span class="text-[13px] font-bold text-white/90 truncate transition-colors leading-none" :class="{'animate-pulse text-indigo-200': isLoading}">
                {{ isLoading ? loadingStatus : '思考完成' }}
              </span>
            </div>
            
            <!-- Progress / Status (Collapsed mode only, or right aligned) -->
            <div class="flex items-center gap-2" v-if="!isIslandExpanded && isLoading">
               <span class="text-xs font-bold text-indigo-300 tabular-nums">{{ progressPercent }}%</span>
            </div>
          </div>
          
          <!-- End Controls (Expanded Mode) -->
          <div class="flex items-center gap-2 shrink-0 transition-opacity duration-300" :class="isIslandExpanded ? 'opacity-100' : 'opacity-0 hidden'">
            <button 
              @click.stop="resetChat" 
              class="w-8 h-8 rounded-full bg-white/10 hover:bg-red-500/20 hover:text-red-400 text-white/60 flex items-center justify-center transition-all duration-300"
              title="清除历史记录"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>
            </button>
          </div>
        </div>

        <!-- Progress Bar (Only visible when expanding/loading) -->
        <div 
          class="w-full bg-white/10 rounded-full overflow-hidden transition-all duration-[400ms] ease-[cubic-bezier(0.23,1,0.32,1)]"
          :class="(isIslandExpanded && isLoading) ? 'h-1.5 opacity-100 mt-3' : 'h-0 opacity-0 mt-0'"
        >
          <div 
            class="h-full bg-gradient-to-r from-blue-500 via-indigo-500 to-purple-500 transition-all duration-[400ms] ease-[cubic-bezier(0.23,1,0.32,1)]"
            :style="{ width: `${progressPercent}%` }"
          ></div>
        </div>
        
        <!-- Expanded Details (Thinking Steps) -->
        <div 
          class="w-full grid transition-all duration-[400ms] ease-[cubic-bezier(0.23,1,0.32,1)] px-1"
          :class="isIslandExpanded ? 'grid-rows-[1fr] mt-3 opacity-100' : 'grid-rows-[0fr] mt-0 opacity-0'"
        >
          <div class="overflow-hidden min-h-0">
            <div class="max-h-56 overflow-y-auto pr-2 scrollbar-thin scrollbar-thumb-white/20 scrollbar-track-transparent" ref="thinkingContainer">
            <div class="flex flex-col space-y-3 pb-2 pt-1">
              <div v-if="thinkingSteps.length === 0 && !isLoading" class="text-center text-xs text-white/40 py-4">
                暂无思考过程
              </div>
              <div v-for="(step, idx) in thinkingSteps" :key="idx" class="flex gap-3 items-start animate-fade-in-up" :style="{ animationDelay: `${idx * 50}ms` }">
                <!-- Step Icon -->
                <div class="shrink-0 mt-0.5">
                  <div v-if="step.type === 'major'" class="w-5 h-5 rounded-full bg-white/10 flex items-center justify-center text-white border border-white/5">
                    <svg v-if="step.status === 'done'" xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
                    <div v-else class="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-pulse"></div>
                  </div>
                  <div v-else class="w-5 h-5 flex items-center justify-center">
                    <div class="w-1 h-1 rounded-full bg-white/30"></div>
                  </div>
                </div>
                
                <!-- Step Content -->
                <div class="flex-1 min-w-0 flex justify-between items-center gap-2">
                  <span :class="[
                    'text-[13px] truncate',
                    step.type === 'major' ? 'font-bold text-white/90' : 'font-medium text-white/60'
                  ]">
                    {{ step.message }}
                  </span>
                  <span class="text-[10px] text-white/40 tabular-nums shrink-0 bg-white/5 px-1.5 py-0.5 rounded-md">{{ step.time }}</span>
                </div>
              </div>
              
              <!-- Current Detail Step -->
              <div v-if="currentDetailStep && isLoading" class="flex gap-3 items-center opacity-70">
                <div class="w-5 h-5 flex items-center justify-center shrink-0">
                  <div class="w-1.5 h-1.5 rounded-full bg-blue-400 animate-ping"></div>
                </div>
                <span class="text-xs font-medium text-blue-300 truncate">{{ currentDetailStep }}</span>
              </div>
            </div>
          </div>
          </div>
        </div>
        
      </div>
    </div>

    <!-- Messages Area -->
    <div class="flex-1 overflow-y-auto p-6 pb-32 space-y-6 scrollbar-thin scrollbar-thumb-white/10 scrollbar-track-transparent" ref="messagesContainer">
      <!-- Empty State -->
      <div v-if="messages.length === 0" class="h-full flex flex-col items-center justify-center text-center p-8 animate-fade-in-up">
        <div class="w-20 h-20 rounded-[2rem] bg-white/10 border border-white/10 flex items-center justify-center mb-8 text-blue-300 shadow-glass">
          <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" x2="12" y1="17" y2="17.01"/></svg>
        </div>
        <h2 class="text-2xl font-bold text-white mb-3 tracking-tight">想去哪里探索？</h2>
        <p class="text-white/60 text-base max-w-xs leading-relaxed mb-10">输入目的地，为您一键规划行程、交通与天气建议。</p>
        
        <div class="flex flex-wrap gap-3 justify-center max-w-md">
          <button @click="handleSetInput('帮我规划一个北京一日游')" class="px-5 py-2.5 bg-white/10 border border-white/10 hover:border-blue-300/70 hover:bg-white/20 hover:text-white rounded-2xl text-sm font-medium text-white/80 transition-all duration-300 shadow-sm hover:shadow-md hover:-translate-y-0.5 cursor-pointer">🏙️ 北京一日游规划</button>
          <button @click="handleSetInput('寻找上海最好喝的咖啡馆')" class="px-5 py-2.5 bg-white/10 border border-white/10 hover:border-blue-300/70 hover:bg-white/20 hover:text-white rounded-2xl text-sm font-medium text-white/80 transition-all duration-300 shadow-sm hover:shadow-md hover:-translate-y-0.5 cursor-pointer">☕ 上海最佳咖啡馆</button>
          <button @click="handleSetInput('西湖附近有哪些博物馆？')" class="px-5 py-2.5 bg-white/10 border border-white/10 hover:border-blue-300/70 hover:bg-white/20 hover:text-white rounded-2xl text-sm font-medium text-white/80 transition-all duration-300 shadow-sm hover:shadow-md hover:-translate-y-0.5 cursor-pointer">🏛️ 西湖博物馆检索</button>
        </div>
      </div>

      <div 
        v-for="(msg, index) in messages" 
        :key="index" 
        :class="[
          'max-w-[85%] px-6 py-4 text-[15px] leading-7 shadow-sm transition-all duration-300 animate-slide-in group mt-12',
          msg.role === 'user' 
            ? 'bg-gradient-to-br from-blue-600 to-indigo-600 text-white self-end ml-auto rounded-3xl rounded-tr-md shadow-blue-500/20' 
            : 'bg-white/10 border border-white/10 text-white/80 self-start rounded-3xl rounded-tl-md shadow-sm backdrop-blur-sm'
        ]"
      >
        <!-- Markdown Content -->
        <div v-if="msg.role === 'assistant'" class="relative">
          <div v-html="renderMarkdown(msg.content)" class="prose prose-sm max-w-none prose-invert prose-headings:font-bold prose-headings:text-white prose-p:text-white/80 prose-a:text-blue-300 prose-strong:text-white prose-li:text-white/80"></div>
          
          <!-- Map Badge -->
          <div v-if="msg.hasMap" class="mt-4 flex items-center gap-2 px-3 py-1.5 bg-white/10 border border-white/10 rounded-xl text-[11px] font-bold text-blue-300 animate-in fade-in slide-in-from-bottom-1 duration-500">
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21 3 6"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg>
            地图已更新
          </div>
        </div>
        <div v-else>{{ msg.content }}</div>
        
        <!-- Loading Dots (Only show when connecting/waiting for first chunk) -->
        <div v-if="msg.loading && !msg.content" class="flex items-center gap-3 mt-2 h-6 opacity-90">
          <div class="flex gap-1.5">
            <span class="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce"></span>
            <span class="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce delay-100"></span>
            <span class="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce delay-200"></span>
          </div>
        </div>
      </div>
    </div>

    <!-- Input Area (Floating Glass) -->
    <div class="absolute bottom-6 left-4 right-4 z-20 transition-all duration-500 ease-out focus-within:-translate-y-1.5">
      <div class="relative bg-white/10 backdrop-blur-xl rounded-3xl p-2 shadow-2xl shadow-blue-900/5 transition-all duration-500 focus-within:shadow-blue-900/20 focus-within:bg-white/15 colorful-border-btn">
        <div class="flex items-center gap-2">
          <input 
            v-model="inputText" 
            @keyup.enter="handleSendMessage"
            type="text" 
            placeholder="告诉我您的旅行计划..." 
            class="flex-1 bg-transparent border-none outline-none text-white placeholder-white/50 text-[15px] font-medium px-4 py-3 min-w-0"
            :disabled="isLoading"
            ref="inputRef"
          />
          <button 
            @click="handleSendMessage" 
            :disabled="isLoading || !inputText.trim()"
            class="p-2 bg-gradient-to-br from-blue-600 to-indigo-600 text-white rounded-2xl hover:shadow-lg hover:shadow-blue-600/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-300 active:scale-95 flex-shrink-0"
          >
            <!-- Custom Rocket Icon: White Stroke Only -->
            <svg version="1.1" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 396.821 396.821" class="w-6 h-6" fill="none" stroke="white" stroke-width="11">
              <g><g><g><path d="M394.583,8.054c-0.422-3.413-3.11-6.101-6.522-6.523c-30.748-3.803-62.477-0.488-91.767,9.583 c-29.293,10.072-56.355,26.973-78.258,48.876l-49.983,49.983l-72.149,9.305c-1.645,0.212-3.172,0.963-4.345,2.135l-69.563,69.563 c-1.969,1.969-2.685,4.868-1.858,7.528c0.825,2.66,3.058,4.643,5.796,5.15l52.597,9.742l10.335,10.335l-22.003,11.915 c-2.082,1.127-3.51,3.172-3.851,5.515s0.444,4.709,2.118,6.383l83.438,83.438c1.417,1.417,3.329,2.197,5.304,2.197 c0.358,0,0.72-0.026,1.08-0.078c2.343-0.341,4.388-1.769,5.515-3.851l11.916-22.003l10.335,10.335l9.742,52.597 c0.508,2.739,2.49,4.971,5.15,5.797c0.731,0.227,1.48,0.337,2.224,0.337c1.96,0,3.876-0.769,5.305-2.197l69.563-69.563 c1.172-1.172,1.923-2.7,2.135-4.344l9.306-72.15l49.983-49.984c21.903-21.903,38.804-48.964,48.876-78.257 C395.072,70.528,398.385,38.795,394.583,8.054z M79.674,198.355l-36.989-6.851l57.673-57.675l50.332-6.491L79.674,198.355z M152.065,313.268L82.846,244.05l17.085-9.252l61.385,61.386L152.065,313.268z M262.285,295.756l-57.674,57.674l-6.852-36.988 l71.017-71.017L262.285,295.756z M325.517,167.471l-135.85,135.85l-96.874-96.874l135.85-135.851 c19.738-19.739,44.002-35.076,70.287-44.49c3.395,17.492,11.948,33.719,24.654,46.424c12.705,12.706,28.931,21.259,46.424,24.655 C360.593,123.468,345.255,147.732,325.517,167.471z M374.523,82.774c-15.203-2.593-29.345-9.863-40.333-20.85 c-10.988-10.987-18.257-25.13-20.85-40.333c21.741-5.859,44.579-7.857,66.99-5.807C382.381,38.195,380.382,61.033,374.523,82.774 z"></path><path d="M221.325,110.443c-17.74,17.741-17.74,46.606,0,64.347c8.871,8.871,20.521,13.305,32.174,13.305 c11.649,0,23.304-4.436,32.173-13.305h0.001c17.74-17.74,17.74-46.606-0.001-64.347 C267.931,92.703,239.065,92.704,221.325,110.443z M275.525,56.243c-17.74,17.74-17.741,46.605-0.001,64.347c8.87,8.871,20.521,13.305,32.173,13.305 c11.65,0,23.304-4.435,32.173-13.305c17.74-17.741,17.74-46.606,0-64.347C322.13,38.502,293.266,38.503,275.525,56.243z"></path></g></g></g>
            </svg>
          </button>
        </div>
      </div>
      <p class="text-center mt-2.5 text-[10px] text-white/40 font-medium tracking-wide drop-shadow-sm">AI 可能会犯错 请核实重要信息</p>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { marked } from 'marked';
import { storeToRefs } from 'pinia';
import { usePlannerStore } from '../stores/plannerStore';

const route = useRoute();
const plannerStore = usePlannerStore();
const { 
  messages, 
  isLoading, 
  loadingStatus, 
  progressPercent, 
  thinkingOpen, 
  thinkingSteps, 
  currentDetailStep 
} = storeToRefs(plannerStore);
const { sendMessage, resetChat } = plannerStore;

const inputText = ref('');
const messagesContainer = ref(null);
const inputRef = ref(null);
const thinkingContainer = ref(null);

const isIslandExpanded = ref(false);
let islandTimeout = null;

const toggleIsland = () => {
  // Can only interact if there are steps or loading
  if (!isLoading.value && thinkingSteps.value.length === 0) return;
  
  isIslandExpanded.value = !isIslandExpanded.value;
  if (isIslandExpanded.value) {
    scrollToThinkingBottom();
    clearTimeout(islandTimeout);
  } else {
    clearTimeout(islandTimeout);
  }
};

const handleIslandMouseEnter = () => {
  if (isIslandExpanded.value) {
    clearTimeout(islandTimeout);
  }
};

const handleIslandMouseLeave = () => {
  if (isIslandExpanded.value) {
    clearTimeout(islandTimeout);
    islandTimeout = setTimeout(() => {
      isIslandExpanded.value = false;
    }, 5000);
  }
};

const scrollToThinkingBottom = async () => {
  await nextTick();
  if (thinkingContainer.value) {
    thinkingContainer.value.scrollTop = thinkingContainer.value.scrollHeight;
  }
};

const scrollToBottom = async () => {
  await nextTick();
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
  }
};

const handleSetInput = (text) => {
  inputText.value = text;
  if (inputRef.value) inputRef.value.focus();
};

const handleSendMessage = async () => {
  if (!inputText.value.trim() || isLoading.value) return;
  
  const text = inputText.value;
  inputText.value = '';
  await scrollToBottom();
  
  // Auto collapse island when sending new
  isIslandExpanded.value = false;
  
  await sendMessage(text);
  await scrollToBottom();
};

const renderMarkdown = (text) => {
  return marked.parse(text);
};

// Auto scroll on new messages
watch(messages, async () => {
  await scrollToBottom();
}, { deep: true });

// Auto scroll thinking process and manage island state
watch(thinkingSteps, async () => {
  if (isLoading.value && !isIslandExpanded.value) {
      isIslandExpanded.value = true;
  }
  await scrollToThinkingBottom();
}, { deep: true });

watch(isLoading, (newLoading) => {
  // When loading finishes, start the auto-collapse timer
  if (!newLoading && isIslandExpanded.value) {
    clearTimeout(islandTimeout);
    islandTimeout = setTimeout(() => {
      isIslandExpanded.value = false;
    }, 5000);
  }
});

onMounted(async () => {
  await scrollToBottom();
  
  // Check for query param to auto-send message
  const query = route.query.q;
  if (query) {
    inputText.value = query;
    await handleSendMessage();
  }
});

</script>

<style scoped>
@keyframes fade-in-up {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes slide-in {
  from { opacity: 0; transform: translateX(10px); }
  to { opacity: 1; transform: translateX(0); }
}

.animate-fade-in-up {
  animation: fade-in-up 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
.animate-slide-in {
  animation: slide-in 0.3s ease-out;
}

.colorful-border-btn {
  position: relative;
  border: 1px solid transparent;
}

.colorful-border-btn::before {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: 1.5rem;
  padding: 1.5px;
  background: linear-gradient(90deg, rgba(59, 130, 246, 0.75), rgba(168, 85, 247, 0.75), rgba(236, 72, 153, 0.75), rgba(59, 130, 246, 0.75));
  background-size: 300% 300%;
  animation: border-flow 6s linear infinite;
  -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  pointer-events: none;
}

@keyframes border-flow {
  0% { background-position: 0% 50%; }
  100% { background-position: 300% 50%; }
}
</style>
