"""
YouTube検索の使用例
"""
import sys
from config import get_api_key

def example_basic_search():
    """基本的な検索の例"""
    from youtube_search_with_cursor import search_youtube
    
    api_key = get_api_key()
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("⚠️ エラー: credentials.json に APIキーを設定してください")
        print("   例: {\"api_key\": \"あなたのAPIキー\"}")
        sys.exit(1)
    
    # 検索キーワード
    q = "Python チュートリアル"
    
    print(f"📺 キーワード: {q}")
    print("=" * 80)
    
    # 最初の1ページ（最大50件）を取得
    next_token = search_youtube(
        api_key=api_key,
        q=q,
        max_results_per_page=50,
        max_pages=1
    )
    
    if next_token:
        print(f"\n💡 次のページトークン: {next_token}")
        print("   このトークンを使って続きから取得できます")

def example_csv_export():
    """CSV出力の例"""
    from search_results_to_csv import search_and_save_csv
    
    api_key = get_api_key()
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("⚠️ エラー: credentials.json に APIキーを設定してください")
        sys.exit(1)
    
    q = "機械学習 初心者"
    output_file = "example_results.csv"
    
    print(f"📊 キーワード: {q}")
    print(f"📁 出力ファイル: {output_file}")
    print("=" * 80)
    
    search_and_save_csv(
        api_key=api_key,
        q=q,
        output_file=output_file,
        max_pages=1
    )

def example_with_details():
    """詳細情報付きの検索例"""
    from search_with_details import search_with_details
    
    api_key = get_api_key()
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("⚠️ エラー: credentials.json に APIキーを設定してください")
        sys.exit(1)
    
    q = "プログラミング 入門"
    
    print(f"🔍 キーワード: {q}")
    print("=" * 80)
    
    search_with_details(
        api_key=api_key,
        q=q,
        max_pages=1
    )

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='YouTube検索の使用例')
    parser.add_argument('--mode', choices=['basic', 'csv', 'details'], default='basic',
                       help='実行モード: basic=基本検索, csv=CSV出力, details=詳細情報')
    
    args = parser.parse_args()
    
    if args.mode == 'basic':
        example_basic_search()
    elif args.mode == 'csv':
        example_csv_export()
    elif args.mode == 'details':
        example_with_details()
