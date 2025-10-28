"""
検索結果に詳細情報（再生回数、公開日など）を追加して取得
videos.list を使った効率的な方法
"""
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import time

def search_with_details(api_key, q, max_results_per_page=50, max_pages=None, start_page_token=None):
    """
    検索して videoId を取得し、videos.list で詳細情報を取得
    """
    youtube = build('youtube', 'v3', developerKey=api_key)
    page_token = start_page_token
    pages_fetched = 0

    try:
        while True:
            # 1. 検索で videoId を取得
            search_response = youtube.search().list(
                q=q,
                part='snippet',
                type='video',
                maxResults=max(1, min(50, int(max_results_per_page))),
                pageToken=page_token
            ).execute()

            items = search_response.get('items', [])
            if not items:
                print("No items on this page.")
                break

            # videoId をまとめて取得
            video_ids = [item['id']['videoId'] for item in items]
            
            # 2. videos.list で詳細情報を一括取得
            videos_response = youtube.videos().list(
                part='snippet,statistics,contentDetails',
                id=','.join(video_ids)
            ).execute()

            # 詳細情報を表示
            for video in videos_response.get('items', []):
                video_id = video['id']
                snippet = video['snippet']
                stats = video.get('statistics', {})
                content_details = video.get('contentDetails', {})
                
                title = snippet['title']
                channel = snippet['channelTitle']
                published = snippet['publishedAt']
                views = stats.get('viewCount', '0')
                likes = stats.get('likeCount', '0')
                duration = content_details.get('duration', 'N/A')
                description = snippet.get('description', '')[:150]
                
                url = f'https://www.youtube.com/watch?v={video_id}'
                
                print("=" * 80)
                print(f"Title: {title}")
                print(f"URL: {url}")
                print(f"Channel: {channel}")
                print(f"Published: {published}")
                print(f"Views: {views:,}")
                print(f"Likes: {likes:,}")
                print(f"Duration: {duration}")
                print(f"Description: {description}...")
                print()

            pages_fetched += 1
            page_token = search_response.get('nextPageToken')

            if max_pages is not None and pages_fetched >= max_pages:
                print(f"Reached max_pages={max_pages}, stopping.")
                break
            if not page_token:
                print("No nextPageToken: finished.")
                break

            time.sleep(0.1)

    except HttpError as e:
        print("An HTTP error occurred:", e)
    finally:
        return page_token

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='YouTube検索（詳細情報付き）')
    parser.add_argument('--api_key', required=True, help='YouTube Data API v3 キー')
    parser.add_argument('--q', required=True, help='検索クエリ')
    parser.add_argument('--max_pages', type=int, default=1, help='最大ページ数')
    parser.add_argument('--start_page_token', default=None, help='Resume pageToken')
    
    args = parser.parse_args()
    max_pages = None if args.max_pages <= 0 else args.max_pages

    next_token = search_with_details(
        api_key=args.api_key,
        q=args.q,
        max_pages=max_pages,
        start_page_token=args.start_page_token
    )
    if next_token:
        print("次のpageToken:", next_token)
