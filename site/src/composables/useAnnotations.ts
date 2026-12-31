import { computed, ref, watch, type Ref } from 'vue'
import type { PdfAnnotation } from '../types'
import { refreshGlobalAnnotationCounts } from './useReadingWorkspace'

const DB_NAME = 'bz_gmkit_annotations_v1'
const DB_VERSION = 1
const STORE_NAME = 'doc_annotations'

interface StoredDocAnnotations {
  docId: string
  updatedAt: string
  items: PdfAnnotation[]
}

let dbPromise: Promise<IDBDatabase> | null = null

function openAnnotationDb(): Promise<IDBDatabase> {
  if (dbPromise) return dbPromise
  dbPromise = new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION)
    req.onupgradeneeded = () => {
      const db = req.result
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { keyPath: 'docId' })
      }
    }
    req.onsuccess = () => resolve(req.result)
    req.onerror = () => reject(req.error)
  })
  return dbPromise
}

async function readDocAnnotations(docId: string): Promise<PdfAnnotation[]> {
  const db = await openAnnotationDb()
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readonly')
    const store = tx.objectStore(STORE_NAME)
    const req = store.get(docId)
    req.onsuccess = () => {
      const rec = req.result as StoredDocAnnotations | undefined
      resolve(Array.isArray(rec?.items) ? rec!.items : [])
    }
    req.onerror = () => reject(req.error)
  })
}

async function writeDocAnnotations(docId: string, items: PdfAnnotation[]): Promise<void> {
  const db = await openAnnotationDb()
  const payload: StoredDocAnnotations = {
    docId,
    updatedAt: new Date().toISOString(),
    items: JSON.parse(JSON.stringify(items)),
  }
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite')
    const store = tx.objectStore(STORE_NAME)
    const req = store.put(payload)
    req.onsuccess = () => resolve()
    req.onerror = () => reject(req.error)
  })
}

function getAnnotationSortY(ann: PdfAnnotation): number {
  if (ann.rects && ann.rects.length > 0) return ann.rects[0].y
  if (ann.point) return ann.point[1]
  if (ann.points && ann.points.length > 0) return ann.points[0][1]
  return 0
}

export function useAnnotations(docIdRef: Ref<string>) {
  const annotations = ref<PdfAnnotation[]>([])
  const ready = ref(false)

  async function loadCurrent() {
    const id = docIdRef.value
    if (!id) {
      annotations.value = []
      ready.value = true
      return
    }
    try {
      annotations.value = await readDocAnnotations(id)
    } catch (err) {
      console.warn('读取本地批注失败:', err)
      annotations.value = []
    } finally {
      ready.value = true
    }
  }

  async function persist() {
    const id = docIdRef.value
    if (!id) return
    try {
      await writeDocAnnotations(id, annotations.value)
      void refreshGlobalAnnotationCounts()
    } catch (err) {
      console.warn('保存本地批注失败:', err)
    }
  }

  watch(docIdRef, () => {
    ready.value = false
    void loadCurrent()
  }, { immediate: true })

  const sortedAnnotations = computed(() =>
    [...annotations.value].sort((a, b) => {
      if (a.page !== b.page) return a.page - b.page
      return getAnnotationSortY(a) - getAnnotationSortY(b)
    })
  )

  const annotationsByPage = computed(() => {
    const map = new Map<number, PdfAnnotation[]>()
    for (const item of sortedAnnotations.value) {
      const list = map.get(item.page)
      if (list) {
        list.push(item)
      } else {
        map.set(item.page, [item])
      }
    }
    return map
  })

  async function addAnnotation(
    input: Omit<PdfAnnotation, 'id' | 'docId' | 'createdAt' | 'updatedAt'>
  ): Promise<PdfAnnotation> {
    const now = new Date().toISOString()
    const created: PdfAnnotation = {
      ...input,
      id: `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`,
      docId: docIdRef.value,
      createdAt: now,
      updatedAt: now,
    }
    annotations.value = [...annotations.value, created]
    await persist()
    return created
  }

  async function updateComment(id: string, comment: string) {
    const now = new Date().toISOString()
    annotations.value = annotations.value.map((item) =>
      item.id === id ? { ...item, comment, updatedAt: now } : item
    )
    await persist()
  }

  async function removeAnnotation(id: string) {
    annotations.value = annotations.value.filter((item) => item.id !== id)
    await persist()
  }

  async function clearAllAnnotations() {
    annotations.value = []
    await persist()
  }

  function exportJson(docTitle: string) {
    const payload = {
      version: 1,
      docId: docIdRef.value,
      docTitle,
      exportedAt: new Date().toISOString(),
      annotations: sortedAnnotations.value,
    }
    const blob = new Blob([JSON.stringify(payload, null, 2)], {
      type: 'application/json;charset=utf-8',
    })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${docTitle}-批注数据.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  async function importJsonFile(file: File): Promise<number> {
    const text = await file.text()
    const parsed = JSON.parse(text)
    const incoming: PdfAnnotation[] = Array.isArray(parsed)
      ? parsed
      : Array.isArray(parsed?.annotations)
        ? parsed.annotations
        : []
    if (incoming.length === 0) return 0

    const existingIds = new Set(annotations.value.map((a) => a.id))
    const merged = [...annotations.value]
    let added = 0
    for (const item of incoming) {
      if (!item || typeof item.page !== 'number' || !item.type) continue
      const normalized: PdfAnnotation = {
        ...item,
        id: existingIds.has(item.id)
          ? `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`
          : item.id,
        docId: docIdRef.value,
      }
      merged.push(normalized)
      existingIds.add(normalized.id)
      added += 1
    }
    annotations.value = merged
    await persist()
    return added
  }

  return {
    annotations,
    sortedAnnotations,
    annotationsByPage,
    ready,
    addAnnotation,
    updateComment,
    removeAnnotation,
    clearAllAnnotations,
    exportJson,
    importJsonFile,
  }
}
