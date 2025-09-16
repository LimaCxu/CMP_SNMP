#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2019/4/17 9:52
# @Author  : Fred Yangxiaofei
# @File    : server.py
# @Role    : Server Models

from sqlalchemy import Column, String, Integer, Text, DateTime, TIMESTAMP, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import class_mapper
from datetime import datetime
from sqlalchemy.dialects.mysql import LONGTEXT

Base = declarative_base()


def model_to_dict(model):
    model_dict = {}
    for key, column in class_mapper(model.__class__).c.items():
        model_dict[column.name] = getattr(model, key, None)
    return model_dict


class Tag(Base):
    __tablename__ = 'asset_tag'

    ### 标签  通过标签来定义主机组 和DB集群
    id = Column(Integer, primary_key=True, autoincrement=True)
    tag_name = Column('tag_name', String(35), unique=True, nullable=False)
    users = Column('users', String(1000))  ### 用户
    team_id = Column('team_id', Integer)  ###团队id
    proxy_host = Column('proxy_host', String(35))  ### 代理主机 适配多云
    create_time = Column('create_time', DateTime(), default=datetime.now, onupdate=datetime.now)


class TagRule(Base):
    __tablename__ = 'asset_tag_rule'

    ### 定义标签规则、最近很多同学反应加标签太过复杂, 根据Hostname模糊查询+自定义的精确查询去自动匹配主机
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column('name', String(255))  ### 规则名字
    tag_name = Column('tag_name', String(255))  ### 关联的Tagname名称
    idc_rule = Column('idc_rule', String(255))  ### idc匹配条件/idc=AWS
    hostname_rule = Column('hostname_rule', String(255))  ### Hostname条件 匹配 OPS-SH-%


class ServerTag(Base):
    __tablename__ = 'asset_server_tag'

    id = Column(Integer, primary_key=True, autoincrement=True)
    server_id = Column('server_id', Integer)
    tag_id = Column('tag_id', Integer)


class Server(Base):
    __tablename__ = 'asset_server'

    ### 服务器主要信息
    id = Column(Integer, primary_key=True, autoincrement=True)  # ID自增长
    hostname = Column('hostname', String(1000), nullable=False)  # 主机名称
    ip = Column('ip', String(32), index=True, nullable=False)
    public_ip = Column('public_ip', String(32))  # 公网IP
    private_ip = Column('private_ip', String(32))  # 公网IP
    port = Column('port', Integer, nullable=False)  # 端口
    idc = Column('idc', String(128))  # IDC
    admin_user = Column('admin_user', String(128))  # 管理用户
    region = Column('region', String(128))  # 区域
    state = Column('state', String(128))  # 状态
    detail = Column('detail', String(128))  # 备注
    team_id = Column('team_id', Integer)  ###团队id
    c_id = Column('c_id', Integer, default=0)  # config表id
    account = Column('account', String(255))  # 云厂商

    create_time = Column('create_time', DateTime(), default=datetime.now)  # 创建时间
    update_time = Column('update_time', DateTime(), default=datetime.now, onupdate=datetime.now)  # 记录更新时间


class ServerDetail(Base):
    __tablename__ = 'asset_server_detail'

    ### 服务器详细信息。均为自动获取到的信息，后续可方便扩展CMDB
    id = Column(Integer, primary_key=True, autoincrement=True)  # ID自增长
    ip = Column('ip', String(32), nullable=False)  # IP,根据上面的IP进行关联
    sn = Column('sn', String(128))  # SN
    cpu = Column('cpu', String(128))  # CPU型号
    cpu_cores = Column('cpu_cores', String(128))  # CPU核心
    memory = Column('memory', String(128))  # 内存
    disk = Column('disk', String(128))  # 磁盘
    os_type = Column('os_type', String(128))  # 系统类型+版本
    os_kernel = Column('os_kernel', String(128))  # 系统内核
    instance_id = Column('instance_id', String(128))  # 实例ID
    instance_type = Column('instance_type', String(128))  # 实例类型
    instance_state = Column('instance_state', String(128))  # 实例状态
    create_time = Column('create_time', DateTime(), default=datetime.now)  # 创建时间
    update_time = Column('update_time', DateTime(), default=datetime.now, onupdate=datetime.now)  # 记录更新时间

    c_time = Column('c_time', String(100),default='')  # 实例创建时间
    start_time = Column('start_time', String(100),default='')  # 实例开机
    expired_time = Column('expired_time', String(100),default='')  # 实例到期时间

class AdminUser(Base):
    __tablename__ = 'admin_users'

    ### 管理用户， 一般用来第一次登陆你主机用的
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    admin_user = Column('admin_user', String(80), unique=True, nullable=False)  # 管理用户名称 关联主机表
    system_user = Column('system_user', String(50), default='root')  # 系统用户
    # ssh_port = Column('ssh_port', Integer, default=22)  # 端口
    password = Column('password', String(100))  # 密码
    user_key = Column('user_key', Text())  # 密钥
    remarks = Column('remarks', String(150))  # 备注信息
    # team_id = Column('team_id', Integer)  ###团队id
    update_time = Column('update_time', DateTime(), default=datetime.now, onupdate=datetime.now)  # 更新时间


class SystemUser(Base):
    __tablename__ = 'system_users'

    ### 系统用户，一般来说是用后续的跳板+审计用的
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(80), unique=True, nullable=False)  # 名称
    system_user = Column('system_user', String(50), nullable=False)  # 系统用户，是会在系统上useradd xxx的用户
    priority = Column('priority', Integer, nullable=False)  # 优先级
    id_rsa = Column('id_rsa', Text())  # 私钥，生成密钥对，推送到系统用户中
    id_rsa_pub = Column('id_rsa_pub', Text())  # 公钥，生成密钥对，推送到系统用户中
    sudo_list = Column('sudo_list', Text())  # sudo权限，如:/bin/su
    bash_shell = Column('bash_shell', Text())  # sudo权限，如:/bin/su
    platform_users = Column('platform_users', Text())  ### 关联用户， 创建的系统用户和平台用户进行关联起来，做权限要用到
    remarks = Column('remarks', String(150))  # 备注信息
    create_time = Column('create_time', DateTime(), default=datetime.now)  # 创建时间
    update_time = Column('update_time', DateTime(), default=datetime.now, onupdate=datetime.now)  # 记录更新时间


class SSHConfigs(Base):
    __tablename__ = 'ssh_configs'

    ### 密钥对，推送公钥到HOST，CMDB免密登陆主机获取资产
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(80), unique=True, nullable=False)  # 名称
    id_rsa = Column('id_rsa', Text())  # 私钥
    id_rsa_pub = Column('id_rsa_pub', Text())  # 公钥


class AssetConfigs(Base):
    __tablename__ = 'asset_configs'
    # 资产配置，主要配置AWS/Aliyun/Qcloud的Key，用于自动获取资产信息
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(80), unique=True, nullable=False)  # 名称
    account = Column('account', String(50), nullable=False)  # 账号：AWS/aliyun/qcloud
    region = Column('region', String(50), nullable=False)  # 区域：如AWS：us-east-1 阿里云：cn-hangzhou等
    access_id = Column('access_id', String(120), nullable=False)  # IAM角色访问密钥
    access_key = Column('access_key', String(120), nullable=False)  # IAM角色访问密钥
    huawei_instance_id = Column('huawei_instance_id', String(120))  # Huawei云实例ID
    huawei_cloud = Column('huawei_cloud', String(120))  # Huawei云地址
    project_id = Column('project_id', String(120))  # huawei云区域对应的项目ID
    domain_id = Column('domain_id', String(120))  # huawei云账户ID
    default_admin_user = Column('default_admin_user', String(120))  # 默认管理用户，会默认关联上一个管理用户，用来登陆机器
    state = Column('state', String(50), default='false')  # 状态，Ture：开启，Flase:关闭
    remarks = Column('remarks', String(150))  # 备注信息
    create_time = Column('create_time', DateTime(), default=datetime.now)  # 创建时间
    update_time = Column('update_time', DateTime(), default=datetime.now, onupdate=datetime.now)  # 记录更新时间
    team_id = Column('team_id', Integer)  ###团队id

class AssetErrorLog(Base):
    __tablename__ = 'asset_error_log'
    ### 自动推送资产。错误日志信息
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    ip = Column('ip', String(32), nullable=False)  # IP
    error_time = Column('create_time', DateTime(), default=datetime.now, onupdate=datetime.now)  # 记录时间
    error_log = Column('error_log', Text())  # 私钥


# class AssetOperateLog(Base):
#     '''资产操作日志,这是二期设计用的'''
#     __tablename__ = 'asset_operate_log'
#     id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
#     user = Column('user', String(20))
#     host = Column('host', String(200))
#     remote_ip = Column('remote_ip', String(50))
#     login_type = Column('login_type', String(20))
#     login_path = Column('login_path', String(20))
#     start_time =  Column('start_time', DateTime())
#     pid = Column('pid', String(20))
#     end_time = Column('end_time', DateTime())
#     filename = Column('filename', String(200))


class AwsEvents(Base):
    __tablename__ = 'aws_events'
    # 记录AWS Events事件
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(255))  # 名称
    region = Column('region', String(255))  # 区域
    instance_id = Column('instance_id', String(255))  # 实例ID
    event_id = Column('event_id', String(255))  # 事件ID
    event_status = Column('event_status', String(255))  # 事件状态
    event_desc = Column('event_desc', Text())  # 事件描述
    event_start_time = Column(DateTime)  # 到期时间
    record_state = Column('record_state', String(255))  # 记录状态
    record_create_time = Column('record_create_time', DateTime(), default=datetime.now)  # 记录创建创建时间
    team_id = Column('team_id', Integer)  ###团队id


class AssetIDC(Base):
    __tablename__ = 'asset_idc'
    # IDC管理
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(255), unique=True, nullable=False)  # 名称
    contact = Column('contact', String(255))  # 机房联系人姓名
    email = Column('email', String(255))  # 机房联系人邮箱
    phone = Column('phone', String(255))  # 机房电话
    address = Column('address', String(255))  # 机房地址
    network = Column('network', String(255))  # 机房网络
    bandwidth = Column('bandwidth', String(255))  # 机房带宽大小
    ip_range = Column('ip_range', Text())  # IP地址段
    remarks = Column('remarks', String(150))  # 备注信息
    team_id = Column('team_id', Integer)  ###团队id

class AssetOperationalAudit(Base):
    __tablename__ = 'asset_operational_audit'
    # 操作审计、操作记录
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    username = Column('username', String(255), nullable=False)  # 用户名
    request_object = Column('request_object', String(255))  # 请求对象
    request_host = Column('request_host', String(255))  # 请求Host
    request_method = Column('request_method', String(255))  # 请求方法
    original_data = Column('original_data', JSON)  # 原数据
    modify_data = Column('modify_data', JSON)  # 修改后的数据
    ctime = Column('ctime', DateTime(), default=datetime.now, onupdate=datetime.now)
    team_id = Column('team_id', Integer)  ###团队id

class AssetCost(Base):
    __tablename__ = 'asset_cost'
    # 账单表
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    c_id = Column('c_id', Integer, nullable=False)  # config表id
    year = Column('year', Integer, nullable=False)  # 年份
    month = Column('month', Integer, nullable=False)  # 月份
    json = Column('json', JSON)  # 返回值
    machine = Column('machine', String(50),default=0)  # 实例
    cdn = Column('cdn', String(50), default=0)  # CDN
    oss = Column('oss', String(50), default=0)  # 对象储存
    total = Column('total', String(255), default=0)
    type = Column('type', String(10), default='CNY') #货币类型（CNY，USD，JPY）
    idc = Column('idc', String(10)) #云厂商
    create_time = Column('create_time', DateTime(), default=datetime.now, onupdate=datetime.now)
    team_id = Column('team_id', Integer)  ###团队id

class AssetPostpay(Base):
    __tablename__ = 'asset_postpay'
    # 账单表
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    c_id = Column('c_id', Integer, nullable=False)  # config表id
    year = Column('year', Integer, nullable=False)  # 年份
    month = Column('month', Integer, nullable=False)  # 月份
    day = Column('day', Integer, nullable=False)  # 日
    time = Column('time', Integer, nullable=False)  # 时间戳
    json = Column('json', JSON)  # 返回值
    machine = Column('machine', String(50),default=0)  # 实例
    cdn = Column('cdn', String(50), default=0)  # CDN
    oss = Column('oss', String(50), default=0)  # 对象储存
    all = Column('all', String(50), default=0)  # 总费用
    type = Column('type', String(10), default='CNY') #货币类型（CNY，USD，JPY）
    idc = Column('idc', String(10)) #云厂商
    record_id = Column('record_id', String(255)) #订单ID
    create_time = Column('create_time', DateTime(), default=datetime.now, onupdate=datetime.now)
    team_id = Column('team_id', Integer)  ###团队id

class AssetExchange (Base):
    __tablename__ = 'asset_exchange'
    # 汇率表
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    code = Column('code', String(50))  # 货币标识
    exchange = Column('exchange', String(50))  # 汇率
    create_time = Column('create_time', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetHwType (Base):
    __tablename__ = 'asset_hw_type'
    # 华为产品类型
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    code = Column('code', String(255))  # 华为云产品code
    name = Column('name', String(255))  # 华为云产品名称


class AssetLog (Base):
    __tablename__ = 'asset_log'
    # 用户操作日志
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    user_id = Column('user_id', Integer)
    t_id = Column('t_id', Integer)
    params = Column('params', JSON)
    code = Column('code', String(55))
    func = Column('func', String(255))
    method = Column('method', String(50))
    error = Column('error', JSON)
    result = Column('result', JSON)
    time = Column('time', Integer)
    c_time = Column('c_time', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpCategory (Base):
    __tablename__ = 'asset_snmp_category'
    # snmp 分类管理
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(255))
    team_id = Column('team_id', Integer)
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpTag (Base):
    __tablename__ = 'asset_snmp_tag'
    # snmp 标签管理
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(255))
    users = Column('users', LONGTEXT)
    team_id = Column('team_id', Integer)
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpKey (Base):
    __tablename__ = 'asset_snmp_key'
    # snmp 凭证管理
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(255))
    agreement = Column('agreement', String(20), default='2') # 协议类型
    community = Column('community', String(255)) # 密码
    user = Column('user', String(255)) # 用户名
    authkey = Column('authkey', String(50), default='md5') # 认证方式
    authpwd = Column('authpwd', String(255)) # 认证密码
    privkey = Column('privkey', String(50)) # 加密方式
    privpwd = Column('privpwd', String(255)) # 加密密码
    describe = Column('describe', Text) # 描述
    timeout = Column('timeout', Integer, default=5) # 超时时间单位s
    team_id = Column('team_id', Integer) # 团队id
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpDevice (Base):
    __tablename__ = 'asset_snmp_device'
    # snmp 凭证管理
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    team_id = Column('team_id', Integer)  # 团队id
    tag_id = Column('tag_id', Integer)  # 标签id
    category_id = Column('category_id', Integer)  # 分类id
    server_name = Column('server_name', String(255)) # 设备名
    name = Column('name', String(255)) # 别名
    ip = Column('ip', String(255)) # ip
    port = Column('port', String(255)) # 端口号
    key_id = Column('key_id', Integer) # 凭证id
    status = Column('status', Integer) # 状态
    cpu = Column('cpu', String(255)) # cpu
    memory = Column('memory', String(255)) # 内存
    disk = Column('disk', String(255)) # 磁盘
    interface = Column('interface', String(255)) # 接口数
    SysDesc = Column('SysDesc', String(255)) # 详情信息
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpLog (Base):
    __tablename__ = 'asset_snmp_log'
    # snmp 获取日志管理
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    device_id = Column('device_id', Integer)  # 设备id
    code = Column('code', String(255))  # 事件
    success = Column('success', LONGTEXT)  # 成功信息
    error = Column('error', LONGTEXT)  # 错误信息
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpInterface (Base):
    __tablename__ = 'asset_snmp_interface'
    # snmp 接口数据
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    device_id = Column('device_id', Integer)  # 设备id
    type = Column('type', String(255))  # 类型
    # name = Column('name', String(255))  # 接口名
    # index = Column('index', Integer)  # 接口索引
    # status = Column('status', String(255))  # 接口状态
    result = Column('result', LONGTEXT)  # 结果集
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpTemp (Base):
    __tablename__ = 'asset_snmp_template'
    # snmp 采集模板
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    team_id = Column('team_id', Integer)  # 团队id
    request_type = Column('request_type', String(255), default='GET')  # 0其他1接口2活动进程3安装软件
    name = Column('name', String(255))  # 模板名
    mib = Column('mib', String(255))  # mib
    mib_hub = Column('mib_hub', Integer)  # mib库id
    oid = Column('oid', String(255))  # oid
    expression = Column('expression', LONGTEXT)  # 表达式
    description = Column('description', LONGTEXT)  # 描述
    unit = Column('unit', String(255))  # 单位
    type = Column('type', Integer, default=1)  # 1 oid 2 mib
    interval = Column('interval', Integer, default=0)  # 采集间隔（为空认为不主动采集）
    data_type = Column('data_type', String(255), default='str')  # 数据类型
    symbol = Column('symbol', String(255))  # 运算符
    num = Column('num', String(255))  # 运算值

    same = Column('same', String(10))  # 一般
    same_data = Column('same_data', String(100))  # 一般值
    serious = Column('serious', String(10))  # 严重值
    serious_data = Column('serious_data', String(100))  # 严重值
    risk = Column('risk', String(10))  # 危险值
    risk_data = Column('risk_data', String(100))  # 危险值
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpMib (Base):
    __tablename__ = 'asset_snmp_mib'
    # snmp 的mib库
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(255))  # 库名称
    path = Column('path', String(255))  # 路径
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpDashboards (Base):
    __tablename__ = 'asset_snmp_dashboards'
    # snmp 的仪表盘
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    name = Column('name', String(255))  # 库名称
    describe = Column('describe', LONGTEXT)  # 描述
    dashboard = Column('dashboard', LONGTEXT)  # 仪表盘id
    device_id = Column('device_id', LONGTEXT)  # 设备id
    team_id = Column('team_id', Integer)  # 团队id
    kanban_id = Column('kanban_id', LONGTEXT)  # 看板id
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpKanban (Base):
    __tablename__ = 'asset_snmp_kanban'
    # snmp 的看板数据
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    device_id = Column('device_id', LONGTEXT)  # 设备id
    dashboard = Column('dashboard', Integer)  # 仪表盘id
    template_id = Column('template_id', LONGTEXT)  # 模板id
    rule_id = Column('rule_id', Integer)  # 规则id
    team_id = Column('team_id', Integer)  # 团队id
    name = Column('name', String(255))  # 名称
    type = Column('type', Integer)  # 1图表2表格3列表
    describe = Column('describe', LONGTEXT)  # 描述
    data = Column('data', LONGTEXT)  # 数据
    interval = Column('interval', String(255))  # 采集间隔
    ids = Column('ids', String(255))  # ids
    save_num = Column('save_num', Integer, default=1)  # 保存的次数
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpMonitor (Base):
    __tablename__ = 'asset_snmp_monitor'
    # snmp 的采集的数据
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    kanban_id = Column('kanban_id', Integer)  # 看板id
    time = Column('time', Integer)  # 时间戳
    save_num = Column('save_num', Integer)  # 保存次数标识
    data = Column('data', LONGTEXT)  # 数据
    device_id = Column('device_id', LONGTEXT)  # 设备id
    template_id = Column('template_id', LONGTEXT)  # 模板id
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)


class AssetSnmpAlarm (Base):
    __tablename__ = 'asset_snmp_alarm'
    # snmp 的告警列表
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    device_id = Column('device_id', Integer)  # 设备id
    template_id = Column('template_id', Integer)  # 模板id
    data = Column('data', String(255))  # 值
    describe = Column('describe', String(1000))  # 描述
    status = Column('status',Integer)  # 1一般2严重3危险
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)

class AssetSnmpAgent (Base):
    __tablename__ = 'asset_snmp_agent'
    # snmp 的agent列表
    id = Column('id', Integer, primary_key=True, autoincrement=True)  # ID自增长
    device_id = Column('device_id', LONGTEXT)  # 设备id
    version = Column('version', String(255))  # 版本号
    in_ip = Column('in_ip', String(255))  # 内网ip
    ou_ip = Column('ou_ip', String(255))  # 外网ip
    ip = Column('ip', String(255))  # 宿主机ip
    status = Column('status', Integer)  # 1在线2离线
    network = Column('network', String(255))  # 网段
    team_id = Column('team_id', Integer)  # 团队id
    script = Column('script', LONGTEXT)  # 脚本内容
    createtime = Column('createtime', DateTime(), default=datetime.now, onupdate=datetime.now)