<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import CourseCard from '../components/CourseCard.vue'
import { api } from '../api'
import { adaptCourse } from '../utils/courseAdapter'
import { courses as mockCourses } from '../mock/courses'

const route = useRoute()

const direction = ref('全部')
const subject = ref('全部')
const type = ref('全部')
const sort = ref('newest')
const keyword = ref('')
const categories = ref([])
const apiCourses = ref([])
const loading = ref(true)
const usingApi = ref(true)

// 从路由参数初始化筛选条件（首页跳转携带 direction / keyword）
function initFromRoute() {
  direction.value = route.query.direction || '全部'
  keyword.value = route.query.keyword || ''
}
initFromRoute()
watch(() => route.query, initFromRoute)

const sortMap = { newest: 'latest', students: 'students', rating: 'rating' }

async function loadCategories() {
  try {
    const res = await api.getCategories()
    categories.value = res.data || []
  } catch {
    categories.value = []
  }
}

async function loadCourses() {
  loading.value = true
  try {
    const params = { sort_by: sortMap[sort.value], page: 1, page_size: 100 }
    if (direction.value !== '全部') {
      const category = categories.value.find((item) => item.name === direction.value)
      if (category) params.category_id = category.id
    }
    if (type.value !== '全部') params.free_type = type.value === '免费' ? 'free' : 'paid'
    if (keyword.value) params.keyword = keyword.value

    const res = await api.getCourses(params)
    apiCourses.value = (res.data?.items || []).map(adaptCourse)
    usingApi.value = true
  } catch {
    apiCourses.value = []
    usingApi.value = false
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadCategories()
  await loadCourses()
})
watch([direction, type, sort, keyword], loadCourses)

const filteredCourses = computed(() => {
  let list
  if (usingApi.value) {
    list = apiCourses.value
  } else {
    // 后端未启动时使用本地 mock 数据，保证页面可演示
    list = mockCourses.filter((c) => {
      if (direction.value !== '全部' && c.direction !== direction.value) return false
      if (type.value === '免费' && !c.isFree) return false
      if (type.value === '付费' && c.isFree) return false
      if (keyword.value) {
        const kw = keyword.value.toLowerCase()
        if (!c.title.toLowerCase().includes(kw) && !c.teacher.name.toLowerCase().includes(kw)) return false
      }
      return true
    })
  }
  // 科目筛选：优先用科目字段；内置/后端数据只分「考研/四六级」时，从课程标题识别细分科目
  if (subject.value !== '全部') {
    list = list.filter((c) => {
      const cat = c.category || c.tags?.[0] || c.direction || ''
      if (cat === subject.value) return true
      if (cat && cat !== '考研' && cat !== '四六级') return false
      const t = c.title || ''
      if (/408|计算机考研/.test(t)) return subject.value === '考研专业课'
      if (/考研数学|高等数学|线性代数/.test(t)) return subject.value === '考研数学'
      if (/考研政治/.test(t)) return subject.value === '考研政治'
      if (/考研英语/.test(t)) return subject.value === '考研英语'
      if (/四级/.test(t)) return subject.value === '四级'
      if (/六级/.test(t)) return subject.value === '六级'
      return false
    })
  }
  return list
})

function clearAll() {
  direction.value = '全部'
  subject.value = '全部'
  type.value = '全部'
  sort.value = 'newest'
  keyword.value = ''
}
</script>

<template>
  <div class="course-list">
    <!-- 侧边筛选 -->
    <aside class="sidebar">
      <h3 class="filter-title">筛选</h3>

      <div class="filter-group">
        <div class="filter-label">技术方向</div>
        <el-radio-group v-model="direction" class="filter-options">
          <el-radio-button value="全部">全部</el-radio-button>
          <el-radio-button value="考研">考研</el-radio-button>
          <el-radio-button value="四六级">四六级</el-radio-button>
        </el-radio-group>
      </div>

      <div class="filter-group">
        <div class="filter-label">科目</div>
        <el-radio-group v-model="subject" class="filter-options">
          <el-radio-button value="全部">全部</el-radio-button>
          <el-radio-button value="考研数学">考研数学</el-radio-button>
          <el-radio-button value="考研英语">考研英语</el-radio-button>
          <el-radio-button value="考研政治">考研政治</el-radio-button>
          <el-radio-button value="考研专业课">考研专业课</el-radio-button>
          <el-radio-button value="四级">四级</el-radio-button>
          <el-radio-button value="六级">六级</el-radio-button>
        </el-radio-group>
      </div>

      <div class="filter-group">
        <div class="filter-label">收费类型</div>
        <el-radio-group v-model="type" class="filter-options">
          <el-radio-button value="全部">全部</el-radio-button>
          <el-radio-button value="免费">免费</el-radio-button>
          <el-radio-button value="付费">付费</el-radio-button>
        </el-radio-group>
      </div>

      <el-button class="clear-btn" @click="clearAll">清空筛选</el-button>
    </aside>

    <!-- 课程列表 -->
    <div class="content" v-loading="loading">
      <div class="toolbar">
        <el-input
          v-model="keyword"
          placeholder="搜索课程名称 / 讲师名称"
          class="toolbar-search"
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <div class="sort-group">
          <span class="sort-label">排序：</span>
          <el-radio-group v-model="sort" size="small">
            <el-radio-button value="newest">最新上架</el-radio-button>
            <el-radio-button value="students">学习人数</el-radio-button>
            <el-radio-button value="rating">评分高低</el-radio-button>
          </el-radio-group>
        </div>
      </div>

      <div class="result-count">
        共 {{ filteredCourses.length }} 门课程
        <span v-if="!usingApi" class="mock-tip">（后端未启动，当前为演示数据）</span>
      </div>

      <div v-if="filteredCourses.length" class="course-grid">
        <CourseCard v-for="c in filteredCourses" :key="c.id" :course="c" />
      </div>
      <el-empty v-else description="没有找到符合条件的课程" />
    </div>
  </div>
</template>

<style scoped>
.course-list {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px 20px;
  display: flex;
  gap: 24px;
  align-items: flex-start;
}
.sidebar {
  width: 220px;
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}
.filter-title {
  font-size: 16px;
  color: #303133;
  margin: 0 0 16px;
}
.filter-group {
  margin-bottom: 20px;
}
.filter-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 10px;
}
.filter-options {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}
.filter-options :deep(.el-radio-button__inner) {
  border: none;
  border-radius: 6px;
  padding: 6px 12px;
  box-shadow: none;
}
.clear-btn {
  width: 100%;
}
.content {
  flex: 1;
  min-width: 0;
}
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.toolbar-search {
  width: 300px;
}
.sort-group {
  display: flex;
  align-items: center;
  gap: 8px;
}
.sort-label {
  font-size: 14px;
  color: #606266;
}
.result-count {
  font-size: 13px;
  color: #909399;
  margin-bottom: 16px;
}
.mock-tip {
  color: #e6a23c;
  margin-left: 8px;
}
.course-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}
@media (max-width: 1000px) {
  .course-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
