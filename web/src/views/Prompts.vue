<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span>提示词模板</span>
        <el-button type="primary" @click="showAdd = true">新建模板</el-button>
      </div>
    </template>
    <el-table :data="prompts" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" width="140" />
      <el-table-column prop="category" label="分类" width="100" />
      <el-table-column prop="description" label="说明" />
      <el-table-column prop="context_messages_count" label="上下文条数" width="100" />
      <el-table-column label="默认" width="80">
        <template #default="{ row }"><el-tag v-if="row.is_default" type="success">默认</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" type="warning" @click="editPrompt(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deletePrompt(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showAdd" :title="editing ? '编辑模板' : '新建模板'" width="600px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category" style="width:100%">
            <el-option label="客服通用" value="customer_service" />
            <el-option label="引流获客" value="sales" />
            <el-option label="评论回复" value="comment" />
            <el-option label="随意闲聊" value="casual" />
            <el-option label="通用" value="general" />
          </el-select>
        </el-form-item>
        <el-form-item label="说明"><el-input v-model="form.description" /></el-form-item>
        <el-form-item label="系统提示词"><el-input v-model="form.system_prompt" type="textarea" :rows="8" placeholder="输入系统提示词..." /></el-form-item>
        <el-form-item label="上下文条数"><el-input-number v-model="form.context_messages_count" :min="1" :max="50" /></el-form-item>
        <el-form-item label="设为默认"><el-switch v-model="form.is_default" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAdd = false">取消</el-button>
        <el-button type="primary" @click="savePrompt">保存</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessageBox } from 'element-plus'
import api from '../api'

const prompts = ref<any[]>([])
const showAdd = ref(false)
const editing = ref<any>(null)
const form = ref({ name: '', description: '', system_prompt: '', context_messages_count: 10, is_default: false, category: 'general' })

const load = async () => { const { data } = await api.get('/prompts'); prompts.value = data.data || [] }
onMounted(load)

const editPrompt = (p: any) => { editing.value = p; form.value = { ...p }; showAdd.value = true }
const savePrompt = async () => {
  if (editing.value) { await api.put(`/prompts/${editing.value.id}`, form.value) }
  else { await api.post('/prompts', form.value) }
  showAdd.value = false; editing.value = null; form.value = { name: '', description: '', system_prompt: '', context_messages_count: 10, is_default: false, category: 'general' }; load()
}
const deletePrompt = async (p: any) => { await ElMessageBox.confirm('确定删除？'); await api.delete(`/prompts/${p.id}`); load() }
</script>
