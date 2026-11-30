<script setup>
import { ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api, saveAuth, clearAuth, getCurrentUser } from '../api'

const router = useRouter()
const route = useRoute()
const keyword = ref('')
const authVisible = ref(false)
const authMode = ref('login')
const form = ref({ username: '', password: '', email: '' })
const currentUser = ref(getCurrentUser())

// 页面中点「去登录」会带 ?login=1，这里自动弹登录框
watch(() => route.query.login, (v) => {
  if (v === '1') {
    openAuth('login')
    router.replace({ path: route.path, query: {} })
  }
}, { immediate: true })

function handleSearch() {
  const kw = keyword.value.trim()
  router.push({ path: '/courses', query: kw ? { keyword: kw } : {} })
}

function openAuth(mode = 'login') {
  authMode.value = mode
  authVisible.value = true
}

async function submitAuth() {
  const username = String(form.value.username || '').trim()
  const password = String(form.value.password || '')
  if (!username || !password) {
    return ElMessage.warning('请填写用户名和密码')
  }
  if (authMode.value === 'register') {
    if (username.length < 2) return ElMessage.warning('用户名至少 2 位')
    if (password.length < 5) return ElMessage.warning('密码至少 5 位')
  }
  try {
    if (authMode.value === 'login') {
      const res = await api.login({ username, password })
      saveAuth(res.data.access_token, res.data.user)
      currentUser.value = res.data.user
      authVisible.value = false
      ElMessage.success(`欢迎回来，${res.data.user.username}`)
    } else {
      await api.register({
        username,
        password,
        email: String(form.value.email || '').trim() || undefined,
      })
      ElMessage.success('注册成功，请用新账号登录')
      authMode.value = 'login'
      form.value.password = ''
    }
  } catch (error) {
    ElMessage.error(error.message || (authMode.value === 'login' ? '登录失败' : '注册失败'))
  }
}

function logout() {
  clearAuth()
  currentUser.value = null
  ElMessage.success('已退出登录')
}

function comingSoon() {
  ElMessage.info('该功能即将上线')
}
</script>

<template>
  <div class="layout">
    <header class="header">
      <div class="header-inner">
        <router-link to="/" class="logo">
          <span class="logo-icon">学</span>
          <span class="logo-text">学研课堂</span>
        </router-link>

        <nav class="nav">
          <router-link to="/" class="nav-link" :class="{ active: $route.path === '/' }">首页</router-link>
          <router-link to="/courses" class="nav-link" :class="{ active: $route.path.startsWith('/courses') }">课程</router-link>
          <router-link to="/plan" class="nav-link" :class="{ active: $route.path === '/plan' }">学习计划</router-link>
          <router-link to="/ai" class="nav-link" :class="{ active: $route.path === '/ai' }">AI 助手</router-link>
          <router-link to="/community" class="nav-link" :class="{ active: $route.path === '/community' }">学习社区</router-link>
          <router-link to="/resources" class="nav-link" :class="{ active: $route.path === '/resources' }">资料分享</router-link>
        </nav>

        <div class="header-right">
          <el-input
            v-model="keyword"
            placeholder="搜索课程 / 讲师"
            class="search-input"
            clearable
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <template v-if="currentUser">
            <el-button size="small" type="primary" plain @click="router.push('/dashboard')">
              <el-icon><House /></el-icon>主页
            </el-button>
            <span class="user-name">{{ currentUser.username }}</span>
            <el-button size="small" @click="logout">退出</el-button>
          </template>
          <template v-else>
            <el-button class="login-btn" @click="openAuth('login')">登录</el-button>
            <el-button type="primary" @click="openAuth('register')">注册</el-button>
          </template>
        </div>
      </div>
    </header>

    <main class="main">
      <router-view />
    </main>

    <el-dialog v-model="authVisible" :title="authMode === 'login' ? '登录' : '注册'" width="420px">
      <el-form :model="form" label-width="70px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="用户名：至少 2 位（字母/数字/汉字）" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password placeholder="密码：至少 5 位" @keyup.enter="submitAuth" />
        </el-form-item>
        <el-form-item v-if="authMode === 'register'" label="邮箱">
          <el-input v-model="form.email" placeholder="选填" />
        </el-form-item>
      </el-form>
      <div class="auth-hint">
        <div v-if="authMode === 'register'" class="auth-rules">
          注册条件：用户名 2–50 位，密码 5–72 位；邮箱选填且不能与已有账号重复；注册后默认身份为学生。
        </div>
        演示账号：student / student123（学生）· teacher / teacher123（教师）· admin / admin123（管理员）
      </div>
      <template #footer>
        <el-button @click="authVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAuth">{{ authMode === 'login' ? '登录' : '注册' }}</el-button>
      </template>
    </el-dialog>

    <footer class="footer">
      <div class="footer-inner">
        <span>学研课堂 · 考研与四六级学习平台</span>
        <span>© 2026 学研课堂 版权所有</span>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}
.header {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  position: sticky;
  top: 0;
  z-index: 100;
}
.header-inner {
  max-width: 1200px;
  margin: 0 auto;
  height: 64px;
  display: flex;
  align-items: center;
  gap: 32px;
  padding: 0 20px;
}
.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  flex-shrink: 0;
}
.logo-icon {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  background: linear-gradient(135deg, #409eff, #6a5cff);
  color: #fff;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
}
.logo-text {
  font-size: 20px;
  font-weight: 700;
  color: #303133;
}
.nav {
  display: flex;
  gap: 4px;
  flex: 1;
}
.nav-link {
  padding: 8px 16px;
  color: #606266;
  text-decoration: none;
  font-size: 15px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}
.nav-link:hover {
  color: #409eff;
  background: #ecf5ff;
}
.nav-link.active {
  color: #409eff;
  font-weight: 600;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}
.search-input {
  width: 220px;
}
.main {
  flex: 1;
}
.user-name {
  font-size: 14px;
  color: #606266;
}
.auth-hint {
  font-size: 12px;
  color: #909399;
  line-height: 1.6;
  padding: 0 0 8px 70px;
}
.auth-rules {
  color: #606266;
  background: #f4f4f5;
  border-radius: 6px;
  padding: 8px 10px;
  margin-bottom: 8px;
}
.footer {
  background: #fff;
  border-top: 1px solid #e4e7ed;
}
.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  color: #909399;
  font-size: 13px;
}
@media (max-width: 900px) {
  .nav-link {
    display: none;
  }
  .search-input {
    width: 140px;
  }
}
</style>
