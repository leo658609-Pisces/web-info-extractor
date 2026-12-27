# Web Info Extractor

输入一个网页地址，输出标题和去重后的 HTTP(S) 链接。只请求输入的页面，跟随 HTTP 重定向，不执行 JavaScript，也不抓取链接指向的网页。

## 使用

在仓库根目录安装已锁定的环境，运行命令行程序。

```sh
uv sync --locked
uv run web-info-extractor https://example.com/
```

解析已有 HTML 时不需要联网。

```python
from web_info_extractor import parse_html

page = parse_html(
    '<title>Example</title><a href="/docs">Docs</a><a href="/docs">Again</a>',
    "https://example.com/",
)
assert (page.title, page.count, page.links) == (
    "Example",
    1,
    ["https://example.com/docs"],
)
```

网络接口为 `WebInfoExtractor(timeout=10).extract(url)`。请求出错时抛出带原始异常的 `RuntimeError`，命令行将错误写到标准错误并退出，状态码为 1。

解析器以最终响应 URL 为基准解析相对路径，跳过空地址、纯页内锚点、无效端口和非 HTTP(S) 目标。绝对地址按字符串首次出现顺序保留，保留查询串和路径后的片段。没有标题时得到空字符串，没有链接时得到空列表。

## 本地检查

在 Git 仓库中执行以下命令。测试用固定 HTML 和模拟 HTTP 响应，无须目标网站在线。

```sh
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run pre-commit install
uv run pre-commit run --all-files
```

Windows 中文路径下建议使用项目指定的 Python 3.13，较老版本可能无法正确读取可编辑安装生成的 UTF-8 路径文件。

## 构建和交付

```sh
uv build
docker build -t web-info-extractor:0.1.0 .
docker run --rm --network none web-info-extractor:0.1.0
```

dist 目录中的 Wheel 适合直接安装，源码包用于重新构建。镜像使用 Python 3.12，通过 uv.lock 安装开发依赖，启动时默认执行全部离线测试。

推送或向 main 提交 PR 会触发 [Verify and build](https://github.com/leo658609-Pisces/web-info-extractor/actions/workflows/ci.yml)。通过测试及 Ruff 检查后，工作流构建和验证软件包，保存名为 python-distributions 的制品，并在断网容器中运行测试。
