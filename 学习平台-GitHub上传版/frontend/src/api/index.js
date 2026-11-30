// 前端 API 封装：对接 FastAPI 后端 /api/v1
const BASE = import.meta.env.VITE_API_BASE || '/api/v1'

const TOKEN_KEY = 'lp_token'
const USER_KEY = 'lp_user'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function getCurrentUser() {
  try {
    return JSON.parse(localStorage.getItem(USER_KEY) || 'null')
  } catch {
    return null
  }
}

export function isLogin() {
  return Boolean(getToken())
}

function emitAuthChanged() {
  if (typeof window === 'undefined' || !window.dispatchEvent) return
  try { window.dispatchEvent(new Event('lp-auth-changed')) } catch (e) { /* 忽略环境差异 */ }
}

export function saveAuth(token, user) {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(USER_KEY, JSON.stringify(user || {}))
  emitAuthChanged()
}

export function clearAuth() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
  emitAuthChanged()
}

// 是否为演示模式（双击版注入 __DEMO_ONLY__ 或 file:// 本地打开）
function isDemo() {
  return typeof window !== 'undefined' && (window.__DEMO_ONLY__ || window.location.protocol === 'file:')
}

// FastAPI 422 的 detail 是数组对象，直接塞进 Error 会显示 [object Object]。
// 这里统一转成中文可读提示，注册/登录失败时也能看懂到底哪一项不合规。
function readableDetail(detail) {
  if (detail == null) return ''
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map(readableDetail).filter(Boolean).join('；')
  }
  if (typeof detail === 'object') {
    if (detail.msg && detail.loc) {
      const field = Array.isArray(detail.loc)
        ? detail.loc.filter((x) => x !== 'body').join('.')
        : String(detail.loc)
      let msg = String(detail.msg)
      const m = msg.match(/String should have at least (\d+) characters?/i)
      if (m) msg = `至少需要 ${m[1]} 个字符`
      if (/Field required/i.test(msg)) msg = '不能为空'
      return (field ? `${field}：` : '') + msg
    }
    if (detail.message) return String(detail.message)
    if (detail.detail) return readableDetail(detail.detail)
    try { return JSON.stringify(detail) } catch { return '请求失败' }
  }
  return String(detail)
}

async function request(path, { method = 'GET', params, body, auth = false } = {}) {
  if (isDemo()) {
    // 登录 / 注册：本地模拟成功，按用户名识别角色，方便体验管理功能
    if (path === '/auth/login') {
      const name = (body && body.username) || 'demo'
      const role = /admin/i.test(name) ? 'admin' : /teacher|老师|教师/i.test(name) ? 'teacher' : 'student'
      return { code: 0, message: 'success', data: { access_token: 'demo-token-' + name, user: { id: 1, username: name, role } } }
    }
    if (path === '/auth/register') {
      return { code: 0, message: 'success', data: {} }
    }
    // 写操作（收藏 / 评论 / 发帖 / 进度等）：静默成功，避免弹错
    if (method !== 'GET') {
      return { code: 0, message: 'success', data: {} }
    }
    // 读操作：抛错让页面回退内置演示数据
    throw new Error('演示模式：使用内置演示数据')
  }
  // 必须传 base：new URL('/api/v1/xxx') 在浏览器里会抛 Invalid URL
  const url = new URL(BASE + path, window.location.href)
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        url.searchParams.append(key, value)
      }
    })
  }

  const headers = { 'Content-Type': 'application/json' }
  const token = getToken()
  if (auth || token) headers.Authorization = `Bearer ${token}`

  let response
  try {
    response = await fetch(url, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch (error) {
    throw new Error('无法连接后端服务，请先启动 start.bat')
  }

  let result
  try {
    result = await response.json()
  } catch {
    throw new Error(`后端返回异常（HTTP ${response.status}）`)
  }

  if (!response.ok) {
    throw new Error(readableDetail(result.detail) || readableDetail(result.message) || `请求失败（HTTP ${response.status}）`)
  }
  if (result.code !== undefined && result.code !== 0) {
    throw new Error(readableDetail(result.message) || '请求失败')
  }
  return result
}

export const api = {
  // 认证
  login: (data) => request('/auth/login', { method: 'POST', body: data }),
  register: (data) => request('/auth/register', { method: 'POST', body: data }),
  getMe: () => request('/auth/me', { auth: true }),
  updateMe: (data) => request('/auth/me', { method: 'PUT', body: data, auth: true }),

  // 课程
  getCategories: () => request('/courses/categories'),
  getCourses: (params) => request('/courses', { params }),
  getCourse: (id) => request(`/courses/${id}`),
  toggleFavorite: (id) => request(`/courses/${id}/favorite`, { method: 'POST', auth: true }),
  getMyFavorites: () => request('/courses/favorites/me', { auth: true }),
  updateProgress: (id, data) => request(`/courses/${id}/progress`, { method: 'PUT', body: data, auth: true }),
  getMyProgress: () => request('/courses/progress/me', { auth: true }),
  rateCourse: (id, data) => request(`/courses/${id}/rate`, { method: 'POST', body: data, auth: true }),

  // 课程管理（管理员/教师）
  updateCourse: (id, data) => request(`/courses/${id}`, { method: 'PUT', body: data, auth: true }),
  addMaterial: (courseId, data) => request(`/courses/${courseId}/materials`, { method: 'POST', body: data, auth: true }),
  deleteMaterial: (courseId, materialId) => request(`/courses/${courseId}/materials/${materialId}`, { method: 'DELETE', auth: true }),
  uploadFile: (file, subdir = 'materials') => {
    if (isDemo()) return Promise.resolve({ code: 0, data: { url: 'courseware/' + file.name, filename: file.name } })
    const form = new FormData()
    form.append('file', file)
    form.append('subdir', subdir)
    const headers = {}
    const token = getToken()
    if (token) headers.Authorization = `Bearer ${token}`
    return fetch(new URL(BASE + '/upload'), { method: 'POST', headers, body: form })
      .then(async (response) => {
        const result = await response.json()
        if (!response.ok) throw new Error(result.detail || result.message || '上传失败')
        return result
      })
      .catch((error) => { throw new Error('上传失败：' + error.message) })
  },

  // 学习计划
  getPlans: () => request('/plans', { auth: true }),
  createPlan: (data) => request('/plans', { method: 'POST', body: data, auth: true }),
  getPlan: (id) => request(`/plans/${id}`, { auth: true }),
  deletePlan: (id) => request(`/plans/${id}`, { method: 'DELETE', auth: true }),
  addTask: (planId, data) => request(`/plans/${planId}/tasks`, { method: 'POST', body: data, auth: true }),
  updateTask: (taskId, data) => request(`/plans/tasks/${taskId}`, { method: 'PUT', body: data, auth: true }),
  deleteTask: (taskId) => request(`/plans/tasks/${taskId}`, { method: 'DELETE', auth: true }),
  getTodayTasks: () => request('/plans/tasks/today', { auth: true }),

  // 社区
  getComments: (courseId) => request(`/community/comments/${courseId}`),
  postComment: (data) => request('/community/comments', { method: 'POST', body: data, auth: true }),
  likeComment: (id) => request(`/community/comments/${id}/like`, { method: 'POST', auth: true }),
  deleteComment: (id) => request(`/community/comments/${id}`, { method: 'DELETE', auth: true }),
  getQuestions: (params) => request('/community/questions', { params }),
  createQuestion: (data) => request('/community/questions', { method: 'POST', body: data, auth: true }),
  getQuestion: (id) => request(`/community/questions/${id}`),
  deleteQuestion: (id) => request(`/community/questions/${id}`, { method: 'DELETE', auth: true }),
  answerQuestion: (id, data) => request(`/community/questions/${id}/answers`, { method: 'POST', body: data, auth: true }),

  // 通知
  getNotifications: (unreadOnly = false) => request('/notifications', { params: { unread_only: unreadOnly }, auth: true }),
  markNotificationRead: (id) => request(`/notifications/${id}/read`, { method: 'POST', auth: true }),
  readAllNotifications: () => request('/notifications/read-all', { method: 'POST', auth: true }),

  // AI
  createSession: (data) => request('/ai/sessions', { method: 'POST', body: data, auth: true }),
  getSessions: () => request('/ai/sessions', { auth: true }),
  getSession: (id) => request(`/ai/sessions/${id}`, { auth: true }),
  sendMessage: (id, content) => request(`/ai/sessions/${id}/messages`, { method: 'POST', body: { content }, auth: true }),
  getReport: (period = 'week') => request('/ai/report', { params: { period }, auth: true }),

  // 后台
  getAdminStats: () => request('/admin/stats', { auth: true }),
  getAdminUsers: (params) => request('/admin/users', { params, auth: true }),
}
