<template>
  <div class="app-shell">
    <header class="site-topbar">
      <div class="site-topbar-inner">
        <router-link to="/" class="brand">
          <span class="brand-badge" aria-hidden="true">标</span>
          <span class="brand-text">
            <strong>密码标准文档库</strong>
            <span class="brand-domain">bz.gmkit.cn</span>
          </span>
        </router-link>

        <nav class="topbar-nav" aria-label="关联站点导航">
          <a href="https://gmkit.cn" target="_blank" rel="noopener noreferrer" class="topbar-link">
            <span>GMKit 国密库</span>
            <i aria-hidden="true">↗</i>
          </a>
          <a href="https://api.oldletter.cn" target="_blank" rel="noopener noreferrer" class="topbar-link">
            <span>尺素 API</span>
            <i aria-hidden="true">↗</i>
          </a>
          <a href="https://oldletter.cn" target="_blank" rel="noopener noreferrer" class="topbar-link">
            <span>沐木博客</span>
            <i aria-hidden="true">↗</i>
          </a>
          <a
            href="https://github.com/gmkits/cryptography-standards"
            target="_blank"
            rel="noopener noreferrer"
            class="topbar-link topbar-link-muted"
          >
            <span>GitHub</span>
            <i aria-hidden="true">↗</i>
          </a>
        </nav>
      </div>
    </header>

    <div class="app-main">
      <router-view />
    </div>

    <footer class="site-footer">
      <div class="site-footer-inner">
        <div class="footer-matrix">
          <span class="footer-label">关联站点：</span>
          <a href="https://gmkit.cn" target="_blank" rel="noopener noreferrer">GMKit 国密双栈工具库</a>
          <span class="dot" aria-hidden="true">·</span>
          <a href="https://api.oldletter.cn" target="_blank" rel="noopener noreferrer">尺素工作台 &amp; API</a>
          <span class="dot" aria-hidden="true">·</span>
          <a href="https://oldletter.cn" target="_blank" rel="noopener noreferrer">沐木技术博客</a>
          <span class="dot" aria-hidden="true">·</span>
          <a href="https://github.com/gmkits/cryptography-standards" target="_blank" rel="noopener noreferrer">标准索引仓库</a>
        </div>
        <div class="footer-legal">
          <span>© 2026 沐木 · 仅供密码技术学习与标准参考</span>
          <span class="dot" aria-hidden="true">|</span>
          <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">京ICP备2023009505号-2</a>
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
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: saturate(180%) blur(14px);
  -webkit-backdrop-filter: saturate(180%) blur(14px);
  border-bottom: 1px solid var(--border);
}

.site-topbar-inner {
  max-width: 1240px;
  margin: 0 auto;
  padding: 0 20px;
  height: 54px;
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

.brand-badge {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--accent);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.brand-text {
  display: inline-flex;
  align-items: baseline;
  gap: 8px;
  min-width: 0;
}

.brand-text strong {
  font-size: 15px;
  font-weight: 700;
  color: var(--text);
  white-space: nowrap;
}

.brand-domain {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 12px;
  color: var(--accent);
  background: var(--accent-soft);
  padding: 1px 7px;
  border-radius: 999px;
}

.topbar-nav {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.topbar-link {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 5px 10px;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-muted);
  transition: background-color 0.15s, color 0.15s;
}

.topbar-link i {
  font-style: normal;
  font-size: 11px;
  opacity: 0.65;
}

.topbar-link:hover {
  background: var(--accent-soft);
  color: var(--accent-strong);
}

.topbar-link-muted {
  color: var(--text-subtle);
}

.site-footer {
  margin-top: auto;
  border-top: 1px solid var(--border);
  background: var(--surface);
}

.site-footer-inner {
  max-width: 1240px;
  margin: 0 auto;
  padding: 18px 20px 22px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  font-size: 12.5px;
  color: var(--text-muted);
}

.footer-matrix,
.footer-legal {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.footer-label {
  font-weight: 650;
  color: var(--text);
}

.site-footer a:hover {
  color: var(--accent);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.dot {
  color: var(--border-strong);
}

@media (max-width: 680px) {
  .brand-domain {
    display: none;
  }

  .site-topbar-inner {
    padding: 0 14px;
    height: auto;
    min-height: 50px;
    padding-top: 8px;
    padding-bottom: 8px;
    flex-wrap: wrap;
  }

  .topbar-link {
    padding: 4px 7px;
    font-size: 12px;
  }

  .site-footer-inner {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
