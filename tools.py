from langchain.tools import tool
import requests
from bs4 import BeautifulSoup  #this is a python library used to scrape content fromthe websites
from tavily import TavilyClient
import os
from rich import print
from dotenv import load_dotenv
load_dotenv()


tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


@tool
def web_search(query : str) -> str:
    """Search the web for recent and relliable information on a topic. returns title, urls and snippets"""
    results = tavily.search(query = query, max_results= 3) #there are 3 results and many other things that have returned and all the results have there own title url content
    
    out = []
    
    for r in results["results"]:  #because we had many things in o/p and we want to apply loop on results from all those things
        out.append(
            f"Title : {r["title"]}\nURL: {r["url"]}\nSnippet: {r["content"][:300]}\n"  #we have a list inside the result that has title,url and content we want that here 
        )
    return "\n--------\n".join(out) #if we have a list of multiple strings then we have to use join and it becomes one big string

@tool
def scrape_tool(url: str) -> str:
    """scrape and return the clean text from the url that is give for the deeper understanding"""
    try:   #try and except are used to handle errors so that your program doesn't crash if something goes wrong.
        resp = requests.get(url , timeout = 8, headers = {"User-Agent" : "Mozilla/5.0"}) #without user agent website will think request is coming from a unknown source with user agent website knows request is coming from a browser
        soup = BeautifulSoup(resp.txt, "html.parser") #html.parser means: read the html code and understand the structure, resp.txt: Give me the content (HTML/text) that the website sent back
        #above beautiful soap will save all the txt and understand the structure as we passed inside ()
        for tag in soup(["script" , "style" , "nav" , "footer"]):
            tag.decompose() #by this we are removing the mentioned things on the line above from the retrived text
        return soup.get_text(separator =" ", strip = True)[:3000] 
        #now we will get the final txt from soup and seperator tell when joining text from different HTML tags put a space between them
        #strip means: Remove extra spaces and newlines from the beginning and end of each piece of text
    except Exception as e:  #catch any type of error like no internet, website not found... as e
        return f"Could not scrape URL: {str(e)}" #converts the error into a normal string so you can print or return it