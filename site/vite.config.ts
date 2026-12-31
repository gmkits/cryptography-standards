import crypto from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
import { defineConfig, type Plugin } from 'vite'
import vue from '@vitejs/plugin-vue'

const GENERATED_ASSET_PREFIXES = ['/data/', '/docs/']
const PDFJS_STATIC_DIRS = ['cmaps', 'standard_fonts', 'wasm'] as const
const MIME_TYPES: Record<string, string> = {
  '.json': 'application/json; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
  '.pdf': 'application/pdf',
  '.wasm': 'application/wasm',
  '.mjs': 'application/javascript; charset=utf-8',
  '.bcmap': 'application/octet-stream',
}

function resolvePdfWorkerAsset() {
  const workerSrcPath = path.resolve(__dirname, 'node_modules', 'pdfjs-dist', 'build', 'pdf.worker.min.mjs')
  const hash = crypto.createHash('sha256').update(fs.readFileSync(workerSrcPath)).digest('hex').slice(0, 10)
  // 使用标准 .js 后缀输出，避免未配置 .mjs MIME 的宿主机 Nginx 返回 application/octet-stream 导致浏览器拦截 ES Module Worker
  const fileName = `pdf.worker.min.${hash}.js`
  return { workerSrcPath, fileName, publicUrl: `/pdfjs/${fileName}` }
}

function streamFileWithRange(
  req: { headers: Record<string, string | string[] | undefined> },
  res: any,
  filePath: string,
  contentType: string
) {
  const stat = fs.statSync(filePath)
  const total = stat.size
  const rangeHeader = typeof req.headers.range === 'string' ? req.headers.range : ''

  res.setHeader('Accept-Ranges', 'bytes')
  res.setHeader('Content-Type', contentType)
  res.setHeader('Cache-Control', 'no-store')

  if (rangeHeader.startsWith('bytes=')) {
    const [startStr, endStr] = rangeHeader.replace(/^bytes=/, '').split('-')
    const start = Number.parseInt(startStr || '0', 10)
    const end = endStr ? Number.parseInt(endStr, 10) : total - 1
    if (!Number.isNaN(start) && !Number.isNaN(end) && start >= 0 && end < total && start <= end) {
      res.statusCode = 206
      res.setHeader('Content-Range', `bytes ${start}-${end}/${total}`)
      res.setHeader('Content-Length', String(end - start + 1))
      fs.createReadStream(filePath, { start, end }).pipe(res)
      return
    }
  }

  res.statusCode = 200
  res.setHeader('Content-Length', String(total))
  fs.createReadStream(filePath).pipe(res)
}

function serveGeneratedAndDevPdfAssets(): Plugin {
  const repoRoot = path.resolve(__dirname, '..')
  const generatedDir = path.resolve(repoRoot, 'dist')
  const pdfjsDir = path.resolve(__dirname, 'node_modules', 'pdfjs-dist')
  const workerAsset = resolvePdfWorkerAsset()

  return {
    name: 'serve-generated-and-dev-pdf-assets',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const url = req.url?.split('?')[0] ?? ''

        if (url === workerAsset.publicUrl) {
          res.setHeader('Content-Type', 'application/javascript; charset=utf-8')
          res.setHeader('Cache-Control', 'public, max-age=3600')
          fs.createReadStream(workerAsset.workerSrcPath).pipe(res)
          return
        }

        // 1. 本地开发模式下代理仓库原版 PDF（支持 HTTP Range，生产构建不包含此路由，严格走 S3 直连）
        if (url.startsWith('/__local_pdf__/')) {
          const encodedRel = url.slice('/__local_pdf__/'.length)
          const decodedRel = decodeURIComponent(encodedRel).replace(/^\/+/, '')
          const pdfPath = path.resolve(repoRoot, decodedRel)
          const relToRepo = path.relative(repoRoot, pdfPath)
          if (
            relToRepo.startsWith('..') ||
            path.isAbsolute(relToRepo) ||
            !pdfPath.toLowerCase().endsWith('.pdf')
          ) {
            res.statusCode = 403
            res.end('Forbidden')
            return
          }
          if (!fs.existsSync(pdfPath) || !fs.statSync(pdfPath).isFile()) {
            res.statusCode = 404
            res.end('Not Found')
            return
          }
          streamFileWithRange(req, res, pdfPath, 'application/pdf')
          return
        }

        // 2. 代理 PDF.js CMap / 标准字体 / WASM 解码器
        if (url.startsWith('/pdfjs/')) {
          const subRel = decodeURIComponent(url.slice('/pdfjs/'.length)).replace(/^\/+/, '')
          const firstSeg = subRel.split('/')[0] as (typeof PDFJS_STATIC_DIRS)[number]
          if (!PDFJS_STATIC_DIRS.includes(firstSeg)) {
            res.statusCode = 403
            res.end('Forbidden')
            return
          }
          const targetPath = path.resolve(pdfjsDir, subRel)
          const relToPdfjs = path.relative(pdfjsDir, targetPath)
          if (relToPdfjs.startsWith('..') || path.isAbsolute(relToPdfjs)) {
            res.statusCode = 403
            res.end('Forbidden')
            return
          }
          if (!fs.existsSync(targetPath) || !fs.statSync(targetPath).isFile()) {
            next()
            return
          }
          const ext = path.extname(targetPath).toLowerCase()
          res.setHeader('Content-Type', MIME_TYPES[ext] ?? 'application/octet-stream')
          res.setHeader('Cache-Control', 'public, max-age=3600')
          fs.createReadStream(targetPath).pipe(res)
          return
        }

        // 3. 代理 dist/data 与 dist/docs 封面图
        if (!GENERATED_ASSET_PREFIXES.some((prefix) => url.startsWith(prefix))) {
          next()
          return
        }

        const relativePath = decodeURIComponent(url).replace(/^\/+/, '')
        const filePath = path.resolve(generatedDir, relativePath)
        const relativeToGeneratedDir = path.relative(generatedDir, filePath)

        if (
          relativeToGeneratedDir.startsWith('..') ||
          path.isAbsolute(relativeToGeneratedDir)
        ) {
          res.statusCode = 403
          res.end('Forbidden')
          return
        }

        if (!fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
          next()
          return
        }

        const ext = path.extname(filePath).toLowerCase()
        res.setHeader(
          'Content-Type',
          MIME_TYPES[ext] ?? 'application/octet-stream'
        )
        res.setHeader('Cache-Control', 'no-store')
        fs.createReadStream(filePath).pipe(res)
      })
    },
  }
}

function managePdfjsAndClientArtifacts(): Plugin {
  const generatedDir = path.resolve(__dirname, '..', 'dist')
  const pdfjsDir = path.resolve(__dirname, 'node_modules', 'pdfjs-dist')
  const workerAsset = resolvePdfWorkerAsset()

  return {
    name: 'manage-pdfjs-and-client-artifacts',
    apply: 'build',
    buildStart() {
      fs.rmSync(path.join(generatedDir, 'assets'), { recursive: true, force: true })
      fs.rmSync(path.join(generatedDir, 'fonts'), { recursive: true, force: true })
      fs.rmSync(path.join(generatedDir, 'pdfjs'), { recursive: true, force: true })
      fs.rmSync(path.join(generatedDir, 'index.html'), { force: true })
    },
    closeBundle() {
      const pdfjsOutDir = path.join(generatedDir, 'pdfjs')
      fs.mkdirSync(pdfjsOutDir, { recursive: true })
      fs.copyFileSync(workerAsset.workerSrcPath, path.join(pdfjsOutDir, workerAsset.fileName))
      for (const dirName of PDFJS_STATIC_DIRS) {
        const src = path.join(pdfjsDir, dirName)
        const dst = path.join(pdfjsOutDir, dirName)
        if (fs.existsSync(src)) {
          fs.cpSync(src, dst, { recursive: true })
        }
      }
    },
  }
}

function computeDataVersion(): string {
  const dataDir = path.resolve(__dirname, '..', 'dist', 'data')
  const hash = crypto.createHash('sha256')
  let found = false
  for (const name of ['manifest.json', 'search-index.json']) {
    const filePath = path.join(dataDir, name)
    if (fs.existsSync(filePath)) {
      hash.update(fs.readFileSync(filePath))
      found = true
    }
  }
  return found ? hash.digest('hex').slice(0, 10) : Date.now().toString(36)
}

export default defineConfig({
  plugins: [managePdfjsAndClientArtifacts(), vue(), serveGeneratedAndDevPdfAssets()],
  base: '/',
  define: {
    __DATA_VERSION__: JSON.stringify(computeDataVersion()),
    __PDFJS_WORKER_URL__: JSON.stringify(resolvePdfWorkerAsset().publicUrl),
  },
  build: {
    outDir: '../dist',
    emptyOutDir: false, // 不清空，因为 Python 脚本先写入 docs/ 和 data/
  },
})
