<template>
  <div class="page">
    <CompareBar :labels="labels" :values="values" label="ROE" />
    <a-card style="margin-top:16px">
      <DataTable :data="table" />
    </a-card>
  </div>
</template>

<script setup lang="ts">
import CompareBar from '@/components/charts/CompareBar.vue'
import DataTable from '@/components/DataTable.vue'
import { computed } from 'vue'
import { useAnalysisStore } from '@/stores/analysis'
const store = useAnalysisStore()
const labels = computed(() => store.history.slice(0, 5).map((h, i) => `样本${i+1}`))
const values = computed(() => store.history.slice(0, 5).map(h => h.result.roe))
const table = computed(() => store.history.map(h => ({ year: new Date(h.at).getFullYear(), roe: h.result.roe, netProfitMargin: h.result.components.netProfitMargin, assetTurnover: h.result.components.assetTurnover, equityMultiplier: h.result.components.equityMultiplier })))
</script>