import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUiStore = defineStore('ui', () => {
  const loading = ref(false)
  const setLoading = (v: boolean) => (loading.value = v)
  return { loading, setLoading }
})

export type UserPrefs = {
  pageSize: number
}

export const usePrefsStore = defineStore('prefs', () => {
  const pageSize = ref<number>(10)
  const setPageSize = (v: number) => (pageSize.value = v)
  return { pageSize, setPageSize }
})