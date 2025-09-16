import json

from apig_sdk import signer
import requests
sig = signer.Signer()
sig.Key = "UIWMSJ5ELTXS0DFKYNYD"
sig.Secret = "f2A7DwA7PK2jRNpgstXgl976dA9nUPs6oRfwKpjl"
domain_id = '08f9d80dbe00f3450f43c00fcf1db1e0'
cycle = '2020-07'
url = 'https://bss.myhuaweicloud.com/v1.0/{}/customer/account-mgr/bill/monthly-sum?cycle={}&type=0'.format(domain_id,cycle)
r = signer.HttpRequest("GET", url)
r.headers = {"content-type": "application/json"}
sig.Sign(r)
resp = requests.request(r.method, r.scheme + "://" + r.host + r.uri, headers=r.headers, data=r.body)
machine = 0
cdn = 0
oss = 0
try:
    if resp.status_code == 200:
        response = resp.content
        res = json.loads(str(response, encoding="utf8"))
        Currency = res['currency']
        count = res['total_count']
        result = res['bill_sums']
        u_exchange=1
        j_exchange=1
        for i in result:
            measure = i.get('measure_id')
            n = 1
            if measure == 1:
                n = 1
            elif measure == 2:
                n = 10
            elif measure == 3:
                n = 100

            pro_name = i.get('cloud_service_type_code')
            if ('hws.service.type.ec2'== pro_name) or ('hws.service.type.ebs' == pro_name):
                ecs_money = (i.get('consume_amount')) / n
                if Currency == 'USD':
                    ecs_money *= float(u_exchange)
                elif Currency == 'JPY':
                    ecs_money *= float(j_exchange)
                machine += ecs_money
            elif 'hws.service.type.cdn' in pro_name:
                cdn_money = (i.get('consume_amount')) / n
                if Currency == 'USD':
                    cdn_money *= float(u_exchange)
                elif Currency == 'JPY':
                    cdn_money *= float(j_exchange)
                cdn += cdn_money
            elif 'hws.service.type.obs' in pro_name:
                oss_money = (i.get('consume_amount')) / n
                if Currency == 'USD':
                    oss_money *= float(u_exchange)
                elif Currency == 'JPY':
                    oss_money *= float(j_exchange)
                oss += oss_money
            print(i)
    else:
        print(resp.status_code)
except Exception as e:
    print(e)
# print(resp.status_code, resp.reason)
# print(resp.content)

# r.body = "{\"a\":1}"
