#!/usr/bin/python
# -*- coding: utf-8 -*-
import json
import urllib.request
from urllib.parse import urlencode

# 获取ip
def getip(m="GET"):
    url = 'http://whois.pconline.com.cn/ipJson.jsp'
    params = {
        "json": "true",
    }
    params = urlencode(params)
    if m == "GET":
        f = urllib.request.urlopen("%s?%s" % (url, params))
    else:
        f = urllib.request.urlopen(url, params)
    content = f.read()
    res = json.loads(str(content, encoding="gbk"))
    try:
        if res:
            error_code = res["err"]
            if error_code:
                ip = ""
                address = ""
            else:
                ip = res['ip']
                address = res['addr']
            result = {'ip': ip, 'address': address}
        else:
            result = {'ip': '', 'address': ''}
    except:
        result = {'ip': '', 'address': ''}
    return result
if __name__ == '__main__':
    print(getip())
