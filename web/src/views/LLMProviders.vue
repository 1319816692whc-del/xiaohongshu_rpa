<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span>LLM 提供商管理</span>
        <el-button type="primary" @click="showAdd = true">添加提供商</el-button>
      </div>
    </template>
    <el-table :data="providers" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" width="140" />
      <el-table-column prop="provider_type" label="类型" width="100" />
      <el-table-column prop="model_name" label="模型" width="160" />
      <el-table-column prop="priority" label="优先级" width="80" />
      <el-table-column label="启用" width="80">
        <template #default="{ row }"><el-tag :type="row.is_enabled ? 'success' : 'info'">{{ row.is_enabled ? '是' : '否' }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="total_calls" label="调用次数" width="100" />
      <el-table-column prop="total_errors" label="错误次数" width="100" />
      <el-table-column label="操作" width="240">
        <template #default="{ row }">
          <el-button size="small" @click="testProvider(row)">测试</el-button>
          <el-button size="small" type="warning" @click="editProvider(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteProvider(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showAdd" :title="editing ? '编辑提供商' : '添加提供商'" width="550px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.provider_type" style="width:100%">
            <el-option label="OpenAI 兼容" value="openai" />
            <el-option label="Claude" value="claude" />
            <el-option label="通义千问" value="qwen" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        <el-form-item label="API Key"><el-input v-model="form.api_key" type="password" show-password /></el-form-item>
        <el-form-item label="API 地址"><el-input v-model="form.api_base_url" placeholder="可选，留空使用默认" /></el-form-item>
        <el-form-item label="模型名称"><el-input v-model="form.model_name" placeholder="如 gpt-4o, claude-sonnet-4-20250514" /></el-form-item>
        <el-form-item label="优先级"><el-input-number v-model="form.priority" :min="0" :max="100" /><span style="margin-left:10px;color:#999">越小越优先</span></el-form-item>
        <el-form-item label="最大Token"><el-input-number v-model="form.max_tokens" :min="100" :max="4000" /></el-form-item>
        <el-form-item label="温度"><el-slider v-model="form.temperature" :min="0" :max="1" :step="0.1" show-input /></el-form-item>
        <el-form-item label="启用"><el-switch v-model="form.is_enabled" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAdd = false">取消</el-button>
        <el-button type="primary" @click="saveProvider">保存</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

const providers = ref<any[]>([])
const showAdd = ref(false)
const editing = ref<any>(null)
const form = ref({ name: '', provider_type: 'openai', api_key: '', api_base_url: '', model_name: '', priority: 0, max_tokens: 500, temperature: 0.7, is_enabled: true })

const load = async () => { const { data } = await api.get('/llm-providers'); providers.value = data.data || [] }
onMounted(load)

const editProvider = (p: any) => { editing.value = p; form.value = { ...p, api_key: '' }; showAdd.value = true }
const saveProvider = async () => {
  const payload = { ...form.value }
  if (editing.value && !payload.api_key) delete payload.api_key
  if (editing.value) { await api.put(`/llm-providers/${editing.value.id}`, payload) }
  else { await api.post('/llm-providers', payload) }
  showAdd.value = false; editing.value = null; form.value = { name: '', provider_type: 'openai', api_key: '', api_base_url: '', model_name: '', priority: 0, max_tokens: 500, temperature: 0.7, is_enabled: true }; load()
}
const deleteProvider = async (p: any) => { await ElMessageBox.confirm('确定删除？'); await api.delete(`/llm-providers/${p.id}`); load() }
const testProvider = async (p: any) => {
  const { data } = await api.post(`/llm-providers/${p.id}/test`)
  ElMessage.info(data.data?.message || '测试完成')
}
</script>
