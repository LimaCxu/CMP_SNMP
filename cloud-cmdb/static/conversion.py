#!/usr/bin/python
# -*- coding: utf-8 -*-
import json
import urllib.request
from urllib.parse import urlencode
from models.server import AssetExchange
from libs.db_context import DBContext

def main():
    # 配置您申请的APPKey
    appkey = "5dc505c371d30488676bcdb9cf73ed9f"

    # 1.常用汇率查询
    request1(appkey, "GET")

    # 2.货币列表
    request2(appkey, "GET")

    # 3.实时汇率查询换算
    request3(appkey, "GET")


# 常用汇率查询
def request1(appkey, m="GET"):
    url = "http://op.juhe.cn/onebox/exchange/query"
    params = {
        "key": appkey,  # 应用APPKEY(应用详细页查询)

    }
    params = urlencode(params)
    if m == "GET":
        f = urllib.request.urlopen("%s?%s" % (url, params))
    else:
        f = urllib.request.urlopen(url, params)

    content = f.read()
    res = json.loads(content)
    if res:
        error_code = res["error_code"]
        if error_code == 0:
            # 成功请求
            print(res["result"])
        else:
            print("%s:%s" % (res["error_code"], res["reason"]))
    else:
        print("request api error")


# 货币列表
def request2(appkey, m="GET"):
    url = "http://op.juhe.cn/onebox/exchange/list"
    params = {
        "key": appkey,  # 应用APPKEY(应用详细页查询)

    }
    params = urlencode(params)
    if m == "GET":
        f = urllib.request.urlopen("%s?%s" % (url, params))
    else:
        f = urllib.request.urlopen(url, params)

    content = f.read()
    res = json.loads(content)
    if res:
        error_code = res["error_code"]
        if error_code == 0:
            # 成功请求
            print(res["result"])
        else:
            print("%s:%s" % (res["error_code"], res["reason"]))
    else:
        print("request api error")


# 实时汇率查询换算
def request3(appkey,f,t, m="GET"):
    url = "http://op.juhe.cn/onebox/exchange/currency"
    params = {
        "from": f,  # 转换汇率前的货币代码
        "to": t,  # 转换汇率成的货币代码
        "key": appkey,  # 应用APPKEY(应用详细页查询)

    }
    params = urlencode(params)
    if m == "GET":
        f = urllib.request.urlopen("%s?%s" % (url, params))
    else:
        f = urllib.request.urlopen(url, params)

    content = f.read()
    res = json.loads(content)
    if res:
        error_code = res["error_code"]
        if error_code == 0:
            # 成功请求
            return res["result"]
        else:
            print("%s:%s" % (res["error_code"], res["reason"]))
    else:
        print("request api error")

def get_exchange():
    # usd = [{'currencyF': 'USD', 'currencyF_Name': '美元', 'currencyT': 'CNY', 'currencyT_Name': '人民币', 'currencyFD': '1', 'exchange': '7.0651', 'result': '7.0651', 'updateTime': '2020-07-01 09:40:32'}, {'currencyF': 'CNY', 'currencyF_Name': '人民币', 'currencyT': 'USD', 'currencyT_Name': '美元', 'currencyFD': '1', 'exchange': '0.1415', 'result': '0.1415', 'updateTime': '2020-07-01 09:40:32'}]
    usd = request3("5dc505c371d30488676bcdb9cf73ed9f",'USD','CNY')
    jpy = request3("5dc505c371d30488676bcdb9cf73ed9f",'JPY','CNY')

    u_exchange = 1
    j_exchange = 1
    try:
        for i in usd:
            if i['currencyF'] == 'USD':
                u_exchange = i['result']
        for i in jpy:
            if i['currencyF'] == 'JPY':
                j_exchange = i['result']
    except:
        u_exchange = 1
        j_exchange = 1
    with DBContext('w') as session:
        # 查询对应的configs中id并储存
        u_info = session.query(AssetExchange).filter(AssetExchange.code == 'USD').first()
        j_info = session.query(AssetExchange).filter(AssetExchange.code == 'JPY').first()
        # 数据存在则更新，不存在则添加
        if u_info:
            if u_exchange is not 1:
                u_info.exchange = u_exchange
        else:
            u_info = AssetExchange(code='USD', exchange=u_exchange)
            session.add(u_info)
        # 数据存在则更新，不存在则添加
        if j_info:
            if j_exchange is not 1:
                j_info.exchange = j_exchange
        else:
            j_info = AssetExchange(code='JPY', exchange=j_exchange)
            session.add(j_info)
        session.commit()
if __name__ == '__main__':
    print(get_exchange())
#     usd = request3("5dc505c371d30488676bcdb9cf73ed9f",'USD','CNY')
    # a = [{'currencyF': 'USD', 'currencyF_Name': '美元', 'currencyT': 'CNY', 'currencyT_Name': '人民币', 'currencyFD': '1', 'exchange': '7.0670', 'result': '7.0670', 'updateTime': '2020-06-30 11:26:39'}, {'currencyF': 'CNY', 'currencyF_Name': '人民币', 'currencyT': 'USD', 'currencyT_Name': '美元', 'currencyFD': '1', 'exchange': '0.1415', 'result': '0.1415', 'updateTime': '2020-06-30 11:26:39'}]
    # for i in a:
    #     if i['currencyF'] == 'USD':
    #         exchange = i['result']
    # print(5*exchange)
