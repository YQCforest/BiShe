<template>
  <div class="min-h-screen w-full flex items-center justify-center bg-transparent relative overflow-hidden font-sans">
    <!-- Background is now handled globally in App.vue -->
    
    <div class="z-10 w-full max-w-[420px] px-6 py-12 
                bg-gradient-to-br from-[#3f3f46]/40 to-[#18181b]/35 backdrop-blur-2xl border border-white/40 
                shadow-[0_12px_36px_rgba(15,23,42,0.45)] rounded-[3rem]
                animate-in fade-in zoom-in duration-700">
      
      <!-- Logo Section -->
      <div class="flex flex-col items-center mb-10">
        <div class="w-16 h-16 bg-white/10 rounded-2xl flex items-center justify-center 
                    shadow-[0_12px_24px_-8px_rgba(0,0,0,0.35)] border border-white/20 mb-4
                    hover:scale-110 transition-transform duration-500">
          <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 64 64"><g fill="white"><path d="M60,3H4C3.4,3,3,3.4,3,4v40c0,0.6,0.4,1,1,1h12v3c0,0.6,0.4,1,1,1h5.6l-3.6,10.7c-0.1,0.3-0.1,0.6,0.1,0.9    c0.2,0.3,0.5,0.4,0.8,0.4h4c0.4,0,0.8-0.3,0.9-0.7l0.8-2.3h12.6l0.8,2.3c0.1,0.4,0.5,0.7,0.9,0.7h4c0.3,0,0.6-0.2,0.8-0.4    c0.2-0.3,0.2-0.6,0.1-0.9L41.4,49H47c0.6,0,1-0.4,1-1v-3h12c0.6,0,1-0.4,1-1V4C61,3.4,60.6,3,60,3z M23.3,59h-1.9l3.3-10h1.9    L23.3,59z M35.3,49l1,3h-8.6l1-3H35.3z M26.4,56l0.7-2h9.9l0.7,2H26.4z M42.6,59h-1.9l-3.3-10h1.9L42.6,59z M46,47h-6h-4h-8h-4h-6    v-2h28V47z M59,43H47H17H5V5h54V43z"/><path d="M18,36h14.5c3.6,0,6.5-2.9,6.5-6.5S36.1,23,32.5,23h-1C29,23,27,21,27,18.5s2-4.5,4.5-4.5H46c0.6,0,1-0.4,1-1s-0.4-1-1-1    H31.5c-3.6,0-6.5,2.9-6.5,6.5s2.9,6.5,6.5,6.5h1c2.5,0,4.5,2,4.5,4.5S35,34,32.5,34H18c-0.6,0-1,0.4-1,1S17.4,36,18,36z"/><path d="M20,21c1.7,0,3-1.3,3-3s-1.3-3-3-3s-3,1.3-3,3S18.3,21,20,21z M20,17c0.6,0,1,0.4,1,1s-0.4,1-1,1s-1-0.4-1-1    S19.4,17,20,17z"/><path d="M43,27c-1.7,0-3,1.3-3,3s1.3,3,3,3s3-1.3,3-3S44.7,27,43,27z M43,31c-0.6,0-1-0.4-1-1s0.4-1,1-1s1,0.4,1,1S43.6,31,43,31z    "/><path d="M48.3,15.7c0.2,0.2,0.5,0.3,0.7,0.3s0.5-0.1,0.7-0.3l1.3-1.3l1.3,1.3c0.2,0.2,0.5,0.3,0.7,0.3s0.5-0.1,0.7-0.3    c0.4-0.4,0.4-1,0-1.4L52.4,13l1.3-1.3c0.4-0.4,0.4-1,0-1.4s-1-0.4-1.4,0L51,11.6l-1.3-1.3c-0.4-0.4-1-0.4-1.4,0s-0.4,1,0,1.4    l1.3,1.3l-1.3,1.3C47.9,14.7,47.9,15.3,48.3,15.7z"/><path d="M10.3,37.7c0.2,0.2,0.5,0.3,0.7,0.3s0.5-0.1,0.7-0.3l1.3-1.3l1.3,1.3c0.2,0.2,0.5,0.3,0.7,0.3s0.5-0.1,0.7-0.3    c0.4-0.4,0.4-1,0-1.4L14.4,35l1.3-1.3c0.4-0.4,0.4-1,0-1.4s-1-0.4-1.4,0L13,33.6l-1.3-1.3c-0.4-0.4-1-0.4-1.4,0s-0.4,1,0,1.4    l1.3,1.3l-1.3,1.3C9.9,36.7,9.9,37.3,10.3,37.7z"/></g></svg>
        </div>
        <h1 class="text-3xl font-black text-white tracking-tighter">云启川森林</h1>
        <p class="text-white/60 font-medium mt-1">{{ isLogin ? '私人智慧旅游规划助手' : '加入森林' }}</p>
      </div>

      <!-- Mode Switch -->
      <div class="flex p-1 bg-white/10 rounded-2xl border border-white/15 mb-8">
        <button 
          @click="isLogin = true"
          :class="isLogin ? 'bg-white/15 text-white shadow-sm' : 'text-white/60'"
          class="flex-1 py-2 text-sm font-bold rounded-xl transition-all duration-300"
        >
          登录
        </button>
        <button 
          @click="isLogin = false"
          :class="!isLogin ? 'bg-white/15 text-white shadow-sm' : 'text-white/60'"
          class="flex-1 py-2 text-sm font-bold rounded-xl transition-all duration-300"
        >
          注册
        </button>
      </div>

      <!-- Form Container with iOS-style Fluid Transition -->
      <div class="relative" :style="{ height: formHeight + 'px' }">
        <transition 
          enter-active-class="transition-all duration-[600ms] ease-[cubic-bezier(0.22,1,0.36,1)]"
          enter-from-class="opacity-0 blur-sm scale-[0.98]"
          enter-to-class="opacity-100 blur-0 scale-100"
          leave-active-class="transition-all duration-[400ms] ease-[cubic-bezier(0.22,1,0.36,1)] absolute inset-0"
          leave-from-class="opacity-100 blur-0 scale-100"
          leave-to-class="opacity-0 blur-sm scale-[0.98]"
        >
          <form v-if="isLogin" key="login" ref="loginForm" @submit.prevent="handleSubmit" class="space-y-4">
            <!-- Login Group -->
            <div class="space-y-1.5">
              <label class="text-xs font-black text-white/70 ml-4 uppercase tracking-widest">账号 (ID)</label>
              <input 
                v-model="form.id"
                type="text"
                required
                placeholder="请输入数字账号"
                class="w-full px-5 py-4 bg-white/10 rounded-2xl border border-white/15
                       focus:bg-white/15 focus:-translate-y-1 focus:shadow-[0_20px_30px_-10px_rgba(0,0,0,0.35)]
                       transition-all duration-300 ease-out outline-none placeholder:text-white/40 font-medium text-white"
              />
            </div>

            <div class="space-y-1.5">
              <label class="text-xs font-black text-white/70 ml-4 uppercase tracking-widest">密码</label>
              <input 
                v-model="form.password"
                type="password"
                required
                placeholder="请输入密码"
                class="w-full px-5 py-4 bg-white/10 rounded-2xl border border-white/15
                       focus:bg-white/15 focus:-translate-y-1 focus:shadow-[0_20px_30px_-10px_rgba(0,0,0,0.35)]
                       transition-all duration-300 ease-out outline-none placeholder:text-white/40 font-medium text-white"
              />
            </div>

            <button 
              type="submit"
              :disabled="loading"
              class="w-full py-3.5 rounded-2xl font-bold transition-all duration-200 transform active:scale-[0.98] flex items-center justify-center gap-2.5 cursor-pointer bg-white/10 backdrop-blur-xl text-white hover:bg-white/20 colorful-border-btn disabled:opacity-50 mt-4"
            >
              {{ loading ? '验证中...' : '立即登录' }}
            </button>
          </form>

          <form v-else key="register" ref="registerForm" @submit.prevent="handleSubmit" class="space-y-4">
            <!-- Register Group -->
            <div class="space-y-1.5">
              <label class="text-xs font-black text-white/70 ml-4 uppercase tracking-widest">账号 (ID)</label>
              <input 
                v-model="form.id"
                type="text"
                min="1"
                step="1"
                required
                placeholder="请设定数字账号"
                class="w-full px-5 py-4 bg-white/10 rounded-2xl border border-white/15
                       focus:bg-white/15 focus:-translate-y-1 focus:shadow-[0_20px_30px_-10px_rgba(0,0,0,0.35)]
                       transition-all duration-300 ease-out outline-none placeholder:text-white/40 font-medium text-white"
              />
              <p class="text-[10px] text-white/50 ml-4 font-medium">必须是纯数字 (例如: 8888)</p>
            </div>

            <div class="space-y-1.5">
              <label class="text-xs font-black text-white/70 ml-4 uppercase tracking-widest">昵称</label>
              <input 
                v-model="form.name"
                type="text"
                maxlength="20"
                required
                placeholder="怎么称呼您？"
                class="w-full px-5 py-4 bg-white/10 rounded-2xl border border-white/15
                       focus:bg-white/15 focus:-translate-y-1 focus:shadow-[0_20px_30px_-10px_rgba(0,0,0,0.35)]
                       transition-all duration-300 ease-out outline-none placeholder:text-white/40 font-medium text-white"
              />
              <p class="text-[10px] text-white/50 ml-4 font-medium">最多 20 个字符</p>
            </div>

            <div class="space-y-1.5">
              <label class="text-xs font-black text-white/70 ml-4 uppercase tracking-widest">设置密码</label>
              <input 
                v-model="form.password"
                type="password"
                minlength="6"
                maxlength="255"
                required
                placeholder="请输入密码"
                class="w-full px-5 py-4 bg-white/10 rounded-2xl border border-white/15
                       focus:bg-white/15 focus:-translate-y-1 focus:shadow-[0_20px_30px_-10px_rgba(0,0,0,0.35)]
                       transition-all duration-300 ease-out outline-none placeholder:text-white/40 font-medium text-white"
              />
              <p class="text-[10px] text-white/50 ml-4 font-medium">建议至少 6 位字符</p>
            </div>

            <button 
              type="submit"
              :disabled="loading"
              class="w-full py-3.5 rounded-2xl font-bold transition-all duration-200 transform active:scale-[0.98] flex items-center justify-center gap-2.5 cursor-pointer bg-white/10 backdrop-blur-xl text-white hover:bg-white/20 colorful-border-btn disabled:opacity-50 mt-4"
            >
              {{ loading ? '处理中...' : '立即注册' }}
            </button>
          </form>
        </transition>
      </div>

      <!-- Global Error Alert (Independent) -->
      <transition name="alert">
        <div v-if="error" class="bg-red-500/15 text-red-200 p-4 rounded-2xl border border-red-400/30 text-sm font-bold mt-4 animate-shake">
          {{ error }}
        </div>
      </transition>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch, nextTick } from 'vue'

import { useRouter } from 'vue-router'

const router = useRouter()
const isLogin = ref(true)
const loading = ref(false)
const error = ref('')

const loginForm = ref(null)
const registerForm = ref(null)
const formHeight = ref(0)

const form = reactive({
  id: '',
  password: '',
  name: ''
})

// Smooth height transition when switching forms
watch(isLogin, async () => {
  await nextTick()
  const activeForm = isLogin.value ? loginForm.value : registerForm.value
  if (activeForm) {
    formHeight.value = activeForm.offsetHeight
  }
}, { immediate: false })

onMounted(async () => {
  await nextTick()
  // Set initial height
  if (loginForm.value) {
    formHeight.value = loginForm.value.offsetHeight
  }
})

const handleSubmit = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const endpoint = isLogin.value ? 'login' : 'register'
    
    // Client-side validation for registration
    if (!isLogin.value) {
      if (form.id <= 0 || !Number.isInteger(Number(form.id))) {
        throw new Error('账号(ID)必须是正整数')
      }
      if (form.name.length > 20) {
        throw new Error('昵称不能超过20个字符')
      }
      if (form.password.length < 6) {
        throw new Error('密码长度不能少于6位')
      }
    }

    const response = await fetch(`http://localhost:8000/api/v1/auth/${endpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form)
    })
    
    const data = await response.json()
    
    if (!response.ok) {
      throw new Error(data.detail || '操作失败，请重试')
    }
    
    // Success: Store token and data
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('userName', data.user_name)
    localStorage.setItem('userId', data.user_id)
    localStorage.setItem('userLevel', data.level)
    
    router.push('/')
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<style>
/* iOS-style smooth height transition */
.relative {
  transition: height 0.6s cubic-bezier(0.22, 1, 0.36, 1);
  overflow: hidden;
}

/* Global smooth transitions */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.5s cubic-bezier(0.16, 1, 0.3, 1);
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(10px);
}
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Alert transition */
.alert-enter-active {
  animation: shake 0.4s ease-in-out;
}
.alert-enter-from, .alert-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
.alert-enter-to, .alert-leave-from {
  opacity: 100;
  transform: scale(1);
}
.alert-leave-active {
  transition: all 0.3s ease-in;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-4px); }
  75% { transform: translateX(4px); }
}
.animate-shake {
  animation: shake 0.4s ease-in-out;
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
  background: linear-gradient(90deg, 
    rgba(59, 130, 246, 0.75), 
    rgba(168, 85, 247, 0.75), 
    rgba(236, 72, 153, 0.75), 
    rgba(59, 130, 246, 0.75)
  );
  background-size: 300% 300%;
  animation: border-flow 6s linear infinite;
  -webkit-mask: 
     linear-gradient(#fff 0 0) content-box, 
     linear-gradient(#fff 0 0);
  mask: 
     linear-gradient(#fff 0 0) content-box, 
     linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  pointer-events: none;
}
@keyframes border-flow {
  0% { background-position: 0% 50%; }
  100% { background-position: 300% 50%; }
}
</style>
