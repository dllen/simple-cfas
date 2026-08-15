<template>
  <div class="company-search">
    <a-auto-complete
      v-model:value="keyword"
      :options="options"
      placeholder="输入股票代码或名称，如 600519 / 贵州茅台"
      allow-clear
      style="width: 100%"
      @search="onSearch"
      @select="onSelect"
    >
      <template #option="{ value: optValue, label }">
        <div class="option">
          <span class="code">{{ optValue }}</span>
          <span class="name">{{ label }}</span>
        </div>
      </template>
    </a-auto-complete>
    <a-button type="primary" ghost :loading="store.loadingCompany" :disabled="!selectedCode" @click="onLoad">
      载入财报
    </a-button>
  </div>
  <div v-if="message" class="hint" :class="{ error: isError }">{{ message }}</div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { message as antMessage } from 'ant-design-vue'
import { useDebounceFn } from '@vueuse/core'
import { searchCompanies } from '@/services/api'
import { useAnalysisStore } from '@/stores/analysis'
import type { CompanyMatch } from '@/types/dupont'

const store = useAnalysisStore()
const keyword = ref('')
const options = ref<Array<{ value: string; label: string }>>([])
const selectedCode = ref('')
const message = ref('')
const isError = ref(false)
const matches = ref<CompanyMatch[]>([])

const onSearch = useDebounceFn(async (text: string) => {
  if (!text?.trim()) {
    options.value = []
    matches.value = []
    return
  }
  matches.value = await searchCompanies(text)
  options.value = matches.value.map(m => ({ value: m.code, label: `${m.name}（${m.market ?? ''}）` }))
}, 250)

const onSelect = (code: string) => {
  selectedCode.value = String(code)
  const match = matches.value.find(m => m.code === selectedCode.value)
  keyword.value = match ? `${match.code} ${match.name}` : String(code)
  message.value = ''
}

const onLoad = async () => {
  if (!selectedCode.value) return
  const ok = await store.loadCompany(selectedCode.value)
  if (ok && store.company) {
    const source = store.company.dataSource
    const sourceLabel = source && source !== 'simulated' ? '真实财报数据' : '模拟数据'
    message.value = `已载入 ${store.company.companyName} 最近 ${store.company.series.length} 年财报（${sourceLabel}），点击「计算」查看杜邦分析`
    isError.value = false
    antMessage.success(`已载入 ${store.company.companyName} 财报数据`)
  } else {
    message.value = '未获取到该公司财报数据，请检查后端服务是否启动'
    isError.value = true
  }
}
</script>

<style scoped>
.company-search { display: flex; gap: 12px; align-items: center }
.option { display: flex; gap: 8px }
.option .code { font-family: monospace; color: #1677ff }
.hint { margin-top: 8px; color: #52c41a; font-size: 13px }
.hint.error { color: #ff4d4f }
</style>
