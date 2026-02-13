<template>
  <div class="dashboard-container">
    <el-button 
      type="primary" 
      @click="$emit('back')" 
      class="back-button"
      size="large"
    >
      <el-icon><ArrowLeft /></el-icon>
      返回首页
    </el-button>

    <div class="dashboard-header">
      <h1 class="dashboard-title">数据概览</h1>
      <p class="dashboard-subtitle">实时旅游数据分析与可视化</p>
    </div>

    <div class="stats-section">
      <div 
        class="stat-card" 
        v-for="stat in stats" 
        :key="stat.title"
        :style="{ '--gradient': stat.gradient }"
      >
        <div class="stat-bg">
          <div class="stat-circle" :style="{ background: stat.color }">
            <el-icon class="stat-icon-large"><component :is="stat.icon" /></el-icon>
          </div>
        </div>
        <div class="stat-info">
          <h3 class="stat-label">{{ stat.title }}</h3>
          <div class="stat-number">{{ stat.value }}</div>
          <div class="stat-change" :class="stat.trend > 0 ? 'positive' : 'negative'">
            <el-icon><ArrowUp v-if="stat.trend > 0" /><ArrowDown v-else /></el-icon>
            <span>{{ Math.abs(stat.trend) }}%</span>
          </div>
        </div>
      </div>
    </div>

    <div class="charts-section">
      <div class="chart-card">
        <div class="chart-header">
          <h3>价格趋势分析</h3>
          <el-tag type="info">近7天</el-tag>
        </div>
        <div ref="priceChart" class="chart-container"></div>
      </div>

      <div class="chart-card">
        <div class="chart-header">
          <h3>热门景点排行</h3>
          <el-tag type="success">TOP 5</el-tag>
        </div>
        <div ref="rankingChart" class="chart-container"></div>
      </div>
    </div>

    <div class="charts-section">
      <div class="chart-card full-width">
        <div class="chart-header">
          <h3>景点类型分布</h3>
          <el-tag type="warning">实时更新</el-tag>
        </div>
        <div ref="distributionChart" class="chart-container"></div>
      </div>
    </div>

    <div class="recommendations-section">
      <div class="rec-header">
        <h3>智能旅游建议</h3>
        <el-button type="primary" :icon="Refresh" circle @click="fetchRecommendations" />
      </div>
      
      <div class="rec-cards" v-loading="loadingRecommendations">
        <div 
          class="rec-card" 
          v-for="(item, index) in recommendations" 
          :key="index"
          :style="{ '--delay': index * 0.1 + 's' }"
        >
          <div class="rec-card-header">
            <h4 class="rec-title">{{ item.attraction_name }}</h4>
            <el-tag :type="item.confidence > 0.8 ? 'success' : 'warning'" size="large">
              {{ (item.confidence * 100).toFixed(0) }}%
            </el-tag>
          </div>
          <p class="rec-location">{{ item.location }}</p>
          <p class="rec-reason">{{ item.reason }}</p>
          <div class="rec-footer">
            <span class="rec-cost">{{ item.estimated_cost }}</span>
            <el-tag type="info" size="small">{{ item.created_at.split('T')[0] }}</el-tag>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { Location, Money, Star, User, ArrowUp, ArrowDown, Refresh } from '@element-plus/icons-vue'

const emit = defineEmits(['back'])

const stats = ref([
  { 
    title: '总景点数', 
    value: '1,234', 
    trend: 5.2, 
    color: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    icon: Location 
  },
  { 
    title: '平均价格', 
    value: '¥285', 
    trend: -2.1, 
    color: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    icon: Money 
  },
  { 
    title: '平均评分', 
    value: '4.6', 
    trend: 1.8, 
    color: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    icon: Star 
  },
  { 
    title: '活跃用户', 
    value: '8,560', 
    trend: 8.5, 
    color: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    icon: User 
  }
])

const priceChart = ref(null)
const rankingChart = ref(null)
const distributionChart = ref(null)

let priceChartInstance = null
let rankingChartInstance = null
let distributionChartInstance = null

const loadingRecommendations = ref(false)
const recommendations = ref([])

const initPriceChart = () => {
  priceChartInstance = echarts.init(priceChart.value)
  
  priceChartInstance.setOption({
    tooltip: { 
      trigger: 'axis',
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      textStyle: { color: '#fff' }
    },
    legend: { 
      data: ['平均价格', '最低价格', '最高价格'],
      textStyle: { color: '#fff' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['2/7', '2/8', '2/9', '2/10', '2/11', '2/12', '2/13'],
      axisLine: { lineStyle: { color: 'rgba(255, 255, 255, 0.3)' } },
      axisLabel: { color: 'rgba(255, 255, 255, 0.8)' }
    },
    yAxis: { 
      type: 'value', 
      name: '价格 (元)',
      nameTextStyle: { color: 'rgba(255, 255, 255, 0.8)' },
      splitLine: { lineStyle: { color: 'rgba(255, 255, 255, 0.1)' } },
      axisLabel: { color: 'rgba(255, 255, 255, 0.8)' }
    },
    series: [
      { 
        name: '平均价格', 
        type: 'line', 
        data: [268, 272, 285, 280, 275, 288, 285], 
        smooth: true,
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(102, 126, 234, 0.3)' },
              { offset: 1, color: 'rgba(102, 126, 234, 0)' }
            ]
          }
        },
        lineStyle: { color: '#667eea', width: 3 },
        itemStyle: { color: '#667eea' }
      },
      { 
        name: '最低价格', 
        type: 'line', 
        data: [115, 120, 128, 122, 118, 125, 120], 
        smooth: true,
        lineStyle: { color: '#4facfe', width: 2 },
        itemStyle: { color: '#4facfe' }
      },
      { 
        name: '最高价格', 
        type: 'line', 
        data: [860, 880, 895, 885, 870, 890, 890], 
        smooth: true,
        lineStyle: { color: '#f093fb', width: 2 },
        itemStyle: { color: '#f093fb' }
      }
    ]
  })
}

const initRankingChart = () => {
  rankingChartInstance = echarts.init(rankingChart.value)
  
  rankingChartInstance.setOption({
    tooltip: { 
      trigger: 'axis', 
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      textStyle: { color: '#fff' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: { 
      type: 'value',
      splitLine: { lineStyle: { color: 'rgba(255, 255, 255, 0.1)' } },
      axisLabel: { color: 'rgba(255, 255, 255, 0.8)' }
    },
    yAxis: {
      type: 'category',
      data: ['黄山', '西湖', '兵马俑', '故宫博物院', '长城'].reverse(),
      axisLine: { lineStyle: { color: 'rgba(255, 255, 255, 0.3)' } },
      axisLabel: { color: 'rgba(255, 255, 255, 0.8)' }
    },
    series: [{
      type: 'bar',
      data: [92, 85, 78, 72, 68].reverse(),
      barWidth: '60%',
      itemStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: '#667eea' },
            { offset: 1, color: '#764ba2' }
          ]
        },
        borderRadius: [0, 8, 8, 0]
      }
    }]
  })
}

const initDistributionChart = () => {
  distributionChartInstance = echarts.init(distributionChart.value)
  
  distributionChartInstance.setOption({
    tooltip: { 
      trigger: 'item',
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      textStyle: { color: '#fff' }
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      textStyle: { color: 'rgba(255, 255, 255, 0.8)' }
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: '#0a0e27',
        borderWidth: 2
      },
      label: {
        show: true,
        color: 'rgba(255, 255, 255, 0.8)',
        formatter: '{b}\n{d}%'
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 18,
          fontWeight: 'bold'
        },
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(255, 255, 255, 0.5)'
        }
      },
      data: [
        { value: 35, name: '历史古迹', itemStyle: { color: '#667eea' } },
        { value: 25, name: '自然风光', itemStyle: { color: '#4facfe' } },
        { value: 20, name: '博物馆', itemStyle: { color: '#43e97b' } },
        { value: 15, name: '主题公园', itemStyle: { color: '#f093fb' } },
        { value: 5, name: '其他', itemStyle: { color: '#f5576c' } }
      ]
    }]
  })
}

const fetchRecommendations = async () => {
  loadingRecommendations.value = true
  try {
    const response = await fetch('http://localhost:8000/api/recommendations?limit=6')
    const data = await response.json()
    recommendations.value = data
  } catch (error) {
    console.error('Failed to fetch recommendations:', error)
    loadingRecommendations.value = false
  } finally {
    loadingRecommendations.value = false
  }
}

const fetchStatistics = async () => {
  try {
    const response = await fetch('http://localhost:8000/api/statistics')
    const data = await response.json()
    
    // 更新统计数据
    stats.value[0].value = data.total_attractions.toString()
    stats.value[1].value = data.avg_price
    stats.value[2].value = data.avg_rating.toString()
    stats.value[3].value = data.active_users
    
  } catch (error) {
    console.error('Failed to fetch statistics:', error)
  }
}

const fetchTrends = async () => {
  try {
    const response = await fetch('http://localhost:8000/api/trends?days=7')
    const data = await response.json()
    
    if (priceChartInstance) {
      priceChartInstance.setOption({
        xAxis: {
          data: data.map(d => d.date.split('-').slice(1).join('/'))
        },
        series: [
          { 
            name: '平均价格', 
            type: 'line', 
            data: data.map(d => d.avg_price),
            areaStyle: {
              color: {
                type: 'linear',
                x: 0, y: 0, x2: 0, y2: 1,
                colorStops: [
                  { offset: 0, color: 'rgba(102, 126, 234, 0.3)' },
                  { offset: 1, color: 'rgba(102, 126, 234, 0)' }
                ]
              }
            }
          },
          { name: '最低价格', type: 'line', data: data.map(d => d.min_price) },
          { name: '最高价格', type: 'line', data: data.map(d => d.max_price) }
        ]
      })
    }
  } catch (error) {
    console.error('Failed to fetch trends:', error)
  }
}

const fetchRankings = async () => {
  try {
    const response = await fetch('http://localhost:8000/api/rankings?limit=5')
    const data = await response.json()
    
    if (rankingChartInstance) {
      rankingChartInstance.setOption({
        yAxis: {
          data: data.map(d => d.name).reverse()
        },
        series: [{
          data: data.map(d => d.popularity_score).reverse()
        }]
      })
    }
  } catch (error) {
    console.error('Failed to fetch rankings:', error)
  }
}

const fetchCategories = async () => {
  try {
    const response = await fetch('http://localhost:8000/api/categories')
    const data = await response.json()
    
    if (distributionChartInstance) {
      distributionChartInstance.setOption({
        series: [{
          data: data.map(d => ({ value: d.value, name: d.name }))
        }]
      })
    }
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  }
}

const handleResize = () => {
  priceChartInstance?.resize()
  rankingChartInstance?.resize()
  distributionChartInstance?.resize()
}

onMounted(() => {
  initPriceChart()
  initRankingChart()
  initDistributionChart()
  
  // 获取真实数据
  fetchStatistics()
  fetchRecommendations()
  fetchTrends()
  fetchRankings()
  fetchCategories()
  
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  priceChartInstance?.dispose()
  rankingChartInstance?.dispose()
  distributionChartInstance?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.dashboard-container {
  min-height: 100vh;
  background: #0a0e27;
  padding: 40px 5%;
}

.back-button {
  position: fixed;
  top: 30px;
  left: 30px;
  z-index: 1000;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 50px;
  padding: 12px 24px;
  font-weight: 600;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.back-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
}

.dashboard-header {
  text-align: center;
  margin-bottom: 50px;
}

.dashboard-title {
  font-size: 3rem;
  font-weight: 800;
  color: #fff;
  margin-bottom: 15px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.dashboard-subtitle {
  font-size: 1.2rem;
  color: rgba(255, 255, 255, 0.6);
  font-weight: 300;
}

.stats-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 25px;
  margin-bottom: 50px;
}

.stat-card {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
  border-radius: 20px;
  padding: 30px;
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.4s ease;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: var(--gradient);
}

.stat-card:hover {
  transform: translateY(-5px);
  border-color: rgba(255, 255, 255, 0.2);
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.3);
}

.stat-bg {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.stat-circle {
  width: 70px;
  height: 70px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
}

.stat-icon-large {
  font-size: 32px;
  color: #fff;
}

.stat-label {
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.6);
  font-weight: 500;
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.stat-number {
  font-size: 2.5rem;
  font-weight: 800;
  color: #fff;
  margin-bottom: 12px;
  line-height: 1;
}

.stat-change {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.95rem;
  font-weight: 600;
  padding: 5px 12px;
  border-radius: 20px;
}

.stat-change.positive {
  color: #43e97b;
  background: rgba(67, 233, 123, 0.1);
}

.stat-change.negative {
  color: #f5576c;
  background: rgba(245, 87, 108, 0.1);
}

.charts-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 25px;
  margin-bottom: 50px;
}

.chart-card {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  border-radius: 20px;
  padding: 30px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.4s ease;
}

.chart-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.3);
}

.chart-card.full-width {
  grid-column: 1 / -1;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

.chart-header h3 {
  font-size: 1.3rem;
  font-weight: 700;
  color: #fff;
  margin: 0;
}

.chart-container {
  width: 100%;
  height: 400px;
}

.recommendations-section {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  border-radius: 20px;
  padding: 40px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.rec-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.rec-header h3 {
  font-size: 1.5rem;
  font-weight: 700;
  color: #fff;
  margin: 0;
}

.rec-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 25px;
}

.rec-card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 16px;
  padding: 25px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.4s ease;
  animation: slideIn 0.6s ease backwards;
  animation-delay: var(--delay);
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.rec-card:hover {
  transform: translateY(-5px) scale(1.02);
  background: rgba(255, 255, 255, 0.08);
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.3);
  border-color: rgba(102, 126, 234, 0.3);
}

.rec-card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.rec-title {
  font-size: 1.3rem;
  font-weight: 700;
  color: #fff;
  margin: 0;
  flex: 1;
}

.rec-location {
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.95rem;
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 5px;
}

.rec-location::before {
  content: '📍';
}

.rec-reason {
  color: rgba(255, 255, 255, 0.8);
  line-height: 1.6;
  margin-bottom: 20px;
  font-size: 0.95rem;
}

.rec-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 15px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.rec-cost {
  font-size: 1.1rem;
  font-weight: 700;
  color: #43e97b;
}

@media (max-width: 1200px) {
  .charts-section {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-container {
    padding: 20px 5%;
  }
  
  .back-button {
    top: 15px;
    left: 15px;
    padding: 10px 20px;
    font-size: 0.9rem;
  }
  
  .dashboard-title {
    font-size: 2rem;
    margin-top: 60px;
  }
  
  .dashboard-subtitle {
    font-size: 1rem;
  }
  
  .stats-section {
    grid-template-columns: 1fr;
  }
  
  .rec-cards {
    grid-template-columns: 1fr;
  }
}
</style>
