<template>
  <div class="app-container">
    <div class="landing-page" v-if="currentPage === 'landing'">
      <div class="hero-section">
        <div class="particles" id="particles"></div>
        <div class="hero-content">
          <h1 class="hero-title">旅游数据可视化分析平台</h1>
          <p class="hero-subtitle">基于大数据和机器学习的智能旅游推荐系统</p>
          <div class="hero-buttons">
            <el-button type="primary" size="large" @click="navigateTo('dashboard')" class="hero-btn">
              <el-icon><DataAnalysis /></el-icon>
              开始探索
            </el-button>
            <el-button size="large" @click="navigateTo('about')" class="hero-btn outline">
              <el-icon><InfoFilled /></el-icon>
              了解更多
            </el-button>
          </div>
        </div>
      </div>

      <div class="features-section">
        <el-row :gutter="40" class="feature-row">
          <el-col :span="8" v-for="(feature, index) in features" :key="index">
            <div class="feature-card" @mouseenter="feature.hover = true" @mouseleave="feature.hover = false">
              <div class="feature-icon" :style="{ background: feature.gradient }">
                <el-icon><component :is="feature.icon" /></el-icon>
              </div>
              <h3 class="feature-title">{{ feature.title }}</h3>
              <p class="feature-desc">{{ feature.desc }}</p>
            </div>
          </el-col>
        </el-row>
      </div>
    </div>

    <div class="dashboard-page" v-if="currentPage === 'dashboard'">
      <DataDashboard @back="navigateTo('landing')" />
    </div>

    <div class="about-page" v-if="currentPage === 'about'">
      <div class="about-content">
        <h2 class="about-title">关于平台</h2>
        <p class="about-text">
          本平台是一个基于 Hadoop 集群的实时旅游数据可视化分析系统，集成数据爬取、处理、可视化和机器学习推荐功能。
          通过大数据技术和机器学习算法，为用户提供智能化的旅游决策支持。
        </p>
        
        <div class="tech-stack">
          <h3 class="section-title">技术栈</h3>
          <div class="tech-grid">
            <div class="tech-item" v-for="tech in techStack" :key="tech.name">
              <div class="tech-icon">{{ tech.icon }}</div>
              <span class="tech-name">{{ tech.name }}</span>
            </div>
          </div>
        </div>

        <el-button type="primary" size="large" @click="navigateTo('landing')" class="back-btn">
          <el-icon><ArrowLeft /></el-icon>
          返回首页
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import DataDashboard from './components/DataDashboard.vue'
import { DataAnalysis, InfoFilled, ArrowLeft, Position, TrendCharts, ChatDotRound } from '@element-plus/icons-vue'

const currentPage = ref('landing')

const features = ref([
  {
    title: '数据采集',
    desc: '自动化爬取全球旅游数据，实时更新景点、酒店、价格信息',
    icon: Position,
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    hover: false
  },
  {
    title: '智能分析',
    desc: '基于 Spark 大数据平台，进行深度数据分析和趋势预测',
    icon: TrendCharts,
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    hover: false
  },
  {
    title: '精准推荐',
    desc: '机器学习算法分析用户偏好，提供个性化旅游建议',
    icon: ChatDotRound,
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    hover: false
  }
])

const techStack = ref([
  { name: 'Vue.js', icon: '🟢' },
  { name: 'FastAPI', icon: '⚡' },
  { name: 'PySpark', icon: '🔥' },
  { name: 'Scrapy', icon: '🕷️' },
  { name: 'ECharts', icon: '📊' },
  { name: 'Scikit-learn', icon: '🤖' }
])

const navigateTo = (page) => {
  currentPage.value = page
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const createParticles = () => {
  const container = document.getElementById('particles')
  if (!container) return
  
  for (let i = 0; i < 50; i++) {
    const particle = document.createElement('div')
    particle.className = 'particle'
    particle.style.left = Math.random() * 100 + '%'
    particle.style.top = Math.random() * 100 + '%'
    particle.style.animationDelay = Math.random() * 5 + 's'
    particle.style.animationDuration = (Math.random() * 10 + 10) + 's'
    container.appendChild(particle)
  }
}

import { onMounted } from 'vue'
onMounted(() => {
  createParticles()
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  background: #0a0e27;
  overflow-x: hidden;
}

.app-container {
  min-height: 100vh;
  background: #0a0e27;
}

.landing-page {
  min-height: 100vh;
}

.hero-section {
  position: relative;
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
  overflow: hidden;
}

.particles {
  position: absolute;
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  pointer-events: none;
}

.particle {
  position: absolute;
  width: 4px;
  height: 4px;
  background: rgba(255, 255, 255, 0.6);
  border-radius: 50%;
  animation: float linear infinite;
}

@keyframes float {
  0% {
    transform: translateY(0) translateX(0);
    opacity: 0;
  }
  10% {
    opacity: 1;
  }
  90% {
    opacity: 1;
  }
  100% {
    transform: translateY(-100vh) translateX(50px);
    opacity: 0;
  }
}

.hero-content {
  text-align: center;
  z-index: 10;
  padding: 0 20px;
}

.hero-title {
  font-size: 4rem;
  font-weight: 800;
  color: #fff;
  margin-bottom: 1.5rem;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  letter-spacing: -0.5px;
  line-height: 1.2;
}

.hero-subtitle {
  font-size: 1.5rem;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 3rem;
  font-weight: 300;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
}

.hero-buttons {
  display: flex;
  gap: 1.5rem;
  justify-content: center;
  flex-wrap: wrap;
}

.hero-btn {
  padding: 1rem 2.5rem;
  font-size: 1.1rem;
  border-radius: 50px;
  font-weight: 600;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.hero-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
}

.hero-btn.outline {
  background: transparent;
  border: 2px solid rgba(255, 255, 255, 0.5);
  color: #fff;
}

.hero-btn.outline:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: #fff;
}

.features-section {
  padding: 100px 5%;
  background: #0a0e27;
}

.feature-row {
  max-width: 1400px;
  margin: 0 auto;
}

.feature-card {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  border-radius: 20px;
  padding: 40px 30px;
  text-align: center;
  transition: all 0.4s ease;
  border: 1px solid rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
}

.feature-card:hover {
  transform: translateY(-10px);
  border-color: rgba(255, 255, 255, 0.2);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
}

.feature-icon {
  width: 80px;
  height: 80px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 25px;
  font-size: 40px;
  color: #fff;
  transition: transform 0.3s ease;
}

.feature-card:hover .feature-icon {
  transform: scale(1.1) rotate(5deg);
}

.feature-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #fff;
  margin-bottom: 15px;
}

.feature-desc {
  font-size: 1rem;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.6;
}

.about-page {
  min-height: 100vh;
  padding: 100px 5%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.about-content {
  max-width: 800px;
  width: 100%;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 30px;
  padding: 60px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.about-title {
  font-size: 2.5rem;
  font-weight: 800;
  color: #0a0e27;
  margin-bottom: 2rem;
  text-align: center;
}

.about-text {
  font-size: 1.1rem;
  color: #4a5568;
  line-height: 1.8;
  margin-bottom: 3rem;
  text-align: justify;
}

.section-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: #0a0e27;
  margin-bottom: 2rem;
  text-align: center;
}

.tech-stack {
  margin-bottom: 3rem;
}

.tech-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 20px;
}

.tech-item {
  background: #f7fafc;
  border-radius: 15px;
  padding: 20px;
  text-align: center;
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.tech-item:hover {
  border-color: #667eea;
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.2);
}

.tech-icon {
  font-size: 2rem;
  margin-bottom: 10px;
}

.tech-name {
  display: block;
  font-size: 0.95rem;
  font-weight: 600;
  color: #2d3748;
}

.back-btn {
  width: 100%;
  padding: 1rem;
  font-size: 1.1rem;
  border-radius: 50px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.back-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-subtitle {
    font-size: 1.2rem;
  }
  
  .hero-buttons {
    flex-direction: column;
    align-items: center;
  }
  
  .feature-row {
    flex-direction: column;
  }
  
  .feature-card {
    margin-bottom: 20px;
  }
  
  .about-content {
    padding: 30px;
  }
  
  .about-title {
    font-size: 2rem;
  }
}
</style>
