<script setup>
import { ref, computed, onMounted, onUnmounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api, getCurrentUser, isLogin } from '../api'
import { courses as demoCourses } from '../mock/courses'

const router = useRouter()
const user = ref(getCurrentUser())
const role = computed(() => user.value?.role || 'guest')
const isAdmin = computed(() => role.value === 'admin')
const isTeacher = computed(() => role.value === 'teacher' || role.value === 'admin')
const isDemoMode = () => typeof window !== 'undefined' && (window.__DEMO_ONLY__ || window.location.protocol === 'file:')

const roleLabel = computed(() => ({ admin: '管理员', teacher: '教师', student: '学生', guest: '访客' }[role.value] || '访客'))

// 功能入口
const features = [
  { title: '课程中心', desc: '搜索、筛选课程，开始学习', icon: 'Reading', color: '#409eff', path: '/courses' },
  { title: '学习计划', desc: '制定计划，勾选每日任务', icon: 'Calendar', color: '#67c23a', path: '/plan' },
  { title: 'AI 助手', desc: '智能答疑，查看今日提醒', icon: 'MagicStick', color: '#9b59b6', path: '/ai' },
  { title: '学习社区', desc: '提问交流，回答问题', icon: 'ChatDotRound', color: '#e67e22', path: '/community' },
  { title: '学习报告', desc: '周/月学习时长与进度统计', icon: 'DataAnalysis', color: '#1abc9c', path: '/report' },
  { title: '资料分享', desc: '下载课程配套资料', icon: 'FolderOpened', color: '#f39c12', path: '/resources' },
]

// ---- 管理员：课程上下架管理 ----
const courses = ref([])
const loadingCourses = ref(false)

async function loadCourses() {
  loadingCourses.value = true
  try {
    const res = await api.getCourses({ page: 1, page_size: 100 })
    courses.value = (res.data?.items || []).map((c) => ({ ...c }))
  } catch {
    courses.value = demoCourses.map((c, i) => ({ id: c.id || i + 1, title: c.title, status: 'online', teacher_name: c.teacher?.name }))
  } finally {
    loadingCourses.value = false
  }
}

async function toggleCourse(course) {
  const next = course.status === 'offline' ? 'online' : 'offline'
  try {
    if (!isDemoMode()) await api.updateCourse(course.id, { status: next })
    course.status = next
    ElMessage.success(next === 'offline' ? `「${course.title}」已下架，学生不可见` : `「${course.title}」已上架`)
  } catch (error) {
    ElMessage.error(error.message)
  }
}

// ---- 教师/管理员：资料管理 ----
const manageCourseId = ref(null)
const manageMaterials = ref([])
const loadingMaterials = ref(false)

async function loadMaterials() {
  if (!manageCourseId.value) { manageMaterials.value = []; return }
  loadingMaterials.value = true
  try {
    const res = await api.getCourse(manageCourseId.value)
    manageMaterials.value = (res.data?.materials || []).map((m) => ({ ...m }))
  } catch {
    manageMaterials.value = []
  } finally {
    loadingMaterials.value = false
  }
}

async function removeMaterial(m) {
  try {
    await ElMessageBox.confirm(`确定删除资料「${m.title}」吗？`, '删除资料', { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' })
  } catch { return }
  try {
    if (!isDemoMode()) await api.deleteMaterial(manageCourseId.value, m.id)
    manageMaterials.value = manageMaterials.value.filter((x) => x.id !== m.id)
    ElMessage.success('资料已删除')
  } catch (error) {
    ElMessage.error(error.message)
  }
}

const uploadVisible = ref(false)
const uploading = ref(false)
const form = reactive({ title: '', fileType: 'doc', file: null, url: '' })
const uploadCourseId = computed(() => manageCourseId.value || courses.value[0]?.id || null)

function openUpload() {
  form.title = ''; form.fileType = 'doc'; form.file = null; form.url = ''
  uploadVisible.value = true
}

async function submitUpload() {
  if (!form.title.trim()) { ElMessage.warning('请填写资料标题'); return }
  if (!form.file && !form.url.trim()) { ElMessage.warning('请选择文件或填写链接'); return }
  uploading.value = true
  try {
    let url = form.url.trim()
    if (form.file) {
      const res = await api.uploadFile(form.file, 'materials')
      url = res.data?.url || ''
    }
    if (!isDemoMode()) {
      await api.addMaterial(uploadCourseId.value, {
        title: form.title.trim(), file_type: form.fileType,
        file_url: url, duration: 0, sort_order: 99,
      })
    }
    await loadMaterials()
    uploadVisible.value = false
    ElMessage.success('资料上传成功')
  } catch (error) {
    ElMessage.error(error.message)
  } finally {
    uploading.value = false
  }
}

function syncUser() {
  user.value = getCurrentUser()
}

onMounted(() => {
  if (!isLogin()) router.push({ path: '/', query: { login: '1' } })
  else { loadCourses() }
  window.addEventListener('lp-auth-changed', syncUser)
})
onUnmounted(() => {
  window.removeEventListener('lp-auth-changed', syncUser)
})
</script>

<template>
  <div class="dash">
    <div class="dash-inner">
      <!-- 欢迎头 -->
      <div class="welcome">
        <div>
          <h1>你好，{{ user?.username || '同学' }} <span class="role-badge" :class="role">{{ roleLabel }}</span></h1>
          <p>这里是功能主页，所有功能从这里进入，管理操作也集中在这里。</p>
        </div>
        <el-button v-if="!isLogin()" type="primary" @click="router.push({ path: '/', query: { login: '1' } })">登录</el-button>
      </div>

      <!-- 功能入口 -->
      <section class="section">
        <h2 class="section-title">全部功能</h2>
        <div class="feature-grid">
          <div v-for="f in features" :key="f.path" class="feature-card" @click="router.push(f.path)">
            <div class="feature-icon" :style="{ background: f.color }">
              <el-icon :size="26"><component :is="f.icon" /></el-icon>
            </div>
            <h3>{{ f.title }}</h3>
            <p>{{ f.desc }}</p>
            <span class="feature-arrow">进入 →</span>
          </div>
        </div>
      </section>

      <!-- 管理员专区 -->
      <section v-if="isAdmin" class="section admin-section">
        <div class="section-head">
          <h2 class="section-title">管理员 · 课程上架下架</h2>
          <el-tag type="danger" effect="dark">仅管理员可见</el-tag>
        </div>
        <p class="section-tip">下架后学生将看不到该课程，你仍可在这里随时重新上架。</p>
        <el-table :data="courses" v-loading="loadingCourses" border style="width: 100%">
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="title" label="课程名称" min-width="200" />
          <el-table-column prop="teacher_name" label="讲师" width="120" />
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="row.status === 'offline' ? 'danger' : 'success'" size="small">
                {{ row.status === 'offline' ? '已下架' : '已上架' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <el-button :type="row.status === 'offline' ? 'success' : 'danger'" size="small" @click="toggleCourse(row)">
                {{ row.status === 'offline' ? '上架' : '下架' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </section>

      <!-- 教师/管理员专区 -->
      <section v-if="isTeacher" class="section teacher-section">
        <div class="section-head">
          <h2 class="section-title">教师 · 资料上传与删除</h2>
          <el-tag type="warning" effect="dark">教师 / 管理员</el-tag>
        </div>
        <p class="section-tip">选择课程后查看其资料，可上传新资料或删除已有资料。</p>
        <div class="manage-toolbar">
          <el-select v-model="manageCourseId" placeholder="选择要管理的课程" style="width: 280px" @change="loadMaterials">
            <el-option v-for="c in courses" :key="c.id" :label="c.title" :value="c.id" />
          </el-select>
          <el-button type="primary" @click="openUpload"><el-icon><Upload /></el-icon>上传资料</el-button>
        </div>
        <el-table :data="manageMaterials" v-loading="loadingMaterials" border style="width: 100%">
          <el-table-column prop="title" label="资料名称" min-width="220" />
          <el-table-column label="类型" width="100">
            <template #default="{ row }">
              <el-tag size="small" :type="row.file_type === 'doc' ? 'primary' : 'info'">
                {{ row.file_type === 'doc' ? '文档' : '视频' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <el-button type="danger" size="small" @click="removeMaterial(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-if="!loadingMaterials && manageCourseId && !manageMaterials.length" description="该课程暂无资料,点击上传添加" :image-size="60" />
      </section>

      <el-alert v-if="!isLogin()" class="login-tip" type="warning" :closable="false"
        title="登录后可使用完整功能" description="管理员用 admin/admin123,教师用 teacher/teacher123,学生用 student/student123" />
    </div>

    <!-- 上传弹窗 -->
    <el-dialog v-model="uploadVisible" title="上传资料" width="480px">
      <el-form label-width="80px">
        <el-form-item label="所属课程">
          <el-select v-model="manageCourseId" style="width: 100%" placeholder="选择课程">
            <el-option v-for="c in courses" :key="c.id" :label="c.title" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="资料标题">
          <el-input v-model="form.title" placeholder="例如：四级听力真题（2020.9）" />
        </el-form-item>
        <el-form-item label="资料类型">
          <el-select v-model="form.fileType" style="width: 100%">
            <el-option label="文档（doc/pdf）" value="doc" />
            <el-option label="视频" value="video" />
          </el-select>
        </el-form-item>
        <el-form-item label="本地文件">
          <el-upload :auto-upload="false" :limit="1" :on-change="(file) => (form.file = file.raw)"
            accept=".doc,.docx,.pdf,.mp4,.ppt,.pptx,.xls,.xlsx">
            <el-button size="small"><el-icon><Upload /></el-icon>选择文件</el-button>
          </el-upload>
        </el-form-item>
        <el-form-item label="或填链接">
          <el-input v-model="form.url" placeholder="已有资料填 URL" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="uploadVisible = false">取消</el-button>
        <el-button type="primary" :loading="uploading" @click="submitUpload">确认上传</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.dash { max-width: 1100px; margin: 0 auto; padding: 32px 24px 60px; }
.welcome { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 32px; }
.welcome h1 { font-size: 26px; color: #1a1a1a; margin: 0 0 8px; display: flex; align-items: center; gap: 12px; }
.welcome p { color: #909399; font-size: 14px; margin: 0; }
.role-badge { font-size: 12px; font-weight: 500; padding: 3px 10px; border-radius: 12px; color: #fff; background: #909399; }
.role-badge.admin { background: #f56c6c; }
.role-badge.teacher { background: #e6a23c; }
.role-badge.student { background: #409eff; }
.section { margin-bottom: 36px; }
.section-title { font-size: 18px; color: #303133; margin: 0 0 16px; }
.section-head { display: flex; align-items: center; gap: 12px; }
.section-tip { color: #909399; font-size: 13px; margin: -6px 0 16px; }
.feature-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }
.feature-card { background: #fff; border-radius: 12px; padding: 22px; cursor: pointer; border: 1px solid #ebeef5; transition: box-shadow .2s, transform .2s; }
.feature-card:hover { box-shadow: 0 8px 24px rgba(0,0,0,.1); transform: translateY(-3px); }
.feature-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; color: #fff; margin-bottom: 14px; }
.feature-card h3 { font-size: 16px; margin: 0 0 6px; color: #1a1a1a; }
.feature-card p { font-size: 13px; color: #909399; margin: 0 0 12px; }
.feature-arrow { font-size: 13px; color: #409eff; font-weight: 600; }
.admin-section, .teacher-section { background: #fff; border-radius: 12px; padding: 24px; border: 1px solid #ebeef5; }
.admin-section .section-title, .teacher-section .section-title { color: #303133; }
.manage-toolbar { display: flex; gap: 12px; margin-bottom: 16px; }
.login-tip { margin-top: 20px; }
@media (max-width: 900px) { .feature-grid { grid-template-columns: repeat(2, 1fr); } }
</style>
