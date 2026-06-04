<template>
  <div>
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card header="自动回复配置">
          <el-form label-width="120px">
            <el-form-item label="全局开关"><el-switch v-model="config.auto_reply.enabled" @change="save" /></el-form-item>
            <el-form-item label="上下文消息数"><el-input-number v-model="config.auto_reply.default_context_messages" :min="1" :max="50" @change="save" /></el-form-item>
          </el-form>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="风控配置">
          <el-form label-width="140px">
            <el-form-item label="基础回复间隔(秒)"><el-input-number v-model="config.anti_risk.reply_interval_base" :min="5" @change="save" /></el-form-item>
            <el-form-item label="随机间隔(秒)"><el-input-number v-model="config.anti_risk.reply_interval_random" :min="0" @change="save" /></el-form-item>
            <el-form-item label="每日回复上限"><el-input-number v-model="config.anti_risk.daily_reply_limit" :min="1" @change="save" /></el-form-item>
            <el-form-item label="降频阈值"><el-input-number v-model="config.anti_risk.throttle_threshold" :min="1" @change="save" /></el-form-item>
            <el-form-item label="降频间隔(秒)"><el-input-number v-model="config.anti_risk.throttle_interval_base" :min="10" @change="save" /></el-form-item>
            <el-form-item label="阅读延迟最小(秒)"><el-input-number v-model="config.anti_risk.read_delay_min" :min="0" @change="save" /></el-form-item>
            <el-form-item label="阅读延迟最大(秒)"><el-input-number v-model="config.anti_risk.read_delay_max" :min="0" @change="save" /></el-form-item>
            <el-form-item label="打字延迟(秒/字)"><el-input-number v-model="config.anti_risk.typing_delay_per_char" :min="0" :max="1" :step="0.01" @change="save" /></el-form-item>
            <el-form-item label="活跃开始时间"><el-input-number v-model="config.anti_risk.active_hours_start" :min="0" :max="23" @change="save" /></el-form-item>
            <el-form-item label="活跃结束时间"><el-input-number v-model="config.anti_risk.active_hours_end" :min="0" :max="23" @change="save" /></el-form-item>
            <el-form-item label="休息间隔(条)"><el-input-number v-model="config.anti_risk.rest_after_replies" :min="1" @change="save" /></el-form-item>
            <el-form-item label="内容相似度阈值"><el-slider v-model="config.anti_risk.content_similarity_threshold" :min="0.5" :max="1" :step="0.05" show-input @change="save" /></el-form-item>
            <el-form-item label="穿插浏览"><el-switch v-model="config.anti_risk.browse_between_replies" @change="save" /></el-form-item>
            <el-form-item label="点击偏移(像素)"><el-input-number v-model="config.anti_risk.click_offset_pixels" :min="0" :max="20" @change="save" /></el-form-item>
            <el-form-item label="打乱处理顺序"><el-switch v-model="config.anti_risk.shuffle_processing_order" @change="save" /></el-form-item>
            <el-form-item label="渐进提量"><el-switch v-model="config.anti_risk.warmup_enabled" @change="save" /></el-form-item>
            <el-form-item label="预热天数"><el-input-number v-model="config.anti_risk.warmup_days" :min="1" @change="save" /></el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

const config = ref({
  auto_reply: { enabled: false, default_context_messages: 10 },
  anti_risk: {
    reply_interval_base: 30, reply_interval_random: 90, daily_reply_limit: 50,
    throttle_threshold: 40, throttle_interval_base: 120, throttle_interval_random: 180,
    read_delay_min: 2, read_delay_max: 10, typing_delay_per_char: 0.1, typing_delay_random: 0.05,
    active_hours_start: 8, active_hours_end: 23, rest_after_replies: 10,
    rest_duration_min: 600, rest_duration_max: 1800, content_similarity_threshold: 0.8,
    browse_between_replies: true, click_offset_pixels: 5, shuffle_processing_order: true,
    warmup_enabled: true, warmup_days: 3, warmup_daily_limits: [10, 20, 50],
  },
})

onMounted(async () => {
  const { data } = await api.get('/auto-reply/config')
  if (data.data) config.value = { ...config.value, ...data.data }
})

const save = async () => {
  try {
    await api.put('/auto-reply/config', config.value.auto_reply)
    await api.put('/auto-reply/anti-risk', config.value.anti_risk)
    ElMessage.success('已保存')
  } catch { ElMessage.error('保存失败') }
}
</script>
