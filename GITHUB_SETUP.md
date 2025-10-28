# GitHub アップロード手順

このプロジェクトをGitHubにアップロードするための手順です。

## 🚀 セットアップ手順

### 1. ローカル環境の準備

```bash
# リポジトリの初期化（まだの場合）
git init

# 必要なファイルを確認
dir
```

### 2. 機密情報の確認

**以下のファイルは絶対にコミットしないでください：**

- ✅ `.env` - 環境変数ファイル（APIキー含む）
- ✅ `credentials.json` - 認証情報ファイル
- ✅ `token.json` - OAuthトークン
- ✅ `*.csv` - 出力ファイル
- ✅ `thumbnails/` - サムネイル画像

これらは`.gitignore`に登録されています。

### 3. ファイルの追加とコミット

```bash
# 変更をステージング
git add .

# コミット
git commit -m "Initial commit: YouTube API Search Tool"

# GitHub リポジトリを作成してプッシュ
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

### 4. 使用する側のセットアップ手順

他のユーザーがこのプロジェクトを使う場合：

```bash
# リポジトリをクローン
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME

# 依存ライブラリをインストール
pip install -r requirements.txt

# 環境変数を設定（2つの方法）
# 方法1: ヘルパースクリプトを使用
python setup_env.py

# 方法2: 手動で作成
copy env.example .env
# .env を編集して API_KEY を設定

# 実行
python yt_search_full.py --q "search query" --max_results 10 --format csv html
```

## 📝 必要な環境変数

### `.env` ファイルの設定

```env
# YouTube Data API v3 Settings
API_KEY=YOUR_API_KEY_HERE
```

### APIキーの取得方法

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. プロジェクトを作成または選択
3. 「APIとサービス」→「ライブラリ」
4. 「YouTube Data API v3」を検索して有効化
5. 「認証情報」→「APIキーを作成」でAPIキーを取得

## 🔒 セキュリティチェックリスト

コミット前に以下を確認：

- [ ] `.env` がコミットされていないか
- [ ] `credentials.json` がコミットされていないか
- [ ] 機密情報がREADMEやコメントに含まれていないか
- [ ] `.gitignore` に適切なファイルが追加されているか

## 🚨 機密情報をコミットしてしまった場合

```bash
# Git履歴から完全に削除
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch .env" --prune-empty --tag-name-filter cat -- --all

# リモートに強制プッシュ（注意: 共同作業者に通知）
git push origin --force --all
```

## 📄 ライセンス

MIT License - 詳細は [LICENSE](LICENSE) を参照してください
