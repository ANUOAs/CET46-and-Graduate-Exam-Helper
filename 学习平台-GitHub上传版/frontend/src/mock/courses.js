// 课程 mock 数据（前端演示用，后续对接后端接口）
export const courses = [
  {
    id: 1,
    title: '考研数学 · 高等数学全程班',
    direction: '考研',
    category: '考研数学',
    difficulty: '进阶',
    isFree: false,
    price: 299,
    cover: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    teacher: { name: '李永华', title: '考研数学名师', school: '清华大学' },
    rating: 4.9,
    ratingCount: 2314,
    studentCount: 128600,
    publishTime: '2026-09-12',
    tags: ['高数', '全程班', '真题讲解'],
    intro:
      '覆盖高等数学全部考点，从基础概念到综合题型系统讲解，配套 30 年真题精讲与押题预测，适合基础薄弱、想冲高分的考研学子。',
    chapters: [
      {
        title: '第一章 函数与极限',
        lessons: [
          { title: '函数的概念与性质', duration: '45:12', isFree: true },
          { title: '极限的定义与计算', duration: '52:30', isFree: true },
          { title: '无穷小与等价代换', duration: '38:20', isFree: false },
        ],
      },
      {
        title: '第二章 导数与微分',
        lessons: [
          { title: '导数定义与求导法则', duration: '48:05', isFree: false },
          { title: '高阶导数与微分', duration: '40:18', isFree: false },
        ],
      },
      {
        title: '第三章 定积分',
        lessons: [
          { title: '定积分的概念与性质', duration: '55:40', isFree: false },
          { title: '换元积分法与分部积分', duration: '46:22', isFree: false },
        ],
      },
    ],
    comments: [
      {
        user: '上岸的鱼',
        rating: 5,
        content: '李老师讲得太清楚了，高数从零基础到现在能独立刷题，强烈推荐！',
        time: '2026-11-10',
        likes: 128,
        replies: [
          { user: '追梦人', content: '同感，配套真题讲解很到位', time: '2026-11-11' },
          { user: '李永华', content: '谢谢支持，坚持刷题一定上岸！', time: '2026-11-12' },
        ],
      },
      {
        user: '考研钉子户',
        rating: 4,
        content: '内容很扎实，就是课时有点长，需要耐心跟。',
        time: '2026-11-02',
        likes: 45,
        replies: [],
      },
      {
        user: '小张同学',
        rating: 5,
        content: '真题讲解部分值回票价，考点覆盖很全。',
        time: '2026-10-28',
        likes: 67,
        replies: [],
      },
    ],
  },
  {
    id: 2,
    title: '考研数学 · 线性代数零基础入门',
    direction: '考研',
    category: '考研数学',
    difficulty: '入门',
    isFree: true,
    price: 0,
    cover: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    teacher: { name: '王建国', title: '线性代数讲师', school: '浙江大学' },
    rating: 4.6,
    ratingCount: 892,
    studentCount: 56200,
    publishTime: '2026-08-30',
    tags: ['线代', '零基础', '免费'],
    intro:
      '为零基础同学打造的线代入门课，从行列式、矩阵到特征值，用通俗易懂的方式讲透核心概念，免费开放。',
    chapters: [
      {
        title: '第一章 行列式',
        lessons: [
          { title: '二阶与三阶行列式', duration: '32:10', isFree: true },
          { title: 'n 阶行列式的性质', duration: '41:25', isFree: true },
        ],
      },
      {
        title: '第二章 矩阵',
        lessons: [
          { title: '矩阵运算', duration: '36:50', isFree: true },
          { title: '逆矩阵与伴随矩阵', duration: '44:15', isFree: true },
        ],
      },
    ],
    comments: [
      {
        user: '小白',
        rating: 5,
        content: '免费课质量还这么高，线代终于入门了。',
        time: '2026-11-08',
        likes: 56,
        replies: [],
      },
      {
        user: '努力ing',
        rating: 4,
        content: '讲得不错，就是例子可以再多一点。',
        time: '2026-10-30',
        likes: 12,
        replies: [],
      },
    ],
  },
  {
    id: 3,
    title: '考研英语 · 阅读理解精讲',
    direction: '考研',
    category: '考研英语',
    difficulty: '进阶',
    isFree: false,
    price: 199,
    cover: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    teacher: { name: '刘雅婷', title: '考研英语名师', school: '北京外国语大学' },
    rating: 4.8,
    ratingCount: 1680,
    studentCount: 89000,
    publishTime: '2026-09-05',
    tags: ['阅读', '解题技巧', '长难句'],
    intro:
      '精讲考研英语阅读理解命题规律，传授定位、同义替换、干扰项排除等解题技巧，配合近十年真题逐题解析。',
    chapters: [
      {
        title: '第一章 阅读方法论',
        lessons: [
          { title: '考研阅读命题规律', duration: '40:00', isFree: true },
          { title: '定位与同义替换技巧', duration: '47:30', isFree: false },
        ],
      },
      {
        title: '第二章 真题精讲',
        lessons: [
          { title: '2018 年真题 Text1-Text2', duration: '58:20', isFree: false },
          { title: '2019 年真题 Text1-Text2', duration: '56:45', isFree: false },
        ],
      },
    ],
    comments: [
      {
        user: '英语渣',
        rating: 5,
        content: '技巧很实用，正确率明显提高了！',
        time: '2026-11-12',
        likes: 98,
        replies: [],
      },
      {
        user: '二战考生',
        rating: 5,
        content: '定位法真的绝，长难句分析也到位。',
        time: '2026-11-01',
        likes: 73,
        replies: [],
      },
    ],
  },
  {
    id: 4,
    title: '考研英语 · 词汇 5500 速记',
    direction: '考研',
    category: '考研英语',
    difficulty: '入门',
    isFree: true,
    price: 0,
    cover: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    teacher: { name: '陈晓雯', title: '词汇记忆讲师', school: '上海外国语大学' },
    rating: 4.5,
    ratingCount: 640,
    studentCount: 41500,
    publishTime: '2026-07-20',
    tags: ['词汇', '记忆法', '免费'],
    intro:
      '用词根词缀 + 联想记忆法快速攻克考研核心 5500 词，每天 30 分钟高效背词，配套例句与自测。',
    chapters: [
      {
        title: '第一章 高频词根',
        lessons: [
          { title: '词根记忆法入门', duration: '25:10', isFree: true },
          { title: '高频词根串讲（一）', duration: '33:40', isFree: true },
        ],
      },
      {
        title: '第二章 核心词汇',
        lessons: [
          { title: '核心词汇 1-500', duration: '45:00', isFree: true },
          { title: '核心词汇 501-1000', duration: '45:20', isFree: true },
        ],
      },
    ],
    comments: [
      {
        user: '背单词的人',
        rating: 4,
        content: '词根法确实好记，坚持中。',
        time: '2026-11-05',
        likes: 30,
        replies: [],
      },
    ],
  },
  {
    id: 5,
    title: '考研政治 · 全程精讲',
    direction: '考研',
    category: '考研政治',
    difficulty: '进阶',
    isFree: false,
    price: 259,
    cover: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
    teacher: { name: '张思远', title: '考研政治名师', school: '中国人民大学' },
    rating: 4.7,
    ratingCount: 1420,
    studentCount: 76000,
    publishTime: '2026-09-01',
    tags: ['政治', '全程班', '时政'],
    intro:
      '马原、毛中特、史纲、思修四大板块系统精讲，结合最新时政热点，冲刺阶段配肖四肖八逐题解析。',
    chapters: [
      {
        title: '第一章 马克思主义基本原理',
        lessons: [
          { title: '哲学基本问题', duration: '50:00', isFree: true },
          { title: '唯物辩证法', duration: '55:30', isFree: false },
        ],
      },
      {
        title: '第二章 毛中特',
        lessons: [
          { title: '毛泽东思想', duration: '48:10', isFree: false },
          { title: '中国特色社会主义', duration: '52:40', isFree: false },
        ],
      },
    ],
    comments: [
      {
        user: '文科生',
        rating: 5,
        content: '框架梳理得很清晰，冲刺班押题也准。',
        time: '2026-11-09',
        likes: 85,
        replies: [],
      },
    ],
  },
  {
    id: 6,
    title: '计算机考研 408 真题精讲',
    direction: '考研',
    category: '考研专业课',
    difficulty: '高级',
    isFree: false,
    price: 399,
    cover: 'linear-gradient(135deg, #30cfd0 0%, #330867 100%)',
    teacher: { name: '赵启铭', title: '计算机考研辅导专家', school: '华中科技大学' },
    rating: 4.9,
    ratingCount: 986,
    studentCount: 32000,
    publishTime: '2026-10-10',
    tags: ['408', '计算机', '真题'],
    intro:
      '数据结构、计算机组成原理、操作系统、计算机网络四大科目真题逐题精讲，梳理高频考点与易错点。',
    chapters: [
      {
        title: '第一章 数据结构',
        lessons: [
          { title: '线性表与栈队列', duration: '60:00', isFree: true },
          { title: '树与图', duration: '65:30', isFree: false },
        ],
      },
      {
        title: '第二章 操作系统',
        lessons: [
          { title: '进程与线程', duration: '55:20', isFree: false },
          { title: '内存管理', duration: '58:40', isFree: false },
        ],
      },
    ],
    comments: [
      {
        user: '代码搬运工',
        rating: 5,
        content: '408 太难了，赵老师讲得通透，重点突出。',
        time: '2026-11-14',
        likes: 110,
        replies: [],
      },
    ],
  },
  {
    id: 7,
    title: '大学英语四级 · 全程班',
    direction: '四六级',
    category: '四级',
    difficulty: '入门',
    isFree: false,
    price: 129,
    cover: 'linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%)',
    teacher: { name: '林佳音', title: '四级辅导名师', school: '南京大学' },
    rating: 4.7,
    ratingCount: 2050,
    studentCount: 112000,
    publishTime: '2026-09-20',
    tags: ['四级', '全程班', '备考'],
    intro:
      '听力、阅读、写作、翻译四大题型全覆盖，零基础到过级一站式备考，配套真题模考与考前冲刺。',
    chapters: [
      {
        title: '第一章 听力',
        lessons: [
          { title: '四级听力题型解读', duration: '42:00', isFree: true },
          { title: '新闻听力技巧', duration: '45:30', isFree: false },
        ],
      },
      {
        title: '第二章 写作',
        lessons: [
          { title: '四级作文模板', duration: '38:20', isFree: false },
          { title: '翻译提分技巧', duration: '40:10', isFree: false },
        ],
      },
    ],
    comments: [
      {
        user: '过级人',
        rating: 5,
        content: '跟着全程班一次过了，听力技巧很管用。',
        time: '2026-11-11',
        likes: 156,
        replies: [
          { user: '大一新生', content: '希望我也能一次过！', time: '2026-11-12' },
        ],
      },
      {
        user: '二战四级',
        rating: 4,
        content: '模板很好用，就是得自己多练。',
        time: '2026-10-25',
        likes: 34,
        replies: [],
      },
    ],
  },
  {
    id: 8,
    title: '大学英语四级 · 听力专项突破',
    direction: '四六级',
    category: '四级',
    difficulty: '进阶',
    isFree: true,
    price: 0,
    cover: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
    teacher: { name: '周雨桐', title: '听力专项讲师', school: '复旦大学' },
    rating: 4.4,
    ratingCount: 520,
    studentCount: 28900,
    publishTime: '2026-08-15',
    tags: ['听力', '专项', '免费'],
    intro:
      '针对四级听力薄弱项专项突破，从词汇辨音、连读弱读到篇章听力，免费提供精听训练法。',
    chapters: [
      {
        title: '第一章 辨音基础',
        lessons: [
          { title: '连读与弱读', duration: '30:00', isFree: true },
          { title: '高频场景词汇', duration: '35:40', isFree: true },
        ],
      },
    ],
    comments: [
      {
        user: '听力困难户',
        rating: 4,
        content: '精听方法很有效，坚持了一周就有感觉了。',
        time: '2026-11-03',
        likes: 28,
        replies: [],
      },
    ],
  },
  {
    id: 9,
    title: '大学英语六级 · 全程班',
    direction: '四六级',
    category: '六级',
    difficulty: '进阶',
    isFree: false,
    price: 159,
    cover: 'linear-gradient(135deg, #5ee7df 0%, #b490ca 100%)',
    teacher: { name: '郑雅琴', title: '六级辅导名师', school: '上海交通大学' },
    rating: 4.6,
    ratingCount: 1180,
    studentCount: 54000,
    publishTime: '2026-09-18',
    tags: ['六级', '全程班', '冲刺'],
    intro:
      '六级难度提升明显，本课重点突破听力长对话、深度阅读与翻译，冲刺高分，配套模考系统。',
    chapters: [
      {
        title: '第一章 深度阅读',
        lessons: [
          { title: '仔细阅读解题思路', duration: '48:00', isFree: true },
          { title: '长难句精讲', duration: '50:30', isFree: false },
        ],
      },
    ],
    comments: [
      {
        user: '六级冲分',
        rating: 5,
        content: '阅读提分明显，老师讲得很细。',
        time: '2026-11-06',
        likes: 62,
        replies: [],
      },
    ],
  },
  {
    id: 10,
    title: '大学英语六级 · 翻译写作冲刺',
    direction: '四六级',
    category: '六级',
    difficulty: '高级',
    isFree: true,
    price: 0,
    cover: 'linear-gradient(135deg, #fdcbf1 0%, #e6dee9 100%)',
    teacher: { name: '吴文博', title: '写作翻译讲师', school: '武汉大学' },
    rating: 4.3,
    ratingCount: 380,
    studentCount: 17600,
    publishTime: '2026-07-28',
    tags: ['翻译', '写作', '免费'],
    intro:
      '六级翻译写作考前冲刺，积累高级句型与热点话题表达，免费提供范文与模板批改。',
    chapters: [
      {
        title: '第一章 翻译',
        lessons: [
          { title: '文化类翻译热点', duration: '40:00', isFree: true },
          { title: '经济类翻译热点', duration: '42:10', isFree: true },
        ],
      },
    ],
    comments: [
      {
        user: '写作小白',
        rating: 4,
        content: '模板实用，翻译热点总结得不错。',
        time: '2026-10-20',
        likes: 19,
        replies: [],
      },
    ],
  },
]

// 技术方向 / 难度 / 免费筛选选项
export const directions = ['考研', '四六级']
export const difficultyLevels = ['入门', '进阶', '高级']

// 根据 id 获取课程详情
export function getCourseById(id) {
  return courses.find((c) => c.id === Number(id))
}
