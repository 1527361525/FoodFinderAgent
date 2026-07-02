<template>
  <div class="result-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <a-button class="back-button" size="large" @click="goBack">
        ← 返回首页
      </a-button>
      <a-space size="middle">
        <a-button v-if="!editMode" @click="toggleEditMode" type="default">
          ✏️ 编辑计划
        </a-button>
        <a-button v-else @click="saveChanges" type="primary">
          💾 保存修改
        </a-button>
        <a-button v-if="editMode" @click="cancelEdit" type="default">
          ❌ 取消编辑
        </a-button>

        <!-- 导出按钮 -->
        <a-dropdown v-if="!editMode">
          <template #overlay>
            <a-menu>
              <a-menu-item key="image" @click="exportAsImage">
                📷 导出为图片
              </a-menu-item>
              <a-menu-item key="pdf" @click="exportAsPDF">
                📄 导出为PDF
              </a-menu-item>
            </a-menu>
          </template>
          <a-button type="default">
            📥 导出计划 <DownOutlined />
          </a-button>
        </a-dropdown>
      </a-space>
    </div>

    <div v-if="foodPlan" class="content-wrapper">
      <!-- 侧边导航 -->
      <div class="side-nav">
        <a-affix :offset-top="80">
          <a-menu mode="inline" :selected-keys="[activeSection]" @click="scrollToSection">
            <a-menu-item key="overview">
              <span>🍜 探店概览</span>
            </a-menu-item>
            <a-menu-item key="budget">
              <span>💰 预算明细</span>
            </a-menu-item>
            <a-sub-menu key="days" title="📅 每日探店">
              <a-menu-item v-for="(day, index) in foodPlan.days" :key="`day-${index}`">
                第{{ day.day_index + 1 }}天
              </a-menu-item>
            </a-sub-menu>
            <a-menu-item key="weather" v-if="foodPlan.weather_info && foodPlan.weather_info.length > 0">
              <span>🌤️ 用餐天气</span>
            </a-menu-item>
          </a-menu>
        </a-affix>
      </div>

      <!-- 主内容区 -->
      <div class="main-content">
        <!-- 探店概览 -->
        <a-card id="overview" :title="`🍜 ${foodPlan.location}探店计划`" :bordered="false" class="overview-card">
          <div class="overview-content">
            <div class="overview-grid">
              <div class="info-item">
                <span class="info-label">📅 日期:</span>
                <span class="info-value">{{ foodPlan.start_date }} 至 {{ foodPlan.end_date }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">⏰ 用餐时段:</span>
                <div class="tag-group">
                  <a-tag v-for="mp in foodPlan.meal_periods" :key="mp" color="orange">{{ mp }}</a-tag>
                </div>
              </div>
              <div class="info-item">
                <span class="info-label">🌶️ 口味偏好:</span>
                <div class="tag-group">
                  <a-tag v-for="tp in foodPlan.taste_preferences" :key="tp" color="volcano">{{ tp }}</a-tag>
                </div>
              </div>
            </div>
            <div class="overview-suggestion">
              <span class="info-label">💡 总体建议:</span>
              <p class="suggestion-text">{{ foodPlan.overall_suggestions }}</p>
            </div>
          </div>
        </a-card>

        <!-- 预算明细 -->
        <a-card id="budget" title="💰 预算明细" :bordered="false" class="budget-card">
          <div class="budget-content">
            <div class="budget-note">💰 以下为各餐厅预估人均消费（仅供参考）</div>
            <a-list
              :data-source="allRestaurants"
              :grid="{ gutter: 16, column: 2 }"
            >
              <template #renderItem="{ item }">
                <a-list-item>
                  <div class="budget-restaurant-item">
                    <span class="budget-r-name">{{ item.name }}</span>
                    <span class="budget-r-cost" v-if="item.estimated_cost">{{ item.estimated_cost }}</span>
                    <span class="budget-r-cost" v-else>暂无报价</span>
                  </div>
                </a-list-item>
              </template>
            </a-list>
          </div>
        </a-card>

        <!-- 每日探店 -->
        <a-card title="📅 每日探店" :bordered="false" class="days-card">
          <a-collapse v-model:activeKey="activeDays" accordion>
            <a-collapse-panel
              v-for="(day, index) in foodPlan.days"
              :key="index"
              :id="`day-${index}`"
            >
              <template #header>
                <div class="day-header">
                  <span class="day-title">第{{ day.day_index + 1 }}天</span>
                  <span class="day-date">{{ day.date }}</span>
                </div>
              </template>

              <!-- 当日概述 -->
              <div class="day-info">
                <span class="label">📝 当日概述:</span>
                <span class="value">{{ day.description }}</span>
              </div>

              <!-- 餐厅列表 - 按用餐时段分组 -->
              <div class="meal-period-groups">
                <div v-for="period in getDayMealPeriods(day)" :key="period">
                  <a-divider orientation="left">
                    <span class="meal-period-label">{{ getPeriodIcon(period) }} {{ period }}</span>
                  </a-divider>

                  <a-list
                    :data-source="getPeriodRestaurants(day, period)"
                    :grid="{ gutter: 16, column: 2 }"
                  >
                    <template #renderItem="{ item, index: rIndex }">
                      <a-list-item>
                        <a-card size="small" class="restaurant-card">
                          <!-- 编辑模式下的操作按钮 -->
                          <template #extra v-if="editMode">
                            <a-space>
                              <a-button
                                size="small"
                                @click="moveRestaurant(day.day_index, item, 'up')"
                                :disabled="isFirstInDay(day, item)"
                              >
                                ↑
                              </a-button>
                              <a-button
                                size="small"
                                @click="moveRestaurant(day.day_index, item, 'down')"
                                :disabled="isLastInDay(day, item)"
                              >
                                ↓
                              </a-button>
                              <a-button
                                size="small"
                                danger
                                @click="deleteRestaurant(day.day_index, item)"
                              >
                                🗑️
                              </a-button>
                            </a-space>
                          </template>

                          <!-- 餐厅图片 -->
                          <div class="restaurant-image-wrapper">
                            <img
                              :src="getRestaurantImage(item.name, rIndex)"
                              :alt="item.name"
                              class="restaurant-image"
                              @error="handleImageError"
                            />
                            <div class="restaurant-badge">
                              <span class="badge-taste">{{ item.taste_tag }}</span>
                            </div>
                            <div class="period-badge">{{ getPeriodIcon(item.meal_period) }} {{ item.meal_period }}</div>
                          </div>

                          <div class="restaurant-title">{{ item.name }}</div>

                          <!-- 编辑模式下可编辑的字段 -->
                          <div v-if="editMode">
                            <p><strong>地址:</strong></p>
                            <a-input v-model:value="item.address" size="small" style="margin-bottom: 8px" />
                            <p><strong>描述:</strong></p>
                            <a-textarea v-model:value="item.description" :rows="2" size="small" style="margin-bottom: 8px" />
                          </div>

                          <!-- 查看模式 -->
                          <div v-else>
                            <p class="restaurant-info">📍 {{ item.address }}</p>
                            <p class="restaurant-info" v-if="item.rating">⭐ {{ item.rating }}分</p>
                            <p class="restaurant-desc">{{ item.description }}</p>
                          </div>

                          <div class="restaurant-footer" v-if="item.estimated_cost">
                            <span class="cost-tag">💰 {{ item.estimated_cost }}/人</span>
                          </div>
                        </a-card>
                      </a-list-item>
                    </template>
                  </a-list>
                </div>
              </div>
            </a-collapse-panel>
          </a-collapse>
        </a-card>

        <!-- 天气信息 -->
        <a-card id="weather" v-if="foodPlan.weather_info && foodPlan.weather_info.length > 0" title="🌤️ 用餐天气参考" :bordered="false" class="weather-section-card">
          <a-list
            :data-source="foodPlan.weather_info"
            :grid="{ gutter: 16, column: 3 }"
          >
            <template #renderItem="{ item }">
              <a-list-item>
                <a-card size="small" class="weather-card">
                  <div class="weather-date">{{ item.date }}</div>
                  <div class="weather-info-row">
                    <span class="weather-icon">☀️</span>
                    <div>
                      <div class="weather-label">白天</div>
                      <div class="weather-value">{{ item.day_weather }} {{ item.day_temp }}°C</div>
                    </div>
                  </div>
                  <div class="weather-info-row">
                    <span class="weather-icon">🌙</span>
                    <div>
                      <div class="weather-label">夜间</div>
                      <div class="weather-value">{{ item.night_weather }} {{ item.night_temp }}°C</div>
                    </div>
                  </div>
                  <div class="weather-wind">
                    💨 {{ item.wind_direction }} {{ item.wind_power }}
                  </div>
                </a-card>
              </a-list-item>
            </template>
          </a-list>
        </a-card>
      </div>
    </div>

    <a-empty v-else description="没有找到探店计划数据">
      <template #image>
        <div style="font-size: 80px;">🍜</div>
      </template>
      <template #description>
        <span style="color: #999;">暂无探店计划数据,请先生成计划</span>
      </template>
      <a-button type="primary" @click="goBack">返回首页创建计划</a-button>
    </a-empty>

    <!-- 回到顶部按钮 -->
    <a-back-top :visibility-height="300">
      <div class="back-top-button">
        ↑
      </div>
    </a-back-top>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { DownOutlined } from '@ant-design/icons-vue'
import html2canvas from 'html2canvas'
import jsPDF from 'jspdf'
import type { FoodPlan, Restaurant, DayFoodPlan } from '@/types'

const router = useRouter()
const foodPlan = ref<FoodPlan | null>(null)
const editMode = ref(false)
const originalPlan = ref<FoodPlan | null>(null)
const restaurantPhotos = ref<Record<string, string>>({})
const activeSection = ref('overview')
const activeDays = ref<number[]>([0])

onMounted(async () => {
  const data = sessionStorage.getItem('foodPlan')
  if (data) {
    foodPlan.value = JSON.parse(data)
    await loadRestaurantPhotos()
  }
})

const goBack = () => {
  router.push('/')
}

// 计算所有餐厅列表（用于预算明细）
const allRestaurants = computed(() => {
  if (!foodPlan.value) return []
  const all: Array<Restaurant & { dayIndex: number }> = []
  foodPlan.value.days.forEach((day, di) => {
    day.restaurants.forEach(r => {
      all.push({ ...r, dayIndex: di } as any)
    })
  })
  return all
})

// 获取某天的不重复用餐时段
const getDayMealPeriods = (day: DayFoodPlan): string[] => {
  const periods = new Set<string>()
  day.restaurants.forEach(r => periods.add(r.meal_period))
  return Array.from(periods)
}

// 获取某天某个用餐时段的餐厅列表
const getPeriodRestaurants = (day: DayFoodPlan, period: string): Restaurant[] => {
  return day.restaurants.filter(r => r.meal_period === period)
}

// 获取时段图标
const getPeriodIcon = (period: string): string => {
  const icons: Record<string, string> = {
    '早餐': '🌅',
    '午餐': '☀️',
    '下午茶': '🫖',
    '晚餐': '🌙',
    '夜宵': '🌃'
  }
  return icons[period] || '🍽️'
}

// 判断是否是某天第一个/最后一个餐厅
const isFirstInDay = (day: DayFoodPlan, restaurant: Restaurant): boolean => {
  return day.restaurants.indexOf(restaurant) === 0
}
const isLastInDay = (day: DayFoodPlan, restaurant: Restaurant): boolean => {
  return day.restaurants.indexOf(restaurant) === day.restaurants.length - 1
}

const scrollToSection = ({ key }: { key: string }) => {
  activeSection.value = key
  const element = document.getElementById(key)
  if (element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

const toggleEditMode = () => {
  editMode.value = true
  originalPlan.value = JSON.parse(JSON.stringify(foodPlan.value))
  message.info('进入编辑模式')
}

const saveChanges = () => {
  editMode.value = false
  if (foodPlan.value) {
    sessionStorage.setItem('foodPlan', JSON.stringify(foodPlan.value))
  }
  message.success('修改已保存')
}

const cancelEdit = () => {
  if (originalPlan.value) {
    foodPlan.value = JSON.parse(JSON.stringify(originalPlan.value))
  }
  editMode.value = false
  message.info('已取消编辑')
}

const deleteRestaurant = (dayIndex: number, restaurant: Restaurant) => {
  if (!foodPlan.value) return
  const day = foodPlan.value.days[dayIndex]
  const idx = day.restaurants.indexOf(restaurant)
  if (idx === -1) return
  if (day.restaurants.length <= 1) {
    message.warning('每天至少需要保留一家餐厅')
    return
  }
  day.restaurants.splice(idx, 1)
  message.success('餐厅已删除')
}

const moveRestaurant = (dayIndex: number, restaurant: Restaurant, direction: 'up' | 'down') => {
  if (!foodPlan.value) return
  const day = foodPlan.value.days[dayIndex]
  const currentIndex = day.restaurants.indexOf(restaurant)
  if (currentIndex === -1) return
  const newIndex = direction === 'up' ? currentIndex - 1 : currentIndex + 1
  if (newIndex < 0 || newIndex >= day.restaurants.length) return
  const temp = day.restaurants[currentIndex]
  day.restaurants[currentIndex] = day.restaurants[newIndex]
  day.restaurants[newIndex] = temp
}

const loadRestaurantPhotos = async () => {
  if (!foodPlan.value) return
  const promises: Promise<void>[] = []
  foodPlan.value.days.forEach(day => {
    day.restaurants.forEach(restaurant => {
      const promise = fetch(`http://localhost:8000/api/poi/photo?name=${encodeURIComponent(restaurant.name)}`)
        .then(res => res.json())
        .then(data => {
          if (data.success && data.data.photo_url) {
            restaurantPhotos.value[restaurant.name] = data.data.photo_url
          }
        })
        .catch(err => {
          console.error(`获取${restaurant.name}图片失败:`, err)
        })
      promises.push(promise)
    })
  })
  await Promise.all(promises)
}

const getRestaurantImage = (name: string, index: number): string => {
  if (restaurantPhotos.value[name]) {
    return restaurantPhotos.value[name]
  }
  const colors = [
    { start: '#ee5a24', end: '#f79f1f' },
    { start: '#e74c3c', end: '#e67e22' },
    { start: '#f39c12', end: '#e74c3c' },
    { start: '#d35400', end: '#f39c12' },
    { start: '#c0392b', end: '#e67e22' }
  ]
  const colorIndex = index % colors.length
  const { start, end } = colors[colorIndex]
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300">
    <defs>
      <linearGradient id="grad${index}" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:${start};stop-opacity:1" />
        <stop offset="100%" style="stop-color:${end};stop-opacity:1" />
      </linearGradient>
    </defs>
    <rect width="400" height="300" fill="url(#grad${index})"/>
    <text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" font-family="sans-serif" font-size="22" font-weight="bold" fill="white">${name}</text>
  </svg>`
  return `data:image/svg+xml;base64,${btoa(unescape(encodeURIComponent(svg)))}`
}

const handleImageError = (event: Event) => {
  const img = event.target as HTMLImageElement
  img.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="400" height="300"%3E%3Crect width="400" height="300" fill="%23f0f0f0"/%3E%3Ctext x="50%25" y="50%25" dominant-baseline="middle" text-anchor="middle" font-family="sans-serif" font-size="18" fill="%23999"%3E图片加载失败%3C/text%3E%3C/svg%3E'
}

const exportAsImage = async () => {
  try {
    message.loading({ content: '正在生成图片...', key: 'export', duration: 0 })
    const element = document.querySelector('.main-content') as HTMLElement
    if (!element) throw new Error('未找到内容元素')

    const exportContainer = document.createElement('div')
    exportContainer.style.width = element.offsetWidth + 'px'
    exportContainer.style.backgroundColor = '#f5f7fa'
    exportContainer.style.padding = '20px'
    exportContainer.innerHTML = element.innerHTML

    const cards = exportContainer.querySelectorAll('.ant-card')
    cards.forEach((card) => {
      const cardEl = card as HTMLElement
      cardEl.className = ''
      cardEl.style.setProperty('background-color', '#ffffff')
      cardEl.style.setProperty('border-radius', '12px')
      cardEl.style.setProperty('box-shadow', '0 4px 12px rgba(0, 0, 0, 0.1)')
      cardEl.style.setProperty('margin-bottom', '20px')
      cardEl.style.setProperty('overflow', 'hidden')
    })

    const cardHeads = exportContainer.querySelectorAll('.ant-card-head')
    cardHeads.forEach((head) => {
      const headEl = head as HTMLElement
      headEl.style.setProperty('background-color', '#ee5a24')
      headEl.style.setProperty('color', '#ffffff')
      headEl.style.setProperty('padding', '16px 24px')
      headEl.style.setProperty('font-size', '18px')
      headEl.style.setProperty('font-weight', '600')
    })

    const cardBodies = exportContainer.querySelectorAll('.ant-card-body')
    cardBodies.forEach((body) => {
      const bodyEl = body as HTMLElement
      bodyEl.style.setProperty('background-color', '#ffffff')
      bodyEl.style.setProperty('padding', '24px')
    })

    const weatherCards = exportContainer.querySelectorAll('.weather-card')
    weatherCards.forEach((card) => {
      (card as HTMLElement).style.setProperty('background-color', '#fff3e0')
    })

    exportContainer.style.position = 'absolute'
    exportContainer.style.left = '-9999px'
    document.body.appendChild(exportContainer)

    const canvas = await html2canvas(exportContainer, {
      backgroundColor: '#f5f7fa',
      scale: 2,
      logging: false,
      useCORS: true,
      allowTaint: true
    })

    document.body.removeChild(exportContainer)

    const link = document.createElement('a')
    link.download = `探店计划_${foodPlan.value?.location}_${new Date().getTime()}.png`
    link.href = canvas.toDataURL('image/png')
    link.click()

    message.success({ content: '图片导出成功!', key: 'export' })
  } catch (error: any) {
    console.error('导出图片失败:', error)
    message.error({ content: `导出图片失败: ${error.message}`, key: 'export' })
  }
}

const exportAsPDF = async () => {
  try {
    message.loading({ content: '正在生成PDF...', key: 'export', duration: 0 })
    const element = document.querySelector('.main-content') as HTMLElement
    if (!element) throw new Error('未找到内容元素')

    const exportContainer = document.createElement('div')
    exportContainer.style.width = element.offsetWidth + 'px'
    exportContainer.style.backgroundColor = '#f5f7fa'
    exportContainer.style.padding = '20px'
    exportContainer.innerHTML = element.innerHTML

    const cards = exportContainer.querySelectorAll('.ant-card')
    cards.forEach((card) => {
      const cardEl = card as HTMLElement
      cardEl.className = ''
      cardEl.style.setProperty('background-color', '#ffffff')
      cardEl.style.setProperty('border-radius', '12px')
      cardEl.style.setProperty('box-shadow', '0 4px 12px rgba(0, 0, 0, 0.1)')
      cardEl.style.setProperty('margin-bottom', '20px')
      cardEl.style.setProperty('overflow', 'hidden')
    })

    const cardHeads = exportContainer.querySelectorAll('.ant-card-head')
    cardHeads.forEach((head) => {
      const headEl = head as HTMLElement
      headEl.style.setProperty('background-color', '#ee5a24')
      headEl.style.setProperty('color', '#ffffff')
      headEl.style.setProperty('padding', '16px 24px')
      headEl.style.setProperty('font-size', '18px')
      headEl.style.setProperty('font-weight', '600')
    })

    const cardBodies = exportContainer.querySelectorAll('.ant-card-body')
    cardBodies.forEach((body) => {
      const bodyEl = body as HTMLElement
      bodyEl.style.setProperty('background-color', '#ffffff')
      bodyEl.style.setProperty('padding', '24px')
    })

    const weatherCards = exportContainer.querySelectorAll('.weather-card')
    weatherCards.forEach((card) => {
      (card as HTMLElement).style.setProperty('background-color', '#fff3e0')
    })

    exportContainer.style.position = 'absolute'
    exportContainer.style.left = '-9999px'
    document.body.appendChild(exportContainer)

    const canvas = await html2canvas(exportContainer, {
      backgroundColor: '#f5f7fa',
      scale: 2,
      logging: false,
      useCORS: true,
      allowTaint: true
    })

    document.body.removeChild(exportContainer)

    const imgData = canvas.toDataURL('image/png')
    const pdf = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' })

    const imgWidth = 210
    const imgHeight = (canvas.height * imgWidth) / canvas.width

    let heightLeft = imgHeight
    let position = 0

    pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight)
    heightLeft -= 297

    while (heightLeft > 0) {
      position = heightLeft - imgHeight
      pdf.addPage()
      pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight)
      heightLeft -= 297
    }

    pdf.save(`探店计划_${foodPlan.value?.location}_${new Date().getTime()}.pdf`)
    message.success({ content: 'PDF导出成功!', key: 'export' })
  } catch (error: any) {
    console.error('导出PDF失败:', error)
    message.error({ content: `导出PDF失败: ${error.message}`, key: 'export' })
  }
}
</script>

<style scoped>
.result-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 40px 20px;
}

.page-header {
  max-width: 1200px;
  margin: 0 auto 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  animation: fadeInDown 0.6s ease-out;
}

.back-button {
  border-radius: 8px;
  font-weight: 500;
}

.content-wrapper {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  gap: 24px;
}

.side-nav {
  width: 240px;
  flex-shrink: 0;
}

.side-nav :deep(.ant-menu) {
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  background: white;
}

.side-nav :deep(.ant-menu-item) {
  margin: 4px 8px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.side-nav :deep(.ant-menu-item-selected) {
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 100%);
  color: white;
}

.side-nav :deep(.ant-menu-item:hover) {
  background: rgba(238, 90, 36, 0.1);
}

.main-content {
  flex: 1;
  min-width: 0;
}

/* 探店概览 */
.overview-card {
  margin-bottom: 20px;
}

.overview-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.overview-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 200px;
}

.info-label {
  font-size: 14px;
  font-weight: 600;
  color: #666;
}

.info-value {
  font-size: 15px;
  color: #333;
}

.tag-group {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.overview-suggestion {
  padding: 16px;
  background: #fef9f4;
  border-radius: 8px;
  border-left: 3px solid #ee5a24;
}

.suggestion-text {
  margin: 8px 0 0 0;
  color: #333;
  line-height: 1.7;
}

/* 预算明细 */
.budget-card {
  margin-bottom: 20px;
}

.budget-note {
  margin-bottom: 16px;
  padding: 10px 16px;
  background: #fff3e0;
  border-radius: 8px;
  color: #e65100;
  font-size: 14px;
}

.budget-restaurant-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: #fef9f4;
  border-radius: 8px;
  border: 1px solid #f0e0cc;
}

.budget-r-name {
  font-weight: 500;
  color: #333;
}

.budget-r-cost {
  color: #ee5a24;
  font-weight: 600;
  font-size: 15px;
}

/* 每日探店 */
.days-card {
  margin-bottom: 20px;
}

.day-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.day-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.day-date {
  font-size: 14px;
  color: #999;
}

.day-info {
  margin-bottom: 20px;
  padding: 16px;
  background: #fef9f4;
  border-radius: 8px;
  border-left: 3px solid #ee5a24;
}

.day-info .label {
  font-weight: 600;
  color: #666;
  margin-right: 8px;
}

.day-info .value {
  color: #333;
}

.meal-period-label {
  font-size: 16px;
  font-weight: 600;
}

/* 餐厅卡片 */
.restaurant-card {
  transition: all 0.3s ease;
  border: 1px solid #f0e0cc !important;
}

.restaurant-card:hover {
  box-shadow: 0 4px 16px rgba(238, 90, 36, 0.15);
  transform: translateY(-2px);
}

.restaurant-image-wrapper {
  position: relative;
  margin-bottom: 12px;
  border-radius: 8px;
  overflow: hidden;
}

.restaurant-image {
  width: 100%;
  height: 200px;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.restaurant-image-wrapper:hover .restaurant-image {
  transform: scale(1.05);
}

.restaurant-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 100%);
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.period-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  background: rgba(255, 255, 255, 0.9);
  color: #333;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.restaurant-title {
  font-size: 17px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.restaurant-info {
  color: #666;
  font-size: 13px;
  margin-bottom: 4px;
}

.restaurant-desc {
  color: #555;
  font-size: 14px;
  line-height: 1.6;
  margin-top: 8px;
}

.restaurant-footer {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
}

.cost-tag {
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 100%);
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 600;
}

/* 天气卡片 */
.weather-section-card {
  margin-bottom: 20px;
}

.weather-card {
  background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
  border: none !important;
  transition: all 0.3s ease;
}

.weather-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
}

.weather-date {
  font-size: 16px;
  font-weight: bold;
  color: #e65100;
  margin-bottom: 12px;
  text-align: center;
}

.weather-info-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.weather-icon {
  font-size: 24px;
}

.weather-label {
  font-size: 12px;
  color: #666;
}

.weather-value {
  font-size: 16px;
  font-weight: 600;
  color: #e65100;
}

.weather-wind {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid rgba(230, 81, 0, 0.2);
  text-align: center;
  color: #e65100;
  font-size: 14px;
}

/* 回到顶部 */
.back-top-button {
  width: 50px;
  height: 50px;
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 100%);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: bold;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  cursor: pointer;
  transition: all 0.3s ease;
}

.back-top-button:hover {
  transform: scale(1.1);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.4);
}

/* 全局卡片样式 */
:deep(.ant-card) {
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  animation: fadeInUp 0.6s ease-out;
}

:deep(.ant-card:hover) {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

:deep(.ant-card-head) {
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 100%);
  color: white !important;
  border-radius: 12px 12px 0 0;
  font-weight: 600;
}

:deep(.ant-card-head-title) {
  color: white !important;
  font-size: 18px;
}

/* Collapse */
:deep(.ant-collapse) {
  border: none;
  background: transparent;
}

:deep(.ant-collapse-item) {
  margin-bottom: 16px;
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  overflow: hidden;
}

:deep(.ant-collapse-header) {
  background: linear-gradient(135deg, #f5f7fa 0%, #ffffff 100%);
  padding: 16px 20px !important;
  font-weight: 600;
}

:deep(.ant-collapse-content) {
  border-top: 1px solid #e8e8e8;
}

:deep(.ant-collapse-content-box) {
  padding: 20px;
}

/* 动画 */
@keyframes fadeInDown {
  from { opacity: 0; transform: translateY(-20px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 响应式 */
@media (max-width: 768px) {
  .result-container { padding: 20px 10px; }
  .page-header { flex-direction: column; gap: 16px; }
  .content-wrapper { flex-direction: column; }
  .side-nav { width: 100%; }
  .overview-grid { flex-direction: column; }
}
</style>
