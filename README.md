# 未来之城 · 原型档案馆

竞赛对外展示页：地图/人物/纪念物/薪火卡原型 + 首页混剪 + MVP 入口。

## 访问

与 MVP 共用同一 HTTP 服务（必须从「未来之城」根目录启动）：

```powershell
python 未来之城/07_mvp/serve.py
```

- 档案馆：`http://127.0.0.1:端口/08_showcase/index.html`
- 试玩 MVP：`http://127.0.0.1:端口/07_mvp/index.html`

## Tab 结构

| Tab | 内容 |
|-----|------|
| 首页 | ~18s 暖色混剪 + 进入 MVP |
| 地图 | 五区悬停预览场景、点击大图 |
| 人物 | FGO 式立绘卡，悬停切换真容 |
| 纪念物 | 掌心灯、白塔模型 |
| 薪火卡 | 知识卡原型 |
| 场景 | 关键场景原画 |

## 参考交互

- [归途 H5](https://baicaoxing12.netlify.app) — 叙事节奏
- [Path To Nowhere CG 档案](https://nowherearchive.github.io/cgs/chapter01/) — 分类浏览
- [FGO Servant](https://fate-go.us/servant/) — 人物卡片式呈现
