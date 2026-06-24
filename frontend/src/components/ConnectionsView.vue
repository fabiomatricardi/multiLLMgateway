<script setup>
import { ref, onMounted, computed } from 'vue'
import { getConfig, saveConfig, resetConfig, testConnection, selectConnection } from '../composables/useApi.js'

const config = ref(null)
const loading = ref(true)
const testing = ref({})
const testResults = ref({})
const saving = ref(false)
const banner = ref(null)

onMounted(async () => {
  try {
    config.value = await getConfig()
  } catch (e) {
    banner.value = { type: 'error', text: 'Failed to load config: ' + (e.response?.data?.detail || e.message) }
  } finally {
    loading.value = false
  }
})

async function handleSave() {
  saving.value = true
  banner.value = null
  try {
    config.value = await saveConfig(config.value)
    banner.value = { type: 'success', text: 'Configuration saved' }
  } catch (e) {
    banner.value = { type: 'error', text: 'Failed to save: ' + (e.response?.data?.detail || e.message) }
  } finally {
    saving.value = false
  }
}

async function handleReset() {
  if (!confirm('Reset all connections to defaults?')) return
  loading.value = true
  banner.value = null
  try {
    config.value = await resetConfig()
    banner.value = { type: 'success', text: 'Reset to defaults' }
  } catch (e) {
    banner.value = { type: 'error', text: 'Failed to reset: ' + (e.response?.data?.detail || e.message) }
  } finally {
    loading.value = false
  }
}

async function handleTest(conn) {
  testing.value[conn.name] = true
  testResults.value[conn.name] = null
  banner.value = null
  try {
    const result = await testConnection(conn.base_url, conn.api_key)
    testResults.value[conn.name] = result
  } catch (e) {
    testResults.value[conn.name] = { success: false, error: e.response?.data?.detail || e.message }
  } finally {
    testing.value[conn.name] = false
  }
}

async function handleSelect(connName) {
  banner.value = null
  try {
    await selectConnection(connName)
    config.value = await getConfig()
    banner.value = { type: 'success', text: `Selected ${connName}` }
  } catch (e) {
    banner.value = { type: 'error', text: e.response?.data?.detail || e.message }
  }
}

function handleDeselect() {
  banner.value = null
  selectConnection(null).then(() => {
    config.value.active_connection = null
    banner.value = { type: 'success', text: 'Deselected connection' }
  })
}

function addModel(conn) {
  const name = prompt('Enter model name:')
  if (name && name.trim()) {
    conn.models.push(name.trim())
  }
}

function removeModel(conn, idx) {
  if (conn.models.length <= 1) return
  conn.models.splice(idx, 1)
  if (conn.selected_model === conn.models[idx] || !conn.models.includes(conn.selected_model)) {
    conn.selected_model = conn.models[0]
  }
}
</script>

<template>
  <div class="view-container">
    <div class="view-header">
      <h2>Connections</h2>
    </div>

    <div v-if="banner" :class="['banner', banner.type]">
      <i :class="banner.type === 'success' ? 'pi pi-check-circle' : 'pi pi-exclamation-circle'"></i>
      {{ banner.text }}
    </div>

    <div v-if="loading" class="loading">Loading...</div>

    <template v-else-if="config">
      <div
        v-for="conn in config.connections"
        :key="conn.name"
        :class="['connection-card', { selected: config.active_connection === conn.name }]"
      >
        <div class="connection-card-header">
          <h3>{{ conn.name }}</h3>
          <div class="connection-status">
            <span v-if="testResults[conn.name]?.success" class="dot success"></span>
            <span v-else-if="testResults[conn.name]" class="dot error"></span>
            <span v-else class="dot idle"></span>
            <span v-if="testResults[conn.name]?.success">Connected ({{ testResults[conn.name].models?.length || 0 }} models)</span>
            <span v-else-if="testResults[conn.name]">Failed</span>
            <span v-else>Not tested</span>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>Base URL</label>
            <input v-model="conn.base_url" placeholder="https://api.example.com/v1" />
          </div>
          <div class="form-group">
            <label>API Key</label>
            <input v-model="conn.api_key" type="password" placeholder="sk-..." />
          </div>
        </div>

        <div class="form-group">
          <label>Selected Model</label>
          <select v-model="conn.selected_model">
            <option v-for="m in conn.models" :key="m" :value="m">{{ m }}</option>
          </select>
        </div>

        <div class="form-group">
          <label>
            Models
            <button class="btn btn-outline btn-sm" style="margin-left:8px" @click="addModel(conn)">+ Add</button>
          </label>
          <div class="models-list">
            <span
              v-for="(m, i) in conn.models"
              :key="m"
              :class="['model-tag', { active: m === conn.selected_model }]"
              @click="conn.selected_model = m"
              style="cursor:pointer"
            >
              {{ m }}
              <span v-if="conn.models.length > 1" class="remove" @click.stop="removeModel(conn, i)">&times;</span>
            </span>
          </div>
        </div>

        <div class="action-bar">
          <button
            class="btn btn-outline"
            :disabled="!conn.api_key || testing[conn.name]"
            @click="handleTest(conn)"
          >
            <span v-if="testing[conn.name]" class="spinner"></span>
            <i v-else class="pi pi-check"></i>
            Test Connection
          </button>

          <button
            v-if="config.active_connection === conn.name"
            class="btn btn-success"
            @click="handleDeselect"
          >
            <i class="pi pi-check-circle"></i>
            Active
          </button>
          <button
            v-else
            class="btn btn-primary"
            :disabled="!conn.api_key"
            @click="handleSelect(conn.name)"
          >
            <i class="pi pi-arrow-right"></i>
            Select
          </button>
        </div>

        <div v-if="testResults[conn.name] && !testResults[conn.name].success" class="error-msg">
          <i class="pi pi-times-circle"></i>
          {{ testResults[conn.name].error }}
        </div>
        <div v-if="testResults[conn.name] && testResults[conn.name].success" class="success-msg">
          <i class="pi pi-check-circle"></i>
          Connection OK — {{ testResults[conn.name].models?.length }} models available
        </div>
      </div>

      <div class="action-bar" style="border-top: none; padding-top: 0;">
        <button class="btn btn-primary" :disabled="saving" @click="handleSave">
          <span v-if="saving" class="spinner"></span>
          <i v-else class="pi pi-save"></i>
          Save Config
        </button>
        <button class="btn btn-outline" @click="handleReset">
          <i class="pi pi-refresh"></i>
          Reset Defaults
        </button>
      </div>
    </template>
  </div>
</template>
