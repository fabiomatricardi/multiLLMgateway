<script setup>
defineProps({
  currentView: String,
})

const emit = defineEmits(['navigate', 'shutdown'])

function handleShutdown() {
  if (confirm('Shut down freeGateway?')) {
    emit('shutdown')
  }
}
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-header">
      free<span>Gateway</span>
    </div>

    <div
      class="nav-item"
      :class="{ active: currentView === 'connections' }"
      @click="emit('navigate', 'connections')"
    >
      <i class="pi pi-sliders-h"></i>
      Connections
    </div>

    <div
      class="nav-item"
      :class="{ active: currentView === 'gateway' }"
      @click="emit('navigate', 'gateway')"
    >
      <i class="pi pi-send"></i>
      Gateway
    </div>

    <div class="sidebar-footer">
      <button class="btn btn-outline btn-sm" style="width:100%" @click="handleShutdown">
        <i class="pi pi-power-off"></i> Shutdown
      </button>
    </div>
  </aside>
</template>
