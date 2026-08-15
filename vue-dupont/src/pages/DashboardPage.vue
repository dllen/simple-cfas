<template>
  <div class="page">
    <a-row :gutter="16">
      <a-col :xs="24" :md="12" :lg="8"><a-card title="快速开始"><router-link to="/analysis">开始杜邦分析</router-link></a-card></a-col>
      <a-col :xs="24" :md="12" :lg="8"><a-card title="最近计算">{{ recent }}</a-card></a-col>
      <a-col :xs="24" :md="12" :lg="8"><a-card title="指南"><router-link to="/compare">查看对比</router-link></a-card></a-col>
    </a-row>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useAnalysisStore } from '@/stores/analysis'
const store = useAnalysisStore()
const recent = computed(() => store.history.length ? `${store.history[0].result.roe.toFixed(2)}%` : '暂无')
</script>