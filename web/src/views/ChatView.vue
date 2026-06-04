<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center">
        <div>
          <el-button @click="router.back()" size="small">返回</el-button>
          <span style="margin-left:10px;font-weight:bold">{{ conversation.target_nickname }}</span>
          <el-tag size="small" style="margin-left:8px">{{ conversation.device_name }}</el-tag>
        </div>
        <el-button type="primary" size="small" @click="generateAI">AI 生成回复</el-button>
      </div>
    </template>

    <div class="chat-messages" ref="messagesRef">
      <div v-for="msg in messages" :key="msg.id" :class="['chat-bubble', msg.direction === 'out' ? 'sent' : 'received']">
        <div class="bubble-content">
          <span v-if="msg.is_ai_generated" class="ai-badge">AI</span>
          {{ msg.content }}
        </div>
        <div class="bubble-time">{{ new Date(msg.created_at * 1000).toLocaleString('zh-CN') }}</div>
      </div>
    </div>

    <div style="margin-top:16px;display:flex;gap:10px">
      <el-input v-model="replyContent" placeholder="输入回复内容..." @keyup.enter="sendReply" />
      <el-button type="primary" @click="sendReply" :loading="sending">发送</el-button>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../api'

const route = useRoute()
const router = useRouter()
const convId = Number(route.params.id)
const messages = ref<any[]>([])
const conversation = ref<any>({})
const replyContent = ref('')
const sending = ref(false)
const messagesRef = ref<HTMLElement>()

const load = async () => {
  const [convRes, msgRes] = await Promise.all([
    api.get('/conversations', { params: {} }),
    api.get(`/conversations/${convId}/messages`),
  ])
  conversation.value = (convRes.data.data || []).find((c: any) => c.id === convId) || {}
  messages.value = msgRes.data.data?.messages || []
  await nextTick()
  if (messagesRef.value) messagesRef.value.scrollTop = messagesRef.value.scrollHeight
}
onMounted(load)

const sendReply = async () => {
  if (!replyContent.value.trim()) return
  sending.value = true
  try {
    await api.post(`/conversations/${convId}/reply`, { content: replyContent.value })
    replyContent.value = ''
    load()
  } catch { ElMessage.error('发送失败') }
  finally { sending.value = false }
}

const generateAI = async () => {
  try {
    const { data } = await api.post(`/conversations/${convId}/ai-reply`)
    if (data.data?.preview) replyContent.value = data.data.preview
    ElMessage.info('AI 回复预览功能待 LLM 服务实现')
  } catch { ElMessage.error('生成失败') }
}
</script>

<style scoped>
.chat-messages { max-height:500px; overflow-y:auto; padding:10px; background:#f5f5f5; border-radius:8px; }
.chat-bubble { margin-bottom:12px; }
.chat-bubble.sent { text-align:right; }
.chat-bubble.sent .bubble-content { background:#95ec69; display:inline-block; padding:8px 12px; border-radius:12px; max-width:70%; }
.chat-bubble.received .bubble-content { background:#fff; display:inline-block; padding:8px 12px; border-radius:12px; max-width:70%; }
.bubble-time { font-size:11px; color:#999; margin-top:4px; }
.ai-badge { background:#409eff; color:#fff; font-size:10px; padding:1px 4px; border-radius:4px; margin-right:4px; }
</style>
