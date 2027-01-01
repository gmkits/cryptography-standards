import { ref, readonly } from 'vue'
import MiniSearch from 'minisearch'
import type { SearchDoc, DocEntry } from '../types'
import { fetchJsonArrayOrEmpty } from './fetchJson'

const miniSearch = ref<MiniSearch<SearchDoc> | null>(null)
const indexLoading = ref(false)
const indexLoaded = ref(false)

function normalizeQueryPrefixes(raw: string): string {
  return raw
    .replace(/\bGBT(?=[\s_\d])/gi, 'GB/T ')
    .replace(/\bGMT(?=[\s_\d])/gi, 'GM/T ')
    .replace(/\bGBZ(?=[\s_\d])/gi, 'GB/Z ')
    .replace(/\bGMZ(?=[\s_\d])/gi, 'GM/Z ')
    .replace(/\bGBY(?=[\s_\d])/gi, 'GB/Y ')
    .replace(/\bGMY(?=[\s_\d])/gi, 'GM/Y ')
}

function tokenizeStandardText(text: string): string[] {
  const normalized = normalizeQueryPrefixes(text)
  const words = normalized
    .split(/[\s/\-_.，。、；："'（）()[\]【】]+/)
    .map((w) => w.trim())
    .filter((w) => w.length > 0 && !/^[tTzZ]$/.test(w))

  const cjkTokens: string[] = []
  const cjkRuns = normalized.match(/[\u4e00-\u9fff]+/g) || []
  for (const run of cjkRuns) {
    if (run.length === 1) {
      cjkTokens.push(run)
    } else {
      for (let i = 0; i < run.length - 1; i++) {
        cjkTokens.push(run.slice(i, i + 2))
      }
    }
  }
  return [...words, ...cjkTokens]
}

const smartFuzzy = (term: string): number | false => {
  if (/^\d+$/.test(term) || term.length <= 4) return false
  return 0.15
}

async function loadIndex() {
  if (indexLoaded.value || indexLoading.value) return
  indexLoading.value = true
  try {
    const docs = await fetchJsonArrayOrEmpty<SearchDoc>(`/data/search-index.json?v=${__DATA_VERSION__}`)
    if (docs.length === 0) {
      indexLoaded.value = true
      return
    }

    const ms = new MiniSearch<SearchDoc>({
      fields: [
        'standardCode',
        'title',
        'titleEn',
        'categoryLabel',
        'year',
        'publishDate',
        'implementDate',
        'statusLabel',
        'standardTypeLabel',
        'workingGroupLabel',
        'draftingOrg',
        'responsibleOrg',
        'textExcerpt',
        'fulltext',
      ],
      storeFields: ['id'],
      searchOptions: {
        boost: { standardCode: 5, title: 3 },
        fuzzy: smartFuzzy,
        prefix: (term) => !/^\d{4}$/.test(term),
      },
      tokenize: tokenizeStandardText,
    })
    ms.addAll(docs)
    miniSearch.value = ms
    indexLoaded.value = true
  } finally {
    indexLoading.value = false
  }
}

export function useSearch() {
  function categoryPriority(category: string): number {
    switch (category) {
      case 'gbt':
      case 'gmt':
      case 'gmz':
      case 'gmy':
        return 0
      case 'gbt-deprecated':
      case 'gmt-deprecated':
        return 1
      default:
        return 2
    }
  }

  function relevanceTier(doc: DocEntry, qLower: string, qTokens: string[]): number {
    const code = doc.standardCode.toLowerCase()
    const title = doc.title.toLowerCase()
    const header = `${code} ${title}`
    const isActiveCn =
      doc.category === 'gbt' ||
      doc.category === 'gmt' ||
      doc.category === 'gmz' ||
      doc.category === 'gmy'

    if (code && (code === qLower || code.startsWith(qLower) || code.includes(qLower))) {
      return isActiveCn ? 0 : 1
    }
    const allTokensInHeader =
      qTokens.length > 0 && qTokens.every((tok) => header.includes(tok))
    if (title.includes(qLower) || allTokensInHeader) {
      return isActiveCn ? 1 : 2
    }
    return isActiveCn ? 3 : 4
  }

  function search(query: string, manifest: DocEntry[]): DocEntry[] {
    const trimmed = query.trim()
    if (!trimmed) return manifest

    const normQ = normalizeQueryPrefixes(trimmed).replace(/\s+/g, ' ').trim()
    const qLower = normQ.toLowerCase()
    const qTokens = tokenizeStandardText(normQ).map((t) => t.toLowerCase())

    // 索引未就绪时退回即时子串过滤，并按编号/标题命中度与现行标准优先级排序
    if (!miniSearch.value) {
      loadIndex()
      return manifest
        .filter(
          (d) =>
            d.title.toLowerCase().includes(qLower) ||
            d.standardCode.toLowerCase().includes(qLower) ||
            d.titleEn.toLowerCase().includes(qLower) ||
            d.year.includes(qLower) ||
            d.statusLabel.toLowerCase().includes(qLower) ||
            d.standardTypeLabel.toLowerCase().includes(qLower) ||
            d.workingGroupLabel.toLowerCase().includes(qLower) ||
            d.draftingOrg.toLowerCase().includes(qLower) ||
            d.responsibleOrg.toLowerCase().includes(qLower)
        )
        .sort((a, b) => {
          const tierDiff = relevanceTier(a, qLower, qTokens) - relevanceTier(b, qLower, qTokens)
          if (tierDiff !== 0) return tierDiff
          return categoryPriority(a.category) - categoryPriority(b.category)
        })
    }

    // 优先使用 AND 组合保证多词查询（如 "SM2 签名" / "GM/T 0009"）精确度，零结果时再回退 OR
    let results = miniSearch.value.search(normQ, {
      combineWith: 'AND',
      prefix: (term) => !/^\d{4}$/.test(term),
      fuzzy: smartFuzzy,
    })
    if (results.length === 0 && qTokens.length > 1) {
      results = miniSearch.value.search(normQ, {
        combineWith: 'OR',
        prefix: true,
        fuzzy: smartFuzzy,
      })
    }
    const rankMap = new Map(results.map((r, idx) => [r.id, idx]))
    return manifest
      .filter((d) => rankMap.has(d.id))
      .sort((a, b) => {
        const tierDiff = relevanceTier(a, qLower, qTokens) - relevanceTier(b, qLower, qTokens)
        if (tierDiff !== 0) return tierDiff
        const catDiff = categoryPriority(a.category) - categoryPriority(b.category)
        if (catDiff !== 0) return catDiff
        return (rankMap.get(a.id) ?? 9999) - (rankMap.get(b.id) ?? 9999)
      })
  }

  return {
    search,
    loadIndex,
    indexLoading: readonly(indexLoading),
    indexLoaded: readonly(indexLoaded),
  }
}
