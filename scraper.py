#!/usr/bin/env python3
"""
二手手机价格爬虫
支持多个二手平台的数据抓取
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import logging
from urllib.parse import urljoin, urlparse
import json

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SecondHandPhoneScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.results = []
    
    def scrape_xianyu(self, keyword="二手手机", pages=1):
        """抓取闲鱼二手手机数据"""
        logger.info(f"开始抓取闲鱼数据，关键词: {keyword}")
        base_url = "https://s.2.taobao.com/list/list.htm"
        
        for page in range(1, pages + 1):
            try:
                params = {
                    'q': keyword,
                    'page': page
                }
                response = self.session.get(base_url, params=params)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                # 注意：闲鱼有反爬机制，这里仅作示例框架
                # 实际使用可能需要处理动态加载和反爬
                
                logger.info(f"闲鱼第 {page} 页抓取完成")
                time.sleep(1)  # 避免请求过快
                
            except Exception as e:
                logger.error(f"抓取闲鱼第 {page} 页失败: {e}")
    
    def scrape_ganji(self, city="shanghai", pages=1):
        """抓取赶集网二手手机数据"""
        logger.info(f"开始抓取赶集网数据，城市: {city}")
        base_url = f"https://{city}.ganji.com"
        search_url = f"{base_url}/shouji/"
        
        for page in range(1, pages + 1):
            try:
                url = f"{search_url}o{page}/"
                response = self.session.get(url)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                # 解析商品列表
                items = soup.find_all('li', class_='list-item')
                
                for item in items:
                    try:
                        title_elem = item.find('div', class_='title')
                        price_elem = item.find('div', class_='price')
                        
                        if title_elem and price_elem:
                            title = title_elem.get_text(strip=True)
                            price = price_elem.get_text(strip=True)
                            
                            self.results.append({
                                'platform': '赶集网',
                                'title': title,
                                'price': price,
                                'url': url,
                                'timestamp': pd.Timestamp.now()
                            })
                    except Exception as e:
                        continue
                
                logger.info(f"赶集网第 {page} 页抓取完成，找到 {len(items)} 个商品")
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"抓取赶集网第 {page} 页失败: {e}")
    
    def scrape_58(self, city="sh", pages=1):
        """抓取58同城二手手机数据"""
        logger.info(f"开始抓取58同城数据，城市代码: {city}")
        base_url = f"https://{city}.58.com"
        search_url = f"{base_url}/shouji/"
        
        for page in range(1, pages + 1):
            try:
                if page == 1:
                    url = search_url
                else:
                    url = f"{search_url}pn{page}/"
                
                response = self.session.get(url)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                # 解析商品列表
                items = soup.find_all('li', class_='sale_box')
                
                for item in items:
                    try:
                        title_elem = item.find('h2', class_='title')
                        price_elem = item.find('div', class_='price')
                        
                        if title_elem and price_elem:
                            title = title_elem.get_text(strip=True)
                            price = price_elem.get_text(strip=True)
                            
                            self.results.append({
                                'platform': '58同城',
                                'title': title,
                                'price': price,
                                'url': url,
                                'timestamp': pd.Timestamp.now()
                            })
                    except Exception as e:
                        continue
                
                logger.info(f"58同城第 {page} 页抓取完成，找到 {len(items)} 个商品")
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"抓取58同城第 {page} 页失败: {e}")
    
    def save_to_csv(self, filename="second_hand_phones.csv"):
        """保存结果到CSV文件"""
        if self.results:
            df = pd.DataFrame(self.results)
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            logger.info(f"数据已保存到 {filename}，共 {len(df)} 条记录")
        else:
            logger.warning("没有抓取到任何数据")
    
    def run(self, platforms=['ganji', '58'], pages=1):
        """运行爬虫"""
        logger.info("开始执行二手手机价格爬虫")
        
        if 'ganji' in platforms:
            self.scrape_ganji(pages=pages)
        
        if '58' in platforms:
            self.scrape_58(pages=pages)
        
        # 闲鱼需要特殊处理，暂时注释
        # if 'xianyu' in platforms:
        #     self.scrape_xianyu(pages=pages)
        
        self.save_to_csv()
        logger.info("爬虫执行完成")

if __name__ == "__main__":
    scraper = SecondHandPhoneScraper()
    scraper.run(platforms=['ganji', '58'], pages=2)