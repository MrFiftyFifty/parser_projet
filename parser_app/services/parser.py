import time
import logging
from typing import List, Dict, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from django.db import IntegrityError

from parser_app.models import Article, ParseTask


logger = logging.getLogger(__name__)


class ParserException(Exception):
    """Base exception for parser errors."""
    pass


class NetworkException(ParserException):
    """Exception raised for network-related errors."""
    pass


class ParseException(ParserException):
    """Exception raised for parsing errors."""
    pass


class HackerNewsParser:
    """Parser for Hacker News articles with OOP design."""
    
    BASE_URL = 'https://news.ycombinator.com/'
    REQUEST_TIMEOUT = 10
    USER_AGENT = 'Educational Parser Bot/1.0'
    
    def __init__(self, parse_task: ParseTask):
        """
        Initialize parser with a ParseTask.
        
        Args:
            parse_task: ParseTask model instance with configuration
        """
        self.parse_task = parse_task
        self.session = self._create_session()
        self.articles_data: List[Dict] = []
    
    def _create_session(self) -> requests.Session:
        """Create and configure requests session."""
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml',
        })
        return session
    
    def _fetch_page(self, url: str) -> str:
        """
        Fetch HTML content from URL with error handling.
        
        Args:
            url: URL to fetch
            
        Returns:
            HTML content as string
            
        Raises:
            NetworkException: If request fails
        """
        try:
            response = self.session.get(
                url,
                timeout=self.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            return response.text
        except requests.exceptions.Timeout:
            raise NetworkException(f"Timeout while fetching {url}")
        except requests.exceptions.HTTPError as e:
            raise NetworkException(f"HTTP error {e.response.status_code}: {url}")
        except requests.exceptions.RequestException as e:
            raise NetworkException(f"Request failed for {url}: {str(e)}")
    
    def _parse_article_row(self, row: BeautifulSoup) -> Optional[Dict]:
        """
        Parse a single article row from Hacker News.
        
        Args:
            row: BeautifulSoup object representing an article row
            
        Returns:
            Dictionary with article data or None if parsing fails
        """
        try:
            title_cell = row.select_one('span.titleline > a')
            if not title_cell:
                return None
            
            title = title_cell.get_text(strip=True)
            url = title_cell.get('href', '')
            
            if not url.startswith('http'):
                url = urljoin(self.BASE_URL, url)
            
            rank_cell = row.select_one('span.rank')
            rank = None
            if rank_cell:
                rank_text = rank_cell.get_text(strip=True).rstrip('.')
                try:
                    rank = int(rank_text)
                except ValueError:
                    pass
            
            return {
                'title': title,
                'url': url,
                'rank': rank,
            }
        except Exception as e:
            logger.warning(f"Failed to parse article row: {str(e)}")
            return None
    
    def _parse_subtext(self, subtext: BeautifulSoup, article_data: Dict) -> None:
        """
        Parse subtext row containing points, author, and comments.
        
        Args:
            subtext: BeautifulSoup object representing subtext row
            article_data: Dictionary to update with parsed data
        """
        try:
            score_span = subtext.select_one('span.score')
            if score_span:
                score_text = score_span.get_text(strip=True)
                try:
                    article_data['points'] = int(score_text.split()[0])
                except (ValueError, IndexError):
                    article_data['points'] = None
            else:
                article_data['points'] = None
            
            author_link = subtext.select_one('a.hnuser')
            article_data['author'] = author_link.get_text(strip=True) if author_link else None
            
            comments_link = subtext.select('a')[-1] if subtext.select('a') else None
            if comments_link:
                comments_text = comments_link.get_text(strip=True)
                if 'comment' in comments_text:
                    try:
                        article_data['comments_count'] = int(comments_text.split()[0])
                    except (ValueError, IndexError):
                        article_data['comments_count'] = 0
                else:
                    article_data['comments_count'] = 0
            else:
                article_data['comments_count'] = 0
                
        except Exception as e:
            logger.warning(f"Failed to parse subtext: {str(e)}")
            article_data['points'] = None
            article_data['author'] = None
            article_data['comments_count'] = 0
    
    def _parse_html(self, html: str) -> List[Dict]:
        """
        Parse HTML content and extract articles.
        
        Args:
            html: HTML content string
            
        Returns:
            List of dictionaries with article data
            
        Raises:
            ParseException: If parsing fails
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            articles = []
            
            article_rows = soup.select('tr.athing')
            
            for article_row in article_rows:
                article_data = self._parse_article_row(article_row)
                if not article_data:
                    continue
                
                subtext_row = article_row.find_next_sibling('tr')
                if subtext_row and subtext_row.select_one('td.subtext'):
                    subtext = subtext_row.select_one('td.subtext')
                    self._parse_subtext(subtext, article_data)
                else:
                    article_data['points'] = None
                    article_data['author'] = None
                    article_data['comments_count'] = 0
                
                articles.append(article_data)
            
            return articles
            
        except Exception as e:
            raise ParseException(f"Failed to parse HTML: {str(e)}")
    
    def _save_articles(self) -> int:
        """
        Save parsed articles to database.
        
        Returns:
            Number of articles successfully saved
        """
        saved_count = 0
        
        for article_data in self.articles_data:
            try:
                Article.objects.create(
                    parse_task=self.parse_task,
                    **article_data
                )
                saved_count += 1
            except IntegrityError:
                logger.info(f"Article already exists: {article_data['url']}")
            except Exception as e:
                logger.error(f"Failed to save article: {str(e)}")
        
        return saved_count
    
    def run(self) -> Dict[str, int]:
        """
        Execute the parsing process.
        
        Returns:
            Dictionary with statistics: parsed, saved, errors
        """
        logger.info(f"Starting parser for task: {self.parse_task.name}")
        
        stats = {
            'parsed': 0,
            'saved': 0,
            'errors': 0,
        }
        
        try:
            for page_num in range(self.parse_task.max_pages):
                if page_num > 0:
                    time.sleep(self.parse_task.request_delay)
                
                url = self.parse_task.source_url
                if page_num > 0:
                    url = f"{url}?p={page_num + 1}"
                
                logger.info(f"Fetching page {page_num + 1}: {url}")
                
                try:
                    html = self._fetch_page(url)
                    articles = self._parse_html(html)
                    self.articles_data.extend(articles)
                    stats['parsed'] += len(articles)
                    
                except (NetworkException, ParseException) as e:
                    logger.error(f"Error on page {page_num + 1}: {str(e)}")
                    stats['errors'] += 1
            
            stats['saved'] = self._save_articles()
            
            self.parse_task.mark_as_run()
            
            logger.info(
                f"Parser completed. Parsed: {stats['parsed']}, "
                f"Saved: {stats['saved']}, Errors: {stats['errors']}"
            )
            
        except Exception as e:
            logger.exception(f"Unexpected error during parsing: {str(e)}")
            stats['errors'] += 1
        finally:
            self.session.close()
        
        return stats
