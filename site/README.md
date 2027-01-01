# site (`bz.gmkit.cn`)

前端站点直接消费仓库根目录 `dist/` 下的轻量索引与 S3 直连 PDF 资源：

- `/data/manifest.json`（含 S3 直连 `pdfUrl` / `pdfKey`、封面缩略图与密标委扩展元数据）
- `/data/search-index.json`（MiniSearch 全文与元数据检索索引）
- S3 / Cloudflare R2 直连 PDF（PDF.js 原生流式分片阅读 + IndexedDB 本地持久化高亮/框选/画笔/便签批注 + 带批注 PDF 导出）

## 本地开发

1. 在仓库根目录生成封面缩略图与元数据索引：

```bash
python3 scripts/build_assets.py
```

2. 启动前端开发服务器（本地未配置 S3 域名时，`vite dev` 中间件会自动代理本地仓库内的原版 PDF 供调试）：

```bash
cd site
npm install
npm run dev
```

## 免费 S3（Cloudflare R2）直连配置

生产环境仅使用 S3 直连地址（不启用 GitHub 回退），零流量费推荐接入 **Cloudflare R2**：

1. 在 Cloudflare R2 创建存储桶（例如 `cryptography-standards`），并绑定自定义公开子域名（例如 `https://r2-bz.gmkit.cn`）。
2. 配置环境变量或 GitHub Actions Secrets / Variables：
   - **Variables**:
     - `S3_PUBLIC_BASE_URL`: `https://r2-bz.gmkit.cn`
     - `S3_BUCKET`: `cryptography-standards`
     - `S3_REGION`: `auto`
   - **Secrets**:
     - `S3_ENDPOINT_URL`: `https://<account_id>.r2.cloudflarestorage.com`
     - `S3_ACCESS_KEY_ID`: R2 API Token Access Key ID
     - `S3_SECRET_ACCESS_KEY`: R2 API Token Secret Access Key
3. 首次初始化 CORS 规则并增量同步全部 PDF 与封面：

```bash
python3 scripts/build_assets.py
python3 scripts/sync_s3.py --configure-cors
```

## 首页推广和商务合作

在 `src/navigation.ts` 中设置 `contactEmail` 和 `homePromotion`。默认值 `null` 让检索框右侧留白，只显示可点击的合作邮箱。手机上邮箱位于常用检索下方。

将 `homePromotion` 末尾的 `null` 替换为以下对象即可展示一条推广。推荐使用 960 × 400 的 WebP 图片，存放在 `site/public/promotions/` 下。

```ts
{
  title: '活动名称或广告文案',
  href: 'https://example.org/event',
  image: '/promotions/event.webp',
  sponsored: true,
}
```

付费推广设置 `sponsored: true`，页面会标注“广告”。自有站点或活动链接可省略该字段。省略 `image` 或图片加载失败时，页面显示可点击的标题。邮箱始终保留。改完后重新构建并部署站点。

## 导航和赞助位

官网、GitHub、博客和尺素 API 的地址集中在 `src/navigation.ts`。侧栏底部和手机导航使用同一份 `sponsors` 配置，数组为空时自动隐藏赞助区。要展示赞助方，在数组中添加名称和链接即可，也可以把图标放在 `public/sponsors/` 下并填写 `logo`。修改后重新构建站点。

```ts
{ name: '赞助方名称', href: 'https://example.org', logo: '/sponsors/example.svg' }
```
