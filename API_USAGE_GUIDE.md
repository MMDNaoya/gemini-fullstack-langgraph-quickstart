


# LangGraph API Usage Guide

## 概要 (Overview)

このサービスは、Gemini Fullstack LangGraph QuickstartプロジェクトのAPIとして機能しています。サービスは`http://localhost:8123`で稼働しており、研究エージェントを外部から利用するためのRESTful APIを提供しています。

This service provides a RESTful API at `http://localhost:8123` for external access to a research agent powered by LangGraph and Google Gemini.

## サービスの詳細 (Service Details)

- **サービスURL**: http://localhost:8123
- **APIドキュメント**: http://localhost:8123/docs
- **OpenAPI仕様**: http://localhost:8123/openapi.json
- **アシスタント**: pro-search-agent (研究エージェント)
- **アシスタントID**: fe096781-5601-53d2-b2f6-0d3403f7e9ca

## APIエンドポイント (API Endpoints)

### 1. アシスタントの管理 (Assistant Management)

#### アシスタントのリスト表示
```bash
curl -X POST http://localhost:8123/assistants/search \
  -H "Content-Type: application/json" \
  -d '{}'
```

#### アシスタントの作成
```bash
curl -X POST http://localhost:8123/assistants \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-assistant",
    "description": "Custom research assistant",
    "config": {}
  }'
```

### 2. スレッドの管理 (Thread Management)

#### スレッドの作成
```bash
curl -X POST http://localhost:8123/threads \
  -H "Content-Type: application/json" \
  -d '{
    "metadata": {
      "type": "research",
      "topic": "AI Ethics"
    }
  }'
```

#### スレッドの状態取得
```bash
curl -X GET http://localhost:8123/threads/{thread_id}/state
```

### 3. 実行の管理 (Run Management)

#### ステートレス実行の作成 (Stateless Run)
```bash
curl -X POST http://localhost:8123/runs \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "fe096781-5601-53d2-b2f6-0d3403f7e9ca",
    "input": {
      "messages": [
        {
          "type": "human",
          "content": "What is artificial intelligence?"
        }
      ],
      "initial_search_query_count": 3,
      "max_research_loops": 2,
      "reasoning_model": "gemini-2.5-pro"  # Updated to current model
    }
  }'
```

#### スレッドでの実行作成
```bash
curl -X POST http://localhost:8123/threads/{thread_id}/runs \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "fe096781-5601-53d2-b2f6-0d3403f7e9ca",
    "input": {
      "messages": [
        {
          "type": "human",
          "content": "What is machine learning?"
        }
      ],
      "initial_search_query_count": 3,
      "max_research_loops": 2,
      "reasoning_model": "gemini-2.5-pro"  # Updated to current model
    }
  }'
```

## Pythonコード例 (Python Code Examples)

### 基本的な使用方法 (Basic Usage)

```python
import requests
import json

# API設定
BASE_URL = "http://localhost:8123"
ASSISTANT_ID = "fe096781-5601-53d2-b2f6-0d3403f7e9ca"

def create_research_run(question, initial_queries=3, max_loops=2):
    """研究リクエストを作成"""
    url = f"{BASE_URL}/runs"
    
    payload = {
        "assistant_id": ASSISTANT_ID,
        "input": {
            "messages": [
                {
                    "type": "human",
                    "content": question
                }
            ],
            "initial_search_query_count": initial_queries,
            "max_research_loops": max_loops,
            "reasoning_model": "gemini-2.5-pro"  # Updated to current model
        }
    }
    
    response = requests.post(url, json=payload)
    return response.json()

# 使用例
result = create_research_run(
    "What is artificial intelligence?",
    initial_queries=2,
    max_loops=1
)

print(f"Run ID: {result['run_id']}")
print(f"Thread ID: {result['thread_id']}")
print(f"Status: {result['status']}")
```

### スレッドを使用した永続的な会話 (Threaded Conversation)

```python
class LangGraphAPI:
    def __init__(self, base_url="http://localhost:8123"):
        self.base_url = base_url
        self.assistant_id = ASSISTANT_ID
    
    def create_thread(self, metadata=None):
        """新しいスレッドを作成"""
        payload = {"metadata": metadata or {}}
        response = requests.post(f"{self.base_url}/threads", json=payload)
        return response.json()["thread_id"]
    
    def create_run(self, thread_id, question, **config):
        """スレッドで実行を作成"""
        payload = {
            "assistant_id": self.assistant_id,
            "input": {
                "messages": [{"type": "human", "content": question}],
                "initial_search_query_count": config.get('initial_queries', 3),
                "max_research_loops": config.get('max_loops', 2),
                "reasoning_model": "gemini-2.5-pro"  # Updated to current model
            }
        }
        response = requests.post(f"{self.base_url}/threads/{thread_id}/runs", json=payload)
        return response.json()["run_id"]
    
    def get_thread_state(self, thread_id):
        """スレッドの状態を取得"""
        response = requests.get(f"{self.base_url}/threads/{thread_id}/state")
        return response.json()

# 使用例
api = LangGraphAPI()

# スレッドを作成
thread_id = api.create_thread({"type": "research", "topic": "AI"})

# 実行を作成
run_id = api.create_run(
    thread_id,
    "What are the ethical considerations of AI?",
    initial_queries=3,
    max_loops=2
)

# 結果を取得
state = api.get_thread_state(thread_id)
messages = state.get("values", {}).get("messages", [])

for msg in messages:
    if msg.get("type") == "ai":
        print(f"AI Response: {msg.get('content', '')}")
```

## 設定オプション (Configuration Options)

### 研究パラメータ (Research Parameters)

| パラメータ | 説明 | デフォルト値 | 推奨値 |
|-----------|------|-------------|--------|
| `initial_search_query_count` | 初期検索クエリの数 | 3 | 1-5 |
| `max_research_loops` | 最大研究ループ数 | 2 | 1-5 |
| `reasoning_model` | 推論モデル | gemini-2.5-pro | gemini-2.5-pro |

### 使用例 (Usage Examples)

#### クイックリサーチ (Quick Research)
```python
result = create_research_run(
    "What is blockchain?",
    initial_queries=2,
    max_loops=1
)
```

#### 包括的リサーチ (Comprehensive Research)
```python
result = create_research_run(
    "What are the latest developments in renewable energy?",
    initial_queries=4,
    max_loops=3
)
```

#### 深層分析 (Deep Analysis)
```python
result = create_research_run(
    "Analyze the impact of AI on society",
    initial_queries=5,
    max_loops=5
)
```

## レスポンス構造 (Response Structure)

### ステートレス実行のレスポンス (Stateless Run Response)

```json
{
  "run_id": "019902a6-723b-7152-b801-0996accd452c",
  "thread_id": "f50a7270-15a3-4ec6-a817-4fb944efe6aa",
  "assistant_id": "fe096781-5601-53d2-b2f6-0d3403f7e9ca",
  "status": "completed",
  "metadata": {
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:05:00Z"
  },
  "kwargs": {},
  "multitask_strategy": "restart",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:05:00Z"
}
```

### スレッド状態のレスポンス (Thread State Response)

```json
{
  "values": {
    "messages": [
      {
        "type": "human",
        "content": "What is artificial intelligence?",
        "id": "1"
      },
      {
        "type": "ai",
        "content": "Artificial intelligence (AI) is a broad field...",
        "id": "2"
      }
    ]
  },
  "next": [],
  "tasks": [],
  "metadata": {},
  "created_at": "2024-01-01T00:00:00Z",
  "checkpoint": {},
  "interrupts": []
}
```

## エラーハンドリング (Error Handling)

### 基本的なエラーハンドリング

```python
import requests

try:
    response = requests.post(f"{BASE_URL}/runs", json=payload)
    response.raise_for_status()  # HTTPエラーを発生
    
    result = response.json()
    print("Success:", result)
    
except requests.exceptions.RequestException as e:
    print(f"Network error: {e}")
except json.JSONDecodeError as e:
    print(f"JSON decode error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

### HTTPステータスコードの処理

```python
response = requests.post(url, json=payload)

if response.status_code == 200:
    result = response.json()
    print("Success")
elif response.status_code == 400:
    print("Bad request:", response.json())
elif response.status_code == 404:
    print("Resource not found")
elif response.status_code == 500:
    print("Internal server error")
else:
    print(f"Unexpected status: {response.status_code}")
```

## ベストプラクティス (Best Practices)

### 1. 接続の確認 (Connection Verification)

```python
def check_api_health():
    try:
        response = requests.get(f"{BASE_URL}/ok", timeout=5)
        return response.status_code == 200
    except:
        return False

if not check_api_health():
    print("API is not available")
    return
```

### 2. 適切なタイムアウト設定 (Appropriate Timeout Settings)

```python
# 長時間実行されるタスクには長いタイムアウトを設定
response = requests.post(
    url, 
    json=payload, 
    timeout=300  # 5分タイムアウト
)
```

### 3. リトライロジック (Retry Logic)

```python
import time

def make_request_with_retry(url, payload, max_retries=3, delay=1):
    for attempt in range(max_retries):
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(delay * (attempt + 1))
```

### 4. リソースのクリーンアップ (Resource Cleanup)

```python
def cleanup_resources(thread_ids):
    """不要なスレッドを削除"""
    for thread_id in thread_ids:
        try:
            requests.delete(f"{BASE_URL}/threads/{thread_id}")
        except:
            pass  # エラーは無視
```

## 高度な使用方法 (Advanced Usage)

### ストリーミング実行 (Streaming Runs)

```python
# ストリーミングエンドポイントを使用
response = requests.post(
    f"{BASE_URL}/threads/{thread_id}/runs/stream",
    json=payload,
    stream=True
)

for line in response.iter_lines():
    if line:
        data = json.loads(line)
        print(f"Event: {data.get('type', 'unknown')}")
```

### バッチ実行 (Batch Runs)

```python
# 複数のリクエストをバッチで実行
batch_payload = {
    "runs": [
        {
            "assistant_id": ASSISTANT_ID,
            "input": {"messages": [{"type": "human", "content": "Question 1"}]}
        },
        {
            "assistant_id": ASSISTANT_ID,
            "input": {"messages": [{"type": "human", "content": "Question 2"}]}
        }
    ]
}

response = requests.post(f"{BASE_URL}/runs/batch", json=batch_payload)
```

## まとめ (Summary)

このLangGraph APIは、以下の特徴を持つ強力な研究エージェントです：

- **RESTful API**: 標準的なHTTPリクエスト/レスポンス
- **ステートレスとステートフル**: 一時的な実行と永続的なスレッドの両方をサポート
- **構成可能**: 研究パラメータを柔軟に設定可能
- **包括的**: Web検索、反復的改善、引用付き回答を提供
- **スケーラブル**: 複数の同時実行をサポート

APIドキュメント（`/docs`）でインタラクティブな探索や、OpenAPI仕様（`/openapi.json`）で詳細なエンドポイント情報を確認できます。

---

**注意**: 実際の使用には有効なGEMINI_API_KEYが必要です。本番環境では適切な認証とセキュリティ対策を実装してください。

**Note**: Actual usage requires a valid GEMINI_API_KEY. For production use, implement proper authentication and security measures.


