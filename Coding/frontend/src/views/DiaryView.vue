<template>
  <div class="h-full w-full overflow-y-auto bg-transparent p-6 sm:p-10 pt-32 sm:pt-36 font-sans text-white">


    <!-- Header -->
    <div class="max-w-7xl mx-auto mb-10 flex items-center justify-between">
      <div class="flex items-center gap-6 group cursor-default">
        <div class="w-16 h-16 bg-white/10 text-white/80 rounded-3xl flex items-center justify-center shadow-sm
                    group-hover:bg-pink-500 group-hover:text-white group-hover:-rotate-12 group-hover:scale-110
                    transition-all duration-500 ease-in-out">
           <svg class="text-purple-300 group-hover:text-white transition-colors duration-500" xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
             <rect x="3" y="4" width="18" height="18" rx="3"/>
             <line x1="8" y1="2.5" x2="8" y2="6"/>
             <line x1="16" y1="2.5" x2="16" y2="6"/>
             <line x1="3" y1="9" x2="21" y2="9"/>
           </svg>
        </div>
        <div>
          <h1 class="text-4xl font-black bg-gradient-to-r from-purple-300 to-pink-300 bg-clip-text text-transparent mb-1 tracking-tight">旅行日记</h1>
          <p class="text-white/70 font-medium tracking-wide">记录每一次感动，留住每一份美好。</p>
        </div>
      </div>
    </div>

    <!-- Diary Grid -->
    <div class="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
      <!-- Add New Diary Placeholder -->
      <button 
        @click="openAddModal"
        class="group h-64 bg-white/10 backdrop-blur-2xl rounded-[2.5rem] border-2 border-dashed border-white/25 
               flex flex-col items-center justify-center gap-4 transition-all duration-500
               hover:border-purple-300 hover:bg-white/15 hover:-translate-y-1"
      >
        <div class="w-16 h-16 bg-white/10 text-purple-200 rounded-full flex items-center justify-center 
                    group-hover:bg-purple-500 group-hover:text-white transition-all duration-500 shadow-sm">
          <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
        </div>
        <span class="text-white/70 font-bold tracking-tight">新日记</span>
      </button>

      <!-- Diary Cards -->
      <div 
        v-for="diary in diaries" 
        :key="diary.dID"
        @click="viewDiary(diary)"
        @mousemove="handleMouseMove"
        class="group h-64 bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 backdrop-blur-2xl rounded-[2.5rem] p-8 border border-white/30 shadow-glass-sm
               hover:shadow-glass-lg hover:-translate-y-1 transition-all duration-500 cursor-pointer flex flex-col justify-between
               relative overflow-hidden"
      >
        <!-- Light Effect Layer -->
        <div class="pointer-events-none absolute -inset-px opacity-0 group-hover:opacity-100 transition-opacity duration-300"
             :style="{
               background: `radial-gradient(600px circle at var(--x) var(--y), rgba(168, 85, 247, 0.15), transparent 40%)`
             }">
        </div>

        <div class="relative z-10 flex flex-col h-full justify-between">
          <div>
            <div class="flex items-center justify-between mb-4">
              <span class="text-[10px] font-black tracking-widest text-purple-200 uppercase bg-white/10 px-2 py-0.5 rounded-full ring-1 ring-white/20">
                {{ formatDate(diary.Data) }}
              </span>
            </div>
            <h3 class="text-xl font-bold text-white line-clamp-2 leading-tight tracking-tight">{{ diary.Title }}</h3>
          </div>
          <p class="text-white/70 text-sm line-clamp-3 leading-relaxed font-medium">{{ diary.Content }}</p>
        </div>
      </div>
    </div>

    <!-- Add/Edit Diary Modal Overlay -->
    <transition name="modal">
      <div v-if="showModal" class="fixed inset-0 z-[200] flex items-center justify-center pt-36 px-6 sm:px-10 pb-10 overflow-y-auto">
        <!-- Backdrop -->
        <div class="fixed inset-0 bg-slate-950/50 backdrop-blur-md" @click="closeModal"></div>
        
        <!-- Modal Card -->
        <div class="relative w-full max-w-4xl bg-gradient-to-br from-[#1f2937]/80 to-[#0f172a]/80 backdrop-blur-3xl rounded-[3.5rem] shadow-2xl border border-white/20 overflow-hidden animate-modal-in">
          <!-- Modal Header -->
          <div class="px-12 py-10 flex items-center justify-between">
            <div>
              <h2 class="text-3xl font-bold text-white tracking-tight">{{ isEditing ? (isReadOnly ? '查看日记' : '编辑日记') : '新建日记' }}</h2>
              <p class="text-sm text-white/60 mt-1 font-medium">在这个静谧的空间，记下您的旅途故事。</p>
            </div>
            <button @click="closeModal" class="w-12 h-12 rounded-2xl bg-white/10 flex items-center justify-center hover:bg-red-500/20 hover:text-red-200 transition-all duration-300 group">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="group-hover:rotate-90 transition-transform duration-500"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
            </button>
          </div>

          <!-- Modal Body -->
          <div class="pt-12 px-12 pb-6 space-y-10">
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
              <div class="lg:col-span-2 group/input">
                <label class="block text-[11px] font-black text-white/60 uppercase tracking-widest mb-3 ml-1 group-focus-within/input:text-purple-200 transition-colors">日记标题</label>
                <div class="relative">
                  <input 
                    v-model="currentDiary.Title" 
                    type="text" 
                    placeholder="给这篇日记起个名字..."
                    class="w-full px-8 py-5 bg-white/10 border border-white/15 rounded-[1.5rem] focus:ring-8 focus:ring-purple-500/10 focus:border-purple-300 focus:bg-white/15 outline-none transition-all duration-300 font-bold text-xl text-white placeholder:text-white/40 shadow-sm hover:border-white/30"
                    :disabled="isReadOnly"
                  />
                </div>
              </div>
              <div class="group/input">
                <label class="block text-[11px] font-black text-white/60 uppercase tracking-widest mb-3 ml-1 group-focus-within/input:text-purple-200 transition-colors">旅行日期</label>
                <input 
                  v-model="currentDiary.Data" 
                  type="datetime-local"
                  class="w-full px-8 py-5 bg-white/10 border border-white/15 rounded-[1.5rem] focus:ring-8 focus:ring-purple-500/10 focus:border-purple-300 focus:bg-white/15 outline-none transition-all duration-300 font-bold text-white shadow-sm hover:border-white/30"
                  :disabled="isReadOnly"
                />
              </div>
            </div>

            <div class="group/input">
              <label class="block text-[11px] font-black text-white/60 uppercase tracking-widest mb-3 ml-1 group-focus-within/input:text-purple-200 transition-colors">内容详情</label>
              <textarea 
                v-model="currentDiary.Content" 
                rows="10"
                placeholder="记录下这一刻的点滴..."
                class="w-full px-8 py-7 bg-white/10 border border-white/15 rounded-[2.5rem] focus:ring-8 focus:ring-purple-500/10 focus:border-purple-300 focus:bg-white/15 outline-none transition-all duration-300 font-medium text-white/80 text-lg resize-none leading-relaxed shadow-sm hover:border-white/30"
                :disabled="isReadOnly"
              ></textarea>
            </div>
          </div>

          <!-- Modal Footer -->
          <div class="px-12 py-10 flex items-center justify-end gap-5">
            <!-- Processing Status Indicator -->
            <div v-if="processingStatus" class="flex-1 flex items-center gap-4">
              <div class="flex items-center gap-3 px-5 py-3 rounded-2xl" :class="statusClasses">
                <!-- Spinner for in-progress states -->
                <svg v-if="processingStatus === 'pending' || processingStatus === 'analyzing' || processingStatus === 'geocoding'" 
                     class="animate-spin h-5 w-5" viewBox="0 0 24 24" fill="none">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <!-- Check icon for done -->
                <svg v-else-if="processingStatus === 'done'" class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                  <path d="M20 6L9 17l-5-5"/>
                </svg>
                <!-- X icon for failed -->
                <svg v-else-if="processingStatus === 'failed'" class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                  <path d="M18 6L6 18M6 6l12 12"/>
                </svg>
                <span class="font-bold text-sm">{{ statusText }}</span>
              </div>
            </div>
            
            <template v-if="isEditing">
              <button 
                v-if="isReadOnly"
                @click="isReadOnly = false"
                class="px-10 py-4 rounded-2xl font-bold transition-all duration-200 transform active:scale-[0.98] flex items-center justify-center gap-2.5 cursor-pointer bg-white/10 backdrop-blur-xl text-white hover:bg-white/20 colorful-border-btn"
              >
                修改日记
              </button>
              <button 
                v-else
                @click="saveDiary"
                class="px-10 py-4 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-2xl font-bold shadow-xl hover:shadow-purple-500/30 hover:scale-[1.02] active:scale-[0.98] transition-all duration-300"
              >
                保存日记
              </button>
              <button 
                v-if="!isReadOnly"
                @click="isReadOnly = true"
                class="px-10 py-4 bg-white/10 text-white/80 border border-white/20 rounded-2xl font-bold hover:bg-white/15 hover:border-white/30 transition-all duration-300"
              >
                取消
              </button>
              <button 
                v-if="isReadOnly"
                @click="confirmDelete"
                class="px-10 py-4 bg-red-500/15 text-red-200 border border-red-400/20 rounded-2xl font-bold hover:bg-red-500 hover:text-white transition-all duration-300 shadow-sm"
              >
                删除日记
              </button>
            </template>
            <button 
              v-else
              @click="saveDiary"
              class="px-12 py-5 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-2xl font-bold shadow-2xl hover:shadow-purple-500/40 hover:scale-[1.02] active:scale-[0.98] transition-all duration-300 text-lg"
            >
              发表日记
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, computed, onUnmounted } from 'vue'
import axios from 'axios'

const diaries = ref([])
const showModal = ref(false)
const isEditing = ref(false)
const isReadOnly = ref(false)
const currentDiary = reactive({
  dID: null,
  Title: '',
  Content: '',
  Data: ''
})

// Processing status tracking
const processingStatus = ref(null) // pending, analyzing, geocoding, done, failed
const processingError = ref(null)
let statusPollInterval = null

// Computed status classes and text
const statusClasses = computed(() => {
  switch (processingStatus.value) {
    case 'pending': return 'bg-slate-100 text-slate-600'
    case 'analyzing': return 'bg-blue-50 text-blue-600'
    case 'geocoding': return 'bg-purple-50 text-purple-600'
    case 'done': return 'bg-emerald-50 text-emerald-600'
    case 'failed': return 'bg-red-50 text-red-500'
    default: return 'bg-slate-100 text-slate-600'
  }
})

const statusText = computed(() => {
  switch (processingStatus.value) {
    case 'pending': return '正在准备...'
    case 'analyzing': return 'AI正在分析日记内容...'
    case 'geocoding': return '正在获取地理位置...'
    case 'done': return '地点已标记到地图!'
    case 'failed': return processingError.value || '处理失败'
    default: return ''
  }
})

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1'

const fetchDiaries = async () => {
  try {
    const token = localStorage.getItem('token')
    const response = await axios.get(`${API_URL}/diaries`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    diaries.value = response.data
  } catch (error) {
    console.error('Failed to fetch diaries', error)
  }
}

const handleMouseMove = (e) => {
  const card = e.currentTarget
  const rect = card.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  card.style.setProperty('--x', `${x}px`)
  card.style.setProperty('--y', `${y}px`)
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return `${date.getFullYear()}.${String(date.getMonth() + 1).padStart(2, '0')}.${String(date.getDate()).padStart(2, '0')}`
}

const openAddModal = () => {
  isEditing.value = false
  isReadOnly.value = false
  currentDiary.dID = null
  currentDiary.Title = ''
  currentDiary.Content = ''
  // Set default current time
  const now = new Date()
  currentDiary.Data = now.toISOString().slice(0, 16)
  showModal.value = true
}

const viewDiary = (diary) => {
  isEditing.value = true
  isReadOnly.value = true
  currentDiary.dID = diary.dID
  currentDiary.Title = diary.Title
  currentDiary.Content = diary.Content
  currentDiary.Data = new Date(diary.Data).toISOString().slice(0, 16)
  showModal.value = true
}

const closeModal = () => {
  showModal.value = false
}

const saveDiary = async () => {
  if (!currentDiary.Title || !currentDiary.Content) {
    alert('请填写完整日记标题和内容')
    return
  }

  try {
    const token = localStorage.getItem('token')
    const payload = {
      Title: currentDiary.Title,
      Content: currentDiary.Content,
      Data: currentDiary.Data
    }

    if (isEditing.value) {
      await axios.put(`${API_URL}/diaries/${currentDiary.dID}`, payload, {
        headers: { Authorization: `Bearer ${token}` }
      })
      closeModal()
      fetchDiaries()
    } else {
      // Create new diary and start status polling
      const response = await axios.post(`${API_URL}/diaries`, payload, {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      const newDiaryId = response.data.dID
      processingStatus.value = response.data.processing_status || 'pending'
      
      // Start polling for status updates
      startStatusPolling(newDiaryId)
      
      // Wait a moment then refresh diaries list
      setTimeout(() => {
        fetchDiaries()
      }, 500)
    }
  } catch (error) {
    console.error('Failed to save diary', error)
    alert('保存失败，请稍后再试')
  }
}

const confirmDelete = async () => {
  if (!confirm('确定要删除这篇珍贵的日记吗？')) return

  try {
    const token = localStorage.getItem('token')
    await axios.delete(`${API_URL}/diaries/${currentDiary.dID}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    closeModal()
    fetchDiaries()
  } catch (error) {
    console.error('Failed to delete diary', error)
    alert('删除失败')
  }
}

onMounted(() => {
  fetchDiaries()
})

onUnmounted(() => {
  // Cleanup polling interval
  if (statusPollInterval) {
    clearInterval(statusPollInterval)
  }
})

// Status polling function
const startStatusPolling = (diaryId) => {
  // Clear any existing interval
  if (statusPollInterval) {
    clearInterval(statusPollInterval)
  }
  
  statusPollInterval = setInterval(async () => {
    try {
      const token = localStorage.getItem('token')
      const response = await axios.get(`${API_URL}/diaries/${diaryId}/status`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      processingStatus.value = response.data.processing_status
      processingError.value = response.data.processing_error
      
      // Stop polling when processing is complete
      if (response.data.processing_status === 'done' || response.data.processing_status === 'failed') {
        clearInterval(statusPollInterval)
        statusPollInterval = null
        
        // Auto-hide success message after 3 seconds
        if (response.data.processing_status === 'done') {
          setTimeout(() => {
            processingStatus.value = null
            closeModal()
          }, 2000)
        }
      }
    } catch (error) {
      console.error('Failed to poll status', error)
    }
  }, 1000) // Poll every second
}
</script>

<style scoped>
.modal-enter-active, .modal-leave-active {
  transition: opacity 0.5s cubic-bezier(0.16, 1, 0.3, 1);
}
.modal-enter-from, .modal-leave-to {
  opacity: 0;
}

@keyframes modal-in {
  from { opacity: 0; transform: scale(0.9) translateY(20px); }
  to { opacity: 1; transform: scale(1) translateY(0); }
}
.animate-modal-in {
  animation: modal-in 0.6s cubic-bezier(0.16, 1, 0.3, 1) both;
}

/* Custom shadow for cards */
.shadow-glass-sm {
  box-shadow: 0 4px 24px -1px rgba(0, 0, 0, 0.05);
}
.shadow-glass-lg {
  box-shadow: 0 20px 48px -12px rgba(0, 0, 0, 0.12);
}

.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.line-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
}

.colorful-border-btn {
  position: relative;
  border: 1px solid transparent;
}
.colorful-border-btn::before {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: 1rem;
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
