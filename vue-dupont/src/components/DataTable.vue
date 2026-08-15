<template>
  <a-card>
    <div class="toolbar">
      <a-input v-model:value="q" placeholder="筛选" allow-clear style="max-width:260px" />
      <a-select v-model:value="pageSize" :options="sizes" style="width:140px" />
    </div>
    <div class="table-wrap">
      <div class="row head">
        <div class="cell clickable" @click="toggle('year')">年份{{ label('year') }}</div>
        <div class="cell clickable" @click="toggle('roe')">ROE{{ label('roe') }}</div>
        <div class="cell clickable" @click="toggle('netProfitMargin')">净利润率{{ label('netProfitMargin') }}</div>
        <div class="cell clickable" @click="toggle('assetTurnover')">总资产周转率{{ label('assetTurnover') }}</div>
        <div class="cell clickable" @click="toggle('equityMultiplier')">权益乘数{{ label('equityMultiplier') }}</div>
      </div>
      <RecycleScroller :items="rows" :item-size="56" v-slot="{ item }" class="virtual">
        <div class="row">
          <div class="cell">{{ item.year }}</div>
          <div class="cell">{{ item.roe.toFixed(2) }}%</div>
          <div class="cell">{{ item.netProfitMargin.toFixed(2) }}%</div>
          <div class="cell">{{ item.assetTurnover.toFixed(3) }}</div>
          <div class="cell">{{ item.equityMultiplier.toFixed(2) }}</div>
        </div>
      </RecycleScroller>
    </div>
    <a-pagination :current="page" :pageSize="pageSize" :total="filtered.length" @change="p=>page=p" />
  </a-card>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { RecycleScroller } from 'vue-virtual-scroller'
import { useDebounceFn } from '@vueuse/core'
type Row = { year: number; roe: number; netProfitMargin: number; assetTurnover: number; equityMultiplier: number }
const props = defineProps<{ data: Row[] }>()
const page = ref(1)
const pageSize = ref(10)
const q = ref('')
const q2 = ref('')
watch(q, useDebounceFn(() => (q2.value = q.value), 200))
const sizes = [8,10,20,50].map(x=>({ value:x, label:`每页 ${x}` }))
const filtered = computed(() => props.data.filter(r => Object.values(r).join(',').includes(q2.value)))

type SortDir = 'asc' | 'desc' | 'none'
const sortOrder = ref<string[]>([])
const sortDir = ref<Record<string, SortDir>>({ year: 'none', roe: 'none', netProfitMargin: 'none', assetTurnover: 'none', equityMultiplier: 'none' })
const toggle = (key: keyof Row) => {
  const d = sortDir.value[key]
  const next: SortDir = d === 'none' ? 'asc' : d === 'asc' ? 'desc' : 'none'
  sortDir.value[key] = next
  sortOrder.value = [key, ...sortOrder.value.filter(k => k !== key)]
}
const label = (key: keyof Row) => {
  const d = sortDir.value[key]
  return d === 'asc' ? ' ↑' : d === 'desc' ? ' ↓' : ''
}
const sorted = computed(() => {
  const arr = [...filtered.value]
  const keys = sortOrder.value.filter(k => sortDir.value[k] !== 'none')
  if (!keys.length) return arr
  return arr.sort((a, b) => {
    for (const k of keys) {
      const dir = sortDir.value[k]
      const av = (a as any)[k]
      const bv = (b as any)[k]
      if (av === bv) continue
      return dir === 'asc' ? (av > bv ? 1 : -1) : (av < bv ? 1 : -1)
    }
    return 0
  })
})
const start = computed(() => (page.value - 1) * pageSize.value)
const rows = computed(() => sorted.value.slice(start.value, start.value + pageSize.value))
</script>

<style scoped>
.toolbar { display:flex; justify-content: space-between; margin-bottom: 8px }
.table-wrap { border: 1px solid #eee; border-radius: 8px; overflow: hidden }
.virtual { max-height: 420px }
.row { display: grid; grid-template-columns: 1fr repeat(4, 1fr); padding: 8px 12px; border-bottom: 1px solid #f0f0f0 }
.head { background: #fafafa; font-weight: 600 }
.clickable { cursor: pointer }
.cell { overflow: hidden; text-overflow: ellipsis }
</style>