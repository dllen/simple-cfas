<template>
  <a-card class="page" :title="'杜邦分析'">
    <CompanySearch />
    <a-divider style="margin: 16px 0" />
    <a-form layout="vertical" @submit.prevent="onSubmit">
      <div class="grid">
        <a-form-item label="营业收入" :validate-status="v.operatingRevenue.status" :help="v.operatingRevenue.help">
          <a-input-number v-model:value="form.operatingRevenue" :min="0" :step="1000" style="width:100%" />
        </a-form-item>
        <a-form-item label="净利润" :validate-status="v.netProfit.status" :help="v.netProfit.help">
          <a-input-number v-model:value="form.netProfit" :min="0" :step="1000" style="width:100%" />
        </a-form-item>
        <a-form-item label="总资产" :validate-status="v.totalAssets.status" :help="v.totalAssets.help">
          <a-input-number v-model:value="form.totalAssets" :min="0" :step="1000" style="width:100%" />
        </a-form-item>
        <a-form-item label="股东权益" :validate-status="v.shareholdersEquity.status" :help="v.shareholdersEquity.help">
          <a-input-number v-model:value="form.shareholdersEquity" :min="0" :step="1000" style="width:100%" />
        </a-form-item>
      </div>
      <div class="actions">
        <a-button type="primary" @click="onSubmit">计算</a-button>
        <a-button @click="onReset">重置</a-button>
        <a-button :loading="exporting" @click="onExport">导出报告</a-button>
      </div>
    </a-form>

    <a-divider />

    <div v-if="result" class="result">
      <a-descriptions :column="3" title="计算结果">
        <a-descriptions-item label="ROE">{{ result.roe.toFixed(2) }}%</a-descriptions-item>
        <a-descriptions-item label="ROA">{{ result.roa.toFixed(2) }}%</a-descriptions-item>
        <a-descriptions-item label="净利润率">{{ result.components.netProfitMargin.toFixed(2) }}%</a-descriptions-item>
        <a-descriptions-item label="总资产周转率">{{ result.components.assetTurnover.toFixed(3) }}</a-descriptions-item>
        <a-descriptions-item label="权益乘数">{{ result.components.equityMultiplier.toFixed(2) }}</a-descriptions-item>
      </a-descriptions>
    </div>
    <a-empty v-else description="无计算结果" />
  </a-card>
</template>

<script setup lang="ts">
import { reactive, computed, watch } from 'vue'
import { useAnalysisStore } from '@/stores/analysis'
import { useUiStore } from '@/stores/app'
import { exportReport } from '@/services/api'
import CompanySearch from '@/components/CompanySearch.vue'
const store = useAnalysisStore()
const ui = useUiStore()
const form = reactive({ ...store.input })
watch(
  () => store.input,
  v => Object.assign(form, v),
  { deep: true }
)
const result = computed(() => store.result)
const exporting = computed(() => ui.loading)
const validate = () => {
  const status = (ok: boolean) => (ok ? '' : 'error')
  const help = (ok: boolean) => (ok ? '' : '请输入有效数值')
  const v = {
    operatingRevenue: { ok: form.operatingRevenue > 0 },
    netProfit: { ok: form.netProfit >= 0 },
    totalAssets: { ok: form.totalAssets > 0 },
    shareholdersEquity: { ok: form.shareholdersEquity > 0 }
  }
  return {
    operatingRevenue: { status: status(v.operatingRevenue.ok), help: help(v.operatingRevenue.ok) },
    netProfit: { status: status(v.netProfit.ok), help: help(v.netProfit.ok) },
    totalAssets: { status: status(v.totalAssets.ok), help: help(v.totalAssets.ok) },
    shareholdersEquity: { status: status(v.shareholdersEquity.ok), help: help(v.shareholdersEquity.ok) },
    ok: Object.values(v).every(x => x.ok)
  }
}
const v = computed(() => validate())
const onSubmit = () => {
  if (!v.value.ok) return
  store.input = { ...form }
  store.compute()
}
const onReset = () => {
  store.reset()
  Object.assign(form, store.input)
}
const onExport = async () => {
  if (!store.result) return
  ui.setLoading(true)
  const blob = await exportReport({ input: store.input, result: store.result })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  const ext = blob.type.includes('pdf') ? 'pdf' : blob.type.includes('sheet') ? 'xlsx' : 'json'
  a.href = url
  a.download = `dupont-report.${ext}`
  a.click()
  URL.revokeObjectURL(url)
  ui.setLoading(false)
}
</script>

<style scoped>
.grid { display: grid; grid-template-columns: repeat(2, minmax(260px, 1fr)); gap: 16px }
.actions { display: flex; gap: 12px }
.result { margin-top: 12px }
@media (max-width: 767px){ .grid { grid-template-columns: 1fr } }
</style>