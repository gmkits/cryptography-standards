<template>
  <div class="app-shell">
    <header class="site-topbar">
      <div class="site-topbar-inner">
        <router-link to="/" class="brand" aria-label="密码标准文献库首页">
          <span class="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3.5" y="2.5" width="13" height="15" rx="2" />
              <path d="M7 6.75h6M7 10h6M7 13.25h3.8" />
            </svg>
          </span>
          <span class="brand-copy">
            <span class="brand-name">密码标准文献库</span>
            <span class="brand-sep" aria-hidden="true">/</span>
            <span class="brand-host">bz.gmkit.cn</span>
          </span>
        </router-link>

        <nav class="topbar-nav" aria-label="关联站点导航">
          <a href="https://gmkit.cn" target="_blank" rel="noopener noreferrer" class="nav-item">
            <span>GMKit 国密库</span>
            <svg class="ext-icon" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M3.5 8.5L8.5 3.5M4.5 3.5h4v4" />
            </svg>
          </a>
          <a href="https://api.oldletter.cn" target="_blank" rel="noopener noreferrer" class="nav-item hide-mobile">
            <span>尺素 API</span>
            <svg class="ext-icon" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M3.5 8.5L8.5 3.5M4.5 3.5h4v4" />
            </svg>
          </a>
          <a href="https://oldletter.cn" target="_blank" rel="noopener noreferrer" class="nav-item hide-mobile">
            <span>沐木博客</span>
            <svg class="ext-icon" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M3.5 8.5L8.5 3.5M4.5 3.5h4v4" />
            </svg>
          </a>
          <span class="nav-divider" aria-hidden="true"></span>
          <a
            href="https://github.com/gmkits/cryptography-standards"
            target="_blank"
            rel="noopener noreferrer"
            class="nav-item nav-item-github"
            aria-label="GitHub 标准仓库"
          >
            <svg class="gh-icon" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
              <path d="M8 0C3.58 0 0 3.58 0 8a8 8 0 0 0 5.47 7.59c.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.5 7.5 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z" />
            </svg>
            <span class="gh-text">GitHub</span>
          </a>
        </nav>
      </div>
    </header>

    <div class="app-main">
      <router-view />
    </div>

    <footer class="site-footer">
      <div class="site-footer-inner">
        <div class="footer-links">
          <span class="footer-title">密码技术生态</span>
          <a href="https://gmkit.cn" target="_blank" rel="noopener noreferrer">GMKit 国密双栈工具库</a>
          <span class="sep" aria-hidden="true">/</span>
          <a href="https://api.oldletter.cn" target="_blank" rel="noopener noreferrer">尺素工作台 &amp; API</a>
          <span class="sep" aria-hidden="true">/</span>
          <a href="https://oldletter.cn" target="_blank" rel="noopener noreferrer">沐木技术博客</a>
          <span class="sep" aria-hidden="true">/</span>
          <a href="https://github.com/gmkits/cryptography-standards" target="_blank" rel="noopener noreferrer">标准开源仓库</a>
        </div>
        <div class="footer-meta">
          <span>© 2026 沐木 · 仅供密码技术学习与标准文献参考</span>
          <span class="sep" aria-hidden="true">·</span>
          <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer" class="icp-link">京ICP备2023009505号-2</a>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-main {
  flex: 1;
}

.site-topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  height: 54px;
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: saturate(180%) blur(14px);
  -webkit-backdrop-filter: saturate(180%) blur(14px);
  border-bottom: 1px solid var(--border-subtle);
}

.site-topbar-inner {
  max-width: 1380px;
  height: 100%;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.brand-mark {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--brand);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.18);
}

.brand-mark svg {
  width: 16px;
  height: 16px;
}

.brand-copy {
  display: inline-flex;
  align-items: baseline;
  gap: 7px;
  min-width: 0;
}

.brand-name {
  font-size: var(--text-md);
  font-weight: var(--fw-semibold);
  letter-spacing: -0.01em;
  color: var(--ink);
  white-space: nowrap;
}

.brand-sep {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--border-strong);
}

.brand-host {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
}

.topbar-nav {
  display: flex;
  align-items: center;
  gap: 2px;
}

.nav-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 32px;
  padding: 0 10px;
  border-radius: var(--radius-xs);
  font-size: var(--text-sm);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  transition: background-color 0.15s ease, color 0.15s ease;
}

.nav-item:hover {
  background: var(--surface-hover);
  color: var(--ink);
}

.ext-icon {
  width: 11px;
  height: 11px;
  color: var(--ink-faint);
  transition: transform 0.15s ease, color 0.15s ease;
}

.nav-item:hover .ext-icon {
  color: var(--brand);
  transform: translate(1px, -1px);
}

.nav-divider {
  width: 1px;
  height: 14px;
  margin: 0 6px;
  background: var(--border);
}

.nav-item-github {
  gap: 6px;
}

.gh-icon {
  width: 14px;
  height: 14px;
}

.site-footer {
  margin-top: auto;
  border-top: 1px solid var(--border-subtle);
  background: var(--surface);
}

.site-footer-inner {
  max-width: 1380px;
  margin: 0 auto;
  padding: 16px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

.footer-links,
.footer-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.footer-title {
  font-weight: var(--fw-semibold);
  color: var(--ink-secondary);
}

.site-footer a {
  color: var(--ink-muted);
  transition: color 0.15s ease;
}

.site-footer a:hover {
  color: var(--brand);
}

.icp-link {
  font-family: var(--font-mono);
}

.sep {
  color: var(--border-strong);
}

@media (max-width: 720px) {
  .site-topbar {
    height: 48px;
  }

  .site-topbar-inner {
    padding: 0 14px;
    flex-wrap: nowrap;
    gap: 8px;
  }

  .brand-sep,
  .brand-host,
  .nav-divider,
  .hide-mobile,
  .gh-text {
    display: none;
  }

  .nav-item {
    height: 30px;
    padding: 0 7px;
    font-size: var(--text-xs);
    white-space: nowrap;
  }

  .site-footer-inner {
    padding: 14px 16px;
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
