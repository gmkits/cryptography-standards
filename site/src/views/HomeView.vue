<template>
  <div class="portal-page">
    <!-- 顶部主工作区 Tab 栏（移动端与桌面端一目了然的分区切换） -->
    <div class="portal-tabs-bar">
      <div class="portal-tabs-inner" role="tablist" aria-label="标准工作台主视图切换">
        <button
          v-for="tab in VIEW_TABS"
          :key="tab.id"
          type="button"
          role="tab"
          :aria-selected="activeTab === tab.id"
          :class="['p-tab', { active: activeTab === tab.id }]"
          @click="switchTab(tab.id)"
        >
          <span>{{ tab.label }}</span>
          <span v-if="tab.count" :class="['p-tab-badge', 'mono', tab.tone ? `tone-${tab.tone}` : '']">
            {{ tab.count }}
          </span>
        </button>
      </div>
    </div>

    <div class="portal-container">
      <div v-if="loading" class="state-card">正在加载商用密码标准馆藏数据…</div>
      <div v-else-if="error" class="state-card is-error">{{ error }}</div>

      <!-- ============================================================ -->
      <!-- TAB 1: 主页导览（默认门户首页：有简介、有导读、有专题、不懵） -->
      <!-- ============================================================ -->
      <div v-else-if="activeTab === 'overview'" class="overview-stack">
        <!-- 1. 主页门户头部 + 右侧馆藏档案总览卡 -->
        <section class="hero-section">
          <div class="hero-main">
            <div class="hero-eyebrow">
              <span class="eyebrow-mark">标</span>
              <span>中国商用密码标准文献与工程导读平台</span>
              <span class="eyebrow-sep">/</span>
              <span class="ui-badge tone-green"><i class="ui-badge-dot"></i>已同步 2025 年度批次</span>
            </div>

            <h1 class="hero-title">中国商用密码标准文献库</h1>
            <p class="hero-desc">
              系统整理并收录我国公开的商用密码与信息安全标准体系，涵盖
              <strong>GB/T 国家标准</strong>、<strong>GM/T 现行与历史行业标准</strong>、<strong>GM/Z 指导性技术文件</strong>及
              <strong>GM/Y 密码研究报告</strong>。支持按算法与密评合规专题导览、全文关键词检索、原版 PDF 按页分片秒开阅读及浏览器本地持久化批注导出。
            </p>

            <div class="hero-actions">
              <button type="button" class="btn-primary" @click="switchTab('library')">
                <span>浏览全部标准文库 ({{ manifest.length }})</span>
                <span aria-hidden="true">→</span>
              </button>
              <button type="button" class="btn-outline" @click="switchTab('topics')">
                核心算法与密评专题
              </button>
              <button type="button" class="btn-soft" @click="switchTab('latest')">
                查阅 2025 最新标准 ({{ latest2025Docs.length }})
              </button>
            </div>
          </div>

          <!-- 右侧馆藏档案总览台卡（对齐尺素工作台 Desk Card 质感） -->
          <div class="archive-desk-card">
            <div class="desk-card-bar"></div>
            <div class="desk-card-body">
              <div class="desk-card-top">
                <div class="desk-total">
                  <span class="desk-big-num mono">{{ manifest.length }}</span>
                  <div class="desk-total-copy">
                    <span class="desk-total-sub">标准文献全文馆藏</span>
                    <strong>共计 <span class="mono">{{ totalPages.toLocaleString() }}</span> 页高清 PDF</strong>
                  </div>
                </div>
                <span class="ui-badge tone-green">S3 分片直连</span>
              </div>

              <div class="desk-breakdown">
                <button type="button" class="breakdown-cell" @click="openLibraryCategory('gbt')">
                  <span class="cell-head"><i class="c-dot dot-blue"></i>GB/T 国标</span>
                  <strong class="mono">{{ categoryCounts.gbt || 0 }} 份</strong>
                </button>
                <button type="button" class="breakdown-cell" @click="openLibraryCategory('gmt')">
                  <span class="cell-head"><i class="c-dot dot-green"></i>GM/T 现行</span>
                  <strong class="mono">{{ categoryCounts.gmt || 0 }} 份</strong>
                </button>
                <button type="button" class="breakdown-cell" @click="openLibraryCategory('gmy')">
                  <span class="cell-head"><i class="c-dot dot-cyan"></i>GM/Y 报告</span>
                  <strong class="mono">{{ categoryCounts.gmy || 0 }} 份</strong>
                </button>
                <button type="button" class="breakdown-cell" @click="openLibraryCategory('gmt-deprecated')">
                  <span class="cell-head"><i class="c-dot dot-amber"></i>历史与英文</span>
                  <strong class="mono">{{ (categoryCounts['gmt-deprecated'] || 0) + (categoryCounts['gbt-deprecated'] || 0) + (categoryCounts.english || 0) + (categoryCounts.public || 0) + (categoryCounts.gmz || 0) }} 份</strong>
                </button>
              </div>

              <router-link
                v-if="recommendedEntryDoc"
                :to="{ name: 'doc', params: { id: recommendedEntryDoc.doc.id } }"
                class="desk-card-foot"
              >
                <span class="foot-tag ui-badge" :class="`tone-${recommendedEntryDoc.tone}`">
                  {{ recommendedEntryDoc.tag }}
                </span>
                <span class="foot-doc-title">{{ recommendedEntryDoc.label }}</span>
                <span class="foot-arrow" aria-hidden="true">→</span>
              </router-link>
            </div>
          </div>
        </section>

        <!-- 2. 三栏体系简介：第一次来怎么看懂国密标准体系？ -->
        <section class="intro-strip-card" aria-labelledby="guide-heading">
          <div class="intro-strip-head">
            <div>
              <h2 id="guide-heading">商用密码标准体系简介与查阅指南</h2>
              <p>面对三百余份标准编号不再迷茫：先理清编号层级与业务主线，再按专题切入</p>
            </div>
            <div class="quick-search-pills">
              <span class="pills-caption">高频直达：</span>
              <button
                v-for="item in QUICK_PRESETS.slice(0, 6)"
                :key="item.query"
                type="button"
                class="mini-jump-pill"
                @click="jumpToSearch(item.query)"
              >
                {{ item.label }}
              </button>
            </div>
          </div>

          <div class="intro-three-cols">
            <div class="intro-col">
              <h3>
                <span class="ui-badge tone-blue">层级标识</span>
                <span>GB/T、GM/T、GM/Z 与 GM/Y 区别</span>
              </h3>
              <p>
                <strong>GM/T</strong> 为国家密码管理局发布的密码行业标准（新技术首发阵地）；经工程验证成熟后会升级转化为
                <strong>GB/T</strong> 密码国家标准（如 SM2 行标 <code>GM/T 0003</code> 对应国标 <code>GB/T 32918</code>）。<strong>GM/Z</strong> 为指导性技术文件，<strong>GM/Y</strong> 为标准化研究报告与使用指南。
              </p>
            </div>
            <div class="intro-col">
              <h3>
                <span class="ui-badge tone-amber">选型路径</span>
                <span>算法实现与商密密评两条主线</span>
              </h3>
              <p>
                <strong>算法与产品研发</strong>建议从核心算法标准切入，并重点核对 <code>GM/T 0009</code>（SM2 使用规范）与 <code>GM/T 0018</code>（SDF 设备接口）；<strong>政企系统密评改造</strong>则以 <code>GB/T 39786-2021</code>、<code>GM/T 0115</code> 及 <code>GM/Y 5001-2025</code> 为核心依据。
              </p>
            </div>
            <div class="intro-col">
              <h3>
                <span class="ui-badge tone-green">阅读体验</span>
                <span>按页分片秒开与本地隐私批注</span>
              </h3>
              <p>
                阅读器基于 <code>HTTP 206</code> 分片按需加载，百页扫描标准无需等待整本下载；内置<strong>荧光高亮、矩形框注、画笔与文字便签</strong>，批注 100% 存储于您本机浏览器 <code>IndexedDB</code>，可随时一键合成导出带批注的 PDF 文件。
              </p>
            </div>
          </div>
        </section>

        <!-- 3. 动态个人工作区：最近阅读与我的批注（有记录时自动浮现） -->
        <section v-if="recentDocEntries.length > 0 || annotatedDocEntries.length > 0" class="section-block">
          <div class="section-head">
            <div class="section-title-group">
              <h2>继续阅读与本地批注</h2>
              <span class="ui-badge tone-blue">本机自动记忆</span>
            </div>
            <button type="button" class="section-more-btn" @click="switchTab('workspace')">
              管理全部阅读足迹 →
            </button>
          </div>

          <div class="recent-shelf">
            <router-link
              v-for="entry in workspacePreviewList"
              :key="entry.doc.id"
              :to="{ name: 'doc', params: { id: entry.doc.id } }"
              class="recent-mini-card"
            >
              <div class="recent-mini-top">
                <span class="mono recent-code">{{ entry.doc.standardCode || '标准文献' }}</span>
                <div class="recent-badges">
                  <span v-if="entry.notes > 0" class="ui-badge tone-blue">✎ {{ entry.notes }} 批注</span>
                  <span v-if="entry.page > 0" class="ui-badge tone-slate mono">P.{{ entry.page }}/{{ entry.totalPages }}</span>
                </div>
              </div>
              <div class="recent-mini-title">{{ entry.doc.title }}</div>
            </router-link>
          </div>
        </section>

        <!-- 4. 六大核心算法与工程合规专题矩阵（带图标砖块、标识徽章与直达胶囊） -->
        <section class="section-block" aria-labelledby="topics-heading">
          <div class="section-head">
            <div class="section-title-group">
              <h2 id="topics-heading">核心密码算法与密评合规专题</h2>
              <span class="section-sub">按技术领域快速定位核心标准簇，点击下方标准号可直接检索对应条文</span>
            </div>
            <button type="button" class="section-more-btn" @click="switchTab('topics')">
              展开专题视图 →
            </button>
          </div>

          <div class="topics-grid">
            <article
              v-for="topic in CRYPTO_TOPICS"
              :key="topic.id"
              class="topic-card"
            >
              <div class="topic-card-main" @click="openTopicDetail(topic.id)">
                <div class="topic-card-top">
                  <div class="topic-icon-badge">
                    <span :class="['icon-tile', `tone-${topic.tone}`]">
                      <!-- 公钥钥匙图标 -->
                      <svg v-if="topic.icon === 'key'" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="6.5" cy="11.5" r="3.5" />
                        <path d="M9 9l6-6M12.5 5.5l2 2M14 4l1.5 1.5" />
                      </svg>
                      <!-- 杂凑/分组矩阵图标 -->
                      <svg v-else-if="topic.icon === 'hash'" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">
                        <path d="M3.5 6.8h11M3.5 11.2h11M7 3.2l-1 11.6M12 3.2l-1 11.6" />
                      </svg>
                      <!-- SM9 标识密码图标 -->
                      <svg v-else-if="topic.icon === 'id'" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="2.2" y="3.5" width="13.6" height="11" rx="2" />
                        <circle cx="6.5" cy="8.5" r="1.8" />
                        <path d="M4.5 12.2c.6-1.1 1.4-1.6 2-1.6s1.4.5 2 1.6M10.8 7.5h3M10.8 10.5h2.2" />
                      </svg>
                      <!-- 密评合规盾牌图标 -->
                      <svg v-else-if="topic.icon === 'shield'" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M9 2.2l5.8 2.3v4.4c0 3.7-2.4 6.1-5.8 7.1-3.4-1-5.8-3.4-5.8-7.1V4.5L9 2.2z" />
                        <path d="M6.6 9.1l1.7 1.7 3.3-3.4" />
                      </svg>
                      <!-- 硬件密码芯片图标 -->
                      <svg v-else-if="topic.icon === 'chip'" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="4.5" y="4.5" width="9" height="9" rx="1.8" />
                        <rect x="7" y="7" width="4" height="4" rx="0.6" />
                        <path d="M7 2.2v2.3M11 2.2v2.3M7 13.5v2.3M11 13.5v2.3M2.2 7h2.3M2.2 11h2.3M13.5 7h2.3M13.5 11h2.3" />
                      </svg>
                      <!-- 安全协议网络图标 -->
                      <svg v-else viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="9" cy="9" r="6.5" />
                        <path d="M2.6 9h12.8M9 2.5c1.8 1.8 2.8 4.1 2.8 6.5S10.8 13.7 9 15.5c-1.8-1.8-2.8-4.1-2.8-6.5S7.2 4.3 9 2.5z" />
                      </svg>
                    </span>
                    <span :class="['ui-badge', `tone-${topic.tone}`]">{{ topic.badge }}</span>
                  </div>

                  <span class="topic-count mono">{{ topicDocCounts[topic.id] || 0 }} 份 →</span>
                </div>

                <h3 class="topic-title">{{ topic.title }}</h3>
                <p class="topic-desc">{{ topic.summary }}</p>
              </div>

              <div class="topic-pills">
                <button
                  v-for="ql in topic.quickLinks"
                  :key="ql.query"
                  type="button"
                  class="topic-pill"
                  @click="jumpToSearch(ql.query)"
                >
                  {{ ql.label }}
                </button>
              </div>
            </article>
          </div>
        </section>

        <!-- 5. 2025 最新制定与修订标准精选橱窗 -->
        <section v-if="latest2025Docs.length > 0" class="section-block" aria-labelledby="latest-heading">
          <div class="section-head">
            <div class="section-title-group">
              <h2 id="latest-heading">2025 最新发布与修订标准</h2>
              <span class="ui-badge tone-green">密标委最新批次</span>
            </div>
            <button type="button" class="section-more-btn" @click="switchTab('latest')">
              查看全部 {{ latest2025Docs.length }} 份新标准 →
            </button>
          </div>

          <div class="ledger-card">
            <DocListItem
              v-for="doc in latest2025Docs.slice(0, 6)"
              :key="doc.id"
              :doc="doc"
            />
          </div>
        </section>

        <!-- 6. 标准馆藏分类卡片入口 -->
        <section class="section-block" aria-labelledby="cats-heading">
          <div class="section-head">
            <div class="section-title-group">
              <h2 id="cats-heading">{{ visibleCategoryCards.length === 8 ? '八大' : '七大' }}标准馆藏分类目录</h2>
              <span class="section-sub">按国家标准、现行行标、指导文件、研究报告与历史废止分类归档</span>
            </div>
          </div>

          <div class="cat-cards-grid">
            <button
              v-for="cat in visibleCategoryCards"
              :key="cat.slug"
              type="button"
              class="cat-overview-card"
              @click="openLibraryCategory(cat.slug)"
            >
              <div class="cat-card-top">
                <span :class="['ui-badge', `tone-${cat.tone}`]">{{ cat.shortBadge }}</span>
                <span class="cat-card-num mono">{{ categoryCounts[cat.slug] || 0 }} 份 →</span>
              </div>
              <div class="cat-card-title">{{ cat.label }}</div>
              <p class="cat-card-desc">{{ cat.desc }}</p>
            </button>
          </div>
        </section>

        <!-- 7. 配套工程实现生态 -->
        <section class="section-block" aria-labelledby="eco-heading">
          <div class="section-head">
            <div class="section-title-group">
              <h2 id="eco-heading">配套密码工程与技术生态</h2>
              <span class="section-sub">查阅标准条文后，可前往同系多语言国密算法库与在线工作台核对测试向量与实现</span>
            </div>
          </div>

          <div class="eco-cards-grid">
            <a
              v-for="site in ECOSYSTEM_SITES"
              :key="site.domain"
              :href="site.href"
              target="_blank"
              rel="noopener noreferrer"
              class="eco-card"
            >
              <div class="eco-card-head">
                <div class="eco-name-row">
                  <strong>{{ site.name }}</strong>
                  <span :class="['ui-badge', `tone-${site.tone}`]">{{ site.badge }}</span>
                </div>
                <span class="mono eco-domain">{{ site.domain }} ↗</span>
              </div>
              <p class="eco-desc">{{ site.desc }}</p>
            </a>
          </div>
        </section>
      </div>

      <!-- ============================================================ -->
      <!-- TAB 2: 核心国密专题（交互式专题导读 + 匹配标准列表）           -->
      <!-- ============================================================ -->
      <div v-else-if="activeTab === 'topics'" class="subview-stack">
        <div class="topic-switcher-bar">
          <button
            v-for="topic in CRYPTO_TOPICS"
            :key="topic.id"
            type="button"
            :class="['topic-tab-pill', { active: selectedTopic.id === topic.id }]"
            @click="selectTopic(topic.id)"
          >
            <span>{{ topic.shortLabel }}</span>
            <span class="mono topic-tab-count">{{ topicDocCounts[topic.id] || 0 }}</span>
          </button>
        </div>

        <div class="topic-banner-card">
          <div class="topic-banner-top">
            <div class="topic-banner-title">
              <span :class="['ui-badge', `tone-${selectedTopic.tone}`]">{{ selectedTopic.badge }}</span>
              <h1>{{ selectedTopic.title }}</h1>
            </div>
            <div class="view-mode-toggle">
              <button
                type="button"
                :class="['vm-btn', { active: viewMode === 'list' }]"
                @click="viewMode = 'list'"
              >
                台账列表
              </button>
              <button
                type="button"
                :class="['vm-btn', { active: viewMode === 'card' }]"
                @click="viewMode = 'card'"
              >
                封面卡片
              </button>
            </div>
          </div>
          <p class="topic-banner-summary">{{ selectedTopic.summary }}</p>
          <div class="topic-banner-guide">
            <strong>工程导读：</strong>{{ selectedTopic.guide }}
          </div>
        </div>

        <div v-if="viewMode === 'card'" class="card-grid">
          <DocCard v-for="doc in topicMatchedDocs" :key="doc.id" :doc="doc" />
        </div>
        <div v-else class="ledger-card">
          <div class="ledger-head">
            <span>分类与编号</span>
            <span>标准名称与领域标识</span>
            <span>状态</span>
            <span class="align-right">发布日期</span>
            <span class="align-right">页数</span>
          </div>
          <DocListItem v-for="doc in topicMatchedDocs" :key="doc.id" :doc="doc" />
        </div>
      </div>

      <!-- ============================================================ -->
      <!-- TAB 3: 2025 最新标准（新修订批次说明 + 对照清单）              -->
      <!-- ============================================================ -->
      <div v-else-if="activeTab === 'latest'" class="subview-stack">
        <div class="topic-banner-card">
          <div class="topic-banner-top">
            <div class="topic-banner-title">
              <span class="ui-badge tone-green">2024—2025 新发布批次</span>
              <h1>最新制定与修订密码标准</h1>
            </div>
            <div class="view-mode-toggle">
              <button
                type="button"
                :class="['vm-btn', { active: viewMode === 'list' }]"
                @click="viewMode = 'list'"
              >
                台账列表
              </button>
              <button
                type="button"
                :class="['vm-btn', { active: viewMode === 'card' }]"
                @click="viewMode = 'card'"
              >
                封面卡片
              </button>
            </div>
          </div>
          <p class="topic-banner-summary">
            完整收录 2025—2026 最新发布的国家标准与国家密码管理局第 54 号公告全部 20 项行业标准，重点包含 <strong>GB/T 35275-2026《SM2 加密签名消息格式》</strong>、<strong>GB/T 47471-2026《SM9 加密签名消息格式》</strong>、<strong>GB/T 33560-2026《密码应用标识》</strong>、<strong>GB/T 46795/46798-2025</strong>、<strong>GM/Y 5001-2025《密码标准使用指南》</strong>、<strong>GM/T 0044.1~5-2025《SM9 标识密码算法（全 5 部分）》</strong>及 <strong>GM/T 0144~0151-2025</strong>；被替代的旧版国标与行标已分别归档至「国标废止」与「历史废止」分类以便新旧条文对照。
          </p>
        </div>

        <div v-if="viewMode === 'card'" class="card-grid">
          <DocCard v-for="doc in recentYearsDocs" :key="doc.id" :doc="doc" />
        </div>
        <div v-else class="ledger-card">
          <div class="ledger-head">
            <span>分类与编号</span>
            <span>标准名称与领域标识</span>
            <span>状态</span>
            <span class="align-right">发布日期</span>
            <span class="align-right">页数</span>
          </div>
          <DocListItem v-for="doc in recentYearsDocs" :key="doc.id" :doc="doc" />
        </div>
      </div>

      <!-- ============================================================ -->
      <!-- TAB 4: 阅读足迹与本地批注工作区                                -->
      <!-- ============================================================ -->
      <div v-else-if="activeTab === 'workspace'" class="subview-stack">
        <div class="topic-banner-card">
          <div class="topic-banner-top">
            <div class="topic-banner-title">
              <span class="ui-badge tone-blue">本地隐私存储</span>
              <h1>阅读足迹与我的批注</h1>
            </div>
            <button
              v-if="recentDocEntries.length > 0"
              type="button"
              class="btn-soft"
              @click="clearRecentReadings"
            >
              清空阅读记录
            </button>
          </div>
          <p class="topic-banner-summary">
            您的阅读页码进度与所有 PDF 高亮、框选、画笔、便签均保存在当前浏览器的本地存储与 <code>IndexedDB</code> 中，不上传任何服务器。进入任一标准阅读页即可备份导出 JSON 或合成导出带批注的 PDF 文件。
          </p>
        </div>

        <section v-if="annotatedDocEntries.length > 0" class="section-block">
          <div class="section-head">
            <div class="section-title-group">
              <h2>已添加本地批注的标准</h2>
              <span class="ui-badge tone-blue mono">{{ annotatedDocEntries.length }} 份文献 · 共 {{ totalAnnotationCount }} 条批注</span>
            </div>
          </div>
          <div class="ledger-card">
            <DocListItem v-for="item in annotatedDocEntries" :key="item.doc.id" :doc="item.doc" />
          </div>
        </section>

        <section v-if="recentDocEntries.length > 0" class="section-block">
          <div class="section-head">
            <div class="section-title-group">
              <h2>最近阅读记录</h2>
              <span class="ui-badge tone-slate mono">{{ recentDocEntries.length }} 份</span>
            </div>
          </div>
          <div class="ledger-card">
            <DocListItem v-for="item in recentDocEntries" :key="item.doc.id" :doc="item.doc" />
          </div>
        </section>

        <div v-if="annotatedDocEntries.length === 0 && recentDocEntries.length === 0" class="state-card">
          <p>尚无最近阅读或本地批注记录。</p>
          <button type="button" class="btn-primary" style="margin-top: 14px" @click="switchTab('overview')">
            前往主页导览挑选标准 →
          </button>
        </div>
      </div>

      <!-- ============================================================ -->
      <!-- TAB 5: 全部标准检索文库（带分类胶囊、排序、双视图与清晰分页）   -->
      <!-- ============================================================ -->
      <div v-else class="subview-stack">
        <div class="library-search-card">
          <div class="lib-search-top">
            <SearchBar
              v-model="query"
              placeholder="输入标准号（如 GM/T 0009、GB/T 39786）、算法名、起草单位或正文关键词检索…"
              @update:model-value="onQueryChange"
            />
            <div class="quick-chips-row">
              <span class="chips-label">速查：</span>
              <button
                v-for="preset in QUICK_PRESETS"
                :key="preset.query"
                type="button"
                :class="['chip-btn', { active: query === preset.query }]"
                @click="applyPreset(preset.query)"
              >
                {{ preset.label }}
              </button>
              <button
                v-if="query || activeCategory !== 'all'"
                type="button"
                class="chip-reset"
                @click="resetLibraryFilters"
              >
                重置筛选
              </button>
            </div>
          </div>

          <div class="lib-cat-row">
            <CategoryFilter
              :model-value="activeCategory"
              :docs="matchedDocs"
              @update:model-value="onCategoryChange"
            />
          </div>
        </div>

        <!-- 当前选中分类的简要说明条 -->
        <div v-if="activeCategory !== 'all'" class="active-cat-banner">
          <span :class="['ui-badge', `tone-${activeCategoryMeta.tone}`]">{{ activeCategoryMeta.shortBadge }}</span>
          <strong>{{ activeCategoryMeta.label }}：</strong>
          <span>{{ activeCategoryMeta.desc }}</span>
        </div>

        <div class="library-toolbar">
          <div class="lib-result-info">
            <span>共找到 <strong class="mono">{{ filteredDocs.length }}</strong> 份标准文献</span>
            <span v-if="query.trim()" class="query-badge">关键词：“{{ query.trim() }}”</span>
            <span v-if="totalLibPages > 1" class="page-hint mono">· 第 {{ libPage }} / {{ totalLibPages }} 页</span>
          </div>

          <div class="lib-controls">
            <select v-model="sortBy" class="lib-select" aria-label="排序方式">
              <option v-if="query.trim()" value="default">按检索相关度</option>
              <option :value="query.trim() ? 'code' : 'default'">按标准编号排序</option>
              <option value="year-desc">发布年份（新 → 旧）</option>
              <option value="year-asc">发布年份（旧 → 新）</option>
              <option value="pages">页数（多 → 少）</option>
            </select>

            <div class="view-mode-toggle">
              <button
                type="button"
                :class="['vm-btn', { active: viewMode === 'card' }]"
                @click="viewMode = 'card'"
              >
                封面卡片
              </button>
              <button
                type="button"
                :class="['vm-btn', { active: viewMode === 'list' }]"
                @click="viewMode = 'list'"
              >
                台账列表
              </button>
            </div>
          </div>
        </div>

        <div v-if="filteredDocs.length === 0" class="state-card">
          <p>未找到匹配的标准文献，可尝试缩短关键词或切换至“全部类别”。</p>
          <button type="button" class="btn-outline" style="margin-top: 12px" @click="resetLibraryFilters">
            清空筛选条件
          </button>
        </div>

        <div v-else-if="viewMode === 'card'" class="card-grid">
          <DocCard v-for="doc in pagedLibraryDocs" :key="doc.id" :doc="doc" />
        </div>

        <div v-else class="ledger-card">
          <div class="ledger-head">
            <span>分类与编号</span>
            <span>标准名称与领域标识</span>
            <span>状态</span>
            <span class="align-right">发布日期</span>
            <span class="align-right">页数</span>
          </div>
          <DocListItem v-for="doc in pagedLibraryDocs" :key="doc.id" :doc="doc" />
        </div>

        <!-- 分页控制器（每页 36 份，清爽不冗长） -->
        <div v-if="totalLibPages > 1" class="pagination-bar">
          <button
            type="button"
            class="page-btn"
            :disabled="libPage <= 1"
            @click="goLibPage(libPage - 1)"
          >
            ← 上一页
          </button>
          <div class="page-numbers">
            <button
              v-for="p in visiblePageNumbers"
              :key="p"
              type="button"
              :class="['page-num-btn', 'mono', { active: p === libPage }]"
              @click="goLibPage(p)"
            >
              {{ p }}
            </button>
          </div>
          <button
            type="button"
            class="page-btn"
            :disabled="libPage >= totalLibPages"
            @click="goLibPage(libPage + 1)"
          >
            下一页 →
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import SearchBar from '../components/SearchBar.vue'
import CategoryFilter from '../components/CategoryFilter.vue'
import DocCard from '../components/DocCard.vue'
import DocListItem from '../components/DocListItem.vue'
import { useManifest } from '../composables/useManifest'
import { useSearch } from '../composables/useSearch'
import { useReadingWorkspace } from '../composables/useReadingWorkspace'
import {
  CRYPTO_TOPICS,
  getCategoryMeta,
  isDeprecatedDoc,
  isLatest2025Doc,
  ORDERED_CATEGORY_CARDS,
  type BadgeTone,
} from '../utils/docMeta'
import type { DocEntry } from '../types'

type PortalTab = 'overview' | 'topics' | 'latest' | 'library' | 'workspace'

const PAGE_SIZE = 36

const QUICK_PRESETS = [
  { label: 'SM2', query: 'SM2' },
  { label: 'SM3', query: 'SM3' },
  { label: 'SM4', query: 'SM4' },
  { label: 'SM9', query: 'SM9' },
  { label: '祖冲之 ZUC', query: '祖冲之' },
  { label: 'GB/T 39786 密评', query: '39786' },
  { label: 'GM/Y 5001 指南', query: '5001' },
  { label: 'GM/T 0009', query: '0009' },
  { label: 'GM/T 0018 SDF', query: '0018' },
]

const ECOSYSTEM_SITES: Array<{
  name: string
  domain: string
  href: string
  badge: string
  tone: BadgeTone
  desc: string
}> = [
  {
    name: 'GMKit 国密双栈工具库',
    domain: 'gmkit.cn',
    href: 'https://gmkit.cn',
    badge: 'Java & TypeScript',
    tone: 'green',
    desc: '本库标准对应的 Java 与 TypeScript 多语言实现，内置跨语言共享标准测试向量、在线验签加密 Studio 与参数手册。',
  },
  {
    name: '尺素工作台 · 尺素 API',
    domain: 'api.oldletter.cn',
    href: 'https://api.oldletter.cn',
    badge: 'REST & MCP 平台',
    tone: 'blue',
    desc: '离线可控的国标数据与算法服务工作台，集成保结构脱敏、空间大地测量、法定调休日历与 Streamable HTTP MCP。',
  },
  {
    name: '沐木技术博客',
    domain: 'oldletter.cn',
    href: 'https://oldletter.cn',
    badge: '密码与架构专栏',
    tone: 'indigo',
    desc: '涵盖密码学可证明安全、国密双证书与数字信封、政企商密密评改造实践及分布式系统的深度工程手记。',
  },
]

const route = useRoute()
const router = useRouter()
const { manifest, loading, error } = useManifest()
const { search, loadIndex } = useSearch()
const {
  recentReadings,
  annotationCounts,
  totalAnnotationCount,
  workspaceCount,
  clearRecentReadings,
} = useReadingWorkspace()

const query = ref('')
const activeCategory = ref('all')
const selectedTopicId = ref(CRYPTO_TOPICS[0].id)
const sortBy = ref<'default' | 'code' | 'year-desc' | 'year-asc' | 'pages'>('default')
const viewMode = ref<'card' | 'list'>('card')
const libPage = ref(1)

const activeTab = computed<PortalTab>(() => {
  const rawTab = typeof route.query.tab === 'string' ? route.query.tab : ''
  if (
    rawTab === 'overview' ||
    rawTab === 'topics' ||
    rawTab === 'latest' ||
    rawTab === 'library' ||
    rawTab === 'workspace'
  ) {
    return rawTab
  }
  const q = typeof route.query.q === 'string' ? route.query.q.trim() : ''
  const cat = typeof route.query.cat === 'string' ? route.query.cat.trim() : ''
  if (q || cat) return 'library'
  return 'overview'
})

watch(
  () => [route.query.q, route.query.cat, route.query.topic],
  ([qVal, catVal, topicVal]) => {
    const q = typeof qVal === 'string' ? qVal : ''
    if (q !== query.value) {
      query.value = q
      if (q.trim()) loadIndex()
    }
    const cat = typeof catVal === 'string' && catVal ? catVal : 'all'
    if (cat !== activeCategory.value) {
      activeCategory.value = cat
    }
    if (typeof topicVal === 'string' && CRYPTO_TOPICS.some((t) => t.id === topicVal)) {
      selectedTopicId.value = topicVal
    }
    libPage.value = 1
  },
  { immediate: true }
)

onMounted(() => {
  document.title = '密码标准工作台 — 中国商用密码国标与行标导览检索 | bz.gmkit.cn'
})

const docById = computed(() => {
  const m = new Map<string, DocEntry>()
  for (const d of manifest.value) m.set(d.id, d)
  return m
})

const totalPages = computed(() =>
  manifest.value.reduce((sum, doc) => sum + (doc.pageCount || 0), 0)
)

const categoryCounts = computed(() => {
  const m: Record<string, number> = {}
  for (const doc of manifest.value) {
    m[doc.category] = (m[doc.category] || 0) + 1
  }
  return m
})

function compareByCode(a: DocEntry, b: DocEntry): number {
  const aHasCode = a.standardCode ? 0 : 1
  const bHasCode = b.standardCode ? 0 : 1
  if (aHasCode !== bHasCode) return aHasCode - bHasCode
  if (a.standardCode && b.standardCode) {
    const cmp = a.standardCode.localeCompare(b.standardCode, 'zh-CN', {
      numeric: true,
      sensitivity: 'base',
    })
    if (cmp !== 0) return cmp
  }
  return a.title.localeCompare(b.title, 'zh-CN', { numeric: true, sensitivity: 'base' })
}

const latest2025Docs = computed(() =>
  manifest.value
    .filter((d) => isLatest2025Doc(d) && !isDeprecatedDoc(d))
    .sort((a, b) => {
      // 将 GM/Y 5001-2025 使用指南置顶展示
      const a5001 = a.standardCode.includes('5001') ? 0 : 1
      const b5001 = b.standardCode.includes('5001') ? 0 : 1
      if (a5001 !== b5001) return a5001 - b5001
      return compareByCode(a, b)
    })
)

const recentYearsDocs = computed(() =>
  manifest.value
    .filter((d) => !isDeprecatedDoc(d) && (d.year === '2025' || d.year === '2024' || d.year === '2023'))
    .sort((a, b) => b.year.localeCompare(a.year) || compareByCode(a, b))
)

const VIEW_TABS = computed<Array<{ id: PortalTab; label: string; count: string; tone: string }>>(() => [
  { id: 'overview', label: '主页导览', count: '', tone: '' },
  { id: 'topics', label: '核心国密专题', count: `${CRYPTO_TOPICS.length}`, tone: 'green' },
  { id: 'latest', label: '2025–2026 新标', count: latest2025Docs.value.length ? `${latest2025Docs.value.length}` : 'NEW', tone: 'amber' },
  { id: 'library', label: '全部标准检索', count: manifest.value.length ? String(manifest.value.length) : '334', tone: '' },
  { id: 'workspace', label: '阅读足迹与批注', count: workspaceCount.value ? String(workspaceCount.value) : '', tone: 'blue' },
])

const visibleCategoryCards = computed(() =>
  ORDERED_CATEGORY_CARDS.filter(
    (cat) => cat.slug !== 'gbt-deprecated' || (categoryCounts.value['gbt-deprecated'] || 0) > 0
  )
)

const topicDocCounts = computed(() => {
  const m: Record<string, number> = {}
  for (const topic of CRYPTO_TOPICS) {
    m[topic.id] = manifest.value.filter((d) => !isDeprecatedDoc(d) && topic.match(d)).length
  }
  return m
})

const selectedTopic = computed(
  () => CRYPTO_TOPICS.find((t) => t.id === selectedTopicId.value) || CRYPTO_TOPICS[0]
)

const topicMatchedDocs = computed(() =>
  manifest.value
    .filter((d) => selectedTopic.value.match(d))
    .sort((a, b) => {
      const depDiff = Number(isDeprecatedDoc(a)) - Number(isDeprecatedDoc(b))
      if (depDiff !== 0) return depDiff
      return compareByCode(a, b)
    })
)

const recentDocEntries = computed(() =>
  recentReadings.value
    .map((r) => {
      const doc = docById.value.get(r.docId)
      if (!doc) return null
      return {
        doc,
        page: r.page,
        totalPages: r.totalPages || doc.pageCount,
        notes: annotationCounts.value[doc.id] || 0,
      }
    })
    .filter((x): x is NonNullable<typeof x> => Boolean(x))
)

const annotatedDocEntries = computed(() =>
  Object.entries(annotationCounts.value)
    .filter(([, count]) => count > 0)
    .map(([id, count]) => {
      const doc = docById.value.get(id)
      if (!doc) return null
      const rec = recentReadings.value.find((r) => r.docId === id)
      return {
        doc,
        page: rec?.page || 0,
        totalPages: rec?.totalPages || doc.pageCount,
        notes: count,
      }
    })
    .filter((x): x is NonNullable<typeof x> => Boolean(x))
)

const workspacePreviewList = computed(() => {
  const seen = new Set<string>()
  const list: typeof recentDocEntries.value = []
  for (const item of [...annotatedDocEntries.value, ...recentDocEntries.value]) {
    if (!seen.has(item.doc.id)) {
      seen.add(item.doc.id)
      list.push(item)
    }
    if (list.length >= 4) break
  }
  return list
})

const recommendedEntryDoc = computed(() => {
  if (recentDocEntries.value.length > 0) {
    const r = recentDocEntries.value[0]
    return {
      doc: r.doc,
      tag: '继续阅读',
      tone: 'blue' as BadgeTone,
      label: `${r.doc.standardCode || ''} ${r.doc.title}（第 ${r.page} 页）`.trim(),
    }
  }
  const guide5001 = manifest.value.find((d) => d.standardCode.includes('5001-2025'))
  if (guide5001) {
    return {
      doc: guide5001,
      tag: '入门必读',
      tone: 'green' as BadgeTone,
      label: `${guide5001.standardCode} ${guide5001.title}`,
    }
  }
  const gb39786 = manifest.value.find((d) => d.standardCode.includes('39786'))
  if (gb39786) {
    return {
      doc: gb39786,
      tag: '密评核心',
      tone: 'amber' as BadgeTone,
      label: `${gb39786.standardCode} ${gb39786.title}`,
    }
  }
  return null
})

const activeCategoryMeta = computed(() => getCategoryMeta(activeCategory.value))

const matchedDocs = computed<DocEntry[]>(() => {
  const trimmed = query.value.trim()
  return trimmed ? search(trimmed, manifest.value) : manifest.value
})

const filteredDocs = computed(() => {
  const hasQuery = Boolean(query.value.trim())
  const base =
    activeCategory.value === 'all'
      ? [...matchedDocs.value]
      : matchedDocs.value.filter((d) => d.category === activeCategory.value)

  if (hasQuery && sortBy.value === 'default') {
    return base
  }

  base.sort((a, b) => {
    switch (sortBy.value) {
      case 'year-desc': {
        if (!a.year && b.year) return 1
        if (a.year && !b.year) return -1
        if (a.year !== b.year) return b.year.localeCompare(a.year)
        return compareByCode(a, b)
      }
      case 'year-asc': {
        if (!a.year && b.year) return 1
        if (a.year && !b.year) return -1
        if (a.year !== b.year) return a.year.localeCompare(b.year)
        return compareByCode(a, b)
      }
      case 'pages':
        return b.pageCount - a.pageCount || compareByCode(a, b)
      case 'code':
      default:
        return compareByCode(a, b)
    }
  })

  return base
})

const totalLibPages = computed(() => Math.max(1, Math.ceil(filteredDocs.value.length / PAGE_SIZE)))

const pagedLibraryDocs = computed(() => {
  const safePage = Math.min(libPage.value, totalLibPages.value)
  const start = (safePage - 1) * PAGE_SIZE
  return filteredDocs.value.slice(start, start + PAGE_SIZE)
})

const visiblePageNumbers = computed(() => {
  const total = totalLibPages.value
  const cur = libPage.value
  const pages: number[] = []
  const start = Math.max(1, cur - 3)
  const end = Math.min(total, start + 6)
  for (let p = Math.max(1, end - 6); p <= end; p += 1) {
    pages.push(p)
  }
  return pages
})

function switchTab(tab: PortalTab) {
  window.scrollTo({ top: 0, behavior: 'smooth' })
  if (tab === 'overview') {
    router.push({ path: '/', query: {} })
  } else if (tab === 'library') {
    const q: Record<string, string> = { tab: 'library' }
    if (activeCategory.value !== 'all') q.cat = activeCategory.value
    if (query.value.trim()) q.q = query.value.trim()
    router.push({ path: '/', query: q })
  } else {
    router.push({ path: '/', query: { tab } })
  }
}

function openLibraryCategory(slug: string) {
  window.scrollTo({ top: 0, behavior: 'smooth' })
  router.push({
    path: '/',
    query: {
      tab: 'library',
      ...(slug !== 'all' ? { cat: slug } : {}),
    },
  })
}

function openTopicDetail(topicId: string) {
  selectedTopicId.value = topicId
  window.scrollTo({ top: 0, behavior: 'smooth' })
  router.push({ path: '/', query: { tab: 'topics', topic: topicId } })
}

function selectTopic(topicId: string) {
  selectedTopicId.value = topicId
  router.replace({ path: '/', query: { tab: 'topics', topic: topicId } })
}

function jumpToSearch(qText: string) {
  loadIndex()
  window.scrollTo({ top: 0, behavior: 'smooth' })
  router.push({ path: '/', query: { tab: 'library', q: qText } })
}

function onQueryChange(val: string) {
  libPage.value = 1
  if (val.trim()) loadIndex()
  const q: Record<string, string> = { tab: 'library' }
  if (activeCategory.value !== 'all') q.cat = activeCategory.value
  if (val.trim()) q.q = val.trim()
  router.replace({ path: '/', query: q })
}

function onCategoryChange(cat: string) {
  activeCategory.value = cat
  libPage.value = 1
  const q: Record<string, string> = { tab: 'library' }
  if (cat !== 'all') q.cat = cat
  if (query.value.trim()) q.q = query.value.trim()
  router.replace({ path: '/', query: q })
}

function applyPreset(nextQ: string) {
  activeCategory.value = 'all'
  sortBy.value = 'default'
  query.value = nextQ
  libPage.value = 1
  if (nextQ.trim()) loadIndex()
  router.replace({
    path: '/',
    query: nextQ.trim() ? { tab: 'library', q: nextQ.trim() } : { tab: 'library' },
  })
}

function resetLibraryFilters() {
  query.value = ''
  activeCategory.value = 'all'
  sortBy.value = 'default'
  libPage.value = 1
  router.replace({ path: '/', query: { tab: 'library' } })
}

function goLibPage(p: number) {
  libPage.value = Math.max(1, Math.min(totalLibPages.value, p))
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
</script>

<style scoped>
.portal-page {
  min-height: 100%;
}

/* 顶部工作区二级 Tab 切换条 */
.portal-tabs-bar {
  background: var(--surface);
  border-bottom: 1px solid var(--border-subtle);
}

.portal-tabs-inner {
  max-width: 1240px;
  margin: 0 auto;
  padding: 0 28px;
  display: flex;
  align-items: center;
  gap: 6px;
  overflow-x: auto;
  scrollbar-width: none;
}

.portal-tabs-inner::-webkit-scrollbar {
  display: none;
}

.p-tab {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  height: 46px;
  padding: 0 14px;
  border: none;
  background: transparent;
  font-size: var(--text-base);
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.15s ease;
}

.p-tab::after {
  content: "";
  position: absolute;
  left: 12px;
  right: 12px;
  bottom: 0;
  height: 2.5px;
  border-radius: 3px 3px 0 0;
  background: transparent;
  transition: background-color 0.15s ease;
}

.p-tab:hover {
  color: var(--ink);
}

.p-tab.active {
  color: var(--brand);
  font-weight: var(--fw-semibold);
}

.p-tab.active::after {
  background: var(--brand);
}

.p-tab-badge {
  padding: 2px 6px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: var(--fw-semibold);
  background: var(--bg-subtle);
  color: var(--ink-muted);
}

.p-tab.active .p-tab-badge:not([class*="tone-"]) {
  background: var(--brand-soft);
  color: var(--brand);
}

/* 主舞台容器 */
.portal-container {
  max-width: 1240px;
  margin: 0 auto;
  padding: 26px 28px 60px;
}

.overview-stack,
.subview-stack {
  display: flex;
  flex-direction: column;
  gap: 28px;
}

/* 1. 门户头区 + 右侧馆藏台卡 */
.hero-section {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 376px;
  gap: 28px;
  align-items: center;
  padding-bottom: 24px;
  border-bottom: 1px solid var(--border-subtle);
}

.hero-main {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.hero-eyebrow {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
}

.eyebrow-mark {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  background: var(--brand);
  color: #ffffff;
  font-size: 12px;
  font-weight: var(--fw-bold);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.eyebrow-sep {
  color: var(--border-strong);
}

.hero-title {
  font-size: var(--text-2xl);
  font-weight: var(--fw-bold);
  letter-spacing: -0.02em;
  line-height: 1.25;
  color: var(--ink);
}

.hero-desc {
  font-size: var(--text-base);
  line-height: 1.72;
  color: var(--ink-secondary);
}

.hero-desc strong {
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.hero-actions {
  margin-top: 4px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.btn-primary,
.btn-outline,
.btn-soft {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  height: 38px;
  padding: 0 16px;
  border-radius: 10px;
  font-size: var(--text-sm);
  font-weight: var(--fw-semibold);
  cursor: pointer;
  transition: all 0.15s ease;
}

.btn-primary {
  border: 1px solid var(--brand);
  background: var(--brand);
  color: #ffffff;
  box-shadow: 0 6px 16px rgba(15, 107, 97, 0.18);
}

.btn-primary:hover {
  background: var(--brand-hover);
  border-color: var(--brand-hover);
  transform: translateY(-1px);
}

.btn-outline {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink);
}

.btn-outline:hover {
  border-color: var(--brand-border);
  color: var(--brand);
  background: var(--surface-soft);
}

.btn-soft {
  border: 1px solid transparent;
  background: var(--bg-subtle);
  color: var(--ink-secondary);
}

.btn-soft:hover {
  background: var(--surface-hover);
  color: var(--brand);
}

/* 右侧馆藏档案台卡 */
.archive-desk-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.desk-card-bar {
  height: 4px;
  background: linear-gradient(90deg, var(--brand), #1d8f81, var(--tone-blue));
}

.desk-card-body {
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.desk-card-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}

.desk-total {
  display: flex;
  align-items: center;
  gap: 12px;
}

.desk-big-num {
  font-size: 36px;
  font-weight: var(--fw-bold);
  line-height: 1;
  letter-spacing: -0.03em;
  color: var(--ink);
}

.desk-total-copy {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.desk-total-sub {
  font-size: 12px;
  color: var(--ink-muted);
}

.desk-total-copy strong {
  font-size: var(--text-sm);
  color: var(--ink);
}

.desk-breakdown {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.breakdown-cell {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 10px;
  border: 1px solid var(--border-subtle);
  border-radius: 9px;
  background: var(--surface-soft);
  font-size: 12px;
  cursor: pointer;
  transition: border-color 0.14s ease, background-color 0.14s ease;
}

.breakdown-cell:hover {
  border-color: var(--brand-border);
  background: var(--brand-soft);
}

.cell-head {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--ink-secondary);
}

.c-dot {
  width: 6.5px;
  height: 6.5px;
  border-radius: 999px;
}

.dot-blue { background: var(--tone-blue); }
.dot-green { background: var(--tone-green); }
.dot-cyan { background: var(--tone-cyan); }
.dot-amber { background: var(--tone-amber); }

.desk-card-foot {
  padding-top: 12px;
  border-top: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  color: var(--ink-secondary);
}

.foot-tag {
  flex-shrink: 0;
}

.foot-doc-title {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: var(--fw-medium);
}

.desk-card-foot:hover .foot-doc-title,
.desk-card-foot:hover .foot-arrow {
  color: var(--brand);
}

/* 2. 三栏体系简介卡 */
.intro-strip-card {
  padding: 20px 22px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
}

.intro-strip-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-subtle);
}

.intro-strip-head h2 {
  font-size: var(--text-md);
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.intro-strip-head p {
  margin-top: 2px;
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

.quick-search-pills {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}

.pills-caption {
  font-size: 12px;
  color: var(--ink-faint);
}

.mini-jump-pill {
  height: 26px;
  padding: 0 10px;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: var(--surface-soft);
  font-size: 12px;
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: all 0.14s ease;
}

.mini-jump-pill:hover {
  border-color: var(--brand);
  background: var(--brand-soft);
  color: var(--brand);
}

.intro-three-cols {
  margin-top: 16px;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.intro-col {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.intro-col + .intro-col {
  padding-left: 20px;
  border-left: 1px solid var(--border-subtle);
}

.intro-col h3 {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: var(--text-base);
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.intro-col p {
  font-size: var(--text-xs);
  line-height: 1.68;
  color: var(--ink-muted);
}

.intro-col strong {
  color: var(--ink-secondary);
  font-weight: var(--fw-semibold);
}

.intro-col code {
  padding: 1px 5px;
  border-radius: 4px;
  background: var(--bg-subtle);
  color: var(--ink-secondary);
  font-size: 11.5px;
}

/* 通用分区区块头 */
.section-block {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
}

.section-title-group {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.section-title-group h2 {
  font-size: 17px;
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.section-sub {
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

.section-more-btn {
  border: none;
  background: transparent;
  font-size: var(--text-xs);
  font-weight: var(--fw-semibold);
  color: var(--brand);
  cursor: pointer;
}

.section-more-btn:hover {
  text-decoration: underline;
}

/* 最近阅读迷你架 */
.recent-shelf {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px;
}

.recent-mini-card {
  padding: 13px 15px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  display: flex;
  flex-direction: column;
  gap: 6px;
  transition: border-color 0.14s ease, box-shadow 0.14s ease;
}

.recent-mini-card:hover {
  border-color: var(--brand-border);
  box-shadow: var(--shadow-sm);
}

.recent-mini-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.recent-code {
  font-size: 12px;
  font-weight: var(--fw-semibold);
  color: var(--brand);
}

.recent-badges {
  display: flex;
  gap: 5px;
}

.recent-mini-title {
  font-size: var(--text-sm);
  font-weight: var(--fw-semibold);
  color: var(--ink);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 4. 六大核心专题矩阵卡片（对齐尺素工作台 Primary Studios 质感） */
.topics-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.topic-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 18px 20px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s ease;
}

.topic-card:hover {
  border-color: var(--brand-border);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.topic-card-main {
  cursor: pointer;
}

.topic-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.topic-icon-badge {
  display: inline-flex;
  align-items: center;
  gap: 9px;
}

.topic-count {
  font-size: 12px;
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
}

.topic-card:hover .topic-count,
.topic-card:hover .topic-title {
  color: var(--brand);
}

.topic-title {
  margin-top: 13px;
  font-size: var(--text-md);
  font-weight: var(--fw-semibold);
  color: var(--ink);
  transition: color 0.14s ease;
}

.topic-desc {
  margin-top: 6px;
  font-size: var(--text-xs);
  line-height: 1.62;
  color: var(--ink-muted);
}

.topic-pills {
  margin-top: 15px;
  padding-top: 12px;
  border-top: 1px solid var(--border-subtle);
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.topic-pill {
  height: 25px;
  padding: 0 9px;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: var(--surface-soft);
  font-size: 11.5px;
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: all 0.14s ease;
}

.topic-pill:hover {
  border-color: var(--brand);
  background: var(--brand-soft);
  color: var(--brand);
}

/* 6. 七大馆藏分类导览卡 */
.cat-cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(265px, 1fr));
  gap: 14px;
}

.cat-overview-card {
  padding: 16px 18px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  text-align: left;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 7px;
  transition: border-color 0.15s ease, box-shadow 0.15s ease, transform 0.15s ease;
}

.cat-overview-card:hover {
  border-color: var(--brand-border);
  box-shadow: var(--shadow-sm);
  transform: translateY(-1px);
}

.cat-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
}

.cat-card-num {
  font-size: 12px;
  color: var(--ink-muted);
}

.cat-overview-card:hover .cat-card-num,
.cat-overview-card:hover .cat-card-title {
  color: var(--brand);
}

.cat-card-title {
  font-size: var(--text-base);
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.cat-card-desc {
  font-size: 12.5px;
  line-height: 1.58;
  color: var(--ink-muted);
}

/* 7. 配套生态卡 */
.eco-cards-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.eco-card {
  padding: 16px 18px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.eco-card:hover {
  border-color: var(--brand-border);
  box-shadow: var(--shadow-sm);
}

.eco-card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}

.eco-name-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.eco-name-row strong {
  font-size: var(--text-base);
  color: var(--ink);
}

.eco-card:hover .eco-name-row strong {
  color: var(--brand);
}

.eco-domain {
  font-size: 11.5px;
  color: var(--ink-faint);
}

.eco-desc {
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--ink-muted);
}

/* 子视图：专题切换、检索栏、表格与网格 */
.topic-switcher-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.topic-tab-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  height: 36px;
  padding: 0 14px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface);
  font-size: var(--text-sm);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: all 0.14s ease;
}

.topic-tab-pill:hover {
  border-color: var(--border-strong);
  color: var(--ink);
}

.topic-tab-pill.active {
  border-color: var(--brand);
  background: var(--brand);
  color: #ffffff;
  font-weight: var(--fw-semibold);
}

.topic-tab-count {
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--bg-subtle);
  font-size: 11px;
  color: var(--ink-muted);
}

.topic-tab-pill.active .topic-tab-count {
  background: rgba(255, 255, 255, 0.2);
  color: #ffffff;
}

.topic-banner-card,
.library-search-card {
  padding: 20px 22px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.topic-banner-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.topic-banner-title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.topic-banner-title h1 {
  font-size: 20px;
  font-weight: var(--fw-bold);
  color: var(--ink);
}

.topic-banner-summary {
  font-size: var(--text-sm);
  line-height: 1.68;
  color: var(--ink-secondary);
}

.topic-banner-guide {
  padding: 10px 14px;
  border-radius: 9px;
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
  font-size: var(--text-xs);
  line-height: 1.6;
  color: var(--ink-secondary);
}

.topic-banner-guide strong {
  color: var(--brand);
}

.lib-search-top {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.quick-chips-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}

.chips-label {
  font-size: 12px;
  color: var(--ink-faint);
}

.chip-btn {
  height: 26px;
  padding: 0 10px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--surface-soft);
  font-size: 12px;
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: all 0.14s ease;
}

.chip-btn:hover {
  border-color: var(--brand);
  color: var(--brand);
}

.chip-btn.active {
  border-color: var(--brand);
  background: var(--brand);
  color: #ffffff;
}

.chip-reset {
  height: 26px;
  padding: 0 8px;
  border: none;
  background: transparent;
  font-size: 12px;
  color: var(--brand);
  cursor: pointer;
}

.chip-reset:hover {
  text-decoration: underline;
}

.lib-cat-row {
  padding-top: 10px;
  border-top: 1px solid var(--border-subtle);
}

.active-cat-banner {
  padding: 11px 16px;
  border-radius: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  font-size: var(--text-xs);
  color: var(--ink-secondary);
}

.library-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.lib-result-info {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  font-size: var(--text-sm);
  color: var(--ink-muted);
}

.lib-result-info strong {
  color: var(--ink);
}

.query-badge {
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 12px;
  font-weight: var(--fw-medium);
}

.page-hint {
  font-size: 12px;
  color: var(--ink-faint);
}

.lib-controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

.lib-select {
  height: 34px;
  padding: 0 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
}

.view-mode-toggle {
  display: inline-flex;
  padding: 2px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--bg-subtle);
}

.vm-btn {
  height: 28px;
  padding: 0 11px;
  border: none;
  border-radius: 6px;
  background: transparent;
  font-size: 12px;
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
  cursor: pointer;
  transition: all 0.14s ease;
}

.vm-btn.active {
  background: var(--surface);
  color: var(--brand);
  font-weight: var(--fw-semibold);
  box-shadow: var(--shadow-xs);
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}

.ledger-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  box-shadow: var(--shadow-xs);
}

.ledger-head {
  display: grid;
  grid-template-columns: 214px minmax(0, 1fr) 82px 104px 72px;
  gap: 14px;
  padding: 10px 16px;
  background: var(--surface-soft);
  border-bottom: 1px solid var(--border-subtle);
  font-size: 11.5px;
  font-weight: var(--fw-semibold);
  color: var(--ink-faint);
}

.align-right {
  text-align: right;
}

.pagination-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 8px;
  padding-top: 8px;
}

.page-btn,
.page-num-btn {
  height: 34px;
  padding: 0 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: all 0.14s ease;
}

.page-num-btn {
  min-width: 34px;
  padding: 0 8px;
}

.page-btn:hover:not(:disabled),
.page-num-btn:hover {
  border-color: var(--brand);
  color: var(--brand);
}

.page-num-btn.active {
  border-color: var(--brand);
  background: var(--brand);
  color: #ffffff;
  font-weight: var(--fw-semibold);
}

.page-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.state-card {
  padding: 56px 20px;
  background: var(--surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius);
  text-align: center;
  font-size: var(--text-base);
  color: var(--ink-muted);
}

.state-card.is-error {
  color: var(--danger);
}

@media (max-width: 1120px) {
  .hero-section {
    grid-template-columns: 1fr;
  }

  .topics-grid,
  .eco-cards-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .intro-three-cols {
    grid-template-columns: 1fr;
    gap: 14px;
  }

  .intro-col + .intro-col {
    padding-left: 0;
    padding-top: 14px;
    border-left: none;
    border-top: 1px solid var(--border-subtle);
  }
}

@media (max-width: 720px) {
  .portal-tabs-inner {
    padding: 0 14px;
  }

  .p-tab {
    height: 42px;
    padding: 0 10px;
    font-size: var(--text-sm);
  }

  .portal-container {
    padding: 18px 14px 44px;
  }

  .hero-title {
    font-size: 22px;
  }

  .topics-grid,
  .eco-cards-grid {
    grid-template-columns: 1fr;
  }

  .ledger-head {
    display: none;
  }

  .card-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }
}
</style>
