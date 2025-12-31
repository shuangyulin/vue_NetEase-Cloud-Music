# 数据容器文件

import scrapy

class SpiderItem(scrapy.Item):
    pass

class SonginfoItem(scrapy.Item):
    # 歌曲名称
    songname = scrapy.Field()
    # 时长
    shichang = scrapy.Field()
    # 歌手
    singer = scrapy.Field()
    # 所属专辑
    belongzj = scrapy.Field()
    # 评论数
    commentcount = scrapy.Field()
    # 评论内容
    plcontent = scrapy.Field()
    # 图片
    imgurl = scrapy.Field()
    # 歌曲ID
    gqid = scrapy.Field()
    # 详情地址
    detailurl = scrapy.Field()
    # 分类
    typename = scrapy.Field()

