<template>
  <div class="profile-page h-full w-full relative flex items-start justify-center pt-32 sm:pt-36 pb-20 overflow-y-auto bg-transparent" @mousemove="handleGlobalMouseMove">
    
    <!-- Main Container -->
    <main class="relative z-10 w-full max-w-[1200px] mx-auto grid grid-cols-1 lg:grid-cols-12 gap-10 p-2 sm:p-4">

      <!-- Left Sidebar: Profile Card -->
      <aside class="lg:col-span-4 flex flex-col gap-6">
        <div class="skeuo-card h-full p-6 flex flex-col items-center text-center relative overflow-hidden group">

          <!-- Avatar -->
          <div class="avatar-container mb-6 cursor-pointer transform transition-all duration-300 hover:scale-105 group/avatar" @click="handleAvatarClick">
            <div class="avatar-img flex items-center justify-center transition-all overflow-hidden relative">
              <img v-if="userProfile.avatar || editForm.avatar" 
                   :src="getAvatarUrl(isEditing ? editForm.avatar : userProfile.avatar)" 
                   class="w-full h-full object-cover rounded-full" 
                   alt="Avatar" />
              <svg v-else xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" class="skeuo-icon-inner transition-colors duration-300 text-slate-400 group-hover/avatar:text-blue-500">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                <circle cx="12" cy="7" r="4" stroke="currentColor" stroke-width="1.5"/>
              </svg>
              
              <!-- Edit Overlay -->
              <div v-if="isEditing" class="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover/avatar:opacity-100 transition-opacity duration-300">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>
                </svg>
              </div>
            </div>
            <!-- Online Status -->
            <div class="absolute bottom-1 right-1 w-5 h-5 bg-gradient-to-br from-green-400 to-emerald-500 rounded-full border-3 border-white"></div>
          </div>

          <!-- Name & Bio -->
          <h1 v-if="!isEditing" class="text-2xl font-black text-white tracking-tight mb-1">{{ userProfile.Name || '旅行者' }}</h1>
          <input 
            v-else 
            v-model="editForm.Name" 
            class="skeuo-inset px-4 py-2 text-2xl font-bold text-center w-full mb-2 outline-none text-white placeholder:text-white/50"
            placeholder="输入昵称..."
          />
          
          <p v-if="!isEditing" class="text-white/70 text-sm font-medium mb-3 italic leading-relaxed">"{{ userProfile.bio || '在这个喧嚣的世界，做一个安安静静的旅行者。' }}"</p>
          <textarea 
            v-else 
            v-model="editForm.bio" 
            rows="2"
            class="skeuo-inset px-4 py-2 text-sm w-full mb-2 outline-none resize-none text-center text-white placeholder:text-white/50"
            placeholder="个性签名..."
          ></textarea>

          <!-- UID Badge -->
          <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/10 text-white text-xs font-bold mb-4 tracking-wide border border-white/20 cursor-default">
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="opacity-70">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
              <circle cx="12" cy="7" r="4"/>
            </svg>
            <span>UID</span>
            <span class="font-mono font-extrabold">{{ userProfile.ID || '---' }}</span>
          </div>

          <!-- Level Badge -->
          <div class="flex items-center gap-4 mb-4 p-4 rounded-3xl skeuo-card w-full group/level transition-all duration-300 hover:translate-y-[-2px]">
            <div class="flex-shrink-0 w-12 h-12 rounded-2xl bg-white/10 flex items-center justify-center border border-white/30 group-hover/level:scale-110 transition-transform duration-300">
              <svg height="24" viewBox="0 0 24 24" width="24" xmlns="http://www.w3.org/2000/svg">
                <title>Gemini</title>
                <path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z" fill="#3186FF"></path>
                <path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z" fill="url(#lobe-icons-gemini-fill-0)"></path>
                <path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z" fill="url(#lobe-icons-gemini-fill-1)"></path>
                <path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z" fill="url(#lobe-icons-gemini-fill-2)"></path>
                <defs>
                  <linearGradient gradientUnits="userSpaceOnUse" id="lobe-icons-gemini-fill-0" x1="7" x2="11" y1="15.5" y2="12">
                    <stop stop-color="#08B962"></stop>
                    <stop offset="1" stop-color="#08B962" stop-opacity="0"></stop>
                  </linearGradient>
                  <linearGradient gradientUnits="userSpaceOnUse" id="lobe-icons-gemini-fill-1" x1="8" x2="11.5" y1="5.5" y2="11">
                    <stop stop-color="#F94543"></stop>
                    <stop offset="1" stop-color="#F94543" stop-opacity="0"></stop>
                  </linearGradient>
                  <linearGradient gradientUnits="userSpaceOnUse" id="lobe-icons-gemini-fill-2" x1="3.5" x2="17.5" y1="13.5" y2="12">
                    <stop stop-color="#FABC12"></stop>
                    <stop offset=".46" stop-color="#FABC12" stop-opacity="0"></stop>
                  </linearGradient>
                </defs>
              </svg>
            </div>
            <div class="flex flex-col items-start gap-0.5">
              <span class="text-[10px] font-bold text-white/60 uppercase tracking-[0.2em]">探索等级</span>
              <span class="text-xl font-black text-white tracking-tight leading-none">LV.{{ userProfile.Level || 0 }}</span>
              <span class="text-[11px] font-bold text-white/60 uppercase tracking-widest mt-0.5">Global Seeker</span>
            </div>
          </div>

          <!-- Liquid Crystal Orb -->
          <div class="w-full flex flex-col items-center justify-center mb-4 mt-6 relative">
             <div class="liquid-orb relative w-44 h-44 rounded-full border-4 border-white/40 backdrop-blur-md">
               <!-- Wave Container -->
               <div class="absolute inset-0 rounded-full overflow-hidden bg-white/20 z-0">
                  <div class="liquid-wave" :style="{ top: (110 - userLevelProgress * 1.2) + '%' }"></div>
               </div>

               <!-- Glass Glare -->
               <!-- Center Text -->
               <div class="absolute inset-0 flex flex-col items-center justify-center text-center z-10">
                 <span class="text-4xl font-black text-white tracking-tight">{{ userLevelProgress }}<span class="text-base align-top ml-0.5">%</span></span>
                 <span class="text-[10px] font-bold text-white/60 uppercase tracking-widest mt-1">XP Flux</span>
                 <span class="text-[10px] text-white/60 font-medium mt-0.5">{{ diaries.length }} / {{ nextLevelThreshold }}</span>
               </div>
             </div>
          </div>

          <!-- Action Buttons -->
          <div class="w-full mt-auto space-y-3">
            <button 
              @click="toggleEdit"
              class="w-full py-3.5 rounded-2xl font-bold transition-all duration-200 transform active:scale-[0.98] flex items-center justify-center gap-2.5 cursor-pointer"
              :class="isEditing ? 'bg-gradient-to-r from-green-500 to-emerald-600 text-white hover:from-green-600 hover:to-emerald-700' : 'bg-white/10 backdrop-blur-xl text-white hover:bg-white/20 colorful-border-btn'"
            >
              <svg v-if="!isEditing" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>
              </svg>
              <svg v-else xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 6 9 17l-5-5"/>
              </svg>
              {{ isEditing ? '保存修改' : '编辑资料' }}
            </button>

            <button 
              @click="handleLogout"
              class="w-full py-3 rounded-2xl bg-gradient-to-r from-red-500/20 to-rose-500/20 text-red-200 font-bold border border-red-400/30 hover:from-red-500/30 hover:to-rose-500/30 transition-all duration-200 transform active:scale-[0.98] flex items-center justify-center gap-2 cursor-pointer"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
                <polyline points="16 17 21 12 16 7"/>
                <line x1="21" y1="12" x2="9" y2="12"/>
              </svg>
              退出登录
            </button>
          </div>
        </div>
      </aside>

      <!-- Right Content: Bento Grid -->
      <section class="lg:col-span-8 grid grid-cols-1 md:grid-cols-2 gap-6 auto-rows-min">

        <!-- Calendar Card (Replaces Welcome Card) -->
        <div class="skeuo-card md:col-span-2 p-8 flex flex-col min-h-[240px] relative overflow-hidden group cursor-default">
          
          <div class="flex flex-col md:flex-row gap-8 items-start h-full relative z-10">
            <!-- Left Side: Date & Greeting -->
            <div class="flex-1">
              <span class="inline-block px-3 py-1 rounded-full bg-white/10 text-blue-200 text-xs font-bold mb-4 tracking-wide border border-white/20">
                TODAY
              </span>
              <h2 class="text-4xl font-black tracking-tight leading-none mb-4">
                <span class="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 via-indigo-500 to-purple-600">
                  {{ monthName }}
                </span>
                <span class="text-white/60 font-medium ml-1">{{ currentYear }}</span>
              </h2>
              
              <!-- Quote Box -->
              <div class="bg-white/10 backdrop-blur-sm rounded-xl p-4 border border-white/20 relative overflow-hidden h-20 flex items-center pr-12">
                <transition name="fade-slide" mode="out-in">
                  <p :key="currentQuoteIndex" class="text-white/70 font-medium text-sm leading-relaxed w-full">
                    {{ quotes[currentQuoteIndex] }}
                  </p>
                </transition>
                <!-- Decorative Icon -->
                <div class="absolute -bottom-2 -right-2 text-white/20 opacity-50">
                  <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M14.017 21L14.017 18C14.017 16.8954 13.1216 16 12.017 16H7.19921C6.64693 16 6.19921 15.5523 6.19921 15V9C6.19921 8.44772 6.64693 8 7.19921 8H9.99999V5H9.99998C9.99998 2.79086 8.20912 1 5.99998 1H5.99991C3.79077 1 1.99991 2.79086 1.99991 5V15C1.99991 18.3137 4.6862 21 7.99991 21H14.017ZM22.017 21L22.017 18C22.017 16.8954 21.1216 16 20.017 16H15.1992C14.6469 16 14.1992 15.5523 14.1992 15V9C14.1992 8.44772 14.6469 8 15.1992 8H18V5H18C18 2.79086 16.2091 1 14 1H14C11.7909 1 10 2.79086 10 5V15C10 18.3137 12.6863 21 16 21H22.017Z" />
                  </svg>
                </div>
              </div>
            </div>

            <!-- Right Side: Calendar Grid -->
            <div class="w-full md:w-auto md:min-w-[300px] bg-white/10 backdrop-blur-md rounded-2xl p-4 border border-white/20">
              <!-- Weekdays Header -->
              <div class="grid grid-cols-7 mb-3">
                <div v-for="day in weekDays" :key="day" class="text-center text-[10px] font-bold text-white/50 uppercase tracking-wider">
                  {{ day }}
                </div>
              </div>
              <!-- Days Grid -->
              <div class="grid grid-cols-7 gap-y-2 gap-x-1">
                <div v-for="(date, index) in calendarDays" :key="index" class="flex justify-center items-center h-8">
                  <div 
                    v-if="date.day"
                    class="w-7 h-7 flex items-center justify-center rounded-full text-xs font-bold transition-all duration-300 relative group/day cursor-pointer"
                    :class="date.isToday 
                      ? 'bg-blue-600 text-white scale-110' 
                      : 'text-white/70 hover:bg-white/10 hover:scale-110'"
                  >
                    {{ date.day }}
                    <!-- Dot for today -->
                    <span v-if="date.isToday" class="absolute -bottom-1 left-1/2 transform -translate-x-1/2 w-1 h-1 bg-blue-600 rounded-full opacity-0"></span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Latest Destination Card -->
        <div class="skeuo-card p-0 overflow-hidden relative group h-64 cursor-pointer">
          <!-- City Background Image -->
          <Transition name="fade">
            <img 
              :key="randomCity.imageUrl"
              :src="randomCity.imageUrl" 
              :alt="randomCity.name"
              @error="(e) => e.target.src = 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?q=80&w=2073&auto=format&fit=crop'"
              class="absolute inset-0 w-full h-full object-cover transition-transform duration-[2000ms] ease-out group-hover:scale-110"
            />
          </Transition>
          <!-- Dark Overlay with Location Info -->
          <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent flex flex-col justify-end p-6 z-10">
            <div class="flex items-center gap-2 text-white/90">
              <!-- Location Arrow Icon -->
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#60A5FA" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="transform -rotate-45">
                <path d="M5 12h14M12 5l7 7-7 7"/>
              </svg>
              <Transition name="fade-slide" mode="out-in">
                <span :key="randomCity.name" class="font-bold backdrop-blur-md bg-white/10 px-4 py-1.5 rounded-xl border border-white/20 text-sm tracking-wide inline-block">
                  {{ randomCity.name }}
                </span>
              </Transition>
            </div>
          </div>
          <!-- Compass Icon (Top Right) -->
          <div class="absolute top-4 right-4 w-10 h-10 rounded-full bg-white/30 backdrop-blur-xl border border-white/50 flex items-center justify-center text-white z-10">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"/>
              <polygon points="16.24,7.76 14.12,14.12 7.76,16.24 9.88,9.88" fill="currentColor"/>
            </svg>
          </div>
        </div>

        <!-- System Status Card -->
        <div class="skeuo-card p-6 flex flex-col justify-between h-64 relative overflow-hidden group cursor-pointer">
          <div class="flex justify-between items-start">
            <div>
              <div class="text-white/50 text-sm font-semibold uppercase tracking-wider mb-1">System Status</div>
              <div class="text-2xl font-bold text-white">正常运行</div>
            </div>
            <div class="w-10 h-10 rounded-xl bg-emerald-500/20 flex items-center justify-center text-green-400">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 6 9 17l-5-5"/>
              </svg>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4 mt-4">
            <div class="bg-white/10 rounded-2xl p-3 border border-white/20">
              <div class="text-xs text-white/60 mb-1">注册天数</div>
              <div class="font-mono font-bold text-white">{{ daysSinceJoined }}天</div>
            </div>
            <div class="bg-white/10 rounded-2xl p-3 border border-white/20">
              <div class="text-xs text-white/60 mb-1">活跃度</div>
              <div class="font-mono font-bold text-white">{{ activityScore }}%</div>
            </div>
          </div>
        </div>

        <!-- Diaries Stat Card -->
        <div class="skeuo-card p-6 flex flex-col justify-center items-center text-center h-64 group relative overflow-hidden cursor-pointer">
          <div class="w-16 h-16 rounded-3xl bg-pink-500/20 text-pink-200 flex items-center justify-center mb-4 shadow-inner transition-all duration-500 group-hover:bg-pink-500 group-hover:text-white group-hover:scale-110 group-hover:rotate-6 group-hover:shadow-lg group-hover:shadow-[rgba(248,113,113,0.35)]">
            <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
            </svg>
          </div>
          <div class="text-xs text-white/60 uppercase tracking-[0.3em] mb-2 font-semibold">旅行日记</div>
          <div class="text-[72px] leading-none glass-num-text mb-2" :data-value="diaries.length">{{ diaries.length }}</div>
          <div class="text-sm text-white/60">篇精彩游记</div>
        </div>

        <!-- Cities Stat Card -->
        <div class="skeuo-card p-6 flex flex-col justify-center items-center text-center h-64 group relative overflow-hidden cursor-pointer">
          <div class="w-16 h-16 rounded-3xl bg-emerald-500/20 text-emerald-200 flex items-center justify-center mb-4 shadow-inner transition-all duration-500 group-hover:bg-emerald-500 group-hover:text-white group-hover:scale-110 group-hover:rotate-6 group-hover:shadow-lg group-hover:shadow-[rgba(16,185,129,0.35)]">
            <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none">
              <path d="M5.16518419,2.57620554 C5.23032605,2.95027159 5.00619138,3.30782143 4.65406384,3.41955265 L4.55497685,3.44375784 C3.9321692,3.55221689 3.55454772,3.90661575 3.4379025,4.53647027 L3.43725139,4.55328493 L3.43725139,4.55328493 C3.42437048,4.62725138 3.4145892,4.70346756 3.40785028,4.78183766 C3.38220862,5.10885058 3.41562141,5.49810048 3.50863124,5.95193211 C3.8725353,7.72756334 5.14227728,10.0693921 7.10880397,12.4830277 C8.19358498,13.8144442 9.39454932,15.0484395 10.6227984,16.1318566 L11.1506022,16.5868042 C12.174958,17.4493848 13.2093604,18.2030126 14.2029863,18.817298 C15.6239991,19.6927126 16.9453293,20.268214 18.0482214,20.4942445 C18.3798235,20.5622042 18.6769465,20.5983461 18.9407825,20.6033079 C19.1201667,20.6040383 19.2901082,20.5906753 19.4495909,20.5629021 L19.4875445,20.5604034 C20.1024987,20.4386981 20.4493139,20.0627979 20.5563957,19.4478989 C20.6274595,19.0398269 21.0158759,18.7666277 21.423948,18.8376916 C21.8320201,18.9087554 22.1052192,19.2971718 22.0341553,19.7052439 C21.8061982,21.0142491 20.9818536,21.793546 19.775485,22.0238675 C19.7536305,22.0313928 19.7305082,22.0365568 19.7069358,22.0406618 C19.2593937,22.1185992 18.764416,22.1178209 18.2323309,22.0453744 C18.0736593,22.0248062 17.9119702,21.9974981 17.7470657,21.963702 C17.1076557,21.8326591 16.4191403,21.6075572 15.6956888,21.2956156 C14.5520107,21.7499455 13.305207,22 12,22 C6.4771525,22 2,17.5228475 2,12 C2,10.6942816 2.25025042,9.44701238 2.70540536,8.30353815 L2.62295143,8.10358498 L2.62295143,8.10358498 C2.46456454,7.7206948 2.33175211,7.34868568 2.22493063,6.98914092 C1.92536024,5.98589468 1.82469767,5.06997198 1.95949174,4.29593997 C1.9661459,4.25772958 1.97558254,4.22070173 1.98755724,4.18502833 C2.22678482,2.9999799 3.00323112,2.19141206 4.29763188,1.9659982 C4.70570394,1.89493435 5.09412034,2.16813348 5.16518419,2.57620554 Z M3.68695603,10.2194918 C3.56418586,10.7956614 3.5,11.390335 3.5,12 C3.5,16.6944204 7.30557963,20.5 12,20.5 C12.6096278,20.5 13.2042661,20.435822 13.7775271,20.3138536 C13.4079722,20.0951433 13.0331256,19.8591447 12.6546006,19.6054761 C11.425988,18.7839051 10.1774328,17.7899312 8.97495566,16.6678274 C6.79154208,14.6367696 4.94531436,12.364871 3.68695603,10.2194918 Z M12,2 C17.5228475,2 22,6.4771525 22,12 C22,15.0228631 20.6587407,17.7324583 18.5388806,19.5661271 C18.4478876,19.5527016 18.3509766,19.5355652 18.2489751,19.5146606 C17.8026986,19.4231992 17.3060153,19.2626398 16.7714958,19.0371779 C19.0214067,17.5069472 20.5,14.9261456 20.5,12 C20.5,7.30557963 16.6944204,3.5 12,3.5 C9.07428548,3.5 6.49381318,4.97815764 4.96465261,7.22840341 C4.74110179,6.69725335 4.58045586,6.2011114 4.48825273,5.75121601 C4.46690118,5.64703339 4.44953626,5.54843413 4.43601165,5.45550732 C6.27093196,3.33958168 8.97902795,2 12,2 Z" fill="currentColor" fill-rule="nonzero"/>
            </svg>
          </div>
          <div class="text-xs text-white/60 uppercase tracking-[0.3em] mb-2 font-semibold">探索城市</div>
          <div class="text-[72px] leading-none glass-num-text mb-2" :data-value="citiesCount">{{ citiesCount }}</div>
          <div class="text-sm text-white/60">城市足迹</div>
        </div>

      </section>
    </main>

    <!-- Success Toast -->
    <div v-if="showSuccessToast" class="fixed top-24 left-1/2 transform -translate-x-1/2 z-[100] animate-in slide-in-from-top-4 fade-in duration-300">
      <div class="bg-white/90 backdrop-blur-xl border border-emerald-200 px-6 py-3 rounded-2xl flex items-center gap-3">
        <div class="bg-gradient-to-br from-green-400 to-emerald-500 rounded-full p-1">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="20 6 9 17 4 12"></polyline>
          </svg>
        </div>
        <span class="font-bold text-gray-700 text-sm tracking-wide">资料更新成功！</span>
      </div>
    </div>

    <!-- Avatar Selection Modal -->
    <div v-if="showAvatarModal" class="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div class="absolute inset-0 bg-black/30 backdrop-blur-sm" @click="showAvatarModal = false"></div>
      <div class="bg-white/90 backdrop-blur-xl rounded-[32px] p-8 max-w-2xl w-full relative border border-white/50 animate-in fade-in zoom-in duration-200">
        <div class="flex justify-between items-center mb-6">
          <h3 class="text-2xl font-black text-gray-800">选择头像</h3>
          <button @click="showAvatarModal = false" class="p-2 hover:bg-gray-100 rounded-full transition-colors">
            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-gray-500">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>
        
        <div class="grid grid-cols-4 sm:grid-cols-5 gap-4 max-h-[60vh] overflow-y-auto p-2">
          <div 
            v-for="img in avatarList" 
            :key="img.name" 
            class="aspect-square rounded-full p-1 cursor-pointer transition-all duration-200 hover:scale-105"
            :class="tempAvatar === img.name ? 'ring-4 ring-blue-500 ring-offset-2' : 'hover:ring-2 hover:ring-blue-200 hover:ring-offset-1'"
            @click="tempAvatar = img.name"
          >
            <img :src="img.path" class="w-full h-full object-cover rounded-full bg-gray-100" />
          </div>
        </div>

        <div class="mt-8 flex justify-end gap-4">
          <button 
            @click="showAvatarModal = false" 
            class="px-6 py-2.5 rounded-xl text-gray-600 font-bold hover:bg-gray-100 transition-colors"
          >
            取消
          </button>
          <button 
            @click="confirmAvatarSelection" 
            class="px-8 py-2.5 rounded-xl bg-gradient-to-r from-blue-500 to-indigo-600 text-white font-bold hover:scale-105 transition-all duration-200"
          >
            确定更换
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, reactive, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { calculateLevel, getLevelTitle, getLevelProgress } from '../utils/level'
import confetti from 'canvas-confetti'

const router = useRouter()
const userProfile = ref({ Name: '', ID: null, bio: '', 等级: 0, avatar: '1.png' })
const diaries = ref([])
const historyPoints = ref([])
const isEditing = ref(false)
const editForm = reactive({ Name: '', bio: '', avatar: '' })
const showAvatarModal = ref(false)
const tempAvatar = ref('')
const showSuccessToast = ref(false)
const cardTiltHandlers = new Map()

// Quotes Logic
const quotes = [
  "每一步都是风景，今天也要开心探索。",
  "与其向往，不如出发。",
  "最好的时光在路上，一路向阳。",
  "去见山，去见海，去见自由的自己。",
  "生活不是为了赶路，而是为了感受路。",
  "保持热爱，奔赴山海。",
  "在这个喧嚣的世界，做一个安安静静的旅行者。"
]
const currentQuoteIndex = ref(0)
let quoteInterval

// Calendar Logic
const today = new Date()
const currentDay = today.getDate()
const currentMonth = today.getMonth()
const currentYear = today.getFullYear()
const monthName = today.toLocaleString('en-US', { month: 'long' })
const weekDays = ['S', 'M', 'T', 'W', 'T', 'F', 'S']

const calendarDays = computed(() => {
  const daysInMonth = new Date(currentYear, currentMonth + 1, 0).getDate()
  const firstDayOfWeek = new Date(currentYear, currentMonth, 1).getDay()
  
  const days = []
  
  // Padding for previous month
  for (let i = 0; i < firstDayOfWeek; i++) {
    days.push({ day: '', isCurrentMonth: false })
  }
  
  // Current month days
  for (let i = 1; i <= daysInMonth; i++) {
    days.push({ 
      day: i, 
      isCurrentMonth: true,
      isToday: i === currentDay
    })
  }
  
  return days
})

// Load avatar images
const avatarModules = import.meta.glob('../assets/touxiang/*.png', { eager: true })
const avatarList = Object.entries(avatarModules).map(([path, module]) => {
  return {
    name: path.split('/').pop(),
    path: module.default
  }
}).sort((a, b) => {
  // Sort by number in filename
  const numA = parseInt(a.name.match(/\d+/)?.[0] || 0)
  const numB = parseInt(b.name.match(/\d+/)?.[0] || 0)
  return numA - numB
})

const getAvatarUrl = (avatarName) => {
  if (!avatarName) return ''
  // If it's a full URL (legacy or external), return it
  if (avatarName.startsWith('http')) return avatarName
  
  const found = avatarList.find(a => a.name === avatarName)
  return found ? found.path : ''
}

const handleAvatarClick = () => {
  if (!isEditing.value) return
  tempAvatar.value = editForm.avatar || userProfile.value.avatar || '1.png'
  showAvatarModal.value = true
}

const confirmAvatarSelection = () => {
  editForm.avatar = tempAvatar.value
  showAvatarModal.value = false
}

// 中国城市中英映射
const chineseCities = [
  { cn: '北京', en: 'Beijing' }, { cn: '上海', en: 'Shanghai' }, { cn: '广州', en: 'Guangzhou' }, 
  { cn: '深圳', en: 'Shenzhen' }, { cn: '成都', en: 'Chengdu' }, { cn: '杭州', en: 'Hangzhou' }, 
  { cn: '武汉', en: 'Wuhan' }, { cn: '西安', en: 'Xian' }, { cn: '重庆', en: 'Chongqing' }, 
  { cn: '南京', en: 'Nanjing' }, { cn: '厦门', en: 'Xiamen' }, { cn: '青岛', en: 'Qingdao' }, 
  { cn: '拉萨', en: 'Lhasa' }, { cn: '昆明', en: 'Kunming' }, { cn: '丽江', en: 'Lijiang' }, 
  { cn: '大理', en: 'Dali' }, { cn: '三亚', en: 'Sanya' }, { cn: '桂林', en: 'Guilin' }, 
  { cn: '呼和浩特', en: 'Hohhot' }, { cn: '乌鲁木齐', en: 'Urumqi' }, { cn: '哈尔滨', en: 'Harbin' }
]

const randomCity = ref({ name: '北京', imageUrl: '' })

// Import all local city images
const cityImages = import.meta.glob('../assets/china_city_images/*.jpg', { eager: true, query: '?url', import: 'default' })
const localCityKeys = Object.keys(cityImages)
let imageCarouselInterval = null

// Start image carousel
const startImageCarousel = () => {
  if (localCityKeys.length === 0) return

  const updateImage = () => {
    const randomKey = localCityKeys[Math.floor(Math.random() * localCityKeys.length)]
    // Extract city name from filename (e.g., ".../Hangzhou.jpg" -> "Hangzhou")
    // Assuming filename format matches the city name or can be parsed
    // The current filenames are like "七台河市.jpg", "上海市.jpg"
    const fileName = randomKey.split('/').pop()
    const cityName = fileName.replace('.jpg', '')
    
    randomCity.value = {
      name: cityName,
      imageUrl: cityImages[randomKey]
    }
  }

  updateImage() // Initial update
  imageCarouselInterval = setInterval(updateImage, 5000)
}

// 获取随机城市的图片 (Fallback or legacy if needed, but we are replacing usage)
const getRandomCity = () => {
  // Keeping this function signature if used elsewhere, but logic is superseded by carousel for the card
  // For now, let's just return the current randomCity value or similar structure
  return randomCity.value
}

// 动态生成城市图片 URL
const getCityImageUrl = (cityName) => {
  const cityObj = chineseCities.find(c => c.cn === cityName) || { en: 'city' }
  const randomSeed = Math.floor(Math.random() * 1000000)
  return `https://loremflickr.com/800/600/${cityObj.en},landmark,city/all?lock=${randomSeed}`
}

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1'

const userLevelProgress = computed(() => getLevelProgress(diaries.value.length))
const userLevelTitle = computed(() => getLevelTitle(userProfile.value.等级))

const nextLevelThreshold = computed(() => {
  const count = diaries.value.length
  if (count < 10) return 10
  if (count < 20) return 20
  if (count < 35) return 35
  if (count < 50) return 50
  if (count < 77) return 77
  return count
})

const countriesCount = computed(() => new Set(historyPoints.value.map(p => p.ActivityName)).size || 0)
const citiesCount = computed(() => historyPoints.value.length)

const daysSinceJoined = computed(() => {
  if (!userProfile.value.registered_at) return 0
  const start = new Date(userProfile.value.registered_at)
  const now = new Date()
  const diffTime = Math.abs(now - start)
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24)) 
  return diffDays
})

const activityScore = computed(() => {
  return Math.min(99, Math.floor(50 + diaries.value.length * 5))
})

const fetchProfileData = async () => {
  try {
    const token = localStorage.getItem('token')
    if (!token) return
    
    const [userRes, diaryRes, historyRes] = await Promise.all([
      axios.get(`${API_URL}/user/me`, { headers: { Authorization: `Bearer ${token}` } }),
      axios.get(`${API_URL}/diaries`, { headers: { Authorization: `Bearer ${token}` } }),
      axios.get(`${API_URL}/history/`, { headers: { Authorization: `Bearer ${token}` } })
    ])
    
    userProfile.value = userRes.data
    diaries.value = diaryRes.data
    historyPoints.value = historyRes.data
    
    editForm.Name = userProfile.value.Name
    editForm.bio = userProfile.value.bio || ''
    editForm.avatar = userProfile.value.avatar || '1.png'
    
    localStorage.setItem('userName', userProfile.value.Name)
  } catch (error) {
    console.error('Failed to fetch profile', error)
  }
}

const toggleEdit = async () => {
  if (isEditing.value) {
    try {
      const token = localStorage.getItem('token')
      const res = await axios.put(`${API_URL}/user/me`, editForm, {
        headers: { Authorization: `Bearer ${token}` }
      })
      userProfile.value = res.data
      localStorage.setItem('userName', userProfile.value.Name)
      isEditing.value = false
      
      // Trigger Fireworks
      triggerFireworks()
      
      // Show Success Toast
      showSuccessToast.value = true
      setTimeout(() => {
        showSuccessToast.value = false
      }, 3000)
      
    } catch (e) {
      alert('更新失败，请重试')
    }
  } else {
    isEditing.value = true
  }
}

const triggerFireworks = () => {
  const duration = 3 * 1000
  const animationEnd = Date.now() + duration
  const defaults = { startVelocity: 30, spread: 360, ticks: 60, zIndex: 0 }

  const randomInRange = (min, max) => Math.random() * (max - min) + min

  const interval = setInterval(function() {
    const timeLeft = animationEnd - Date.now()

    if (timeLeft <= 0) {
      return clearInterval(interval)
    }

    const particleCount = 50 * (timeLeft / duration)
    
    // since particles fall down, start a bit higher than random
    confetti({ ...defaults, particleCount, origin: { x: randomInRange(0.1, 0.3), y: Math.random() - 0.2 } })
    confetti({ ...defaults, particleCount, origin: { x: randomInRange(0.7, 0.9), y: Math.random() - 0.2 } })
  }, 250)
}

const handleLogout = () => {
  localStorage.clear()
  router.push('/login')
}

// 3D Tilt Effect
const handleGlobalMouseMove = () => {
  // Reserved for future global effects
}

const cleanupCardTilt = () => {
  cardTiltHandlers.forEach((handlers, card) => {
    card.removeEventListener('mousemove', handlers.handleMove)
    card.removeEventListener('mouseleave', handlers.handleLeave)
  })
  cardTiltHandlers.clear()
}

const bindCardTilt = () => {
  cleanupCardTilt()
  const cards = document.querySelectorAll('.skeuo-card')
  cards.forEach(card => {
    const handleMove = (e) => {
      const rect = card.getBoundingClientRect()
      const x = e.clientX - rect.left
      const y = e.clientY - rect.top
      const centerX = rect.width / 2
      const centerY = rect.height / 2
      const rotateX = ((y - centerY) / centerY) * -4
      const rotateY = ((x - centerX) / centerX) * 4
      card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(1.02)`
    }

    const handleLeave = () => {
      card.style.transform = 'perspective(1000px) rotateX(0) rotateY(0) scale(1)'
    }

    card.addEventListener('mousemove', handleMove)
    card.addEventListener('mouseleave', handleLeave)
    cardTiltHandlers.set(card, { handleMove, handleLeave })
  })
}

onMounted(() => {
  // Start Quote Interval
  quoteInterval = setInterval(() => {
    currentQuoteIndex.value = (currentQuoteIndex.value + 1) % quotes.length
  }, 5000)

  // Start City Image Carousel
  startImageCarousel()

  if (localStorage.getItem('token')) {
    fetchProfileData().finally(async () => {
      await nextTick()
      bindCardTilt()
    })
  } else {
    router.push('/login')
  }
})

onUnmounted(() => {
  if (quoteInterval) clearInterval(quoteInterval)
  if (imageCarouselInterval) clearInterval(imageCarouselInterval)
  cleanupCardTilt()
})
</script>

<style scoped>
/* ========== Aurora Background ========== */
.aurora-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  z-index: 0;
  background: linear-gradient(125deg, #e0e5ec 0%, #ffffff 100%);
  overflow: hidden;
}

.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.6;
  animation: float 10s infinite ease-in-out alternate;
}

.orb-1 {
  width: 400px;
  height: 400px;
  background: #a2d2ff;
  top: -50px;
  left: -100px;
  animation-delay: 0s;
}

.orb-2 {
  width: 300px;
  height: 300px;
  background: #ffc8dd;
  bottom: 10%;
  right: -50px;
  animation-delay: -2s;
}

.orb-3 {
  width: 200px;
  height: 200px;
  background: #cdb4db;
  top: 40%;
  left: 40%;
  animation-delay: -4s;
}

@keyframes float {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(30px, -50px) scale(1.1); }
}

/* ========== Neo-Skeuomorphism Cards ========== */
.skeuo-card {
  background: linear-gradient(135deg, rgba(63, 63, 70, 0.4), rgba(24, 24, 27, 0.4));
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 32px;
  transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.skeuo-card:active {
  transform: scale(0.98) !important;
  transition: all 0.1s ease;
}

/* ========== Inset Effect (Inputs) ========== */
.skeuo-inset {
  background: rgba(255, 255, 255, 0.08);
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.15);
}

/* ========== 3D Buttons ========== */
.skeuo-btn {
  width: 60px;
  height: 60px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(145deg, #ffffff, #e6e6e6);
  transition: all 0.2s ease;
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.skeuo-btn::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border-radius: 20px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.4), rgba(255, 255, 255, 0));
  pointer-events: none;
}

.skeuo-btn:active {
  transform: scale(0.95);
}

/* ========== Avatar Container PRO MAX ========== */
.avatar-container {
  position: relative;
  width: 150px;
  height: 150px;
  border-radius: 50%;
  padding: 4px;
  background: linear-gradient(135deg, #f7d774, #d6a23b, #f5e6a1);
  box-shadow: 0 10px 24px rgba(214, 162, 59, 0.35);
}

.avatar-img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: rgba(15, 23, 42, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Skeuomorphic Icon Style */
.skeuo-icon-inner {
  filter: none;
}

.group\/avatar:hover .skeuo-icon-inner {
  transform: scale(1.05);
}

/* Liquid Progress Bar styles removed */

/* ========== Embossed Text ========== */
.embossed-text {
  text-shadow: none;
}

/* ========== Icon Glow ========== */
.skeuo-icon-glow {
  box-shadow: none;
}

/* ========== Scrollbar ========== */
::-webkit-scrollbar {
  width: 0px;
}

/* ========== Font Smoothing ========== */
.profile-page {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* ========== Fade Slide Transition ========== */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.5s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* ========== Liquid Crystal Orb ========== */
.liquid-orb {
  background: rgba(255, 255, 255, 0.1);
}

.liquid-wave {
  position: absolute;
  width: 200%;
  height: 200%;
  left: -50%;
  background: linear-gradient(180deg, rgba(59, 130, 246, 0.6) 0%, rgba(6, 182, 212, 0.7) 100%);
  border-radius: 40%;
  animation: rotate-wave 8s infinite linear;
  transition: top 1.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.liquid-wave::after {
  content: '';
  position: absolute;
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 40%;
  top: -10px;
  left: 10px;
  animation: rotate-wave 12s infinite linear reverse;
}

@keyframes rotate-wave {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* ========== Transitions ========== */
/* Fade Transition for Image (Apple-like smooth crossfade) */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 1.5s ease-in-out, transform 2s ease-out;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Fade Slide Transition for Text */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.6s cubic-bezier(0.16, 1, 0.3, 1); /* Apple-style spring/ease */
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(10px);
  filter: blur(4px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
  filter: blur(4px);
}

@font-face {
  font-family: "AaYuanWeiTuSi";
  src: url("../assets/ttf/AaYuanWeiTuSi-2.ttf") format("truetype");
  font-display: swap;
  font-style: normal;
  font-weight: 400;
}

/* Colorful Border Button Style */
.colorful-border-btn {
  position: relative;
  border: 1px solid transparent; /* Maintain layout size */
}

.colorful-border-btn::before {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: 1rem; /* rounded-2xl */
  padding: 1.5px; /* Border width */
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

 /* Custom Font Number Text Style */
.glass-num-text {
  font-family: "AaYuanWeiTuSi", sans-serif;
  font-weight: 900; /* Apple-style heavy bold */
  color: #ffffff;
  letter-spacing: 0.02em;
  position: relative;
  z-index: 10;
  /* Add slight stroke to ensure boldness if font lacks bold weight */
  -webkit-text-stroke: 1px #ffffff; 
}
 </style>
