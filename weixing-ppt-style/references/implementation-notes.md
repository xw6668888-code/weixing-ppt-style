# 原生组件实现

分享版以文字配方为设计依据。使用当前演示文稿工具重建框、题签、连接和图注；图片、表格数据及公式内容来自本次任务。

## 新稿优先使用按家族选择的组件

下列函数在 `scripts/component-kit.mjs`，用于已有 Artifact Tool 幻灯片对象。画布 1280 × 720 px。字号参数名为 pt、titlePt、tagPt 时用磅，其余尺寸和旧函数的 size 用 px。转换公式为 px = pt × 4/3。页眉返回正文区域 B，可用 `zone(B, [x,y,w,h])` 把索引中一组百分比转换成像素。坐标是起排建议，条数、占比和图形随材料调整。

```js
import { pageHeading, flowNode, connect, hanging } from './scripts/component-kit.mjs';
const family = 'research';
const B = pageHeading(slide, family, {section:'02 研究方案', title:'样本核对与复检'});
hanging(slide,'样本判定',B.x+30,B.y+35,760,280,{tagWidth:190, tagColor:'#1D438F'});
const check = flowNode(slide,family,{name:'校验',label:'编号匹配？',box:[110,205,220,125],kind:'choice'});
const ok = flowNode(slide,family,{name:'入库',label:'保留记录',box:[470,157,210,60],kind:'product'});
const retry = flowNode(slide,family,{name:'复核',label:'回查原始编号',box:[470,305,210,60]});
connect(slide,check,ok,{fromSide:'top',toSide:'left',kind:'elbow'});
connect(slide,check,retry,{fromSide:'bottom',toSide:'left',kind:'elbow',color:'#C00000'});
```

这仅演示节点和端口。实际交付时将“通过”和“需复核”的条件放到对应线旁，复核后确实重试才画返回线。对多段返回通路逐段追踪，分段折线中间的拐点可能需要在移动节点后调整。

- `pageHeading(slide, family, {title, section, topic, index})` 按家族建立可编辑题头。research 的 section 是章节名，topic 是可选课题横带，index 是课题号。banner 和 classic 的 section 可作短签，weekly 的 topic 在菱形后。长章名用 sectionWidth 调整。已有模板页眉时直接沿用原始主题。
- `figure(slide, family, {name, title, path, alt, caption, box})` 将核实过的 PNG 或 JPEG 按内容类型嵌入，标题与主体共用轮廓，预留说明区。返回 wrap、photo、area。area 是可用区域，实际图片按比例内接，定位引线要落在实际图像上。
- `noteBox(slide, family, {name, index, title, detail, box})` 生成渐隐小题带和跨边圆号。将左侧 15 px 外伸量计入间隔。主图对应位置用同号或细引线。侧注需要小图时重新分配正文区。
- `flowNode(slide, family, {name, label, box, kind, pt})` 的 kind 取 step、choice、product、primary 或 data。文字在形状内，name 给核对计划引用。`connect` 的 start、end 分别控制两端箭头，默认箭头指向目标端。虚线引注可用 dashed 和 end=false。
- `panel` 和 `hanging` 可在最后的选项中指定 `headingName`。如运行环境按角色检查标题，可传 `'Panel heading'`。按名检查箭头时给连接目标取唯一名称。
- `hanging` 默认无填充，题牌和文字在同一个原生形状内。tagWidth 不超过框宽，过长标题先重排。圆角同轮廓分色用 panel 或 conclusion，避免另盖直角色块。旧 header 仅对应 weekly。

## 在共享版式上放置页眉

当前环境有共享版式辅助函数时，长稿优先用以下方法。先建好母版和对应 layout，从运行环境引入 defineLayoutSlot 与 fillLayoutSlot。给每种需要的页眉组合定义一次，不要为不同标题重复建版式。主体的 figure、flowNode 和 noteBox 等照常放在 slide 上。

~~~js
import { definePageHeading, fillPageHeading } from './scripts/component-kit.mjs';
const first = {title:'样本整理',section:'02 研究内容',topic:'按样件号核对原始图像',index:'课题一'};
const shared = definePageHeading(layout, 'research', first, defineLayoutSlot);
for (const fields of [first,{...first,title:'批次复核',topic:'复核重号记录并重新匹配'}]) {
  const slide = presentation.slides.add({layoutId:layout.id});
  const B = fillPageHeading(slide, shared, fields, fillLayoutSlot);
  // 在 B 内布置本页主体，页码放在所属母版上
}
~~~

已有占位符时用最后一个参数 {firstIndex: 10} 等选未占用的起始下标。第一组 fields 决定有哪些槽，后续页填写相同角色。带总述的 banner 另传 section 短签。版式上采用无阴影的总述底框以兼容主题限制。使用自有模板时直接沿用原占位符。没有这两个辅助函数时，可在支持的演示工具里按同样尺寸建立共享版式，或对独立页用 pageHeading。导出后查同版两页，在副本上改一处共享题头并检查两页是否同步。

## 先设计页面，再选择辅助函数

先落实 [内容到页面设计](design-translation.md) 的对象、机制和关系，再编写绘图代码。`panel()`、`node()` 和 `conclusion()` 只实现单个构件；不应用它们自动决定所有页的外框、流程和结论位置。默认 `header()` 是weekly页眉。换家族须同时转换标题件、字号、线型、填充、图文包裹和连接层级，不能仅修改颜色常量。

写了“依赖树”就实现对应分支与合并，写了“反馈”就连接回明确节点，写了“区域映射”就显示对象对应；不能以一句页底说明替代主体图。图元能编辑只是技术属性，还要查看最终渲染是否保留具体机制及原有视觉层次。

## 单位与工具

参考文档按13.333×7.5英寸、字号pt说明；`scripts/component-kit.mjs`采用1280×720 CSS px画布，字号也是px。换算关系：1英寸=96 px，1 pt=4/3 px。不要将英寸坐标或pt字号直接当作px传入。

辅助代码适用于提供 `slides.add()`、`shapes.add()`、`shapes.connect()`、`images.add()` 等接口的 Artifact Tool 演示文稿对象。它不是独立PPT生成器，也不负责创建演示文稿、导出或渲染。没有这个工具时，按文档中的参数使用可用的PowerPoint制作工具；风格规则仍可独立使用。

辅助代码默认是weekly家族近似构件，不是整页模板，也不能替代其他家族的具体规则。

```js
// 此示例模块放在技能根目录；presentation 由当前制作工具提供。
import { panel, hanging, node, connect, header } from './scripts/component-kit.mjs';
const slide = presentation.slides.add();
header(slide, '本次标题', '本页主题', 1, { project: '当前项目', footer: '报告信息' });
hanging(slide, '实际子系统', 350, 180, 500, 280, { fill: 'none' });
const a = node(slide, '真实输入', 380, 250, 160, 70);
const b = node(slide, '处理步骤', 620, 250, 180, 70);
connect(slide, a, b);
```

这段代码仅演示连接与分组。实际整页先按 [整页搭法](composition-playbook.md) 明确关系，不应仅替换示例文字后交付。

## 关键实现约束

- **同一轮廓分色**：标题带和侧签优先在同一个原生 `roundRect`/`rect` 内通过相邻渐变断点形成两种实色。外框只描边一次，保留原生连接点。不得用直角片叠在圆角外框上露角或露白。
- **圆角按物理尺寸匹配**：不同尺寸相同圆角百分比可能产生不同半径。圆角归零时应真正变为矩形；大圆角与薄题带组合也要放大检查。
- **标题牌覆盖虚线**：无填充虚线分组使用居中蓝牌白字，标题牌本身盖住边线。额外白遮罩不得外露。
- **连接层级**：连接应位于外层背景之上、避开节点文字；按工具实际接口设置端点、箭头方向和绕线。移动节点后检查是否仍贴边，不把自由路径当作自动吸附节点。
- **绕过辅助函数时同检**：直接调用 `shapes.connect()` 等底层接口也要处理图层；可用时对连接执行 `bringToFront()`，随后查看最终PowerPoint渲染。分段返回线必须接回实际入口，不能只检查连接对象或端点ID存在。
- **真实嵌图**：图像字节必须进入导出文件。当前helper的 `image()` 接受本地PNG或JPEG；其他图像格式应先转换或使用制作工具对应的正确MIME类型，不能只改后缀。
- **局部放大**：保留全图、定位区与共同尺度；放大只裁切真实图像，不补造科学细节。
- **分支合流**：多路数据先进入融合或汇聚节点，再通向输出；装饰箭头不能越过关键处理节点。
- **文字与字体**：模块标题、单位、数字串按真实字宽检查。中文字体不可用时替换并重排，不能依靠自动缩字掩盖问题。
- **原生表图**：轴、图例、单位和标签显式指定字体；图表须带实际数据。可编辑外框不意味着内部位图或原有公式已恢复。

导出后在实际查看环境中渲染，逐页检查接角、遮挡、箭头、换行、图像比例和科学标注。某个组件通过检查不等于整页视觉质量通过。
