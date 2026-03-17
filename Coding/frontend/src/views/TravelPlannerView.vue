<template>
  <div class="flex w-full h-full overflow-hidden bg-transparent p-6 pt-32 sm:pt-36 gap-6">
    <!-- Left Chat Panel: Floating Card -->
    <div class="w-1/3 min-w-[400px] h-full shadow-2xl rounded-3xl overflow-hidden border border-white/30 bg-gradient-to-br from-[#3f3f46]/35 to-[#18181b]/30 backdrop-blur-2xl ring-1 ring-white/10">
      <ChatWindow />
    </div>
    
    <!-- Right Map Panel: Floating Card -->
    <div class="flex-1 h-full relative shadow-2xl rounded-3xl overflow-hidden border border-white/40 bg-white/10 backdrop-blur-2xl ring-1 ring-black/5">
      <MapContainer />
    </div>
  </div>
</template>

<script setup>
import ChatWindow from '../components/ChatWindow.vue';
import MapContainer from '../components/MapContainer.vue';
</script>
