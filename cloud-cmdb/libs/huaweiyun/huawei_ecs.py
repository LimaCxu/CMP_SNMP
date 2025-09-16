#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2019/6/18 9:31
# @Author  : Fred Yangxiaofei
# @File    : huawei_ecs.py
# @Role    : Huawei Cloud Ecs
import datetime
import json
import time
from decimal import Decimal

from openstack import connection
from libs.web_logs import ins_log
from libs.db_context import DBContext
from models.server import Server, ServerDetail, AssetConfigs, model_to_dict,AssetCost,AssetExchange
from opssdk.operate import MyCryptV2
from apig_sdk import signer
import requests
import fire


class HuaweiEcsApi():
    def __init__(self, access_id, access_key, region, cloud, project_id, default_admin_user, domain_id, now_date=None):
        """

        :param access_id: AccessID
        :param access_key: Accesskey
        :param region:  区域，如：cn-east-2
        :param cloud:  默认：myhuaweicloud.com # cdn use: cloud = "myhwclouds.com"
        :param project_id: 这个字面是项目ID，其实就是华为云，我的凭证--项目ID，这是对应区域的，每个区域都有一个
        :param domain_id: 账户ID 用来获取账单数据
        """
        self.default_admin_user = default_admin_user
        self.account = '华为云'  # 标记华为云机器
        self.state = 'auto'  # auto状态：标记为自动获取的机器
        self.access_id = access_id
        self.access_key = access_key
        self.region = region
        self.cloud = cloud
        self.project_id = project_id
        self.domain_id = domain_id
        self.conn = self.connect()
        if now_date:
            self.now_date = now_date
        else:
            now = int(time.time())
            timeArray = time.localtime(now)
            now_time = time.strftime("%Y-%m", timeArray)
            self.now_date = now_time

    def connect(self):
        try:
            conn = connection.Connection(
                project_id=self.project_id,
                cloud=self.cloud,
                region=self.region,
                ak=self.access_id,
                sk=self.access_key)
            return conn
        except Exception as e:
            print(e)
            return False

    def get_bill(self):
        """
        获取账单接口数据
        """
        sig = signer.Signer()
        sig.Key = self.access_id
        sig.Secret = self.access_key
        domain_id = self.domain_id
        cycle = self.now_date
        url = 'https://bss.myhuaweicloud.com/v1.0/{}/customer/account-mgr/bill/monthly-sum?cycle={}&type=0'.format(
            domain_id, cycle)
        r = signer.HttpRequest("GET", url)
        r.headers = {"content-type": "application/json"}
        sig.Sign(r)
        resp = requests.request(r.method, r.scheme + "://" + r.host + r.uri, headers=r.headers, data=r.body)
        return resp

    def get_bill_info(self):
        """
        储存账单数据
        """

        try:
            resp = self.get_bill()
        except Exception as e:
            ins_log.read_log('error', e)
            return False
        machine = 0
        cdn = 0
        oss = 0
        total = 0
        u_exchange = 1
        j_exchange = 1
        data_info = self.now_date
        time_temp = datetime.datetime.strptime(data_info, '%Y-%m')
        if time_temp:
            year = time_temp.year
            month = time_temp.month
        else:
            year = datetime.datetime.now().year
            month = datetime.datetime.now().month
        # 获取汇率
        with DBContext('w') as session:
            u_info = session.query(AssetExchange).filter(AssetExchange.code == 'USD').first()
            j_info = session.query(AssetExchange).filter(AssetExchange.code == 'JPY').first()
            # 查询对应的configs中id并储存
            c_info = session.query(AssetConfigs).filter(AssetConfigs.access_id == self.access_id,
                                                        AssetConfigs.account == '华为云').first()
            if u_info:
                u_exchange = u_info.exchange
            if j_info:
                j_exchange = j_info.exchange
        try:
            if resp.status_code == 200:
                response = resp.content
                res = json.loads(str(response, encoding="utf8"))
                Currency = res['currency']
                count = res['total_count']
                result = res['bill_sums']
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
                    if ('hws.service.type.ec2' == pro_name) or ('hws.service.type.ebs' == pro_name):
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
                    total += total
                total = format(float(Decimal(total)), '.2f')
                machine = format(float(Decimal(machine)), '.2f')
                cdn = format(float(Decimal(cdn)), '.2f')
                oss = format(float(Decimal(oss)), '.2f')

                ins_log.read_log('info', '账单信息:{}'.format(res))
                with DBContext('w') as session:

                    info = session.query(AssetCost).filter(AssetCost.c_id == c_info.id, AssetCost.year == year,
                                                           AssetCost.month == month).first()
                    now_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    # 数据存在则更新，不存在则添加
                    if info:
                        info.json = res
                        info.machine = machine
                        info.cdn = cdn
                        info.oss = oss
                        info.total = total
                        info.create_time = now_time
                    else:
                        # windows机器不绑定管理用户，资产信息只是平台拿到的一些基础信息
                        cost_info = AssetCost(year=year, month=month, c_id=c_info.id, json=res,
                                              machine=machine, cdn=cdn,
                                              oss=oss, total=total,
                                              create_time=now_time, idc='华为云')
                        session.add(cost_info)
                    session.commit()
            else:
                ins_log.read_log('账单接口返回错误-返回值：{}，错误信息：{}'.format(resp.status_code, resp.reason))
                return False
        except Exception as e:
            ins_log.read_log('error', e)
            return False

    def get_server_info(self):
        """
        这里吐槽一下，华为云请求返回过来给我一个class 数据居然没处理///  也可能是因为我用法不对，But 官方提供就这么用的, 所以我这里自己处理了
        :return:
        """

        servers = self.conn.compute.servers(limit=10)  # 一次取10台,迭代取
        server_list = []
        for server in servers:
            asset_data = dict()
            asset_data['hostname'] = server.name
            ip_info = server.addresses
            for k, v in ip_info.items():
                for i in v:
                    # 这是弹性IP
                    if 'floating' in i.values():
                        asset_data['public_ip'] = i.get('addr')
                    else:
                        asset_data['public_ip'] = i.get('addr')
            asset_data['instance_type'] = server.flavor.get('id')
            asset_data['instance_id'] = server.id
            asset_data['instance_status'] = server.status.lower()
            asset_data['region'] = server.availability_zone

            # UTC_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
            # # 创建时间
            # try:
            #     utc_create = server.created
            #     utcTime = datetime.datetime.strptime(utc_create, UTC_FORMAT)
            #     create_time = utcTime + datetime.timedelta(hours=8)
            #     c_time = create_time.strftime('%Y-%m-%d')
            # except Exception as e:
            #     c_time = server.created
            # asset_data['create_time'] = c_time

            server_list.append(asset_data)
        return server_list

    def sync_cmdb(self):
        """
        数据写CMDB，华为的信息比较少
        :return:
        """
        server_list = self.get_server_info()
        if not server_list:
            ins_log.read_log('info', 'Not fount server info...')
            return False
        with DBContext('w') as session:
            c_info = session.query(AssetConfigs).filter(AssetConfigs.access_id == self.access_id,AssetConfigs.account == '华为云').first()
            for server in server_list:
                ip = server.get('public_ip')
                instance_id = server.get('instance_id', '')
                hostname = server.get('hostname', instance_id)
                if not hostname.strip():
                    hostname = instance_id
                region = server.get('region', '')
                instance_type = server.get('instance_type', '')
                instance_status = server.get('instance_status')
                # 华为云接口没看到CPU这类信息
                cpu = server.get('cpu', '')  # CPU型号
                cpu_cores = server.get('cpu_cores', '')
                memory = server.get('memory', '')
                disk = server.get('disk', '')
                os_type = server.get('os_type', '')
                os_kernel = server.get('os_kernel', '')
                sn = server.get('sn', '')
                # c_time = server.get('c_time', '')
                exist_hostname = session.query(Server).filter(Server.hostname == hostname).first()
                # exist_ip = session.query(Server).filter(Server.ip == ip).first()
                if exist_hostname:
                    session.query(Server).filter(Server.hostname == hostname).update(
                        {Server.ip: ip, Server.public_ip: ip, Server.idc: self.account, Server.region: region})

                else:
                    w_server = session.query(Server).filter(Server.ip == ip, Server.idc == self.account).first()
                    if w_server:
                        w_server.public_ip = ip
                        w_server.hostname = hostname
                        w_server.region = region
                        w_server.state = self.state
                        w_server.c_id = c_info.id
                        w_server.admin_user=self.default_admin_user
                    else:
                        new_server = Server(ip=ip, public_ip=ip, hostname=hostname, port=22, idc=self.account,
                                            region=region,
                                            state=self.state, admin_user=self.default_admin_user,c_id=c_info.id)
                        session.add(new_server)

                exist_ip = session.query(ServerDetail).filter(ServerDetail.ip == ip).first()
                if exist_ip:
                    session.query(ServerDetail).filter(ServerDetail.ip == ip).update(
                        {ServerDetail.instance_id: instance_id, ServerDetail.instance_type: instance_type,
                         ServerDetail.instance_state: instance_status})
                else:
                    new_serve_detail = ServerDetail(ip=ip, instance_id=instance_id, instance_type=instance_type,
                                                    instance_state=instance_status, cpu=cpu, cpu_cores=cpu_cores,
                                                    memory=memory, disk=disk, os_type=os_type, os_kernel=os_kernel,
                                                    sn=sn)
                    session.add(new_serve_detail)
            session.commit()

    def test_auth(self, huawei_instance_id):
        """
        实在无能为力，华为API文档太少，没有深入研究，测试查询一台实例ID的信息测试
        :return:
        """
        server_msg = self.conn.compute.get_server(huawei_instance_id)
        return server_msg
        # try:
        #     self.conn.compute.get_server(huawei_instance_id)
        #     msg = '成功'
        # except keystoneauth1.exceptions.http.Unauthorized:
        #     print('请检查AccessID和AccessKey权限是否正确')
        #     msg = '请检查AccessID和AccessKey权限是否正确'
        # except openstack.exceptions.HttpException as err:
        #     msg = 'openstack error for {}'.format(err)
        #     print('openstack error')
        #     print(err)
        # except Exception as e:
        #     print(e)
        #     msg = 'error: {}'.format(e)
        # return msg


def get_configs():
    """
    get id / key / region info
    :return:
    """

    huawei_configs_list = []
    with DBContext('r') as session:
        huawei_configs_info = session.query(AssetConfigs).filter(AssetConfigs.account == '华为云',
                                                                 AssetConfigs.state == 'true').all()
        for data in huawei_configs_info:
            data_dict = model_to_dict(data)
            data_dict['create_time'] = str(data_dict['create_time'])
            data_dict['update_time'] = str(data_dict['update_time'])
            huawei_configs_list.append(data_dict)
    return huawei_configs_list


def main():
    """
    从接口获取已经启用的配置
    :return:
    """

    mc = MyCryptV2()
    huawei_configs_list = get_configs()
    if not huawei_configs_list:
        ins_log.read_log('error', '没有获取到华为云资产配置信息，跳过')
        return False
    for config in huawei_configs_list:
        access_id = config.get('access_id')
        access_key = mc.my_decrypt(config.get('access_key'))  # 解密后使用
        region = config.get('region')
        huawei_cloud = config.get('huawei_cloud')
        project_id = config.get('project_id')
        domain_id = config.get('domain_id')

        default_admin_user = config.get('default_admin_user')
        obj = HuaweiEcsApi(access_id=access_id, access_key=access_key, region=region, cloud=huawei_cloud,
                           project_id=project_id,
                           default_admin_user=default_admin_user,domain_id=domain_id)
        obj.sync_cmdb()
        obj.get_bill_info()


def get_bill(year_data,month_data):
    """
    获取账单信息
    """
    ear = datetime.datetime.now().year
    month = datetime.datetime.now().month
    if year_data:
        year = year_data

    if month_data:
        month = month_data
    now_date = str(year) + '-' + str(month)

    mc = MyCryptV2()
    huawei_configs_list = get_configs()
    if not huawei_configs_list:
        ins_log.read_log('error', '没有获取到华为云资产配置信息，跳过')
        return False
    for config in huawei_configs_list:
        access_id = config.get('access_id')
        access_key = mc.my_decrypt(config.get('access_key'))  # 解密后使用
        region = config.get('region')
        huawei_cloud = config.get('huawei_cloud')
        project_id = config.get('project_id')
        domain_id = config.get('domain_id')

        default_admin_user = config.get('default_admin_user')
        obj = HuaweiEcsApi(access_id=access_id, access_key=access_key, region=region, cloud=huawei_cloud,
                           project_id=project_id,
                           default_admin_user=default_admin_user,domain_id=domain_id,now_date=now_date)
        obj.get_bill_info()


if __name__ == '__main__':
    fire.Fire(main)
