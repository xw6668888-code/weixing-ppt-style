# weixing-ppt-style · 中文科研汇报排版

面向科研周报、项目申报、论文讨论和技术答辩。让一页 PPT 能说清研究对象、做法、约束和证据。可提供已有 PPT、文字和图片，也可以只给文字。

**3.0-share 是仅含技能的公开版。** 这里提供排版说明、构图数据和辅助代码。下载仓库不会附带原始 PPT、模板、截图、照片、标识或私人图册。使用时请准备本次项目的材料。按需取得的配图保存在当次项目目录。

## 安装和调用

下载本仓库的 ZIP 或执行下列命令。

~~~sh
git clone https://github.com/xw6668888-code/weixing-ppt-style.git
~~~

将仓库内含有 [SKILL.md](weixing-ppt-style/SKILL.md) 的整个 `weixing-ppt-style` 子目录放到 Codex 个人技能目录下。Windows 通常为 `%USERPROFILE%\.codex\skills`，其他平台通常为 `~/.codex/skills`。已有同名版本时先备份，以免覆盖私人资源。在新会话里直接调用。

> 请用 $weixing-ppt-style 把以下材料制作成 12 页中文项目答辩 PPT。保留原文中的操作和条件。图不够时查原始网页或论文，概念图请标明用途。框图和文字要可编辑。导出后逐页查看，检查图注、连线、留白和题签。

## 怎样选择版式

全篇固定一个外观家族。正文按要讲的关系组织。详见 [内容到构图的实例](weixing-ppt-style/references/selection-examples.md) 和 [整页搭法](weixing-ppt-style/references/composition-playbook.md)。

| 要讲的问题 | 适合的正文 |
| --- | --- |
| 项目分成哪些任务，各自交付什么 | 共同需求、编号任务列和共同目标。列内画不同的方法及对象 |
| 结构图里哪几处值得细讲 | 大图配同号侧注，必要时加局部图，定位线落在相应部位 |
| 哪些操作并行，哪个结果需要重做 | 分支树、技术泳道、条件出口及有依据的回路 |
| 两组结果能否直接对照 | 总图定位、同尺度局部、工况与一组可追溯的量化比较 |
| 只有研究计划，还缺实测结果 | 展示方法、对象和验证条件，保留未知项 |

- `research` 采用章节导航与可选课题横带，`weekly` 采用白底蓝题与菱形主题。
- `classic` 采用清浅题带、细边框及不等高图组，`banner` 采用深蓝横幅和红侧签总述。
- 共 29 种整页构图和 12 类组件。正文坐标按可用宽高的百分比给出。图幅、分支数和文字长度变化时随之调整。
- [配图说明](weixing-ppt-style/references/visual-enrichment.md) 覆盖网页、论文、概念生图及可编辑示意图。实际检索、生成和渲染取决于运行环境。保留素材来源，核对配图授权与使用范围。

## 离线预览和成稿检查

从仓库内的技能子目录运行。三个 Python 脚本只需 Python 3.9 或更新版本的标准库，输出文件名请使用新路径。

~~~sh
cd weixing-ppt-style
python scripts/layout_atlas.py --out ../版式图册.html
python scripts/query_layouts.py --query "条件判断" --profile research --limit 2 --brief
python scripts/query_layouts.py --query "经费预算" --profile weekly --adapt
python scripts/audit_pptx.py ../成稿.pptx --out ../检查.json
~~~

打开生成的 HTML 可按内容和家族筛选示意图。检索时 `--adapt` 可借用其他家族的主体，`--brief` 精简输出，去掉它可取得区域坐标。公开版默认返回构图规则。

成稿检查能提示圆角露边、虚线框标题缺底色、正文重复等情况。按 [核对计划](weixing-ppt-style/references/verification.md) 加 `--plan 核对.json` 可核对术语、证据对象和具名箭头。提示需要结合实际渲染复查，不能代替事实核实和视觉判断。

[可编辑组件](weixing-ppt-style/scripts/component-kit.mjs) 供具备兼容 Artifact Tool 环境的制作者使用，含共享版式适配、分色轮廓、图注、侧注和节点连线。见 [实现说明](weixing-ppt-style/references/implementation-notes.md)。其他演示工具可直接按版式与组件说明实施。安装本技能不会安装演示软件、字体或生图服务。

[文件清单](skill-manifest.json) 记录公开技能目录内各文件的 SHA-256。
