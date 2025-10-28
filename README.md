# YouTube Data API v3 キーワード検索ツール

YouTube Data API v3 を使ってキーワード検索を行い、タイトルとURLを取得するPythonスクリプトです。

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📋 必要な準備

### 1. 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

### 2. APIキーの設定

**方法1: 環境変数を使用（推奨・GitHub公開時に安全）**

`.env`ファイルを作成してAPIキーを設定します：

```bash
# テンプレートから作成
copy env.example .env

# .envを編集してAPIキーを設定
# API_KEY=あなたのAPIキー
```

または、ヘルパースクリプトを使用：

```bash
python setup_env.py
```

**方法2: credentials.json を使用（従来の方法）**

`credentials.json` ファイルを編集して、あなたの YouTube Data API v3 の APIキーを設定してください。

```json
{
  "client_id": "YOUR_CLIENT_ID_HERE",
  "client_secret": "YOUR_CLIENT_SECRET_HERE",
  "api_key": "YOUR_API_KEY_HERE"
}
```

**方法3: コマンドライン引数で直接指定**

```bash
python yt_search_full.py --api_key YOUR_API_KEY --q "search query"
```

**APIキーの取得方法：**
1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. プロジェクトを作成または選択
3. 「APIとサービス」→「ライブラリ」
4. 「YouTube Data API v3」を検索して有効化
5. 「認証情報」→「APIキーを作成」でAPIキーを取得

**重要**: `credentials.json` や `.env` ファイルは **絶対にGitHubにプッシュしないでください**！
`.gitignore` に登録されていますが、念のため確認してください。

## 🚀 使い方

### 基本的な使い方

**環境変数を使用する場合（APIキーを入力する必要がない）：**

```bash
python youtube_search_with_cursor.py --q "検索キーワード"
```

**APIキーをコマンドラインで指定する場合：**

```bash
python youtube_search_with_cursor.py --api_key YOUR_API_KEY --q "検索キーワード"
```

### 複数ページの取得

```bash
# 最初の3ページを取得
python youtube_search_with_cursor.py --api_key YOUR_API_KEY --q "検索キーワード" --max_pages 3
```

### 途中から再開する

前回の検索結果の `nextPageToken` を使って続きから取得できます：

```bash
python youtube_search_with_cursor.py --api_key YOUR_API_KEY --q "検索キーワード" --start_page_token YOUR_PAGE_TOKEN
```

## 📝 コマンドライン引数

- `--api_key`: YouTube Data API v3 の APIキー（必須）
- `--q`: 検索クエリ（必須）
- `--max_pages`: 取得する最大ページ数（デフォルト: 1、0で全ページ）
- `--start_page_token`: 途中から再開するためのページトークン（オプション）

## 📌 実装している機能

- ✅ キーワード検索
- ✅ ページネーション（cursor / pageToken）対応
- ✅ タイトルとURLの表示
- ✅ レート制限回避のためのsleep機能
- ✅ 中断・再開機能
- ✅ CSV出力機能
- ✅ 詳細情報（再生回数、いいね数等）取得機能

## 🔧 クイックセットアップ

### ステップ 1: リポジトリのクローン

```bash
git clone https://github.com/your-username/youtube-api-search.git
cd youtube-api-search
```

### ステップ 2: 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

### ステップ 3: 認証情報の設定

環境変数方式（推奨）：

```bash
# .envファイルを作成
python setup_env.py

# または手動で作成
copy env.example .env
# .env を編集してAPI_KEYを設定
```

### ステップ 4: 実行

```bash
python yt_search_full.py --q "腹筋 筋トレ" --max_results 10 --format csv html
```

## 🎮 実行例

### 例1: 基本的な検索（Pythonスクリプトから）

```python
python example_usage.py --mode basic
```

### 例2: CSV出力

```python
python example_usage.py --mode csv
```

### 例3: 詳細情報付き検索

```python
python example_usage.py --mode details
```

## ⚠️ 注意事項

1. **クォータ**: YouTube Data API v3 には1日あたりのクォータ制限があります
2. **maxResults**: 1リクエストあたり最大50件まで
3. **レート制限**: 大量取得時は自動的にsleepが入ります

## 🎯 拡張スクリプト

### 1. CSV出力版 (`search_results_to_csv.py`)

検索結果をCSVファイルに保存します：

```bash
python search_results_to_csv.py --api_key YOUR_API_KEY --q "検索キーワード" --output results.csv --max_pages 3
```

**出力内容：**
- タイトル
- URL
- チャンネル名
- 公開日時
- 説明（最初の100文字）
- videoId

### 2. 詳細情報取得版 (`search_with_details.py`)

再生回数、いいね数、動画時間などの詳細情報を取得します：

```bash
python search_with_details.py --api_key YOUR_API_KEY --q "検索キーワード" --max_pages 2
```

**表示される情報：**
- タイトルとURL
- チャンネル名
- 公開日時
- 再生回数
- いいね数
- 動画時間
- 説明

## 📚 関連リンク

- [YouTube Data API v3 ドキュメント](https://developers.google.com/youtube/v3)
- [Python クイックスタート](https://developers.google.com/youtube/v3/quickstart/python)
- [ページネーション実装ガイド](https://developers.google.com/youtube/v3/guides/implementation/pagination)
- [Search: list API](https://developers.google.com/youtube/v3/docs/search/list)
- [Videos: list API](https://developers.google.com/youtube/v3/docs/videos/list)
