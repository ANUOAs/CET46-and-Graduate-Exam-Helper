// 后端课程数据 -> 前端展示数据
const GRADIENTS = [
  'linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%)',
  'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
  'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
  'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
  'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
]

function formatDuration(seconds = 0) {
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

function parseOutline(text) {
  if (!text) return []
  try {
    const value = JSON.parse(text)
    return Array.isArray(value) ? value : []
  } catch {
    return []
  }
}

function materialsToChapters(materials = []) {
  if (!materials.length) return []
  return [
    {
      title: '课程资源',
      lessons: materials.map((item) => ({
        title: item.title,
        duration: formatDuration(item.duration),
        isFree: true,
        fileUrl: item.file_url,
        fileType: item.file_type,
        materialId: item.id,
      })),
    },
  ]
}

function mergeChapters(outline, materials = []) {
  if (!outline.length) return materialsToChapters(materials)
  let cursor = 0
  return outline.map((chapter) => ({
    title: chapter.title,
    lessons: (chapter.lessons || []).map((lesson) => {
      const matched =
        materials.find((item) => item.title === lesson.title) || materials[cursor++]
      return {
        ...lesson,
        isFree: true,
        fileUrl: matched?.file_url,
        fileType: matched?.file_type,
        materialId: matched?.id,
      }
    }),
  }))
}

export function adaptCourse(raw) {
  const chapters = mergeChapters(parseOutline(raw.outline), raw.materials || [])
  return {
    id: raw.id,
    title: raw.title,
    direction: raw.category?.name || '其他',
    difficulty: '入门',
    isFree: raw.free_type === 'free',
    price: 0,
    cover: raw.cover ? `url(${raw.cover})` : GRADIENTS[raw.id % GRADIENTS.length],
    teacher: {
      name: raw.teacher_name || '未知讲师',
      title: '课程讲师',
      school: '—',
    },
    rating: raw.avg_rating || 0,
    ratingCount: raw.rating_count || 0,
    studentCount: raw.student_count || 0,
    publishTime: (raw.created_at || '').slice(0, 10),
    tags: [raw.category?.name || '课程'],
    intro: raw.description || '暂无课程简介',
    chapters,
    materials: raw.materials || [],
    comments: [],
    categoryId: raw.category_id,
    freeType: raw.free_type,
    status: raw.status || 'online',
  }
}

export function adaptComment(raw) {
  return {
    id: raw.id,
    user_id: raw.user_id,
    user: `用户${raw.user_id}`,
    rating: 0,
    content: raw.content,
    time: (raw.created_at || '').slice(0, 10),
    likes: raw.like_count || 0,
    replies: (raw.replies || []).map(adaptComment),
  }
}
