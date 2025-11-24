import os
from firecrawl import FirecrawlApp
from dotenv import load_dotenv

load_dotenv()

class FirecrawlService:
    def __init__(self):
        api_key = os.getenv("FIRECRAWL_API_KEY")
        if not api_key:
            raise ValueError("FIRECRAWL_API_KEY not found")
        self.app = FirecrawlApp(api_key=api_key)

    def search_companies(self,query:str,num_results:int=5):
        try:
            result = self.app.search(
                query=f"{query} company pricing",
                limit= num_results,
                scrape_options = {
                    "formats": ["markdown"]
                }
            )
            # SearchData object has .web attribute containing the list of results
            if hasattr(result, 'web') and result.web:
                # Convert SearchResultWeb objects to dictionaries
                return [item.model_dump() if hasattr(item, 'model_dump') else item for item in result.web]
            elif hasattr(result, 'data') and result.data:
                return [item.model_dump() if hasattr(item, 'model_dump') else item for item in result.data]
            else:
                print(f"WARNING: No results found or unexpected result type: {type(result)}")
                return []
        except Exception as e:
            print(f"ERROR in search_companies: {e}")
            return []
    

    def scarpe_company_pages(self,url:str):
        try:
            result = self.app.scrape(
                url,
                formats = ["markdown"]
            )
            # Return the result object directly - it should have a .markdown attribute
            return result
        except Exception as e:
            print(f"ERROR in scarpe_company_pages for {url}: {e}")
            return None


        