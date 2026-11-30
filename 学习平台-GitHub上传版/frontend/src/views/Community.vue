<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api, isLogin, getCurrentUser } from '../api'

const logged = computed(() => isLogin())
const currentUser = ref(getCurrentUser())
const questions = ref([])
const loading = ref(false)

const askDialog = ref(false)
const askForm = ref({ title: '', content: '', course_id: null })

const detail = ref(null)
const detailVisible = ref(false)
const answerText = ref('')

async function load() {
  loading.value = true
  try {
    const res = await api.getQuestions()
    questions.value = res.data || []
  } catch (e) {
    ElMessage.error(e.message || '加载问答失败')
  } finally {
    loading.value = false
  }
}
function syncCurrentUser() {
  currentUser.value = getCurrentUser()
}

onMounted(() => {
  load()
  window.addEventListener('lp-auth-changed', syncCurrentUser)
})
onUnmounted(() => {
  window.removeEventListener('lp-auth-changed', syncCurrentUser)
})

function openAsk() {
  if (!logged.value) return ElMessage.warning('请先登录后再提问')
  askForm.value = { title: '', content: '', course_id: null }
  askDialog.value = true
}

async function submitQuestion() {
  if (!askForm.value.title.trim() || !askForm.value.content.trim()) {
    return ElMessage.warning('请填写标题和内容')
  }
  try {
    const payload = { title: askForm.value.title, content: askForm.value.content }
    if (askForm.value.course_id) payload.course_id = askForm.value.course_id
    await api.createQuestion(payload)
    ElMessage.success('提问成功')
    askDialog.value = false
    await load()
  } catch (e) {
    ElMessage.error(e.message || '提问失败')
  }
}

async function openDetail(id) {
  try {
    const res = await api.getQuestion(id)
    detail.value = res.data
    detailVisible.value = true
    answerText.value = ''
  } catch (e) {
    ElMessage.error(e.message || '加载详情失败')
  }
}

async function submitAnswer() {
  if (!logged.value) return ElMessage.warning('请先登录后再回答')
  if (!answerText.value.trim()) return ElMessage.warning('请输入回答内容')
  if (!detail.value) return
  try {
    await api.answerQuestion(detail.value.id, { content: answerText.value.trim() })
    ElMessage.success('回答成功')
    answerText.value = ''
    await openDetail(detail.value.id)
    await load()
  } catch (e) {
    ElMessage.error(e.message || '回答失败')
  }
}

function canDeleteQuestion(q) {
  if (!q) return false
  const me = currentUser.value
  if (!me) return false
  if (me.role === 'admin') return true
  return q.user_id != null && me.id != null && Number(q.user_id) === Number(me.id)
}

async function removeQuestion(q) {
  if (!logged.value) return ElMessage.warning('请先登录')
  try {
    await ElMessageBox.confirm(
      `确定删除问题「${q.title}」吗？其下所有回答也会一并删除，且不可恢复。`,
      '删除问题',
      { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
    )
  } catch {
    return
  }
  try {
    await api.deleteQuestion(q.id)
    if (detailVisible.value && detail.value?.id === q.id) detailVisible.value = false
    ElMessage.success('问题已删除')
    await load()
  } catch (e) {
    ElMessage.error(e.message || '删除失败')
  }
}

function fmtDate(v) {
  return v ? String(v).slice(0, 10) : '—'
}
</script>

<template>
  <div class="community-page">
    <div class="page-head">
      <div>
        <h1>学习社区</h1>
        <p class="subtitle">提问交流，评论互动，共同进步</p>
      </div>
      <el-button type="primary" @click="openAsk">+ 我要提问</el-button>
    </div>

    <el-alert v-if="!logged" type="warning" show-icon title="你还没登录，登录后可以提问和回答问题" />

    <div v-loading="loading">
      <div v-if="questions.length" class="question-list">
        <div v-for="q in questions" :key="q.id" class="question-card">
          <div class="q-top">
            <span class="q-title" @click="openDetail(q.id)">{{ q.title }}</span>
            <el-tag size="small" :type="q.is_solved ? 'success' : 'info'">
              {{ q.is_solved ? '已解决' : '待解答' }}
            </el-tag>
          </div>
          <p class="q-content" @click="openDetail(q.id)">{{ q.content }}</p>
          <div class="q-bottom">
            <div class="q-meta">
              <span>用户 #{{ q.user_id }}</span>
              <span v-if="q.course_id">课程 #{{ q.course_id }}</span>
              <span>{{ fmtDate(q.created_at) }}</span>
            </div>
            <div class="q-actions">
              <el-button
                v-if="canDeleteQuestion(q)"
                type="danger"
                plain
                size="small"
                @click.stop="removeQuestion(q)"
              >删除</el-button>
              <el-button type="primary" plain size="small" @click="openDetail(q.id)">
                查看并回答 →
              </el-button>
            </div>
          </div>
        </div>
      </div>
      <el-empty v-else description="还没有问题，点「我要提问」提第一个吧" :image-size="90" />
    </div>

    <!-- 提问弹窗 -->
    <el-dialog v-model="askDialog" title="我要提问" width="520px">
      <el-form :model="askForm" label-width="70px">
        <el-form-item label="标题" required>
          <el-input v-model="askForm.title" placeholder="一句话说清你的问题" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input v-model="askForm.content" type="textarea" :rows="4" placeholder="详细描述你的问题" />
        </el-form-item>
        <el-form-item label="课程 ID">
          <el-input-number v-model="askForm.course_id" :min="1" controls-position="right" placeholder="可选" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="askDialog = false">取消</el-button>
        <el-button type="primary" @click="submitQuestion">发布</el-button>
      </template>
    </el-dialog>

    <!-- 问题详情 + 回答区 -->
    <el-drawer v-model="detailVisible" size="540px">
      <template #header>
        <div class="drawer-head">
          <div class="drawer-title">{{ detail?.title || '问题详情' }}</div>
          <el-button
            v-if="canDeleteQuestion(detail)"
            type="danger"
            plain
            size="small"
            @click="removeQuestion(detail)"
          >删除问题</el-button>
        </div>
      </template>
      <div v-if="detail" class="detail-wrap">
        <el-tag size="small" :type="detail.is_solved ? 'success' : 'info'" style="margin-bottom:12px">
          {{ detail.is_solved ? '已解决' : '待解答' }}
        </el-tag>
        <p class="detail-content">{{ detail.content }}</p>
        <div class="q-meta"><span>提问者 用户 #{{ detail.user_id }}</span><span>{{ fmtDate(detail.created_at) }}</span></div>

        <el-divider content-position="left">回答 ({{ detail.answers?.length || 0 }})</el-divider>
        <div v-if="detail.answers?.length" class="answer-list">
          <div v-for="a in detail.answers" :key="a.id" class="answer-item" :class="{ accepted: a.is_accepted }">
            <div class="answer-head">
              <span>用户 #{{ a.user_id }}</span>
              <el-tag v-if="a.is_accepted" size="small" type="success">✓ 已采纳</el-tag>
            </div>
            <p>{{ a.content }}</p>
          </div>
        </div>
        <el-empty v-else description="还没有人回答，来写第一条吧" :image-size="60" />

        <!-- 回答输入框：始终显示 -->
        <div class="answer-box">
          <div class="answer-box-title">写下你的回答</div>
          <el-input
            v-model="answerText"
            type="textarea"
            :rows="4"
            :placeholder="logged ? '分享你的思路，帮帮他…' : '请先登录后再回答'"
          />
          <div class="answer-box-foot">
            <span v-if="!logged" class="login-hint">需要先登录</span>
            <el-button type="primary" @click="submitAnswer">提交回答</el-button>
          </div>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<style scoped>
.community-page { max-width: 1000px; margin: 0 auto; padding: 32px 20px; }
.page-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-head h1 { margin: 0 0 6px; font-size: 26px; color: #303133; }
.subtitle { margin: 0; color: #909399; font-size: 14px; }
.question-list { display: flex; flex-direction: column; gap: 14px; margin-top: 16px; }
.question-card { padding: 16px 18px; border: 1px solid #ebeef5; border-radius: 10px; transition: .2s; }
.question-card:hover { border-color: #409eff; box-shadow: 0 2px 12px rgba(64,158,255,.1); }
.q-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.q-title { font-size: 16px; font-weight: 600; color: #303133; cursor: pointer; }
.q-title:hover { color: #409eff; }
.q-content { color: #606266; font-size: 14px; line-height: 1.6; margin: 0 0 12px; cursor: pointer; }
.q-bottom { display: flex; justify-content: space-between; align-items: center; }
.q-meta { display: flex; gap: 16px; color: #909399; font-size: 12px; }
.q-actions { display: flex; gap: 8px; }
.drawer-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.drawer-title { font-size: 18px; font-weight: 600; color: #303133; }
.detail-content { color: #606266; line-height: 1.7; font-size: 14px; }
.answer-list { display: flex; flex-direction: column; gap: 10px; }
.answer-item { padding: 12px 14px; background: #f5f7fa; border-radius: 8px; }
.answer-item.accepted { background: #f0f9eb; border-left: 3px solid #67c23a; }
.answer-head { display: flex; justify-content: space-between; color: #909399; font-size: 12px; margin-bottom: 6px; }
.answer-item p { margin: 0; color: #606266; line-height: 1.6; }
.answer-box { margin-top: 20px; padding: 16px; background: #fafafa; border: 1px solid #ebeef5; border-radius: 8px; }
.answer-box-title { font-weight: 600; color: #303133; margin-bottom: 10px; }
.answer-box-foot { display: flex; justify-content: space-between; align-items: center; margin-top: 10px; }
.login-hint { color: #e6a23c; font-size: 12px; }
</style>
