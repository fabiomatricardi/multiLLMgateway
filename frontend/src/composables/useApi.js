import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export async function getConfig() {
  const { data } = await api.get('/config')
  return data
}

export async function saveConfig(config) {
  const { data } = await api.post('/config', config)
  return data
}

export async function resetConfig() {
  const { data } = await api.post('/config/reset')
  return data
}

export async function testConnection(base_url, api_key) {
  const { data } = await api.post('/config/test-connection', { base_url, api_key })
  return data
}

export async function getProxyStatus() {
  const { data } = await api.get('/proxy/status')
  return data
}

export async function startProxy() {
  const { data } = await api.post('/proxy/start')
  return data
}

export async function stopProxy() {
  const { data } = await api.post('/proxy/stop')
  return data
}

export async function selectConnection(connection) {
  const { data } = await api.post('/proxy/select', { connection })
  return data
}

export async function shutdownApp() {
  await api.post('/shutdown')
}
