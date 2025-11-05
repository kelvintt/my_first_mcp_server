# 工具选择与设计：微信公众号文章 MCP Server

根据用户需求，本 MCP Server 的核心功能是抓取微信公众号文章并提供给 AI Agent。考虑到 Agent-Centric 设计、工作流优先和上下文优化原则，我们设计以下工具：

## 1. 工具列表及优先级

1.  **`add_official_account`**: 添加要监控的微信公众号。
2.  **`list_official_accounts`**: 列出所有已添加的微信公众号。
3.  **`scrape_official_account_articles`**: 触发指定公众号的历史文章抓取任务。
4.  **`get_scraped_articles`**: 获取已抓取的文章内容。

## 2. 每个工具的目的和价值

### 2.1 `add_official_account`
-   **目的：** 允许 Agent 指定需要监控和抓取文章的微信公众号。
-   **价值：** 建立 Agent 与特定信息源之间的连接，是后续抓取操作的基础。

### 2.2 `list_official_accounts`
-   **目的：** 让 Agent 能够查看当前正在监控的公众号列表及其基本信息。
-   **价值：** 提供透明度，帮助 Agent 了解其可操作的范围，并作为其他工具（如 `scrape_official_account_articles`）的输入参考。

### 2.3 `scrape_official_account_articles`
-   **目的：** 启动一个异步任务，抓取指定微信公众号的历史文章。该工具将处理模拟浏览器访问、页面解析、内容提取和 Markdown 转换等复杂逻辑。
-   **价值：** 将复杂的抓取工作封装成一个简单的工具调用，Agent 无需关心底层实现细节，只需关注抓取结果。支持定期抓取和历史文章追溯。

### 2.4 `get_scraped_articles`
-   **目的：** 允许 Agent 根据多种条件（如公众号、关键词、时间范围）检索已抓取的文章，并以 Markdown 格式返回文章全文。
-   **价值：** 提供灵活的文章检索能力，Agent 可以方便地获取所需文章内容进行分析、总结或进一步处理。

## 3. 工具输入/输出设计

### 3.1 `add_official_account`
-   **Tool Name**: `add_official_account`
-   **Purpose**: 添加一个微信公众号到监控列表。
-   **Input Schema**:
    ```json
    {
      "type": "object",
      "properties": {
        "biz_id": {
          "type": "string",
          "description": "微信公众号的唯一标识符 (biz_id)，通常可以在公众号文章链接中找到。"
        },
        "name": {
          "type": "string",
          "description": "公众号的名称，用于 Agent 识别和显示。",
          "optional": true
        },
        "initial_scrape": {
          "type": "boolean",
          "description": "是否在添加后立即触发一次历史文章抓取。",
          "default": false,
          "optional": true
        }
      },
      "required": ["biz_id"]
    }
    ```
-   **Output Format**: JSON
-   **Response Options**: `concise` (默认) / `detailed`
    -   `concise`: `{"status": "success", "message": "公众号 {name} (biz_id: {biz_id}) 已添加。"}`
    -   `detailed`: 包含公众号的完整信息，以及是否触发了初始抓取任务的状态。
-   **Error Handling**: 
    -   `InvalidBizIdError`: `biz_id` 格式不正确。
    -   `OfficialAccountAlreadyExistsError`: 公众号已存在。
    -   `ScrapingFailedError`: 初始抓取失败。
-   **Tool Annotations**:
    -   `readOnlyHint`: false
    -   `destructiveHint`: false
    -   `idempotentHint`: true
    -   `openWorldHint`: false

### 3.2 `list_official_accounts`
-   **Tool Name**: `list_official_accounts`
-   **Purpose**: 列出所有已添加的微信公众号。
-   **Input Schema**:
    ```json
    {
      "type": "object",
      "properties": {}
    }
    ```
-   **Output Format**: JSON
-   **Response Options**: `concise` (默认) / `detailed`
    -   `concise`: 仅包含公众号名称和 `biz_id` 的列表。
    -   `detailed`: 包含每个公众号的完整信息 (如 `OfficialAccount` 数据模型中定义)。
-   **Error Handling**: 
    -   `NoOfficialAccountsFoundError`: 没有找到任何已添加的公众号。
-   **Tool Annotations**:
    -   `readOnlyHint`: true
    -   `destructiveHint`: false
    -   `idempotentHint`: true
    -   `openWorldHint`: false

### 3.3 `scrape_official_account_articles`
-   **Tool Name**: `scrape_official_account_articles`
-   **Purpose**: 触发指定微信公众号的历史文章抓取任务。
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
          "description": "抓取文章的起始日期 (YYYY-MM-DD)。",
          "optional": true
        },
        "end_date": {
          "type": "string",
          "format": "date",
          "description": "抓取文章的结束日期 (YYYY-MM-DD)。",
          "optional": true
        },
        "limit": {
          "type": "integer",
          "description": "限制抓取的文章数量。",
          "optional": true,
          "minimum": 1
        }
      },
      "required": ["biz_id"]
    }
    ```
-   **Output Format**: JSON
-   **Response Options**: `concise` (默认) / `detailed`
    -   `concise`: `{"status": "started", "message": "已启动公众号 {biz_id} 的文章抓取任务。"}`
    -   `detailed`: 包含任务 ID、预计完成时间等更多任务状态信息。
-   **Error Handling**: 
    -   `OfficialAccountNotFound`: 指定的 `biz_id` 未在监控列表中。
    -   `ScrapingInProgressError`: 该公众号已有抓取任务正在进行中。
    -   `InvalidDateRangeError`: `start_date` 或 `end_date` 格式不正确或范围无效。
    -   `ScrapingFailedError`: 抓取任务启动失败。
-   **Tool Annotations**:
    -   `readOnlyHint`: false
    -   `destructiveHint`: false
    -   `idempotentHint`: false (每次调用都会启动新任务)
    -   `openWorldHint`: true (抓取外部内容)

### 3.4 `get_scraped_articles`
-   **Tool Name**: `get_scraped_articles`
-   **Purpose**: 检索已抓取的微信公众号文章。
-   **Input Schema**:
    ```json
    {
      "type": "object",
      "properties": {
        "biz_id": {
          "type": "string",
          "description": "要检索文章的微信公众号的 biz_id。",
          "optional": true
        },
        "keyword": {
          "type": "string",
          "description": "在文章标题或内容中搜索的关键词。",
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
          "description": "限制返回的文章数量。",
          "optional": true,
          "minimum": 1,
          "maximum": 10
        },
        "output_format": {
          "type": "string",
          "enum": ["markdown", "json"],
          "description": "返回文章内容的格式。",
          "default": "markdown",
          "optional": true
        }
      }
    }
    ```
-   **Output Format**: JSON (包含文章列表，文章内容根据 `output_format` 字段决定)
-   **Response Options**: `concise` (默认) / `detailed`
    -   `concise`: 仅包含文章标题、URL 和发布时间。
    -   `detailed`: 包含 `Article` 数据模型中定义的所有字段，包括 `content_markdown`。
-   **Error Handling**: 
    -   `NoArticlesFoundError`: 未找到符合条件的文章。
    -   `InvalidDateRangeError`: `start_date` 或 `end_date` 格式不正确或范围无效。
-   **Tool Annotations**:
    -   `readOnlyHint`: true
    -   `destructiveHint`: false
    -   `idempotentHint`: true
    -   `openWorldHint`: false

## 4. 工具之间的协同关系

-   `add_official_account` 是其他工具的基础，必须先添加公众号才能进行抓取和查询。
-   `list_official_accounts` 可以帮助 Agent 了解当前可用的公众号，作为 `scrape_official_account_articles` 和 `get_scraped_articles` 的输入参考。
-   `scrape_official_account_articles` 负责数据的生产，`get_scraped_articles` 负责数据的消费。
-   Agent 的典型工作流可能是：`add_official_account` -> `scrape_official_account_articles` -> `get_scraped_articles`。