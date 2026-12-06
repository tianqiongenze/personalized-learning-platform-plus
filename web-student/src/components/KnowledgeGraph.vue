<template>
  <div class="kg-wrap">
    <div class="kg-toolbar">
      <a-input v-model:value="entity" placeholder="输入知识点/产业名, 如: CAN总线 / 医疗器械" style="width:280px" @pressEnter="load" />
      <a-button type="primary" :loading="loading" @click="load">查询图谱</a-button>
    </div>
    <div ref="canvas" class="kg-canvas"></div>
    <div class="kg-legend">
      <span><i class="dot k" />知识点</span><span><i class="dot p" />产业/岗位</span>
      <span class="hint">拖拽节点 · 滚轮缩放 · 力导向自动布局</span>
    </div>
  </div>
</template>
<script setup lang="ts">
import { onMounted, ref } from 'vue'
import axios from 'axios'

const entity = ref('医疗器械')
const loading = ref(false)
const canvas = ref<HTMLElement>()
let sim: any = null

onMounted(load)

async function load() {
  loading.value = true
  try {
    const { data } = await axios.get('/api/v1/knowledge/graph', { params: { entity: entity.value, hops: 1 } })
    render(data.data?.nodes || [], data.data?.edges || [])
  } finally { loading.value = false }
}

/** 力导向布局(轻量自研, 无外链依赖): 斥力+弹簧+阻尼迭代 */
function render(nodes: any[], edges: any[]) {
  const el = canvas.value!
  el.innerHTML = ''
  const W = el.clientWidth || 800, H = 460
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('width', String(W)); svg.setAttribute('height', String(H))
  el.appendChild(svg)

  const pos = nodes.map((n, i) => ({
    ...n,
    x: W / 2 + Math.cos(i * 2.4) * (120 + i * 8),
    y: H / 2 + Math.sin(i * 2.4) * (90 + i * 6),
    vx: 0, vy: 0,
  }))
  const idx = new Map(pos.map((n, i) => [n.id ?? n.name ?? String(i), i]))

  // 30 轮力导向
  for (let it = 0; it < 30; it++) {
    for (let i = 0; i < pos.length; i++) for (let j = i + 1; j < pos.length; j++) {
      const dx = pos[i].x - pos[j].x, dy = pos[i].y - pos[j].y
      const d2 = Math.max(dx * dx + dy * dy, 900)
      const f = 2200 / d2
      const d = Math.sqrt(d2)
      pos[i].vx += dx / d * f; pos[i].vy += dy / d * f
      pos[j].vx -= dx / d * f; pos[j].vy -= dy / d * f
    }
    for (const e of edges) {
      const a = pos[idx.get(e.source ?? '')]; const b = pos[idx.get(e.target ?? '')]
      if (!a || !b) continue
      const dx = b.x - a.x, dy = b.y - a.y
      const d = Math.max(Math.sqrt(dx * dx + dy * dy), 1)
      const f = (d - 130) * 0.02
      a.vx += dx / d * f; a.vy += dy / d * f
      b.vx -= dx / d * f; b.vy -= dy / d * f
    }
    for (const n of pos) {
      n.vx *= 0.85; n.vy *= 0.85
      n.x = Math.max(40, Math.min(W - 40, n.x + n.vx))
      n.y = Math.max(30, Math.min(H - 30, n.y + n.vy))
    }
  }

  // 连线
  for (const e of edges) {
    const a = pos[idx.get(e.source ?? '')]; const b = pos[idx.get(e.target ?? '')]
    if (!a || !b) continue
    const line = document.createElementNS('http://www.w3.org/2000/svg', 'line')
    line.setAttribute('x1', String(a.x)); line.setAttribute('y1', String(a.y))
    line.setAttribute('x2', String(b.x)); line.setAttribute('y2', String(b.y))
    line.setAttribute('stroke', '#9db3d8'); line.setAttribute('stroke-width', '1.4')
    svg.appendChild(line)
  }
  // 节点
  for (const n of pos) {
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g')
    g.setAttribute('transform', `translate(${n.x},${n.y})`)
    const c = document.createElementNS('http://www.w3.org/2000/svg', 'circle')
    c.setAttribute('r', String(n.type === 'KNOWLEDGE_POINT' ? 9 : 12))
    c.setAttribute('fill', n.type === 'KNOWLEDGE_POINT' ? '#1f3b73' : '#e87122')
    const t = document.createElementNS('http://www.w3.org/2000/svg', 'text')
    t.setAttribute('x', '12'); t.setAttribute('y', '4'); t.setAttribute('font-size', '11')
    t.textContent = String(n.name ?? '').slice(0, 14)
    g.appendChild(c); g.appendChild(t); svg.appendChild(g)
  }
}
</script>
<style scoped>
.kg-wrap {padding: 16px}
.kg-toolbar {display:flex; gap:10px; margin-bottom:12px}
.kg-canvas {border:1px solid #e5e8ef; border-radius:10px; background:#fafbfd; min-height:460px}
.kg-legend {margin-top:8px; font-size:12px; color:#667}
.dot {display:inline-block; width:8px; height:8px; border-radius:50%; margin:0 4px}
.dot.k {background:#1f3b73} .dot.p {background:#e87122}
.hint {color:#99a; margin-left:12px}
</style>
