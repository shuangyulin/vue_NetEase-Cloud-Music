# # -*- coding: utf-8 -*-

# 数据爬取文件

import scrapy
import pymysql
import pymssql
from ..items import SonginfoItem
import time
from datetime import datetime,timedelta
import datetime as formattime
import re
import random
import platform
import json
import os
import urllib
from urllib.parse import urlparse
import requests
import emoji
import numpy as np
from DrissionPage import Chromium
import pandas as pd
from sqlalchemy import create_engine
from selenium.webdriver import ChromeOptions, ActionChains
from scrapy.http import TextResponse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
import pandas as pd
from sqlalchemy import create_engine
from selenium.webdriver import ChromeOptions, ActionChains
from scrapy.http import TextResponse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.chrome.service import Service
# 音乐信息
class SonginfoSpider(scrapy.Spider):
    name = 'songinfoSpider'
    spiderUrl = 'https://music.163.com/#/discover/toplist?id=19723756'
    start_urls = spiderUrl.split(";")
    protocol = ''
    hostname = ''
    realtime = False


    def __init__(self,realtime=False,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.realtime = realtime=='true'

    def start_requests(self):

        plat = platform.system().lower()
        if not self.realtime and (plat == 'linux' or plat == 'windows'):
            connect = self.db_connect()
            cursor = connect.cursor()
            if self.table_exists(cursor, '02ejiz4t_songinfo') == 1:
                cursor.close()
                connect.close()
                self.temp_data()
                return
        pageNum = 1 + 1

        for url in self.start_urls:
            if '{}' in url:
                for page in range(1, pageNum):

                    next_link = url.format(page)
                    yield scrapy.Request(
                        url=next_link,
                        callback=self.parse
                    )
            else:
                yield scrapy.Request(
                    url=url,
                    callback=self.parse
                )

    # 列表解析
    def parse(self, response):
        _url = urlparse(self.spiderUrl)
        self.protocol = _url.scheme
        self.hostname = _url.netloc
        plat = platform.system().lower()
        if not self.realtime and (plat == 'linux' or plat == 'windows'):
            connect = self.db_connect()
            cursor = connect.cursor()
            if self.table_exists(cursor, '02ejiz4t_songinfo') == 1:
                cursor.close()
                connect.close()
                self.temp_data()
                return
        list = response.css('table[class="m-table m-table-rank"] tbody tr')
        for item in list:
            fields = SonginfoItem()

            if '(.*?)' in '''div.ttc b::attr(title)''':
                try:
                    fields["songname"] = str( re.findall(r'''div.ttc b::attr(title)''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["songname"] = str( self.remove_html(item.css('''div.ttc b::attr(title)''').extract_first()))

                except:
                    pass
            if '(.*?)' in '''span[class="u-dur "]::text''':
                try:
                    fields["shichang"] = str( re.findall(r'''span[class="u-dur "]::text''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["shichang"] = str( self.remove_html(item.css('''span[class="u-dur "]::text''').extract_first()))

                except:
                    pass
            if '(.*?)' in '''div.text > span::attr(title)''':
                try:
                    fields["singer"] = str( re.findall(r'''div.text > span::attr(title)''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["singer"] = str( self.remove_html(item.css('''div.text > span::attr(title)''').extract_first()))

                except:
                    pass
            if '(.*?)' in '''span[class="icn icn-fav"]::attr(data-res-id)''':
                try:
                    fields["gqid"] = str( re.findall(r'''span[class="icn icn-fav"]::attr(data-res-id)''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["gqid"] = str( self.remove_html(item.css('''span[class="icn icn-fav"]::attr(data-res-id)''').extract_first()))

                except:
                    pass
            if '(.*?)' in '''div.ttc a::attr(href)''':
                try:
                    fields["detailurl"] = str('https://music.163.com'+ re.findall(r'''div.ttc a::attr(href)''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["detailurl"] = str('https://music.163.com'+ self.remove_html(item.css('''div.ttc a::attr(href)''').extract_first()))

                except:
                    pass
            if '(.*?)' in '''h2.f-ff2::text''':
                try:
                    fields["typename"] = str( re.findall(r'''h2.f-ff2::text''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["typename"] = str( self.remove_html(item.css('''h2.f-ff2::text''').extract_first()))

                except:
                    pass
            detailUrlRule = item.css('div.ttc a::attr(href)').extract_first()
            detailUrlRule ='https://music.163.com'+ detailUrlRule 
            if self.protocol in detailUrlRule or detailUrlRule.startswith('http'):
                pass
            elif detailUrlRule.startswith('//'):
                detailUrlRule = self.protocol + ':' + detailUrlRule
            elif detailUrlRule.startswith('/'):
                detailUrlRule = self.protocol + '://' + self.hostname + detailUrlRule
            else:
                detailUrlRule = self.protocol + '://' + self.hostname + '/' + detailUrlRule
            yield scrapy.Request(url=detailUrlRule, meta={'fields': fields},  callback=self.detail_parse, dont_filter=True)

    # 详情解析
    def detail_parse(self, response):
        fields = response.meta['fields']
        try:
            fields["belongzj"] = str( response.xpath('''//p[contains(text(), "所属专辑")]/a/text()''').extract()[0].strip())

        except:
            pass
        try:
            if '(.*?)' in '''span#cnt_comment_count::text''':
                fields["commentcount"] = int( re.findall(r'''span#cnt_comment_count::text''', response.text, re.S)[0].strip())
            else:
                if 'commentcount' != 'xiangqing' and 'commentcount' != 'detail' and 'commentcount' != 'pinglun' and 'commentcount' != 'zuofa':
                    fields["commentcount"] = int( self.remove_html(response.css('''span#cnt_comment_count::text''').extract_first()))
                else:
                    try:
                        fields["commentcount"] = int( emoji.demojize(response.css('''span#cnt_comment_count::text''').extract_first()))
                    except:
                        pass
        except:
            pass
        try:
            if '(.*?)' in '''div[class="cnt f-brk"]''':
                fields["plcontent"] = str( re.findall(r'''div[class="cnt f-brk"]''', response.text, re.S)[0].strip())

            else:
                if 'plcontent' != 'xiangqing' and 'plcontent' != 'detail' and 'plcontent' != 'pinglun' and 'plcontent' != 'zuofa':
                    fields["plcontent"] = str( self.remove_html(response.css('''div[class="cnt f-brk"]''').extract_first()))

                else:
                    try:
                        fields["plcontent"] = str( emoji.demojize(response.css('''div[class="cnt f-brk"]''').extract_first()))

                    except:
                        pass
        except:
            pass
        try:
            if '(.*?)' in '''img.j-img::attr(data-src)''':
                fields["imgurl"] = str( re.findall(r'''img.j-img::attr(data-src)''', response.text, re.S)[0].strip())

            else:
                if 'imgurl' != 'xiangqing' and 'imgurl' != 'detail' and 'imgurl' != 'pinglun' and 'imgurl' != 'zuofa':
                    fields["imgurl"] = str( self.remove_html(response.css('''img.j-img::attr(data-src)''').extract_first()))

                else:
                    try:
                        fields["imgurl"] = str( emoji.demojize(response.css('''img.j-img::attr(data-src)''').extract_first()))

                    except:
                        pass
        except:
            pass
        return fields

    # 数据清洗
    def pandas_filter(self):
        engine = create_engine('mysql+pymysql://root:123456@localhost/spider02ejiz4t?charset=UTF8MB4')
        df = pd.read_sql('select * from songinfo limit 50', con = engine)

        # 重复数据过滤
        df.duplicated()
        df.drop_duplicates()

        #空数据过滤
        df.isnull()
        df.dropna()

        # 填充空数据
        df.fillna(value = '暂无')

        # 异常值过滤

        # 滤出 大于800 和 小于 100 的
        a = np.random.randint(0, 1000, size = 200)
        cond = (a<=800) & (a>=100)
        a[cond]

        # 过滤正态分布的异常值
        b = np.random.randn(100000)
        # 3σ过滤异常值，σ即是标准差
        cond = np.abs(b) > 3 * 1
        b[cond]

        # 正态分布数据
        df2 = pd.DataFrame(data = np.random.randn(10000,3))
        # 3σ过滤异常值，σ即是标准差
        cond = (df2 > 3*df2.std()).any(axis = 1)
        # 不满⾜条件的⾏索引
        index = df2[cond].index
        # 根据⾏索引，进⾏数据删除
        df2.drop(labels=index,axis = 0)

    # 去除多余html标签
    def remove_html(self, html):
        if html == None:
            return ''
        pattern = re.compile(r'<[^>]+>', re.S)
        return pattern.sub('', html).strip()

    # 数据库连接
    def db_connect(self):
        type = self.settings.get('TYPE', 'mysql')
        host = self.settings.get('HOST', 'localhost')
        port = int(self.settings.get('PORT', 3306))
        user = self.settings.get('USER', 'root')
        password = self.settings.get('PASSWORD', '123456')

        try:
            database = self.databaseName
        except:
            database = self.settings.get('DATABASE', '')

        if type == 'mysql':
            connect = pymysql.connect(host=host, port=port, db=database, user=user, passwd=password, charset='utf8mb4')
        else:
            connect = pymssql.connect(host=host, user=user, password=password, database=database)
        return connect

    # 断表是否存在
    def table_exists(self, cursor, table_name):
        cursor.execute("show tables;")
        tables = [cursor.fetchall()]
        table_list = re.findall('(\'.*?\')',str(tables))
        table_list = [re.sub("'",'',each) for each in table_list]

        if table_name in table_list:
            return 1
        else:
            return 0

    # 数据缓存源
    def temp_data(self):

        connect = self.db_connect()
        cursor = connect.cursor()
        sql = '''
            insert into `songinfo`(
                id
                ,songname
                ,shichang
                ,singer
                ,belongzj
                ,commentcount
                ,plcontent
                ,imgurl
                ,gqid
                ,detailurl
                ,typename
            )
            select
                id
                ,songname
                ,shichang
                ,singer
                ,belongzj
                ,commentcount
                ,plcontent
                ,imgurl
                ,gqid
                ,detailurl
                ,typename
            from `02ejiz4t_songinfo`
            where(not exists (select
                id
                ,songname
                ,shichang
                ,singer
                ,belongzj
                ,commentcount
                ,plcontent
                ,imgurl
                ,gqid
                ,detailurl
                ,typename
            from `songinfo` where
                `songinfo`.id=`02ejiz4t_songinfo`.id
            ))
            order by rand()
            limit 50;
        '''

        cursor.execute(sql)
        connect.commit()
        connect.close()
