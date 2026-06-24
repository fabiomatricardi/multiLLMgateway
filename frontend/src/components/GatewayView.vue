<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { getConfig, getProxyStatus, startProxy, stopProxy } from '../composables/useApi.js'

const config = ref(null)
const status = ref({ running: false })
const loading = ref(true)
const acting = ref(false)
const banner = ref(null)
let pollTimer = null

onMounted(async () => {
  await loadData()
  pollTimer = setInterval(pollStatus, 3000)
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})

async function loadData() {
  try {
    const [cfg, st] = await Promise.all([getConfig(), getProxyStatus()])
    config.value = cfg
    status.value = st
  } catch (e) {
    banner.value = { type: 'error', text: 'Failed to load: ' + (e.response?.data?.detail || e.message) }
  } finally {
    loading.value = false
  }
}

async function pollStatus() {
  try {
    status.value = await getProxyStatus()
  } catch (_) {}
}

const activeConnection = () => {
  if (!config.value?.active_connection) return null
  return config.value.connections.find(c => c.name === config.value.active_connection)
}

async function handleStart() {
  acting.value = true
  banner.value = null
  try {
    const result = await startProxy()
    status.value = await getProxyStatus()
    banner.value = { type: 'success', text: 'Gateway started on port 11434' }
  } catch (e) {
    banner.value = { type: 'error', text: e.response?.data?.detail || e.message }
  } finally {
    acting.value = false
  }
}

async function handleStop() {
  acting.value = true
  banner.value = null
  try {
    await stopProxy()
    status.value = await getProxyStatus()
    banner.value = { type: 'success', text: 'Gateway stopped' }
  } catch (e) {
    banner.value = { type: 'error', text: e.response?.data?.detail || e.message }
  } finally {
    acting.value = false
  }
}

const emit = defineEmits(['shutdown'])

function handleShutdown() {
  if (confirm('Shut down freeGateway entirely?')) {
    emit('shutdown')
  }
}
</script>

<template>
  <div class="view-container">
    <div class="view-header">
      <h2>Gateway</h2>
    </div>

    <div v-if="banner" :class="['banner', banner.type]">
      <i :class="banner.type === 'success' ? 'pi pi-check-circle' : 'pi pi-exclamation-circle'"></i>
      {{ banner.text }}
    </div>

    <div v-if="loading" class="loading">Loading...</div>

    <div v-else class="gateway-card">
      <div class="gateway-status">
        <div :class="['status-badge', status.running ? 'running' : 'stopped']">
          <span class="dot" :class="status.running ? 'success' : 'error'" style="display:inline-block;width:10px;height:10px;border-radius:50%"></span>
          {{ status.running ? 'Running' : 'Stopped' }}
        </div>
      </div>

      <div v-if="activeConnection()" class="gateway-info">
        <div><strong>Active Connection:</strong> {{ activeConnection().name }}</div>
        <div><strong>Model:</strong> {{ activeConnection().selected_model }}</div>
        <div><strong>Upstream:</strong> {{ activeConnection().base_url }}</div>
      </div>

      <div v-else class="gateway-info" style="color:var(--warning)">
        <i class="pi pi-exclamation-triangle"></i>
        No connection selected. Go to <strong>Connections</strong> to configure and select a provider.
      </div>

      <div class="gateway-info" style="margin-top: 16px;">
        <div><strong>Proxy Endpoint:</strong></div>
        <div class="endpoint-box">http://localhost:11434/v1</div>
        <div style="margin-top: 8px; font-size: 13px;">
          Compatible with any OpenAI client (Open WebUI, Cursor, continue.dev, curl, etc.)
        </div>
      </div>

      <div class="action-bar" style="justify-content: center; border-top: none;">
        <button
          v-if="!status.running"
          class="btn btn-success"
          :disabled="!config?.active_connection || acting"
          @click="handleStart"
        >
          <span v-if="acting" class="spinner"></span>
          <i v-else class="pi pi-play"></i>
          Start Gateway
        </button>
        <button
          v-else
          class="btn btn-danger"
          :disabled="acting"
          @click="handleStop"
        >
          <span v-if="acting" class="spinner"></span>
          <i v-else class="pi pi-stop"></i>
          Stop Gateway
        </button>
      </div>

      <div class="action-bar" style="justify-content: center; margin-top: 8px;">
        <button class="btn btn-outline" @click="handleShutdown">
          <i class="pi pi-power-off"></i>
          Shutdown App
        </button>
      </div>
    </div>
  </div>
</template>
