#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2019/7/15 9:48
# @Author  : Fred Yangxiaofei
# @File    : get_hosts.py
# @Role    : 获取ZABBIX监控的主机组/主机/ID等信息

from libs.zabbix.zabbix_api import ZabbixAPI
from libs.db_context import DBContext
from libs.web_logs import ins_log
from models.zabbix_mg import ZabbixConfig, model_to_dict, ZabbixItems, ZabbixHosts
import fire


class GetZabbixHosts():
    def __init__(self, zabbix_url, zabbix_user, zabbix_password):
        self.zabbix_url = zabbix_url
        self.zabbix_user = zabbix_user
        self.zabbix_password = zabbix_password
        self.zapi = self.login()

    def login(self):
        zapi = ZabbixAPI(self.zabbix_url)
        zapi.login(self.zabbix_user, self.zabbix_password)
        return zapi

    def get_all_hostgroups(self):
        """
        获取所有主机组
        :return:
        """
        zabbix_all_hostgroups = self.zapi.hostgroup.get(output='extend')
        return zabbix_all_hostgroups

    def get_hostgroup_hostinfo(self, all_host_group_info):
        """
        获取单个组下所有的主机信息
        :param all_host_group_info:  所有主机组信息
        :return:
        """

        for g in all_host_group_info:
            if g:
                group_name = g['name']
                group_id = g['groupid']
                hostid_in_group_list = self.zapi.host.get(output=['hostid', 'name', 'host'], groupids=group_id)
                if hostid_in_group_list:
                    for h in hostid_in_group_list:
                        zabbix_group_data = {
                            "zabbix_url": self.zabbix_url,
                            "group_id": group_id,
                            "ip": h['host'],
                            "group_name": group_name,
                            "host_id": h['hostid'],
                            "host_name": h['name']
                        }
                        self.get_host_items(h['hostid'])
                        yield zabbix_group_data
                        # print(group_name, g['groupid'],h['hostid'], h['name'])

    def get_host_items(self, hostid):
        """
        获取主机监控项
        """
        info = self.zapi.item.get(output=['itemid', 'name', 'key_', 'history', 'delay', 'trends', 'units', 'description', 'error', 'value_type', 'state', 'status'], hostids=hostid, sortfield="name", filter={"status": '0', "state": '0'})
        with DBContext('w') as session:
            # 数据存在则更新，不存在则添加
            try:
                if info:
                    for arr in info:
                        host = session.query(ZabbixItems).filter(ZabbixItems.hostid == hostid, ZabbixItems.item_id == arr['itemid'], ZabbixItems.key == arr['key_']).first()
                        if host:
                            host.item_id = arr['itemid']
                            host.name = arr['name']
                            host.key = arr['key_']
                            host.history = arr['history']
                            host.delay = arr['delay']
                            host.description = arr['description']
                            host.units = arr['units']
                            host.error = arr['error']
                            host.value_type = arr['value_type']
                            host.state = arr['state']
                            host.status = arr['status']
                        else:
                            host_info = ZabbixItems(item_id=arr['itemid'], name=arr['name'], hostid=hostid, key=arr['key_'],
                                                        history=arr['history'], delay=arr['delay'],
                                                        description=arr['description'], units=arr['units'],
                                                        error=arr['error'], value_type=arr['value_type'], state=arr['state'], status=arr['status'])
                            session.add(host_info)
                        session.commit()
            except Exception as e:
                ins_log.read_log('error', e)


def get_zabbix_configs():
    """
    从数据库里面看下用户有几个监控
    :return:
    """
    zabbix_configs_list = []

    with DBContext('w') as session:
        zabbix_config_info = session.query(ZabbixConfig).all()
        for data in zabbix_config_info:
            data_dict = model_to_dict(data)
            zabbix_configs_list.append(data_dict)
    return zabbix_configs_list


def main():
    zabbix_generator_list = []  # 每一组ZABBIX的信息都返回出来一个generator
    zabbix_configs_list = get_zabbix_configs()
    for zabbix_data in zabbix_configs_list:
        zabbix_url = zabbix_data.get('zabbix_url')
        zabbix_username = zabbix_data.get('zabbix_username')
        zabbix_password = zabbix_data.get('zabbix_password')
        obj = GetZabbixHosts(zabbix_url, zabbix_username, zabbix_password)
        all_hostgroups_list = obj.get_all_hostgroups()
        zabbix_group_data = obj.get_hostgroup_hostinfo(all_hostgroups_list)
        zabbix_generator_list.append(zabbix_group_data)

    return zabbix_generator_list

if __name__ == '__main__':
    fire.Fire(main)
