"""
YouTube Data API v3 設定ファイル
"""
import json
import os
from dotenv import load_dotenv

# .envファイルを読み込む
load_dotenv()

def load_credentials():
    """credentials.json から認証情報を読み込む"""
    try:
        with open('credentials.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("Error: credentials.json が見つかりません")
        return None
    except json.JSONDecodeError:
        print("Error: credentials.json の形式が正しくありません")
        return None

def get_api_key():
    """
    APIキーを取得
    優先順位: 環境変数 > credentials.json
    """
    # 環境変数から取得を試みる
    api_key = os.getenv('API_KEY')
    if api_key:
        return api_key
    
    # credentials.jsonから取得を試みる
    creds = load_credentials()
    if creds:
        return creds.get('api_key')
    
    return None

