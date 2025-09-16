from zabbix.zabbix_api import ZabbixAPI

def zabbix_login(zabbix_url, zabbix_user, zabbix_password):
    zapi = ZabbixAPI(zabbix_url)
    # zapi.login(zabbix_user, zabbix_password)
    return zapi


if __name__ == '__main__':
    print(zabbix_login('http://172.16.20.30:8081', 'Admin', 'zabbix'))
