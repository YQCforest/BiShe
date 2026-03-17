<template>
  <div id="container" class="w-full h-full relative group">
    <!-- Map Container -->
    
    <!-- Floating 'Clear Route' Button (Top Left) -->
    <div v-if="hasRoute" class="absolute top-6 left-6 z-[1000]">
      <button 
        @click="clearRoute"
        class="flex items-center gap-2 px-4 py-2.5 bg-white/90 backdrop-blur-xl rounded-xl text-slate-600 font-bold text-xs uppercase tracking-wider shadow-lg hover:bg-red-50 hover:text-red-600 hover:shadow-xl transition-all duration-300 ring-1 ring-black/5"
      >
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>
        <span>清除路线</span>
      </button>
    </div>

    <div v-if="dayOptions.length > 1" class="absolute bottom-8 left-1/2 -translate-x-1/2 z-[1000] flex items-center gap-2 px-3 py-2 bg-white/80 backdrop-blur-xl rounded-2xl shadow-glass border border-white/50">
      <button
        v-for="day in dayOptions"
        :key="day"
        @click="selectDay(day)"
        class="px-3 py-1.5 text-xs font-bold rounded-xl transition-all duration-200"
        :class="day === selectedDay ? 'bg-slate-900 text-white shadow-lg' : 'bg-white/70 text-slate-600 hover:bg-white'"
      >
        第{{ day }}天
      </button>
    </div>

    <div v-if="localLocations.length > 0" class="absolute bottom-8 right-8 z-[1000] flex gap-3">
      <div class="bg-white/40 backdrop-blur-xl p-4 rounded-2xl shadow-glass border border-white/40 flex flex-col gap-1 max-w-[200px] transition-all duration-300">
        <span class="text-[10px] text-slate-400 font-bold tracking-wider uppercase">Current Stop</span>
        <div class="text-sm font-bold text-slate-800 truncate">{{ currentStopName }}</div>
      </div>
      
      <button 
        @click="navToNext"
        class="h-16 w-16 bg-slate-900/90 backdrop-blur-md rounded-2xl flex items-center justify-center text-white shadow-xl hover:bg-blue-600 hover:scale-105 active:scale-95 transition-all duration-300 group-hover:shadow-2xl"
      >
        <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
      </button>
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref, computed, watch } from 'vue';
import AMapLoader from '@amap/amap-jsapi-loader';
import { storeToRefs } from 'pinia';
import { usePlannerStore } from '../stores/plannerStore';

const plannerStore = usePlannerStore();
const { currentMapData } = storeToRefs(plannerStore);
const { clearMapData } = plannerStore;

let map = null;
let markers = [];
let polyline = null;
let driving = null; // AMap.Driving instance
const localLocations = ref([]);
const currentIndex = ref(0);
const selectedDay = ref(1);
const dayOptions = ref([]);

const currentStopName = computed(() => {
  if (localLocations.value.length === 0) return '';
  return localLocations.value[currentIndex.value].name;
});
const hasRoute = computed(() => {
  const localCount = Array.isArray(localLocations.value) ? localLocations.value.length : 0;
  const storeCount = Array.isArray(currentMapData.value) ? currentMapData.value.length : 0;
  return localCount > 0 || storeCount > 0;
});

// Initialize Map
const initMap = async () => {
  try {
    const AMap = await AMapLoader.load({
      key: import.meta.env.VITE_AMAP_KEY,
      version: "2.0",
      plugins: ["AMap.Driving", "AMap.PlaceSearch", "AMap.AutoComplete", "AMap.ControlBar"],
    });

    map = new AMap.Map("container", {
      viewMode: "3D",
      zoom: 11,
      center: [116.397428, 39.90923], // Default Beijing
      rotateEnable: true,
      pitchEnable: true,
      pitch: 50,
    });

    // Add 3D Control Bar (Compass, Tilt, Rotate)
    map.addControl(new AMap.ControlBar({
      position: {
        top: '20px',
        right: '20px'
      }
    }));

    console.log("Map initialized successfully");
    
    // Check if we have data to draw on init
    if (currentMapData.value && currentMapData.value.length > 0) {
      drawItinerary(currentMapData.value);
    }

  } catch (e) {
    console.error("Map init failed", e);
    alert("Map failed to load. Check console.");
  }
};

const navToNext = () => {
  if (!map || localLocations.value.length === 0) return;

  // Increment index (loop)
  currentIndex.value = (currentIndex.value + 1) % localLocations.value.length;
  
  const target = localLocations.value[currentIndex.value];
  let lon, lat;
  if (typeof target.location === 'string') {
    [lon, lat] = target.location.split(',').map(Number);
  } else if (Array.isArray(target.location)) {
    [lon, lat] = target.location.map(Number);
  }
  
  if (lon !== undefined && lat !== undefined && !isNaN(lon) && !isNaN(lat)) {
    // Smooth animation to new center
    map.setZoomAndCenter(18, [lon, lat], false, 1000); // Zoom 18 for closer view
  }
};

const clearRoute = () => {
  clearMapData(); // Updates store
};

// Expose method to draw markers and path
const drawItinerary = (locations) => {
  if (Array.isArray(locations) && locations.length > 0 && locations[0]?.day && Array.isArray(locations[0]?.locations)) {
    dayOptions.value = locations.map(d => d.day);
    if (!dayOptions.value.includes(selectedDay.value)) {
      selectedDay.value = dayOptions.value[0] ?? 1;
    }
    const dayData = locations.find(d => d.day === selectedDay.value);
    localLocations.value = dayData ? dayData.locations : [];
  } else if (Array.isArray(locations)) {
    const days = Array.from(new Set(locations.map(l => Number(l.day)).filter(d => !Number.isNaN(d))));
    dayOptions.value = days.sort((a, b) => a - b);
    if (dayOptions.value.length > 0) {
      if (!dayOptions.value.includes(selectedDay.value)) {
        selectedDay.value = dayOptions.value[0];
      }
      localLocations.value = locations.filter(l => Number(l.day) === Number(selectedDay.value));
    } else {
      selectedDay.value = 1;
      localLocations.value = locations;
    }
  } else {
    dayOptions.value = [];
    selectedDay.value = 1;
    localLocations.value = locations || [];
  }

  if (!map) {
    console.warn("Cannot draw itinerary: map not ready");
    return;
  }
  
  if (!localLocations.value || localLocations.value.length === 0) {
    // Clear map if empty
    if (markers.length > 0) map.remove(markers);
    if (polyline) map.remove(polyline);
    if (driving) driving.clear();
    markers = [];
    // localLocations.value = []; // Already handled above
    return;
  }

  currentIndex.value = 0; // Reset start

  // Clear previous
  if (markers.length > 0) map.remove(markers);
  if (polyline) map.remove(polyline);
  if (driving) driving.clear();
  markers = [];

  const path = [];
  const Amap = window.AMap || (map && map.constructor.namespace);
  
  if (!Amap) {
    console.error("AMap namespace not found");
    return;
  }

  localLocations.value.forEach((loc, index) => {
    if (!loc.location) {
      console.warn(`Location missing at index ${index}`, loc);
      return;
    }
    
    // Parse location: support both "lon,lat" string and [lon, lat] array
    let lon, lat;
    if (typeof loc.location === 'string') {
      [lon, lat] = loc.location.split(',').map(Number);
    } else if (Array.isArray(loc.location)) {
      [lon, lat] = loc.location.map(Number);
    } else {
      console.error(`Invalid location format at index ${index}`, loc.location);
      return;
    }
    
    if (isNaN(lon) || isNaN(lat)) {
      console.error(`Invalid coordinates at index ${index}: ${lon}, ${lat}`);
      return;
    }
    
    // Add current location to path buffer
    path.push([lon, lat]);

    // IGNORE detailedPath from backend as it causes messy routes
    // We rely on AMap.Driving to generate real road paths
    /*
    if (loc.detailedPath) {
      const segments = loc.detailedPath.split(';');
      segments.forEach(seg => {
        if (seg) {
          const [plon, plat] = seg.split(',').map(Number);
          path.push([plon, plat]);
        }
      });
    }
    */

    // Create Marker
    const marker = new Amap.Marker({
      position: [lon, lat],
      title: loc.name,
      label: {
        content: `
          <div class="liquid-glass-label">
            <span class="index">${index + 1}</span>
            <span class="name">${loc.name}</span>
          </div>
        `,
        direction: 'top',
        offset: new Amap.Pixel(0, -10)
      },
      extData: {
        description: loc.description || '暂无详细介绍'
      }
    });

    // Add Hover Interaction (InfoWindow - Custom Liquid Glass)
    marker.on('mouseover', (e) => {
      const infoWindow = new Amap.InfoWindow({
        content: `
          <div class="liquid-glass-info animate-in fade-in zoom-in duration-300">
            <div class="info-header">
              <div class="header-icon">
                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>
              </div>
              <h4>${loc.name}</h4>
            </div>
            <p>${e.target.getExtData().description}</p>
            <div class="info-footer">
              <span>EXPLORER GUIDE</span>
            </div>
          </div>
        `,
        offset: new Amap.Pixel(0, -40),
        closeWhenClickMap: true,
        showShadow: false,
        isCustom: true // Fully custom Liquid Glass
      });
      infoWindow.open(map, e.target.getPosition());
      
      // Auto-close on mouseout
      marker.on('mouseout', () => {
        infoWindow.close();
      }, { once: true });
    });

    map.add(marker);
    markers.push(marker);
  });

  // Focus on the first point by default (Zoom 18)
  if (path.length > 0) {
    map.setZoomAndCenter(18, path[0]); 
  } else {
    map.setFitView();
  }

    // --- Real-time Driving Route (Frontend Calculation) ---
    if (path.length > 1) {
      if (!driving) {
        driving = new Amap.Driving({
          map: map,
          hideMarkers: true, // Keep our custom Liquid Glass markers
          showTraffic: false, // Clean look
          autoFitView: false, // We control view manually
          policy: Amap.DrivingPolicy.LEAST_TIME
        });
      }
      
      driving.clear(); // Clear previous routes

      // AMap Driving supports max 16 waypoints. 
      // We take Start (0), End (Last), and Waypoints (Middle)
      const start = path[0];
      const end = path[path.length - 1];
      const waypoints = path.slice(1, -1);

      if (waypoints.length <= 16) {
        driving.search(start, end, { waypoints: waypoints }, (status, result) => {
          if (status === 'complete') {
            console.log('Real-time route drawn successfully');
          } else {
            console.warn('Real-time route failed, status:', status);
            // Fallback to straight line if driving route fails
            polyline = new Amap.Polyline({
              path: path,
              isOutline: true,
              outlineColor: '#ffffff',
              borderWeight: 2,
              strokeColor: "#3b82f6", 
              strokeOpacity: 0.8,
              strokeWeight: 6, 
              strokeStyle: "dashed", // Dashed to indicate "straight line approximation"
              zIndex: 50,
              showDir: true
            });
            map.add(polyline);
          }
        });
      } else {
        console.warn('Too many waypoints for single driving request, falling back to polyline');
        // Fallback for very long lists
        polyline = new Amap.Polyline({
          path: path,
          isOutline: true,
          outlineColor: '#ffffff',
          borderWeight: 2,
          strokeColor: "#3b82f6", 
          strokeOpacity: 0.8,
          strokeWeight: 6, 
          zIndex: 50,
          showDir: true
        });
        map.add(polyline);
      }
    }
};

const selectDay = (day) => {
  if (day === selectedDay.value) return;
  selectedDay.value = day;
  drawItinerary(currentMapData.value);
};

// Watch for store changes
watch(currentMapData, (newData) => {
  drawItinerary(newData);
}, { deep: true, immediate: true });

onMounted(() => {
  initMap();
});

onUnmounted(() => {
  if (map) map.destroy();
});
</script>

<style>
/* CSS for Map Markers and InfoWindows (Liquid Glass) */
.liquid-glass-label {
  background: rgba(255, 255, 255, 0.65);
  backdrop-filter: blur(24px) saturate(210%);
  -webkit-backdrop-filter: blur(24px) saturate(210%);
  border: 1px solid rgba(255, 255, 255, 0.7);
  border-radius: 14px;
  padding: 8px 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
  pointer-events: none;
}

.liquid-glass-label .index {
  background: #2563eb;
  color: white;
  width: 20px;
  height: 20px;
  border-radius: 7px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 900;
}

.liquid-glass-label .name {
  color: #0f172a;
  font-weight: 800;
  font-size: 14px;
  letter-spacing: -0.025em;
}

/* Custom InfoWindow Style */
.amap-info-contentContainer {
  filter: drop-shadow(0 25px 60px rgba(0, 0, 0, 0.18));
}

.liquid-glass-info {
  background: rgba(255, 255, 255, 0.82);
  backdrop-filter: blur(35px) saturate(250%);
  -webkit-backdrop-filter: blur(35px) saturate(250%);
  border: 1px solid rgba(255, 255, 255, 0.95);
  border-radius: 28px;
  padding: 24px;
  min-width: 260px;
  max-width: 320px;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.4);
  position: relative;
}

.liquid-glass-info::after {
  content: '';
  position: absolute;
  bottom: -10px;
  left: 50%;
  transform: translateX(-50%);
  border-left: 10px solid transparent;
  border-right: 10px solid transparent;
  border-top: 10px solid rgba(255, 255, 255, 0.85);
  filter: blur(1px);
}

.info-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.header-icon {
  width: 28px;
  height: 28px;
  background: #3b82f6;
  color: white;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.liquid-glass-info h4 {
  margin: 0;
  color: #0f172a;
  font-size: 16px;
  font-weight: 900;
  letter-spacing: -0.01em;
}

.liquid-glass-info p {
  margin: 0;
  color: #475569;
  font-size: 13px;
  line-height: 1.6;
  font-weight: 500;
}

.info-footer {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid rgba(0, 0, 0, 0.05);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-footer span {
  font-size: 9px;
  font-weight: 900;
  color: #94a3b8;
  letter-spacing: 0.15em;
  text-transform: uppercase;
}

#container {
  width: 100%;
  height: 100%;
}

.amap-logo, .amap-copyright {
  display: none !important; /* Hide for cleaner look */
}

/* Overrides for Amap default styles to remove ugly blue border */
/* No :deep needed here as style is not scoped */
.amap-marker-content {
  background-color: transparent !important;
  border: none !important;
  padding: 0 !important;
  box-shadow: none !important;
  white-space: normal !important;
  overflow: visible !important;
}

.amap-marker-label {
  border: none !important;
  background-color: transparent !important;
  box-shadow: none !important;
  padding: 0 !important;
  overflow: visible !important;
}
</style>
