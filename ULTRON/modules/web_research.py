"""
ULTRON Web Research Module
Echtzeit-Internet-Recherche mit Perplexity, DuckDuckGo und Google

Author: Jonas Roelcke / Atticus AI
"""

import os
import json
import requests
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime
import re

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class SearchResult:
    """Ein einzelnes Suchergebnis"""
    title: str
    url: str
    snippet: str
    source: str = ""
    timestamp: str = ""


@dataclass
class ResearchReport:
    """Kompletter Recherche-Bericht"""
    query: str
    summary: str
    results: List[SearchResult]
    sources: List[str]
    timestamp: datetime


# =============================================================================
# PERPLEXITY AI RESEARCH
# =============================================================================

class PerplexityResearch:
    """Internet-Recherche mit Perplexity AI"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("PERPLEXITY_API_KEY")
        self.base_url = "https://api.perplexity.ai"
    
    def search(self, query: str, focus: str = "internet") -> ResearchReport:
        """
        Führt eine Recherche durch
        
        Args:
            query: Suchanfrage
            focus: 'internet', 'academic', 'news', 'writing'
        """
        if not self.api_key:
            return self._fallback_search(query)
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-sonar-small-128k-online",
                    "messages": [
                        {
                            "role": "system",
                            "content": "Du bist ein Recherche-Assistent. Gib präzise, faktische Antworten auf Deutsch mit Quellenangaben."
                        },
                        {
                            "role": "user",
                            "content": query
                        }
                    ],
                    "temperature": 0.2,
                    "top_p": 0.9,
                    "return_citations": True,
                    "search_domain_filter": ["perplexity.ai"],
                    "return_related_questions": True,
                    "search_recency_filter": "month"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                citations = data.get("citations", [])
                
                return ResearchReport(
                    query=query,
                    summary=content,
                    results=[],
                    sources=citations,
                    timestamp=datetime.now()
                )
            else:
                return self._fallback_search(query)
                
        except Exception as e:
            print(f"Perplexity error: {e}")
            return self._fallback_search(query)
    
    def _fallback_search(self, query: str) -> ResearchReport:
        """Fallback wenn Perplexity nicht verfügbar"""
        return DuckDuckGoSearch().search(query)


# =============================================================================
# DUCKDUCKGO SEARCH (Kostenlos, kein API Key)
# =============================================================================

class DuckDuckGoSearch:
    """Kostenlose Suche mit DuckDuckGo"""
    
    def __init__(self):
        self.base_url = "https://api.duckduckgo.com/"
    
    def search(self, query: str, num_results: int = 5) -> ResearchReport:
        """Sucht mit DuckDuckGo Instant Answer API"""
        results = []
        
        try:
            # Instant Answer API
            response = requests.get(
                self.base_url,
                params={
                    "q": query,
                    "format": "json",
                    "no_html": 1,
                    "skip_disambig": 1
                },
                headers={"User-Agent": "ULTRON/1.0"}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Abstract (Wikipedia-ähnlich)
                if data.get("Abstract"):
                    results.append(SearchResult(
                        title=data.get("Heading", query),
                        url=data.get("AbstractURL", ""),
                        snippet=data.get("Abstract", ""),
                        source=data.get("AbstractSource", "")
                    ))
                
                # Related Topics
                for topic in data.get("RelatedTopics", [])[:num_results]:
                    if isinstance(topic, dict) and "Text" in topic:
                        results.append(SearchResult(
                            title=topic.get("Text", "")[:50],
                            url=topic.get("FirstURL", ""),
                            snippet=topic.get("Text", ""),
                            source="DuckDuckGo"
                        ))
                
                # Zusammenfassung erstellen
                summary = data.get("Abstract") or data.get("Answer") or "Keine direkte Antwort gefunden."
                
                return ResearchReport(
                    query=query,
                    summary=summary,
                    results=results,
                    sources=[r.url for r in results if r.url],
                    timestamp=datetime.now()
                )
        
        except Exception as e:
            print(f"DuckDuckGo error: {e}")
        
        return ResearchReport(
            query=query,
            summary="Suche fehlgeschlagen.",
            results=[],
            sources=[],
            timestamp=datetime.now()
        )
    
    def search_news(self, query: str) -> List[SearchResult]:
        """Sucht nach News"""
        # DuckDuckGo News scraping
        results = []
        
        try:
            url = f"https://duckduckgo.com/news.js?q={query}&o=json"
            response = requests.get(url, headers={"User-Agent": "ULTRON/1.0"})
            
            if response.status_code == 200:
                # Parsing würde hier erfolgen
                pass
        except:
            pass
        
        return results


# =============================================================================
# WEB SCRAPER
# =============================================================================

class WebScraper:
    """Scrapet Webseiten für Informationen"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
    
    def get_page_content(self, url: str) -> Dict[str, Any]:
        """Holt und parsed den Inhalt einer Webseite"""
        if BeautifulSoup is None:
            return {"error": "BeautifulSoup nicht installiert"}
        
        try:
            response = self.session.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Entferne Script und Style
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Extrahiere Text
            text = soup.get_text(separator='\n', strip=True)
            
            # Extrahiere Metadaten
            title = soup.find('title')
            title = title.get_text() if title else ""
            
            description = soup.find('meta', attrs={'name': 'description'})
            description = description.get('content', '') if description else ""
            
            return {
                "url": url,
                "title": title,
                "description": description,
                "content": text[:5000],  # Limitiere auf 5000 Zeichen
                "word_count": len(text.split())
            }
            
        except Exception as e:
            return {"error": str(e), "url": url}
    
    def extract_links(self, url: str) -> List[str]:
        """Extrahiert alle Links von einer Seite"""
        if BeautifulSoup is None:
            return []
        
        try:
            response = self.session.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a['href']
                if href.startswith('http'):
                    links.append(href)
            
            return list(set(links))
            
        except:
            return []


# =============================================================================
# NEWS AGGREGATOR
# =============================================================================

class NewsAggregator:
    """Aggregiert News aus verschiedenen deutschen Quellen"""
    
    def __init__(self):
        self.sources = {
            "tagesschau": "https://www.tagesschau.de",
            "heise": "https://www.heise.de",
            "spiegel": "https://www.spiegel.de",
            "zeit": "https://www.zeit.de",
            "golem": "https://www.golem.de"
        }
        self.scraper = WebScraper()
    
    def get_headlines(self, source: str = "tagesschau", limit: int = 5) -> List[SearchResult]:
        """Holt Headlines von einer News-Quelle"""
        if BeautifulSoup is None:
            return []
        
        url = self.sources.get(source, self.sources["tagesschau"])
        results = []
        
        try:
            response = requests.get(url, timeout=10, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
            })
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Source-spezifisches Parsing
            if source == "tagesschau":
                headlines = soup.find_all('span', class_='teaser__headline')[:limit]
                for h in headlines:
                    results.append(SearchResult(
                        title=h.get_text(strip=True),
                        url=url,
                        snippet="",
                        source="Tagesschau"
                    ))
            
            elif source == "heise":
                articles = soup.find_all('article')[:limit]
                for article in articles:
                    title_elem = article.find(['h1', 'h2', 'h3'])
                    if title_elem:
                        results.append(SearchResult(
                            title=title_elem.get_text(strip=True),
                            url=url,
                            snippet="",
                            source="Heise"
                        ))
            
            elif source == "golem":
                headlines = soup.find_all('h2')[:limit]
                for h in headlines:
                    results.append(SearchResult(
                        title=h.get_text(strip=True),
                        url=url,
                        snippet="",
                        source="Golem"
                    ))
            
        except Exception as e:
            print(f"News error for {source}: {e}")
        
        return results
    
    def get_tech_news(self, limit: int = 10) -> List[SearchResult]:
        """Holt Tech-News von Heise und Golem"""
        results = []
        results.extend(self.get_headlines("heise", limit // 2))
        results.extend(self.get_headlines("golem", limit // 2))
        return results
    
    def search_news(self, query: str) -> List[SearchResult]:
        """Sucht nach spezifischen News"""
        # Google News Suche
        url = f"https://news.google.com/search?q={query}&hl=de&gl=DE&ceid=DE:de"
        
        results = []
        try:
            response = requests.get(url, timeout=10, headers={
                "User-Agent": "Mozilla/5.0"
            })
            soup = BeautifulSoup(response.text, 'html.parser')
            
            articles = soup.find_all('article')[:5]
            for article in articles:
                title = article.find(['h3', 'h4'])
                if title:
                    results.append(SearchResult(
                        title=title.get_text(strip=True),
                        url="https://news.google.com",
                        snippet="",
                        source="Google News"
                    ))
        except:
            pass
        
        return results


# =============================================================================
# RESEARCH MANAGER
# =============================================================================

class ResearchManager:
    """Zentrale Klasse für alle Recherche-Funktionen"""
    
    def __init__(self):
        self.perplexity = PerplexityResearch()
        self.ddg = DuckDuckGoSearch()
        self.scraper = WebScraper()
        self.news = NewsAggregator()
        self.history = []
    
    def research(self, query: str, deep: bool = False) -> ResearchReport:
        """
        Führt eine Recherche durch
        
        Args:
            query: Suchanfrage
            deep: Wenn True, werden mehrere Quellen kombiniert
        """
        # Versuche Perplexity zuerst (beste Qualität)
        if os.getenv("PERPLEXITY_API_KEY"):
            report = self.perplexity.search(query)
        else:
            report = self.ddg.search(query)
        
        # Bei tiefer Recherche: Kombiniere Quellen
        if deep:
            ddg_results = self.ddg.search(query)
            report.results.extend(ddg_results.results)
            report.sources.extend(ddg_results.sources)
            report.sources = list(set(report.sources))
        
        # Speichere in History
        self.history.append(report)
        
        return report
    
    def get_news(self, category: str = "general") -> List[SearchResult]:
        """Holt aktuelle Nachrichten"""
        if category == "tech":
            return self.news.get_tech_news()
        elif category == "politik":
            return self.news.get_headlines("tagesschau")
        else:
            return self.news.get_headlines("tagesschau")
    
    def summarize_url(self, url: str) -> str:
        """Fasst den Inhalt einer URL zusammen"""
        content = self.scraper.get_page_content(url)
        
        if "error" in content:
            return f"Fehler: {content['error']}"
        
        # Wenn LLM verfügbar, nutze es für Zusammenfassung
        try:
            from .llm_integration import ask_ai
            summary = ask_ai(f"Fasse folgenden Text kurz zusammen:\n\n{content['content'][:3000]}")
            return summary
        except:
            # Fallback: Erste 500 Zeichen
            return content['content'][:500] + "..."
    
    def quick_answer(self, question: str) -> str:
        """Gibt eine schnelle Antwort auf eine Frage"""
        report = self.research(question)
        return report.summary
    
    def get_history(self) -> List[ResearchReport]:
        """Gibt die Recherche-Historie zurück"""
        return self.history


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

_research_manager = None

def get_research_manager() -> ResearchManager:
    """Gibt die globale Research Manager Instanz zurück"""
    global _research_manager
    if _research_manager is None:
        _research_manager = ResearchManager()
    return _research_manager

def quick_research(query: str) -> str:
    """Schnelle Recherche-Funktion"""
    return get_research_manager().quick_answer(query)

def get_latest_news(category: str = "general") -> List[SearchResult]:
    """Holt aktuelle News"""
    return get_research_manager().get_news(category)


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    manager = get_research_manager()
    
    print("=== News Test ===")
    news = manager.get_news("tech")
    for n in news[:3]:
        print(f"- {n.title}")
    
    print("\n=== Recherche Test ===")
    result = manager.research("Was ist Python?")
    print(f"Query: {result.query}")
    print(f"Summary: {result.summary[:200]}...")
