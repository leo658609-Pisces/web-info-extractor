# 项目开发约定

从一个 HTTP(S) 页面提取标题、按出现顺序去重的绝对链接和数量，支持 Python 调用及命令行。

- 使用 Python 3.10+ 和 uv。通过 uv add 管理依赖，提交 pyproject.toml 和 uv.lock，避免直接编辑锁文件。
- 代码放在 src/web_info_extractor/。网络请求由类负责，使用 requests，设置超时并处理错误。HTML 解析用 Beautiful Soup，独立函数不得访问网络。
- 公开接口写类型标注，函数只承担一项职责，使用有意义的英文名称。保持实现小巧，优先使用标准库处理 URL。
- 修改前阅读现有实现及要求，避免引入无关功能。检查变更差异，报告实际验证结果及未验证部分。不要提交凭据、本地环境或缓存。
- 离线测试应以固定 HTML 和模拟响应验证行为，禁止依赖线上网页。

## 修改与验证

- 开发使用 Python 3.13。运行 `uv sync --locked` 恢复环境。解析、数据模型与请求类位于 src/web_info_extractor/extractor.py，包导出和命令行入口位于 __init__.py。回归测试放入 tests/test_extractor.py。
- 修改解析规则时，核查相对地址、重定向、链接去重与顺序。修改请求逻辑时，验证超时、HTTP 异常和退出码。
- 执行 `uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing --cov-report=json:coverage.json`。业务代码语句覆盖率应为 100%，分支覆盖率至少 50%。分别核对 JSON 的行数和分支数，记录遗漏原因。不要排除业务代码或弱化断言。
- Ruff 行宽为 88，检查 E4、E7、E9、F。执行 `uv run ruff check .` 和 `uv run ruff format --check .`。格式检查包括文档里的 Python 示例。
- 每次克隆后执行一次 `uv run pre-commit install`。提交前运行 `uv run pre-commit run --all-files`，修复失败后重新验证，不要跳过钩子。
