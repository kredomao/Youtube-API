"""
環境変数のセットアップスクリプト
.envファイルを作成するためのヘルパースクリプト
"""
import os

def setup_env():
    """環境変数設定ファイルを作成"""
    api_key = input("Enter your YouTube Data API v3 key: ").strip()
    
    if not api_key:
        print("エラー: APIキーが入力されていません")
        return
    
    env_content = f"""# YouTube Data API v3 Settings
API_KEY={api_key}

# Optional: For OAuth2 (if you need user-specific access)
# CLIENT_ID=your_client_id_here
# CLIENT_SECRET=your_client_secret_here
"""
    
    with open('.env', 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print("\nSuccess! .env file created!")
    print("Warning: .env file contains sensitive information")
    print("It is registered in .gitignore and will not be committed to Git")

if __name__ == '__main__':
    setup_env()
