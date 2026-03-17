<template>
  <canvas ref="particleCanvas" class="absolute inset-0"></canvas>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const particleCanvas = ref(null)

// Particle System Logic
let ctx, animationId, particles = []
const mouse = { x: null, y: null, radius: 150 }
const colors = [
  '#60A5FA', // Blue-400
  '#818CF8', // Indigo-400
  '#A78BFA', // Purple-400
  '#F472B6', // Pink-400
  '#2DD4BF'  // Teal-400
]

class Particle {
  constructor(canvas) {
    this.canvas = canvas
    this.x = Math.random() * canvas.width
    this.y = Math.random() * canvas.height
    this.size = Math.random() * 3 + 1
    // Autonomous motion vectors
    this.vx = (Math.random() - 0.5) * 0.8
    this.vy = (Math.random() - 0.5) * 0.8
    this.density = (Math.random() * 30) + 1
    this.color = colors[Math.floor(Math.random() * colors.length)]
    this.alpha = Math.random() * 0.4 + 0.3
  }

  draw() {
    if (!ctx) return
    ctx.fillStyle = this.color
    ctx.globalAlpha = this.alpha
    ctx.shadowBlur = 10
    ctx.shadowColor = this.color
    ctx.beginPath()
    ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2)
    ctx.closePath()
    ctx.fill()
    ctx.shadowBlur = 0 
    ctx.globalAlpha = 1.0 
  }

  update() {
    this.x += this.vx
    this.y += this.vy

    if (this.x < 0 || this.x > this.canvas.width) this.vx = -this.vx
    if (this.y < 0 || this.y > this.canvas.height) this.vy = -this.vy

    if (mouse.x != null && mouse.y != null) {
      let dx = mouse.x - this.x
      let dy = mouse.y - this.y
      let distance = Math.sqrt(dx * dx + dy * dy)
      
      if (distance < mouse.radius) {
        let forceDirectionX = dx / distance
        let forceDirectionY = dy / distance
        let maxDistance = mouse.radius
        let force = (maxDistance - distance) / maxDistance
        let directionX = forceDirectionX * force * this.density * 0.4
        let directionY = forceDirectionY * force * this.density * 0.4
        
        this.x -= directionX
        this.y -= directionY
      }
    }
  }
}

const initParticles = () => {
  particles = []
  const canvas = particleCanvas.value
  if (!canvas) return
  const numberOfParticles = (canvas.width * canvas.height) / 7000
  for (let i = 0; i < numberOfParticles; i++) {
    particles.push(new Particle(canvas))
  }
}

const animate = () => {
  if (!particleCanvas.value || !ctx) return
  ctx.clearRect(0, 0, particleCanvas.value.width, particleCanvas.value.height)
  for (let i = 0; i < particles.length; i++) {
    particles[i].draw()
    particles[i].update()
  }
  connect()
  animationId = requestAnimationFrame(animate)
}

const connect = () => {
  for (let a = 0; a < particles.length; a++) {
    for (let b = a + 1; b < particles.length; b++) {
      let dx = particles[a].x - particles[b].x
      let dy = particles[a].y - particles[b].y
      let distance = Math.sqrt(dx * dx + dy * dy)

      if (distance < 100) {
        ctx.strokeStyle = `rgba(148, 163, 184, ${0.3 * (1 - distance / 100)})`
        ctx.lineWidth = 0.8
        ctx.beginPath()
        ctx.moveTo(particles[a].x, particles[a].y)
        ctx.lineTo(particles[b].x, particles[b].y)
        ctx.stroke()
      }
    }
  }
}

const handleResize = () => {
  if (particleCanvas.value) {
    particleCanvas.value.width = window.innerWidth
    particleCanvas.value.height = window.innerHeight
    initParticles()
  }
}

const handleMouseMove = (event) => {
  mouse.x = event.clientX
  mouse.y = event.clientY
}

onMounted(() => {
  const canvas = particleCanvas.value
  if (!canvas) return
  ctx = canvas.getContext('2d')
  canvas.width = window.innerWidth
  canvas.height = window.innerHeight
  
  window.addEventListener('resize', handleResize)
  window.addEventListener('mousemove', handleMouseMove)
  
  initParticles()
  animate()
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  window.removeEventListener('mousemove', handleMouseMove)
  if (animationId) cancelAnimationFrame(animationId)
})
</script>

<style scoped>
canvas {
  filter: blur(1px);
}
</style>
