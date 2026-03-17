<template>
  <div class="relative w-screen h-screen overflow-hidden flex flex-col">
    <!-- Background Stack -->
    <div class="fixed inset-0 z-0 pointer-events-none">
      <canvas id="starfield" class="absolute inset-0"></canvas>
    </div>

    <!-- UI Layer -->
    <header v-if="$route.name !== 'login'" class="fixed top-8 left-1/2 -translate-x-1/2 z-[100] max-w-fit pointer-events-none px-4 sm:px-0">
      <nav class="liquid-glass pointer-events-auto flex items-center justify-between gap-8 px-6 py-3 
                  rounded-full
                  transition-all duration-500 hover:shadow-[0_20px_40px_-10px_rgba(0,0,0,0.1)] hover:-translate-y-0.5">
        
        <router-link to="/" class="flex items-center gap-3 group active:scale-90 transition-transform duration-200">
          <div class="w-8 h-8 bg-slate-900 rounded-xl flex items-center justify-center 
                      shadow-[0_4px_12px_rgba(0,0,0,0.2)] border border-white/20
                      group-hover:rotate-12 transition-all duration-500">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="white">
              <path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z"></path>
            </svg>
          </div>
          <span class="font-bold text-base text-white tracking-tighter sm:block hidden">MATS</span>
        </router-link>

        <!-- Center: Nav Links (Glass Pills) -->
        <div class="flex items-center gap-2 p-1 rounded-full text-white">
          <router-link to="/" 
            class="group flex items-center gap-2 px-5 py-1.5 rounded-full text-sm font-bold text-white transition-all duration-300 relative active:scale-95 hover:text-white hover:bg-white/10"
            active-class="bg-white/20 text-white shadow-[0_4px_12px_rgba(79,70,229,0.12)] border border-white/20 scale-100 !opacity-100"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 32.041 32" fill="currentColor"
                 class="w-4 h-4 transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-6 group-active:rotate-0">
              <path d="M30,22v-4h-3.961l-2-2l-8.02,8L18,26c0,2.106,0,3.921,0,6c1,0,3,0,4,0c0-2,0-3.666,0-6h4v6 c1,0,3,0,4,0c0-2,0-3.666,0-6l2-2L30,22z"/>
              <path d="M12.022,0h-0.002h-0.001C5.688,0.018,0.932,4.756,0.164,10.237C0.062,10.96,0,11.625,0,12.278 c-0.007,1.999,0.617,3.747,2.081,6.33C3.55,21.212,5.904,24.79,9.59,30.727l0.023,0.037L9.64,30.8c0.588,0.786,1.488,1.2,2.371,1.2 h0.01h0.01c0.883,0,1.783-0.414,2.37-1.2l0.026-0.035l0.023-0.037c0.806-1.298,1.548-2.484,2.232-3.572l-1.693-1.064 c-0.673,1.071-1.405,2.24-2.198,3.516c-0.2,0.259-0.475,0.382-0.771,0.39c-0.296-0.008-0.571-0.131-0.771-0.39 c-3.671-5.91-6.025-9.497-7.425-11.982C2.413,15.11,2.007,13.842,2,12.278c0-0.524,0.05-1.096,0.144-1.763 C2.783,5.981,6.739,2.004,12.02,2c5.281,0.004,9.237,3.981,9.875,8.515v0c0.094,0.667,0.144,1.239,0.144,1.763 c-0.001,0.706-0.087,1.33-0.299,2.043l1.916,0.574c0.267-0.886,0.384-1.739,0.383-2.616c0-0.653-0.062-1.318-0.164-2.041v0 C23.107,4.756,18.351,0.018,12.022,0z"/>
              <path d="M8.039,12c0.002,2.208,1.792,3.998,4,4c2.208-0.002,3.998-1.792,4-4c-0.002-2.208-1.792-3.998-4-4 C9.831,8.002,8.041,9.792,8.039,12z M14.039,12c-0.002,1.1-0.9,1.998-2,2c-1.1-0.002-1.998-0.9-2-2c0.002-1.1,0.9-1.998,2-2 C13.14,10.002,14.038,10.9,14.039,12z"/>
            </svg>
            <span>首页</span>
          </router-link>

          <router-link to="/planner" 
            class="group flex items-center gap-2 px-5 py-1.5 rounded-full text-sm font-bold text-white transition-all duration-300 relative active:scale-95 hover:text-white hover:bg-white/10"
            active-class="bg-white/20 text-white shadow-[0_4px_12px_rgba(79,70,229,0.12)] border border-white/20 scale-100 !opacity-100"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 64 64" fill="currentColor"
                 class="w-4 h-4 transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-6 group-active:rotate-0">
              <g id="strategy_1_"><g><path d="M60,3H4C3.4,3,3,3.4,3,4v40c0,0.6,0.4,1,1,1h12v3c0,0.6,0.4,1,1,1h5.6l-3.6,10.7c-0.1,0.3-0.1,0.6,0.1,0.9    c0.2,0.3,0.5,0.4,0.8,0.4h4c0.4,0,0.8-0.3,0.9-0.7l0.8-2.3h12.6l0.8,2.3c0.1,0.4,0.5,0.7,0.9,0.7h4c0.3,0,0.6-0.2,0.8-0.4    c0.2-0.3,0.2-0.6,0.1-0.9L41.4,49H47c0.6,0,1-0.4,1-1v-3h12c0.6,0,1-0.4,1-1V4C61,3.4,60.6,3,60,3z M23.3,59h-1.9l3.3-10h1.9    L23.3,59z M35.3,49l1,3h-8.6l1-3H35.3z M26.4,56l0.7-2h9.9l0.7,2H26.4z M42.6,59h-1.9l-3.3-10h1.9L42.6,59z M46,47h-6h-4h-8h-4h-6    v-2h28V47z M59,43H47H17H5V5h54V43z"/><path d="M18,36h14.5c3.6,0,6.5-2.9,6.5-6.5S36.1,23,32.5,23h-1C29,23,27,21,27,18.5s2-4.5,4.5-4.5H46c0.6,0,1-0.4,1-1s-0.4-1-1-1    H31.5c-3.6,0-6.5,2.9-6.5,6.5s2.9,6.5,6.5,6.5h1c2.5,0,4.5,2,4.5,4.5S35,34,32.5,34H18c-0.6,0-1,0.4-1,1S17.4,36,18,36z"/><path d="M20,21c1.7,0,3-1.3,3-3s-1.3-3-3-3s-3,1.3-3,3S18.3,21,20,21z M20,17c0.6,0,1,0.4,1,1s-0.4,1-1,1s-1-0.4-1-1    S19.4,17,20,17z"/><path d="M43,27c-1.7,0-3,1.3-3,3s1.3,3,3,3s3-1.3,3-3S44.7,27,43,27z M43,31c-0.6,0-1-0.4-1-1s0.4-1,1-1s1,0.4,1,1S43.6,31,43,31z    "/><path d="M48.3,15.7c0.2,0.2,0.5,0.3,0.7,0.3s0.5-0.1,0.7-0.3l1.3-1.3l1.3,1.3c0.2,0.2,0.5,0.3,0.7,0.3s0.5-0.1,0.7-0.3    c0.4-0.4,0.4-1,0-1.4L52.4,13l1.3-1.3c0.4-0.4,0.4-1,0-1.4s-1-0.4-1.4,0L51,11.6l-1.3-1.3c-0.4-0.4-1-0.4-1.4,0s-0.4,1,0,1.4    l1.3,1.3l-1.3,1.3C47.9,14.7,47.9,15.3,48.3,15.7z"/><path d="M10.3,37.7c0.2,0.2,0.5,0.3,0.7,0.3s0.5-0.1,0.7-0.3l1.3-1.3l1.3,1.3c0.2,0.2,0.5,0.3,0.7,0.3s0.5-0.1,0.7-0.3    c0.4-0.4,0.4-1,0-1.4L14.4,35l1.3-1.3c0.4-0.4,0.4-1,0-1.4s-1-0.4-1.4,0L13,33.6l-1.3-1.3c-0.4-0.4-1-0.4-1.4,0s-0.4,1,0,1.4    l1.3,1.3l-1.3,1.3C9.9,36.7,9.9,37.3,10.3,37.7z"/></g></g>
            </svg>
            <span>规划</span>
          </router-link>

          <router-link to="/diary" 
            class="group flex items-center gap-2 px-5 py-1.5 rounded-full text-sm font-bold text-white transition-all duration-300 relative active:scale-95 hover:text-white hover:bg-white/10"
            active-class="bg-white/20 text-white shadow-[0_4px_12px_rgba(79,70,229,0.12)] border border-white/20 scale-100 !opacity-100"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"
                 class="w-4 h-4 transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-6 group-active:rotate-0">
              <path d="M16.25,1 C16.7628358,1 17.1855072,1.38604019 17.2432723,1.88337887 L17.25,2 L17.25,4 C17.25,4.55228475 16.8022847,5 16.25,5 C15.6977153,5 15.25,4.55228475 15.25,4 L15.25,3.5 L8.75,3.5 L8.75,4 C8.75,4.55228475 8.30228475,5 7.75,5 C7.19771525,5 6.75,4.55228475 6.75,4 L6.75,3.5 L6,3.5 C4.64269002,3.5 3.53801707,4.5816677 3.50096045,5.93002379 L3.5,7.5 L20.5,7.5 L20.5,6 C20.5,4.70385488 19.5136228,3.6380905 18.250561,3.51239958 L18.2509202,2.00774235 C20.3431683,2.13724416 22,3.87513518 22,6 L22,18 C22,20.209139 20.209139,22 18,22 L6,22 C3.790861,22 2,20.209139 2,18 L2,6 C2,3.790861 3.790861,2 6,2 L6.75,2 C6.75,1.44771525 7.19771525,1 7.75,1 C8.30228475,1 8.75,1.44771525 8.75,2 L15.25,2 C15.25,1.44771525 15.6977153,1 16.25,1 Z M20.5,9 L3.5,9 L3.5,18 C3.5,19.35731 4.5816677,20.4619829 5.93002379,20.4990396 L6,20.5 L18,20.5 C19.35731,20.5 20.4619829,19.4183323 20.4990396,18.0699762 L20.5,18 L20.5,9 Z" fill-rule="nonzero"/>
            </svg>
            <span>日记</span>
          </router-link>

          <router-link to="/news" 
            class="group flex items-center gap-2 px-5 py-1.5 rounded-full text-sm font-bold text-white transition-all duration-300 relative active:scale-95 hover:text-white hover:bg-white/10"
            active-class="bg-white/20 text-white shadow-[0_4px_12px_rgba(79,70,229,0.12)] border border-white/20 scale-100 !opacity-100"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 64 64" fill="currentColor"
                 class="w-4 h-4 transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-6 group-active:rotate-0">
              <path d="M55,21V11h-4V1H5v57c0,2.757,2.243,5,5,5h44c2.757,0,5-2.243,5-5V21H55z M10,61c-1.654,0-3-1.346-3-3V3h42v55   c0,1.125,0.373,2.164,1.002,3H10z M57,58c0,1.654-1.346,3-3,3s-3-1.346-3-3V13h2v42h2V23h2V58z"/>
              <rect height="2" width="2" x="53" y="57"/>
              <path d="M39.373,47.209L36,46.246v-0.267c1.246-0.939,2-2.416,2-3.979v-1.828c0-2.646-1.982-4.907-4.513-5.148   c-1.401-0.138-2.81,0.33-3.85,1.275C28.597,37.245,28,38.594,28,40v2c0,1.563,0.754,3.04,2,3.979v0.267l-3.374,0.963   C24.491,47.82,23,49.797,23,52.018V55h20v-2.982C43,49.797,41.509,47.82,39.373,47.209z M41,53H25v-0.982   c0-1.332,0.895-2.519,2.176-2.885L32,47.754V44.87l-0.497-0.289C30.562,44.033,30,43.068,30,42v-2c0-0.844,0.358-1.653,0.982-2.221   c0.633-0.576,1.448-0.843,2.315-0.766C34.813,37.158,36,38.546,36,40.172V42c0,1.068-0.562,2.033-1.503,2.581L34,44.87v2.884   l4.823,1.379C40.105,49.499,41,50.686,41,52.018V53z"/>
              <path d="M19,59h28V31H19V59z M21,33h24v24H21V33z"/>
              <path d="M21,29c6.617,0,12-5.383,12-12S27.617,5,21,5S9,10.383,9,17S14.383,29,21,29z M21,27c-4.078,0-7.588-2.458-9.143-5.967   c1.205,0.082,2.332,0.569,3.194,1.431l0.207,0.207C16.114,23.528,17.253,24,18.465,24C20.966,24,23,21.966,23,19.465V18.5   c0-1.93-1.57-3.5-3.5-3.5c-0.827,0-1.5-0.673-1.5-1.5V12c0-1.435-0.463-2.849-1.288-4.02c1.034-0.494,2.161-0.821,3.353-0.932   C20.037,7.274,20,7.501,20,7.728c0,1.75,0.783,3.381,2.15,4.474l1.704,1.362C24.582,14.146,25,15.016,25,15.947   C25,18.733,27.267,21,30.053,21c0.036,0,0.074-0.007,0.11-0.008C28.618,24.524,25.094,27,21,27z M31,17   c0,0.661-0.068,1.307-0.191,1.933C30.555,18.973,30.302,19,30.053,19C28.369,19,27,17.631,27,15.947c0-1.542-0.69-2.98-1.896-3.945   l-1.704-1.363C22.51,9.928,22,8.866,22,7.728c0-0.222,0.022-0.445,0.066-0.669C27.08,7.593,31,11.846,31,17z M15.008,9.013   C15.647,9.155,16.29,9.395,16.903,9.757l0.207-0.207C18.173,8.487,19.534,8,21,8c0.23,0,0.463,0.011,0.697,0.033   c-0.916-0.045-1.826,0.126-2.671,0.514C17.788,9.125,17,10.236,17,11.5v3.965C16.327,15.829,15.698,16.38,15.11,16.969   C14.382,17.697,13.781,18.423,13.344,19.261C12.44,20.998,12,23.004,12,25.431C12,25.968,12.433,26.403,12.969,26.403h2.62   c0.257,0,0.504-0.103,0.685-0.283c0.182-0.182,0.284-0.428,0.284-0.686c0-0.468-0.089-0.918-0.264-1.336   c-0.12-0.287-0.093-0.615,0.07-0.876c0.163-0.262,0.443-0.419,0.75-0.419h0.771c0.177,0,0.347-0.071,0.472-0.196   C18.508,22.482,19,21.841,19,21.161v-2.07c0-0.584,0.37-1.114,0.92-1.317c0.551-0.203,1.166-0.026,1.528,0.44l1.103,1.419   C22.775,19.921,23,20.211,23,20.5v4c0,0.827,0.673,1.5,1.5,1.5S26,25.327,26,24.5V19c0-1.654,1.346-3,3-3s3,1.346,3,3v1   c0,0.552,0.447,1,1,1s1-0.448,1-1v-1c0-2.757-2.243-5-5-5s-5,2.243-5,5v0.613l-0.522-0.672C22.687,17.92,21.661,17.625,20.741,17.965   c-0.919,0.34-1.536,1.223-1.536,2.196v1c0,0.202-0.134,0.384-0.32,0.434c-0.187,0.05-0.385-0.035-0.471-0.206   C18.355,21.275,18.196,21.189,18.115,21.189h-0.229c-0.892,0-1.705,0.457-2.176,1.222c-0.47,0.765-0.548,1.717-0.208,2.548   C15.544,24.996,15.589,25.003,15.589,25.003h-1.62c-0.286,0-0.403-0.389-0.403-1.403c0-2.14,0.377-3.876,1.121-5.161   c0.521-0.901,1.18-1.666,1.961-2.274c0.217-0.169,0.352-0.428,0.352-0.702V11.5c0-0.879,0.505-1.636,1.246-2.023   C17.297,9.366,16.273,9.25,15.289,9.152C15.195,9.143,15.102,9.133,15.008,9.013z"/>
            </svg>
            <span>新闻</span>
          </router-link>

          <router-link to="/history" 
            class="group flex items-center gap-2 px-5 py-1.5 rounded-full text-sm font-bold text-white transition-all duration-300 relative active:scale-95 hover:text-white hover:bg-white/10"
            active-class="bg-white/20 text-white shadow-[0_4px_12px_rgba(79,70,229,0.12)] border border-white/20 scale-100 !opacity-100"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"
                 class="w-4 h-4 transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-6 group-active:rotate-0">
              <path d="M5.16518419,2.57620554 C5.23032605,2.95027159 5.00619138,3.30782143 4.65406384,3.41955265 L4.55497685,3.44375784 C3.9321692,3.55221689 3.55454772,3.90661575 3.4379025,4.53647027 L3.43725139,4.55328493 L3.43725139,4.55328493 C3.42437048,4.62725138 3.4145892,4.70346756 3.40785028,4.78183766 C3.38220862,5.10885058 3.41562141,5.49810048 3.50863124,5.95193211 C3.8725353,7.72756334 5.14227728,10.0693921 7.10880397,12.4830277 C8.19358498,13.8144442 9.39454932,15.0484395 10.6227984,16.1318566 L11.1506022,16.5868042 C12.174958,17.4493848 13.2093604,18.2030126 14.2029863,18.817298 C15.6239991,19.6927126 16.9453293,20.268214 18.0482214,20.4942445 C18.3798235,20.5622042 18.6769465,20.5983461 18.9407825,20.6033079 C19.1201667,20.6040383 19.2901082,20.5906753 19.4495909,20.5629021 L19.4875445,20.5604034 C20.1024987,20.4386981 20.4493139,20.0627979 20.5563957,19.4478989 C20.6274595,19.0398269 21.0158759,18.7666277 21.423948,18.8376916 C21.8320201,18.9087554 22.1052192,19.2971718 22.0341553,19.7052439 C21.8061982,21.0142491 20.9818536,21.793546 19.775485,22.0238675 C19.7536305,22.0313928 19.7305082,22.0365568 19.7069358,22.0406618 C19.2593937,22.1185992 18.764416,22.1178209 18.2323309,22.0453744 C18.0736593,22.0248062 17.9119702,21.9974981 17.7470657,21.963702 C17.1076557,21.8326591 16.4191403,21.6075572 15.6956888,21.2956156 C14.5520107,21.7499455 13.305207,22 12,22 C6.4771525,22 2,17.5228475 2,12 C2,10.6942816 2.25025042,9.44701238 2.70540536,8.30353815 L2.62295143,8.10358498 L2.62295143,8.10358498 C2.46456454,7.7206948 2.33175211,7.34868568 2.22493063,6.98914092 C1.92536024,5.98589468 1.82469767,5.06997198 1.95949174,4.29593997 C1.9661459,4.25772958 1.97558254,4.22070173 1.98755724,4.18502833 C2.22678482,2.9999799 3.00323112,2.19141206 4.29763188,1.9659982 C4.70570394,1.89493435 5.09412034,2.16813348 5.16518419,2.57620554 Z M3.68695603,10.2194918 C3.56418586,10.7956614 3.5,11.390335 3.5,12 C3.5,16.6944204 7.30557963,20.5 12,20.5 C12.6096278,20.5 13.2042661,20.435822 13.7775271,20.3138536 C13.4079722,20.0951433 13.0331256,19.8591447 12.6546006,19.6054761 C11.425988,18.7839051 10.1774328,17.7899312 8.97495566,16.6678274 C6.79154208,14.6367696 4.94531436,12.364871 3.68695603,10.2194918 Z M12,2 C17.5228475,2 22,6.4771525 22,12 C22,15.0228631 20.6587407,17.7324583 18.5388806,19.5661271 C18.4478876,19.5527016 18.3509766,19.5355652 18.2489751,19.5146606 C17.8026986,19.4231992 17.3060153,19.2626398 16.7714958,19.0371779 C19.0214067,17.5069472 20.5,14.9261456 20.5,12 C20.5,7.30557963 16.6944204,3.5 12,3.5 C9.07428548,3.5 6.49381318,4.97815764 4.96465261,7.22840341 C4.74110179,6.69725335 4.58045586,6.2011114 4.48825273,5.75121601 C4.46690118,5.64703339 4.44953626,5.54843413 4.43601165,5.45550732 C6.27093196,3.33958168 8.97902795,2 12,2 Z" fill-rule="nonzero"/>
            </svg>
            <span>历史</span>
          </router-link>
        </div>

        <!-- Right: Profile (Organic Circular) -->
        <router-link to="/profile" 
           class="w-8 h-8 rounded-full bg-gradient-to-br from-slate-50 to-slate-100 border border-slate-200 flex items-center justify-center text-[10px] font-black text-slate-900 hover:bg-white hover:shadow-lg active:scale-90 transition-all uppercase"
           active-class="ring-2 ring-slate-900 ring-offset-2 shadow-inner"
        >
          {{ userName ? userName.substring(0, 2) : '我' }}
        </router-link>
      </nav>
    </header>

    <!-- Main Content Area: Padding Top for floating navbar -->
    <main :class="['flex-1 overflow-hidden z-10 relative']">
      <!-- Router View with Transition -->
      <!-- Router View with Apple-style "Glide" Transition -->
      <router-view v-slot="{ Component }">
        <transition 
          enter-active-class="transition-all duration-500 cubic-bezier(0.16, 1, 0.3, 1)"
          enter-from-class="opacity-0 translate-y-8 scale-[0.98]"
          enter-to-class="opacity-100 translate-y-0 scale-100"
          leave-active-class="transition-all duration-300 cubic-bezier(0.16, 1, 0.3, 1)"
          leave-from-class="opacity-100 scale-100"
          leave-to-class="opacity-0 scale-[1.02] translate-y-4"
          mode="out-in"
        >
          <component :is="Component" :key="$route.fullPath" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const userName = ref(localStorage.getItem('userName'))
let canvas
let ctx
let stars = []
let shootingStars = []
const numStars = 360
let animationId

const resizeCanvas = () => {
  if (!canvas) return
  canvas.width = window.innerWidth
  canvas.height = window.innerHeight
  initStars()
}

const initStars = () => {
  stars = Array.from({ length: numStars }, () => ({
    angle: Math.random() * Math.PI * 2,
    radius: Math.random() * Math.sqrt(canvas.width ** 2 + canvas.height ** 2),
    speed: Math.random() * 0.0003 + 0.00015,
    size: Math.random() * 1.2 + 0.5,
  }))
}

const spawnShootingStar = () => {
  if (shootingStars.length === 0 && Math.random() < 0.01) {
    shootingStars.push({
      x: Math.random() * canvas.width * 0.5,
      y: Math.random() * canvas.height * 0.5,
      vx: 3 + Math.random() * 2,
      vy: 1 + Math.random() * 1.5,
      life: 80,
      initialLife: 80,
    })
  }
}

const animate = () => {
  if (!canvas || !ctx) return
  const centerX = canvas.width
  const centerY = canvas.height

  ctx.fillStyle = "#161618"
  ctx.fillRect(0, 0, canvas.width, canvas.height)

  stars.forEach((star, i) => {
    star.angle += star.speed
    const x = centerX + star.radius * Math.cos(star.angle)
    const y = centerY + star.radius * Math.sin(star.angle)
    const flicker = 0.4 + Math.abs(Math.sin(Date.now() * 0.0015 + i)) * 0.5
    ctx.beginPath()
    ctx.fillStyle = `rgba(255, 255, 255, ${flicker})`
    ctx.arc(x, y, star.size, 0, Math.PI * 2)
    ctx.fill()
  })

  spawnShootingStar()
  for (let i = shootingStars.length - 1; i >= 0; i--) {
    const s = shootingStars[i]
    const opacity = s.life / s.initialLife
    const grad = ctx.createLinearGradient(s.x, s.y, s.x - s.vx * 35, s.y - s.vy * 35)
    grad.addColorStop(0, `rgba(255, 255, 255, ${opacity})`)
    grad.addColorStop(1, `rgba(255, 255, 255, 0)`)
    ctx.strokeStyle = grad
    ctx.lineWidth = 2
    ctx.beginPath()
    ctx.moveTo(s.x, s.y)
    ctx.lineTo(s.x - s.vx * 18, s.y - s.vy * 18)
    ctx.stroke()
    s.x += s.vx
    s.y += s.vy
    s.life -= 1
    if (s.life <= 0) {
      shootingStars.splice(i, 1)
    }
  }
  animationId = requestAnimationFrame(animate)
}

// Update userName when navigating (in case of login/logout)
watch(() => route.path, () => {
  userName.value = localStorage.getItem('userName')
})

onMounted(() => {
  userName.value = localStorage.getItem('userName')
  canvas = document.getElementById("starfield")
  if (!canvas) return
  ctx = canvas.getContext("2d")
  window.addEventListener("resize", resizeCanvas)
  resizeCanvas()
  animate()
})

onUnmounted(() => {
  window.removeEventListener("resize", resizeCanvas)
  if (animationId) cancelAnimationFrame(animationId)
  canvas = null
  ctx = null
})
</script>

<style>
/* Make sure html and body take full size */
html, body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  font-family: 'Inter', sans-serif;
  background: black;
}

#starfield {
  position: fixed;
  top: 0;
  left: 0;
  z-index: 0;
  width: 100%;
  height: 100%;
  display: block;
  pointer-events: none;
}

/* Liquid Glass Effect - Optimized for Floating Feel */
.liquid-glass {
  background: rgba(255, 255, 255, 0.35);
  backdrop-filter: blur(24px) saturate(180%);
  -webkit-backdrop-filter: blur(24px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.3);
  box-shadow: 
      0 10px 30px -10px rgba(0, 0, 0, 0.06),
      inset 0 0 0 1px rgba(255, 255, 255, 0.2);
  position: relative;
  overflow: hidden;
}

.liquid-glass::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg,
      transparent,
      rgba(255, 255, 255, 0.8),
      transparent);
  transition: left 0.7s;
  pointer-events: none;
}

.liquid-glass:hover::before {
  left: 100%;
}

</style>
