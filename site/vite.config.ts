import crypto from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
import { defineConfig, type Plugin } from 'vite'
import vue from '@vitejs/plugin-vue'

const GENERATED_ASSET_PREFIXES = ['/data/', '/docs/']
const MIME_TYPES: Record<string, string> = {
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.webp': 'image/webp',
}

function serveGeneratedAssets(): Plugin {
  const generatedDir = path.resolve(__dirname, '..', 'dist')

  return {
    name: 'serve-generated-assets',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const url = req.url?.split('?')[0] ?? ''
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

function cleanClientBuildArtifacts(): Plugin {
  const generatedDir = path.resolve(__dirname, '..', 'dist')

  return {
    name: 'clean-client-build-artifacts',
    apply: 'build',
    buildStart() {
      fs.rmSync(path.join(generatedDir, 'assets'), { recursive: true, force: true })
      fs.rmSync(path.join(generatedDir, 'index.html'), { force: true })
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
  plugins: [cleanClientBuildArtifacts(), vue(), serveGeneratedAssets()],
  base: '/',
  define: {
    __DATA_VERSION__: JSON.stringify(computeDataVersion()),
  },
  build: {
    outDir: '../dist',
    emptyOutDir: false, // 不清空，因为 Python 脚本先写入 docs/ 和 data/
  },
})
