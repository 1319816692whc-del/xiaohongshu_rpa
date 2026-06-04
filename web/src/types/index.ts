export interface Device {
  id: number
  name: string
  phone_ip: string
  adb_port: number
  xhs_nickname: string
  xhs_user_id: string
  auto_reply_enabled: boolean
  review_required: boolean
  collect_interval: number
  prompt_template_id: number | null
  status: string
  last_scan_at: number
  created_at: number
  updated_at: number
}

export interface Conversation {
  id: number
  device_id: number
  device_name: string
  xhs_nickname: string
  target_user_id: string
  target_nickname: string
  conversation_type: string
  source_id: string | null
  last_message_at: number
  last_message_preview: string
  unread_count: number
  ai_reply_enabled: boolean | null
  created_at: number
}

export interface Message {
  id: number
  conversation_id: number
  direction: string
  content: string
  sender_name: string
  is_ai_generated: boolean
  ai_model: string | null
  status: string
  created_at: number
  sent_at: number | null
}

export interface LLMProvider {
  id: number
  name: string
  provider_type: string
  api_key: string
  api_base_url: string | null
  model_name: string
  priority: number
  max_tokens: number
  temperature: number
  is_enabled: boolean
  total_calls: number
  total_errors: number
  last_used_at: number | null
  created_at: number
}

export interface PromptTemplate {
  id: number
  name: string
  description: string | null
  system_prompt: string
  context_messages_count: number
  is_default: boolean
  category: string
  created_at: number
  updated_at: number
}
