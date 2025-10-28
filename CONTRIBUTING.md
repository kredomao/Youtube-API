# コントリビューションガイド

このプロジェクトに貢献していただき、ありがとうございます！

## セットアップ

### 1. リポジトリのクローン

```bash
git clone https://github.com/your-username/youtube-api-search.git
cd youtube-api-search
```

### 2. 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

### 3. 環境変数の設定

```bash
# .envファイルを作成
python setup_env.py

# または手動で作成
copy env.example .env
# .env を編集してAPI_KEYを設定
```

## セキュリティに関する注意事項

**重要**: 以下のファイルには機密情報（APIキーなど）が含まれているため、**絶対にコミットしないでください**：

- `.env`
- `credentials.json`
- `token.json`

これらは`.gitignore`に登録されています。

## 開発の流れ

1. 新しいブランチを作成
2. 変更を加える
3. テストを実行
4. プルリクエストを作成

## コードスタイル

- PythonのPEP 8スタイルに従ってください
- 関数とクラスにはdocstringを追加してください
- コメントは日本語または英語で記述してください
