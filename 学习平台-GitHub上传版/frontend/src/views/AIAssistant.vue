<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { api, isLogin } from '../api'

const FLAG_NEW = 'lp_ai_need_new_session'
const logged = computed(() => isLogin())
const sessions = ref([])
const currentId = ref(null)
const messages = ref([])
const input = ref('')
const sending = ref(false)
const todayTasks = ref([])
const msgBox = ref(null)

function summarizeTitle(text) {
  let s = String(text == null ? '' : text).replace(/\s+/g, ' ').trim()
  s = s.replace(/^(帮我|麻烦帮我|请问一下|请问|问一下|我想问|我想知道|请教|求助|帮我一下|给我)[，,：: ]*/, '')
  s = s.replace(/[?？!！。.,，、~～；;：:]+$/g, '')
  s = s.replace(/[？?！!]/g, '')
  s = s.trim()
  if (s.length > 18) s = s.slice(0, 18) + '…'
  return s || '新对话'
}

function relTime(iso) {
  if (!iso) return ''
  const t = Date.parse(iso)
  if (isNaN(t)) return ''
  const diff = Date.now() - t
  if (diff < 0) return '刚刚'
  const min = Math.floor(diff / 60000)
  if (min < 1) return '刚刚'
  if (min < 60) return min + '分钟前'
  const h = Math.floor(min / 60)
  if (h < 24) return h + '小时前'
  const d = Math.floor(h / 24)
  if (d < 7) return d + '天前'
  if (d < 30) return Math.floor(d / 7) + '周前'
  return new Date(t).toLocaleDateString('zh-CN')
}

async function loadSessions() {
  if (!logged.value) return
  try {
    // 退出后重新登录：自动新建一条对话（同一登录态内刷新不重复新建）
    let needNew = false
    try { needNew = localStorage.getItem(FLAG_NEW) === '1' } catch (e) {}
    if (needNew) {
      try { localStorage.removeItem(FLAG_NEW) } catch (e) {}
      try {
        const cur = await api.getSessions()
        const hasEmpty = (cur.data || []).some(s => s.title === '新对话' || !s.title)
        if (!hasEmpty) await api.createSession({ title: '新对话' })
      } catch (e) {}
    }
    const res = await api.getSessions()
    sessions.value = res.data || []
    sessions.value.sort((a, b) => String(b.created_at || '').localeCompare(String(a.created_at || '')))
    if (sessions.value.length && !currentId.value) await selectSession(sessions.value[0].id)
  } catch (e) {
    ElMessage.error(e.message || '加载会话失败')
  }
}

async function loadToday() {
  if (!logged.value) return
  try {
    const res = await api.getTodayTasks()
    todayTasks.value = res.data || []
  } catch { todayTasks.value = [] }
}

async function selectSession(id) {
  currentId.value = id
  try {
    const res = await api.getSession(id)
    messages.value = res.data?.messages || []
    scrollBottom()
  } catch (e) {
    ElMessage.error(e.message || '加载会话失败')
  }
}

async function newSession() {
  try {
    const res = await api.createSession({ title: '新对话' })
    await loadSessions()
    await selectSession(res.data.id)
  } catch (e) {
    ElMessage.error(e.message || '创建会话失败')
  }
}

async function send() {
  const text = input.value.trim()
  if (!text) return
  if (!currentId.value) {
    ElMessage.warning('请先新建或选择一个会话')
    return
  }
  const isFirst = !messages.value.some(m => m.role === 'user')
  messages.value.push({ role: 'user', content: text })
  input.value = ''
  sending.value = true
  scrollBottom()
  try {
    const res = await api.sendMessage(currentId.value, text)
    messages.value.push({ role: 'assistant', content: res.data?.answer || '（无回复）' })
    // 首问概括后即时更新列表标题，无需刷新页面
    if (isFirst) {
      const s = sessions.value.find(x => x.id === currentId.value)
      if (s && (s.title === '新对话' || !s.title)) s.title = summarizeTitle(text)
    }
    scrollBottom()
  } catch (e) {
    ElMessage.error(e.message || '发送失败')
    messages.value.push({ role: 'assistant', content: '发送失败，请重试。' })
  } finally {
    sending.value = false
  }
}

function scrollBottom() {
  nextTick(() => { if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight })
}

function quickAsk(text) {
  input.value = text
  send()
}

function openLink(url) {
  window.open(url, '_blank')
}

onMounted(() => { loadSessions(); loadToday() })
</script>

<template>
  <div class="ai-page">
    <div class="page-head">
      <div>
        <h1>AI 学习助手</h1>
        <p class="subtitle">课程内容随时问，多轮对话精准解答</p>
      </div>
    </div>

    <el-alert v-if="!logged" type="warning" show-icon title="使用 AI 助手需要先登录" />

    <template v-if="logged">
      <!-- 今日提醒 -->
      <el-card class="today-card" shadow="never">
        <template #header><span>⏰ 今日任务提醒</span></template>
        <div v-if="todayTasks.length" class="today-list">
          <div v-for="t in todayTasks" :key="t.id" class="today-item">
            <span class="today-title">{{ t.title }}</span>
            <span class="today-due">{{ t.due_date ? String(t.due_date).slice(0, 10) : '今天' }}</span>
            <el-button
              v-if="t.resource_url"
              size="small"
              type="primary"
              plain
              @click="openLink(t.resource_url)"
            >去学习</el-button>
            <el-button v-else size="small" @click="quickAsk(`帮我制定完成「${t.title}」的学习步骤`)">求助 AI</el-button>
          </div>
        </div>
        <el-empty v-else description="今天没有待办任务" :image-size="60" />
      </el-card>

      <div class="chat-layout">
        <!-- 会话列表 -->
        <el-card class="sessions" shadow="never">
          <template #header>
            <div class="card-head">
              <span>对话记录 · 任务 ({{ sessions.length }})</span>
              <el-button size="small" type="primary" @click="newSession">+ 新对话</el-button>
            </div>
          </template>
          <div
            v-for="s in sessions"
            :key="s.id"
            class="session-item"
            :class="{ active: currentId === s.id }"
            @click="selectSession(s.id)"
          >
            <span class="sess-title">{{ s.title }}</span>
            <span class="sess-time">{{ relTime(s.created_at) }}</span>
          </div>
          <el-empty v-if="!sessions.length" description="还没有对话" :image-size="50" />
        </el-card>

        <!-- 对话区 -->
        <el-card class="chat" shadow="never">
          <div ref="msgBox" class="msg-box">
            <div v-if="!messages.length" class="chat-empty">
              <div class="chat-empty-icon">💬</div>
              <p>问点什么吧，比如「四级听力怎么提分？」</p>
              <div class="quick-list">
                <el-button size="small" round @click="quickAsk('四级听力怎么提分？')">四级听力怎么提分？</el-button>
                <el-button size="small" round @click="quickAsk('帮我制定四级复习计划')">帮我制定四级复习计划</el-button>
              </div>
            </div>
            <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.role">
              <div class="bubble">{{ m.content }}</div>
            </div>
          </div>
          <div class="input-bar">
            <el-input
              v-model="input"
              type="textarea"
              :rows="2"
              placeholder="输入你的问题，Enter 发送，Shift+Enter 换行"
              :disabled="sending"
              @keydown.enter.exact.prevent="send"
            />
            <el-button type="primary" :loading="sending" @click="send">发送</el-button>
          </div>
        </el-card>
      </div>
    </template>
  </div>
</template>

<style scoped>
.ai-page { max-width: 1200px; margin: 0 auto; padding: 32px 20px; }
.page-head { margin-bottom: 20px; }
.page-head h1 { margin: 0 0 6px; font-size: 26px; color: #303133; }
.subtitle { margin: 0; color: #909399; font-size: 14px; }
.today-card { margin-bottom: 20px; }
.card-head { display: flex; justify-content: space-between; align-items: center; }
.today-list { display: flex; flex-direction: column; gap: 8px; }
.today-item { display: flex; align-items: center; gap: 12px; padding: 8px 12px; background: #f5f7fa; border-radius: 6px; }
.today-title { flex: 1; color: #303133; }
.today-due { color: #909399; font-size: 12px; }
.chat-layout { display: grid; grid-template-columns: 240px 1fr; gap: 20px; align-items: start; }
.sessions { min-height: 460px; }
.session-item { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 10px 12px; border-radius: 6px; cursor: pointer; color: #606266; }
.session-item:hover { background: #f5f7fa; }
.session-item.active { background: #ecf5ff; color: #409eff; }
.sess-title { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.sess-time { margin-left: auto; font-size: 12px; color: #909399; white-space: nowrap; flex: 0 0 auto; }
.chat { min-height: 460px; }
.msg-box { height: 420px; overflow-y: auto; padding: 10px 4px; }
.chat-empty { text-align: center; color: #909399; padding-top: 90px; }
.chat-empty-icon { font-size: 40px; }
.quick-list { display: flex; gap: 10px; justify-content: center; margin-top: 16px; }
.msg { display: flex; margin-bottom: 14px; }
.msg.user { justify-content: flex-end; }
.msg.assistant { justify-content: flex-start; }
.bubble { max-width: 76%; padding: 10px 14px; border-radius: 10px; line-height: 1.6; white-space: pre-wrap; }
.msg.user .bubble { background: #409eff; color: #fff; border-bottom-right-radius: 2px; }
.msg.assistant .bubble { background: #f4f4f5; color: #303133; border-bottom-left-radius: 2px; }
.input-bar { display: flex; gap: 10px; align-items: flex-end; border-top: 1px solid #ebeef5; padding-top: 12px; }
.input-bar .el-textarea { flex: 1; }
@media (max-width: 900px) { .chat-layout { grid-template-columns: 1fr; } }
</style>
