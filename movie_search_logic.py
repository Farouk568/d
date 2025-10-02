# --- ملف: movie_search_logic.py (النسخة النهائية) ---

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
أداة البحث التفاعلية عن الأفلام باستخدام MovieBox API
Interactive Movie Search Tool using MovieBox API
"""

import requests
import json
from typing import Dict, List, Any, Optional
try:
    import brotli
except ImportError:
    brotli = None

class MovieBoxSearcher:
    """
    فئة للبحث عن الأفلام والحصول على الروابط والترجمات من MovieBox API
    """
    
    def __init__(self):
        self.search_url = "https://moviebox.ph/wefeed-h5-bff/web/subject/search"
        self.stream_url_base = "https://fmoviesunblocked.net/wefeed-h5-bff/web/subject/play"
        self.caption_url_base = "https://moviebox.ph/wefeed-h5-bff/web/subject/caption"
        self.session = requests.Session()
        self.setup_headers()
    
    def setup_headers(self):
        """
        إعداد الـ Headers الأساسية للبحث
        """
        self.headers = {
            "accept": "application/json",
            "accept-encoding": "gzip, deflate, br, zstd",
            "accept-language": "en-US,en;q=0.6",
            "content-type": "application/json",
            "cookie": "i18n_lang=en; account=7687286686308878808|0|H5|1753483183|",
            "origin": "https://moviebox.ph",
            "sec-ch-ua": '"Not;A=Brand";v="99", "Brave";v="139", "Chromium";v="139"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "sec-gpc": "1",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
            "x-client-info": '{"timezone":"Africa/Casablanca"}'
        }

    def get_streaming_data(self, subject_id: str, detail_path: str, title: str, season: int = 0, episode: int = 0) -> Optional[Dict[str, Any]]:
        """
        الحصول على بيانات البث المباشر من API
        """
        streaming_url = f"{self.stream_url_base}?subjectId={subject_id}&se={season}&ep={episode}"
        referer = f"https://fmoviesunblocked.net/spa/videoPlayPage/movies/{detail_path}?id={subject_id}&type=/movie/detail"
        
        headers = {
            "User-Agent": self.headers["user-agent"],
            "Referer": referer,
            "Accept": "application/json",
            "Origin": "https://fmoviesunblocked.net",
            "x-client-info": self.headers["x-client-info"]
        }
        
        try:
            response = requests.get(streaming_url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None

    def search_movies(self, keyword: str, page: int = 1, per_page: int = 24) -> Optional[Dict[str, Any]]:
        """
        البحث عن الأفلام والمسلسلات
        """
        safe_keyword = keyword.replace(" ", "%20")
        referer = f"https://moviebox.ph/web/searchResult?keyword={safe_keyword}&utm_source=h5seo_www.google.com"
        self.headers["referer"] = referer
        
        payload = {"keyword": keyword, "page": page, "perPage": per_page, "subjectType": 0}
        
        try:
            response = self.session.post(self.search_url, headers=self.headers, json=payload, timeout=15)
            response.raise_for_status()
            try:
                return response.json()
            except json.JSONDecodeError:
                if brotli and 'br' in response.headers.get('content-encoding', ''):
                    decompressed = brotli.decompress(response.content)
                    return json.loads(decompressed.decode('utf-8'))
                return None
        except requests.exceptions.RequestException:
            return None

    def find_best_match(self, keyword: str, items: list) -> Optional[Dict[str, Any]]:
        """
        البحث عن أفضل تطابق للكلمة المفتاحية
        """
        if not items: return None
        clean_keyword = keyword.lower().strip()
        scored_items = []
        for item in items:
            title = item.get('title', '').lower()
            score = 0
            if clean_keyword == title: score += 100
            elif clean_keyword in title: score += 80
            scored_items.append((item, score))
        scored_items.sort(key=lambda x: x[1], reverse=True)
        return scored_items[0][0] if scored_items and scored_items[0][1] > 0 else items[0]

    def get_subtitles(self, subject_id: str, stream_id: str, detail_path: str) -> List[Dict[str, str]]:
        """
        الحصول على الترجمات لرابط بث محدد باستخدام stream_id.
        هذه النسخة النهائية تتعامل مع البنية الصحيحة للرد من الـ API.
        """
        caption_url = f"{self.caption_url_base}?format=MP4&id={stream_id}&subjectId={subject_id}"
        
        headers = {
            'accept': 'application/json, text/plain, */*',
            'accept-language': 'en-US,en;q=0.7',
            'cookie': self.headers['cookie'],
            'origin': 'https://moviebox.ph',
            'priority': 'u=1, i',
            'referer': f'https://moviebox.ph/web/detail/{detail_path}',
            'sec-ch-ua': self.headers['sec-ch-ua'],
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': self.headers['sec-ch-ua-platform'],
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': self.headers['user-agent'],
        }

        try:
            response = requests.get(caption_url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == 0 and isinstance(data.get("data"), dict):
                captions_list = data["data"].get("captions")
                
                if isinstance(captions_list, list):
                    return [
                        {"language": sub.get("lanName"), "url": sub.get("url")}
                        for sub in captions_list
                        if sub.get("url") and sub.get("lanName")
                    ]
                    
        except (requests.exceptions.RequestException, json.JSONDecodeError):
            pass
            
        return []