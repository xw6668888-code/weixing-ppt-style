# 从原文要求核对导出结果

在制作工作区保存小型 JSON，键为放映顺序中的页码，从 1 起。只填写当前稿确有要求的部分。以下是教学示例，使用时替换名称和页码。脚本使用 Python 标准库，只读 PPTX，可选输出新文件。

```json
{
  "2": {"terms": ["运行时间", "测量位置"], "evidence": ["picture", "table"]},
  "3": {
    "objects": ["判定节点", "通过出口", "退回入口"],
    "edges": [["判定节点", "通过出口"], ["判定节点", "退回入口"]],
    "relations": ["branch", "return"]
  },
  "4": {"repeat_allowed": true},
  "5": {"intentional_blank": true}
}
```

```sh
python scripts/audit_pptx.py 成稿.pptx --plan 核对.json --out 首次检查.json
```

| 字段或提示 | 所查对象和处理 |
| --- | --- |
| terms | 在页内文本和普通表格的同一段中查找关键术语，忽略空白与显式隐藏对象。拆到两段或跨对象的词要分开填。图片、图表内部和母版文字另看渲染。命中不表示位置、含义或可见性正确。 |
| evidence | picture、table、chart 分别找图片对象、原生表和原生图。标识也可能算图片，必须打开成稿核对图证。 |
| objects / edges | 用 PowerPoint 选择窗格中的唯一对象名称。边按起点、终点填写，只对双端吸附且有方向的原生线作直接确认。连接的是外框时填写外框名。 |
| relations | branch、merge、return 在整页原生有向连接中查分叉、汇聚、环路的迹象。双向边也能成环。对关键判断和回传用具名边核对，沿渲染图逐段追踪。分段绕线、组合端口或图片中的线可能无法自动确认。 |
| square_band_on_round_frame | 检查接近圆角外缘的直角色块。放大看接角，优先让带色与主体共用一条外轮廓。 |
| unbacked_dashed_heading / offcentre_dashed_heading | 查看跨虚线的标题、底色、居中和遮线层级。主题色、透明度与叠放顺序可能需要人工判断。 |
| similar_body / repeated_band_and_conclusion | 分别比较正文几何和多页“贴顶色块加固定底条”的重复。先在缩略图中看是否服务同类对比，再决定保留或重排。只对用户要求留白或有意重复的页面设置上面的两个例外。 |
| missing_endpoint_id / skipped | 检查断开端点。旋转组、继承坐标等未完整解析的地方直接对照成稿。 |

每页的 finding_count 是待复核提示数。skipped 里的 layout_placeholder_geometry 表示占位符沿用了版式位置，文本仍参与检索。此项只说明未计算其几何位置，需要在放映图上核对。missing_geometry 则需要另查对象位置。

报告中的 at 为换算到 1280 × 720 的近似左上角，ids 为页内对象号。未发现提示不代表页面已达到审美目标。脚本不改文件，不判定研究结论、图文语义、字体实装或外部图片许可。实际检查应先看全稿节奏，再看每页关键对象，最后放大题带、引线和图注。
