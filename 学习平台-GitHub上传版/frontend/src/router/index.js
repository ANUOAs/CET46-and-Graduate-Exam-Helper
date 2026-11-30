import { createRouter, createWebHashHistory } from 'vue-router'
import Home from '../views/Home.vue'
import CourseList from '../views/CourseList.vue'
import CourseDetail from '../views/CourseDetail.vue'
import StudyPlan from '../views/StudyPlan.vue'
import AIAssistant from '../views/AIAssistant.vue'
import Community from '../views/Community.vue'
import Report from '../views/Report.vue'
import ResourceShare from '../views/ResourceShare.vue'
import Dashboard from '../views/Dashboard.vue'

const routes = [
  { path: '/', name: 'home', component: Home, meta: { title: '首页' } },
  { path: '/dashboard', name: 'dashboard', component: Dashboard, meta: { title: '功能主页' } },
  { path: '/courses', name: 'course-list', component: CourseList, meta: { title: '课程列表' } },
  { path: '/course/:id', name: 'course-detail', component: CourseDetail, meta: { title: '课程详情' } },
  { path: '/plan', name: 'study-plan', component: StudyPlan, meta: { title: '学习计划' } },
  { path: '/ai', name: 'ai-assistant', component: AIAssistant, meta: { title: 'AI 助手' } },
  { path: '/community', name: 'community', component: Community, meta: { title: '学习社区' } },
  { path: '/resources', name: 'resources', component: ResourceShare, meta: { title: '资料分享' } },
  { path: '/report', name: 'report', component: Report, meta: { title: '学习报告' } },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 学研课堂` : '学研课堂'
})

export default router
