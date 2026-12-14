# Python 学习 App

面向大一学生的 Python 自学软件：**196 个知识点 + 1666 道题 + 13 套章节测验**，单文件网页 + 安卓 APK，装好后完全离线，编程题在本地 Python 引擎里真实判分。

> 仿照「四级背单词 App」的交互与前端风格做的 Python 学习软件，题库与知识点为原创，未搬运任何现成题库。

## 在线体验

**网页版**：[点击打开](https://2874848041-bit.github.io/python-learn/)

**安卓 APK**：见 [Releases](https://github.com/2874848041-bit/python-learn/releases)（v2.4.0，8.6 MB，已签名）

> 网页版需通过 http(s) 打开，**不能直接双击 `index.html`**（`file://` 下浏览器会禁用 Web Worker，Python 引擎无法加载）。

## 里面有什么

| 内容 | 数量 |
|---|---|
| 知识点 | 196 个，分 13 章 |
| 每个知识点的带注释示例 | 5 个，共 980 条 |
| 判断题 | 625 |
| 单选题 | 701 |
| 多选题 | 28 |
| 代码填空题 | 254 |
| 编程大题 | 58 |
| 闯关题（13 章 × L1/L2/L3） | 664 |
| 章节测验 | 13 套，共 165 题 |

### 五种考察形式

判断 / 单选 / 多选 / 代码填空 / 编程大题，全部在设置里可单独开关。

- **代码填空题都给「目标输出」**，你才知道该填什么，不是瞎猜。
- **编程大题真判分**：你的代码在本地 Python 引擎里逐个测试点跑，输出对不上就是不对。
- **每道题都实跑验证过**：正确选项的输出等于目标输出，干扰项的输出各不相同，不存在"填错也能过"。

### 学习流程

1. **记忆卡**：看讲解 → 看示例（5 个随机排序、不重复）→ 看要点
2. **考核**：从该知识点的题池里随机抽题，答错只重出同类型题
3. **卡住有出口**：「不会，看解析」直接看答案并标记为需复习，不会卡死
4. **实战**：代码闯关（L1 敲代码 / L2 补填空 / L3 写完整程序）+ 章节测验（限时、可跳过、错题回顾）

### 其他

- 学习进度、连续打卡、掌握度统计，全部存在浏览器本地（localStorage），可导出/导入 JSON 备份
- 13 章主题、6 套配色、字体大小、圆角、背景图都可自定义
- 内置 Pyodide 0.26.4（Python 3.12.1），判分不联网

## 本地运行

```bash
git clone https://github.com/2874848041-bit/python-learn.git
cd python-learn/web
python3 -m http.server 8766
# 浏览器打开 http://127.0.0.1:8766
```

Windows 用 `py -m http.server 8766`，手机和电脑在同一局域网时可用手机访问 `http://电脑IP:8766`。

## 目录结构

```
python-learn/
├── web/                    网页版（GitHub Pages 部署源）
│   ├── index.html          单文件应用（约 1 MB，含全部数据）
│   └── pyodide/            Python 引擎（13 MB，第三方）
├── src/                    源码与数据
│   ├── app_*.js            前端逻辑（核心/学习/列表/引擎/试卷）
│   ├── base.css  icons.js  样式与图标
│   ├── build.py            把源码和数据组装成 web/index.html
│   ├── points.json         196 个知识点（含 980 条示例）
│   ├── quiz.json           全部题库、闯关、试卷
│   ├── audit_*.py  verify_bank.py   内容校验脚本
│   ├── gen_*.py  merge_quiz.py      题库与知识点生成脚本
│   └── test_*.py           浏览器回归测试
└── docs/
    ├── 使用说明.md          详细使用与打包说明
    └── Python知识点大全.docx  196 个知识点的完整文档
```

## 修改与重新构建

```bash
cd src
python3 build.py              # 生成 ../web/index.html
python3 audit_pts.py          # 校验知识点：示例代码实跑，输出必须对得上
python3 audit_strict.py       # 严格审计全部题库（含试卷）
python3 verify_bank.py        # 逐题实跑：正确答案输出=目标，干扰项输出不同
python3 test_v24.py           # 浏览器回归（需 playwright）
```

`build.py` 是纯组装脚本：读 `base.css` / `icons.js` / `points.json` / `quiz.json` 和 5 个 JS，拼成单文件 HTML，不做任何转换。

## 安卓打包

网页版用 Capacitor 打进 APK，关键配置：

- `webDir` 必须同时包含 `index.html` 和 `pyodide/`，否则编程题缺引擎
- **release 构建必须签名**，未签名的 APK 安卓会报「解析软件包时出现问题（33）packageInfo is null」
- 改完网页先 `npx cap sync android` 再 `./gradlew assembleRelease`，否则 APK 里还是旧网页

详见 [docs/使用说明.md](docs/使用说明.md) 第六节。

## 已知限制

- 网页版不能直接双击打开，必须走 http（`file://` 下 Web Worker 被禁用）
- 日常题库里每个知识点的填空题只有 1~3 道，抽查时重复率偏高
- 没有错题本（按题型标记了"需复习"，但没有独立入口）
- APK 用 Android Debug 密钥签名，属自用版；上架应用商店需换正式密钥（换了就无法覆盖升级）

## 版本

当前 **v2.4.0**。更新记录见 [docs/使用说明.md](docs/使用说明.md) 与 [Releases](https://github.com/2874848041-bit/python-learn/releases)。

## 第三方组件

- [Pyodide](https://pyodide.org/) 0.26.4（Python 3.12.1，Apache-2.0），打包在 `web/pyodide/`
- [Capacitor](https://capacitorjs.com/) 用于安卓打包，不在本仓库内
