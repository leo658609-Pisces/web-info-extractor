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
assert (page.title, page.count, page.links) == ("Example", 1, ["https://example.com/docs"])
```

网络接口为 `WebInfoExtractor(timeout=10).extract(url)`。请求出错时抛出带原始异常的 `RuntimeError`，命令行将错误写到标准错误并退出，状态码为 1。

解析器以最终响应 URL 为基准解析相对路径，跳过空地址、纯页内锚点、无效端口和非 HTTP(S) 目标。绝对地址按字符串首次出现顺序保留，保留查询串和路径后的片段。没有标题时得到空字符串，没有链接时得到空列表。
