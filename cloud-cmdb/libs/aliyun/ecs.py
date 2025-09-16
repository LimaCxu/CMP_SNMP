#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2019/5/13 14:02
# @Author  : Fred Yangxiaofei
# @File    : huawei_ecs.py
# @Role    : 获取Aliyun资产信息推送到CMDB


import json
import re
import time
from decimal import Decimal

from aliyunsdkcore.client import AcsClient
from aliyunsdkecs.request.v20140526 import DescribeInstancesRequest
from libs.common import M2human
from libs.db_context import DBContext
from models.server import Server, ServerDetail, AssetConfigs, model_to_dict, AssetCost, AssetExchange, AssetPostpay
from libs.web_logs import ins_log
from opssdk.operate import MyCryptV2
import fire
import datetime
from aliyunsdkbssopenapi.request.v20171214.QueryBillRequest import QueryBillRequest
from aliyunsdkbssopenapi.request.v20171214.QueryBillOverviewRequest import QueryBillOverviewRequest
from aliyunsdkcms.request.v20190101.DescribeMetricDataRequest import DescribeMetricDataRequest
import dateutil.parser as parser


class EcsAPi():
    def __init__(self, access_id, access_key, region, default_admin_user=None, now_date=None, MetricName=None, start_time=None, end_time=None, instanceId=None):
        self.access_id = access_id
        self.access_key = access_key
        self.region = region
        self.default_admin_user = default_admin_user  # 若用户给了默认管理用户，就给绑定上，else 为null
        self.client = self.create_client()
        self.page_number = 1  # 实例状态列表的页码。起始值：1 默认值：1
        self.page_size = 100  # 分页查询时设置的每页行数。最大值：100 默认值：10
        self.account = '阿里云'
        # 云监控产品字段
        self.MetricName = MetricName
        self.end_time = end_time
        self.start_time = start_time
        self.instanceId = instanceId
        self.state = 'auto'  # auto状态：标记为自动获取的机器
        if now_date:
            self.now_date = now_date
        else:
            now = int(time.time())
            timeArray = time.localtime(now)
            now_time = time.strftime("%Y-%m", timeArray)
            self.now_date = now_time

    # 连接ECS
    def create_client(self):
        client = AcsClient(self.access_id, self.access_key, self.region)
        return client

    # 创建request，并设置参数
    def set_request(self):
        request = DescribeInstancesRequest.DescribeInstancesRequest()
        request.set_PageNumber(self.page_number)
        request.set_PageSize(self.page_size)
        return request

    # 创建后付费账单接口
    def set_cost(self):
        request = QueryBillRequest()
        request.set_accept_format('json')
        request.set_BillingCycle(self.now_date)
        request.set_PageSize(self.page_size)
        return request

    def set_all_bill(self):
        request = QueryBillOverviewRequest()
        request.set_accept_format('json')
        request.set_BillingCycle(self.now_date)
        response_data = {}
        err = None
        try:
            response = self.client.do_action_with_exception(request)
            response_data = json.loads(str(response, encoding="utf8"))
        except Exception as e:
            err = e
        return response_data, err

    def get_response(self):
        """
        获取返回值
        :return:
        """

        response_data = {}
        err = None
        request = self.set_request()
        try:
            response = self.client.do_action_with_exception(request)
            response_data = json.loads(str(response, encoding="utf8"))
        except Exception as e:
            err = e
        return response_data, err

    def get_server_count(self):
        """
        获取设备数量
        :return:
        """
        response_data, err = self.get_response()
        if err != None:
            ins_log.read_log('error', err)
            return False
        count = response_data['TotalCount']
        return count

    def get_server_info(self):
        """
        获取服务器信息
        :return:
        """
        response_data, err = self.get_response()
        if err != None:
            ins_log.read_log('error', err)
            return False
        try:
            ret = response_data['Instances']['Instance']
        except (KeyError, TypeError):
            ins_log.read_log('error', '可能是因为SecretID/SecretKey配置错误，没法拿到配置，请检查下配置')
            return False
        server_list = []
        for i in ret:
            asset_data = dict()
            try:
                asset_data['hostname'] = i.get('InstanceName')
            except(KeyError, TypeError):
                asset_data['hostname'] = i.get('InstanceId')  # 取不到给instance_id
            asset_data['region'] = i.get('ZoneId')
            asset_data['instance_id'] = i.get('InstanceId')
            asset_data['instance_type'] = i.get('InstanceType')
            asset_data['instance_state'] = i.get('Status').lower()
            asset_data['cpu_cores'] = i.get('Cpu')
            asset_data['memory'] = M2human(i.get('Memory'))
            UTC_FORMAT = "%Y-%m-%dT%H:%MZ"
            # 到期时间
            try:
                utc = i.get('ExpiredTime')
                utcTime = datetime.datetime.strptime(utc, UTC_FORMAT)
                localtime = utcTime + datetime.timedelta(hours=8)
                localtime = localtime.strftime('%Y-%m-%d')
            except Exception as e:
                localtime = i.get('ExpiredTime')
            asset_data['expired_time'] = localtime
            # 开机时间
            try:
                utc_start = i.get('StartTime')
                utcTime = datetime.datetime.strptime(utc_start, UTC_FORMAT)
                localtime = utcTime + datetime.timedelta(hours=8)
                localtime = localtime.strftime('%Y-%m-%d')
            except Exception as e:
                localtime = i.get('StartTime')
            asset_data['start_time'] = localtime
            # 创建时间
            try:
                utc_create = i.get('CreationTime')
                utcTime = datetime.datetime.strptime(utc_create, UTC_FORMAT)
                create_time = utcTime + datetime.timedelta(hours=8)
                c_time = create_time.strftime('%Y-%m-%d')
            except Exception as e:
                c_time = i.get('CreationTime')
            asset_data['c_time'] = c_time
            # 内网IP
            try:
                #VPC里面内网IP
                asset_data['private_ip'] = i['VpcAttributes']['PrivateIpAddress']['IpAddress'][0]
            except (KeyError, IndexError):
                #非VPC里面获取内网IP
                asset_data['private_ip'] = i['InnerIpAddress']['IpAddress'][0]
            # 公网IP/弹性IP
            try:
                asset_data['public_ip'] = i['PublicIpAddress']['IpAddress'][0]
            except(KeyError, IndexError):
                asset_data['public_ip'] = i['EipAddress']['IpAddress']
            except Exception:
                asset_data['public_ip'] = asset_data['private_ip']
            if 'public_ip' not in asset_data or not asset_data['public_ip'].strip():
                asset_data['public_ip'] = asset_data['private_ip']
            asset_data['os_type'] = i.get('OSType')
            asset_data['os_name'] = i.get('OSName')
            server_list.append(asset_data)
            # print(asset_data)
            ins_log.read_log('info', '资产信息:{}'.format(asset_data))
        return server_list

    def sync_cmdb(self):
        """
        写入CMDB
        :return:
        """

        server_list = self.get_server_info()
        if not server_list:
            ins_log.read_log('info', 'Not fount server info')
            return False
        with DBContext('w') as session:
            #查询对应的configs中id并储存
            c_info = session.query(AssetConfigs).filter(AssetConfigs.access_id == self.access_id, AssetConfigs.account=='阿里云', AssetConfigs.region==self.region).first()
            for server in server_list:
                ip = server.get('public_ip')
                private_ip = server.get('private_ip')
                instance_id = server.get('instance_id', 'Null')
                hostname = server.get('hostname', instance_id)
                if hostname == '' or not hostname:
                    hostname = instance_id

                if re.search('syncserver', hostname):
                    hostname = '{}_{}'.format(hostname, private_ip)

                region = server.get('region', '')
                instance_type = server.get('instance_type', '')
                instance_state = server.get('instance_state', '')
                cpu = server.get('cpu', '')
                cpu_cores = server.get('cpu_cores', '')
                memory = server.get('memory', '')
                disk = server.get('disk', '')  # 阿里云接口里面好像没有disk信息
                os_type = server.get('os_type', '')
                os_name = server.get('os_name', '')
                os_kernel = server.get('os_kernel', '')
                sn = server.get('sn', '')
                expired_time = server.get('expired_time', '')
                start_time = server.get('start_time', '')
                c_time = server.get('c_time', '')

                exist_ip_1 = session.query(Server).filter(Server.hostname == hostname).first()
                if exist_ip_1:
                    session.query(Server).filter(Server.ip == ip).update(
                        {Server.hostname: hostname, Server.public_ip: ip, Server.private_ip: private_ip,
                         Server.idc: self.account,
                         Server.account: self.account,
                         Server.region: region,
                         Server.admin_user: self.default_admin_user})

                else:
                    # 查询重复主机不添加
                    w_server = session.query(Server).filter(Server.ip == ip, Server.account == self.account).first()
                    if os_type == 'windows':
                        if w_server:
                            w_server.public_ip = ip
                            w_server.private_ip = private_ip
                            w_server.hostname = hostname
                            w_server.region = region
                            w_server.state = self.state
                            w_server.c_id = c_info.id
                        else:
                            # windows机器不绑定管理用户，资产信息只是平台拿到的一些基础信息
                            new_windows_server = Server(ip=ip, public_ip=ip, private_ip=private_ip, hostname=hostname,
                                                        port=3389, idc=self.account, account=self.account,
                                                        region=region,
                                                        state=self.state, c_id=c_info.id)
                            session.add(new_windows_server)

                    else:
                        if w_server:
                            w_server.public_ip = ip
                            w_server.private_ip = private_ip
                            w_server.hostname = hostname
                            w_server.region = region
                            w_server.state = self.state
                            w_server.admin_user = self.default_admin_user
                            w_server.c_id = c_info.id
                        else:
                            # unix机器给默认绑定上管理用户，用于后续登陆机器拿详细资产使用的
                            new_server = Server(ip=ip, public_ip=ip,  private_ip=private_ip,hostname=hostname, port=22, idc=self.account, account=self.account,
                                                region=region,
                                                state=self.state, admin_user=self.default_admin_user,c_id=c_info.id)
                            session.add(new_server)

                exist_ip = session.query(ServerDetail).filter(ServerDetail.ip == ip).first()
                if exist_ip:
                    session.query(ServerDetail).filter(ServerDetail.ip == ip).update(
                        {ServerDetail.instance_id: instance_id, ServerDetail.instance_type: instance_type,
                         ServerDetail.instance_state: instance_state})
                else:
                    if os_type == 'windows':

                        new_serve_detail = ServerDetail(ip=ip, instance_id=instance_id, instance_type=instance_type,
                                                        instance_state=instance_state, cpu=cpu, cpu_cores=cpu_cores,
                                                        memory=memory, os_type=os_name, disk=disk, os_kernel=os_kernel,
                                                        sn=sn,expired_time=expired_time,start_time=start_time,c_time=c_time)
                        session.add(new_serve_detail)

                    else:
                        new_serve_detail = ServerDetail(ip=ip, instance_id=instance_id, instance_type=instance_type,
                                                        instance_state=instance_state, cpu=cpu, cpu_cores=cpu_cores,
                                                        memory=memory, os_type=os_name, disk=disk, os_kernel=os_kernel,
                                                        sn=sn,expired_time=expired_time,start_time=start_time,c_time=c_time)
                        session.add(new_serve_detail)
            session.commit()

    def test_auth(self):
        """
        测试接口权限等信息是否异常
        :return:
        """
        self.page_number = '1'
        self.page_size = '1'
        request = self.set_request()
        response = self.client.do_action_with_exception(request)
        response_data = json.loads(str(response, encoding="utf8"))
        return response_data

    def index(self):
        """
        阿里云若机器超过100台需要进行通过PageSize+PageSize获取
        :return:
        """

        count = self.get_server_count()
        print('Tocal：{}'.format(count))


        self.page_size = 100
        mod = count % self.page_size
        if mod:
            total_page_number = int(count / self.page_size) + 1
        else:
            total_page_number = int(count / self.page_size)
        for cur_page_number in range(1, total_page_number + 1):
            self.page_number = cur_page_number
            ins_log.read_log('info', '开始同步阿里云第{}页的{}台机器'.format(self.page_number, self.page_size))
            self.sync_cmdb()

    def cost(self):
        """
        获取后付费账单信息
        """
        response_data = {}
        err = None
        request = self.set_cost()
        try:
            response = self.client.do_action_with_exception(request)
            response_data = json.loads(str(response, encoding="utf8"))
        except Exception as e:
            err = e
        return response_data, err

    def get_paycost_count(self):
        """
        获取后付费条数
        """
        response_data, err = self.cost()
        if err != None:
            ins_log.read_log('error', err)
            return False

        count = response_data['Data']['TotalCount']
        return count

    def get_cost_info(self):
        """
        获取预付费账单信息
        """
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
            c_info = session.query(AssetConfigs).filter(AssetConfigs.access_id == self.access_id,AssetConfigs.account == '阿里云').first()
            if u_info:
                u_exchange = u_info.exchange
            if j_info:
                j_exchange = j_info.exchange

        all_bill, err = self.set_all_bill()
        if err != None:
            ins_log.read_log('error', err)
            return False
        try:
            bill = all_bill['Data']['Items']['Item']
        except Exception as e:
            ins_log.read_log('error', '获取预付费账单总计信息失败:{}'.format(e))
            return False
        machine = 0
        cdn = 0
        oss = 0
        total = 0
        # 预付费数据
        for j in bill:
            # 汇率
            Currency = j.get('Currency')
            exchange = 1
            if Currency == 'USD':
                exchange = float(u_exchange)
            elif Currency == 'JPY':
                exchange = float(j_exchange)
            # 产品名
            pro_name = j.get('ProductDetail')
            # if j.get('SubscriptionType') == 'Subscription':
            if 'ECS' in pro_name:
                ecs_money = j.get('PretaxAmount')
                ecs_money *= float(exchange)
                machine += ecs_money
            elif 'CDN' in pro_name:
                cdn_money = j.get('PretaxAmount')
                cdn_money *= float(exchange)
                cdn += cdn_money
            elif 'OSS' in pro_name:
                oss_money = j.get('PretaxAmount')
                oss_money *= float(exchange)
                oss += oss_money
            total += j.get('PretaxAmount')
        total = format(float(Decimal(total)), '.2f')
        machine = format(float(Decimal(machine)), '.2f')
        cdn = format(float(Decimal(cdn)), '.2f')
        oss = format(float(Decimal(oss)), '.2f')



        with DBContext('w') as session:

            info = session.query(AssetCost).filter(AssetCost.c_id == c_info.id, AssetCost.year == year, AssetCost.month == month).first()
            now_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            # 数据存在则更新，不存在则添加
            if info:
                info.json = bill
                info.machine = machine
                info.cdn = cdn
                info.oss = oss
                info.total = total
                info.create_time = now_time
            else:
                # windows机器不绑定管理用户，资产信息只是平台拿到的一些基础信息
                cost_info = AssetCost(year=year, month=month, c_id=c_info.id, json=bill,
                                            machine=machine, cdn=cdn,
                                            oss=oss, total=total,
                                            create_time=now_time, idc='阿里云')
                session.add(cost_info)
            session.commit()

    def get_p_cost_info(self):
        """
        获取后付费账单信息
        """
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
            c_info = session.query(AssetConfigs).filter(AssetConfigs.access_id == self.access_id,AssetConfigs.account == '阿里云').first()
            if u_info:
                u_exchange = u_info.exchange
            if j_info:
                j_exchange = j_info.exchange
        response_data, err = self.cost()
        if err != None:
            ins_log.read_log('error', err)
            return False
        try:
            ret = response_data['Data']['Items']['Item']
        except Exception as e:
            ins_log.read_log('error', '获取后付费账单信息失败:{}'.format(e))
            return False

        # 后付费数据
        for i in ret:
            # 货币类型
            Currency = i.get('Currency')
            a_ecs_money = 0
            a_cdn_money = 0
            a_oss_money = 0
            a_other_money = 0
            pro_name = i.get('ProductDetail')
            exchange = 1
            if Currency == 'USD':
                exchange = float(u_exchange)
            elif Currency == 'JPY':
                exchange = float(j_exchange)
            if i.get('SubscriptionType') == 'PayAsYouGo':
                if 'ECS' in pro_name:
                    a_ecs_money = i.get('PretaxAmount')

                    a_ecs_money *= float(exchange)
                elif 'CDN' in pro_name:
                    a_cdn_money = i.get('PretaxAmount')

                    a_cdn_money *= float(exchange)
                elif 'OSS' in pro_name:
                    a_oss_money = i.get('PretaxAmount')

                    a_oss_money *= float(exchange)

                a_other_money = i.get('PretaxAmount')
                a_other_money *= float(exchange)
                b_time = i.get('UsageStartTime')
                day = parser.parse(b_time).day
                timeArray = time.strptime(b_time, "%Y-%m-%d %H:%M:%S")
                timeStamp = int(time.mktime(timeArray))
                record_id = i.get('RecordID')
                with DBContext('w') as session:
                    # 订单ID存在的紧修改，不添加重复
                    postpay = session.query(AssetPostpay).filter(AssetPostpay.record_id == record_id).first()
                    if postpay:
                        postpay.json = i
                        postpay.machine = a_ecs_money
                        postpay.cdn = a_cdn_money
                        postpay.oss = a_oss_money
                        postpay.all = a_other_money
                        postpay.time = timeStamp
                    else:
                        postpay_info = AssetPostpay(year=year, month=month, day=day, c_id=c_info.id, json=i,
                                                    machine=a_ecs_money, cdn=a_cdn_money, oss=a_oss_money,
                                                    all=a_other_money, type=Currency, idc='阿里云', time=timeStamp, record_id=record_id)
                        session.add(postpay_info)
                    session.commit()

    def get_all_cost(self):
        """
        分页获取预付费数据
        """
        self.get_cost_info()

    def get_all_pay_cost(self):
        """
        分页获取后付费数据
        """
        count = self.get_paycost_count()
        print('后付费Tocal：{}'.format(count))

        self.page_size = 100
        mod = count % self.page_size
        if mod:
            total_page_number = int(count / self.page_size) + 1
        else:
            total_page_number = int(count / self.page_size)
        for cur_page_number in range(1, total_page_number + 1):
            self.page_number = cur_page_number
            ins_log.read_log('info', '开始同步后付费数据'.format(self.page_number, self.page_size))
            self.get_p_cost_info()

    def get_ecs_detail(self):
        """
        获取实例基本信息
        """
        response_data, err = self.get_response()
        if err != None:
            ins_log.read_log('error', err)
            return False
        try:
            ecs = response_data['Instances']['Instance']
        except (KeyError, TypeError):
            ins_log.read_log('error', '获取实例基本信息失败')
            return False
        info = []
        if ecs:
            for j in ecs:
                ecs_arr = {}
                ecs_arr['id'] = j.get('InstanceId')
                ecs_arr['host_name'] = j.get('HostName')
                ecs_arr['cpu'] = j.get('Cpu')
                ecs_arr['mem'] = j.get('Memory')
                ecs_arr['zone'] = j.get('ZoneId')
                try:
                    if j.get('Tags'):
                        ecs_arr['tag'] = j.get('Tags')
                    else:
                        ecs_arr['tag'] = ""
                except:
                    ecs_arr['tag'] = ""
                try:
                    ecs_arr['res'] = j.get('ResourceGroupId')
                except:
                    ecs_arr['res'] = ""
                # 内网IP
                try:
                    # VPC里面内网IP
                    ecs_arr['ip'] = j['VpcAttributes']['PrivateIpAddress']['IpAddress'][0]
                except (KeyError, IndexError):
                    # 非VPC里面获取内网IP
                    ecs_arr['ip'] = j['InnerIpAddress']['IpAddress'][0]
                info.append(ecs_arr)
        ins_log.read_log('info', '数据：{}'.format(info))
        return info

    def get_monitor(self):
        """
        调取云监控
        """
        data = []
        MetricName = self.MetricName
        start_time = self.start_time
        end_time = self.end_time
        instanceId = self.instanceId
        request = DescribeMetricDataRequest()
        request.set_accept_format('json')
        # 阿里云接口参数
        request.set_MetricName(MetricName)
        request.set_StartTime(start_time)
        request.set_EndTime(end_time)
        request.set_Namespace("acs_ecs_dashboard")
        dimensions = [{'instanceId': instanceId}]
        request.set_Dimensions(dimensions)
        response = self.client.do_action_with_exception(request)
        res = json.loads(str(response, encoding="utf8"))

        if res['Code'] == "200":
            data = res['Datapoints']
        return data

    def ecs_index(self):
        """
        阿里云若机器超过100台需要进行通过PageSize+PageSize获取
        :return:
        """

        count = self.get_server_count()
        print('Tocal：{}'.format(count))
        self.page_size = 100
        mod = count % self.page_size
        if mod:
            total_page_number = int(count / self.page_size) + 1
        else:
            total_page_number = int(count / self.page_size)
        for cur_page_number in range(1, total_page_number + 1):
            self.page_number = cur_page_number
            ins_log.read_log('info', '开始同步阿里云第{}页的{}台机器'.format(self.page_number, self.page_size))
            self.get_ecs_detail()


def get_configs():
    """
    get id / key / region info
    :return:
    """

    aliyun_configs_list = []
    with DBContext('r') as session:
        aliyun_configs_info = session.query(AssetConfigs).filter(AssetConfigs.account == '阿里云',
                                                                 AssetConfigs.state == 'true').all()
        for data in aliyun_configs_info:
            data_dict = model_to_dict(data)
            data_dict['create_time'] = str(data_dict['create_time'])
            data_dict['update_time'] = str(data_dict['update_time'])
            aliyun_configs_list.append(data_dict)
    return aliyun_configs_list


def main():
    """
    从接口获取已经启用的配置
    :return:
    """
    mc = MyCryptV2()
    aliyun_configs_list = get_configs()
    if not aliyun_configs_list:
        ins_log.read_log('error', '没有获取到阿里云资产配置信息，跳过')
        return False
    for config in aliyun_configs_list:
        access_id = config.get('access_id')
        access_key = mc.my_decrypt(config.get('access_key'))  # 解密后使用
        region = config.get('region')
        default_admin_user = config.get('default_admin_user')

        obj = EcsAPi(access_id, access_key, region, default_admin_user)
        obj.index()
        # obj.get_all_pay_cost()
        obj.get_all_cost()


def get_bill(year_data, month_data):
    year = datetime.datetime.now().year
    month = datetime.datetime.now().month
    if year_data:
        year = year_data

    if month_data:
        month = month_data
    time_info = str(year) + '-' + str(month)
    """
    获取账单信息
    """
    mc = MyCryptV2()
    aliyun_configs_list = get_configs()
    if not aliyun_configs_list:
        ins_log.read_log('error', '没有获取到阿里云资产配置信息，跳过')
        return False
    for config in aliyun_configs_list:
        access_id = config.get('access_id')
        access_key = mc.my_decrypt(config.get('access_key'))  # 解密后使用
        region = config.get('region')
        default_admin_user = config.get('default_admin_user')
        obj = EcsAPi(access_id, access_key, region, default_admin_user, time_info)

        # obj.get_all_pay_cost()
        obj.get_all_cost()


# 获取ecs详情信息
def get_ecs_detail(access_id, access_key, region):
    obj = EcsAPi(access_id, access_key, region)
    return obj.get_ecs_detail()

# 获取监控信息
def get_monitor(access_id, access_key, region, MetricName, start_time, end_time, instanceId):
    obj = EcsAPi(access_id, access_key, region, None, None, MetricName, start_time, end_time, instanceId)
    return obj.get_monitor()

# #获取实例数量
# def get_ecs_count(access_id, access_key, region):
#     obj = EcsAPi(access_id, access_key, region)
#     return obj.get_monitor()
if __name__ == '__main__':
    fire.Fire(main)
