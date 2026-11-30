<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api, isLogin } from '../api'

const router = useRouter()
const plans = ref([])
const todayTasks = ref([])
const currentPlan = ref(null)
const loading = ref(false)

const authTick = ref(0)
const logged = computed(() => {
  authTick.value
  return isLogin()
})

async function load() {
  if (!logged.value) return
  loading.value = true
  try {
    const [p, t] = await Promise.all([api.getPlans(), api.getTodayTasks()])
    plans.value = p.data || []
    todayTasks.value = t.data || []
    if (!currentPlan.value && plans.value.length) currentPlan.value = plans.value[0]
    else if (currentPlan.value) {
      const fresh = plans.value.find((x) => x.id === currentPlan.value.id)
      if (fresh) currentPlan.value = fresh
    }
  } catch (e) {
    ElMessage.error(e.message || '加载计划失败')
  } finally {
    loading.value = false
  }
}
function syncAuth() {
  authTick.value++
  if (isLogin()) load()
}

onMounted(() => {
  load()
  window.addEventListener('lp-auth-changed', syncAuth)
})
onUnmounted(() => {
  window.removeEventListener('lp-auth-changed', syncAuth)
})

// ---------- 计划 ----------
const planDialog = ref(false)
const planForm = ref({ title: '', start_date: '', end_date: '' })

function openPlanDialog() {
  planForm.value = { title: '', start_date: '', end_date: '' }
  planDialog.value = true
}

async function createPlan() {
  if (!planForm.value.title.trim()) return ElMessage.warning('请输入计划名称')
  try {
    const payload = { ...planForm.value }
    if (!payload.start_date) delete payload.start_date
    if (!payload.end_date) delete payload.end_date
    await api.createPlan(payload)
    ElMessage.success('计划创建成功')
    planDialog.value = false
    await load()
  } catch (e) {
    ElMessage.error(e.message || '创建失败')
  }
}

async function removePlan(plan) {
  try {
    await ElMessageBox.confirm(`确定删除计划「${plan.title}」吗？`, '提示', { type: 'warning' })
    await api.deletePlan(plan.id)
    if (currentPlan.value?.id === plan.id) currentPlan.value = null
    ElMessage.success('已删除')
    await load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '删除失败')
  }
}

// ---------- 任务 ----------
const taskDialog = ref(false)
const taskForm = ref({ title: '', description: '', resource_url: '', course_id: null, due_date: '' })

function openTaskDialog() {
  if (!currentPlan.value) return ElMessage.warning('请先选择或创建一个计划')
  taskForm.value = { title: '', description: '', resource_url: '', course_id: null, due_date: '' }
  taskDialog.value = true
}

async function addTask() {
  if (!taskForm.value.title.trim()) return ElMessage.warning('请输入任务名称')
  try {
    const payload = { ...taskForm.value }
    if (!payload.due_date) delete payload.due_date
    if (!payload.course_id) delete payload.course_id
    await api.addTask(currentPlan.value.id, payload)
    ElMessage.success('任务已添加')
    taskDialog.value = false
    await load()
  } catch (e) {
    ElMessage.error(e.message || '添加失败')
  }
}

async function toggleTask(task) {
  try {
    await api.updateTask(task.id, { status: task.status === 'done' ? 'pending' : 'done' })
    await load()
  } catch (e) {
    ElMessage.error(e.message || '更新失败')
  }
}

async function removeTask(task) {
  try {
    await ElMessageBox.confirm('确定删除这个任务吗？', '提示', { type: 'warning' })
    await api.deleteTask(task.id)
    ElMessage.success('已删除')
    await load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '删除失败')
  }
}

function openResource(task) {
  if (!task.resource_url) return ElMessage.info('该任务没有配置资源链接')
  window.open(task.resource_url, '_blank')
}

function goCourse(courseId) {
  if (courseId) router.push(`/course/${courseId}`)
}

function fmtDate(v) {
  if (!v) return '—'
  return String(v).slice(0, 10)
}

function taskProgress(plan) {
  const list = plan.tasks || []
  if (!list.length) return 0
  return Math.round((list.filter((t) => t.status === 'done').length / list.length) * 100)
}

function toLogin() {
  router.push({ path: '/', query: { login: '1' } })
}
</script>

<template>
  <div class="plan-page">
    <div class="page-head">
      <div>
        <h1>我的学习计划</h1>
        <p class="subtitle">制定计划、拆分任务，今天该做什么一目了然</p>
      </div>
      <el-button v-if="logged" type="primary" @click="openPlanDialog">+ 新建计划</el-button>
    </div>

    <el-alert v-if="!logged" type="warning" show-icon class="login-tip">
      <template #title>
        查看和制定学习计划需要先登录，<el-link type="primary" @click="toLogin">去登录</el-link>
      </template>
    </el-alert>

    <template v-if="logged">
      <!-- 今日任务 -->
      <el-card class="today-card" shadow="never">
        <template #header>
          <div class="card-head">
            <span>📅 今日任务</span>
            <el-tag size="small" type="info">{{ todayTasks.length }} 项待完成</el-tag>
          </div>
        </template>
        <div v-if="todayTasks.length" class="today-list">
          <div v-for="t in todayTasks" :key="t.id" class="today-item">
            <div class="today-info">
              <strong>{{ t.title }}</strong>
              <span class="today-desc">{{ t.description || '暂无说明' }}</span>
            </div>
            <el-button size="small" type="primary" plain @click="openResource(t)">找资源</el-button>
            <el-button size="small" type="success" @click="toggleTask(t)">标记完成</el-button>
          </div>
        </div>
        <el-empty v-else description="今天没有到期任务，去计划里添加吧" :image-size="60" />
      </el-card>

      <div class="plan-layout">
        <!-- 计划列表 -->
        <el-card class="plan-list" shadow="never">
          <template #header><span>全部计划</span></template>
          <div v-if="plans.length" class="plan-items">
            <div
              v-for="p in plans"
              :key="p.id"
              class="plan-item"
              :class="{ active: currentPlan?.id === p.id }"
              @click="currentPlan = p"
            >
              <div class="plan-item-top">
                <span class="plan-title">{{ p.title }}</span>
                <el-tag size="small" :type="p.source === 'ai' ? 'success' : 'info'">
                  {{ p.source === 'ai' ? 'AI 生成' : '自建' }}
                </el-tag>
              </div>
              <div class="plan-dates">{{ fmtDate(p.start_date) }} ~ {{ fmtDate(p.end_date) }}</div>
              <el-progress :percentage="taskProgress(p)" :stroke-width="6" />
            </div>
          </div>
          <el-empty v-else description="还没有计划，点右上角新建" :image-size="60" />
        </el-card>

        <!-- 计划详情 -->
        <el-card class="plan-detail" shadow="never">
          <template #header>
            <div class="card-head">
              <span>{{ currentPlan ? currentPlan.title : '计划详情' }}</span>
              <div v-if="currentPlan">
                <el-button size="small" type="primary" @click="openTaskDialog">+ 添加任务</el-button>
                <el-button size="small" type="danger" plain @click="removePlan(currentPlan)">删除计划</el-button>
              </div>
            </div>
          </template>
          <div v-if="currentPlan">
            <div v-if="currentPlan.tasks?.length" class="task-list">
              <div v-for="t in currentPlan.tasks" :key="t.id" class="task-item" :class="{ done: t.status === 'done' }">
                <el-checkbox :model-value="t.status === 'done'" @change="toggleTask(t)" />
                <div class="task-body">
                  <div class="task-title">{{ t.title }}</div>
                  <div class="task-meta">
                    <span v-if="t.due_date">截止 {{ fmtDate(t.due_date) }}</span>
                    <span v-if="t.course_id" class="link" @click="goCourse(t.course_id)">关联课程 #{{ t.course_id }}</span>
                  </div>
                </div>
                <el-button v-if="t.resource_url" size="small" text type="primary" @click="openResource(t)">资源</el-button>
                <el-button size="small" text type="danger" @click="removeTask(t)">删除</el-button>
              </div>
            </div>
            <el-empty v-else description="这个计划还没有任务，点「添加任务」开始" :image-size="70" />
          </div>
          <el-empty v-else description="请从左侧选择一个计划" :image-size="70" />
        </el-card>
      </div>
    </template>

    <!-- 新建计划 -->
    <el-dialog v-model="planDialog" title="新建学习计划" width="480px">
      <el-form :model="planForm" label-width="80px">
        <el-form-item label="计划名称" required>
          <el-input v-model="planForm.title" placeholder="例如：四级 30 天冲刺计划" />
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="planForm.start_date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker v-model="planForm.end_date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="planDialog = false">取消</el-button>
        <el-button type="primary" @click="createPlan">创建</el-button>
      </template>
    </el-dialog>

    <!-- 添加任务 -->
    <el-dialog v-model="taskDialog" title="添加任务" width="520px">
      <el-form :model="taskForm" label-width="80px">
        <el-form-item label="任务名称" required>
          <el-input v-model="taskForm.title" placeholder="例如：完成四级听力真题一套" />
        </el-form-item>
        <el-form-item label="任务说明">
          <el-input v-model="taskForm.description" type="textarea" :rows="2" placeholder="可选" />
        </el-form-item>
        <el-form-item label="截止日期">
          <el-date-picker v-model="taskForm.due_date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" />
        </el-form-item>
        <el-form-item label="课程 ID">
          <el-input-number v-model="taskForm.course_id" :min="1" controls-position="right" placeholder="可选" />
        </el-form-item>
        <el-form-item label="资源链接">
          <el-input v-model="taskForm.resource_url" placeholder="https://... 点「找资源」时打开" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="taskDialog = false">取消</el-button>
        <el-button type="primary" @click="addTask">添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.plan-page { max-width: 1200px; margin: 0 auto; padding: 32px 20px; }
.page-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-head h1 { margin: 0 0 6px; font-size: 26px; color: #303133; }
.subtitle { margin: 0; color: #909399; font-size: 14px; }
.login-tip { margin-bottom: 20px; }
.today-card { margin-bottom: 20px; }
.card-head { display: flex; justify-content: space-between; align-items: center; }
.today-list { display: flex; flex-direction: column; gap: 10px; }
.today-item { display: flex; align-items: center; gap: 12px; padding: 10px 14px; background: #f5f7fa; border-radius: 8px; }
.today-info { flex: 1; display: flex; flex-direction: column; gap: 2px; }
.today-desc { color: #909399; font-size: 12px; }
.plan-layout { display: grid; grid-template-columns: 340px 1fr; gap: 20px; align-items: start; }
.plan-items { display: flex; flex-direction: column; gap: 10px; }
.plan-item { padding: 12px; border: 1px solid #ebeef5; border-radius: 8px; cursor: pointer; transition: .2s; }
.plan-item:hover { border-color: #409eff; }
.plan-item.active { border-color: #409eff; background: #ecf5ff; }
.plan-item-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.plan-title { font-weight: 600; color: #303133; }
.plan-dates { color: #909399; font-size: 12px; margin-bottom: 8px; }
.task-list { display: flex; flex-direction: column; }
.task-item { display: flex; align-items: center; gap: 12px; padding: 12px 4px; border-bottom: 1px solid #f0f2f5; }
.task-item.done .task-title { text-decoration: line-through; color: #c0c4cc; }
.task-body { flex: 1; }
.task-title { color: #303133; }
.task-meta { display: flex; gap: 12px; color: #909399; font-size: 12px; margin-top: 4px; }
.link { color: #409eff; cursor: pointer; }
@media (max-width: 900px) { .plan-layout { grid-template-columns: 1fr; } }
</style>
