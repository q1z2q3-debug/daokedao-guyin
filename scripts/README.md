# 构建

- `build_site.py`：从十二仓母本重建 `docs/vol/`、总目、全册课目（源目录见脚本头部 SRC 常量）。
- 卷首页、叙、体例、全册课目由同脚本生成；叙与体例正文内嵌在 `gen_front.py`（另存）。
- 母本在 `book/vol/<slug>/k/*.md`；改母本后重跑，勿手改 `docs/vol/*/k/*.html`。
