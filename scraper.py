import requests
import json
import os
from bs4 import BeautifulSoup

from log import log_info, log_error

base_url = "https://redflag.org.au"

base_dir = os.path.dirname(os.path.abspath(__file__))
articles_path = os.path.join(base_dir, 'articles.json')

# Find all article titles
def get_titles(bs):
    anchors = bs.find_all('a')

    found = []
    
    articles = []
    for anchor in anchors:
        href = anchor.get('href')
        
        if 'article' not in href:
            continue
        
        if 'marxistleftreview' in href:
            continue
        
        title = ""

        title = anchor.get_text(strip=True)
        if title == "":
            try:
                title = anchor.find("h2").get_text(strip=True)
            except:
                pass
        
        for article in articles:
            if article['href'] == (base_url + href):
                articles.remove(article)
        
        new_article = {
            'title': title,
            'href': base_url + href
        }
        articles.append(new_article)
    
    log_info('Scraped new articles')
    return articles

def get_old_articles():
    old_articles = None
    with open(articles_path, 'r') as fd:
        return json.load(fd)

# checks if articles are different
# returns list of new articles if there is a difference
# otherwise returns None
def compare_articles(old, new):
    new_articles = []
    for article in new:
        if article not in old:
            new_articles.append(article)
    
    if new_articles == []:
        return None
    
    return new_articles

def save_new_articles(articles):
    with open(articles_path, 'w') as fd:
        json.dump(articles, fd, ensure_ascii=False, indent=4)
    
    log_info('Saved new articles to articles.json')

def new_articles_ntfy(articles):
    ntfy_endpoint = "https://ntfy.sh/Redflag-Updates"
    data = ""
    
    i = 0
    while i < 5 and i < len(articles):
        data = data + f"🚩 {articles[i]['title']}\n"
        i = i + 1
    
    headers = {
        "Title": "New articles on Redflag!",
        "Click": "https://redflag.org.au/",
        "Tags": "newspaper, tada"
    }
    
    requests.post(ntfy_endpoint, data=data.encode("utf-8"), headers=headers)
    

if __name__ == '__main__':
    response = requests.get(base_url)
    soup = BeautifulSoup(response.text, 'html.parser')
    updated_articles = get_titles(soup)
    old_articles = get_old_articles()
    
    new_articles = updated_articles
    if len(old_articles) != 0:
        new_articles = compare_articles(old_articles, updated_articles)
        if new_articles is not None:
            new_articles_ntfy(new_articles)
    else:
        new_articles_ntfy(new_articles)
    
    save_new_articles(updated_articles)