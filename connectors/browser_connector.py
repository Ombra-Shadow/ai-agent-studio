import requests


class BrowserConnector:

    name="browser"

    def search(self, query):
        url="https://api.duckduckgo.com/"
        response = requests.get(
            url,
            params={
                "q": query,
                "format": "json"
            }
        )
        return response.json()