<script setup>
import { ref } from 'vue'
import Sidebar from './components/Sidebar.vue'
import ConnectionsView from './components/ConnectionsView.vue'
import GatewayView from './components/GatewayView.vue'
import { shutdownApp } from './composables/useApi.js'

const currentView = ref('connections')
const shuttingDown = ref(null)

async function handleShutdown() {
  shuttingDown.value = 'shutting_down'
  try {
    await shutdownApp()
  } catch (_) {
  }
  shuttingDown.value = 'complete'
  setTimeout(() => {
    window.open('', '_self')
    window.close()
  }, 1500)
}
</script>

<template>
  <div v-if="shuttingDown" class="shutdown-overlay">
    <div class="shutdown-card">
      <div v-if="shuttingDown === 'shutting_down'" class="shutdown-body">
        <span class="spinner" style="width:32px;height:32px;border-width:3px"></span>
        <h2>Shutting down...</h2>
        <p>The gateway and UI server are being stopped.</p>
      </div>
      <div v-else class="shutdown-body">
        <div class="shutdown-icon">&#10003;</div>
        <h2>Shutdown Complete</h2>
        <p>The application has been terminated successfully.</p>
        <p style="font-size:13px;color:var(--text-secondary);margin-top:12px">
          You may now close this tab.
        </p>
        <button class="btn btn-outline" style="margin-top:20px" @click="window.open('','_self'),window.close()">
          Close Tab
        </button>
      </div>
    </div>
  </div>

  <div v-else class="app-layout">
    <Sidebar :currentView="currentView" @navigate="currentView = $event" @shutdown="handleShutdown" />
    <main class="main-content">
      <ConnectionsView v-if="currentView === 'connections'" />
      <GatewayView v-else-if="currentView === 'gateway'" @shutdown="handleShutdown" />
    </main>
  </div>
</template>
