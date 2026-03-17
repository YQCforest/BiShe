import { createApp } from 'vue'
import { createPinia } from 'pinia'
import './style.css'
import App from './App.vue'

// Amap Security Config - Must be set before loading API
window._AMapSecurityConfig = {
    securityJsCode: import.meta.env.VITE_AMAP_SECURITY_CODE,
};

import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.mount('#app')
