<script setup>
import { ref, computed, onMounted, onUnmounted, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api, getCurrentUser } from '../api'

const currentUser = ref(getCurrentUser())
// 所有人（登录用户）都可上传、删除自己上传的资料；管理员额外可管理（删除）别人的资料
const canUpload = computed(() => Boolean(currentUser.value))
const isAdmin = computed(() => currentUser.value?.role === 'admin')
const isDemoMode = () => typeof window !== 'undefined' && (window.__DEMO_ONLY__ || window.location.protocol === 'file:')
function canDelete(item) {
  if (!currentUser.value) return false
  if (isAdmin.value) return true
  // 演示资料没有上传人，视为公共资料：所有人可删
  if (!item.uploaderId) return true
  return String(item.uploaderId) === String(currentUser.value.id)
}
function isOthers(item) {
  return Boolean(item.uploaderId) && String(item.uploaderId) !== String(currentUser.value?.id)
}

const loading = ref(false)
const resources = ref([])

// 无后端时的内置演示资料
const fallback = [
  { id: 1, courseId: 1, title: '四级作文模板精讲', desc: '三段式万能作文模板：引出话题 + 原因分析 + 升华结尾，含中英对照与填空词参考。', tag: '写作', file: 'courseware/四级作文模板精讲.docx', icon: 'EditPen', color: '#409eff', fileType: 'doc' },
  { id: 2, courseId: 1, title: '四级听力配音素材练习题', desc: '配套 B 站配音素材视频的听力练习：核心词汇、选择题、听音填空、角色配音任务。', tag: '听力', file: 'courseware/四级听力配音素材练习题.docx', icon: 'Headset', color: '#67c23a', fileType: 'doc' },
  { id: 3, courseId: 1, title: '2020 四级听力 A 部分新闻一 · 课后作业', desc: '2020 年 9 月四级 Section A News Report 1 题目与选项（仅题目，听力资源需自行网上查找）。', tag: '听力', file: 'courseware/2020四级听力A部分新闻一-课后作业.docx', icon: 'Document', color: '#e6a23c', fileType: 'doc' },
]

function decorate(m, course) {
  const title = m.title || '未命名资料'
  let tag = '资料', icon = 'Document', color = '#409eff'
  if (/作文|写作|writing/i.test(title)) { tag = '写作'; icon = 'EditPen' }
  else if (/听力|听|listening/i.test(title)) { tag = '听力'; icon = 'Headset'; color = '#67c23a' }
  else if (/阅读|reading/i.test(title)) { tag = '阅读'; icon = 'Reading'; color = '#e6a23c' }
  return {
    id: m.id,
    courseId: m.course_id || course?.id,
    title,
    desc: `来自课程「${course?.title || '课程'}」· ${(m.file_url || '').split('/').pop()}`,
    tag, icon, color,
    file: m.file_url,
    fileType: m.file_type,
    uploaderId: m.uploader_id,
    uploaderName: m.uploader_name,
  }
}

async function loadResources() {
  loading.value = true
  try {
    const res = await api.getCourses({ page: 1, page_size: 100 })
    const courses = res.data?.items || []
    const all = []
    for (const c of courses) {
      try {
        const detail = await api.getCourse(c.id)
        ;(detail.data?.materials || [])
          .filter((m) => m.file_type === 'doc' || /\.(docx?|pdf|pptx?|xlsx?)$/i.test(m.file_url || ''))
          .forEach((m) => all.push(decorate(m, c)))
      } catch { /* 单门课程读取失败不影响其它 */ }
    }
    resources.value = all
  } catch {
    resources.value = fallback.map((x) => ({ ...x }))
  } finally {
    loading.value = false
  }
}

function download(item) {
  const a = document.createElement('a')
  a.href = item.file
  a.download = item.title + '.docx'
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  ElMessage.success('已开始下载：' + item.title)
}

async function remove(item) {
  try {
    await ElMessageBox.confirm(`确定删除资料「${item.title}」吗？此操作不可恢复。`, '删除资料', {
      type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消',
    })
  } catch { return }
  try {
    if (isDemoMode()) {
      resources.value = resources.value.filter((x) => x !== item)
    } else {
      await api.deleteMaterial(item.courseId, item.id)
      await loadResources()
    }
    ElMessage.success('资料已删除')
  } catch (error) {
    ElMessage.error(error.message)
  }
}

// 上传资料
const courseOptions = ref([])
const uploadVisible = ref(false)
const uploading = ref(false)
const form = reactive({ courseId: null, title: '', fileType: 'doc', file: null, url: '' })

async function openUpload() {
  if (!currentUser.value) { ElMessage.warning('请先登录后再上传资料（点右上角「登录」）'); return }
  form.title = ''; form.fileType = 'doc'; form.file = null; form.url = ''
  try {
    const res = await api.getCourses({ page: 1, page_size: 100 })
    courseOptions.value = res.data?.items || []
  } catch {
    courseOptions.value = [{ id: 1, title: '大学英语四级 · 全程班' }]
  }
  form.courseId = courseOptions.value[0]?.id || null
  uploadVisible.value = true
}

async function submitUpload() {
  if (!form.title.trim()) { ElMessage.warning('请填写资料标题'); return }
  if (!form.courseId) { ElMessage.warning('请选择所属课程'); return }
  if (!form.file && !form.url.trim()) { ElMessage.warning('请选择本地文件或填写资料链接'); return }
  uploading.value = true
  try {
    let url = form.url.trim()
    if (form.file) {
      const res = await api.uploadFile(form.file, 'materials')
      url = res.data?.url || ''
    }
    if (isDemoMode()) {
      const course = courseOptions.value.find((c) => c.id === form.courseId)
      resources.value.unshift({
        id: Date.now(), courseId: form.courseId, title: form.title.trim(),
        desc: `来自课程「${course?.title || '课程'}」· ${url.split('/').pop()}`,
        tag: '资料', icon: 'Document', color: '#409eff', file: url, fileType: form.fileType,
        uploaderId: currentUser.value?.id,
        uploaderName: currentUser.value?.real_name || currentUser.value?.username,
      })
    } else {
      await api.addMaterial(form.courseId, {
        title: form.title.trim(), file_type: form.fileType,
        file_url: url, duration: 0, sort_order: 99,
      })
      await loadResources()
    }
    uploadVisible.value = false
    ElMessage.success('资料上传成功')
  } catch (error) {
    ElMessage.error(error.message)
  } finally {
    uploading.value = false
  }
}

function syncCurrentUser() {
  currentUser.value = getCurrentUser()
}

onMounted(() => {
  loadResources()
  window.addEventListener('lp-auth-changed', syncCurrentUser)
})
onUnmounted(() => {
  window.removeEventListener('lp-auth-changed', syncCurrentUser)
})
</script>

<template>
  <div class="resource-page">
    <div class="page-head">
      <div class="head-row">
        <div>
          <h1>资料分享</h1>
          <p>课程配套资料集中下载，点击卡片即可保存到本地</p>
        </div>
        <el-button type="primary" class="upload-primary-btn" @click="openUpload">
          <el-icon><Upload /></el-icon>我要上传
        </el-button>
      </div>
    </div>

    <el-row :gutter="20" v-loading="loading">
      <el-col v-for="item in resources" :key="item.id" :xs="24" :sm="12" :md="8">
        <div class="resource-card" @click="download(item)">
          <div class="card-top">
            <div class="card-icon" :style="{ background: item.color }">
              <el-icon :size="26"><component :is="item.icon" /></el-icon>
            </div>
            <span class="card-tag">{{ item.tag }}</span>
          </div>
          <h3 class="card-title">{{ item.title }}</h3>
          <p class="card-desc">{{ item.desc }}</p>
          <div class="uploader-line" v-if="item.uploaderName">
            <el-tag size="small" type="info" effect="plain">上传人：{{ item.uploaderName }}</el-tag>
            <el-tag size="small" type="warning" effect="plain" v-if="isOthers(item) && isAdmin">管理</el-tag>
          </div>
          <div class="card-foot">
            <div class="foot-actions">
              <span class="file-type">Word 文档</span>
              <el-button
                v-if="canDelete(item)"
                type="danger"
                size="small"
                link
                @click.stop="remove(item)"
              >{{ isOthers(item) && isAdmin ? '管理删除' : '删除' }}</el-button>
            </div>
            <el-button type="primary" size="small" @click.stop="download(item)">
              <el-icon><Download /></el-icon>下载
            </el-button>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-empty v-if="!loading && !resources.length" description="暂无可下载资料" />

    <el-alert
      class="tip"
      type="info"
      :closable="false"
      title="说明"
      description="所有登录用户都可上传资料、删除自己上传的资料；管理员还可管理（删除）其他人上传的资料。"
    />

    <el-dialog v-model="uploadVisible" title="上传资料" width="480px">
      <el-form label-width="80px">
        <el-form-item label="所属课程">
          <el-select v-model="form.courseId" style="width: 100%" placeholder="选择课程">
            <el-option v-for="c in courseOptions" :key="c.id" :label="c.title" :value="c.id" />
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
          <el-upload
            :auto-upload="false"
            :limit="1"
            :on-change="(file) => (form.file = file.raw)"
            accept=".doc,.docx,.pdf,.mp4,.ppt,.pptx,.xls,.xlsx"
          >
            <el-button size="small"><el-icon><Upload /></el-icon>选择文件</el-button>
          </el-upload>
        </el-form-item>
        <el-form-item label="或填链接">
          <el-input v-model="form.url" placeholder="已有资料填 URL，如 /courseware/xxx.docx" />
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
.resource-page {
  max-width: 1100px;
  margin: 0 auto;
  padding: 32px 24px 60px;
}
.page-head {
  margin-bottom: 28px;
}
.head-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.page-head h1 {
  font-size: 26px;
  color: #1a1a1a;
  margin: 0 0 8px;
}
.page-head p {
  color: #909399;
  font-size: 14px;
  margin: 0;
}
.resource-card {
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  cursor: pointer;
  transition: box-shadow 0.2s, transform 0.2s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}
.resource-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  transform: translateY(-3px);
}
.card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}
.card-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}
.card-tag {
  font-size: 12px;
  color: #606266;
  background: #f4f4f5;
  padding: 3px 10px;
  border-radius: 12px;
}
.card-title {
  font-size: 16px;
  color: #1a1a1a;
  margin: 0 0 8px;
  line-height: 1.5;
}
.uploader-line {
  display: flex;
  gap: 6px;
  margin: -6px 0 12px;
}
.card-desc {
  font-size: 13px;
  color: #909399;
  line-height: 1.7;
  margin: 0 0 18px;
  min-height: 66px;
}
.card-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.foot-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
.file-type {
  font-size: 12px;
  color: #a8abb2;
}
.tip {
  margin-top: 12px;
}

.upload-primary-btn.el-button--primary {
  background: #409eff !important;
  border-color: #409eff !important;
  color: #fff !important;
  font-weight: 600;
  padding: 12px 20px;
  border-radius: 8px;
  font-size: 15px;
  box-shadow: 0 4px 12px rgba(64,158,255,.28);
}
</style>
