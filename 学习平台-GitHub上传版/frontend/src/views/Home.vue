<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import CourseCard from '../components/CourseCard.vue'
import { courses as mockCourses } from '../mock/courses'
import { api } from '../api'
import { adaptCourse } from '../utils/courseAdapter'

const router = useRouter()
const keyword = ref('')
const apiCourses = ref([])

onMounted(async () => {
  try {
    const res = await api.getCourses({ sort_by: 'students', page: 1, page_size: 4 })
    apiCourses.value = (res.data?.items || []).map(adaptCourse)
  } catch {
    apiCourses.value = []
  }
})

const hotCourses = computed(() => {
  if (apiCourses.value.length) return apiCourses.value
  return [...mockCourses].sort((a, b) => b.studentCount - a.studentCount).slice(0, 4)
})

function goDirection(direction) {
  router.push({ path: '/courses', query: { direction } })
}

function handleSearch() {
  const kw = keyword.value.trim()
  router.push({ path: '/courses', query: kw ? { keyword: kw } : {} })
}

const features = [
  { icon: 'MagicStick', title: 'AI 智能答疑', desc: '课程内容随时问，多轮对话精准解答', path: '/ai' },
  { icon: 'Calendar', title: '学习计划', desc: '自定义学习计划，AI 每日提醒任务', path: '/plan' },
  { icon: 'ChatDotRound', title: '学习社区', desc: '提问交流，评论互动，共同进步', path: '/community' },
  { icon: 'FolderOpened', title: '资料分享', desc: '课程配套笔记与真题资料，一键下载', path: '/resources' },
  { icon: 'DataAnalysis', title: '学习报告', desc: '自动汇总周/月学习时长与进度', path: '/report' },
]

function goFeature(path) {
  router.push(path)
}
</script>

<template>
  <div class="home">
    <!-- Hero 横幅 -->
    <section class="hero">
      <div class="hero-inner">
        <h1 class="hero-title">考研 · 四六级，一站式学习平台</h1>
        <p class="hero-sub">课程、资料、计划、AI 助手，助你高效备考</p>
        <div class="hero-search">
          <el-input
            v-model="keyword"
            size="large"
            placeholder="搜索课程名称 / 讲师名称"
            clearable
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
            <template #append>
              <el-button type="primary" @click="handleSearch">搜索</el-button>
            </template>
          </el-input>
        </div>
        <div class="hero-directions">
          <button class="direction-btn kyy" @click="goDirection('考研')">考研</button>
          <button class="direction-btn cet" @click="goDirection('四六级')">四六级</button>
        </div>
      </div>
    </section>

    <!-- 热门课程 -->
    <section class="section">
      <div class="section-head">
        <h2 class="section-title">热门课程</h2>
        <router-link to="/courses" class="more-link">查看全部 →</router-link>
      </div>
      <div class="course-grid">
        <CourseCard v-for="c in hotCourses" :key="c.id" :course="c" />
      </div>
    </section>

    <!-- 平台特色 -->
    <section class="section">
      <div class="section-head">
        <h2 class="section-title">平台特色</h2>
      </div>
      <div class="feature-grid">
        <div v-for="f in features" :key="f.title" class="feature-card" @click="goFeature(f.path)">
          <el-icon class="feature-icon"><component :is="f.icon" /></el-icon>
          <h3 class="feature-title">{{ f.title }}</h3>
          <p class="feature-desc">{{ f.desc }}</p>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero {
  background: linear-gradient(135deg, #409eff 0%, #6a5cff 100%);
  color: #fff;
}
.hero-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 72px 20px;
  text-align: center;
}
.hero-title {
  font-size: 36px;
  margin: 0 0 16px;
  font-weight: 700;
}
.hero-sub {
  font-size: 16px;
  opacity: 0.9;
  margin: 0 0 32px;
}
.hero-search {
  max-width: 560px;
  margin: 0 auto 24px;
}
.hero-directions {
  display: flex;
  gap: 16px;
  justify-content: center;
}
.direction-btn {
  padding: 10px 32px;
  border-radius: 24px;
  border: 2px solid rgba(255, 255, 255, 0.8);
  background: rgba(255, 255, 255, 0.15);
  color: #fff;
  font-size: 15px;
  cursor: pointer;
  transition: all 0.2s;
}
.direction-btn:hover {
  background: #fff;
  color: #409eff;
}
.section {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
}
.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}
.section-title {
  font-size: 22px;
  color: #303133;
  margin: 0;
}
.more-link {
  color: #409eff;
  text-decoration: none;
  font-size: 14px;
}
.course-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}
.feature-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}
.feature-card {
  background: #fff;
  border-radius: 12px;
  padding: 28px 20px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  cursor: pointer;
  transition: transform .2s, box-shadow .2s;
}
.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
}
.feature-icon {
  font-size: 40px;
  color: #409eff;
  margin-bottom: 14px;
}
.feature-title {
  font-size: 16px;
  color: #303133;
  margin: 0 0 8px;
}
.feature-desc {
  font-size: 13px;
  color: #909399;
  margin: 0;
  line-height: 1.6;
}
@media (max-width: 900px) {
  .course-grid,
  .feature-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
