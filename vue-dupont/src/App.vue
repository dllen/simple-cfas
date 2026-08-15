<template>
  <a-layout class="layout">
    <a-layout-header class="header">
      <div class="logo">杜邦分析系统</div>
      <a-menu theme="dark" mode="horizontal" :selectedKeys="[active]" @click="onMenu">
        <a-menu-item key="dashboard">仪表盘</a-menu-item>
        <a-menu-item key="analysis">杜邦分析</a-menu-item>
        <a-menu-item key="compare">对比分析</a-menu-item>
      </a-menu>
    </a-layout-header>
    <a-layout-content class="content">
      <router-view />
    </a-layout-content>
  </a-layout>
  <a-spin v-if="loading" class="global-loading" tip="加载中" />
  <a-config-provider :theme="{ token: { colorPrimary: '#1677ff' } }" />
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUiStore } from '@/stores/app'
const route = useRoute()
const router = useRouter()
const active = ref(route.name?.toString() || 'dashboard')
watch(() => route.name, n => (active.value = (n as string) || 'dashboard'))
const onMenu = (e: any) => {
  router.push({ name: e.key })
}
const ui = useUiStore()
const loading = ui.loading
</script>

<style scoped>
.layout { min-height: 100vh }
.header { display: flex; align-items: center; gap: 24px }
.logo { color: #fff; font-weight: 600; font-size: 18px }
.content { padding: 16px }
.global-loading { position: fixed; inset: 0; display: grid; place-items: center; background: rgba(0,0,0,.2); z-index: 1000 }
</style>