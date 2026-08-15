<template>
  <div class="page">
    <DupontForm />
    <div class="grid">
      <DupontTree />
      <TrendLine :years="years" :series="series" />
    </div>
  </div>
</template>

<script setup lang="ts">
import DupontForm from '@/components/DupontForm.vue'
import DupontTree from '@/components/charts/DupontTree.vue'
import TrendLine from '@/components/charts/TrendLine.vue'
import { computed } from 'vue'
import { useAnalysisStore } from '@/stores/analysis'
const store = useAnalysisStore()

const years = computed(() => {
  if (store.company?.series?.length) {
    return [...store.company.series].sort((a, b) => a.year - b.year).map(p => p.year)
  }
  return store.history.slice(0, 6).map(h => new Date(h.at).getFullYear()).reverse()
})

const series = computed(() => {
  if (store.company?.series?.length) {
    const sorted = [...store.company.series].sort((a, b) => a.year - b.year)
    return [
      { name: 'ROE (%)', data: sorted.map(p => Number(p.roe.toFixed(2))) },
      { name: '净利润率 (%)', data: sorted.map(p => Number(p.netProfitMargin.toFixed(2))) },
      { name: '权益乘数', data: sorted.map(p => Number(p.equityMultiplier.toFixed(2))) }
    ]
  }
  return [{ name: 'ROE', data: store.history.slice(0, 6).map(h => h.result.roe).reverse() }]
})
</script>

<style scoped>
.grid { display:grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px }
@media (max-width: 1199px){ .grid { grid-template-columns: 1fr } }
</style>
