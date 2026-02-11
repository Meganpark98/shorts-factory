import os
import requests
from crewai.tools import BaseTool

class PexelsSearchTool(BaseTool):
    name: str = "Pexels Image Search"
    description: str = "Search for high-quality images on Pexels. Input should be a search query string (e.g., 'angry office worker')."
    
    def _run(self, query: str) -> str:
        api_key = os.getenv("PEXELS_API_KEY")
        
        # [디버깅] 호출 로그 출력
        print(f"\n[Pexels Tool] Searching for: {query}...")

        if not api_key:
            print("[Pexels Tool] Error: API Key missing")
            return "Error: PEXELS_API_KEY not found."

        headers = {"Authorization": api_key}
        params = {
            "query": query,
            "per_page": 1,
            "orientation": "portrait",
            "locale": "ko-KR"
        }
        
        try:
            response = requests.get("https://api.pexels.com/v1/search", headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data['photos']:
                photo = data['photos'][0]
                image_url = photo['src']['original']
                print(f"[Pexels Tool] Found: {image_url}") # [디버깅]
                return image_url
            else:
                print(f"[Pexels Tool] No images found.") # [디버깅]
                return "No image found"
                
        except Exception as e:
            print(f"[Pexels Tool] Error: {str(e)}") # [디버깅]
            return f"Error searching Pexels: {str(e)}"