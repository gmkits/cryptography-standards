import { computed, readonly, ref } from 'vue'

export type WorkbenchTheme = 'daylight' | 'celadon' | 'ink'

export interface RecentReadingItem {
  docId: string
  page: number
  totalPages: number
  visitedAt: string
}

const THEME_KEY = 'bz_gmkit_theme'
const RECENT_KEY = 'bz_gmkit_recent_v1'
const DB_NAME = 'bz_gmkit_annotations_v1'
const STORE_NAME = 'doc_annotations'
const MAX_RECENT = 24

const theme = ref<WorkbenchTheme>(readInitialTheme())
const recentReadings = ref<RecentReadingItem[]>(readInitialRecent())
const annotationCounts = ref<Record<string, number>>({})
let countsInitialized = false

function readInitialTheme(): WorkbenchTheme {
  if (typeof window === 'undefined') return 'daylight'
  try {
    const saved = window.localStorage.getItem(THEME_KEY)
    if (saved === 'daylight' || saved === 'celadon' || saved === 'ink') {
      return saved
    }
  } catch {
    // ignore
  }
  return 'daylight'
}

function applyThemeToDom(next: WorkbenchTheme) {
  if (typeof document === 'undefined') return
  document.documentElement.dataset.theme = next
  try {
    window.localStorage.setItem(THEME_KEY, next)
  } catch {
    // ignore
  }
}

function readInitialRecent(): RecentReadingItem[] {
  if (typeof window === 'undefined') return []
  try {
    const raw = window.localStorage.getItem(RECENT_KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw)
    if (!Array.isArray(parsed)) return []
    return parsed
      .filter((x) => x && typeof x.docId === 'string')
      .slice(0, MAX_RECENT)
  } catch {
    return []
  }
}

function persistRecent(list: RecentReadingItem[]) {
  if (typeof window === 'undefined') return
  try {
    window.localStorage.setItem(RECENT_KEY, JSON.stringify(list))
  } catch {
    // ignore
  }
}

export async function refreshGlobalAnnotationCounts(): Promise<void> {
  if (typeof window === 'undefined' || !('indexedDB' in window)) return
  try {
    const counts = await new Promise<Record<string, number>>((resolve) => {
      const req = window.indexedDB.open(DB_NAME, 1)
      req.onupgradeneeded = () => {
        const db = req.result
        if (!db.objectStoreNames.contains(STORE_NAME)) {
          db.createObjectStore(STORE_NAME, { keyPath: 'docId' })
        }
      }
      req.onsuccess = () => {
        const db = req.result
        if (!db.objectStoreNames.contains(STORE_NAME)) {
          db.close()
          resolve({})
          return
        }
        const tx = db.transaction(STORE_NAME, 'readonly')
        const store = tx.objectStore(STORE_NAME)
        const allReq = store.getAll()
        allReq.onsuccess = () => {
          const map: Record<string, number> = {}
          for (const rec of allReq.result || []) {
            if (rec && typeof rec.docId === 'string' && Array.isArray(rec.items) && rec.items.length > 0) {
              map[rec.docId] = rec.items.length
            }
          }
          db.close()
          resolve(map)
        }
        allReq.onerror = () => {
          db.close()
          resolve({})
        }
      }
      req.onerror = () => resolve({})
    })
    annotationCounts.value = counts
  } catch {
    // ignore
  }
}

export function useReadingWorkspace() {
  if (typeof document !== 'undefined') {
    applyThemeToDom(theme.value)
  }
  if (!countsInitialized && typeof window !== 'undefined') {
    countsInitialized = true
    void refreshGlobalAnnotationCounts()
  }

  function setTheme(next: WorkbenchTheme) {
    theme.value = next
    applyThemeToDom(next)
  }

  function recordReading(docId: string, page: number, totalPages: number) {
    if (!docId) return
    const safePage = Math.max(1, Math.round(page || 1))
    const safeTotal = Math.max(safePage, Math.round(totalPages || 1))
    const existing = recentReadings.value.filter((item) => item.docId !== docId)
    const next: RecentReadingItem[] = [
      {
        docId,
        page: safePage,
        totalPages: safeTotal,
        visitedAt: new Date().toISOString(),
      },
      ...existing,
    ].slice(0, MAX_RECENT)
    recentReadings.value = next
    persistRecent(next)
  }

  function getLastRead(docId: string): RecentReadingItem | undefined {
    return recentReadings.value.find((item) => item.docId === docId)
  }

  function clearRecentReadings() {
    recentReadings.value = []
    persistRecent([])
  }

  const annotatedDocIds = computed(() =>
    Object.keys(annotationCounts.value).filter((id) => (annotationCounts.value[id] || 0) > 0)
  )

  const totalAnnotationCount = computed(() =>
    Object.values(annotationCounts.value).reduce((sum, n) => sum + (n || 0), 0)
  )

  const workspaceCount = computed(() => {
    const ids = new Set<string>([
      ...recentReadings.value.map((r) => r.docId),
      ...annotatedDocIds.value,
    ])
    return ids.size
  })

  return {
    theme: readonly(theme),
    setTheme,
    recentReadings: readonly(recentReadings),
    annotationCounts: readonly(annotationCounts),
    annotatedDocIds,
    totalAnnotationCount,
    workspaceCount,
    recordReading,
    getLastRead,
    clearRecentReadings,
    refreshGlobalAnnotationCounts,
  }
}
