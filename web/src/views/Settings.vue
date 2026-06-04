<template>
  <div>
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card header="系统状态">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="采集器状态">
              <el-tag :type="systemStatus.collector_enabled ? 'success' : 'info'">{{ systemStatus.collector_enabled ? '运行中' : '已停止' }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="自动回复">
              <el-tag :type="systemStatus.auto_reply_enabled ? 'success' : 'info'">{{ systemStatus.auto_reply_enabled ? '已开启' : '已关闭' }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="活跃时段">{{ systemStatus.active_hours }}</el-descriptions-item>
            <el-descriptions-item label="日回复上限">{{ systemStatus.daily_reply_limit }}</el-descriptions-item>
          </el-descriptions>
          <div style="margin-top:16px">
            <el-button type="success" @click="startCollector">启动采集器</el-button>
            <el-button type="danger" @click="stopCollector">停止采集器</el-button>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="操作日志">
          <el-table :data="logs" stripe size="small" max-height="400">
            <el-table-column prop="action" label="操作" width="120" />
            <el-table-column prop="message" label="详情" />
            <el-table-column label="时间" width="160">
              <template #default="{ row }">{{ new Date(row.created_at * 1000).toLocaleString('zh-CN') }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

const systemStatus = ref<any>({})
const logs = ref<any[]>([])

const load = async () => {
  const [statusRes, logsRes] = await Promise.all([
    api.get('/system/status'),
    api.get('/system/logs'),
  ])
  systemStatus.value = statusRes.data.data || {}
  logs.value = logsRes.data.data?.logs || []
}
onMounted(load)

const startCollector = async () => {
  await api.post('/system/collector/start')
  ElMessage.success('采集器已启动')
  load()
}
const stopCollector = async () => {
  await api.post('/system/collector/stop')
  ElMessage.success('采集器已停止')
  load()
}
</script>
