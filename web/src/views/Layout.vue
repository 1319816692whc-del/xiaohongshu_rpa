<template>
  <el-container style="height:100vh">
    <el-aside width="220px" style="background:#001529">
      <div style="color:#fff;text-align:center;padding:20px 0;font-size:18px;font-weight:bold">XHS RPA</div>
      <el-menu :default-active="route.path" router background-color="#001529" text-color="#ffffffa6" active-text-color="#fff" style="border:none">
        <el-menu-item index="/dashboard"><el-icon><Monitor /></el-icon><span>仪表盘</span></el-menu-item>
        <el-menu-item index="/devices"><el-icon><Iphone /></el-icon><span>设备管理</span></el-menu-item>
        <el-menu-item index="/conversations"><el-icon><ChatDotRound /></el-icon><span>会话列表</span></el-menu-item>
        <el-sub-menu index="ai">
          <template #title><el-icon><MagicStick /></el-icon><span>AI 配置</span></template>
          <el-menu-item index="/llm-providers">LLM 提供商</el-menu-item>
          <el-menu-item index="/prompts">提示词模板</el-menu-item>
          <el-menu-item index="/auto-reply">自动回复设置</el-menu-item>
        </el-sub-menu>
        <el-menu-item index="/settings"><el-icon><Setting /></el-icon><span>系统设置</span></el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="display:flex;align-items:center;justify-content:flex-end;background:#fff;border-bottom:1px solid #eee">
        <el-dropdown>
          <span style="cursor:pointer">sysadmin <el-icon><ArrowDown /></el-icon></span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>
      <el-main style="background:#f0f2f5;padding:20px">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'
const route = useRoute()
const router = useRouter()
const logout = () => { localStorage.removeItem('token'); router.push('/login') }
</script>
