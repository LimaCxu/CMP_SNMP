#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2019/4/17 16:09
# @Author  : Fred Yangxiaofei
# @File    : asset_server_handler.py
# @Role    : 主机管理
import calendar
import json
import time
import pypinyin
from decimal import Decimal

import requests
from libs.aws.ec2 import main as aws_server_tail
from libs.aliyun.ecs import get_bill as aliyun
from libs.aliyun.ecs import get_ecs_detail as get_ecs_detail
from libs.aliyun.ecs import get_monitor as get_monitor
from libs.qcloud.cvm import get_bill as qcloud
from libs.huaweiyun.huawei_ecs import get_bill as huaweicloud

from sqlalchemy import or_, func, between
from libs.base_handler import BaseHandler
from models.server import Tag, ServerTag, Server, ServerDetail, AssetErrorLog, model_to_dict, AssetOperationalAudit, \
    AdminUser, AssetCost, AssetPostpay, AssetConfigs, AssetExchange, AssetHwType
from websdk.db_context import DBContext
import tornado.web
from tornado import gen
from concurrent.futures import ThreadPoolExecutor
from tornado.concurrent import run_on_executor
from libs.common import check_ip
from libs.server.sync_to_tagtree import main as sync_tag_tree
import datetime
from websdk.base_handler import LivenessProbe
from websdk.web_logs import ins_log
from opssdk.operate import MyCryptV2
from tornado import httpclient
from settings import WEB_TERMINAL
from operator import itemgetter
from static import loginfo
mc = MyCryptV2()  # 实例化
class ServerHandler(BaseHandler):
    def get(self, *args, **kwargs):
        uid = int(self.get_secure_cookie("user_id"))
        team_id = int(self.get_secure_cookie("teams"))
        # nickname = self.get_current_nickname()
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default="888", strip=True)
        limit_start = (int(page_size) - 1) * int(limit)
        count = 0
        server_list = []
        error_info = []
        try:
            with DBContext('r') as session:
                ### 通过TAG搜索
                if key == 'tag_name' and value:
                    count = session.query(Server).outerjoin(ServerTag, Server.id == ServerTag.server_id
                                                            ).outerjoin(Tag, Tag.id == ServerTag.tag_id).filter(
                        Tag.tag_name == value).count()
                    server_info = session.query(Server).outerjoin(ServerTag, Server.id == ServerTag.server_id
                                                                  ).outerjoin(Tag, Tag.id == ServerTag.tag_id).filter(
                        Tag.tag_name == value).order_by(Server.id).offset(limit_start).limit(int(limit))

                    for msg in server_info:
                        tag_list = []
                        data_dict = model_to_dict(msg)
                        data_dict['create_time'] = str(data_dict['create_time'])
                        data_dict['update_time'] = str(data_dict['update_time'])
                        server_tags = session.query(Tag.tag_name).outerjoin(ServerTag, Tag.id == ServerTag.tag_id).filter(
                            ServerTag.server_id == data_dict['id']).all()
                        for t in server_tags:
                            tag_list.append(t[0])
                        data_dict['tag_list'] = tag_list

                        instance_state = ""
                        try:
                            # 查询server_detail
                            server_detail = session.query(ServerDetail.instance_state).outerjoin(Server,
                                                                                                 Server.ip == ServerDetail.ip).filter(
                                Server.id == data_dict['id']).first()
                            instance_state = server_detail[0]
                        except:
                            instance_state = 'none'
                        data_dict['instance_state'] = instance_state

                        server_list.append(data_dict)
                    return self.write(dict(code=0, msg='获取成功-', count=count, data=server_list))

                ### 监听搜索
                if key and key != 'tag_name' and not value:
                    if self.is_superuser == 0:
                        # TODO 超管做全局搜索
                        count = session.query(Server).filter(or_(Server.hostname.like('%{}%'.format(key)),
                                                                 Server.ip.like('%{}%'.format(key)),
                                                                 Server.public_ip.like('%{}%'.format(key)),
                                                                 Server.private_ip.like('%{}%'.format(key)),
                                                                 Server.admin_user.like('%{}%'.format(key)),
                                                                 Server.port.like('%{}%'.format(key)),
                                                                 Server.idc.like('%{}%'.format(key)),
                                                                 Server.region.like('%{}%'.format(key)),
                                                                 Server.state.like('%{}%'.format(key)))).count()
                        server_info = session.query(Server).filter(or_(Server.hostname.like('%{}%'.format(key)),
                                                                       Server.ip.like('%{}%'.format(key)),
                                                                       Server.public_ip.like('%{}%'.format(key)),
                                                                       Server.private_ip.like('%{}%'.format(key)),
                                                                       Server.admin_user.like('%{}%'.format(key)),
                                                                       Server.port.like('%{}%'.format(key)),
                                                                       Server.idc.like('%{}%'.format(key)),
                                                                       Server.region.like('%{}%'.format(key)),
                                                                       Server.state.like('%{}%'.format(key)))).order_by(
                            Server.id)
                    elif self.is_superuser == 10:
                        # TODO 团队数据展示
                        count = session.query(Server).filter(or_(Server.hostname.like('%{}%'.format(key)),
                                                                 Server.ip.like('%{}%'.format(key)),
                                                                 Server.public_ip.like('%{}%'.format(key)),
                                                                 Server.private_ip.like('%{}%'.format(key)),
                                                                 Server.admin_user.like('%{}%'.format(key)),
                                                                 Server.port.like('%{}%'.format(key)),
                                                                 Server.idc.like('%{}%'.format(key)),
                                                                 Server.region.like('%{}%'.format(key)),
                                                                 Server.state.like('%{}%'.format(key)))).filter(Server.team_id == team_id).count()
                        server_info = session.query(Server).filter(or_(Server.hostname.like('%{}%'.format(key)),
                                                                       Server.ip.like('%{}%'.format(key)),
                                                                       Server.public_ip.like('%{}%'.format(key)),
                                                                       Server.private_ip.like('%{}%'.format(key)),
                                                                       Server.admin_user.like('%{}%'.format(key)),
                                                                       Server.port.like('%{}%'.format(key)),
                                                                       Server.idc.like('%{}%'.format(key)),
                                                                       Server.region.like('%{}%'.format(key)),
                                                                       Server.state.like('%{}%'.format(key)))).filter(Server.team_id == team_id).order_by(
                            Server.id).all()
                    else:
                        # TODO 普通用户做搜索
                        server_id_list = []
                        with DBContext('r') as session:
                            the_servers = session.query(ServerTag.server_id).filter(ServerTag.tag_id.in_(
                                session.query(Tag.id).filter(Tag.team_id == team_id).filter(func.find_in_set(uid, Tag.users))))
                            if the_servers:
                                for s in the_servers:
                                    server_id_list.append(s[0])
                                # 去重下列表,万一有重复的呢
                                set_server_id_list = set(server_id_list)
                            else:
                                set_server_id_list = []
                            # 获取主机详情
                            count = session.query(Server).filter(Server.id.in_(set_server_id_list)).filter(
                                or_(Server.hostname.like('%{}%'.format(key)),
                                    Server.ip.like('%{}%'.format(key)),
                                    Server.public_ip.like('%{}%'.format(key)),
                                    Server.admin_user.like('%{}%'.format(key)),
                                    Server.port.like('%{}%'.format(key)),
                                    Server.idc.like('%{}%'.format(key)),
                                    Server.region.like('%{}%'.format(key)),
                                    Server.state.like('%{}%'.format(key)))).filert(Server.team_id == team_id).count()
                            server_info = session.query(Server).filter(Server.id.in_(set_server_id_list)).filter(
                                or_(Server.hostname.like('%{}%'.format(key)),
                                    Server.ip.like('%{}%'.format(key)),
                                    Server.public_ip.like('%{}%'.format(key)),
                                    Server.admin_user.like('%{}%'.format(key)),
                                    Server.port.like('%{}%'.format(key)),
                                    Server.idc.like('%{}%'.format(key)),
                                    Server.region.like('%{}%'.format(key)),
                                    Server.state.like('%{}%'.format(key)))).filert(Server.team_id == team_id).order_by(
                                Server.id)

                    # .offset(limit_start).limit(int(limit)) #这里加上分页的话，有时候有时候在别的页面进行全局搜可能会有点小问题
                    for msg in server_info:
                        tag_list = []
                        data_dict = model_to_dict(msg)
                        data_dict['create_time'] = str(data_dict['create_time'])
                        data_dict['update_time'] = str(data_dict['update_time'])
                        db_tags = session.query(Tag.tag_name).outerjoin(ServerTag, Tag.id == ServerTag.tag_id).filter(
                            ServerTag.server_id == data_dict['id']).all()
                        for t in db_tags:
                            tag_list.append(t[0])

                        data_dict['tag_list'] = tag_list

                        instance_state = ""
                        try:
                            # 查询server_detail
                            server_detail = session.query(ServerDetail.instance_state).outerjoin(Server,
                                                                                                 Server.ip == ServerDetail.ip).filter(
                                Server.id == data_dict['id']).first()
                            instance_state = server_detail[0]
                        except:
                            instance_state = 'none'
                        data_dict['instance_state'] = instance_state

                        server_list.append(data_dict)

                    return self.write(dict(code=0, msg='获取成功', count=count, data=server_list))

                if limit == "888":
                    if self.is_superuser == 0:
                        ### 888查看所有
                        count = session.query(Server).count()
                        server_info = session.query(Server).order_by(Server.id).all()
                    elif self.is_superuser == 10:
                        count = session.query(Server).filter(Server.team_id).count()
                        server_info = session.query(Server).filter(Server.team_id).order_by(Server.id).all()
                    else:
                        server_id_list = []
                        the_servers = session.query(ServerTag.server_id).filter(ServerTag.tag_id.in_(
                            session.query(Tag.id).filter(Tag.team_id == team_id).filter(func.find_in_set(uid, Tag.users)))).all()
                        if the_servers:
                            for s in the_servers:
                                server_id_list.append(s[0])
                            # 去重下列表,万一有重复的呢
                            set_server_id_list = set(server_id_list)
                        else:
                            set_server_id_list = []
                        count = session.query(Server).filter(Server.id.in_(set_server_id_list)).filter(Server.team_id).count()
                        server_info = session.query(Server).filter(Server.id.in_(set_server_id_list)).filter(Server.team_id).order_by(Server.id).all()
                else:
                    ## 正常分页搜索
                    # TODO 超级管理员查询所有
                    if self.is_superuser == 0:
                        if key and value:
                            count = session.query(Server).filter_by(**{key: value}).count()
                            server_info = session.query(Server).filter_by(**{key: value}).order_by(Server.id).offset(
                                limit_start).limit(int(limit))
                        else:
                            count = session.query(Server).count()
                            server_info = session.query(Server).order_by(Server.id).offset(limit_start).limit(int(limit))
                    elif self.is_superuser == 10:
                        if key and value:
                            count = session.query(Server).filter(Server.team_id == team_id).filter_by(**{key: value}).count()
                            server_info = session.query(Server).filter(Server.team_id == team_id).filter_by(**{key: value}).order_by(Server.id).offset(
                                limit_start).limit(int(limit))
                        else:
                            count = session.query(Server).filter(Server.team_id == team_id).count()
                            server_info = session.query(Server).filter(Server.team_id == team_id).order_by(Server.id).offset(limit_start).limit(int(limit))
                    else:
                        # TODO 普通用户只给有权限的主机,根据用户查Tagid, 根据Tagid查询出来关联的ServerID，根据ServerID返回主机详情
                        server_id_list = []
                        with DBContext('r') as session:
                            # 子查询查出来server_id
                            the_servers = session.query(ServerTag.server_id).filter(ServerTag.tag_id.in_(
                                session.query(Tag.id).filter(Tag.team_id == team_id).filter(func.find_in_set(uid,Tag.users))))
                            for s in the_servers:
                                server_id_list.append(s[0])
                            # 去重下列表,万一有重复的呢
                            set_server_id_list = set(server_id_list)
                        if key and value:
                            # 根据Keyvalue获取
                            count = session.query(Server).filter(Server.team_id == team_id).filter(Server.id.in_(set_server_id_list)).filter(Server.team_id == team_id).filter_by(
                                **{key: value}).count()
                            server_info = session.query(Server).filter(Server.team_id == team_id).filter(Server.id.in_(set_server_id_list)).filter_by(
                                **{key: value}).order_by(Server.id).offset(
                                limit_start).limit(int(limit))
                        else:
                            # 获取主机详情
                            count = session.query(Server).filter(Server.team_id == team_id).filter(Server.id.in_(set_server_id_list)).count()
                            server_info = session.query(Server).filter(Server.team_id == team_id).filter(Server.id.in_(set_server_id_list)).offset(
                                limit_start).limit(int(limit))

                for msg in server_info:
                    tag_list = []
                    data_dict = model_to_dict(msg)
                    server_tags = session.query(Tag.tag_name).outerjoin(ServerTag, Tag.id == ServerTag.tag_id).filter(
                        ServerTag.server_id == data_dict['id']).all()
                    for t in server_tags:
                        tag_list.append(t[0])
                    data_dict['create_time'] = str(data_dict['create_time'])
                    data_dict['update_time'] = str(data_dict['update_time'])
                    data_dict['tag_list'] = tag_list

                    instance_state = ""
                    try:
                        # 查询server_detail
                        server_detail = session.query(ServerDetail.instance_state).outerjoin(Server,
                                                                                             Server.ip == ServerDetail.ip).filter(
                            Server.id == data_dict['id']).first()
                        instance_state = server_detail[0]
                    except:
                        instance_state = 'none'
                    data_dict['instance_state'] = instance_state
                    server_list.append(data_dict)
        except Exception as e:
            error_info = {'error': str(e)}
        # 添加log
        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = {'key': key, 'value': value, 'page_size': page_size, 'limit': limit}
        code_info = '获取主机列表'
        func_info = 'ServerHandler'
        result_info = {'data': server_list}
        method_info = 'GET'
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info, method_info)
        self.write(dict(code=0, msg='获取成功', count=count, data=server_list))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        nickname = self.get_current_nickname()
        hostname = data.get('hostname', None)
        ip = data.get('ip', None)
        port = data.get('port', 22)
        public_ip = data.get('public_ip', None)
        idc = data.get('idc', None)
        admin_user = data.get('admin_user', None)
        region = data.get('region', None)
        state = data.get('state', 'new')
        tag_list = data.get('tag_list', [])
        detail = data.get('detail', None)
        team_id = int(self.get_secure_cookie("teams"))
        # 添加log
        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = data
        code_info = '添加主机'
        func_info = 'ServerHandler'
        result_info = []
        method_info = 'POST'
        error = []


        if not hostname or not ip or not port:
            error_info = "关键参数不能为空"
            loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,method_info)
            return self.write(dict(code=-1, msg='关键参数不能为空'))

        if not admin_user:
            error_info = "管理用户不能为空"
            loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                               method_info)
            return self.write(dict(code=-1, msg='管理用户不能为空'))

        if not check_ip(ip):
            error_info = "IP格式不正确"
            loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                               method_info)
            return self.write(dict(code=-1, msg="IP格式不正确"))

        if not type(port) is int and int(port) >= 65535:
            error_info = "端口格式不正确"
            loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                               method_info)
            return self.write(dict(code=-1, msg="端口格式不正确"))

        with DBContext('r') as session:
            exist_id = session.query(Server.id).filter(Server.hostname == hostname).first()
            exist_ip = session.query(Server.id).filter(Server.ip == ip).first()
        if exist_id or exist_ip:
            return self.write(dict(code=-2, msg='不要重复记录'))
        try:
            with DBContext('w', None, True) as session:
                new_server = Server(hostname=hostname, ip=ip, public_ip=public_ip, port=int(port), idc=idc,
                                    admin_user=admin_user, region=region, state=state, detail=detail, team_id=team_id)
                session.add(new_server)

                all_tags = session.query(Tag.id).filter(Tag.tag_name.in_(tag_list)).order_by(Tag.id).all()
                # print('all_tags', all_tags)
                if all_tags:
                    for tag_id in all_tags:
                        session.add(ServerTag(server_id=new_server.id, tag_id=tag_id[0]))
        except Exception as e:
            error.append(str(e))

        # 记录,记录错误也不要影响用户正常添加
        try:
            with DBContext('w', None, True) as session:

                new_record = AssetOperationalAudit(username=nickname, request_object='主机', request_host=ip,
                                                   request_method='新增', modify_data=data, team_id=team_id)
                session.add(new_record)
        except Exception as err:
            error.append(str(err))
            ins_log.read_log('error', 'operational_audit error:{err}'.format(err=err))

        error_info = error
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                           method_info)
        return self.write(dict(code=0, msg='添加成功'))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        nickname = self.get_current_nickname()
        server_id = data.get('id', None)
        hostname = data.get('hostname', None)
        ip = data.get('ip', None)
        public_ip = data.get('public_ip', None)
        port = data.get('port', None)
        idc = data.get('idc', None)
        admin_user = data.get('admin_user', None)
        region = data.get('region', None)
        tag_list = data.get('tag_list', [])
        detail = data.get('detail', None)

        # 添加log
        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = data
        code_info = '编辑主机'
        func_info = 'ServerHandler'
        result_info = []
        method_info = 'PUT'
        error = []

        if not hostname or not ip or not port:
            error_info = "关键参数不能为空"
            loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                               method_info)
            return self.write(dict(code=-1, msg='关键参数不能为空'))

        if not admin_user:
            error_info = "管理用户不能为空"
            loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                               method_info)
            return self.write(dict(code=-1, msg='管理用户不能为空'))

        if not check_ip(ip):
            error_info = "IP格式不正确"
            loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                               method_info)
            return self.write(dict(code=-1, msg="IP格式不正确"))

        if not type(port) is int and int(port) >= 65535:
            error_info = "端口格式不正确"
            loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                               method_info)
            return self.write(dict(code=-1, msg="端口格式不正确"))
        try:
            with DBContext('w', None, True) as session:
                exist_hostname = session.query(Server.hostname).filter(Server.id == server_id).first()
                if exist_hostname[0] != hostname:
                    return self.write(dict(code=-2, msg='主机名不能修改'))

                session.query(ServerTag).filter(ServerTag.server_id == server_id).delete(synchronize_session=False)
                all_tags = session.query(Tag.id).filter(Tag.tag_name.in_(tag_list)).order_by(Tag.id).all()
                if all_tags:
                    for tag_id in all_tags:
                        session.add(ServerTag(server_id=server_id, tag_id=tag_id[0]))

                session.query(Server).filter(Server.id == server_id).update({Server.hostname: hostname, Server.ip: ip,
                                                                             Server.port: int(port),
                                                                             Server.public_ip: public_ip,
                                                                             Server.idc: idc,
                                                                             Server.admin_user: admin_user,
                                                                             Server.region: region, Server.detail: detail
                                                                             })  # Server.state: 'new'
        except Exception as e:
            error.append(str(e))
        # 记录操作,不成功直接Pass
        try:
            modify_data = data
            with DBContext('w', None, True) as session:
                data_info = session.query(Server).filter(Server.id == int(server_id)).all()
                for data in data_info:
                    origion_data = model_to_dict(data)
                    origion_data['create_time'] = str(origion_data['create_time'])
                    origion_data['update_time'] = str(origion_data['update_time'])
                    new_record = AssetOperationalAudit(username=nickname, request_object='主机', request_host=ip,
                                                       request_method='更新', original_data=origion_data,
                                                       modify_data=modify_data)
                    session.add(new_record)
        except Exception as err:
            error.append(str(err))
            ins_log.read_log('error', 'operational_audit error:{err}'.format(err=err))
        error_info = error
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                           method_info)
        return self.write(dict(code=0, msg='编辑成功'))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        nickname = self.get_current_nickname()
        server_id = data.get('server_id', None)
        id_list = data.get('id_list', None)
        error = []
        # 添加log
        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = {'server_id': server_id, 'id_list': id_list}
        code_info = '删除主机'
        func_info = 'ServerHandler'
        result_info = ""
        method_info = 'DELETE'
        # 记录操作,不成功直接Pass
        try:
            with DBContext('w', None, True) as session:
                if server_id:
                    data_info = session.query(Server).filter(Server.id == int(server_id)).all()
                    for data in data_info:
                        origion_data = model_to_dict(data)
                        origion_data['create_time'] = str(origion_data['create_time'])
                        origion_data['update_time'] = str(origion_data['update_time'])
                        new_record = AssetOperationalAudit(username=nickname, request_object='主机',
                                                           request_host=origion_data.get('ip'),
                                                           request_method='删除', original_data=origion_data)
                        session.add(new_record)
                elif id_list:
                    for i in id_list:
                        data_info = session.query(Server).filter(Server.id == i).all()
                        for data in data_info:
                            origion_data = model_to_dict(data)
                            origion_data['create_time'] = str(origion_data['create_time'])
                            origion_data['update_time'] = str(origion_data['update_time'])
                            new_record = AssetOperationalAudit(username=nickname, request_object='主机',
                                                               request_host=origion_data.get('ip'),
                                                               request_method='删除', original_data=origion_data)
                            session.add(new_record)
        except Exception as err:
            error.append(err)
            ins_log.read_log('error', 'operational_audit error:{err}'.format(err=err))
        try:
            with DBContext('w', None, True) as session:
                if server_id:
                    server_info = session.query(Server).filter(Server.id == int(server_id)).first()
                    session.query(ServerDetail).filter(ServerDetail.ip == server_info.ip).delete(synchronize_session=False)
                    session.query(Server).filter(Server.id == int(server_id)).delete(synchronize_session=False)
                    session.query(ServerTag).filter(ServerTag.server_id == int(server_id)).delete(synchronize_session=False)


                elif id_list:
                    for i in id_list:
                        server_info = session.query(Server).filter(Server.id == i).first()
                        session.query(ServerDetail).filter(ServerDetail.ip == server_info.ip).delete(
                            synchronize_session=False)
                        session.query(Server).filter(Server.id == i).delete(synchronize_session=False)
                        session.query(ServerTag).filter(ServerTag.server_id == i).delete(synchronize_session=False)
                else:
                    error.append('关键参数不能为空')
                    error_info = error
                    loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                                       method_info)
                    return self.write(dict(code=1, msg='关键参数不能为空'))
        except Exception as e:
            error.append(str(e))
        error_info = error
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                           method_info)
        return self.write(dict(code=0, msg='删除成功'))


class ServerDetailHandler(BaseHandler):
    def get(self, *args, **kwargs):
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=10, strip=True)
        limit_start = (int(page_size) - 1) * int(limit)
        server_detail_list = []
        error_info = []
        # 添加log
        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = {'key': key, 'value': value, 'page_size': page_size, 'limit': limit}
        code_info = '查看主机详情'
        func_info = 'ServerDetailHandler'

        method_info = 'GET'


        try:
            with DBContext('w', None, True) as session:
                if key and value:
                    count = session.query(ServerDetail).filter_by(**{key: value}).count()
                    server_detail_info = session.query(ServerDetail).filter_by(**{key: value}).order_by(
                        ServerDetail.id)
                    # .offset(limit_start).limit(int(limit))   #这里加上分页的话，有时候有时候在别的页面进行全局搜可能会有点小问题
                else:
                    count = session.query(ServerDetail).count()
                    server_detail_info = session.query(ServerDetail).order_by(ServerDetail.id)
                    # .offset(limit_start).limit(int(limit))   #这里加上分页的话，有时候有时候在别的页面进行全局搜可能会有点小问题

            for data in server_detail_info:
                data_dict = model_to_dict(data)
                data_dict['create_time'] = str(data_dict['create_time'])
                data_dict['update_time'] = str(data_dict['update_time'])
                server_detail_list.append(data_dict)

            if not server_detail_list:
                error_info = {'error': '获取失败'}
                result_info = ''
                loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info,
                                   method_info)
                return self.write(dict(code=-1, msg='获取失败'))
        except Exception as e:
            error_info = {'error': str(e)}
        result_info = {'count': count, 'data': server_detail_list}
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info, method_info)
        return self.write(dict(code=0, msg='获取成功', count=count, data=server_detail_list))


class TreeHandler(BaseHandler):
    def get(self, *args, **kwargs):
        nickname = self.get_current_nickname()
        _tree = [{
            "expand": True,
            "title": 'root',
            "children": [
            ]
        }]
        team_id = int(self.get_secure_cookie("teams"))
        user_id = int(self.get_secure_cookie("user_id"))
        with DBContext('r', None, True) as session:
            if self.is_superuser == 0:
                # TODO 超管看所有Tag Tree
                db_tags = session.query(Tag).order_by(Tag.id).all()
            elif self.is_superuser == 10:
                db_tags = session.query(Tag).filter(Tag.team_id == team_id).order_by(Tag.id).all()
            else:
                # TODO 普通用户看有权限的TAG TreeTag.users.like('%{}%'.format(nickname))
                db_tags = session.query(Tag).filter(Tag.team_id == team_id).filter(func.find_in_set(user_id, Tag.users)).order_by(Tag.id).all()
            for msg in db_tags:
                server_dict = {}
                data_dict = model_to_dict(msg)
                server_tags = session.query(ServerTag.id).outerjoin(Server, Server.id == ServerTag.server_id
                                                                    ).filter(ServerTag.tag_id == msg.id).all()
                server_dict['the_len'] = len(server_tags)
                server_dict['title'] = data_dict['tag_name'] + ' ({})'.format(len(server_tags))
                # print(server_dict['title'])
                server_dict['tag_name'] = data_dict['tag_name']
                # print(server_dict['tag_name'])
                server_dict['node'] = 'root'
                _tree[0]["children"].append(server_dict)

        self.write(dict(code=0, msg='获取成功', data=_tree))


class CloudTree(BaseHandler):
    def get(self, *args, **kwargs):
        nickname = self.get_current_nickname()
        _tree = [{
            "expand": True,
            "title": '云厂商',
            "children": [
            ]
        }]

        with DBContext('r', None, True) as session:
            # if self.is_superuser:
            #     # TODO 超管看所有Tag Tree
            db_tags = session.query(Server).group_by(Server.account).order_by(Server.id.asc()).all()
            # else:
            #     # TODO 普通用户看有权限的TAG Tree
            #     db_tags = session.query(Server).order_by(Server.id).filter(Tag.users.like('%{}%'.format(nickname)))
            for msg in db_tags:
                server_dict = {}
                data_dict = model_to_dict(msg)
                server_dict['title'] = data_dict['account']
                _tree[0]["children"].append(server_dict)

        self.write(dict(code=0, msg='获取成功', data=_tree))


class GetAlyList(BaseHandler):
    """
    获取阿里云实例列表
    """
    def get(self, *args, **kwargs):
        from aliyunsdkcore.client import AcsClient
        from aliyunsdkcore.acs_exception.exceptions import ClientException
        from aliyunsdkcore.acs_exception.exceptions import ServerException
        from aliyunsdkecs.request.v20140526.DescribeInstancesRequest import DescribeInstancesRequest
        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)
        tag = self.get_argument('tag', default="", strip=True)

        # 添加log
        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = {'start_time': start_time, 'end_time': end_time, 'tag': tag}
        code_info = '查看阿里云资产信息'
        func_info = 'GetAlyList'
        method_info = 'GET'
        error_info = []
        try:
            with DBContext('r', None, True) as session:
                if tag:
                    tag_info = session.query(Tag).filter(Tag.tag_name == tag).first()
                    list = session.query(Server).filter(Server.account == "阿里云").outerjoin(ServerTag, Server.id == ServerTag.server_id).filter(ServerTag.tag_id==tag_info.id).order_by(Server.id.desc()).all()
                else:
                    list = session.query(Server).filter(Server.account == "阿里云").order_by(Server.id.desc()).group_by(Server.c_id).all()
                array_all = []
                if list:
                    for msg in list:
                        array = []
                        data_dict = model_to_dict(msg)
                        config_list = session.query(AssetConfigs).filter(AssetConfigs.id == data_dict['c_id']).first()
                        server = []
                        access_key = mc.my_decrypt(config_list.access_key)
                        # ecs基本信息
                        client = AcsClient(config_list.access_id, access_key, config_list.region)
                        request = DescribeInstancesRequest()

                        request.set_PageNumber(1)
                        request.set_PageSize(100)

                        response = client.do_action_with_exception(request)
                        response_data = json.loads(str(response, encoding="utf8"))
                        count = response_data['TotalCount']

                        page_size = 100
                        page_number = 1
                        mod = count % page_size
                        if mod:
                            total_page_number = int(count / page_size) + 1
                        else:
                            total_page_number = int(count / page_size)
                        for cur_page_number in range(1, total_page_number + 1):
                            page_number = cur_page_number

                            client = AcsClient(config_list.access_id, access_key, config_list.region)
                            request = DescribeInstancesRequest()

                            request.set_PageNumber(page_number)
                            request.set_PageSize(page_size)

                            response = client.do_action_with_exception(request)
                            response_data = json.loads(str(response, encoding="utf8"))

                            try:
                                ecs = response_data['Instances']['Instance']
                            except (KeyError, TypeError):
                                ins_log.read_log('error', '可能是因为SecretID/SecretKey配置错误，没法拿到配置，请检查下配置')
                                return False
                            # ecs = get_ecs_detail(config_list.access_id, access_key, config_list.region)
                            if ecs:
                                for j in ecs:
                                    list = {}
                                    id = j.get('InstanceId')
                                    host_name = j.get('HostName')
                                    cpu = j.get('Cpu')
                                    mem = j.get('Memory')
                                    zone = j.get('ZoneId')
                                    try:
                                        if j.get('Tags'):
                                            tag = j.get('Tags')
                                            try:
                                                tag = tag['Tag']
                                                rep = str(tag)
                                                tag = rep.replace(",", "，",1);
                                            except:
                                                tag = ""
                                        else:
                                            tag = ""
                                    except:
                                        tag = ""
                                    try:
                                        res = j.get('ResourceGroupId')
                                    except:
                                        res = ""
                                    try:
                                        # VPC里面内网IP
                                        ip = j['VpcAttributes']['PrivateIpAddress']['IpAddress'][0]
                                    except (KeyError, IndexError):
                                        # 非VPC里面获取内网IP
                                        ip = j['InnerIpAddress']['IpAddress'][0]
                                    # ip = j['ip']

                                    list['id'] = id
                                    list['host_name'] = host_name
                                    list['cpu'] = cpu
                                    list['mem'] = mem
                                    list['zone'] = zone
                                    list['tag'] = tag
                                    list['res'] = res
                                    list['ip'] = ip

                                    list['cpuavg'] = ""
                                    list['cpumax'] = ""

                                    list['iopsavgr'] = ""
                                    list['iopsmaxr'] = ""
                                    list['iopsavgw'] = ""
                                    list['iopsmaxw'] = ""

                                    list['intinavg'] = ""
                                    list['intinmax'] = ""
                                    list['intoutavg'] = ""
                                    list['intoutmax'] = ""

                                    list['ppsinavg'] = ""
                                    list['ppsinmax'] = ""
                                    list['ppsoutavg'] = ""
                                    list['ppsoutmax'] = ""

                                    list['memoryavg'] = ""
                                    list['memorymax'] = ""
                                    list['sysdiskavg'] = ""
                                    list['sysdiskmax'] = ""
                                    list['datadiskavg'] = ""
                                    list['datadiskmax'] = ""

                                    list['disk'] = ""
                                    list['uid'] = ""

                                    list['a_id'] = config_list.access_id
                                    list['a_key'] = access_key
                                    list['region'] = config_list.region
                                    server.append(list)
                            array.append(server)
                        array_all.append(array)

                new = []
                for i in array_all:
                    if i:
                        for j in i:
                            if j:
                                for k in j:
                                    new.append(k)
        except Exception as e:
            error_info.append(str(e))
            new = []
        result_info = {'data': new, 'count': len(new)}
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info, method_info)
        self.write(dict(code=0, msg='获取成功', data=new, count=len(new), start_time=start_time, end_time=end_time))


class GetCpuInfo(BaseHandler):
    """
    获取ecs的cpu使用率
    """
    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year)+"-"+str(month)+"-01 00:00:00"
        detail_end = str(year)+"-"+str(month)+"-"+str(day)+" 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        # start_time = '2020-07-01 00:00:00'
        # end_time = '2020-07-31 23:59:59'
        # array = []
        if id:
            try:
                data = get_monitor(a_id, a_key, region, "CPUUtilization", start_time, end_time, id)
                cpu = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    cpu_max = max(max_arr)
                else:
                    cpu_max = 0
                if count == 0:
                    average = 0
                else:
                    average = count / length
                cpu['CPUMAX'] = cpu_max
                cpu['CPUAVG'] = format(float(Decimal(average)), '.2f')
            except:
                cpu = {}
        else:
            cpu = {}
        # array.append(cpu)
        self.write(dict(code=0, msg='获取成功', data=cpu, index=index))


class AlyIopsRead(BaseHandler):
    """
    获取ecs的IopsRead
    """
    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "DiskReadIOPS", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = max(max_arr)
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = count / length
                info['IOPSMAXR'] = format(float(Decimal(max_info)), '.2f')
                info['IOPSAVGR'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyIopsWrite(BaseHandler):
    """
    获取ecs的IopsWrite
    """

    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "DiskWriteIOPS", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = max(max_arr)
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = count / length
                info['IOPSMAXW'] = format(float(Decimal(max_info)), '.2f')
                info['IOPSAVGW'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyIntin(BaseHandler):
    """
    获取ecs的流量入
    """

    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "IntranetIn", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = float(max(max_arr))/1024/60
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = (count / length)/1024/60
                info['INTINMAX'] = format(float(Decimal(max_info)), '.2f')
                info['INTINAVG'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyIntout(BaseHandler):
    """
    获取ecs的流量出
    """

    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "IntranetOut", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = float(max(max_arr))/1024/60
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = (count / length)/1024/60
                info['INTOUTMAX'] = format(float(Decimal(max_info)), '.2f')
                info['INTOUTAVG'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyPpsin(BaseHandler):
    """
    获取ecs的pps入
    """

    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "networkin_packages", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = max(max_arr)
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = count / length
                info['PPSINMAX'] = format(float(Decimal(max_info)), '.2f')
                info['PPSINAVG'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyPpsout(BaseHandler):
    """
    获取ecs的pps出
    """

    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "networkout_packages", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = max(max_arr)
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = count / length
                info['PPSOUTMAX'] = format(float(Decimal(max_info)), '.2f')
                info['PPSOUTAVG'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyMemory(BaseHandler):
    """
    获取ecs的内存使用率
    """

    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "memory_usedutilization", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = max(max_arr)
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = count / length
                info['MEMORYMAX'] = format(float(Decimal(max_info)), '.2f')
                info['MEMORYAVG'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlySysDisk(BaseHandler):
    """
    获取ecs的系统盘使用率
    """

    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "diskusage_utilization", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = max(max_arr)
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = count / length
                info['SYSDISKMAX'] = format(float(Decimal(max_info)), '.2f')
                info['SYSDISKAVG'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyDataDisk(BaseHandler):
    """
    获取ecs的数据盘使用率
    """

    def get(self, *args, **kwargs):
        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        day = datetime.datetime.now().day
        detail_start = str(year) + "-" + str(month) + "-01 00:00:00"
        detail_end = str(year) + "-" + str(month) + "-" + str(day) + " 23:59:59"
        start_time = self.get_argument('start_time', default=detail_start, strip=True)
        end_time = self.get_argument('end_time', default=detail_end, strip=True)

        if id:
            try:
                data = get_monitor(a_id, a_key, region, "fs_inodeutilization", start_time, end_time, id)
                info = {}
                res = json.loads(data)
                length = len(res)
                count = 0
                max_arr = []
                if res:
                    for j in res:
                        max_arr.append(j['Maximum'])
                        count += float(j['Average'])
                if max_arr:
                    max_info = max(max_arr)
                else:
                    max_info = 0
                if count == 0:
                    average = 0
                else:
                    average = count / length
                info['DATADISKMAX'] = format(float(Decimal(max_info)), '.2f')
                info['DATADISKAVG'] = format(float(Decimal(average)), '.2f')
            except:
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyDisk(BaseHandler):
    """
    获取ecs的系统盘容量
    """

    def get(self, *args, **kwargs):
        from aliyunsdkcore.client import AcsClient
        from aliyunsdkcore.acs_exception.exceptions import ClientException
        from aliyunsdkcore.acs_exception.exceptions import ServerException
        from aliyunsdkecs.request.v20140526.DescribeDisksRequest import DescribeDisksRequest

        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)
        sys_disk = 0
        if id:
            try:
                page_size = 100
                page_number = 1

                client = AcsClient(a_id, a_key, region)
                request = DescribeDisksRequest()
                request.set_accept_format('json')
                request.set_DiskType("system")
                request.set_InstanceId(id)
                request.set_PageNumber(page_number)
                request.set_PageSize(page_size)
                response = client.do_action_with_exception(request)
                res = json.loads(str(response, encoding="utf8"))
                count = res['TotalCount']

                mod = count % page_size
                if mod:
                    total_page_number = int(count / page_size) + 1
                else:
                    total_page_number = int(count / page_size)
                for cur_page_number in range(1, total_page_number + 1):
                    page_number = cur_page_number
                    client = AcsClient(a_id, a_key, region)
                    request = DescribeDisksRequest()
                    request.set_accept_format('json')
                    request.set_DiskType("system")
                    request.set_InstanceId(id)
                    request.set_PageNumber(page_number)
                    request.set_PageSize(page_size)
                    response = client.do_action_with_exception(request)
                    res = json.loads(str(response, encoding="utf8"))

                    if res['Disks']['Disk']:
                        size = res['Disks']['Disk'][0]['Size']
                    else:
                        size = 0
                    res_size = size*1024
                    sys_disk += res_size
                info = {"disk": sys_disk}
            except Exception as e:
                ins_log.read_log('info', '报错信息：++++++++++{}'.format(e))
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class AlyUid(BaseHandler):
    """
    获取ecs的uid
    """

    def get(self, *args, **kwargs):
        from aliyunsdkcore.client import AcsClient
        from aliyunsdkcore.acs_exception.exceptions import ClientException
        from aliyunsdkcore.acs_exception.exceptions import ServerException
        from aliyunsdkbssopenapi.request.v20171214.QueryBillOverviewRequest import QueryBillOverviewRequest

        # 实例id
        id = self.get_argument('id', default=0, strip=True)
        a_id = self.get_argument('a_id', default=None, strip=True)
        a_key = self.get_argument('a_key', default=None, strip=True)
        region = self.get_argument('region', default=None, strip=True)
        index = self.get_argument('index', default=0, strip=True)

        if id:
            try:
                client = AcsClient(a_id, a_key, region)
                request = QueryBillOverviewRequest()
                request.set_accept_format('json')

                request.set_BillingCycle("2020-11")

                response = client.do_action_with_exception(request)
                res = json.loads(str(response, encoding="utf8"))
                uid = ""
                if res['Code'] == "Success":
                    uid = res['Data']['AccountID']
                info = {"uid": uid}
            except Exception as e:
                ins_log.read_log('info', '报错信息：++++++++++{}'.format(e))
                info = {}
        else:
            info = {}

        self.write(dict(code=0, msg='获取成功', data=info, index=index))


class GetConfiginfo(BaseHandler):
    """
    获取资产的云厂商类型
    """
    def get(self, *args, **kwargs):
        res = '无'
        id = self.get_argument('id', default=0, strip=True)
        with DBContext('r', None, True) as session:
            info = session.query(AssetConfigs).filter(AssetConfigs.id == id).first()
            if info:
                res = info.account
        self.write(dict(code=0, msg='获取成功', data=res))


class GetBill(BaseHandler):
    """
    获取月总计账单
    """
    def get(self, *args, **kwargs):
        # 获取参数
        # data = json.loads(self.request.body.decode("utf-8"))

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month

        year_data = self.get_argument('year', default=year, strip=True)
        month_data = self.get_argument('month', default=month, strip=True)


        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = {'year_data': year_data, 'month_data': month_data}
        code_info = '查看成本信息'
        func_info = 'GetAlyList'
        method_info = 'GET'
        error = []

        server_dict = []
        machine = 0
        cdn = 0
        oss = 0
        try:
            with DBContext('r', None, True) as session:
                al_db = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.idc == '阿里云').all()
                qq_db = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.idc == '腾讯云').all()
                hw_db = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.idc == '华为云').all()
                if not al_db:
                    aliyun(year_data, month_data)
                if not qq_db:
                    str_p = str(year_data)+'-'+str(month_data)
                    t =  datetime.datetime.strptime(str_p, '%Y-%m')

                    month = t.month
                    if month == 12:
                        month = 0
                    future_mouth_first = datetime.datetime(t.year, month + 1, 1, 23, 59, 59)
                    start_time = datetime.datetime(t.year, month, 1, 00, 00, 00)
                    # 当月最后一天最后一秒时间
                    end_time = future_mouth_first - datetime.timedelta(days=1)

                    qcloud(year_data, month_data)
                if not hw_db:
                    if int(month_data) < 10:
                        m_data = '0'+str(month_data)
                    else:
                        m_data = month_data
                    huaweicloud(year_data, m_data)
        except Exception as e:
            error.append(str(e))
        try:
            with DBContext('r', None, True) as session:
                db_cost = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data).all()
                for msg in db_cost:
                    data_dict = model_to_dict(msg)
                    machine += Decimal(data_dict['machine'])
                    cdn += Decimal(data_dict['cdn'])
                    oss += Decimal(data_dict['oss'])
                all = float(machine + cdn + oss)
                server_dict.append({"machine": float(machine), "cdn": float(cdn), "oss": float(oss), "all": float(all)})
        except Exception as e:
            error.append(str(e))

        result_info = {'data': server_dict}
        error_info = error
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info, method_info)
        self.write(dict(code=0, msg='获取成功', data=server_dict))


class GetPostpay(BaseHandler):
    """
    获取月后付费账单
    """
    def get(self, *args, **kwargs):

        year = datetime.datetime.now().year
        month = datetime.datetime.now().month

        year_data = int(self.get_argument('year', default=year, strip=True))
        month_data = int(self.get_argument('month', default=month, strip=True))

        now_time = datetime.datetime.now()

        # month = now_time.month
        # today = datetime.datetime.today()
        days_num = calendar.monthrange(year_data, month_data)[1]


        server_dict = []
        all = 0
        # 昨日时间
        today = datetime.date.today()
        oneday = datetime.timedelta(days=1)
        yesterday = today - oneday
        today_info = 0.00
        yesterday_info = 0.00
        # 今日支出
        with DBContext('r', None, True) as session:
            today_count = session.query(func.sum(AssetPostpay.all)).filter(AssetPostpay.year == year,AssetPostpay.month == month,AssetPostpay.day == now_time.day).scalar()
            yesterday_count = session.query(func.sum(AssetPostpay.all)).filter(AssetPostpay.year == yesterday.year,AssetPostpay.month == yesterday.month,AssetPostpay.day == yesterday.day).scalar()
            if today_count:
                today_info = today_count
            if yesterday_count:
                yesterday_info = yesterday_count
        for i in range(int(days_num)):
            info = {}
            date = str(year_data) + '-' + str(month_data) + '-' + str(i + 1)
            start = time.strptime(date, "%Y-%m-%d")
            # 开始和结束时间戳
            start_tamp = int(time.mktime(start))
            end_tamp = start_tamp + 86399
            with DBContext('r', None, True) as session:
                # 查询表内容
                db_info = session.query(func.sum(AssetPostpay.all)).filter(AssetPostpay.time >= start_tamp,
                                                                       AssetPostpay.time <= end_tamp).scalar()
            if db_info:
                count = db_info
            else:
                count = 0.00
            info['date'] = str(date) + '日支出'
            info['title'] = str(date)
            info['count'] = float(count)
            all += float(count)
            server_dict.append(info)

        self.write(dict(code=0, msg='获取成功', data=server_dict,all=all,today=today_info,yesterday=yesterday_info))


class GetAlypay(BaseHandler):
    """
    获取月阿里云总计账单
    """
    def get(self, *args, **kwargs):
        year = datetime.datetime.now().year
        month = datetime.datetime.now().month

        year_data = self.get_argument('year', default=year, strip=True)
        month_data = self.get_argument('month', default=month, strip=True)
        id = int(self.get_argument('id', default=0, strip=True))

        server_dict = []
        machine = 0
        cdn = 0
        oss = 0
        with DBContext('r', None, True) as session:
            db = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.idc == '阿里云').all()
            if not db:
                if int(month_data) < 10:
                    m_data = '0'+str(month_data)
                else:
                    m_data = month_data
                aliyun(year_data, m_data)

        with DBContext('r', None, True) as session:
            if id==0:
                db_cost = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.idc == '阿里云').all()
            else:
                db_cost = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.idc == '阿里云', AssetCost.c_id == id).all()
            for msg in db_cost:
                arr = {}
                data_dict = model_to_dict(msg)
                machine += Decimal(data_dict['machine'])
                cdn += Decimal(data_dict['cdn'])
                oss += Decimal(data_dict['oss'])
                # server_dict.append(arr)
            all = float(machine + cdn + oss)
            server_dict.append({"machine": float(machine), "cdn": float(cdn), "oss": float(oss), "all": float(all)})
        self.write(dict(code=0, msg='获取成功', data=server_dict))


class GetQqpay(BaseHandler):
    """
    获取月腾讯云总计账单
    """
    def get(self, *args, **kwargs):
        year = datetime.datetime.now().year
        month = datetime.datetime.now().month

        year_data = self.get_argument('year', default=year, strip=True)
        month_data = self.get_argument('month', default=month, strip=True)

        id = int(self.get_argument('id', default=0, strip=True))

        server_dict = []
        machine = 0
        cdn = 0
        oss = 0
        with DBContext('r', None, True) as session:
            db = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.idc == '腾讯云').all()
            if not db:
                str_p = str(year_data) + '-' + str(month_data)
                t = datetime.datetime.strptime(str_p, '%Y-%m')

                month = t.month


                qcloud(year_data, month_data)
        with DBContext('r', None, True) as session:
            if id == 0:
                db_cost = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data,
                                                          AssetCost.idc == '腾讯云').all()
            else:
                db_cost = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data,
                                                          AssetCost.idc == '腾讯云', AssetCost.c_id == id).all()
            for msg in db_cost:
                data_dict = model_to_dict(msg)
                machine += Decimal(data_dict['machine'])
                cdn += Decimal(data_dict['cdn'])
                oss += Decimal(data_dict['oss'])
            all = float(machine + cdn + oss)
            server_dict.append({"machine": float(machine), "cdn": float(cdn), "oss": float(oss), "all": float(all)})
        self.write(dict(code=0, msg='获取成功', data=server_dict))


class GetHwqpay(BaseHandler):
    """
    获取月华为云总计账单
    """
    def get(self, *args, **kwargs):
        year = datetime.datetime.now().year
        month = datetime.datetime.now().month

        year_data = self.get_argument('year', default=year, strip=True)
        month_data = self.get_argument('month', default=month, strip=True)
        id = int(self.get_argument('id', default=0, strip=True))

        server_dict = []
        machine = 0
        cdn = 0
        oss = 0
        with DBContext('r', None, True) as session:
            db = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.idc == '华为云').all()
            if not db:
                if int(month_data)<10:
                    m_data = '0'+str(month_data)
                else:
                    m_data = month_data
                huaweicloud(year_data, m_data)
        with DBContext('r', None, True) as session:
            if id == 0:
                db_cost = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data,
                                                          AssetCost.idc == '华为云').all()
            else:
                db_cost = session.query(AssetCost).filter(AssetCost.year == year_data, AssetCost.month == month_data,
                                                          AssetCost.idc == '华为云', AssetCost.c_id == id).all()
            for msg in db_cost:
                data_dict = model_to_dict(msg)
                machine += Decimal(data_dict['machine'])
                cdn += Decimal(data_dict['cdn'])
                oss += Decimal(data_dict['oss'])

            all = float(machine + cdn + oss)
            server_dict.append({"machine": float(machine), "cdn": float(cdn), "oss": float(oss), "all": float(all)})
        self.write(dict(code=0, msg='获取成功', data=server_dict))


class GetIdclist(BaseHandler):
    """
    获取资产列表
    """
    def get(self, *args, **kwargs):
        year = datetime.datetime.now().year
        server_dict = [{"title": "所有", "id": 0}]
        with DBContext('r', None, True) as session:
            db_cost = session.query(AssetConfigs).all()
            for msg in db_cost:
                arr = {}
                data_dict = model_to_dict(msg)
                title = data_dict['name']
                id = data_dict['id']
                arr['title'] = title
                arr['id'] = id
                server_dict.append(arr)
        year_list = []
        for i in range(3):
            list = {}
            num = 2 - i
            title = year - num
            list['title'] = title
            list['id'] = title
            year_list.append(list)
        self.write(dict(code=0, msg='获取成功', data=server_dict, year = year_list))


class GetAlyBill(BaseHandler):
    """
    获取阿里云年度账单
    """
    def get(self, *args, **kwargs):
        # 年
        year = datetime.datetime.now().year
        # 月
        month = datetime.datetime.now().month
        year_data = self.get_argument('year', default=year, strip=True)
        if year_data:
            year_data = self.get_argument('year', default=year, strip=True)
        else:
            year_data = year
        month_data = self.get_argument('month', default=month, strip=True)
        # 资产id
        id = int(self.get_argument('id', default=0, strip=True))
        # 汇率
        u_exchange = 1
        j_exchange = 1
        with DBContext('r', None, True) as session:
            u_info = session.query(AssetExchange).filter(AssetExchange.code == 'USD').first()
            j_info = session.query(AssetExchange).filter(AssetExchange.code == 'JPY').first()
            if u_info:
                u_exchange = u_info.exchange
            if j_info:
                j_exchange = j_info.exchange
        month_list = []
        y_list = []
        # x轴
        if int(month_data) < 10:
            m_d = '0' + str(month_data)
        else:
            m_d = month_data
        x_data = str(year_data) + '-' + str(m_d)
        month_list.append(x_data)
        list = []
        p_list = []
        r_list = []
        s_list = []
        i_list = []
        # 判断是否存在数据，不存在拉取
        with DBContext('r', None, True) as session:
            if id == 0:
                cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data).all()
            else:
                cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data, AssetCost.c_id == id).all()
            if not cost:
                if int(month_data) < 10:
                    m_data = '0'+str(month_data)
                else:
                    m_data = month_data
                aliyun(year_data, m_data)

        with DBContext('r', None, True) as session:
            if id == 0:
                cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data).all()
            else:
                cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data, AssetCost.c_id == id).all()
            try:
                for item in cost:
                    try:
                        data = item.json
                        data.sort(key=itemgetter('ProductName'))
                        info_dic = {}
                        # 原价
                        p_dic = {}
                        # 抹零优惠
                        r_dic = {}
                        # 类型
                        s_dic = {}
                        # 优惠金额
                        i_dic = {}
                        for d in data:
                            if d.get('PretaxAmount') > 0:
                                y_list.append(d.get('ProductName'))
                            Currency = d.get('Currency')
                            exchange = 1
                            if Currency == 'USD':
                                exchange = float(u_exchange)
                            if Currency == 'JPY':
                                exchange = float(j_exchange)
                            if d.get('ProductName') not in info_dic:
                                info_dic[d.get('ProductName')] = (d.get('PretaxAmount') * exchange)

                                p_dic[d.get('ProductName')] = (d.get('PretaxGrossAmount') * exchange)
                                r_dic[d.get('ProductName')] = (d.get('RoundDownDiscount') * exchange)
                                s_dic[d.get('ProductName')] = d.get('SubscriptionType')
                                i_dic[d.get('ProductName')] = (d.get('InvoiceDiscount') * exchange)
                            else:
                                info_dic[d.get('ProductName')] += (d.get('PretaxAmount') * exchange)

                                p_dic[d.get('ProductName')] += (d.get('PretaxGrossAmount') * exchange)
                                r_dic[d.get('ProductName')] += (d.get('RoundDownDiscount') * exchange)
                                s_dic[d.get('ProductName')] = d.get('SubscriptionType')
                                i_dic[d.get('ProductName')] += (d.get('InvoiceDiscount') * exchange)
                        new_info = []
                        for n, v in info_dic.items():
                            new_info.append({'name': n, 'value': v})
                        list += new_info

                        p_info = []
                        r_info = []
                        s_info = []
                        i_info = []
                        for n, v in p_dic.items():
                            p_info.append({'name': n, 'value': v})
                        p_list += p_info

                        for n, v in r_dic.items():
                            r_info.append({'name': n, 'value': v})
                        r_list += r_info
                        for n, v in s_dic.items():
                            s_info.append({'name': n, 'value': v})
                        s_list += s_info
                        for n, v in i_dic.items():
                            i_info.append({'name': n, 'value': v})
                        i_list += i_info
                    except:
                        list = []
                        p_list = []
                        r_list = []
                        s_list = []
                        i_list = []
            except Exception as e:
                ins_log.read_log('error', e)
            dic = {}
            for s in list:
                if s.get('name') not in dic:
                    dic[s.get('name')] = s.get('value')
                else:
                    dic[s.get('name')] += s.get('value')
            new = []
            for n, v in dic.items():
                new.append({'name': n, 'value': format(float(Decimal(v)), '.2f')})

            new_list = new
        y = []
        for element in y_list:
            if (element not in y):
                y.append(element)
        info = []
        pro_list = []
        all = 0
        num = 0
        total = []

        p_info = []
        r_info = []
        s_info = []
        i_info = []
        for i in y:
            value = 0
            p_value = 0
            r_value = 0
            i_value = 0
            table = {}
            table['name'] = i
            arr = {}
            p_arr = {}
            r_arr = {}
            s_arr = {}
            i_arr = {}
            arr['name'] = i
            p_arr['name'] = i
            r_arr['name'] = i
            s_arr['name'] = i
            i_arr['name'] = i
            data = 0
            p_data = 0
            r_data = 0
            i_data = 0
            s_data = ""
            for j in new_list:
                if j:
                    try:
                        vs = 0
                        k_value = 0
                        if j['name'] in i:
                            k_value = float(j['value'])
                            vs += float(j['value'])
                        if k_value > 0:
                            data = k_value
                            value += vs
                    except:
                        data = 0
            # 原价
            for p in p_list:
                if p:
                    try:
                        p_vs = 0
                        k_value = 0
                        if p['name'] in i:
                            k_value = float(p['value'])
                            p_vs += float(p['value'])
                        if k_value > 0:
                            p_data = k_value
                            p_value += p_vs
                    except:
                        p_data = 0
            # 抹零优惠
            for r in r_list:
                if r:
                    try:
                        vs = 0
                        k_value = 0
                        if r['name'] in i:
                            k_value = float(r['value'])
                            vs += float(r['value'])
                        if k_value > 0:
                            r_data = k_value
                            r_value += vs
                    except:
                        r_data = 0
            # 优惠价格
            for ii in i_list:
                if ii:
                    try:
                        vs = 0
                        k_value = 0
                        if ii['name'] in i:
                            k_value = float(ii['value'])
                            vs += float(ii['value'])
                        if k_value > 0:
                            i_data = k_value
                            i_value += vs
                    except:
                        i_data = 0
            # 付费类型
            for s in s_list:
                if s:
                    try:
                        k_value = ""
                        if s['name'] in i:
                            k_value = s['value']
                        if k_value:
                            s_data = k_value
                    except:
                        s_data = ""
            num += 1
            all += value
            arr['data'] = data
            p_arr['data'] = p_data
            r_arr['data'] = r_data
            s_arr['data'] = s_data
            i_arr['data'] = i_data
            info.append(arr)
            p_info.append(p_arr)
            r_info.append(r_arr)
            s_info.append(s_arr)
            i_info.append(i_arr)
            total.append(data)
        # 总计
        s = 0
        for num in total:
            s += num
        cost = float(format(float(Decimal(s)), '.2f'))
        # 表格数据
        index = 0
        array = []
        try:
            for i in y:
                arr = {}
                arr['name'] = i
                arr['p_value'] = p_info[index]['data']
                arr['r_value'] = r_info[index]['data']
                type = s_info[index]['data']
                if type == "Subscription":
                    arr['s_value'] = '预付费'
                else:
                    arr['s_value'] = '后付费'
                arr['i_value'] = i_info[index]['data']
                arr['pay'] = info[index]['data']
                if int(month_data) < 10:
                    m_data = '0' + str(month_data)
                else:
                    m_data = month_data
                arr['date'] = str(year_data) + '-' + str(m_data)
                index += 1
                array.append(arr)
        except Exception as e:
            ins_log.read_log('error', e)
        self.write(dict(code=0, msg='获取成功', data=info, year=year_data, month=month_data, all=cost, table=array))


class GetQqBill(BaseHandler):
    """
    获取腾讯云年度账单
    """
    def get(self, *args, **kwargs):
        # 年
        year = datetime.datetime.now().year
        # 月
        month = datetime.datetime.now().month
        year_data = self.get_argument('year', default=year, strip=True)
        if year_data:
            year_data = self.get_argument('year', default=year, strip=True)
        else:
            year_data = year
        month_data = self.get_argument('month', default=month, strip=True)
        # 资产id
        id = int(self.get_argument('id', default=0, strip=True))

        month_list = []
        y_list = []
        # x轴
        if int(month_data) < 10:
            m_d = '0' + str(month_data)
        else:
            m_d = month_data
        x_data = str(year_data) + '-' + str(m_d)
        month_list.append(x_data)
        list = []
        p_list = []
        s_list = []
        i_list = []
        # 判断是否存在数据，不存在拉取
        with DBContext('r', None, True) as session:
            if id == 0:
                cost = session.query(AssetCost).filter(AssetCost.idc == '腾讯云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data).all()
            else:
                cost = session.query(AssetCost).filter(AssetCost.idc == '腾讯云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data, AssetCost.c_id == id).all()
            if not cost:
                qcloud(year_data, month_data)

        with DBContext('r', None, True) as session:
            if id == 0:
                cost = session.query(AssetCost).filter(AssetCost.idc == '腾讯云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data).all()
            else:
                cost = session.query(AssetCost).filter(AssetCost.idc == '腾讯云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data, AssetCost.c_id == id).all()
            try:
                for item in cost:
                    try:
                        data = item.json
                        info_dic = {}
                        # 原价
                        p_dic = {}
                        # 类型
                        s_dic = {}
                        # 优惠金额
                        i_dic = {}
                        for d in data['ResourceSummarySet']:

                            if float(d.get('RealTotalCost')) > 0:
                                y_list.append(d.get('BusinessCodeName'))

                            if d.get('ProductName') not in info_dic:
                                info_dic[d.get('BusinessCodeName')] = d.get('RealTotalCost')
                                p_dic[d.get('BusinessCodeName')] = d.get('TotalCost')
                                s_dic[d.get('BusinessCodeName')] = d.get('ActionTypeName')

                                i_dic[d.get('BusinessCodeName')] = float(d.get('Discount')) * float(d.get('TotalCost'))
                            else:
                                info_dic[d.get('BusinessCodeName')] += float(d.get('RealTotalCost'))
                                p_dic[d.get('BusinessCodeName')] += float(d.get('TotalCost'))
                                s_dic[d.get('BusinessCodeName')] = float(d.get('ActionTypeName'))

                                i_dic[d.get('BusinessCodeName')] += float(d.get('TotalCost'))-(
                                            float((d.get('Discount'))) * float(d.get('TotalCost')))

                        new_info = []
                        for n, v in info_dic.items():
                            new_info.append({'name': n, 'value': v})
                        list += new_info

                        p_info = []
                        s_info = []
                        i_info = []
                        for n, v in p_dic.items():
                            p_info.append({'name': n, 'value': v})
                        p_list += p_info

                        for n, v in s_dic.items():
                            s_info.append({'name': n, 'value': v})
                        s_list += s_info
                        for n, v in i_dic.items():
                            i_info.append({'name': n, 'value': v})
                        i_list += i_info
                    except:
                        list = []
                        p_list = []
                        s_list = []
                        i_list = []
            except Exception as e:
                ins_log.read_log('error', e)
            dic = {}
            for s in list:
                if s.get('name') not in dic:
                    dic[s.get('name')] = s.get('value')
                else:
                    dic[s.get('name')] += s.get('value')
            new = []
            for n, v in dic.items():
                new.append({'name': n, 'value': format(float(Decimal(v)), '.2f')})

            new_list = new
        y = []
        for element in y_list:
            if (element not in y):
                y.append(element)
        info = []
        all = 0
        num = 0
        total = []

        p_info = []
        s_info = []
        i_info = []
        for i in y:
            value = 0
            p_value = 0
            i_value = 0
            table = {}
            table['name'] = i
            arr = {}
            p_arr = {}
            s_arr = {}
            i_arr = {}
            arr['name'] = i
            p_arr['name'] = i
            s_arr['name'] = i
            i_arr['name'] = i
            data = 0
            p_data = 0
            i_data = 0
            s_data = ""
            for j in new_list:
                if j:
                    try:
                        vs = 0
                        k_value = 0
                        if j['name'] in i:
                            k_value = float(j['value'])
                            vs += float(j['value'])
                        if k_value > 0:
                            data = k_value
                            value += vs
                    except:
                        data = 0
            # 原价
            for p in p_list:
                if p:
                    try:
                        p_vs = 0
                        k_value = 0
                        if p['name'] in i:
                            k_value = float(p['value'])
                            p_vs += float(p['value'])
                        if k_value > 0:
                            p_data = k_value
                            p_value += p_vs
                    except:
                        p_data = 0
            # 优惠价格
            for ii in i_list:
                if ii:
                    try:
                        vs = 0
                        k_value = 0
                        if ii['name'] in i:
                            k_value = float(ii['value'])
                            vs += float(ii['value'])
                        if k_value > 0:
                            i_data = k_value
                            i_value += vs
                    except:
                        i_data = 0
            # 类型
            for s in s_list:
                if s:
                    try:
                        k_value = ""
                        if s['name'] in i:
                            k_value = s['value']
                        if k_value:
                            s_data = k_value
                    except:
                        s_data = ""
            num += 1
            all += value
            arr['data'] = data
            p_arr['data'] = p_data
            s_arr['data'] = s_data
            i_arr['data'] = i_data
            info.append(arr)
            p_info.append(p_arr)
            s_info.append(s_arr)
            i_info.append(i_arr)
            total.append(data)
        # 总计
        s = 0
        for num in total:
            s += num
        cost = float(format(float(Decimal(s)), '.2f'))
        # 表格数据
        index = 0
        array = []
        try:
            for i in y:
                arr = {}
                arr['name'] = i
                arr['p_value'] = p_info[index]['data']
                arr['s_value'] = s_info[index]['data']
                arr['i_value'] = i_info[index]['data']
                arr['pay'] = info[index]['data']
                if int(month_data) < 10:
                    m_data = '0' + str(month_data)
                else:
                    m_data = month_data
                arr['date'] = str(year_data) + '-' + str(m_data)
                index += 1
                array.append(arr)
        except Exception as e:
            ins_log.read_log('error', e)
        self.write(dict(code=0, msg='获取成功', data=info, year=year_data, month=month_data, all=cost, table=array))


class GetHwBill(BaseHandler):
    """
    获取华为云年度账单
    """
    def get(self, *args, **kwargs):
        # 年
        year = datetime.datetime.now().year
        # 月
        month = datetime.datetime.now().month
        year_data = self.get_argument('year', default=year, strip=True)
        if year_data:
            year_data = self.get_argument('year', default=year, strip=True)
        else:
            year_data = year
        month_data = self.get_argument('month', default=month, strip=True)
        # 资产id
        id = int(self.get_argument('id', default=0, strip=True))
        # 汇率
        u_exchange = 1
        j_exchange = 1
        with DBContext('r', None, True) as session:
            u_info = session.query(AssetExchange).filter(AssetExchange.code == 'USD').first()
            j_info = session.query(AssetExchange).filter(AssetExchange.code == 'JPY').first()
            if u_info:
                u_exchange = u_info.exchange
            if j_info:
                j_exchange = j_info.exchange
        month_list = []
        y_list = []
        # x轴
        if int(month_data) < 10:
            m_d = '0' + str(month_data)
        else:
            m_d = month_data
        x_data = str(year_data) + '-' + str(m_d)
        month_list.append(x_data)
        list = []
        p_list = []
        s_list = []
        i_list = []
        # 判断是否存在数据，不存在拉取
        with DBContext('r', None, True) as session:
            if id == 0:
                cost = session.query(AssetCost).filter(AssetCost.idc == '华为云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data).all()
            else:
                cost = session.query(AssetCost).filter(AssetCost.idc == '华为云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data, AssetCost.c_id == id).all()
            if not cost:
                if int(month_data) < 10:
                    m_data = '0'+str(month_data)
                else:
                    m_data = month_data
                huaweicloud(year_data, m_data)
        with DBContext('r', None, True) as session:
            if id == 0:
                cost = session.query(AssetCost).filter(AssetCost.idc == '华为云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data).all()
            else:
                cost = session.query(AssetCost).filter(AssetCost.idc == '华为云', AssetCost.year == year_data,
                                                       AssetCost.month == month_data, AssetCost.c_id == id).all()
            try:
                for item in cost:
                    try:
                        data = item.json
                        # 支付金额
                        info_dic = {}
                        # 消费类型
                        p_dic = {}
                        # 支付类型
                        s_dic = {}
                        # 优惠金额
                        i_dic = {}
                        for d in data['bill_sums']:
                            if d.get('consume_amount') > 0:
                                y_list.append(d.get('cloud_service_type_code'))
                            Currency = data.get('currency')
                            # 单位
                            measure = d.get('measure_id')
                            n = 1
                            if measure == 1:
                                n = 1
                            elif measure == 2:
                                n = 10
                            elif measure == 3:
                                n = 100
                            exchange = 1
                            if Currency == 'USD':
                                exchange = float(u_exchange)
                            if Currency == 'JPY':
                                exchange = float(j_exchange)

                            if d.get('cloud_service_type_code') not in info_dic:
                                info_dic[d.get('cloud_service_type_code')] = (d.get('consume_amount') * exchange)
                                p_dic[d.get('cloud_service_type_code')] = (d.get('bill_type') * exchange)
                                s_dic[d.get('cloud_service_type_code')] = d.get('pay_method')
                                i_dic[d.get('cloud_service_type_code')] = (d.get('discount') / n * exchange)
                            else:
                                info_dic[d.get('cloud_service_type_code')] += (d.get('consume_amount') * exchange)
                                p_dic[d.get('cloud_service_type_code')] += (d.get('bill_type') * exchange)
                                s_dic[d.get('cloud_service_type_code')] = d.get('pay_method')
                                i_dic[d.get('cloud_service_type_code')] += (d.get('discount') / n * exchange)

                        new_info = []
                        for n, v in info_dic.items():
                            new_info.append({'name': n, 'value': v})
                        list += new_info

                        p_info = []
                        s_info = []
                        i_info = []
                        for n, v in p_dic.items():
                            p_info.append({'name': n, 'value': v})
                        p_list += p_info
                        for n, v in s_dic.items():
                            s_info.append({'name': n, 'value': v})
                        s_list += s_info
                        for n, v in i_dic.items():
                            i_info.append({'name': n, 'value': v})
                        i_list += i_info
                    except:
                        list = []
                        p_list = []
                        s_list = []
                        i_list = []
            except Exception as e:
                ins_log.read_log('error', e)
            dic = {}
            for s in list:
                if s.get('name') not in dic:
                    dic[s.get('name')] = s.get('value')
                else:
                    dic[s.get('name')] += s.get('value')
            new = []
            for n, v in dic.items():
                new.append({'name': n, 'value': format(float(Decimal(v)), '.2f')})

            new_list = new
        y = []
        for element in y_list:
            if (element not in y):
                y.append(element)
        info = []
        all = 0
        num = 0
        total = []

        p_info = []
        s_info = []
        i_info = []
        for i in y:
            value = 0
            p_value = 0
            i_value = 0
            table = {}
            table['name'] = i
            arr = {}
            p_arr = {}
            s_arr = {}
            i_arr = {}
            arr['name'] = i
            p_arr['name'] = i
            s_arr['name'] = i
            i_arr['name'] = i
            data = 0
            p_data = 0
            i_data = 0
            s_data = ""
            for j in new_list:
                if j:
                    try:
                        vs = 0
                        k_value = 0
                        if j['name'] in i:
                            k_value = float(j['value'])
                            vs += float(j['value'])
                        if k_value > 0:
                            data = k_value
                            value += vs
                    except:
                        data = 0
            for p in p_list:
                if p:
                    try:
                        p_vs = 0
                        k_value = 0
                        if p['name'] in i:
                            k_value = float(p['value'])
                            p_vs += float(p['value'])
                        if k_value > 0:
                            p_data = k_value
                            p_value += p_vs
                    except:
                        p_data = 0
            # 优惠价格
            for ii in i_list:
                if ii:
                    try:
                        vs = 0
                        k_value = 0
                        if ii['name'] in i:
                            k_value = float(ii['value'])
                            vs += float(ii['value'])
                        if k_value > 0:
                            i_data = k_value
                            i_value += vs
                    except:
                        i_data = 0
            # 付费类型
            for s in s_list:
                if s:
                    try:
                        k_value = ""
                        if s['name'] in i:
                            k_value = s['value']
                        if k_value:
                            s_data = k_value
                    except:
                        s_data = ""

            num += 1
            all += value
            arr['data'] = data
            p_arr['data'] = p_data
            s_arr['data'] = s_data
            i_arr['data'] = i_data
            info.append(arr)
            p_info.append(p_arr)
            s_info.append(s_arr)
            i_info.append(i_arr)
            total.append(data)
        # 总计
        s = 0
        for num in total:
            s += num
        cost = float(format(float(Decimal(s)), '.2f'))
        # 表格数据
        index = 0
        array = []
        try:
            for i in y:
                arr = {}
                with DBContext('r', None, True) as session:
                    name = session.query(AssetHwType).filter(AssetHwType.name == i).first()
                    arr['name'] = name.code
                    p_value = p_info[index]['data']

                    if p_value == 1:
                        arr['p_value'] = '退订'
                    else:
                        arr['p_value'] = '消费'

                    type = s_info[index]['data']
                    if type == 1:
                        arr['s_value'] = '按需'
                    else:
                        arr['s_value'] = '包周期'
                    arr['i_value'] = i_info[index]['data']
                    arr['pay'] = info[index]['data']
                    if int(month_data) < 10:
                        m_data = '0'+str(month_data)
                    else:
                        m_data = month_data
                    arr['date'] = str(year_data)+'-'+str(m_data)
                    index += 1
                    array.append(arr)
        except Exception as e:
            ins_log.read_log('error', e)
        self.write(dict(code=0, msg='获取成功', data=info, year=year_data, month=month_data, all=cost, table=array))


class GetAllBill(BaseHandler):
    """
    获取全部年度账单
    """
    def get(self, *args, **kwargs):
        # 年
        year = datetime.datetime.now().year
        # 月
        month = datetime.datetime.now().month
        year_data = self.get_argument('year', default=year, strip=True)
        if year_data:
            year_data = self.get_argument('year', default=year, strip=True)
        else:
            year_data = year
        month_data = self.get_argument('month', default=month, strip=True)
        # 资产id
        id = int(self.get_argument('id', default=0, strip=True))

        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = {'year_data': year_data, 'month_data': month_data, 'id': id}
        code_info = '查看费用统计'
        func_info = 'GetAllBill'
        method_info = 'GET'
        error = []

        month_list = []
        y_list = []
        # x轴
        if int(month_data) < 10:
            m_d = '0' + str(month_data)
        else:
            m_d = month_data
        x_data = str(year_data) + '-' + str(m_d)
        month_list.append(x_data)
        list = []
        try:
            # 判断是否存在数据，不存在拉取
            with DBContext('r', None, True) as session:
                if id == 0:
                    al_cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data, AssetCost.month == month_data).all()
                    qq_cost = session.query(AssetCost).filter(AssetCost.idc == '腾讯云', AssetCost.year == year_data, AssetCost.month == month_data).all()
                    hw_cost = session.query(AssetCost).filter(AssetCost.idc == '华为云', AssetCost.year == year_data, AssetCost.month == month_data).all()
                else:
                    al_cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.c_id == id).all()
                    qq_cost = session.query(AssetCost).filter(AssetCost.idc == '腾讯云', AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.c_id == id).all()
                    hw_cost = session.query(AssetCost).filter(AssetCost.idc == '华为云', AssetCost.year == year_data, AssetCost.month == month_data, AssetCost.c_id == id).all()
                if not hw_cost:
                    if int(month_data) < 10:
                        m_data = '0'+str(month_data)
                    else:
                        m_data = month_data
                    huaweicloud(year_data, m_data)
                if not al_cost:
                    if int(month_data) < 10:
                        m_data = '0'+str(month_data)
                    else:
                        m_data = month_data
                    aliyun(year_data, m_data)
                if not qq_cost:
                    qcloud(year_data, month_data)
        except Exception as e:
            error.append(str(e))
        info = []
        total = []
        array = []
        cost = 0
        try:
            with DBContext('r', None, True) as session:
                if id == 0:
                    cost = session.query(AssetCost).filter(AssetCost.year == year_data,
                                                           AssetCost.month == month_data).all()
                else:
                    cost = session.query(AssetCost).filter(AssetCost.year == year_data,
                                                           AssetCost.month == month_data, AssetCost.c_id == id).all()
                try:
                    for item in cost:
                        try:
                            if float(item.total) > 0:
                                arr = {}
                                arr['name'] = item.idc
                                arr['value'] = item.total
                                y_list.append(item.idc)
                                list.append(arr)
                        except:
                            list = []
                except Exception as e:
                    error.append(str(e))
                    ins_log.read_log('error', e)

            y = []
            for element in y_list:
                if (element not in y):
                    y.append(element)

            all = 0
            num = 0
            for i in y:
                value = 0
                arr = {}
                arr['name'] = i
                data = 0
                for j in list:
                    if j:
                        try:
                            vs = 0
                            k_value = 0
                            if j['name'] in i:
                                k_value = float(j['value'])
                                vs += float(j['value'])
                            if k_value > 0:
                                data += k_value
                                value += vs
                        except:
                            data = 0
                num += 1
                all += value
                arr['data'] = data
                info.append(arr)
                total.append(data)
            # 总计
            s = 0
            for num in total:
                s += num
            cost = float(format(float(Decimal(s)), '.2f'))
            # 表格数据
            index = 0

            try:
                for i in y:
                    arr = {}
                    arr['name'] = i
                    arr['pay'] = info[index]['data']
                    if int(month_data) < 10:
                        m_data = '0'+str(month_data)
                    else:
                        m_data = month_data
                    arr['date'] = str(year_data)+'-'+str(m_data)
                    index += 1
                    array.append(arr)
            except Exception as e:
                error.append(str(e))
                ins_log.read_log('error', e)
        except Exception as e:
            error.append(str(e))

        result_info = {'data': info, 'year': year_data, 'month': month_data, 'all': cost, 'table': array}
        error_info = error
        # loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info, method_info)
        self.write(dict(code=0, msg='获取成功', data=info, year=year_data, month=month_data, all=cost, table=array))



class UseBill(BaseHandler):
    """
    整合数据
    """
    def post(self, *args, **kwargs):
        year = datetime.datetime.now().year
        info = json.loads(self.request.body.decode("utf-8"))
        data = info.get('data', None)
        year_data = info.get('year', year)
        tab = info.get('table', None)
        if year_data:
            year_data = self.get_argument('year', default=year, strip=True)
        else:
            year_data = year
        month_list = []
        for month in range(1, 13):
            var = str(year_data)+'-'+str(month)
            month_list.append(var)
        str(data).encode("utf-8")
        y_list = []
        info = []
        pro_list = []
        all = 0
        total = []
        num = 0
        array = []
        y = []
        try:
            datas = json.loads(data)
            for i in datas:
                if i:
                    for j in i:
                        if float(j['data']) > 0:
                            y_list.append(j['name'])

            y = []
            for element in y_list:
                if (element not in y):
                    y.append(element)

            for i in y:
                value = 0
                table = {}
                table['name'] = i
                pro = {}
                arr = {}
                arr['name'] = i
                arr['type'] = 'bar'
                arr['stack'] = '总量'
                arr['lable'] = {'show': 'true', 'position': 'insideRight'}
                data = []
                for j in datas:
                    if j:
                        try:
                            vs = 0
                            k_value = 0
                            for s in j:
                                if s['name'] in i:
                                    k_value = float(s['data'])
                                    vs += float(s['data'])
                            if k_value > 0:
                                data.append(float(k_value))
                                value += vs
                            else:
                                data.append(0)
                        except:
                            data.append(0)
                    else:
                        data.append(0)
                num += 1
                all += value
                arr['data'] = data
                pro['value'] = float(format(float(Decimal(value)), '.2f'))
                pro['name'] = i
                pro['lable'] = {'show': 'false'}
                info.append(arr)
                pro_list.append(pro)
                total.append(data)

            for num in range(12):
                s = 0
                for i in total:
                    s += i[num]
                array.append(float(format(float(Decimal(s)), '.2f')))
        except Exception as e:
            ins_log.read_log('error', e)
        total_info = {
            'name': '总计',
            'type': 'bar',
            'stack': '总计',
            'barGap': '-100%',
            'smooth': 'true',
            'label': {
                'normal': {
                    'show': 'true',
                    'position': 'top',
                    'textStyle': {'color': '#000'},
                }
            },
            'itemStyle': {
                'normal': {
                    'color': 'rgba(128, 128, 128, 0)',
                }
            },
            'data': array
        }
        info.append(total_info)
        # 表格数据
        arr_info = []
        if tab:
            str(tab).encode("utf-8")
            try:
                tab = json.loads(tab)
                for i in tab:
                    for j in i:
                        arr_info.append(j)
            except Exception as e:
                ins_log.read_log('error', e)
        self.write(dict(code=0, msg='获取成功',table=arr_info, data=info, x = month_list, y = y, pro = pro_list, all = format(float(Decimal(all)), '.2f')))



class GetAlyBill1(BaseHandler):
    """
    获取阿里云年度账单
    """
    def get(self, *args, **kwargs):
        # year = datetime.datetime.now().year
        year = datetime.datetime.now().year
        month = datetime.datetime.now().month
        year_data = self.get_argument('year', default=year, strip=True)
        month_data = self.get_argument('month', default=month, strip=True)
        id = int(self.get_argument('id', default=0, strip=True))
        u_exchange = 1
        j_exchange = 1
        with DBContext('r', None, True) as session:
            u_info = session.query(AssetExchange).filter(AssetExchange.code == 'USD').first()
            j_info = session.query(AssetExchange).filter(AssetExchange.code == 'JPY').first()
            if u_info:
                u_exchange = u_info.exchange
            if j_info:
                j_exchange = j_info.exchange
        new_list = []
        month_list = []
        y_list = []
        for i in range(12):
            month = i + 1
            x_data = str(year) + '-' + str(month)
            month_list.append(x_data)
            list = []
            with DBContext('r', None, True) as session:
                if id == 0:
                    cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data,
                                                       AssetCost.month == month).all()
                else:
                    cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data,
                                                           AssetCost.month == month, AssetCost.c_id == id).all()
                if not cost:
                    aliyun(year_data, month)

            with DBContext('r', None, True) as session:
                if id == 0:
                    cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data,
                                                       AssetCost.month == month).all()
                else:
                    cost = session.query(AssetCost).filter(AssetCost.idc == '阿里云', AssetCost.year == year_data,
                                                           AssetCost.month == month, AssetCost.c_id == id).all()
                try:
                    for item in cost:
                        try:
                            data = item.json
                            data.sort(key=itemgetter('ProductName'))
                            info_dic = {}
                            for d in data:
                                if d.get('PretaxAmount') > 0:
                                    y_list.append(d.get('ProductName'))
                                # 换算USD和JPY
                                Currency = d.get('Currency')
                                exchange = 1
                                if Currency == 'USD':
                                    exchange = float(u_exchange)
                                if Currency == 'JPY':
                                    exchange = float(j_exchange)
                                # 原价
                                cost_price = d.get('PretaxGrossAmount')
                                # 抹零优惠
                                discount = d.get('RoundDownDiscount')
                                # 类型
                                type = d.get('SubscriptionType')
                                if d.get('ProductName') not in info_dic:
                                    info_dic[d.get('ProductName')] = (d.get('PretaxAmount') * exchange)
                                    # info_dic['cost_price'] = (cost_price * exchange)
                                    # info_dic['discount'] = (discount * exchange)
                                    # info_dic['type'] = type
                                else:
                                    info_dic[d.get('ProductName')] += (d.get('PretaxAmount') * exchange)
                                    # info_dic['cost_price'] += (cost_price * exchange)
                                    # info_dic['discount'] += (discount * exchange)
                                    # info_dic['type'] = type
                            new_info = []
                            for n, v in info_dic.items():
                                new_info.append({'name': n, 'value': v})
                            list += new_info
                        except:
                            list = []
                except:
                    pass
            dic = {}
            for s in list:
                if s.get('name') not in dic:
                    dic[s.get('name')] = s.get('value')
                else:
                    dic[s.get('name')] += s.get('value')
            new = []
            for n, v in dic.items():
                # if v is not 0:
                new.append({'name': n, 'value': format(float(Decimal(v)), '.2f')})
            new_list.append(new)
        y = []
        for element in y_list:
            if (element not in y):
                y.append(element)
        info = []
        pro_list = []
        all = 0
        num = 0
        total = []
        for i in y:
            value = 0
            pro = {}
            pro['name'] = i
            pro['lable'] = {'show': 'false'}
            arr = {}
            arr['name'] = i
            arr['type'] = 'bar'
            arr['stack'] = '总量'
            arr['lable'] = {'show': 'true', 'position': 'insideRight'}
            data = []
            for j in new_list:
                j.sort(key=itemgetter('name'))
                if j:
                    try:
                        k = j[num]
                        if k:
                            vs = 0
                            k_value = 0
                            for s in j:
                                if s['name'] in i:
                                    k_value = float(s['value'])
                                    vs += float(s['value'])
                            if k_value > 0:
                                data.append(float(k_value))
                                value += float(vs)
                            else:
                                data.append(0)
                            # if k['name'] in i:
                            #     data.append(float(k['value']))
                            #     value += float(k['value'])
                            # else:
                            #     data.append(0)
                    except:
                        data.append(0)
                else:
                    data.append(0)
            num += 1
            all += value
            arr['data'] = data
            pro['value'] = float(format(float(Decimal(value)), '.2f'))
            info.append(arr)
            pro_list.append(pro)
            total.append(data)
        array = []
        for num in range(12):
            s = 0
            for i in total:
                s += i[num]
            array.append(float(format(float(Decimal(s)), '.2f')))

        total_info = {
            'name': '总计',
            'type': 'bar',
            'stack': '总计',
            'barGap': '-100%',
            'smooth': 'true',
            'label': {
                'normal': {
                    'show': 'true',
                    'position': 'top',
                    'textStyle': {'color': '#000'},
                    # 'formatter': 'function(v){  if(v.value!=0){return'+" '¥  '+ " + '(v.value)}else{return '+k+'}}'
                }
            },
            'itemStyle': {
                'normal': {
                    'color': 'rgba(128, 128, 128, 0)',
                }
            },
            'data': array
        }
        info.append(total_info)
        self.write(dict(code=0, msg='获取成功', data=info, x = month_list, y = y, pro = pro_list, all = format(float(Decimal(all)), '.2f')))


class GetAlypostpay(BaseHandler):
    """
    获取阿里云月后付费账单
    """
    def get(self, *args, **kwargs):
        year = datetime.datetime.now().year
        month = datetime.datetime.now().month

        year_data = int(self.get_argument('year', default=year, strip=True))
        month_data = int(self.get_argument('month', default=month, strip=True))
        id = int(self.get_argument('id', default=0, strip=True))

        now_time = datetime.datetime.now()

        # month = now_time.month
        # today = datetime.datetime.today()
        days_num = calendar.monthrange(year_data, month_data)[1]

        server_dict = []
        all = 0
        # 昨日时间
        today = datetime.date.today()
        oneday = datetime.timedelta(days=1)
        yesterday = today - oneday
        today_info = 0.00
        yesterday_info = 0.00
        # 今日支出
        with DBContext('r', None, True) as session:
            today_count = session.query(func.sum(AssetPostpay.all)).filter(AssetPostpay.year == year, AssetPostpay.month == month, AssetPostpay.day == now_time.day, AssetPostpay.idc == '阿里云').scalar()
            yesterday_count = session.query(func.sum(AssetPostpay.all)).filter(AssetPostpay.year == yesterday.year, AssetPostpay.month == yesterday.month, AssetPostpay.day == yesterday.day, AssetPostpay.idc == '阿里云').scalar()
            if today_count:
                today_info = today_count
            if yesterday_count:
                yesterday_info = yesterday_count
        for i in range(int(days_num)):
            info = {}
            date = str(year_data) + '-' + str(month_data) + '-' + str(i + 1)
            start = time.strptime(date, "%Y-%m-%d")
            # 开始和结束时间戳
            start_tamp = int(time.mktime(start))
            end_tamp = start_tamp + 86399
            with DBContext('r', None, True) as session:
                if id == 0:
                    # 查询表内容
                    db_info = session.query(func.sum(AssetPostpay.all)).filter(AssetPostpay.time >= start_tamp,
                                                                               AssetPostpay.time <= end_tamp,
                                                                               AssetPostpay.idc == '阿里云').scalar()
                else:
                    # 查询表内容
                    db_info = session.query(func.sum(AssetPostpay.all)).filter(AssetPostpay.time >= start_tamp,
                                                                           AssetPostpay.time <= end_tamp, AssetPostpay.idc == '阿里云', AssetPostpay.c_id == id).scalar()
            if db_info:
                count = db_info
            else:
                count = 0.00
            info['date'] = str(date) + '日支出'
            info['title'] = str(date)
            info['count'] = float(count)
            all+=float(count)
            server_dict.append(info)

        self.write(dict(code=0, msg='获取成功', data=server_dict,all=all,today=today_info,yesterday=yesterday_info))


class AssetErrorLogHandler(BaseHandler):
    def get(self, *args, **kwargs):
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=10, strip=True)
        limit_start = (int(page_size) - 1) * int(limit)
        with DBContext('r', None, True) as session:
            log_list = []
            if key and value:
                log_info = session.query(AssetErrorLog).filter_by(**{key: value}).order_by(
                    AssetErrorLog.id).offset(limit_start).limit(int(limit))
            else:
                log_info = session.query(AssetErrorLog).order_by(AssetErrorLog.id).all()
            for msg in log_info:
                data_dict = model_to_dict(msg)
                data_dict['create_time'] = str(data_dict['create_time'])
                log_list.append(data_dict)

        return self.write(dict(code=0, msg='获取成功', data=log_list))


class SyncServerTagTree(BaseHandler):
    '''CMDB Server信息同步到TagTree，使用异步方法'''
    _thread_pool = ThreadPoolExecutor(2)

    @run_on_executor(executor='_thread_pool')
    def sync_task(self):
        msg = sync_tag_tree()
        return msg

    @gen.coroutine
    def get(self, *args, **kwargs):
        try:
            # 超过120s 返回Timeout
            msg = yield gen.with_timeout(datetime.timedelta(seconds=120), self.sync_task(),
                                         quiet_exceptions=tornado.gen.TimeoutError)
            if msg:
                return self.write(dict(code=-1, msg=msg))
        except gen.TimeoutError:
            return self.write(dict(code=-2, msg='TimeOut'))
        return self.write(dict(code=0, msg='同步TagTree完成, 详细的机器同步信息可查看后端日志'))


class MultiAddServerHandler(BaseHandler):
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        nickname = self.get_current_nickname()

        # 列表包str格式，str空格切割
        if not data:
            return self.write(dict(code=-1, msg='不能为空'))

        # 记录下操作，即使报错也不影响程序
        try:
            with DBContext('w', None, True) as session:

                new_record = AssetOperationalAudit(username=nickname, request_object='主机',
                                                   request_method='批量添加', modify_data=data)
                session.add(new_record)
        except Exception as err:
            ins_log.read_log('error', 'operational_audit error:{err}'.format(err=err))

        # 判断下格式长度
        with DBContext('w', None, True) as session:
            for i in data:
                if i:
                    server_info = i.split(' ')
                    ins_log.read_log('info', 'MultiServer:{server_info}'.format(server_info=server_info))
                    if len(server_info) != 4:
                        return self.write(dict(code=-2, msg='格式错误'))
                    hostname = server_info[0]
                    ip = server_info[1]
                    port = server_info[2]
                    admin_user = server_info[3]
                    if not check_ip(ip):
                        return self.write(dict(code=-1, msg="IP格式不正确"))

                    if not type(port) is int and int(port) >= 65535:
                        return self.write(dict(code=-1, msg="端口格式不正确"))

                    exist_id = session.query(Server.id).filter(Server.hostname == hostname).first()
                    exist_ip = session.query(Server.id).filter(Server.ip == ip).first()
                    if exist_id or exist_ip:
                        return self.write(
                            dict(code=-2,
                                 msg='IP:{ip}/Hostname:{hostname}已经存在,不要重复记录'.format(ip=ip, hostname=hostname)))

                    new_server = Server(hostname=hostname, ip=ip, port=int(port), admin_user=admin_user)
                    session.add(new_server)

            session.commit()

        return self.write(dict(code=0, msg='批量添加成功'))


class ConnnetServerinfoHandler(BaseHandler):
    async def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        print(data)
        nickname = self.get_current_user()  # 获取username 不用中文名
        # id = self.get_argument('id', default=None, strip=True)
        server_id = data.get('server_id', None)

        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = ''
        error_info = []
        result_info = []
        code_info = '进入主机终端'
        func_info = 'ConnnetServerinfoHandler'
        method_info = 'POST'
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info, method_info)

        if not server_id:
            return self.write(dict(code=-1, msg='关键参数不能为空'))

        server_list = []
        admin_user_list = []

        with DBContext('r') as session:
            server_info = session.query(Server).filter(Server.id == server_id).filter()
            for msg in server_info:
                data_dict = model_to_dict(msg)
                server_list.append(data_dict)
                data_dict['create_time'] = str(data_dict['create_time'])
                data_dict['update_time'] = str(data_dict['update_time'])

            if not server_list:
                return self.write(dict(code=-1, msg='没有发现IP'))

            if not self.is_superuser and self.is_superuser is not 0: return self.write(dict(code=-1, msg='无权使用WebTerminal'))

            admin_user = server_list[0]['admin_user']
            if not admin_user:
                return self.write(dict(code=-1, msg='此机器没有配置密钥，请先配置密钥'))

            admin_user_info = session.query(AdminUser).filter(AdminUser.admin_user == admin_user).filter()
            for admin_user_msg in admin_user_info:
                data_dict = model_to_dict(admin_user_msg)

                data_dict['update_time'] = str(data_dict['update_time'])
                admin_user_list.append(data_dict)

            try:
                connect_server_info = dict()
                connect_server_info['nickname'] = nickname
                connect_server_info['ip'] = server_list[0].get('ip')
                connect_server_info['public_ip'] = server_list[0].get('public_ip')
                connect_server_info['private_ip'] = server_list[0].get('private_ip')
                connect_server_info['port'] = server_list[0].get('port')


                admin_user_name = str(server_list[0].get('admin_user'))
                a = pypinyin.pinyin(admin_user_name, style=pypinyin.FIRST_LETTER)
                b = []
                for i in range(len(a)):
                    b.append(str(a[i][0]).upper())
                c = ''.join(b)
                connect_server_info['admin_user'] = c
                connect_server_info['system_user'] = admin_user_list[0].get('system_user')
                connect_server_info['user_key'] = admin_user_list[0].get('user_key')
            except (IndexError, KeyError) as err:
                ins_log.read_log('error', '解析的时候出错:{err}'.format(err=err))
                return self.write(dict(code=-1, msg='密钥信息错误'))
                return False
            # 数据加密给Jimmy
            mc = MyCryptV2()
            # 加密数据
            try:
                encrypt_data = mc.my_encrypt(str(connect_server_info))
                ins_log.read_log('info', '加密后的数据是：{}'.format(encrypt_data))
            except:
                return self.write(dict(code=-2, msg='连接异常'))
            # # 解密方法
            # decrypt_data = mc.my_decrypt(encrypt_data)
            # # print(decrypt_data)
            # print('解密后的数据是：{}'.format(json.dumps(str(decrypt_data))))

            try:
                web_terminal_initialssh = '{0}/webterminal/initialssh/'.format(WEB_TERMINAL)

                # print(web_terminal_initialssh)
                the_body = json.dumps(encrypt_data)
                # 异步HTTPClient
                http_client = httpclient.AsyncHTTPClient()
                # 异步http_client请求
                response = await http_client.fetch(web_terminal_initialssh, method="POST", body=the_body,
                                                   raise_error=False)
                # 返回的数据都在body里面
                response_data = json.loads(response.body.decode('utf-8'))
                # print('response_data', response_data)
                if not response_data.get('status'):
                    return self.write(dict(code=1, msg=response_data.get('message')))

                # 返回信息
                web_terminal_key = response_data['key']
                web_terminal_url = '{0}/webterminal/'.format(WEB_TERMINAL)
                # res_list = []
                res_data = {
                    "web_terminal_url": web_terminal_url,
                    "web_terminal_key": web_terminal_key
                }
                # res_list.append(res_data)

            except Exception as e:
                ins_log.read_log('error', '请求webterminal接口出错:{err}'.format(err=e))
                return self.write(dict(code=1, msg='连接错误'.format(err=e)))
            ins_log.read_log('error', '连接失败'.format(res_data))
        return self.write(dict(code=0, msg='Sucessfully', data=res_data))


class WebTerminalLoginfoHandler(BaseHandler):
    async def post(self, *args, **kwargs):
        # data = json.loads(self.request.body.decode("utf-8"))
        nickname = self.get_current_user()  # 这里使用useame 不用中文
        # if not self.is_superuser: return self.write(dict(code=-1, msg='你不是超级超级管理员,不能使用WebTerminal'))

        connect_server_info = dict()
        connect_server_info['nickname'] = nickname
        # 数据加密给Jimmy
        mc = MyCryptV2()
        # 加密数据
        # encrypt_data = mc.my_encrypt(str(connect_server_info))
        encrypt_data = mc.my_encrypt(str(connect_server_info))
        # print(encrypt_data)
        ins_log.read_log('info', '加密后的数据是：{}'.format(encrypt_data))
        try:
            web_terminal_initialssh = '{0}/webterminal/initiallogin/'.format(WEB_TERMINAL)
            the_body = json.dumps(encrypt_data)
            http_client = httpclient.AsyncHTTPClient()
            response = await http_client.fetch(web_terminal_initialssh, method="POST", body=the_body,
                                               raise_error=False)
            response_data = json.loads(response.body.decode('utf-8'))
            if not response_data.get('status'):
                return self.write(dict(code=1, msg=response_data.get('message')))
            # 返回信息
            web_terminal_key = response_data['key']
            web_terminal_url = '{0}/logslist/'.format(WEB_TERMINAL)
            res_data = {
                "web_terminal_url": web_terminal_url,
                "web_terminal_key": web_terminal_key
            }
        except Exception as e:
            ins_log.read_log('error', '请求webterminal接口出错:{err}'.format(err=e))
            return self.write(dict(code=1, msg='请求webterminal接口出错:{err}'.format(err=e)))

        return self.write(dict(code=0, msg='Sucessfully', data=res_data))


class GetCost(BaseHandler):
    def get(self, *args, **kwargs):
        today = datetime.datetime.today()
        year = today.year
        month = today.month

        ecs = 0
        oss = 0
        cdn = 0
        with DBContext('r') as session:
            info = session.query(AssetCost).filter(AssetCost.year == year, AssetCost.month == month)
            try:
                if info:
                    for i in info:
                        ecs += float(i.machine)
                        oss += float(i.oss)
                        cdn += float(i.cdn)
            except:
                ecs = 0
                oss = 0
                cdn = 0

        return self.write(dict(code=0, msg='获取成功', ecs=ecs, oss=oss, cdn=cdn))


class AddLog(BaseHandler):
    def get(self, *args, **kwargs):
        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = ''
        error_info = []
        result_info = []
        code_info = '查看费用统计'
        func_info = 'GetAllBill'
        method_info = 'GET'
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info, method_info)
        return self.write(dict(code=0, msg='添加成功'))


class GetCloud(BaseHandler):
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        res = []
        legend = []
        all = 0
        try:
            with DBContext('r') as session:
                config_info = session.query(AssetConfigs).filter(AssetConfigs.team_id == team_id).group_by(AssetConfigs.account).all()

                if config_info:
                    for i in config_info:
                        arr = {}
                        arr['name'] = i.account
                        value = session.query(AssetConfigs).filter(AssetConfigs.team_id == team_id, AssetConfigs.account == str(i.account)).count()
                        arr['value'] = value
                        arr['lable'] = {'show': False}
                        all += int(value)
                        res.append(arr)
                        legend.append(i.account)
                code = 0
        except Exception as e:
            code = 400


        return self.write(dict(code=code, msg='获取成功', legend=legend, res=res, all=all))


class GetCloudDis(BaseHandler):
    def get(self, *args, **kwargs):
        year = self.get_argument('year', default=datetime.datetime.now().year, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        res = []
        legend = []
        x = []
        for i in range(1, 13):
            if i < 10:
                i = '0' + str(i)
            x_str = str(year) + '-' + str(i)
            x.append(x_str)
        all = 0
        try:
            with DBContext('r') as session:
                config_info = session.query(AssetConfigs).filter(AssetConfigs.team_id == team_id).group_by(AssetConfigs.account).all()
                if config_info:
                    for item in config_info:
                        info = {}
                        info['name'] = item.account
                        legend.append(item.account)
                        arr = []
                        for i in range(1, 13):
                            # 获取当月第一天的星期和当月的总天数
                            firstDayWeekDay, monthRange = calendar.monthrange(year, i)

                            # 获取当月的第一天
                            firstDay = datetime.date(year=year, month=i, day=1)
                            lastDay = datetime.date(year=year, month=i, day=monthRange)

                            start = str(firstDay) + ' 00:00:00'
                            end = str(lastDay) + ' 23:59:59'
                            r = session.query(Server).filter(Server.account == item.account).filter(
                                between(Server.create_time, str(start), str(end))).count()
                            arr.append(r)
                        info['data'] = arr
                        info['type'] = 'line'
                        info['stack'] = '总量'
                        info['areaStyle'] = {}

                        res.append(info)
                code = 0
        except Exception as e:
            code = 400


        return self.write(dict(code=code, msg='获取成功', legend=legend, res=res, x=x))


asset_server_urls = [
    (r"/v1/cmdb/server/", ServerHandler),
    (r"/v1/cmdb/server_detail/", ServerDetailHandler),
    (r"/v1/cmdb/tree/", TreeHandler),
    (r"/v1/cmdb/cloud_tree/", CloudTree),
    (r"/v1/cmdb/error_log/", AssetErrorLogHandler),
    (r"/v1/cmdb/server/sync_tagtree/", SyncServerTagTree),
    (r"/v1/cmdb/server/multi_add/", MultiAddServerHandler),
    (r"/v1/cmdb/server/webterminnal/", ConnnetServerinfoHandler),
    (r"/v1/cmdb/server/webterminnal/loginfo/", WebTerminalLoginfoHandler),
    (r"/are_you_ok/", LivenessProbe),
    (r"/v1/cmdb/get_bill/", GetBill),
    (r"/v1/cmdb/get_postpay/", GetPostpay),
    (r"/v1/cmdb/get_alypay/", GetAlypay),
    (r"/v1/cmdb/get_alypostpay/", GetAlypostpay),
    (r"/v1/cmdb/get_qqpay/", GetQqpay),
    (r"/v1/cmdb/get_hwpay/", GetHwqpay),
    (r"/v1/cmdb/get_idclist/", GetIdclist),
    (r"/v1/cmdb/get_configinfo/", GetConfiginfo),
    (r"/v1/cmdb/get_aly_bill/", GetAlyBill),
    (r"/v1/cmdb/use_bill/", UseBill),
    (r"/v1/cmdb/get_aly_list/", GetAlyList),
    (r"/v1/cmdb/get_cpu_info/", GetCpuInfo),
    (r"/v1/cmdb/get_iops_read/", AlyIopsRead),
    (r"/v1/cmdb/get_iops_write/", AlyIopsWrite),
    (r"/v1/cmdb/get_int_in/", AlyIntin),
    (r"/v1/cmdb/get_int_out/", AlyIntout),
    (r"/v1/cmdb/get_pps_in/", AlyPpsin),
    (r"/v1/cmdb/get_pps_out/", AlyPpsout),
    (r"/v1/cmdb/get_memory/", AlyMemory),
    (r"/v1/cmdb/get_sys_disk/", AlySysDisk),
    (r"/v1/cmdb/get_data_disk/", AlyDataDisk),
    (r"/v1/cmdb/get_disk/", AlyDisk),
    (r"/v1/cmdb/get_uid/", AlyUid),
    (r"/v1/cmdb/get_qq_bill/", GetQqBill),
    (r"/v1/cmdb/get_hw_bill/", GetHwBill),
    (r"/v1/cmdb/get_all_bill/", GetAllBill),
    (r"/v1/cmdb/get_cost/", GetCost),
    (r"/v1/cmdb/get_cloud/", GetCloud),
    (r"/v1/cmdb/get_cloud_dis/", GetCloudDis),
    (r"/v1/cmdb/add_log/", AddLog),
]

if __name__ == "__main__":
    pass
