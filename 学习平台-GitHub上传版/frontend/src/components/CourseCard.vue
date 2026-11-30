<script setup>
import { useRouter } from 'vue-router'

const props = defineProps({
  course: { type: Object, required: true },
})

const router = useRouter()

function goDetail() {
  router.push(`/course/${props.course.id}`)
}

function formatCount(n) {
  return n >= 10000 ? (n / 10000).toFixed(1) + '万' : n
}
</script>

<template>
  <div class="course-card" @click="goDetail">
    <div class="cover" :style="{ background: course.cover }">
      <span class="direction-tag">{{ course.direction }}</span>
      <span v-if="course.isFree" class="free-tag">免费</span>
    </div>
    <div class="body">
      <h3 class="title">{{ course.title }}</h3>
      <div class="meta">
        <span class="teacher">{{ course.teacher.name }}</span>
        <span class="difficulty" :class="course.difficulty">{{ course.difficulty }}</span>
      </div>
      <div class="stats">
        <span class="rating">
          <el-icon class="star"><StarFilled /></el-icon>
          {{ course.rating }}
        </span>
        <span class="students">{{ formatCount(course.studentCount) }} 人学习</span>
        <span class="price" :class="{ free: course.isFree }">
          {{ course.isFree ? '免费' : '¥' + course.price }}
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.course-card {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s, box-shadow 0.2s;
}
.course-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
}
.cover {
  height: 140px;
  position: relative;
  display: flex;
  align-items: flex-start;
  padding: 12px;
  color: #fff;
}
.direction-tag {
  background: rgba(255, 255, 255, 0.9);
  color: #303133;
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}
.free-tag {
  position: absolute;
  right: 12px;
  top: 12px;
  background: #67c23a;
  color: #fff;
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 12px;
}
.body {
  padding: 14px 16px 16px;
}
.title {
  font-size: 15px;
  color: #303133;
  margin: 0 0 10px;
  line-height: 1.4;
  height: 42px;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}
.meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}
.teacher {
  font-size: 13px;
  color: #909399;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.difficulty {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
}
.difficulty.入门 {
  background: #f0f9eb;
  color: #67c23a;
}
.difficulty.进阶 {
  background: #ecf5ff;
  color: #409eff;
}
.difficulty.高级 {
  background: #fdf6ec;
  color: #e6a23c;
}
.stats {
  display: flex;
  align-items: center;
  gap: 12px;
}
.rating {
  color: #f7ba2a;
  font-weight: 600;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 2px;
}
.star {
  font-size: 14px;
}
.students {
  font-size: 12px;
  color: #909399;
  flex: 1;
}
.price {
  font-size: 16px;
  font-weight: 700;
  color: #f56c6c;
}
.price.free {
  color: #67c23a;
  font-size: 13px;
}
</style>
