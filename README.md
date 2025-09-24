# AI Chat with WebSocket and VAD

WebSocketを使用したリアルタイムAIチャットシステム。FastAPIバックエンドとNext.jsフロントエンドで構築され、Voice Activity Detection（VAD）機能を搭載。

## 機能

- WebSocketによるリアルタイム通信
- OpenAI GPT-4を使用したAI応答
- Voice Activity Detection（VAD）による音声検出
- テキストと音声の両方での入力対応
- ストリーミング応答表示

## セットアップ

### Docker Composeを使用（推奨）

1. 環境変数の設定:
```bash
cd backend
cp .env.example .env
# .envファイルを編集してOPENAI_API_KEYを設定
```

2. Docker Composeで起動:
```bash
docker-compose up -d
```

3. ブラウザで http://localhost:3000 を開く

4. 停止する場合:
```bash
docker-compose down
```

### 手動セットアップ

#### バックエンド

1. 依存関係のインストール:
```bash
cd backend
pip install -r requirements.txt
```

2. 環境変数の設定:
```bash
cp .env.example .env
# .envファイルを編集してOPENAI_API_KEYを設定
```

3. サーバーの起動:
```bash
python run.py
```

#### フロントエンド

1. 依存関係のインストール:
```bash
cd frontend
npm install
```

2. 開発サーバーの起動:
```bash
npm run dev
```

3. ブラウザで http://localhost:3000 を開く

## 使用方法

1. テキストメッセージを入力して送信
2. マイクボタンをクリックして音声録音（VAD機能付き）
3. リセットボタンで会話履歴をクリア

## 技術スタック

- **バックエンド**: FastAPI, WebSocket, OpenAI API, webrtcvad
- **フロントエンド**: Next.js, React, TypeScript, TailwindCSS, RecordRTC

## トラブルシューティング

### エラーログの確認

#### 1. ヘルスチェックの実行
```bash
./check_health.sh
```

#### 2. ログの確認
```bash
# すべてのログを確認
docker-compose logs

# バックエンドのログのみ
docker-compose logs backend

# リアルタイムでログを監視
docker-compose logs -f backend

# 最新の50行を表示
docker-compose logs --tail=50 backend
```

#### 3. WebSocket接続のテスト
```bash
python test_connection.py
```

### よくある問題と解決方法

#### Internal Server Error
1. OpenAI APIキーが正しく設定されているか確認:
   ```bash
   cat backend/.env | grep OPENAI_API_KEY
   ```

2. バックエンドコンテナを再起動:
   ```bash
   docker-compose restart backend
   ```

3. 詳細なエラーログを確認:
   ```bash
   docker-compose logs backend | grep ERROR
   ```

#### 接続できない
1. コンテナが起動しているか確認:
   ```bash
   docker-compose ps
   ```

2. ポートが使用されていないか確認:
   ```bash
   lsof -i :8000  # バックエンド
   lsof -i :3000  # フロントエンド
   ```

### 環境変数

バックエンドの環境変数（`backend/.env`）:

```bash
# 必須
OPENAI_API_KEY=your_api_key_here

# オプション（デバッグ）
DEBUG=true
LOG_LEVEL=DEBUG

# OpenAI設定
OPENAI_MODEL=gpt-4-turbo-preview
MAX_TOKENS=500
TEMPERATURE=0.7
```

### デバッグモード

デバッグモードを有効にすると、詳細なログが出力されます:

```bash
# docker-compose.yml で設定
environment:
  - DEBUG=true
  - LOG_LEVEL=DEBUG
```

### ログファイル

ログは以下の場所に保存されます:
- コンテナ内: `/app/logs/`
- ホスト: `./backend/logs/`
