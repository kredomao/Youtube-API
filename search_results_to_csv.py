"""
検索結果をCSVに保存する拡張版
"""
from youtube_search_with_cursor import search_youtube
import csv
from datetime import datetime
import sys

def search_and_save_csv(api_key, q, output_file, max_results_per_page=50, max_pages=None):
    """
    YouTube検索を行い、結果をCSVファイルに保存する
    """
    results = []
    
    # 内部関数で一時的に結果を収集
    youtube = __import__('googleapiclient.discovery').discovery.build('youtube', 'v3', developerKey=api_key)
    page_token = None
    pages_fetched = 0

    try:
        while True:
            request = youtube.search().list(
                q=q,
                part='snippet',
                type='video',
                maxResults=max(1, min(50, int(max_results_per_page))),
                pageToken=page_token
            )
            response = request.execute()

            items = response.get('items', [])
            for item in items:
                vid = item.get('id', {}).get('videoId')
                snippet = item.get('snippet', {})
                title = snippet.get('title')
                channel = snippet.get('channelTitle')
                published_at = snippet.get('publishedAt')
                description = snippet.get('description', '')[:100]  # 最初の100文字
                
                if vid and title:
                    results.append({
                        'タイトル': title,
                        'URL': f'https://www.youtube.com/watch?v={vid}',
                        'チャンネル名': channel,
                        '公開日時': published_at,
                        '説明': description,
                        'videoId': vid
                    })

            pages_fetched += 1
            page_token = response.get('nextPageToken')

            if max_pages is not None and pages_fetched >= max_pages:
                break
            if not page_token:
                break

    except Exception as e:
        print(f"Error occurred: {e}")

    # CSVに保存
    if results:
        with open(output_file, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
        print(f"\nSaved {len(results)} results to {output_file}")
    else:
        print("No results found.")

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='YouTube search results to CSV')
    parser.add_argument('--api_key', required=True, help='YouTube Data API v3 キー')
    parser.add_argument('--q', required=True, help='検索クエリ')
    parser.add_argument('--output', default='results.csv', help='出力CSVファイル名')
    parser.add_argument('--max_pages', type=int, default=1, help='最大ページ数')
    
    args = parser.parse_args()
    max_pages = None if args.max_pages <= 0 else args.max_pages
    
    search_and_save_csv(
        api_key=args.api_key,
        q=args.q,
        output_file=args.output,
        max_results_per_page=50,
        max_pages=max_pages
    )
