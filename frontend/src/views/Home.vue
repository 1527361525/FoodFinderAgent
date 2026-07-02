<template>
  <div class="home-container">
    <!-- 背景装饰 -->
    <div class="bg-decoration">
      <div class="circle circle-1"></div>
      <div class="circle circle-2"></div>
      <div class="circle circle-3"></div>
    </div>

    <!-- 页面标题 -->
    <div class="page-header">
      <div class="icon-wrapper">
        <span class="icon">🍜</span>
      </div>
      <h1 class="page-title">美食探店助手</h1>
      <p class="page-subtitle">基于AI的个性化美食探店规划，让每一次觅食都充满惊喜</p>
    </div>

    <a-card class="form-card" :bordered="false">
      <a-form
        :model="formData"
        layout="vertical"
        @finish="handleSubmit"
      >
        <!-- 第一步：探店地点与日期 -->
        <div class="form-section">
          <div class="section-header">
            <span class="section-icon">🍽️</span>
            <span class="section-title">探店信息</span>
          </div>

          <a-row :gutter="24">
            <a-col :span="8">
              <a-form-item name="location" :rules="[{ required: true, message: '请输入探店地点' }]">
                <template #label>
                  <span class="form-label">探店地点</span>
                </template>
                <a-input
                  v-model:value="formData.location"
                  placeholder="例如：成都春熙路"
                  size="large"
                  class="custom-input"
                >
                  <template #prefix>
                    <span style="color: #ee5a24;">📍</span>
                  </template>
                </a-input>
              </a-form-item>
            </a-col>
            <a-col :span="6">
              <a-form-item name="start_date" :rules="[{ required: true, message: '请选择开始日期' }]">
                <template #label>
                  <span class="form-label">开始日期</span>
                </template>
                <a-date-picker
                  v-model:value="formData.start_date"
                  style="width: 100%"
                  size="large"
                  class="custom-input"
                  placeholder="选择日期"
                />
              </a-form-item>
            </a-col>
            <a-col :span="6">
              <a-form-item name="end_date" :rules="[{ required: true, message: '请选择结束日期' }]">
                <template #label>
                  <span class="form-label">结束日期</span>
                </template>
                <a-date-picker
                  v-model:value="formData.end_date"
                  style="width: 100%"
                  size="large"
                  class="custom-input"
                  placeholder="选择日期"
                />
              </a-form-item>
            </a-col>
            <a-col :span="4">
              <a-form-item>
                <template #label>
                  <span class="form-label">探店天数</span>
                </template>
                <div class="days-display-compact">
                  <span class="days-value">{{ formData.explore_days }}</span>
                  <span class="days-unit">天</span>
                </div>
              </a-form-item>
            </a-col>
          </a-row>
        </div>

        <!-- 第二步：用餐时段 -->
        <div class="form-section">
          <div class="section-header">
            <span class="section-icon">⏰</span>
            <span class="section-title">用餐时段</span>
          </div>
          <a-form-item name="meal_period">
            <div class="preference-tags">
              <a-checkbox-group v-model:value="formData.meal_period" class="custom-checkbox-group">
                <a-checkbox value="早餐" class="preference-tag">🌅 早餐</a-checkbox>
                <a-checkbox value="午餐" class="preference-tag">☀️ 午餐</a-checkbox>
                <a-checkbox value="下午茶" class="preference-tag">🫖 下午茶</a-checkbox>
                <a-checkbox value="晚餐" class="preference-tag">🌙 晚餐</a-checkbox>
                <a-checkbox value="夜宵" class="preference-tag">🌃 夜宵</a-checkbox>
              </a-checkbox-group>
            </div>
          </a-form-item>
        </div>

        <!-- 第三步：口味偏好 -->
        <div class="form-section">
          <div class="section-header">
            <span class="section-icon">🌶️</span>
            <span class="section-title">口味偏好</span>
          </div>
          <a-form-item name="taste_preferences">
            <div class="preference-tags">
              <a-checkbox-group v-model:value="formData.taste_preferences" class="custom-checkbox-group">
                <a-checkbox value="川菜" class="preference-tag">🌶️ 川菜</a-checkbox>
                <a-checkbox value="粤菜" class="preference-tag">🥟 粤菜</a-checkbox>
                <a-checkbox value="湘菜" class="preference-tag">🔥 湘菜</a-checkbox>
                <a-checkbox value="日料" class="preference-tag">🍣 日料</a-checkbox>
                <a-checkbox value="韩料" class="preference-tag">🥩 韩料</a-checkbox>
                <a-checkbox value="烧烤" class="preference-tag">🍖 烧烤</a-checkbox>
                <a-checkbox value="火锅" class="preference-tag">🫕 火锅</a-checkbox>
                <a-checkbox value="甜品" class="preference-tag">🍰 甜品</a-checkbox>
                <a-checkbox value="小吃" class="preference-tag">🍢 小吃</a-checkbox>
                <a-checkbox value="西餐" class="preference-tag">🥩 西餐</a-checkbox>
                <a-checkbox value="东南亚" class="preference-tag">🍜 东南亚</a-checkbox>
                <a-checkbox value="海鲜" class="preference-tag">🦞 海鲜</a-checkbox>
                <a-checkbox value="素食" class="preference-tag">🥬 素食</a-checkbox>
                <a-checkbox value="其他" class="preference-tag">🍽️ 其他</a-checkbox>
              </a-checkbox-group>
            </div>
          </a-form-item>
        </div>

        <!-- 第四步：预算与额外要求 -->
        <div class="form-section">
          <div class="section-header">
            <span class="section-icon">💰</span>
            <span class="section-title">预算与要求</span>
          </div>

          <a-row :gutter="24">
            <a-col :span="8">
              <a-form-item name="budget_per_person">
                <template #label>
                  <span class="form-label">人均预算（元）</span>
                </template>
                <a-input-number
                  v-model:value="formData.budget_per_person"
                  placeholder="不限"
                  :min="10"
                  :max="9999"
                  size="large"
                  class="custom-input"
                  style="width: 100%"
                >
                  <template #prefix>
                    <span style="color: #ee5a24;">¥</span>
                  </template>
                </a-input-number>
              </a-form-item>
            </a-col>
            <a-col :span="16">
              <a-form-item name="free_text_input">
                <template #label>
                  <span class="form-label">额外要求</span>
                </template>
                <a-textarea
                  v-model:value="formData.free_text_input"
                  placeholder="请输入您的额外要求，例如：想去本地人常去的老店、需要包间、对海鲜过敏等..."
                  :rows="2"
                  size="large"
                  class="custom-textarea"
                />
              </a-form-item>
            </a-col>
          </a-row>
        </div>

        <!-- 提交按钮 -->
        <a-form-item>
          <a-button
            type="primary"
            html-type="submit"
            :loading="loading"
            size="large"
            block
            class="submit-button"
          >
            <template v-if="!loading">
              <span class="button-icon">🍜</span>
              <span>开始生成探店计划</span>
            </template>
            <template v-else>
              <span>正在生成中...</span>
            </template>
          </a-button>
        </a-form-item>

        <!-- 加载进度条 -->
        <a-form-item v-if="loading">
          <div class="loading-container">
            <a-progress
              :percent="loadingProgress"
              status="active"
              :stroke-color="{
                '0%': '#ee5a24',
                '100%': '#f7c948',
              }"
              :stroke-width="10"
            />
            <p class="loading-status">
              {{ loadingStatus }}
            </p>
          </div>
        </a-form-item>
      </a-form>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { planFoodExploration } from '@/services/api'
import type { FoodFormData } from '@/types'
import type { Dayjs } from 'dayjs'

const router = useRouter()
const loading = ref(false)
const loadingProgress = ref(0)
const loadingStatus = ref('')

const formData = reactive<FoodFormData & { start_date: Dayjs | null; end_date: Dayjs | null }>({
  location: '',
  start_date: null,
  end_date: null,
  explore_days: 1,
  meal_period: ['午餐', '晚餐'],
  taste_preferences: [],
  budget_per_person: undefined,
  free_text_input: ''
})

// 监听日期变化，自动计算探店天数
watch([() => formData.start_date, () => formData.end_date], ([start, end]) => {
  if (start && end) {
    const days = end.diff(start, 'day') + 1
    if (days > 0 && days <= 7) {
      formData.explore_days = days
    } else if (days > 7) {
      message.warning('探店天数不能超过7天')
      formData.end_date = null
    } else {
      message.warning('结束日期不能早于开始日期')
      formData.end_date = null
    }
  }
})

const handleSubmit = async () => {
  if (!formData.start_date || !formData.end_date) {
    message.error('请选择日期')
    return
  }

  if (!formData.meal_period || formData.meal_period.length === 0) {
    message.error('请至少选择一个用餐时段')
    return
  }

  loading.value = true
  loadingProgress.value = 0
  loadingStatus.value = '正在初始化...'

  // 模拟进度更新
  const progressInterval = setInterval(() => {
    if (loadingProgress.value < 85) {
      if (loadingProgress.value < 50) {
        loadingProgress.value += 3
        if (loadingProgress.value <= 25) {
          loadingStatus.value = '🔍 餐厅搜索专家正在搜索餐厅...'
        } else {
          loadingStatus.value = '🌤️ 天气查询专家正在获取天气...'
        }
      } else {
        loadingProgress.value += 0.5
        loadingStatus.value = '🤖 总规划师正在综合信息生成探店计划...（预计还需1-3分钟）'
      }
    }
  }, 500)

  try {
    const requestData: FoodFormData = {
      location: formData.location,
      start_date: formData.start_date.format('YYYY-MM-DD'),
      end_date: formData.end_date.format('YYYY-MM-DD'),
      explore_days: formData.explore_days,
      meal_period: formData.meal_period,
      taste_preferences: formData.taste_preferences,
      budget_per_person: formData.budget_per_person,
      free_text_input: formData.free_text_input
    }

    const response = await planFoodExploration(requestData)

    clearInterval(progressInterval)
    loadingProgress.value = 100
    loadingStatus.value = '✅ 完成!'

    if (response.success && response.data) {
      // 保存到sessionStorage
      sessionStorage.setItem('foodPlan', JSON.stringify(response.data))

      message.success('探店计划生成成功!')

      setTimeout(() => {
        router.push('/result')
      }, 500)
    } else {
      message.error(response.message || '生成失败')
    }
  } catch (error: any) {
    clearInterval(progressInterval)
    message.error(error.message || '生成探店计划失败,请稍后重试')
  } finally {
    setTimeout(() => {
      loading.value = false
      loadingProgress.value = 0
      loadingStatus.value = ''
    }, 1000)
  }
}
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 50%, #f7c948 100%);
  padding: 60px 20px;
  position: relative;
  overflow: hidden;
}

/* 背景装饰 */
.bg-decoration {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  overflow: hidden;
}

.circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  animation: float 20s infinite ease-in-out;
}

.circle-1 {
  width: 300px;
  height: 300px;
  top: -100px;
  left: -100px;
  animation-delay: 0s;
}

.circle-2 {
  width: 200px;
  height: 200px;
  top: 50%;
  right: -50px;
  animation-delay: 5s;
}

.circle-3 {
  width: 150px;
  height: 150px;
  bottom: -50px;
  left: 30%;
  animation-delay: 10s;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-30px) rotate(180deg);
  }
}

/* 页面标题 */
.page-header {
  text-align: center;
  margin-bottom: 50px;
  animation: fadeInDown 0.8s ease-out;
  position: relative;
  z-index: 1;
}

.icon-wrapper {
  margin-bottom: 20px;
}

.icon {
  font-size: 80px;
  display: inline-block;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-20px);
  }
}

.page-title {
  font-size: 56px;
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 16px;
  text-shadow: 3px 3px 6px rgba(0, 0, 0, 0.3);
  letter-spacing: 2px;
}

.page-subtitle {
  font-size: 20px;
  color: rgba(255, 255, 255, 0.95);
  margin: 0;
  font-weight: 300;
}

/* 表单卡片 */
.form-card {
  max-width: 1400px;
  margin: 0 auto;
  border-radius: 24px;
  box-shadow: 0 30px 80px rgba(0, 0, 0, 0.4);
  animation: fadeInUp 0.8s ease-out;
  position: relative;
  z-index: 1;
  backdrop-filter: blur(10px);
  background: rgba(255, 255, 255, 0.98) !important;
}

/* 表单分区 */
.form-section {
  margin-bottom: 32px;
  padding: 24px;
  background: linear-gradient(135deg, #fef9f4 0%, #ffffff 100%);
  border-radius: 16px;
  border: 1px solid #f0e0cc;
  transition: all 0.3s ease;
}

.form-section:hover {
  box-shadow: 0 8px 24px rgba(238, 90, 36, 0.12);
  transform: translateY(-2px);
}

.section-header {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 2px solid #ee5a24;
}

.section-icon {
  font-size: 24px;
  margin-right: 12px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

/* 表单标签 */
.form-label {
  font-size: 15px;
  font-weight: 500;
  color: #555;
}

/* 自定义输入框 */
.custom-input :deep(.ant-input),
.custom-input :deep(.ant-picker),
.custom-input :deep(.ant-input-number) {
  border-radius: 12px;
  border: 2px solid #e8e8e8;
  transition: all 0.3s ease;
}

.custom-input :deep(.ant-input:hover),
.custom-input :deep(.ant-picker:hover),
.custom-input :deep(.ant-input-number:hover) {
  border-color: #ee5a24;
}

.custom-input :deep(.ant-input:focus),
.custom-input :deep(.ant-picker-focused),
.custom-input :deep(.ant-input-number-focused) {
  border-color: #ee5a24;
  box-shadow: 0 0 0 3px rgba(238, 90, 36, 0.1);
}

/* 天数显示 - 紧凑版 */
.days-display-compact {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 40px;
  padding: 8px 16px;
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 100%);
  border-radius: 12px;
  color: white;
}

.days-display-compact .days-value {
  font-size: 24px;
  font-weight: 700;
  margin-right: 4px;
}

.days-display-compact .days-unit {
  font-size: 14px;
}

/* 偏好标签 */
.preference-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.custom-checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  width: 100%;
}

.preference-tag :deep(.ant-checkbox-wrapper) {
  margin: 0 !important;
  padding: 8px 16px;
  border: 2px solid #e8e8e8;
  border-radius: 20px;
  transition: all 0.3s ease;
  background: white;
  font-size: 14px;
}

.preference-tag :deep(.ant-checkbox-wrapper:hover) {
  border-color: #ee5a24;
  background: #fef9f4;
}

.preference-tag :deep(.ant-checkbox-wrapper-checked) {
  border-color: #ee5a24;
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 100%);
  color: white;
}

/* 自定义文本域 */
.custom-textarea :deep(.ant-input) {
  border-radius: 12px;
  border: 2px solid #e8e8e8;
  transition: all 0.3s ease;
}

.custom-textarea :deep(.ant-input:hover) {
  border-color: #ee5a24;
}

.custom-textarea :deep(.ant-input:focus) {
  border-color: #ee5a24;
  box-shadow: 0 0 0 3px rgba(238, 90, 36, 0.1);
}

/* 提交按钮 */
.submit-button {
  height: 56px;
  border-radius: 28px;
  font-size: 18px;
  font-weight: 600;
  background: linear-gradient(135deg, #ee5a24 0%, #f79f1f 100%);
  border: none;
  box-shadow: 0 8px 24px rgba(238, 90, 36, 0.4);
  transition: all 0.3s ease;
}

.submit-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 32px rgba(238, 90, 36, 0.5);
}

.submit-button:active {
  transform: translateY(0);
}

.button-icon {
  margin-right: 8px;
  font-size: 20px;
}

/* 加载容器 */
.loading-container {
  text-align: center;
  padding: 24px;
  background: linear-gradient(135deg, #fef9f4 0%, #ffffff 100%);
  border-radius: 16px;
  border: 2px dashed #ee5a24;
}

.loading-status {
  margin-top: 16px;
  color: #ee5a24;
  font-size: 18px;
  font-weight: 500;
}

/* 动画 */
@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
