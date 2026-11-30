<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api, isLogin } from '../api'

const router = useRouter()
const logged = computed(() => isLogin())
const period = ref('week')
const report = ref(null)
const loading = ref(false)

async function load() {
  if (!logged.value) return
  loading.value = true
  try {
    const res = await api.getReport(period.value)
    report.value = res.data
  } catch (e) {
    ElMessage.error(e.message || '加载报告失败')
    report.value = null
  } finally {
    loading.value = false
  }
}
onMounted(load)

function switchPeriod(p) {
  period.value = p
  load()
}

const stats = computed(() => {
  const r = report.value
  if (!r) return []
  return [
    { label: period.value === 'week' ? '本周学习课程' : '本月学习课程', value: r.course_count, unit: '门', icon: '📚', color: '#409eff' },
    { label: '累计学习时长', value: r.total_study_minutes, unit: '分钟', icon: '⏱️', color: '#67c23a' },
    { label: '平均学习进度', value: r.avg_progress, unit: '%', icon: '📈', color: '#e6a23c' },
  ]
})

function pct(progress) {
  const n = Number(progress) || 0
  return n > 100 ? 100 : n
}
</script>

<template>
  <div class="report-page">
    <div class="page-head">
      <div>
        <h1>学习报告</h1>
        <p class="subtitle">自动汇总周 / 月学习时长与进度</p>
      </div>
      <el-radio-group v-model="period" @change="switchPeriod">
        <el-radio-button value="week">本周</el-radio-button>
        <el-radio-button value="month">本月</el-radio-button>
      </el-radio-group>
    </div>

    <el-alert v-if="!logged" type="warning" show-icon title="查看学习报告需要先登录" />

    <template v-if="logged">
      <div v-loading="loading">
        <template v-if="report">
          <div class="stat-grid">
            <el-card v-for="s in stats" :key="s.label" shadow="never" class="stat-card">
              <div class="stat-icon" :style="{ color: s.color }">{{ s.icon }}</div>
              <div class="stat-value">{{ s.value }}<span class="stat-unit">{{ s.unit }}</span></div>
              <div class="stat-label">{{ s.label }}</div>
            </el-card>
          </div>

          <el-card class="detail-card" shadow="never">
            <template #header><span>课程学习进度</span></template>
            <div v-if="report.records?.length" class="progress-list">
              <div v-for="r in report.records" :key="r.course_id" class="progress-item">
                <span class="course-name">课程 #{{ r.course_id }}</span>
                <el-progress :percentage="pct(r.progress)" class="progress-bar" />
                <span class="progress-num">{{ r.progress }}%</span>
              </div>
            </div>
            <el-empty v-else description="这段时间还没有学习记录" :image-size="80" />
          </el-card>
        </template>
        <el-empty v-else description="暂无报告数据" :image-size="80" />
      </div>
    </template>
  </div>
</template>

<style scoped>
.report-page { max-width: 1000px; margin: 0 auto; padding: 32px 20px; }
.page-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.page-head h1 { margin: 0 0 6px; font-size: 26px; color: #303133; }
.subtitle { margin: 0; color: #909399; font-size: 14px; }
.stat-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 20px; }
.stat-card { text-align: center; }
.stat-icon { font-size: 34px; margin-bottom: 8px; }
.stat-value { font-size: 28px; font-weight: 700; color: #303133; }
.stat-unit { font-size: 14px; color: #909399; margin-left: 4px; }
.stat-label { color: #909399; font-size: 13px; margin-top: 6px; }
.detail-card { margin-top: 4px; }
.progress-list { display: flex; flex-direction: column; gap: 14px; }
.progress-item { display: flex; align-items: center; gap: 16px; }
.course-name { width: 100px; color: #606266; }
.progress-bar { flex: 1; }
.progress-num { width: 48px; text-align: right; color: #606266; }
@media (max-width: 900px) { .stat-grid { grid-template-columns: 1fr; } }
</style>
