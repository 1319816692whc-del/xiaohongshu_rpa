<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span>会话列表</span>
        <div>
          <el-select v-model="filters.device_id" clearable placeholder="筛选设备" style="width:150px;margin-right:10px" @change="load">
            <el-option v-for="d in devices" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
          <el-select v-model="filters.conversation_type" clearable placeholder="类型" style="width:120px" @change="load">
            <el-option label="私信" value="dm" />
            <el-option label="评论" value="comment" />
          </el-select>
        </div>
      </div>
    </template>
    <el-table :data="conversations" stripe @row-click="openChat">
      <el-table-column prop="device_name" label="设备" width="120" />
      <el-table-column prop="xhs_nickname" label="账号" width="120" />
      <el-table-column prop="target_nickname" label="对方" width="120" />
      <el-table-column prop="conversation_type" label="类型" width="80">
        <template #default="{ row }"><el-tag size="small">{{ row.conversation_type === 'dm' ? '私信' : '评论' }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="last_message_preview" label="最新消息" />
      <el-table-column label="未读" width="80">
        <template #default="{ row }"><el-badge :value="row.unread_count" :hidden="!row.unread_count" /></template>
      </el-table-column>
      <el-table-column label="时间" width="160">
        <template #default="{ row }">{{ row.last_message_at ? new Date(row.last_message_at * 1000).toLocaleString('zh-CN') : '-' }}</template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'

const router = useRouter()
const conversations = ref<any[]>([])
const devices = ref<any[]>([])
const filters = ref({ device_id: null as number | null, conversation_type: null as string | null })

const load = async () => {
  const params: any = {}
  if (filters.value.device_id) params.device_id = filters.value.device_id
  if (filters.value.conversation_type) params.conversation_type = filters.value.conversation_type
  const { data } = await api.get('/conversations', { params })
  conversations.value = data.data || []
}
onMounted(async () => {
  const { data } = await api.get('/devices')
  devices.value = data.data || []
  load()
})

const openChat = (row: any) => { router.push(`/conversations/${row.id}`) }
</script>
