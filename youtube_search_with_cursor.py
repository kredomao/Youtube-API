# youtube_search_with_cursor.py
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import time

def search_youtube(api_key, q, max_results_per_page=50, max_pages=None, start_page_token=None, sleep_on_rate_limit=True):
    """
    YouTube Data API v3 を使ってキーワード検索を行い、タイトルとURLを表示する。
    - api_key: 取得した API キー
    - q: 検索クエリ（キーワード）
    - max_results_per_page: 1リクエストあたりの件数（最大50）
    - max_pages: 取得するページ数（Noneなら続けられるだけ）
    - start_page_token: 再開用に前回保存しておいた pageToken（Noneなら最初から）
    """
    youtube = build('youtube', 'v3', developerKey=api_key)
    page_token = start_page_token
    pages_fetched = 0

    try:
        while True:
            # 必ず type='video' にすることで videoId が返ってくることを期待する
            request = youtube.search().list(
                q=q,
                part='snippet',
                type='video',
                maxResults=max(1, min(50, int(max_results_per_page))),
                pageToken=page_token
            )
            response = request.execute()

            items = response.get('items', [])
            if not items:
                print("No items on this page.")
            for item in items:
                # 構造: item['id']['videoId'], item['snippet']['title']
                vid = item.get('id', {}).get('videoId')
                title = item.get('snippet', {}).get('title')
                if vid and title:
                    url = f'https://www.youtube.com/watch?v={vid}'
                    print(title, '-', url)
                else:
                    # video 以外が混ざる場合の保険（通常 type='video' なら不要）
                    print('[skipped non-video item]', item)

            pages_fetched += 1
            # 次ページの cursor（存在すれば）
            page_token = response.get('nextPageToken')
            # 取得した nextPageToken を保存すれば途中再開できる（アプリ側で保持）
            # print("nextPageToken:", page_token)

            # max_pages 制御
            if max_pages is not None and pages_fetched >= max_pages:
                print(f"Reached max_pages={max_pages}, stopping.")
                break

            if not page_token:
                print("No nextPageToken: finished.")
                break

            # マナーとして短いsleep（特に大量取得時にレート回避）
            if sleep_on_rate_limit:
                time.sleep(0.1)  # 必要に応じて調整

    except HttpError as e:
        # API エラー（クォータや制限など）
        print("An HTTP error occurred:", e)
        # 必要ならレスポンスコードをチェックしてリトライ戦略を立てる
    finally:
        # 最後の page_token を返してアプリで保存できるようにする
        return page_token

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='YouTube keyword search with cursor (pageToken)')
    parser.add_argument('--api_key', required=True, help='Your YouTube Data API v3 key')
    parser.add_argument('--q', required=True, help='Search query')
    parser.add_argument('--max_pages', type=int, default=1, help='Maximum pages to fetch (set 0 or omit to fetch only first page)')
    parser.add_argument('--start_page_token', default=None, help='pageToken to resume from (optional)')
    args = parser.parse_args()

    # max_pages のデフォルトをわかりやすく扱う
    max_pages = None if args.max_pages <= 0 else args.max_pages

    next_token = search_youtube(
        api_key=args.api_key,
        q=args.q,
        max_results_per_page=50,
        max_pages=max_pages,
        start_page_token=args.start_page_token
    )
    if next_token:
        print("You can save this nextPageToken to resume later:", next_token)

