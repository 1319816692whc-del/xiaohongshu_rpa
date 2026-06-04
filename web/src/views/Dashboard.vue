<template>
  <div>
    <el-row :gutter="20" style="margin-bottom:20px">
      <el-col :span="6"><el-card shadow="hover"><el-statistic title="设备总数" :value="stats.deviceCount" /></el-card></el-col>
      <el-col :span="6"><el-card shadow="hover"><el-statistic title="会话总数" :value="stats.conversationCount" /></el-card></el-col>
      <el-col :span="6"><el-card shadow="hover"><el-statistic title="今日回复" :value="stats.todayReplies" /></el-card></el-col>
      <el-col :span="6"><el-card shadow="hover"><el-statistic title="AI 回复" :value="stats.aiReplies" /></el-card></el-col>
    </el-row>
    <el-row :gutter="20">
      <el-col :span="16">
        <el-card header="最近会话">
          <el-table :data="recentConversations" stripe size="small">
            <el-table-column prop="device_name" label="设备" width="120" />
            <el-table-column prop="target_nickname" label="对方" width="120" />
            <el-table-column prop="last_message_preview" label="最新消息" />
            <el-table-column label="时间" width="160">
              <template #default="{ row }">{{ formatTime(row.last_message_at) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card header="系统状态">
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="采集器">运行中</el-descriptions-item>
            <el-descriptions-item label="自动回复">{{ systemStatus.auto_reply_enabled ? '已开启' : '已关闭' }}</el-descriptions-item>
            <el-descriptions-item label="活跃时段">{{ systemStatus.active_hours }}</el-descriptions-item>
            <el-descriptions-item label="日回复上限">{{ systemStatus.daily_reply_limit }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api'

const stats = ref({ deviceCount: 0, conversationCount: 0, todayReplies: 0, aiReplies: 0 })
const recentConversations = ref<any[]>([])
const systemStatus = ref<any>({})

const formatTime = (ts: number) => ts ? new Date(ts * 1000).toLocaleString('zh-CN') : '-'

onMounted(async () => {
  try {
    const [devRes, convRes, statusRes] = await Promise.all([
      api.get('/devices'),
      api.get('/conversations'),
      api.get('/system/status'),
    ])
    stats.value.deviceCount = devRes.data.data?.length || 0
    stats.value.conversationCount = convRes.data.data?.length || 0
    recentConversations.value = (convRes.data.data || []).slice(0, 10)
    systemStatus.value = statusRes.data.data || {}
  } catch {}
})
</script>
