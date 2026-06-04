<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span>设备管理</span>
        <el-button type="primary" @click="showAdd = true">添加设备</el-button>
      </div>
    </template>
    <el-table :data="devices" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="设备名称" width="140" />
      <el-table-column prop="phone_ip" label="IP 地址" width="140" />
      <el-table-column prop="xhs_nickname" label="小红书昵称" width="140" />
      <el-table-column label="自动回复" width="100">
        <template #default="{ row }">
          <el-tag :type="row.auto_reply_enabled ? 'success' : 'info'">{{ row.auto_reply_enabled ? '开启' : '关闭' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'danger'">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="上次扫描" width="180">
        <template #default="{ row }">{{ row.last_scan_at ? new Date(row.last_scan_at * 1000).toLocaleString('zh-CN') : '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="240">
        <template #default="{ row }">
          <el-button size="small" @click="testDevice(row)">测试连接</el-button>
          <el-button size="small" type="warning" @click="editDevice(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteDevice(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showAdd" :title="editingDevice ? '编辑设备' : '添加设备'" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="设备名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="IP 地址"><el-input v-model="form.phone_ip" placeholder="10.0.0.2" /></el-form-item>
        <el-form-item label="ADB 端口"><el-input-number v-model="form.adb_port" :min="1" :max="65535" /></el-form-item>
        <el-form-item label="小红书昵称"><el-input v-model="form.xhs_nickname" /></el-form-item>
        <el-form-item label="自动回复"><el-switch v-model="form.auto_reply_enabled" /></el-form-item>
        <el-form-item label="需要审核"><el-switch v-model="form.review_required" /></el-form-item>
        <el-form-item label="采集间隔(秒)"><el-input-number v-model="form.collect_interval" :min="10" :max="3600" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAdd = false">取消</el-button>
        <el-button type="primary" @click="saveDevice">保存</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

const devices = ref<any[]>([])
const showAdd = ref(false)
const editingDevice = ref<any>(null)
const form = ref({ name: '', phone_ip: '', adb_port: 5555, xhs_nickname: '', auto_reply_enabled: true, review_required: false, collect_interval: 60 })

const load = async () => { const { data } = await api.get('/devices'); devices.value = data.data || [] }
onMounted(load)

const editDevice = (d: any) => { editingDevice.value = d; form.value = { ...d }; showAdd.value = true }
const saveDevice = async () => {
  if (editingDevice.value) { await api.put(`/devices/${editingDevice.value.id}`, form.value) }
  else { await api.post('/devices', form.value) }
  showAdd.value = false; editingDevice.value = null; form.value = { name: '', phone_ip: '', adb_port: 5555, xhs_nickname: '', auto_reply_enabled: true, review_required: false, collect_interval: 60 }; load()
}
const deleteDevice = async (d: any) => {
  await ElMessageBox.confirm('确定删除？', '提示')
  await api.delete(`/devices/${d.id}`); load()
}
const testDevice = async (d: any) => {
  const { data } = await api.post(`/devices/${d.id}/test`)
  ElMessage.info(data.data?.message || '测试完成')
}
</script>
