# MCP Server 规范：微信公众号文章抓取

## 4.1 Server 概述

-   **MCP Server 的名称和用途**：`wechat-article-scraper-mcp-server`。该服务器旨在为 AI Agent 提供一个工具集，使其能够方便、高效地抓取和检索微信公众号的历史文章内容。
-   **目标集成服务**：微信公众号平台（通过模拟浏览器访问进行 Web Scraping）。
-   **主要使用场景**：
    -   AI Agent 定期监控特定微信公众号的更新，并获取最新文章。
    -   AI Agent 检索特定公众号的历史文章，用于内容分析、知识提取或报告生成。
    -   AI Agent 需要获取微信公众号文章的全文内容，并以 Markdown 格式进行处理。
-   **传输协议选择**：**STDIO**。选择理由是该服务器主要用于本地开发、测试和单用户场景，STDIO 具有简单高效、低延迟、安全性高和资源占用低的优势，且能与 Claude Desktop 等本地 Agent 环境无缝集成。

## 4.2 工具规范

### 4.2.1 `add_official_account`
-   **Tool Name**: `add_official_account`
-   **Purpose**: 允许 Agent 添加一个微信公众号到监控列表，以便后续进行文章抓取和检索。
-   **Input Schema**:
    ```json
    {
      "type": "object",
      "properties": {
        "biz_id": {
          "type": "string",
          "description": "微信公众号的唯一标识符 (biz_id)，通常可以在公众号文章链接中找到。例如，对于 URL `https://mp.weixin.qq.com/s?__biz=MzI0MjA1NjQ2Ng==&mid=2247483648&idx=1&sn=...`，biz_id 为 `MzI0MjA1NjQ2Ng==`。",
          "pattern": "^[a-zA-Z0-9+/=]+$"
        },
        "name": {
          "type": "string",
          "description": "公众号的名称，用于 Agent 识别和显示。如果未提供，系统将尝试在首次抓取时自动获取。",
          "optional": true
        },
        "initial_scrape": {
          "type": "boolean",
          "description": "是否在添加后立即触发一次历史文章抓取。设置为 `true` 将立即开始抓取该公众号的所有历史文章（受限于抓取策略）。",
          "default": false,
          "optional": true
        }
      },
      "required": ["biz_id"]
    }
    ```
-   **Output Format**: JSON
-   **Response Options**:
    -   `concise` (默认): `{"status": "success", "message": "公众号 {name} (biz_id: {biz_id}) 已添加。"}`
    -   `detailed`: `{"status": "success", "message": "公众号 {name} (biz_id: {biz_id}) 已添加。", "official_account": {...}, "initial_scrape_status": "started"/"skipped"/"failed"}`
-   **Error Handling**: 
    -   `InvalidBizIdError`: `biz_id` 格式不正确或无法识别。
    -   `OfficialAccountAlreadyExistsError`: 尝试添加的公众号已存在于监控列表中。
    -   `ScrapingFailedError`: 如果 `initial_scrape` 为 `true` 且初始抓取任务启动失败。
-   **Tool Annotations**:
    -   `readOnlyHint`: false
    -   `destructiveHint`: false
    -   `idempotentHint`: true (多次添加同一个 biz_id 效果相同，但会返回已存在的错误)
    -   `openWorldHint`: false

### 4.2.2 `list_official_accounts`
-   **Tool Name**: `list_official_accounts`
-   **Purpose**: 列出所有当前正在监控的微信公众号及其基本信息。
-   **Input Schema**:
    ```json
    {
      "type": "object",
      "properties": {}
    }
    ```
-   **Output Format**: JSON
-   **Response Options**:
    -   `concise` (默认): `[{"biz_id": "...", "name": "..."}, ...]`
    -   `detailed`: `[{"biz_id": "...", "name": "...", "avatar_url": "...", "description": "...", "last_scraped_time": "..."}, ...]`
-   **Error Handling**: 
    -   `NoOfficialAccountsFoundError`: 当前没有已添加的公众号。
-   **Tool Annotations**:
    -   `readOnlyHint`: true
    -   `destructiveHint`: false
    -   `idempotentHint`: true
    -   `openWorldHint`: false

### 4.2.3 `scrape_official_account_articles`
-   **Tool Name**: `scrape_official_account_articles`
-   **Purpose**: 触发指定微信公众号的历史文章抓取任务。该工具将启动一个后台进程来执行抓取操作，并处理模拟浏览器访问、页面解析、内容提取和 Markdown 转换等复杂逻辑。
-   **Input Schema**:
    ```json
    {
      "type": "object",
      "properties": {
        "biz_id": {
          "type": "string",
          "description": "要抓取文章的微信公众号的 biz_id。"
        },
        "start_date": {
          "type": "string",
          "format": "date",
          "description": "抓取文章的起始日期 (YYYY-MM-DD)。例如：'2023-01-01'。",
          "optional": true
        },
        "end_date": {
          "type": "string",
          "format": "date",
          "description": "抓取文章的结束日期 (YYYY-MM-DD)。例如：'2023-12-31'。",
          "optional": true
        },
        "limit": {
          "type": "integer",
          "description": "限制抓取的文章数量。如果未指定，将尝试抓取所有可用的历史文章（受限于抓取策略）。",
          "optional": true,
          "minimum": 1,
          "maximum": 500 
        }
      },
      "required": ["biz_id"]
    }
    ```
-   **Output Format**: JSON
-   **Response Options**:
    -   `concise` (默认): `{"status": "started", "message": "已启动公众号 {biz_id} 的文章抓取任务。任务 ID: {task_id}"}`
    -   `detailed`: `{"status": "started", "message": "...", "task_id": "...", "estimated_completion_time": "...", "articles_found": 0, "articles_scraped": 0}`
-   **Error Handling**: 
    -   `OfficialAccountNotFound`: 指定的 `biz_id` 未在监控列表中。
    -   `ScrapingInProgressError`: 该公众号已有抓取任务正在进行中，请等待当前任务完成或取消。
    -   `InvalidDateRangeError`: `start_date` 或 `end_date` 格式不正确或范围无效（例如，结束日期早于开始日期）。
    -   `ScrapingTaskFailedError`: 抓取任务启动失败，可能由于内部错误或配置问题。
-   **Tool Annotations**:
    -   `readOnlyHint`: false
    -   `destructiveHint`: false
    -   `idempotentHint`: false (每次调用都会启动新任务，但会检查是否有重复任务)
    -   `openWorldHint`: true (涉及外部网络请求和内容抓取)

### 4.2.4 `get_scraped_articles`
-   **Tool Name**: `get_scraped_articles`
-   **Purpose**: 检索已抓取的微信公众号文章。Agent 可以根据公众号、关键词、时间范围等条件过滤文章，并选择返回 Markdown 格式的全文。
-   **Input Schema**:
    ```json
    {
      "type": "object",
      "properties": {
        "biz_id": {
          "type": "string",
          "description": "要检索文章的微信公众号的 biz_id。如果未提供，将搜索所有已抓取公众号的文章。",
          "optional": true
        },
        "keyword": {
          "type": "string",
          "description": "在文章标题或内容中搜索的关键词。支持模糊匹配。",
          "optional": true
        },
        "start_date": {
          "type": "string",
          "format": "date",
          "description": "文章发布起始日期 (YYYY-MM-DD)。",
          "optional": true
        },
        "end_date": {
          "type": "string",
          "format": "date",
          "description": "文章发布结束日期 (YYYY-MM-DD)。",
          "optional": true
        },
        "limit": {
          "type": "integer",
          "description": "限制返回的文章数量。默认返回 5 篇。",
          "optional": true,
          "minimum": 1,
          "maximum": 20 
        },
        "output_format": {
          "type": "string",
          "enum": ["markdown", "json"],
          "description": "返回文章内容的格式。'markdown' 将返回文章正文的 Markdown 格式，'json' 将返回文章的结构化元数据。",
          "default": "markdown",
          "optional": true
        }
      }
    }
    ```
-   **Output Format**: JSON (包含文章列表，文章内容根据 `output_format` 字段决定)
-   **Response Options**:
    -   `concise` (默认): `[{"title": "...", "article_url": "...", "publish_time": "..."}, ...]`
    -   `detailed`: `[{"title": "...", "author": "...", "publish_time": "...", "article_url": "...", "cover_image_url": "...", "content_markdown": "...", "biz_id": "..."}, ...]` (如果 `output_format` 为 `markdown`，则包含 `content_markdown` 字段)
-   **Error Handling**: 
    -   `NoArticlesFoundError`: 未找到符合条件的文章。
    -   `InvalidDateRangeError`: `start_date` 或 `end_date` 格式不正确或范围无效。
-   **Tool Annotations**:
    -   `readOnlyHint`: true
    -   `destructiveHint`: false
    -   `idempotentHint`: true
    -   `openWorldHint`: false

## 4.3 共享基础设施

-   **Web Scraping 辅助函数**：封装基于 `Selenium` 或 `Playwright` 的浏览器操作，包括页面加载、元素查找、滚动、点击、等待等。处理 User-Agent 轮换、代理 IP 管理、Cookie/Session 管理等。
-   **HTML 到 Markdown 转换工具**：将抓取到的文章 HTML 内容转换为干净、可读的 Markdown 格式。可能需要处理图片链接、代码块、表格等。
-   **错误处理工具**：统一的异常处理机制，捕获抓取过程中的各种错误（如网络错误、解析错误、反爬机制触发等），并转换为 Agent 可理解的错误信息。
-   **响应格式化函数**：根据 Agent 请求的 `Response Options` (concise/detailed) 格式化工具的输出。
-   **数据存储模块**：负责将抓取到的公众号信息和文章内容持久化到本地数据库（如 SQLite）。包括数据模型的定义、CRUD 操作。
-   **任务调度器**：用于管理 `scrape_official_account_articles` 任务的后台执行，包括任务的启动、停止、状态查询和结果回调。

## 4.4 非功能需求

-   **字符限制策略**：
    -   **默认 25,000 tokens**：工具返回的响应内容应尽量控制在 25,000 tokens 以内，以适应 Agent 的上下文窗口限制。
    -   对于 `get_scraped_articles` 工具，如果单篇文章内容过长，可能需要截断或提供分页机制（目前通过 `limit` 参数限制文章数量）。
-   **速率限制处理**：
    -   在 Web Scraping 过程中，严格控制对微信服务器的访问频率，通过设置随机延迟和间隔来避免触发反爬机制。
    -   MCP Server 内部对 `scrape_official_account_articles` 工具的调用频率进行限制，防止 Agent 滥用导致 IP 被封。
-   **超时策略**：
    -   Web Scraping 操作应设置合理的超时时间，防止长时间等待导致任务阻塞。
    -   MCP Server 对工具调用的响应时间也应有超时限制。
-   **大规模使用支持**：
    -   由于是本地单用户部署，当前版本不考虑大规模并发用户。但数据存储设计应具备一定的扩展性，以便未来升级。
    -   抓取任务应支持异步执行，避免阻塞主进程。

## 4.5 部署配置

-   **传输协议**：STDIO
-   **环境变量需求**：
    -   `WECHAT_SCRAPER_BROWSER_PATH` (可选): 指定浏览器可执行文件的路径，例如 Chrome 或 Edge。如果未设置，系统将尝试自动查找。
    -   `WECHAT_SCRAPER_DATA_DIR` (可选): 指定数据存储目录，用于存放数据库文件和抓取缓存。默认为 MCP Server 运行目录下的 `data` 文件夹。
-   **依赖列表**：
    -   Python 3.8+
    -   `FastAPI` (用于构建 MCP Server 内部 API，如果需要)
    -   `uvicorn` (ASGI 服务器，如果需要)
    -   `Selenium` 或 `Playwright` (用于模拟浏览器操作)
    -   `BeautifulSoup4` (用于 HTML 解析)
    -   `lxml` (可选，提高解析速度)
    -   `html2text` 或类似库 (用于 HTML 到 Markdown 转换)
    -   `SQLAlchemy` (用于数据库 ORM)
    -   `SQLite` (默认数据库)
    -   `requests` (用于网络请求，可能用于代理 IP 验证等)
    -   `python-dotenv` (用于加载环境变量)

## 4.6 评估场景

以下是 10 个复杂的、真实的评估场景，每个场景可能需要多次工具调用，并基于只读操作（或在必要时进行添加公众号操作），答案应可验证：

1.  **场景：** Agent 想要监控一个新发现的微信公众号“AI前沿观察”（假设其 biz_id 为 `MzU0NjQyMzQ1Ng==`），并立即获取其所有历史文章。
    -   **预期操作：** `add_official_account` (initial_scrape=true) -> `get_scraped_articles` (biz_id='MzU0NjQyMzQ1Ng==')
    -   **验证点：** 成功添加公众号，并返回该公众号的历史文章列表。

2.  **场景：** Agent 已经监控了多个公众号，现在想查看所有已监控的公众号列表。
    -   **预期操作：** `list_official_accounts`
    -   **验证点：** 返回所有已添加公众号的名称和 biz_id 列表。

3.  **场景：** Agent 发现公众号“技术深度解析”（假设 biz_id 为 `MzI0MjA1NjQ2Ng==`）最近更新了一系列关于“大模型”的文章，它想获取该公众号在 2023 年 10 月份所有包含“大模型”关键词的文章。
    -   **预期操作：** `scrape_official_account_articles` (biz_id='MzI0MjA1NjQ2Ng==', start_date='2023-10-01', end_date='2023-10-31') -> `get_scraped_articles` (biz_id='MzI0MjA1NjQ2Ng==', keyword='大模型', start_date='2023-10-01', end_date='2023-10-31')
    -   **验证点：** 成功抓取指定时间范围内的文章，并返回包含“大模型”关键词的文章列表及其 Markdown 全文。

4.  **场景：** Agent 想要获取公众号“产品经理说”（假设 biz_id 为 `MzA5NjQyMzQ1Ng==`）的最新 3 篇文章，并以 JSON 格式返回其元数据。
    -   **预期操作：** `scrape_official_account_articles` (biz_id='MzA5NjQyMzQ1Ng==', limit=3) -> `get_scraped_articles` (biz_id='MzA5NjQyMzQ1Ng==', limit=3, output_format='json')
    -   **验证点：** 返回该公众号最新 3 篇文章的 JSON 格式元数据。

5.  **场景：** Agent 想要查找所有已监控公众号中，标题包含“人工智能”的文章，不限时间，但只返回 5 篇。
    -   **预期操作：** `get_scraped_articles` (keyword='人工智能', limit=5)
    -   **验证点：** 返回所有公众号中标题包含“人工智能”的最新 5 篇文章列表。

6.  **场景：** Agent 尝试添加一个已经存在的公众号（例如，biz_id 为 `MzU0NjQyMzQ1Ng==`），并期望得到一个明确的错误提示。
    -   **预期操作：** `add_official_account` (biz_id='MzU0NjQyMzQ1Ng==')
    -   **验证点：** 返回 `OfficialAccountAlreadyExistsError` 错误信息。

7.  **场景：** Agent 尝试抓取一个不存在或未添加的公众号（例如，biz_id 为 `InvalidBizId`）的文章。
    -   **预期操作：** `scrape_official_account_articles` (biz_id='InvalidBizId')
    -   **验证点：** 返回 `OfficialAccountNotFound` 错误信息。

8.  **场景：** Agent 启动了一个公众号的抓取任务，然后立即尝试再次启动同一个公众号的抓取任务。
    -   **预期操作：** `scrape_official_account_articles` (biz_id='...') -> `scrape_official_account_articles` (biz_id='...')
    -   **验证点：** 第二次调用返回 `ScrapingInProgressError` 错误信息。

9.  **场景：** Agent 想要获取公众号“行业观察”（假设 biz_id 为 `MzA5NjQyMzQ1Ng==`）在 2022 年全年发布的文章，并确保获取到所有文章的 Markdown 全文。
    -   **预期操作：** `scrape_official_account_articles` (biz_id='MzA5NjQyMzQ1Ng==', start_date='2022-01-01', end_date='2022-12-31') -> `get_scraped_articles` (biz_id='MzA5NjQyMzQ1Ng==', start_date='2022-01-01', end_date='2022-12-31', output_format='markdown', limit=20) (可能需要多次调用 `get_scraped_articles` 并调整 `limit` 和分页逻辑来获取所有文章)
    -   **验证点：** 成功抓取并返回该公众号 2022 年所有文章的 Markdown 全文。

10. **场景：** Agent 想要查找所有已抓取文章中，内容包含“未来趋势”且发布于 2024 年的文章，并以 Markdown 格式返回。
    -   **预期操作：** `get_scraped_articles` (keyword='未来趋势', start_date='2024-01-01', end_date='2024-12-31', output_format='markdown')
    -   **验证点：** 返回所有符合条件的文章列表及其 Markdown 全文。

## 5. 规范完整性检查清单

-   [x] 明确每个工具的目的和价值
-   [x] 包含详细的输入/输出设计
-   [x] 定义清晰的错误处理策略
-   [x] 考虑 Agent 的上下文限制
-   [x] 提供真实的使用场景
-   [x] 遵循 MCP 最佳实践
-   [x] 明确传输协议选择及理由
-   [x] 包含部署配置说明