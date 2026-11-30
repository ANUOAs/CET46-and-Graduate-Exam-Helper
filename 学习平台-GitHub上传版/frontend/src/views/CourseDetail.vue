<script setup>
import { ref, computed, reactive, watch, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api, isLogin, getCurrentUser } from '../api'
import { adaptCourse, adaptComment } from '../utils/courseAdapter'

const route = useRoute()
const router = useRouter()

const courseId = computed(() => Number(route.params.id))
const course = ref(null)
const loading = ref(true)

// 本地交互状态
const collected = ref(false)
const started = ref(false)
const progress = ref(0)
const openChapters = ref([0])

// 评论列表
const comments = reactive([])

async function loadCourse() {
  loading.value = true
  try {
    const res = await api.getCourse(courseId.value)
    course.value = adaptCourse(res.data)
  } catch {
    try {
      const { getCourseById } = await import('../mock/courses')
      course.value = getCourseById(courseId.value) || null
    } catch {
      course.value = null
    }
  } finally {
    loading.value = false
  }
  await initComments()
  await loadFavoriteState()
}

async function initComments() {
  comments.splice(0, comments.length)
  try {
    const res = await api.getComments(courseId.value)
    ;(res.data || []).forEach((item) => comments.push(adaptComment(item)))
  } catch {
    if (course.value?.comments) {
      course.value.comments.forEach((c) => comments.push({ ...c, replies: [...c.replies] }))
    }
  }
}

function syncCurrentUser() {
  currentUser.value = getCurrentUser()
}

onMounted(() => {
  loadCourse()
  window.addEventListener('lp-auth-changed', syncCurrentUser)
})
onUnmounted(() => {
  window.removeEventListener('lp-auth-changed', syncCurrentUser)
})
watch(courseId, () => {
  collected.value = false
  started.value = false
  progress.value = 0
  replyTarget.value = null
  loadCourse()
})

async function loadFavoriteState() {
  if (!isLogin()) {
    collected.value = false
    return
  }
  try {
    const res = await api.getMyFavorites()
    collected.value = (res.data || []).some((c) => Number(c.id) === courseId.value)
  } catch {
    collected.value = false
  }
}

async function toggleCollect() {
  if (!isLogin()) {
    ElMessage.warning('请先登录后再关注课程')
    return
  }
  try {
    const res = await api.toggleFavorite(courseId.value)
    collected.value = Boolean(res.data?.favorited)
    ElMessage.success(collected.value ? '已关注课程' : '已取消关注')
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  }
}

async function startLearn() {
  started.value = true
  if (isLogin()) {
    try {
      const res = await api.getMyProgress()
      const found = (res.data || []).find((item) => item.course_id === courseId.value)
      progress.value = found?.progress || 0
    } catch {
      // 忽略进度读取失败
    }
  }
  ElMessage.success('开始学习，加油！')
}

function openLesson(lesson) {
  if (!lesson.fileUrl) {
    ElMessage.warning('该课时暂未配置资源')
    return
  }
  if (lesson.fileType === 'doc' || /\.(docx?|pdf|xlsx?|pptx?)$/i.test(lesson.fileUrl)) {
    // 文档类：优先用 <a download> 触发下载，避免预览面板拦截弹窗
    const a = document.createElement('a')
    a.href = lesson.fileUrl
    a.download = lesson.title.replace(/[\\/:*?"<>|]/g, '_') + '.docx'
    a.target = '_blank'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    ElMessage.success('已开始下载，若未下载请检查浏览器下载设置')
  } else {
    window.open(lesson.fileUrl, '_blank')
  }
  finishLesson(lesson)
}

function downloadLesson(lesson, event) {
  event.stopPropagation()
  if (!lesson.fileUrl) return
  const a = document.createElement('a')
  a.href = lesson.fileUrl
  a.download = lesson.title.replace(/[\\/:*?"<>|]/g, '_') + '.docx'
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  ElMessage.success('已开始下载')
}

// 点击课时：进度 +10，并上报后端
function finishLesson(lesson) {
  if (!started.value) return
  progress.value = Math.min(100, progress.value + 10)
  if (isLogin()) {
    api
      .updateProgress(courseId.value, {
        progress: progress.value,
        material_id: lesson.materialId || null,
        last_position: 0,
      })
      .catch(() => {})
  }
}

function formatCount(n) {
  return n >= 10000 ? (n / 10000).toFixed(1) + '万' : n
}

function goBack() {
  router.back()
}

// ---- 管理权限（管理员可上下架，教师/管理员可管理资料）----
const currentUser = ref(getCurrentUser())
const isAdmin = computed(() => currentUser.value?.role === 'admin')
const canManageMaterial = computed(() => ['admin', 'teacher'].includes(currentUser.value?.role))

async function toggleCourseStatus() {
  if (!isAdmin.value) return
  const next = course.value.status === 'offline' ? 'online' : 'offline'
  try {
    await api.updateCourse(courseId.value, { status: next })
    course.value.status = next
    ElMessage.success(next === 'offline' ? '课程已下架，学生列表不可见' : '课程已上架')
  } catch (error) {
    ElMessage.error(error.message)
  }
}

async function removeMaterial(lesson) {
  if (!canManageMaterial.value || !lesson.materialId) return
  try {
    await ElMessageBox.confirm(`确定删除资料「${lesson.title}」吗？此操作不可恢复。`, '删除资料', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消',
    })
  } catch {
    return
  }
  try {
    await api.deleteMaterial(courseId.value, lesson.materialId)
    ElMessage.success('资料已删除')
    await loadCourse()
  } catch (error) {
    ElMessage.error(error.message)
  }
}

// 上传资料弹窗
const uploadVisible = ref(false)
const uploadForm = reactive({ title: '', fileType: 'doc', file: null, url: '', duration: 0 })
const uploading = ref(false)

function openUpload() {
  if (!canManageMaterial.value) return
  uploadForm.title = ''
  uploadForm.fileType = 'doc'
  uploadForm.file = null
  uploadForm.url = ''
  uploadForm.duration = 0
  uploadVisible.value = true
}

async function submitUpload() {
  if (!uploadForm.title.trim()) {
    ElMessage.warning('请填写资料标题')
    return
  }
  if (!uploadForm.file && !uploadForm.url.trim()) {
    ElMessage.warning('请选择本地文件或填写资料链接')
    return
  }
  uploading.value = true
  try {
    let url = uploadForm.url.trim()
    if (uploadForm.file) {
      const res = await api.uploadFile(uploadForm.file, 'materials')
      url = res.data?.url || ''
    }
    await api.addMaterial(courseId.value, {
      title: uploadForm.title.trim(),
      file_type: uploadForm.fileType,
      file_url: url,
      duration: Number(uploadForm.duration) || 0,
      sort_order: 99,
    })
    uploadVisible.value = false
    ElMessage.success('资料上传成功')
    await loadCourse()
  } catch (error) {
    ElMessage.error(error.message)
  } finally {
    uploading.value = false
  }
}

// ---- 评论相关 ----
const newRating = ref(5)
const newComment = ref('')

async function submitComment() {
  if (!newComment.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }
  if (!isLogin()) {
    ElMessage.warning('请先登录后再发表评论')
    return
  }
  try {
    await api.rateCourse(courseId.value, {
      score: newRating.value,
      comment: newComment.value.trim(),
    })
    await api.postComment({ course_id: courseId.value, content: newComment.value.trim() })
    newComment.value = ''
    newRating.value = 5
    ElMessage.success('评论发布成功')
    await initComments()
  } catch (error) {
    ElMessage.error(error.message)
  }
}

const replyTarget = ref(null)
const replyContent = ref('')

function toggleReply(index) {
  replyTarget.value = replyTarget.value === index ? null : index
  replyContent.value = ''
}

async function submitReply(index) {
  if (!replyContent.value.trim()) {
    ElMessage.warning('请输入回复内容')
    return
  }
  if (!isLogin()) {
    ElMessage.warning('请先登录后再回复')
    return
  }
  try {
    await api.postComment({
      course_id: courseId.value,
      parent_id: comments[index].id,
      content: replyContent.value.trim(),
    })
    replyContent.value = ''
    replyTarget.value = null
    ElMessage.success('回复成功')
    await initComments()
  } catch (error) {
    ElMessage.error(error.message)
  }
}

async function likeComment(index) {
  if (!isLogin()) {
    ElMessage.warning('请先登录后再点赞')
    return
  }
  try {
    const res = await api.likeComment(comments[index].id)
    comments[index].likes = res.data?.like_count ?? comments[index].likes + 1
  } catch (error) {
    ElMessage.error(error.message)
  }
}

// ---- 删除评论/回复：作者本人或管理员可删，随时可操作 ----
function canDeleteComment(item) {
  if (!item) return false
  const me = currentUser.value
  if (!me) return false
  if (me.role === 'admin') return true
  return item.user_id != null && me.id != null && Number(item.user_id) === Number(me.id)
}

async function deleteComment(commentId) {
  if (!isLogin()) {
    ElMessage.warning('请先登录')
    return
  }
  try {
    await ElMessageBox.confirm(
      '确定删除这条评论吗？删除后其下所有回复也会一并移除，且不可恢复。',
      '删除评论',
      { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
    )
  } catch {
    return
  }
  try {
    await api.deleteComment(commentId)
    ElMessage.success('评论已删除')
    await initComments()
  } catch (error) {
    ElMessage.error(error.message || '删除失败')
  }
}
</script>

<template>
  <div class="course-detail" v-if="course" v-loading="loading">
    <div class="detail-inner">
      <!-- 主体 -->
      <div class="main">
        <el-page-header @back="goBack" class="back">
          <template #content>
            <span class="back-title">{{ course.title }}</span>
          </template>
        </el-page-header>

        <!-- 课程头部信息 -->
        <div class="course-head">
          <div class="head-cover" :style="{ background: course.cover }">
            <span class="head-direction">{{ course.direction }}</span>
          </div>
          <div class="head-info">
            <h1 class="head-title">{{ course.title }}</h1>
            <p class="head-intro">{{ course.intro }}</p>
            <div class="head-meta">
              <span class="head-rating">
                <el-icon><StarFilled /></el-icon>
                {{ course.rating }}
              </span>
              <span>{{ course.ratingCount }} 条评分</span>
              <span>{{ formatCount(course.studentCount) }} 人在学</span>
              <span class="diff-tag" :class="course.difficulty">{{ course.difficulty }}</span>
            </div>
            <div class="head-tags">
              <el-tag v-for="t in course.tags" :key="t" size="small" class="head-tag">{{ t }}</el-tag>
              <el-tag v-if="course.status === 'offline'" type="danger" size="small" effect="dark">已下架</el-tag>
            </div>
            <!-- 管理操作区：仅管理员/教师可见 -->
            <div v-if="isAdmin || canManageMaterial" class="manage-bar">
              <span class="manage-label">管理操作</span>
              <el-button
                v-if="isAdmin"
                :type="course.status === 'offline' ? 'success' : 'danger'"
                size="small"
                plain
                @click="toggleCourseStatus"
              >{{ course.status === 'offline' ? '上架课程' : '下架课程' }}</el-button>
              <el-button v-if="canManageMaterial" type="primary" size="small" plain @click="openUpload">
                <el-icon><Upload /></el-icon>上传资料
              </el-button>
            </div>
          </div>
        </div>

        <!-- 学习进度 -->
        <div v-if="started" class="progress-block">
          <div class="progress-label">
            <span>我的学习进度</span>
            <span class="progress-value">{{ progress }}%</span>
          </div>
          <el-progress :percentage="progress" :stroke-width="12" />
        </div>

        <!-- 课程简介 -->
        <section class="block">
          <h2 class="block-title">课程简介</h2>
          <p class="intro-text">{{ course.intro }}</p>
        </section>

        <!-- 课程目录 -->
        <section class="block">
          <h2 class="block-title">课程目录</h2>
          <el-collapse v-model="openChapters">
            <el-collapse-item
              v-for="(chapter, i) in course.chapters"
              :key="i"
              :name="i"
            >
              <template #title>
                <span class="chapter-title">{{ chapter.title }}</span>
                <span class="chapter-count">{{ chapter.lessons.length }} 节</span>
              </template>
              <div
                v-for="(lesson, j) in chapter.lessons"
                :key="j"
                class="lesson"
                @click="openLesson(lesson)"
              >
                <el-icon class="lesson-icon">
                  <Document v-if="lesson.fileType === 'doc'" />
                  <VideoPlay v-else />
                </el-icon>
                <span class="lesson-title">{{ lesson.title }}</span>
                <a
                  v-if="lesson.fileType === 'doc'"
                  class="lesson-download"
                  :href="lesson.fileUrl"
                  :download="lesson.title"
                  @click.stop="downloadLesson(lesson, $event)"
                >下载</a>
                <el-button
                  v-if="canManageMaterial && lesson.materialId"
                  class="lesson-delete"
                  type="danger"
                  size="small"
                  link
                  @click.stop="removeMaterial(lesson)"
                >删除</el-button>
                <span v-if="lesson.isFree" class="lesson-free">免费</span>
                <span class="lesson-duration">{{ lesson.duration }}</span>
              </div>
            </el-collapse-item>
          </el-collapse>
        </section>

        <!-- 评分评论 -->
        <section class="block">
          <h2 class="block-title">评分与评论</h2>

          <div class="comment-form">
            <div class="comment-rate">
              <span>我的评分：</span>
              <el-rate v-model="newRating" />
            </div>
            <el-input
              v-model="newComment"
              type="textarea"
              :rows="3"
              placeholder="写下你的学习评价..."
            />
            <el-button type="primary" class="comment-submit" @click="submitComment">
              发表评论
            </el-button>
          </div>

          <div class="comment-list">
            <div v-for="(c, i) in comments" :key="i" class="comment-item">
              <el-avatar class="comment-avatar" :size="40">{{ c.user.charAt(0) }}</el-avatar>
              <div class="comment-body">
                <div class="comment-head">
                  <span class="comment-user">{{ c.user }}</span>
                  <el-rate v-if="c.rating" :model-value="c.rating" disabled size="small" />
                  <span class="comment-time">{{ c.time }}</span>
                </div>
                <p class="comment-content">{{ c.content }}</p>
                <div class="comment-actions">
                  <span class="comment-action" @click="likeComment(i)">
                    <el-icon><Pointer /></el-icon> {{ c.likes }}
                  </span>
                  <span class="comment-action" @click="toggleReply(i)">
                    <el-icon><ChatDotRound /></el-icon> 回复
                  </span>
                  <span
                    v-if="canDeleteComment(c)"
                    class="comment-action comment-delete"
                    @click="deleteComment(c.id)"
                  >
                    <el-icon><Delete /></el-icon> 删除
                  </span>
                </div>

                <!-- 回复列表 -->
                <div v-if="c.replies.length" class="reply-list">
                  <div v-for="(r, k) in c.replies" :key="k" class="reply-item">
                    <span class="reply-user">{{ r.user }}：</span>
                    <span class="reply-content">{{ r.content }}</span>
                    <span
                      v-if="canDeleteComment(r)"
                      class="reply-delete"
                      title="删除回复"
                      @click="deleteComment(r.id)"
                    >删除</span>
                  </div>
                </div>

                <!-- 回复输入框 -->
                <div v-if="replyTarget === i" class="reply-form">
                  <el-input
                    v-model="replyContent"
                    type="textarea"
                    :rows="2"
                    placeholder="回复该评论..."
                  />
                  <div class="reply-btns">
                    <el-button size="small" @click="toggleReply(i)">取消</el-button>
                    <el-button size="small" type="primary" @click="submitReply(i)">回复</el-button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- 侧边栏 -->
      <aside class="sidebar">
        <div class="side-card">
          <div class="side-cover" :style="{ background: course.cover }"></div>
          <div class="side-price">
            <span v-if="course.isFree" class="price-free">免费</span>
            <span v-else class="price-pay">
              <span class="price-symbol">¥</span>{{ course.price }}
            </span>
          </div>
          <div class="side-btns">
            <el-button
              type="primary"
              size="large"
              class="side-btn"
              @click="startLearn"
            >
              {{ started ? '继续学习' : '开始学习' }}
            </el-button>
            <el-button
              size="large"
              class="side-btn"
              :type="collected ? 'warning' : 'default'"
              @click="toggleCollect"
            >
              <el-icon><Star /></el-icon>
              {{ collected ? '已关注 · 取消关注' : '关注课程' }}
            </el-button>
          </div>
          <div class="side-stats">
            <div class="side-stat">
              <span class="stat-label">学习人数</span>
              <span class="stat-value">{{ formatCount(course.studentCount) }}</span>
            </div>
            <div class="side-stat">
              <span class="stat-label">课程评分</span>
              <span class="stat-value">{{ course.rating }}</span>
            </div>
            <div class="side-stat">
              <span class="stat-label">上架时间</span>
              <span class="stat-value">{{ course.publishTime }}</span>
            </div>
          </div>
        </div>

        <div class="side-card teacher-card">
          <h3 class="side-card-title">讲师信息</h3>
          <div class="teacher-info">
            <el-avatar :size="56" class="teacher-avatar">{{ course.teacher.name.charAt(0) }}</el-avatar>
            <div>
              <div class="teacher-name">{{ course.teacher.name }}</div>
              <div class="teacher-title">{{ course.teacher.title }}</div>
            </div>
          </div>
          <div class="teacher-school">
            <el-icon><OfficeBuilding /></el-icon>
            {{ course.teacher.school }}
          </div>
        </div>
      </aside>
    </div>
  </div>
  <div v-else class="not-found">
    <el-empty description="课程不存在或已下架">
      <el-button type="primary" @click="$router.push('/courses')">返回课程列表</el-button>
    </el-empty>
  </div>

  <!-- 上传资料弹窗（教师/管理员） -->
  <el-dialog v-model="uploadVisible" title="上传课程资料" width="480px">
    <el-form label-width="80px">
      <el-form-item label="资料标题">
        <el-input v-model="uploadForm.title" placeholder="例如：四级听力真题（2020.9）" />
      </el-form-item>
      <el-form-item label="资料类型">
        <el-select v-model="uploadForm.fileType" style="width: 100%">
          <el-option label="文档（doc/pdf）" value="doc" />
          <el-option label="视频" value="video" />
        </el-select>
      </el-form-item>
      <el-form-item label="本地文件">
        <el-upload
          :auto-upload="false"
          :limit="1"
          :on-change="(file) => (uploadForm.file = file.raw)"
          accept=".doc,.docx,.pdf,.mp4,.ppt,.pptx,.xls,.xlsx"
        >
          <el-button size="small"><el-icon><Upload /></el-icon>选择文件</el-button>
        </el-upload>
      </el-form-item>
      <el-form-item label="或填链接">
        <el-input v-model="uploadForm.url" placeholder="已有资料填 URL，如 /courseware/xxx.docx" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="uploadVisible = false">取消</el-button>
      <el-button type="primary" :loading="uploading" @click="submitUpload">确认上传</el-button>
    </template>
  </el-dialog>
</template>

<style scoped>
.course-detail {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px 20px;
}
.detail-inner {
  display: flex;
  gap: 24px;
  align-items: flex-start;
}
.main {
  flex: 1;
  min-width: 0;
}
.back {
  margin-bottom: 16px;
}
.back-title {
  font-size: 15px;
  color: #303133;
}
.course-head {
  display: flex;
  gap: 20px;
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}
.head-cover {
  width: 220px;
  height: 140px;
  border-radius: 8px;
  flex-shrink: 0;
  position: relative;
  color: #fff;
  padding: 10px;
}
.head-direction {
  background: rgba(255, 255, 255, 0.9);
  color: #303133;
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}
.head-info {
  flex: 1;
}
.head-title {
  font-size: 20px;
  color: #303133;
  margin: 0 0 12px;
}
.head-intro {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  margin: 0 0 12px;
}
.head-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 13px;
  color: #909399;
  margin-bottom: 12px;
}
.head-rating {
  color: #f7ba2a;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 2px;
}
.diff-tag {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.diff-tag.入门 {
  background: #f0f9eb;
  color: #67c23a;
}
.diff-tag.进阶 {
  background: #ecf5ff;
  color: #409eff;
}
.diff-tag.高级 {
  background: #fdf6ec;
  color: #e6a23c;
}
.head-tags {
  display: flex;
  gap: 8px;
}
.progress-block {
  background: #fff;
  border-radius: 12px;
  padding: 16px 24px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}
.progress-label {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  color: #606266;
  margin-bottom: 10px;
}
.progress-value {
  color: #409eff;
  font-weight: 600;
}
.block {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}
.block-title {
  font-size: 17px;
  color: #303133;
  margin: 0 0 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}
.intro-text {
  font-size: 14px;
  color: #606266;
  line-height: 1.8;
  margin: 0;
}
.chapter-title {
  font-weight: 600;
  color: #303133;
  font-size: 15px;
}
.chapter-count {
  margin-left: 12px;
  font-size: 12px;
  color: #909399;
}
.lesson {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border-bottom: 1px solid #f5f7fa;
  cursor: pointer;
  transition: background 0.15s;
}
.lesson:hover {
  background: #f5f7fa;
}
.lesson-icon {
  color: #409eff;
}
.lesson-title {
  flex: 1;
  font-size: 14px;
  color: #606266;
}
.lesson-free {
  font-size: 12px;
  color: #67c23a;
  background: #f0f9eb;
  padding: 2px 8px;
  border-radius: 4px;
}
.lesson-download {
  font-size: 12px;
  color: #409eff;
  text-decoration: none;
  padding: 2px 8px;
  border: 1px solid #409eff;
  border-radius: 4px;
  margin-right: 8px;
}
.lesson-download:hover {
  background: #409eff;
  color: #fff;
}
.lesson-duration {
  font-size: 12px;
  color: #909399;
}
.lesson-delete {
  margin-left: 6px;
  font-size: 12px;
  padding: 2px 6px;
}
.manage-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 14px;
  padding: 10px 12px;
  background: #f5f7fa;
  border: 1px dashed #dcdfe6;
  border-radius: 8px;
}
.manage-label {
  font-size: 13px;
  font-weight: 600;
  color: #606266;
}
.comment-form {
  background: #fafafa;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 24px;
}
.comment-rate {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
  margin-bottom: 12px;
}
.comment-submit {
  margin-top: 12px;
}
.comment-item {
  display: flex;
  gap: 12px;
  padding: 16px 0;
  border-bottom: 1px solid #f0f0f0;
}
.comment-avatar {
  flex-shrink: 0;
  background: #409eff;
  color: #fff;
}
.comment-body {
  flex: 1;
  min-width: 0;
}
.comment-head {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}
.comment-user {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}
.comment-time {
  font-size: 12px;
  color: #c0c4cc;
  margin-left: auto;
}
.comment-content {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  margin: 0 0 10px;
}
.comment-actions {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #909399;
}
.comment-action {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
}
.comment-action:hover {
  color: #409eff;
}
.comment-delete {
  margin-left: auto;
  color: #f56c6c;
}
.comment-delete:hover {
  color: #e64242;
}
.reply-list {
  background: #f8f9fb;
  border-radius: 6px;
  padding: 12px 16px;
  margin-top: 12px;
}
.reply-item {
  font-size: 13px;
  color: #606266;
  padding: 4px 0;
}
.reply-user {
  color: #409eff;
  font-weight: 600;
}
.reply-delete {
  margin-left: 10px;
  font-size: 12px;
  color: #f56c6c;
  cursor: pointer;
}
.reply-delete:hover {
  color: #e64242;
}
.reply-form {
  margin-top: 12px;
}
.reply-btns {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 8px;
}
.sidebar {
  width: 300px;
  flex-shrink: 0;
}
.side-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}
.side-cover {
  height: 140px;
  border-radius: 8px;
  margin-bottom: 16px;
}
.side-price {
  text-align: center;
  margin-bottom: 16px;
}
.price-free {
  font-size: 24px;
  font-weight: 700;
  color: #67c23a;
}
.price-pay {
  font-size: 28px;
  font-weight: 700;
  color: #f56c6c;
}
.price-symbol {
  font-size: 16px;
}
.side-btns {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 20px;
}
.side-btn {
  width: 100%;
}
.side-stats {
  display: flex;
  justify-content: space-between;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}
.side-stat {
  text-align: center;
  flex: 1;
}
.stat-label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
}
.stat-value {
  font-size: 14px;
  color: #303133;
  font-weight: 600;
}
.side-card-title {
  font-size: 15px;
  color: #303133;
  margin: 0 0 16px;
}
.teacher-info {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.teacher-avatar {
  background: #6a5cff;
  color: #fff;
  flex-shrink: 0;
}
.teacher-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}
.teacher-title {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}
.teacher-school {
  font-size: 13px;
  color: #606266;
  display: flex;
  align-items: center;
  gap: 6px;
}
.not-found {
  max-width: 600px;
  margin: 80px auto;
}
@media (max-width: 900px) {
  .detail-inner {
    flex-direction: column;
  }
  .sidebar {
    width: 100%;
  }
  .course-head {
    flex-direction: column;
  }
  .head-cover {
    width: 100%;
  }
}
</style>
