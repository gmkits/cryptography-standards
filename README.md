# cryptography-standards

## 项目简介

该仓库收录了多种密码学标准，主要包括中国的商用密码（SM系列）以及其他常见的密码学标准，如中国密码国家标准、行业标准等。

**项目目的：** 为密码学开发者和研究人员提供便捷的标准文档参考资源，促进密码学技术的学习、研究和实现。

## 在线阅读与批注文档站

- **在线站点**：[https://bz.gmkit.cn](https://bz.gmkit.cn)
- 支持按标准编号、算法名、起草单位检索，支持 **PDF.js 原生流式阅读**、**文本选择复制**、**站内本地持久化批注**（高亮 / 矩形框选 / 自由画笔 / 文字便签，自动保存于浏览器 IndexedDB）以及 **一键导出带批注的 PDF 文件**。

## 目录结构

本仓库按标准性质与状态划分为 **7 个分类目录**（共收录 **311 份** PDF 标准文档）：

- **GBT 密码国家标准** — 中国密码国家标准文档（`GB/T` 系列，93 份）
- **GMT 密码行业标准（现行）** — 现行有效的推荐性密码行业标准（`GM/T` 系列，160 份，已同步至 2025 版）
- **GMZ 密码行业指导性标准** — 密码行业指导性标准化技术文件（`GM/Z` 系列，1 份）
- **GMY 密码行业研究报告** — 密码行业标准化研究类报告与使用指南（`GM/Y` 系列，16 份，含 2025 版《密码标准使用指南》）
- **GMT 密码行业标准（废止）** — 已废止或已被新版替代的历史行业标准（19 份，供历史对照参考）
- **公开文档** — 其他公开密码学标准与算法草案（7 份）
- **英文标准** — 国密算法（SM2 / SM3 / SM4 / SM9 / ZUC）英文版标准文档（15 份）

## 包含的核心算法标准

### 1. 国密标准（SM 与祖冲之系列）

- **SM2**: 公钥密码算法 - 基于椭圆曲线密码（ECC）的非对称加密与签名算法（`GM/T 0003`、`GB/T 32918`）
- **SM3**: 密码杂凑算法 - 用于消息摘要与数据完整性校验（`GM/T 0004`、`GB/T 32905`）
- **SM4**: 分组密码算法 - 对称分组加密算法（`GM/T 0002`、`GB/T 32907`）
- **SM9**: 标识密码算法 - 基于身份的公钥密码算法（已更新至 `GM/T 0044.1~4-2025`、`GB/T 38635`）
- **ZUC**: 祖冲之序列密码算法（`GM/T 0001.1~3-2012`、`GM/T 0001.4-2024`、`GB/T 33133`）

### 2. 中国密码国家标准和行业标准

详见下表，包含 `GB/T` 国家标准与 `GM/T`、`GM/Z`、`GM/Y` 行业标准的对照。

---

## 标准一览表

<table class="xl65">
 <tbody>
  <tr > 
    <th colspan="4" >中国密码国家标准、行业标准一览表 ——更新时间：2026年12月30日</th>
  </tr> 
        <tr>
            <th colspan="2" class="xl65">密码国家标准</th>
            <th colspan="2" class="xl65">密码行业标准</th>
        </tr>
  <tr > 
   <th class="xl65">标准编号</th> 
   <th class="xl65">标准名称</th> 
   <th class="xl65">标准编号</th> 
   <th class="xl65">标准名称</th> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 33133.1-2016</td> 
   <td class="xl66">信息安全技术 祖冲之序列密码算法 第1部分：算法描述</td> 
   <td class="xl66">GM/T 0001.1-2012</td> 
   <td class="xl66">祖冲之序列密码算法 第1部分：算法描述</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 33133.2-2021</td> 
   <td class="xl66">信息安全技术 祖冲之序列密码算法 第2部分：保密性算法</td> 
   <td class="xl66">GM/T 0001.2-2012</td> 
   <td class="xl66">祖冲之序列密码算法 第2部分：基于祖冲之算法的机密性算法</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 33133.3-2021</td> 
   <td class="xl66">信息安全技术 祖冲之序列密码算法 第3部分：完整性算法</td> 
   <td class="xl66">GM/T 0001.3-2012</td> 
   <td class="xl66">祖冲之序列密码算法 第3部分：基于祖冲之算法的完整性算法</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0001.4-2024</td> 
   <td class="xl66">祖冲之序列密码算法 第4部分：鉴别式加密机制</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32907-2016</td> 
   <td class="xl66">信息安全技术 SM4分组密码算法</td> 
   <td class="xl66">GM/T 0002-2012</td> 
   <td class="xl66">SM4分组密码算法</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32918.1-2016</td> 
   <td class="xl66">信息安全技术 SM2圆曲线公钥密码算法 第1部分：总则</td> 
   <td class="xl66">GM/T 0003.1-2012</td> 
   <td class="xl66">SM2圆曲线公钥密码算法 第 1部分：总则</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32918.2-2016</td> 
   <td class="xl66">信息安全技术 SM2 圆曲线公钥密码算法 第2部分：数字签名算法</td> 
   <td class="xl66">GM/T 0003.2-2012</td> 
   <td class="xl66">SM2 圆曲线公钥密码算法 第2部分：数字签名算法</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32918.3-2016</td> 
   <td class="xl66">信息安全技术 SM2 圆曲线公钥密码算法 第3 部分：密钥交换协议</td> 
   <td class="xl66">GM/T 0003.3-2012</td> 
   <td class="xl66">SM2 圆曲线公钥密码算法 第3部分：密钥交换协议</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32918.4-2016</td> 
   <td class="xl66">信息安全技术 SM2 圆曲线公钥密码算法 第4部分：公钥加密算法</td> 
   <td class="xl66">GM/T 0003.4-2012</td> 
   <td class="xl66">SM2 圆曲线公钥密码算法 第4部分：公钥加密算法</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32918.5-2017</td> 
   <td class="xl66">信息安全技术 SM2 圆曲线公钥密码算法 第5部分：参数定义</td> 
   <td class="xl66">GM/T 0003.5-2012</td> 
   <td class="xl66">SM2 圆曲线公钥密码算法 第5部分：参数定义</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32905-2016</td> 
   <td class="xl66">信息安全技术 SM3 密码杂凑算法</td> 
   <td class="xl66">GM/T 0004-2012</td> 
   <td class="xl66">SM3 密码杂凑算法</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32915-2016</td> 
   <td class="xl66">信息安全技术 二元序列随机性检测方法</td> 
   <td class="xl66">GM/T 0005-2021</td> 
   <td class="xl66">随机性检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 33560-2017</td> 
   <td class="xl66">信息安全技术 密码应用标识规范</td> 
   <td class="xl66">GM/T 0006-2023</td> 
   <td class="xl66">密码应用标识规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0008-2012</td> 
   <td class="xl66">安全芯片密码检测准则</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 35276-2017</td> 
   <td class="xl66">信息安全技术 SM2密码算法使用规范</td> 
   <td class="xl66">GM/T 0009-2023</td> 
   <td class="xl66">SM2密码算法使用规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 35275-2017</td> 
   <td class="xl66">信息安全技术 SM2密码算法加密签名消息语法规范</td> 
   <td class="xl66">GM/T 0010-2023</td> 
   <td class="xl66">SM2 密码算法加密签名消息语法规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 29829-2022</td> 
   <td class="xl66">信息安全技术 可信计算密码支撑平台功能与接口规范</td> 
   <td class="xl66">GM/T 0011-2023</td> 
   <td class="xl66">可信计算 可信密码支撑平台功能与接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0012-2020</td> 
   <td class="xl66">可信计算 可信密码模块接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0013-2021</td> 
   <td class="xl66">可信计算 可信密码模块接口符合性测试规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0014-2023</td> 
   <td class="xl66">数字证书认证系统密码协议规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 20518-2018</td> 
   <td class="xl66">信息安全技术 公钥基础设施 数字证书格式</td> 
   <td class="xl66">GM/T 0015-2023</td> 
   <td class="xl66">基于SM2密码算法的数字证书格式规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 35291-2017</td> 
   <td class="xl66">信息安全技术 智能密码钥匙应用接口规范</td> 
   <td class="xl66">GM/T 0016-2023</td> 
   <td class="xl66">智能密码钥匙密码应用接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0017-2023</td> 
   <td class="xl66">智能密码钥匙密码应用接口数据格式规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 36322-2018</td> 
   <td class="xl66">信息安全技术 密码设备应用接口规范</td> 
   <td class="xl66">GM/T 0018-2023</td> 
   <td class="xl66">密码设备应用接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0019-2023</td> 
   <td class="xl66">通用密码服务接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0020-2023</td> 
   <td class="xl66">证书应用综合服务接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38556-2020</td> 
   <td class="xl66">信息安全技术 动态口令密码应用技术规范</td> 
   <td class="xl66">GM/T 0021-2023</td> 
   <td class="xl66">动态口令密码应用技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 36968-2018</td> 
   <td class="xl66">信息安全技术 IPSec VPN 技术规范</td> 
   <td class="xl66">GM/T 0022-2023</td> 
   <td class="xl66">IPSecVPN 技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0023-2023</td> 
   <td class="xl66">IPSec VPN 网关产品规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0024-2023</td> 
   <td class="xl66">SSL VPN 技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0025-2023</td> 
   <td class="xl66">SSL VPN 网关产品规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0026-2023</td> 
   <td class="xl66">安全认证网关产品规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0027-2014</td> 
   <td class="xl66">智能密码钥匙技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 37092-2018</td> 
   <td class="xl66">信息安全技术 密码模块安全要求</td> 
   <td class="xl66">GM/T 0028-2024</td> 
   <td class="xl66">密码模块安全要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38629-2020</td> 
   <td class="xl66">信息安全技术 签名验签服务器技术规范</td> 
   <td class="xl66">GM/T 0029-2014</td> 
   <td class="xl66">签名验签服务器技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0030-2014</td> 
   <td class="xl66">服务器密码机技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38540-2020</td> 
   <td class="xl66">信息安全技术 安全电子签章密码技术规范</td> 
   <td class="xl66">GM/T 0031-2025</td> 
   <td class="xl66">安全电子签章密码技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0032-2014</td> 
   <td class="xl66">基于角色的授权与访问控制技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0033-2023</td> 
   <td class="xl66">时间戳接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 25056-2018</td> 
   <td class="xl66">信息安全技术 证书认证系统密码及其相关安全技术规范</td> 
   <td class="xl66">GM/T 0034-2014</td> 
   <td class="xl66">基于 SM2 密码算法的证书认证系统密码及其相关安全技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 37033.1-2018</td> 
   <td class="xl66">信息安全技术 射频识别系统密码应用技术要求 第1部分：密码安全保护框架及安全级别</td> 
   <td class="xl66">GM/T 0035.1-2025</td> 
   <td class="xl66">射频识别系统密码应用技术要求 第1部分：密码安全保护框架及安全级别</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 37033.2-2018</td> 
   <td class="xl66">信息安全技术 射频识别系统密码应用技术要求 第2部分：电子标签与读写器及其通信密码应用技术要求</td> 
   <td class="xl66">GM/T 0035.2-2025</td> 
   <td class="xl66">射频识别系统密码应用技术要求 第2部分：电子标签芯片密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 37033.3-2018</td> 
   <td class="xl66">信息安全技术 射频识别系统密码应用技术要求 第3部分：密钥管理技术要求</td> 
   <td class="xl66">GM/T 0035.3-2025</td> 
   <td class="xl66">射频识别系统密码应用技术要求 第3部分：读写器密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0035.4-2025</td> 
   <td class="xl66">射频识别系统密码应用技术要求 第4部分：电子标签与读写器通信密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0035.5-2025</td> 
   <td class="xl66">射频识别系统密码应用技术要求 第5部分：密钥管理技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0036-2014</td> 
   <td class="xl66">采用非接触卡的门禁系统密码应用技术指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0037-2014</td> 
   <td class="xl66">证书认证系统检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0038-2014</td> 
   <td class="xl66">证书认证密钥管理系统检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38625-2020</td> 
   <td class="xl66">信息安全技术 密码模块安全检测要求</td> 
   <td class="xl66">GM/T 0039-2024</td> 
   <td class="xl66">密码模块安全检测要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0040-2024</td> 
   <td class="xl66">射频识别标签模块密码检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0041-2024</td> 
   <td class="xl66">智能IC卡密码检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0042-2015</td> 
   <td class="xl66">三元对等密码安全协议测试规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0043-2024</td> 
   <td class="xl66">数字证书互操作检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38635.1-2020</td> 
   <td class="xl66">信息安全技术 SM9标识密码算法第1部分：总则</td> 
   <td class="xl66">GM/T 0044.1-2025</td> 
   <td class="xl66">SM9 标识密码算法 第1部分：总则</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38635.2-2020</td> 
   <td class="xl66">信息安全技术 SM9标识密码算法第2部分：算法</td> 
   <td class="xl66">GM/T 0044.2-2025</td> 
   <td class="xl66">SM9 标识密码算法 第2部分：数字签名算法</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0044.3-2025</td> 
   <td class="xl66">SM9 标识密码算法 第3部分：密钥交换协议</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0044.4-2025</td> 
   <td class="xl66">SM9 标识密码算法 第4部分：密钥封装机制和公钥加密算法</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0044.5-2016 / 2025</td> 
   <td class="xl66">SM9 标识密码算法 第5部分：参数定义（2025版官网待上传文本）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0045-2016</td> 
   <td class="xl66">金融数据密码机技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0046-2024</td> 
   <td class="xl66">金融数据密码机检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0047-2024</td> 
   <td class="xl66">安全电子签章密码检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0048-2016</td> 
   <td class="xl66">智能密码钥匙密码检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0049-2016</td> 
   <td class="xl66">密码键盘密码检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0050-2016</td> 
   <td class="xl66">密码设备管理 设备管理技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0051-2016</td> 
   <td class="xl66">密码设备管理 对称密钥管理技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0052-2016</td> 
   <td class="xl66">密码设备管理 VPN设备监察管理规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0053-2016</td> 
   <td class="xl66">密码设备管理 远程监控与合规性检验接口数据规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 39786-2021</td> 
   <td class="xl66">信息安全技术 信息系统密码应用基本要求</td> 
   <td class="xl66">GM/T 0054-2018</td> 
   <td class="xl66">信息系统密码应用基本要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0055-2018</td> 
   <td class="xl66">电子文件密码应用技术规范（报批稿）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0056-2018</td> 
   <td class="xl66">多应用载体密码应用接口规范（报批稿）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0057-2018</td> 
   <td class="xl66">基于IBC技术的身份鉴别规范（报批稿）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0058-2018</td> 
   <td class="xl66">可信计算TCM服务模块接口规范（报批稿）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0059-2018</td> 
   <td class="xl66">服务器密码机检测规范（报批稿）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0060-2018</td> 
   <td class="xl66">签名验签服务器检测规范（报批稿）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0061-2018</td> 
   <td class="xl66">动态口令密码应用检测规范（报批稿）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0062-2018</td> 
   <td class="xl66">密码产品随机数检测要求（报批稿）</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0063-2018</td> 
   <td class="xl66">智能密码钥匙密码应用接口检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0064-2018</td> 
   <td class="xl66">限域通信（RCC）密码检测要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0065-2019</td> 
   <td class="xl66">商用密码产品生产和保障能力建设规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0066-2019</td> 
   <td class="xl66">商用密码产品生产和保障能力建设实施指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0067-2019</td> 
   <td class="xl66">基于数字证书的身份鉴别接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0068-2019</td> 
   <td class="xl66">开放的第三方资源授权协议框架</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0069-2019</td> 
   <td class="xl66">开放的身份鉴别框架</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0070-2019</td> 
   <td class="xl66">电子保单密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38541-2020</td> 
   <td class="xl66">信息安全技术 电子文件密码应用指南</td> 
   <td class="xl66">GM/T 0071-2019</td> 
   <td class="xl66">电子文件密码应用指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0072-2019</td> 
   <td class="xl66">远程移动支付密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0073-2019</td> 
   <td class="xl66">手机银行信息系统密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0074-2019</td> 
   <td class="xl66">网上银行密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0075-2019</td> 
   <td class="xl66">银行信贷信息系统密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0076-2019</td> 
   <td class="xl66">银行卡信息系统密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0077-2019</td> 
   <td class="xl66">银行核心信息系统密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0078-2020</td> 
   <td class="xl66">密码随机数生成模块设计指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0079-2020</td> 
   <td class="xl66">可信计算平台直接匿名证明规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 41389-2022</td> 
   <td class="xl66">信息安全技术 SM9密码算法使用规范</td> 
   <td class="xl66">GM/T 0080-2020</td> 
   <td class="xl66">SM9密码算法使用规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0081-2020</td> 
   <td class="xl66">SM9密码算法加密签名消息语法规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0082-2020</td> 
   <td class="xl66">可信密码模块保护轮廓</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0083-2020</td> 
   <td class="xl66">密码模块非入侵式攻击缓解技术指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0084-2020</td> 
   <td class="xl66">密码模块物理攻击缓解技术指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0085-2020</td> 
   <td class="xl66">基于SM9标识密码算法的技术体系框架</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0086-2020</td> 
   <td class="xl66">基于SM9标识密码算法的密钥管理系统技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0087-2020</td> 
   <td class="xl66">浏览器密码应用接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0088-2020</td> 
   <td class="xl66">云服务器密码机管理接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0089-2020</td> 
   <td class="xl66">简单证书注册协议规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0090-2020</td> 
   <td class="xl66">标识密码应用标识格式规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0091-2020</td> 
   <td class="xl66">基于口令的密钥派生规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0092-2020</td> 
   <td class="xl66">基于SM2算法的证书申请语法规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0093-2020</td> 
   <td class="xl66">证书与密钥交换格式规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0094-2020</td> 
   <td class="xl66">公钥密码应用技术体系框架规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0095-2020</td> 
   <td class="xl66">电子招投标密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0096-2020</td> 
   <td class="xl66">射频识别防伪系统密码应用指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0097-2020</td> 
   <td class="xl66">射频识别电子标签统一名称解析服务安全技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0098-2020</td> 
   <td class="xl66">基于IP网络的加密语音通信密码技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0099-2020</td> 
   <td class="xl66">开放式版式文档密码应用技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0100-2020</td> 
   <td class="xl66">人工确权型数字签名密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0101-2020</td> 
   <td class="xl66">近场通信密码安全协议检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0102-2020</td> 
   <td class="xl66">密码设备应用接口符合性检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0103-2021</td> 
   <td class="xl66">随机数发生器总体框架</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0104-2021</td> 
   <td class="xl66">云服务器密码机技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0105-2021</td> 
   <td class="xl66">软件随机数发生器设计指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0106-2021</td> 
   <td class="xl66">银行卡终端产品密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0107-2021</td> 
   <td class="xl66">智能IC卡密钥管理系统基本技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0108-2021</td> 
   <td class="xl66">诱骗态84量子密钥分配产品技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0109-2021</td> 
   <td class="xl66">基于云计算的电子签名服务技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0110-2021</td> 
   <td class="xl66">密钥管理互操作协议规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0111-2021</td> 
   <td class="xl66">区块链密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0112-2021</td> 
   <td class="xl66">PDF 格式文档的密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0113-2021</td> 
   <td class="xl66">在线快捷身份鉴别协议</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0114-2021</td> 
   <td class="xl66">诱骗态BB84量子密钥分配产品检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 43206-2023</td> 
   <td class="xl66">信息安全技术 信息系统密码应用测评要求</td> 
   <td class="xl66">GM/T 0115-2021</td> 
   <td class="xl66">信息系统密码应用测评要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0116-2021</td> 
   <td class="xl66">信息系统密码应用测评过程指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0117-2022</td> 
   <td class="xl66">网络身份服务密码应用技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0118-2022</td> 
   <td class="xl66">浏览器数字证书应用接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0119-2022</td> 
   <td class="xl66">PLC控制系统及PLC控制器密码应用技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0120-2022</td> 
   <td class="xl66">基于云计算的电子签名服务技术实施指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0121-2022</td> 
   <td class="xl66">密码卡检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0122-2022</td> 
   <td class="xl66">区块链密码检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0123-2022</td> 
   <td class="xl66">时间戳服务器密码检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0124-2022</td> 
   <td class="xl66">安全隔离与信息交换产品密码检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0125.1-2022</td> 
   <td class="xl66">JSON Web 密码应用语法规范 第1部分：算法标识</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0125.2-2022</td> 
   <td class="xl66">JSON Web 密码应用语法规范 第2部分：数字签名</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0125.3-2022</td> 
   <td class="xl66">JSON Web 密码应用语法规范 第3部分：数据加密</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0125.4-2022</td> 
   <td class="xl66">JSON Web 密码应用语法规范 第4部分：密钥</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl73">GM/T 0126-2023</td> 
   <td class="xl66">HTML密码应用置标语法</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl73">GM/T 0127-2023</td> 
   <td class="xl66">移动终端密码模块应用接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl73">GM/T 0128-2023</td> 
   <td class="xl66">数据报传输层密码协议规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl73">GM/T 0129-2023</td> 
   <td class="xl66">SSH密码协议规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl73">GM/T 0130-2023</td> 
   <td class="xl66">基于SM2算法的无证书及隐式证书公钥机制</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl73">GM/T 0131-2023</td> 
   <td class="xl66">电子签章应用接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl73">GM/T 0132-2023</td> 
   <td class="xl66">信息系统密码应用实施指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0133-2024</td> 
   <td class="xl66">关键信息基础设施密码应用要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0134-2024</td> 
   <td class="xl66">密码模块安全设计指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0135-2024</td> 
   <td class="xl66">多方安全计算 技术框架</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0136-2024</td> 
   <td class="xl66">密码应用HTTP接口规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0137-2024</td> 
   <td class="xl66">密码卡技术要求</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0138-2024</td> 
   <td class="xl66">C-V2X车联网证书策略与认证业务声明框架</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0139-2024</td> 
   <td class="xl66">信息系统密码应用安全管理体系</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0140-2024</td> 
   <td class="xl66">支付系统个人可信确认密码应用技术规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0141-2024</td> 
   <td class="xl66">V2X证书认证系统检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0142-2024</td> 
   <td class="xl66">云服务器密码机检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/T 0143-2024</td> 
   <td class="xl66">对称密钥管理系统检测规范</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Z 4001-2013</td> 
   <td class="xl66">密码术语</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5001-2025</td> 
   <td class="xl66">密码标准使用指南</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5002-2018</td> 
   <td class="xl66">云计算身份鉴别服务密码标准体系</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5003-2024</td> 
   <td class="xl66">多方安全计算密码技术研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5004-2024</td> 
   <td class="xl66">数据安全密码技术应用研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5005-2024</td> 
   <td class="xl66">密码功能服务安全要求及评估标准研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5006-2024</td> 
   <td class="xl66">信息系统密钥生命周期选取研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5007-2024</td> 
   <td class="xl66">基于SM4密码算法的保留格式加密技术研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5008-2024</td> 
   <td class="xl66">基于可信执行环境的密码模块技术研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5009-2024</td> 
   <td class="xl66">区块链隐私保护机制中的范围证明算法和环签名算法研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5010-2024</td> 
   <td class="xl66">秘密分享技术研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5011-2024</td> 
   <td class="xl66">车联网密码应用标准体系研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5012-2024</td> 
   <td class="xl66">北斗短报文密码技术应用研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5013-2024</td> 
   <td class="xl66">电子合同服务平台密码应用技术研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5014-2024</td> 
   <td class="xl66">涉及身份管理的个人信息保护技术研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5015-2024</td> 
   <td class="xl66">政务云密码应用安全性测评研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
   <td class="xl66">GM/Y 5016-2024</td> 
   <td class="xl66">车载SoC密码模块保护轮廓与测评要求研究</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 18238.1-2000</td> 
   <td class="xl66">信息技术 安全技术 散列函数 第1部分：概述</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 18238.2-2002</td> 
   <td class="xl66">信息技术 安全技术 散列函数 第2部分：采用n位块密码的散列函数</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 18238.3-2002</td> 
   <td class="xl66">信息技术 安全技术 散列函数 第3部分：专用散列函数</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 16264.8-2005</td> 
   <td class="xl66">信息技术 开放系统互连 目录 第8部分：公钥和属性证书框架</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 19771-2005</td> 
   <td class="xl66">信息技术 安全技术 公钥基础设施 PKI组件最小互操作规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 19713-2005</td> 
   <td class="xl66">信息技术 安全技术 公钥基础设施 在线证书状态协议</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 19714-2005</td> 
   <td class="xl66">信息技术 安全技术 公钥基础设施 证书管理协议</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17902.1-2023</td> 
   <td class="xl66">信息技术 安全技术 带附录的数字签名 第1部分：概述</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17902.2-2005</td> 
   <td class="xl66">信息技术 安全技术 带附录的数字签名 第2部分：基于身份的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17902.3-2005</td> 
   <td class="xl66">信息技术 安全技术 带附录的数字签名 第3部分：基于证书的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 20520-2006</td> 
   <td class="xl66">信息安全技术 公钥基础设施 时间戳规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 21054-2023</td> 
   <td class="xl66">信息安全技术 公钥基础设施 PKI系统安全测评方法</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 21053-2023</td> 
   <td class="xl66">信息安全技术 公钥基础设施 PKI系统安全技术要求</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17903.1-2008</td> 
   <td class="xl66">信息技术 安全技术 抗抵赖 第1部分: 概述</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17903.2-2021</td> 
   <td class="xl66">信息技术 安全技术 抗抵赖 第2部分: 采用对称技术的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17903.3-2008</td> 
   <td class="xl66">信息技术 安全技术 抗抵赖 第3部分: 采用非对称技术的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17964-2021</td> 
   <td class="xl66">信息安全技术 分组密码算法的工作模式</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 25064-2010</td> 
   <td class="xl66">信息安全技术 公钥基础设施 电子签名格式规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 25065-2010</td> 
   <td class="xl66">信息安全技术 公钥基础设施 签名生成应用程序的安全要求</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 26855-2011</td> 
   <td class="xl66">信息安全技术 公钥基础设施 证书策略与认证业务声明框架</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 28456-2012</td> 
   <td class="xl66">IPsec协议应用测试规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 28457-2012</td> 
   <td class="xl66">SSL协议应用测试规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 29241-2012</td> 
   <td class="xl66">信息安全技术 公钥基础设施 PKI互操作性评估准则</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 29243-2012</td> 
   <td class="xl66">信息安全技术 数字证书代理认证路径构造和代理验证规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 29767-2013</td> 
   <td class="xl66">信息安全技术 公钥基础设施 桥CA体系证书分级规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 30275-2013</td> 
   <td class="xl66">信息安全技术 鉴别与授权 认证中间件框架与接口规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 31503-2015</td> 
   <td class="xl66">信息安全技术 电子文档加密与签名消息语法</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 31508-2015</td> 
   <td class="xl66">信息安全技术 公钥基础设施 数字证书策略分类分级规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32213-2015</td> 
   <td class="xl66">信息安全技术 公钥基础设施 远程口令鉴别与密钥建立规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 22186-2016</td> 
   <td class="xl66">信息安全技术 具有中央处理器的IC卡芯片安全技术要求</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15843.1-2017</td> 
   <td class="xl66">信息技术 安全技术 实体鉴别 第1部分：总则</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15843.2-2017</td> 
   <td class="xl66">信息技术 安全技术 实体鉴别 第2部分：采用对称加密算法的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15843.3-2023</td> 
   <td class="xl66">信息技术 安全技术 实体鉴别 第3部分: 采用数字签名技术的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15843.4-2008</td> 
   <td class="xl66">信息技术 安全技术 实体鉴别 第4部分: 采用密码校验函数的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15843.5-2005</td> 
   <td class="xl66">信息技术 安全技术 实体鉴别 第5部分：使用零知识技术的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15843.6-2018</td> 
   <td class="xl66">信息技术 安全技术 实体鉴别 第6部分：采用人工数据传递的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 34953.1-2017</td> 
   <td class="xl66">信息技术 安全技术 匿名实体鉴别 第1部分：总则</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 34953.2-2018</td> 
   <td class="xl66">信息技术 安全技术 匿名实体鉴别 第2部分：基于群组公钥签名的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 34953.4-2020</td> 
   <td class="xl66">信息技术 安全技术 匿名实体鉴别 第4部分：基于弱秘密的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 35285-2017</td> 
   <td class="xl66">信息安全技术 公钥基础设施 基于数字证书的可靠电子签名生成及验证技术要求</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15851.3-2018</td> 
   <td class="xl66">信息技术 安全技术 带消息恢复的数字签名方案 第3部分：基于离散对数的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 36624-2018</td> 
   <td class="xl66">信息技术 安全技术 可鉴别的加密机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 36631-2018</td> 
   <td class="xl66">信息安全技术 时间戳策略和时间戳业务操作规则</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 36644-2018</td> 
   <td class="xl66">信息安全技术 数字签名应用安全证明获取方法</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15852.1-2020</td> 
   <td class="xl66">信息技术 安全技术 消息鉴别码 第1部分：采用分组密码的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15852.2-2012</td> 
   <td class="xl66">信息技术 安全技术 消息鉴别码 第2部分：采用专用杂凑函数的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 15852.3-2019</td> 
   <td class="xl66">信息技术 安全技术 消息鉴别码 第3部分：采用泛杂凑函数的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17901.1-2020</td> 
   <td class="xl66">信息技术 安全技术 密钥管理 第1部分：框架</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17901.3-2021</td> 
   <td class="xl66">信息技术 安全技术 密钥管理 第3 部分：采用非对称技术的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 25061-2020</td> 
   <td class="xl66">信息安全技术 XML数字签名语法与处理规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38636-2020</td> 
   <td class="xl66">信息安全技术 传输层密码协议（TLCP）</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38647.1-2020</td> 
   <td class="xl66">信息技术 安全技术 匿名数字签名 第1部分：总则</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 38647.2-2020</td> 
   <td class="xl66">信息技术 安全技术 匿名数字签名 第2部分：采用群组公钥的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17903.2-2021</td> 
   <td class="xl66">信息技术 安全技术 抗抵赖 第2 部分：采用对称技术的机制</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 17964-2021</td> 
   <td class="xl66">分组密码算法的工作模式</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 30272-2021</td> 
   <td class="xl66">信息安全技术 公钥基础设施 标准符合性测评</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 21053-2023</td> 
   <td class="xl66">信息安全技术 公钥基础设施 PKI系统安全技术要求</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 21054-2023</td> 
   <td class="xl66">信息安全技术 公钥基础设施 PKI系统安全测评方法</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 32922-2023</td> 
   <td class="xl66">信息安全技术 IPSec VPN 安全接入基本要求与实施指南</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 42564-2023</td> 
   <td class="xl66">信息安全技术 边缘计算安全技术要求</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 42570-2023</td> 
   <td class="xl66">信息安全技术 区块链技术安全框架</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 42571-2023</td> 
   <td class="xl66">信息安全技术 区块链信息服务安全规范</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
  <tr > 
   <td class="xl66">GB/T 43207-2023</td> 
   <td class="xl66">信息安全技术 信息系统密码应用设计指南</td> 
   <td class="xl66">　</td> 
   <td class="xl66">　</td> 
  </tr> 
 </tbody>
</table>

---

## 自动化同步与文档站部署

### 1. 一键同步密标委最新标准

```bash
# 拉取 gmbz.org.cn 最新标准元数据，自动下载缺失 PDF、按类型归类并将被替代旧版移入废止目录
python3 scripts/sync_gmbz_pdfs.py
```

### 2. 构建轻量索引与同步零成本私有 S3（缤纷云 S4 + EdgeOne 私有回源加速）

为解决源站小带宽直传 PDF 卡顿、国内对象存储公网流量计费以及旧版近 1GB 全页切图无法复制/批注的问题，`bz.gmkit.cn` 采用 **轻量封面构建 + 缤纷云 S4 私有桶（50GB 免费额度）+ 腾讯云 EdgeOne AWS Signature V4 只读私有回源加速（`https://s3-bz.gmkit.cn`，365 天不可变边缘缓存与 `HTTP 206` 分片加载）+ PDF.js 在线持久化批注与带批注 PDF 导出** 架构（同时兼容 Cloudflare R2 / MinIO / AWS S3）：

```bash
# 1. 生成首页轻量封面缩略图与检索索引（dist/ 仅约 14 MB）
S3_PUBLIC_BASE_URL="https://s3-bz.gmkit.cn" python3 scripts/build_assets.py

# 2. 增量同步 PDF 原件与封面至 S3 存储桶（首次可加 --configure-cors 自动写入跨域规则）
python3 scripts/sync_s3.py --configure-cors

# 3. 构建前端站点
cd site && npm ci && npm run build
```

## 重要声明

### 版权声明

本仓库的所有标准和文档均来自公开渠道、密评委和开源项目，旨在为学习和研究提供参考。我们尊重所有原作者的版权。

**若有涉及侵权或版权问题，请及时联系，我们将在确认后第一时间删除相关内容。**

### 联系方式

- 邮箱：yulin.1996@foxmail.com

### 免责声明

1. 本项目所有内容仅供学习和研究参考使用
2. 由于技术水平有限，若内容有不准确或不足之处，欢迎提出宝贵意见
3. 使用者应遵守相关法律法规和版权规定
4. 本项目不承担因使用这些资料而产生的任何责任

---

**感谢您的理解与支持！**

