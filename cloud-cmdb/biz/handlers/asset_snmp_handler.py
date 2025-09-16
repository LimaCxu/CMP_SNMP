#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @File  : asset_snmp_handler.py
# @Author: Fred Cx
# @Date  : 2020/12/15
# @Role  :  SNMP管理
import datetime
import json
import math
import random
import time
from time import strftime, localtime

import requests
from sqlalchemy import or_, func, between
from libs.base_handler import BaseHandler
from models.server import AssetSnmpCategory, model_to_dict, AssetSnmpTag, AssetSnmpKey, AssetSnmpDevice, AssetSnmpLog, \
    AssetSnmpInterface, AssetSnmpTemp, AssetSnmpMib, AssetSnmpDashboards, AssetSnmpKanban, AssetSnmpAlarm, AssetSnmpMonitor, AssetSnmpAgent
from websdk.db_context import DBContext
from static import getSnmp
import tornado.websocket
from concurrent.futures import ThreadPoolExecutor
from tornado.concurrent import run_on_executor
from tornado import gen
import tornado.ioloop
from websdk.jwt_token import AuthToken


# 分类管理类
class AssetCategory(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default="888", strip=True)
        limit_start = (int(page_size) - 1) * int(limit)

        value = self.get_argument('value', default=None, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        category_list = []
        count = 0
        with DBContext('w') as session:
            if self.is_superuser == 0:
                if value:
                    idc_data = session.query(AssetSnmpCategory).filter(
                        or_(AssetSnmpCategory.name.like('%{}%'.format(value)))).order_by(AssetSnmpCategory.id).offset(
                        limit_start).limit(int(limit))
                    count = session.query(AssetSnmpCategory).filter(
                        or_(AssetSnmpCategory.name.like('%{}%'.format(value)))).count()
                else:
                    idc_data = session.query(AssetSnmpCategory).order_by(AssetSnmpCategory.id).offset(
                        limit_start).limit(int(limit))
                    count = session.query(AssetSnmpCategory).count()
            else:
                if value:
                    idc_data = session.query(AssetSnmpCategory).filter(
                        or_(AssetSnmpCategory.name.like('%{}%'.format(value)), )).filter(
                        AssetSnmpCategory.team_id == team_id).order_by(AssetSnmpCategory.id).offset(limit_start).limit(
                        int(limit))
                    count = session.query(AssetSnmpCategory).filter(
                        or_(AssetSnmpCategory.name.like('%{}%'.format(value)), )).filter(
                        AssetSnmpCategory.team_id == team_id).count()
                else:
                    idc_data = session.query(AssetSnmpCategory).filter(AssetSnmpCategory.team_id == team_id).order_by(
                        AssetSnmpCategory.id).offset(limit_start).limit(int(limit))
                    count = session.query(AssetSnmpCategory).filter(AssetSnmpCategory.team_id == team_id).count()

        for data in idc_data:
            data_dict = model_to_dict(data)
            data_dict['createtime'] = str(data_dict['createtime'])
            category_list.append(data_dict)
        return self.write(dict(code=0, msg='获取成功', data=category_list, count=count))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        name = data.get('name', None)
        team_id = int(self.get_secure_cookie("teams"))
        if not name:
            return self.write(dict(code=-2, msg='关键参数不能为空'))

        with DBContext('r') as session:
            exist_name = session.query(AssetSnmpCategory.id).filter(AssetSnmpCategory.name == name).first()
            count = session.query(AssetSnmpCategory).count()

        if exist_name:
            return self.write(dict(code=-2, msg='该分类已存在'))

        with DBContext('w', None, True) as session:
            new = AssetSnmpCategory(name=name, team_id=team_id)
            session.add(new)
        return self.write(dict(code=0, msg='添加成功'))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        name = data.get('name', None)
        if not id or not name:
            return self.write(dict(code=-2, msg='关键参数不能为空'))
        with DBContext('r') as session:
            exist_name = session.query(AssetSnmpCategory.id).filter(AssetSnmpCategory.name == name).filter(
                AssetSnmpCategory.id != id).first()

        if exist_name:
            return self.write(dict(code=-2, msg='该分类已存在'))

        update_info = {
            "name": name,
        }

        with DBContext('w', None, True) as session:
            session.query(AssetSnmpCategory).filter(AssetSnmpCategory.id == id).update(update_info)

        self.write(dict(code=0, msg='更新成功'))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id')
        id_list = data.get('id_list')

        with DBContext('w', None, True) as session:
            if id:
                session.query(AssetSnmpCategory).filter(AssetSnmpCategory.id == id).delete(synchronize_session=False)
            elif id_list:
                for i in id_list:
                    session.query(AssetSnmpCategory).filter(AssetSnmpCategory.id == i).delete(synchronize_session=False)
            else:
                return self.write(dict(code=1, msg='删除失败'))

        self.write(dict(code=0, msg='删除成功'))


# 标签管理
class AssetTag(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default="888", strip=True)
        limit_start = (int(page_size) - 1) * int(limit)

        value = self.get_argument('value', default=None, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        category_list = []
        count = 0
        with DBContext('w') as session:
            if self.is_superuser == 0:
                if value:
                    idc_data = session.query(AssetSnmpTag).filter(
                        or_(AssetSnmpTag.name.like('%{}%'.format(value)))).order_by(AssetSnmpTag.id).offset(
                        limit_start).limit(int(limit))
                    count = session.query(AssetSnmpTag).filter(
                        or_(AssetSnmpTag.name.like('%{}%'.format(value)))).count()
                else:
                    idc_data = session.query(AssetSnmpTag).order_by(AssetSnmpTag.id).offset(limit_start).limit(
                        int(limit))
                    count = session.query(AssetSnmpTag).count()
            else:
                if value:
                    idc_data = session.query(AssetSnmpTag).filter(
                        or_(AssetSnmpTag.name.like('%{}%'.format(value)), )).filter(
                        AssetSnmpTag.team_id == team_id).order_by(AssetSnmpTag.id).offset(limit_start).limit(int(limit))
                    count = session.query(AssetSnmpTag).filter(
                        or_(AssetSnmpTag.name.like('%{}%'.format(value)), )).filter(
                        AssetSnmpTag.team_id == team_id).count()
                else:
                    idc_data = session.query(AssetSnmpTag).filter(AssetSnmpTag.team_id == team_id).order_by(
                        AssetSnmpTag.id).offset(limit_start).limit(int(limit))
                    count = session.query(AssetSnmpTag).filter(AssetSnmpTag.team_id == team_id).count()

        for data in idc_data:
            data_dict = model_to_dict(data)
            data_dict['createtime'] = str(data_dict['createtime'])

            if data_dict['users']:
                users = data_dict.get('users', '').split(',')
                arr = []
                for i in users:
                    arr.append(int(i))
                data_dict['users'] = arr
            else:
                data_dict['users'] = []

            category_list.append(data_dict)
        return self.write(dict(code=0, msg='获取成功', data=category_list, count=count))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        name = data.get('name', None)
        users = data.get('users', [])
        team_id = int(self.get_secure_cookie("teams"))
        if not name:
            return self.write(dict(code=-2, msg='关键参数不能为空'))

        with DBContext('r') as session:
            exist_name = session.query(AssetSnmpTag.id).filter(AssetSnmpTag.name == name).first()
            count = session.query(AssetSnmpTag).count()

        if exist_name:
            return self.write(dict(code=-2, msg='该分类已存在'))

        with DBContext('w', None, True) as session:
            if users:
                arr = []
                for i in users:
                    arr.append(str(i))
                users = ','.join(arr)
            else:
                users = ''
            new = AssetSnmpTag(name=name, team_id=team_id, users=users)
            session.add(new)
        return self.write(dict(code=0, msg='添加成功'))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        name = data.get('name', None)
        users = data.get('users', [])
        if not id or not name:
            return self.write(dict(code=-2, msg='关键参数不能为空'))
        with DBContext('r') as session:
            exist_name = session.query(AssetSnmpTag.id).filter(AssetSnmpTag.name == name).filter(
                AssetSnmpTag.id != id).first()

        if exist_name:
            return self.write(dict(code=-2, msg='该标签已存在'))

        with DBContext('w', None, True) as session:
            if users:
                arr = []
                for u in users:
                    arr.append(str(u))
                users = ','.join(arr)
            else:
                users = ''
            session.query(AssetSnmpTag).filter(AssetSnmpTag.id == id).update(
                {AssetSnmpTag.users: users, AssetSnmpTag.name: name})

        self.write(dict(code=0, msg='更新成功'))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id')
        id_list = data.get('id_list')

        with DBContext('w', None, True) as session:
            if id:
                session.query(AssetSnmpTag).filter(AssetSnmpTag.id == id).delete(synchronize_session=False)
            elif id_list:
                for i in id_list:
                    session.query(AssetSnmpTag).filter(AssetSnmpTag.id == i).delete(synchronize_session=False)
            else:
                return self.write(dict(code=1, msg='删除失败'))

        self.write(dict(code=0, msg='删除成功'))


# 凭证管理类
class AssetKey(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default="888", strip=True)
        limit_start = (int(page_size) - 1) * int(limit)

        value = self.get_argument('value', default=None, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        category_list = []
        count = 0
        with DBContext('w') as session:
            if self.is_superuser == 0:
                if value:
                    idc_data = session.query(AssetSnmpKey).filter(
                        or_(AssetSnmpKey.name.like('%{}%'.format(value)))).order_by(AssetSnmpKey.id).offset(
                        limit_start).limit(int(limit))
                    count = session.query(AssetSnmpKey).filter(
                        or_(AssetSnmpKey.name.like('%{}%'.format(value)))).count()
                else:
                    idc_data = session.query(AssetSnmpKey).order_by(AssetSnmpKey.id).offset(limit_start).limit(
                        int(limit))
                    count = session.query(AssetSnmpKey).count()
            else:
                if value:
                    idc_data = session.query(AssetSnmpKey).filter(
                        or_(AssetSnmpKey.name.like('%{}%'.format(value)), )).filter(
                        AssetSnmpKey.team_id == team_id).order_by(AssetSnmpKey.id).offset(limit_start).limit(int(limit))
                    count = session.query(AssetSnmpKey).filter(
                        or_(AssetSnmpKey.name.like('%{}%'.format(value)), )).filter(
                        AssetSnmpKey.team_id == team_id).count()
                else:
                    idc_data = session.query(AssetSnmpKey).filter(AssetSnmpKey.team_id == team_id).order_by(
                        AssetSnmpKey.id).offset(limit_start).limit(int(limit))
                    count = session.query(AssetSnmpKey).filter(AssetSnmpKey.team_id == team_id).count()

        for data in idc_data:
            data_dict = model_to_dict(data)
            data_dict['createtime'] = str(data_dict['createtime'])
            category_list.append(data_dict)
        return self.write(dict(code=0, msg='获取成功', data=category_list, count=count))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        name = data.get('name', None)
        agreement = data.get('agreement', None)
        community = data.get('community', None)
        user = data.get('user', None)
        authkey = data.get('authkey', None)
        authpwd = data.get('authpwd', None)
        privkey = data.get('privkey', None)
        privpwd = data.get('privpwd', None)
        describe = data.get('describe', None)

        team_id = int(self.get_secure_cookie("teams"))
        if not name:
            return self.write(dict(code=-2, msg='关键参数不能为空'))

        if not agreement:
            return self.write(dict(code=-2, msg='关键参数不能为空'))

        with DBContext('r') as session:
            exist_name = session.query(AssetSnmpKey.id).filter(AssetSnmpKey.name == name).first()
            count = session.query(AssetSnmpKey).count()

        if exist_name:
            return self.write(dict(code=-2, msg='该凭证已存在'))

        with DBContext('w', None, True) as session:
            new = AssetSnmpKey(name=name, agreement=agreement, community=community, user=user, authkey=authkey,
                               authpwd=authpwd, privkey=privkey, privpwd=privpwd, describe=describe, team_id=team_id)
            session.add(new)
        return self.write(dict(code=0, msg='添加成功'))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        name = data.get('name', None)
        agreement = data.get('agreement', None)
        community = data.get('community', None)
        user = data.get('user', None)
        authkey = data.get('authkey', None)
        authpwd = data.get('authpwd', None)
        privkey = data.get('privkey', None)
        privpwd = data.get('privpwd', None)
        describe = data.get('describe', None)

        if not id or not name:
            return self.write(dict(code=-2, msg='关键参数不能为空'))
        if not agreement:
            return self.write(dict(code=-2, msg='关键参数不能为空'))

        with DBContext('r') as session:
            exist_name = session.query(AssetSnmpKey.id).filter(AssetSnmpKey.name == name).filter(
                AssetSnmpKey.id != id).first()

        if exist_name:
            return self.write(dict(code=-2, msg='该凭证已存在'))

        update_info = {
            "name": name,
            "agreement": agreement,
            "community": community,
            "user": user,
            "authkey": authkey,
            "authpwd": authpwd,
            "privkey": privkey,
            "privpwd": privpwd,
            "describe": describe
        }

        with DBContext('w', None, True) as session:
            session.query(AssetSnmpKey).filter(AssetSnmpKey.id == id).update(update_info)

        self.write(dict(code=0, msg='更新成功'))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id')
        id_list = data.get('id_list')
        # 判断是否使用该凭证：
        with DBContext('r') as session:
            is_use = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.key_id == id).first()
            if is_use:
                return self.write(dict(code=-2, msg='已有凭证已绑定设备，请勿删除'))
        with DBContext('w', None, True) as session:
            if id:
                session.query(AssetSnmpKey).filter(AssetSnmpKey.id == id).delete(synchronize_session=False)
            elif id_list:
                for i in id_list:
                    session.query(AssetSnmpKey).filter(AssetSnmpKey.id == i).delete(synchronize_session=False)
            else:
                return self.write(dict(code=1, msg='删除失败'))

        self.write(dict(code=0, msg='删除成功'))


# 模板管理类
class AssetTemp(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default="888", strip=True)
        limit_start = (int(page_size) - 1) * int(limit)

        value = self.get_argument('value', default=None, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        category_list = []
        count = 0
        with DBContext('w') as session:
            if self.is_superuser == 0:
                if value:
                    idc_data = session.query(AssetSnmpTemp).filter(
                        or_(AssetSnmpTemp.name.like('%{}%'.format(value)))).order_by(AssetSnmpTemp.id).offset(
                        limit_start).limit(int(limit))
                    count = session.query(AssetSnmpTemp).filter(
                        or_(AssetSnmpTemp.name.like('%{}%'.format(value)))).count()
                else:
                    idc_data = session.query(AssetSnmpTemp).order_by(AssetSnmpTemp.id).offset(limit_start).limit(
                        int(limit))
                    count = session.query(AssetSnmpTemp).count()
            else:
                if value:
                    idc_data = session.query(AssetSnmpTemp).filter(
                        or_(AssetSnmpTemp.name.like('%{}%'.format(value)), )).filter(
                        AssetSnmpTemp.team_id == team_id).order_by(AssetSnmpTemp.id).offset(limit_start).limit(
                        int(limit))
                    count = session.query(AssetSnmpTemp).filter(
                        or_(AssetSnmpTemp.name.like('%{}%'.format(value)), )).filter(
                        AssetSnmpTemp.team_id == team_id).count()
                else:
                    idc_data = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.team_id == team_id).order_by(
                        AssetSnmpTemp.id).offset(limit_start).limit(int(limit))
                    count = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.team_id == team_id).count()

        for data in idc_data:
            data_dict = model_to_dict(data)
            data_dict['createtime'] = str(data_dict['createtime'])
            data_dict['type'] = str(data_dict['type'])
            if data_dict['mib_hub']:
                data_dict['mib_hub'] = int(data_dict['mib_hub'])
            else:
                data_dict['mib_hub'] = None
            category_list.append(data_dict)
        return self.write(dict(code=0, msg='获取成功', data=category_list, count=count))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        name = data.get('name', None)
        type = data.get('type', None)
        request_type = data.get('request_type', None)
        mib = data.get('mib', None)
        mib_hub = data.get('mib_hub', None)
        oid = data.get('oid', None)

        unit = data.get('unit', None)
        num = data.get('num', None)
        data_type = data.get('data_type', None)
        symbol = data.get('symbol', None)
        description = data.get('description', None)

        same = data.get('same', None)
        same_data = data.get('same_data', None)
        serious = data.get('serious', None)
        serious_data = data.get('serious_data', None)
        risk = data.get('risk', None)
        risk_data = data.get('risk_data', None)

        team_id = int(self.get_secure_cookie("teams"))
        if not name:
            return self.write(dict(code=-2, msg='请输入模板名称'))

        if type == '1':
            if not oid:
                return self.write(dict(code=-2, msg='请填写值'))
            mib_hub = None
            mib = None
        if type == '2':
            if not mib_hub:
                return self.write(dict(code=-2, msg='请选择MIB库'))
            if not mib:
                return self.write(dict(code=-2, msg='请填写值'))
            oid = None
        if same is None or same == "":
            same_data = None
        if serious is None or serious == "":
            serious_data = None
        if risk is None or risk == "":
            risk_data = None

        if same_data is None or same_data == "":
            same = None
        if serious_data is None or serious_data == "":
            serious = None
        if risk_data is None or risk_data == "":
            risk = None
        with DBContext('r') as session:
            exist_name = session.query(AssetSnmpTemp.id).filter(AssetSnmpTemp.name == name).first()

        if exist_name:
            return self.write(dict(code=-2, msg='该模板已存在'))

        with DBContext('w', None, True) as session:
            new = AssetSnmpTemp(name=name, request_type=request_type, mib=mib, mib_hub=mib_hub, oid=oid,
                                num=num, unit=unit, symbol=symbol, data_type=data_type, description=description,
                                team_id=team_id, type=type, same=same, same_data=same_data, serious=serious, serious_data=serious_data, risk=risk, risk_data=risk_data)
            session.add(new)
        return self.write(dict(code=0, msg='添加成功'))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        name = data.get('name', None)
        type = data.get('type', None)
        request_type = data.get('request_type', None)
        mib = data.get('mib', None)
        mib_hub = data.get('mib_hub', None)
        oid = data.get('oid', None)
        unit = data.get('unit', None)
        num = data.get('num', None)
        data_type = data.get('data_type', None)
        symbol = data.get('symbol', None)
        description = data.get('description', None)

        same = data.get('same', None)
        same_data = data.get('same_data', None)
        serious = data.get('serious', None)
        serious_data = data.get('serious_data', None)
        risk = data.get('risk', None)
        risk_data = data.get('risk_data', None)

        if same is None or same == "":
            same_data = None
        if serious is None or serious == "":
            serious_data = None
        if risk is None or risk == "":
            risk_data = None

        if same_data is None or same_data == "":
            same = None
        if serious_data is None or serious_data == "":
            serious = None
        if risk_data is None or risk_data == "":
            risk = None

        # 判断仪表盘内是否使用该模板：
        with DBContext('r') as session:
            is_use = session.query(AssetSnmpKanban).filter(func.find_in_set(id, AssetSnmpKanban.template_id)).first()
            if is_use:
                return self.write(dict(code=-2, msg='已有看板使用该模板，请勿修改'))
        if not name:
            return self.write(dict(code=-2, msg='请输入模板名称'))

        if type == '1':
            if not oid:
                return self.write(dict(code=-2, msg='请填写值'))
            mib_hub = None
            mib = None
        if type == '2':
            if not mib_hub:
                return self.write(dict(code=-2, msg='请选择MIB库'))
            if not mib:
                return self.write(dict(code=-2, msg='请填写值'))
            oid = None

        with DBContext('r') as session:
            exist_name = session.query(AssetSnmpTemp.id).filter(AssetSnmpTemp.name == name).filter(
                AssetSnmpTemp.id != id).first()

        if exist_name:
            return self.write(dict(code=-2, msg='该模板已存在'))

        update_info = {
            "name": name,
            "request_type": request_type,
            "mib": mib,
            "mib_hub": mib_hub,
            "oid": oid,
            "unit": unit,
            "description": description,
            "type": type,
            "num": num,
            "data_type": data_type,

            "same": same,
            "same_data": same_data,
            "serious": serious,
            "serious_data": serious_data,
            "risk": risk,
            "risk_data": risk_data,
        }

        with DBContext('w', None, True) as session:
            session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == id).update(update_info)

        self.write(dict(code=0, msg='更新成功'))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id')
        id_list = data.get('id_list')
        # 判断仪表盘内是否使用该模板：
        with DBContext('r') as session:
            is_use = session.query(AssetSnmpKanban).filter(func.find_in_set(id, AssetSnmpKanban.template_id)).first()
            if is_use:
                return self.write(dict(code=-2, msg='已有看板使用该模板，请勿删除'))
        with DBContext('w', None, True) as session:
            if id:
                session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == id).delete(synchronize_session=False)
            elif id_list:
                for i in id_list:
                    session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == i).delete(synchronize_session=False)
            else:
                return self.write(dict(code=1, msg='删除失败'))

        self.write(dict(code=0, msg='删除成功'))


# 标签树
class AssetTree(BaseHandler):
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        user_id = int(self.get_secure_cookie("user_id"))
        tag_list = []
        with DBContext('w') as session:
            if self.is_superuser == 0:
                idc_data = session.query(AssetSnmpTag).order_by(AssetSnmpTag.id)
            else:
                idc_data = session.query(AssetSnmpTag).filter(AssetSnmpTag.team_id == team_id).filter(
                    func.find_in_set(user_id, AssetSnmpTag.users))

        for data in idc_data:
            data_dict = model_to_dict(data)
            arr = {}
            arr['id'] = data_dict['id']
            with DBContext('w') as session:
                count = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.tag_id == data_dict['id']).count()
            arr['title'] = str(data_dict['name']) + '(' + str(count) + ')'
            arr['tag'] = str(data_dict['name'])
            tag_list.append(arr)
        return self.write(dict(code=0, msg='获取成功', data=tag_list))


# 分类
class AssetCategoryTree(BaseHandler):
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        category_list = []
        with DBContext('w') as session:
            if self.is_superuser == 0:
                idc_data = session.query(AssetSnmpCategory).order_by(AssetSnmpCategory.id)
            else:
                idc_data = session.query(AssetSnmpCategory).filter(AssetSnmpCategory.team_id == team_id)

        for data in idc_data:
            data_dict = model_to_dict(data)
            arr = {}
            arr['id'] = data_dict['id']
            arr['name'] = str(data_dict['name'])
            category_list.append(arr)
        return self.write(dict(code=0, msg='获取成功', data=category_list))


# 凭证
class AssetKeyTree(BaseHandler):
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        key_list = []
        with DBContext('w') as session:
            if self.is_superuser == 0:
                idc_data = session.query(AssetSnmpKey).order_by(AssetSnmpKey.id)
            else:
                idc_data = session.query(AssetSnmpKey).filter(AssetSnmpKey.team_id == team_id)

        for data in idc_data:
            data_dict = model_to_dict(data)
            arr = {}
            arr['id'] = data_dict['id']
            arr['name'] = str(data_dict['name'])
            key_list.append(arr)
        return self.write(dict(code=0, msg='获取成功', data=key_list))


# 设备管理类
class AssetDevice(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default="888", strip=True)
        limit_start = (int(page_size) - 1) * int(limit)

        tag = self.get_argument('tag', default=None, strip=True)
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        user_id = int(self.get_secure_cookie("user_id"))
        category_list = []
        count = 0
        with DBContext('w') as session:
            if self.is_superuser == 0:
                if tag:
                    if key == 'name':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.name.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.name.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id == tag).count()
                    elif key == 'server_name':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.server_name.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.server_name.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id == tag).count()
                    elif key == 'ip':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.ip.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.ip.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id == tag).count()
                    elif key == 'port':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.port.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.port.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id == tag).count()
                    elif key == 'category_id':
                        category_data = session.query(AssetSnmpCategory).filter(
                            or_(AssetSnmpCategory.name.like('%{}%'.format(value)))).all()
                        c_id = []
                        if category_data:
                            for i in category_data:
                                c_id.append(i.id)
                        if c_id:
                            idc_data = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.category_id.in_(c_id)).filter(
                                AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.category_id.in_(c_id)).filter(
                                AssetSnmpDevice.tag_id == tag).count()
                        else:
                            idc_data = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.tag_id == tag).count()
                    else:
                        idc_data = session.query(AssetSnmpDevice).filter(
                            AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            AssetSnmpDevice.tag_id == tag).count()
                else:
                    if key == 'name':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.name.like('%{}%'.format(value)))).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.name.like('%{}%'.format(value)))).count()
                    elif key == 'server_name':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.server_name.like('%{}%'.format(value)))).order_by(
                            AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.server_name.like('%{}%'.format(value)))).count()
                    elif key == 'ip':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.ip.like('%{}%'.format(value)))).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.ip.like('%{}%'.format(value)))).count()
                    elif key == 'port':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.port.like('%{}%'.format(value)))).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.port.like('%{}%'.format(value)))).count()
                    elif key == 'category_id':
                        category_data = session.query(AssetSnmpCategory).filter(
                            or_(AssetSnmpCategory.name.like('%{}%'.format(value)))).all()
                        c_id = []
                        if category_data:
                            for i in category_data:
                                c_id.append(i.id)
                        if c_id:
                            idc_data = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.category_id.in_(c_id)).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.category_id.in_(c_id)).count()
                        else:
                            idc_data = session.query(AssetSnmpDevice).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).count()
                    else:
                        idc_data = session.query(AssetSnmpDevice).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).count()
            else:
                if tag:
                    try:
                        if key == 'name':
                            idc_data = session.query(AssetSnmpDevice).filter(
                                or_(AssetSnmpDevice.name.like('%{}%'.format(value)))).filter(
                                AssetSnmpDevice.tag_id == tag, AssetSnmpDevice.team_id == team_id).order_by(
                                AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                or_(AssetSnmpDevice.name.like('%{}%'.format(value)))).filter(
                                AssetSnmpDevice.tag_id == tag, AssetSnmpDevice.team_id == team_id).count()
                        elif key == 'server_name':
                            idc_data = session.query(AssetSnmpDevice).filter(
                                or_(AssetSnmpDevice.server_name.like('%{}%'.format(value)))).filter(
                                AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                or_(AssetSnmpDevice.server_name.like('%{}%'.format(value)))).filter(
                                AssetSnmpDevice.tag_id == tag).count()
                        elif key == 'ip':
                            idc_data = session.query(AssetSnmpDevice).filter(
                                or_(AssetSnmpDevice.ip.like('%{}%'.format(value)))).filter(
                                AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                or_(AssetSnmpDevice.ip.like('%{}%'.format(value)))).filter(
                                AssetSnmpDevice.tag_id == tag).count()
                        elif key == 'port':
                            idc_data = session.query(AssetSnmpDevice).filter(
                                or_(AssetSnmpDevice.port.like('%{}%'.format(value)))).filter(
                                AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                or_(AssetSnmpDevice.port.like('%{}%'.format(value)))).filter(
                                AssetSnmpDevice.tag_id == tag).count()
                        elif key == 'category_id':
                            category_data = session.query(AssetSnmpCategory).filter(
                                or_(AssetSnmpCategory.name.like('%{}%'.format(value)))).all()
                            c_id = []
                            if category_data:
                                for i in category_data:
                                    c_id.append(i.id)
                            if c_id:
                                idc_data = session.query(AssetSnmpDevice).filter(
                                    AssetSnmpDevice.category_id.in_(c_id)).filter(
                                    AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                                    limit_start).limit(int(limit))
                                count = session.query(AssetSnmpDevice).filter(
                                    AssetSnmpDevice.category_id.in_(c_id)).filter(
                                    AssetSnmpDevice.tag_id == tag).count()
                            else:
                                idc_data = session.query(AssetSnmpDevice).filter(
                                    AssetSnmpDevice.tag_id == tag).order_by(AssetSnmpDevice.id).offset(
                                    limit_start).limit(int(limit))
                                count = session.query(AssetSnmpDevice).filter(
                                    AssetSnmpDevice.tag_id == tag).count()
                        else:
                            idc_data = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.tag_id == tag, AssetSnmpDevice.team_id == team_id).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.tag_id == tag, AssetSnmpDevice.team_id == team_id).count()
                    except:
                        idc_data = None
                else:
                    tag_data = session.query(AssetSnmpTag).filter(AssetSnmpTag.team_id == team_id).filter(
                        func.find_in_set(user_id, AssetSnmpTag.users)).all()
                    tag_id = []
                    if tag_data:
                        for i in tag_data:
                            tag_id.append(i.id)
                    if key == 'name':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.name.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id.in_(tag_id)).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.name.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id.in_(tag_id)).count()
                    elif key == 'server_name':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.server_name.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id.in_(tag_id)).order_by(
                            AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.server_name.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id.in_(tag_id)).count()
                    elif key == 'ip':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.ip.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id.in_(tag_id)).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.ip.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id.in_(tag_id)).count()
                    elif key == 'port':
                        idc_data = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.port.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id.in_(tag_id)).order_by(AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(
                            or_(AssetSnmpDevice.port.like('%{}%'.format(value)))).filter(
                            AssetSnmpDevice.tag_id.in_(tag_id)).count()
                    elif key == 'category_id':
                        category_data = session.query(AssetSnmpCategory).filter(
                            or_(AssetSnmpCategory.name.like('%{}%'.format(value)))).all()
                        c_id = []
                        if category_data:
                            for i in category_data:
                                c_id.append(i.id)
                        if c_id:
                            idc_data = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.category_id.in_(c_id)).filter(
                                AssetSnmpDevice.tag_id.in_(tag_id)).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.category_id.in_(c_id)).filter(
                                AssetSnmpDevice.tag_id.in_(tag_id)).count()
                        else:
                            idc_data = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.tag_id.in_(tag_id)).order_by(AssetSnmpDevice.id).offset(
                                limit_start).limit(int(limit))
                            count = session.query(AssetSnmpDevice).filter(
                                AssetSnmpDevice.tag_id.in_(tag_id)).count()
                    else:
                        idc_data = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.tag_id.in_(tag_id)).order_by(
                            AssetSnmpDevice.id).offset(
                            limit_start).limit(int(limit))
                        count = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.tag_id.in_(tag_id)).count()
        if idc_data:
            for data in idc_data:
                data_dict = model_to_dict(data)
                with DBContext('w') as session:
                    if data_dict['category_id']:
                        category = session.query(AssetSnmpCategory).filter(AssetSnmpCategory.id == int(data_dict['category_id'])).first()
                        if category:
                            data_dict['category_name'] = str(category.name)
                        else:
                            data_dict['category_name'] = ""
                    else:
                        data_dict['category_name'] = ""

                data_dict['createtime'] = str(data_dict['createtime'])
                category_list.append(data_dict)
        return self.write(dict(code=0, msg='获取成功', data=category_list, count=count))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        name = data.get('name', None)
        ip = data.get('ip', None)
        port = data.get('port', '161')
        tag_id = data.get('tag_id', None)
        category_id = data.get('category_id', None)
        key_id = data.get('key_id', None)
        team_id = int(self.get_secure_cookie("teams"))
        if not ip:
            return self.write(dict(code=-2, msg='关键参数不能为空'))

        with DBContext('w', None, True) as session:
            server_name = ""
            status = 2
            error = ""
            # 若绑定凭证，则尝试连接并获取设备名保存到数据库内
            if key_id:
                key_info = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == int(key_id)).first()
                if key_info:
                    version = int(key_info.agreement)
                    try:
                        if version != 3:
                            community = key_info.community if key_info.community else "public"
                            server_name = str(
                                getSnmp.getSnmpMib(int(key_info.agreement), 'SNMPv2-MIB', 'sysName', ip, port,
                                                   community))
                            if server_name == 'None' or server_name == None:
                                status = 2
                            else:
                                status = 1
                        else:
                            user = key_info.user if key_info.user else "admin"
                            authpwd = key_info.authpwd if key_info.authpwd else None
                            privpwd = key_info.privpwd if key_info.privpwd else None
                            auth_protocol = key_info.authkey if key_info.authkey else None
                            priv_protocol = key_info.privkey if key_info.privkey else None
                            server_name = str(
                                getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, 'public', user, authpwd,
                                                   privpwd, auth_protocol, priv_protocol))
                            if server_name == 'None' or server_name == None:
                                status = 2
                            else:
                                status = 1
                    except Exception as e:
                        error = str(e)
                        server_name = ""
            new = AssetSnmpDevice(name=name, ip=ip, port=port, tag_id=tag_id, category_id=category_id,
                                  key_id=key_id, team_id=team_id, server_name=server_name, status=status)
            session.add(new)
            session.flush()
            device_id = new.id
            if error:
                logs = AssetSnmpLog(error=error, device_id=device_id, code='连接')
                session.add(logs)
        return self.write(dict(code=0, msg='添加成功', error=str(error)))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        name = data.get('name', None)
        ip = data.get('ip', None)
        port = data.get('port', '161')
        tag_id = data.get('tag_id', None)
        category_id = data.get('category_id', None)
        key_id = data.get('key_id', None)

        if not id or not ip:
            return self.write(dict(code=-2, msg='关键参数不能为空'))
        # 判断仪表盘内是否使用该设备：
        with DBContext('r') as session:
            is_use = session.query(AssetSnmpKanban).filter(func.find_in_set(id, AssetSnmpKanban.device_id)).first()
            if is_use:
                return self.write(dict(code=-2, msg='已有看板使用该设备，请勿修改'))
        with DBContext('w', None, True) as session:
            server_name = ""
            status = 2
            error = ""
            # 若绑定凭证，则尝试连接并获取设备名保存到数据库内
            if key_id:
                key_info = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == int(key_id)).first()
                if key_info:
                    version = int(key_info.agreement)
                    try:
                        if version != 3:
                            community = key_info.community if key_info.community else "public"
                            server_name = str(
                                getSnmp.getSnmpMib(int(key_info.agreement), 'SNMPv2-MIB', 'sysName', ip, port,
                                                   community))
                            if server_name == 'None' or server_name == None:
                                status = 2
                            else:
                                status = 1
                        else:
                            user = key_info.user if key_info.user else "admin"
                            authpwd = key_info.authpwd if key_info.authpwd else None
                            privpwd = key_info.privpwd if key_info.privpwd else None
                            auth_protocol = key_info.authkey if key_info.authkey else None
                            priv_protocol = key_info.privkey if key_info.privkey else None
                            server_name = str(
                                getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, 'public', user, authpwd,
                                                   privpwd, auth_protocol, priv_protocol))
                            if server_name == 'None' or server_name == None:
                                status = 2
                            else:
                                status = 1
                    except Exception as e:
                        server_name = ""
                        error = str(e)
                        logs = AssetSnmpLog(error=str(e), device_id=id, code='连接')
                        session.add(logs)
        update_info = {
            "name": name,
            "ip": ip,
            "port": port,
            "tag_id": tag_id,
            "category_id": category_id,
            "key_id": key_id,
            "server_name": server_name,
            "status": status
        }

        with DBContext('w', None, True) as session:
            session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).update(update_info)

        self.write(dict(code=0, msg='更新成功', error=str(error)))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id')
        id_list = data.get('id_list')
        # 判断仪表盘内是否使用该设备：
        with DBContext('r') as session:
            is_use = session.query(AssetSnmpKanban).filter(func.find_in_set(id, AssetSnmpKanban.device_id)).first()
            if is_use:
                return self.write(dict(code=-2, msg='已有看板使用该设备，请勿删除'))
        with DBContext('w', None, True) as session:
            if id:
                session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).delete(synchronize_session=False)
            elif id_list:
                for i in id_list:
                    session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == i).delete(synchronize_session=False)
            else:
                return self.write(dict(code=1, msg='删除失败'))

        self.write(dict(code=0, msg='删除成功'))


# 获取设备概况信息
class AssetGetSurvey(BaseHandler):
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        error = ""
        try:
            with DBContext('w', None, True) as session:
                status = 2
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device:
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            # 判断设备连接状态
                            try:
                                SysStatus = str(
                                    getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, community))
                                if SysStatus != 'None':
                                    status = 1
                                    # 获取系统基本信息
                                    try:
                                        SysDesc = str(
                                            getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysDescr', ip, port, community))
                                    except:
                                        SysDesc = None
                                    # 接口数
                                    try:
                                        interface = str(
                                            (getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifNumber', ip, port, community))[
                                                0])
                                    except:
                                        interface = None
                                    # cpu大小
                                    try:
                                        cpu = len(
                                            getSnmp.getSnmpWalk(version, 'HOST-RESOURCES-MIB', 'hrProcessorLoad', ip,
                                                                port, community))
                                        if cpu == 0:
                                            cpu = None
                                    except:
                                        cpu = None
                                    # 内存大小
                                    try:
                                        m_res = int((getSnmp.getSnmpWalk(version, 'HOST-RESOURCES-MIB', 'hrMemorySize',
                                                                         ip, port, community))[0])
                                        if m_res:
                                            memory = str(math.ceil(m_res / 1024 / 1024)) + 'G'
                                        else:
                                            memory = None
                                    except:
                                        memory = None
                            except:
                                SysStatus = None

                            # 磁盘大小
                            disk = None
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            # 判断设备连接状态
                            try:
                                SysStatus = str(
                                    getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, 'public', user,
                                                       authpwd, privpwd, auth_protocol, priv_protocol))
                                if SysStatus != 'None':
                                    status = 1
                                    # 获取系统基本信息
                                    try:
                                        SysDesc = str(
                                            getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysDescr', ip, port, 'public',
                                                               user, authpwd, privpwd, auth_protocol, priv_protocol))
                                    except:
                                        SysDesc = None
                                    # 接口数
                                    try:
                                        interface = int((getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifNumber', ip, port,
                                                                             'public', user, authpwd, privpwd,
                                                                             auth_protocol, priv_protocol))[0])
                                    except:
                                        interface = None
                                    # cpu大小
                                    try:
                                        cpu = len(
                                            getSnmp.getSnmpWalk(version, 'HOST-RESOURCES-MIB', 'hrProcessorLoad', ip,
                                                                port, 'public', user, authpwd, privpwd, auth_protocol,
                                                                priv_protocol))
                                        if cpu == 0:
                                            cpu = None
                                    except Exception as e:
                                        cpu = None
                                    # 内存大小
                                    try:
                                        m_res = int((getSnmp.getSnmpWalk(version, 'HOST-RESOURCES-MIB', 'hrMemorySize',
                                                                         ip, port, 'public', user, authpwd, privpwd,
                                                                         auth_protocol, priv_protocol))[0])
                                        if m_res:
                                            memory = str(math.ceil(m_res / 1024 / 1024)) + 'G'
                                        else:
                                            memory = None
                                    except:
                                        memory = None
                            except:
                                SysStatus = None

                            # 磁盘大小
                            disk = None
                        update_info = {
                            "SysDesc": SysDesc,
                            "interface": interface,
                            "cpu": cpu,
                            "memory": memory,
                            "disk": disk,
                            "status": status,
                        }
                        session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).update(update_info)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', error=error))


# 获取设备详情信息
class AssetDeviceDetails(BaseHandler):
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        # data = json.loads(self.request.body.decode("utf-8"))
        # id = data.get('id', None)
        error = ""
        res = {}
        try:
            with DBContext('w', None, True) as session:
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device:
                    res['ip'] = device.ip
                    res['status'] = device.status
                    res['cpu'] = device.cpu
                    res['memory'] = device.memory
                    res['interface'] = device.interface
                    res['SysDesc'] = device.SysDesc
                    res['category'] = None
                    res['category_id'] = int(device.category_id)
                    res['tag'] = None
                    try:
                        if device.interface:
                            res['interface'] = int(device.interface)
                        else:
                            res['interface'] = 0
                    except:
                        res['interface'] = 0
                    if device.category_id:
                        category = session.query(AssetSnmpCategory).filter(
                            AssetSnmpCategory.id == device.category_id).first()
                        res['category'] = category.name if category.name else None
                    if device.tag_id:
                        tag = session.query(AssetSnmpTag).filter(AssetSnmpTag.id == device.tag_id).first()
                        res['tag'] = tag.name if tag.name else None
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))


# 获取设备可用性信息
class AssetDeviceUsability(BaseHandler):
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        error = ""
        res = []
        try:
            today = datetime.date.today()
            start = str(today) + ' 00:00:00'
            end = str(today) + ' 23:59:59'
            with DBContext('w', None, True) as session:
                device_log = session.query(AssetSnmpLog).filter(AssetSnmpLog.device_id == id,
                                                                AssetSnmpLog.code == 'ClientDI').filter(
                    between(AssetSnmpLog.createtime, str(start), str(end))).all()
                if device_log:
                    for i in device_log:
                        arr = {}
                        arr['time'] = str(i.createtime)
                        arr['error'] = str(i.error)
                        res.append(arr)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))


# 获取设备接口总信息
class AssetDeviceInterface(BaseHandler):
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        error = ""
        res = []
        status = 2
        try:
            with DBContext('w', None, True) as session:
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device:
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            # 判断设备连接状态
                            try:
                                SysStatus = str(
                                    getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, community))
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                            # 获取接口信息
                            try:
                                interface = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifName', ip, port, community)
                                status = 1
                            except:
                                interface = None
                            # 获取接口类型
                            try:
                                interfaceType = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifType', ip, port, community)
                            except:
                                interfaceType = None
                            # 获取接口索引
                            try:
                                interfaceIndex = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifIndex', ip, port, community)
                            except:
                                interfaceIndex = None

                            # 获取接口状态
                            try:
                                interfaceStatus = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifOperStatus', ip, port,
                                                                      community)
                            except:
                                interfaceStatus = None
                            # 获取接口接收字节
                            try:
                                interfaceIn = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifInOctets', ip, port, community)
                            except:
                                interfaceIn = None
                            # 获取接口发送字节
                            try:
                                interfaceOut = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifOutOctets', ip, port,
                                                                   community)
                            except:
                                interfaceOut = None
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            # 判断设备连接状态
                            try:
                                SysStatus = getSnmp.getSnmpWalk(version, 'SNMPv2-MIB', 'sysName', ip, port, 'public',
                                                                user, authpwd, privpwd, auth_protocol, priv_protocol)
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                            # 获取接口信息
                            try:
                                interface = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifName', ip, port, 'public', user,
                                                                authpwd, privpwd, auth_protocol, priv_protocol)
                                status = 1
                            except:
                                interface = None
                            # 获取接口类型
                            try:
                                interfaceType = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifType', ip, port, 'public',
                                                                    user, authpwd, privpwd, auth_protocol,
                                                                    priv_protocol)
                            except:
                                interfaceType = None
                            # 获取接口索引
                            try:
                                interfaceIndex = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifIndex', ip, port, 'public',
                                                                     user, authpwd, privpwd, auth_protocol,
                                                                     priv_protocol)
                            except:
                                interfaceIndex = None
                            # 获取接口状态
                            try:
                                interfaceStatus = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifOperStatus', ip, port,
                                                                      'public', user, authpwd, privpwd, auth_protocol,
                                                                      priv_protocol)
                            except:
                                interfaceStatus = None
                            # 获取接口接收字节
                            try:
                                interfaceIn = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifInOctets', ip, port, 'public',
                                                                  user, authpwd, privpwd, auth_protocol, priv_protocol)
                            except:
                                interfaceIn = None
                            # 获取接口发送字节
                            try:
                                interfaceOut = getSnmp.getSnmpWalk(version, 'IF-MIB', 'ifOutOctets', ip, port, 'public',
                                                                   user, authpwd, privpwd, auth_protocol, priv_protocol)
                            except:
                                interfaceOut = None
                        update_info = {
                            "status": status,
                        }
                        session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).update(update_info)
                        # 整合数据
                        if interface:
                            for i in range(len(interface)):
                                arr = {}
                                arr['interface'] = interface[i]
                                try:
                                    arr['type'] = interfaceType[i]
                                except:
                                    arr['type'] = ""
                                try:
                                    arr['index'] = interfaceIndex[i]
                                except:
                                    arr['index'] = ""
                                try:
                                    arr['status'] = interfaceStatus[i]
                                except:
                                    arr['status'] = ""
                                try:
                                    arr['in'] = interfaceIn[i]
                                except:
                                    arr['in'] = ""
                                try:
                                    arr['out'] = interfaceOut[i]
                                except:
                                    arr['out'] = ""
                                res.append(arr)
                        SnmpInterface = session.query(AssetSnmpInterface).filter(
                            AssetSnmpInterface.device_id == id).first()
                        if SnmpInterface:
                            session.query(AssetSnmpInterface).filter(AssetSnmpInterface.device_id == id).update(
                                {'result': json.dumps(res)})
                        else:
                            new_res = AssetSnmpInterface(device_id=id, result=json.dumps(res))
                            session.add(new_res)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error, status=status))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        res = 0
        status = 2
        result = []
        try:
            with DBContext('w', None, True) as session:
                # 判断连接状态
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device:
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            # 判断设备连接状态
                            try:
                                SysStatus = str(
                                    getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, community))
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            # 判断设备连接状态
                            try:
                                SysStatus = getSnmp.getSnmpWalk(version, 'SNMPv2-MIB', 'sysName', ip, port, 'public',
                                                                user, authpwd, privpwd, auth_protocol, priv_protocol)
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                SnmpInterface = session.query(AssetSnmpInterface).filter(AssetSnmpInterface.device_id == id).first()
                if SnmpInterface:
                    res = 1
                    result = json.loads(SnmpInterface.result)
        except:
            res = 0
        return self.write(dict(code=0, msg='获取成功', data=res, status=status, result=result))


# 获取设备接口总信息-2
class AssetDeviceInterfaceB(BaseHandler):
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        code = self.get_argument('code', default=None, strip=True)
        error = ""
        res = []
        interface = []
        status = 2
        try:
            with DBContext('w', None, True) as session:
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device:
                    status = device.status
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            if status == 1:
                                # 获取接口信息
                                try:
                                    interface = getSnmp.getSnmpWalk(version, 'IF-MIB', code, ip, port, community)
                                    status = 1
                                except:
                                    interface = []
                            else:
                                interface = []
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            if status == 1:
                                # 获取接口信息
                                try:
                                    interface = getSnmp.getSnmpWalk(version, 'IF-MIB', code, ip, port, 'public', user,
                                                                    authpwd, privpwd, auth_protocol, priv_protocol)
                                    status = 1
                                except:
                                    interface = []
                            else:
                                interface = []

                        # update_info = {
                        #     "status": status,
                        # }
                        # session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).update(update_info)
                        res = interface
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error, status=status))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        res = 0
        status = 2
        result = []
        try:
            with DBContext('w', None, True) as session:
                # 判断连接状态
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device:
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            # 判断设备连接状态
                            try:
                                SysStatus = str(
                                    getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, community))
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            # 判断设备连接状态
                            try:
                                SysStatus = getSnmp.getSnmpWalk(version, 'SNMPv2-MIB', 'sysName', ip, port, 'public',
                                                                user, authpwd, privpwd, auth_protocol, priv_protocol)
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                SnmpInterface = session.query(AssetSnmpInterface).filter(AssetSnmpInterface.device_id == id,
                                                                         AssetSnmpInterface.type == 'interface').first()
                if SnmpInterface:
                    res = 1
                    result = json.loads(SnmpInterface.result)
        except:
            res = 0
        return self.write(dict(code=0, msg='获取成功', data=res, status=status, result=result))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        data = data.get('result', None)
        try:
            with DBContext('w', None, True) as session:
                SnmpInterface = session.query(AssetSnmpInterface).filter(AssetSnmpInterface.device_id == id,
                                                                         AssetSnmpInterface.type == 'interface').first()
                if SnmpInterface:
                    session.query(AssetSnmpInterface).filter(AssetSnmpInterface.device_id == id,
                                                             AssetSnmpInterface.type == 'interface').update(
                        {'result': str(data), 'type': 'interface'})
                else:
                    new_res = AssetSnmpInterface(device_id=id, result=str(data), type='interface')
                    session.add(new_res)
        except:
            pass
        return self.write(dict(code=0, msg='保存成功'))


# 获取设备进程信息
class AssetDeviceProcess(BaseHandler):
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        code = self.get_argument('code', default=None, strip=True)
        error = ""
        res = []
        status = 2
        try:
            with DBContext('w', None, True) as session:
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device:
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            # 判断设备连接状态
                            try:
                                SysStatus = str(
                                    getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, community))
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                            # 获取接口信息
                            try:
                                info = getSnmp.getSnmpWalk(version, 'HOST-RESOURCES-MIB', code, ip, port, community)
                                status = 1
                            except:
                                info = []
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            # 判断设备连接状态
                            try:
                                SysStatus = getSnmp.getSnmpWalk(version, 'SNMPv2-MIB', 'sysName', ip, port, 'public',
                                                                user, authpwd, privpwd, auth_protocol, priv_protocol)
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                            # 获取接口信息
                            try:
                                info = getSnmp.getSnmpWalk(version, 'HOST-RESOURCES-MIB', code, ip, port, 'public',
                                                           user, authpwd, privpwd, auth_protocol, priv_protocol)
                                status = 1
                            except:
                                info = []

                        res = info
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error, status=status))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        res = 0
        status = 2
        result = []
        try:
            with DBContext('w', None, True) as session:
                # 判断连接状态
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device:
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            # 判断设备连接状态
                            try:
                                SysStatus = str(
                                    getSnmp.getSnmpMib(version, 'SNMPv2-MIB', 'sysName', ip, port, community))
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            # 判断设备连接状态
                            try:
                                SysStatus = getSnmp.getSnmpWalk(version, 'SNMPv2-MIB', 'sysName', ip, port, 'public',
                                                                user, authpwd, privpwd, auth_protocol, priv_protocol)
                                if SysStatus != 'None':
                                    status = 1
                            except:
                                SysStatus = None
                SnmpInterface = session.query(AssetSnmpInterface).filter(AssetSnmpInterface.device_id == id,
                                                                         AssetSnmpInterface.type == 'soft').first()
                if SnmpInterface:
                    res = 1
                    result = json.loads(SnmpInterface.result)
        except:
            res = 0
        return self.write(dict(code=0, msg='获取成功', data=res, status=status, result=result))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        data = data.get('result', None)
        try:
            with DBContext('w', None, True) as session:
                SnmpInterface = session.query(AssetSnmpInterface).filter(AssetSnmpInterface.device_id == id).first()
                if SnmpInterface:
                    session.query(AssetSnmpInterface).filter(AssetSnmpInterface.device_id == id,
                                                             AssetSnmpInterface.type == 'soft').update(
                        {'result': str(data), 'type': 'soft'})
                else:
                    new_res = AssetSnmpInterface(device_id=id, result=str(data))
                    session.add(new_res)
        except:
            pass
        return self.write(dict(code=0, msg='保存成功'))


# 获取MIB库列表
class AssetMib(BaseHandler):
    def get(self, *args, **kwargs):
        error = ""
        res = []
        try:
            with DBContext('w', None, True) as session:
                mib = session.query(AssetSnmpMib).all()
                for i in mib:
                    arr = {}
                    arr['id'] = int(i.id)
                    arr['name'] = str(i.name)
                    res.append(arr)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))


# 仪表盘列表类
class AssetDashboards(BaseHandler):
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        user_id = int(self.get_secure_cookie("user_id"))
        error = ""
        res = []
        try:
            with DBContext('w', None, True) as session:
                if self.is_superuser == 0:
                    dashboards = session.query(AssetSnmpDashboards).filter(AssetSnmpDashboards.team_id == team_id).all()
                else:
                    tag_data = session.query(AssetSnmpTag).filter(AssetSnmpTag.team_id == team_id).filter(
                        func.find_in_set(user_id, AssetSnmpTag.users)).all()
                    tag_id = []
                    if tag_data:
                        for i in tag_data:
                            tag_id.append(i.id)

                    device_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.tag_id.in_(tag_id)).all()
                    dev_id = []
                    if device_info:
                        for i in device_info:
                            dev_id.append(i.id)

                    dashboards = session.query(AssetSnmpDashboards).filter(AssetSnmpDashboards.team_id == team_id).filter(AssetSnmpDashboards.device_id.in_(dev_id)).all()
                for i in dashboards:
                    arr = {}
                    arr['id'] = int(i.id)
                    if i.name:
                        name = str(i.name)
                        arr['avator'] = name[0]
                    else:
                        arr['avator'] = ''
                    arr['name'] = str(i.name)
                    arr['describe'] = str(i.describe)
                    res.append(arr)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))

    def post(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        data = json.loads(self.request.body.decode("utf-8"))
        name = data.get('name', None)
        describe = data.get('describe', None)
        with DBContext('w', None, True) as session:
            new = AssetSnmpDashboards(name=name, describe=describe, team_id=team_id)
            session.add(new)
        return self.write(dict(code=0, msg='添加成功'))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        name = data.get('name', None)
        describe = data.get('describe', None)
        with DBContext('w', None, True) as session:
            update_info = {
                "name": name,
                "describe": describe,
            }
            session.query(AssetSnmpDashboards).filter(AssetSnmpDashboards.id == id).update(update_info)
        return self.write(dict(code=0, msg='保存成功'))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id')

        with DBContext('w', None, True) as session:
            if id:
                session.query(AssetSnmpDashboards).filter(AssetSnmpDashboards.id == id).delete(synchronize_session=False)
                try:
                    session.query(AssetSnmpKanban).filter(AssetSnmpKanban.dashboard == id).delete(synchronize_session=False)
                except:
                    pass
            else:
                return self.write(dict(code=1, msg='删除失败'))

        self.write(dict(code=0, msg='删除成功'))


# 仪表盘看板类
class AssetDashboardsKanban(BaseHandler):
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        error = ""
        res = 0
        name = ""
        describe = ""
        try:
            with DBContext('w', None, True) as session:
                dashboards = session.query(AssetSnmpDashboards).filter(AssetSnmpDashboards.id == id).first()
                if dashboards:
                    name = dashboards.name
                    describe = dashboards.describe
                if dashboards:
                    kanban = session.query(AssetSnmpKanban).filter(AssetSnmpKanban.dashboard == int(dashboards.id)).order_by(
                        AssetSnmpKanban.save_num.desc()).first()
                    res = kanban.save_num if kanban.save_num else 0
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error, name=name, describe=describe))


# 设备列表
class AssetDeviceList(BaseHandler):
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        user_id = int(self.get_secure_cookie("user_id"))
        res = []
        error = ""
        try:
            with DBContext('w', None, True) as session:
                tag_data = session.query(AssetSnmpTag).filter(AssetSnmpTag.team_id == team_id).filter(
                    func.find_in_set(user_id, AssetSnmpTag.users)).all()
                tag_id = []
                if tag_data:
                    for i in tag_data:
                        tag_id.append(i.id)
                if self.is_superuser == 0:
                    idc_data = session.query(AssetSnmpDevice).order_by(AssetSnmpDevice.ip).all()
                else:
                    idc_data = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.tag_id.in_(tag_id)).order_by(AssetSnmpDevice.ip).all()
                if idc_data:
                    for i in idc_data:
                        arr = {}
                        arr['id'] = int(i.id)
                        arr['name'] = i.name
                        arr['ip'] = i.ip
                        res.append(arr)
        except Exception as e:
            error = str(e)
            pass
        return self.write(dict(code=0, msg='获取成功', data=res))


# 模板列表
class AssetTempList(BaseHandler):
    def get(self, *args, **kwargs):
        code = self.get_argument('code', default=None, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        res = []
        error = ""
        try:
            with DBContext('w', None, True) as session:
                if code:
                    idc_data = session.query(AssetSnmpTemp).all()
                else:
                    idc_data = session.query(AssetSnmpTemp).all()
                if idc_data:
                    for i in idc_data:
                        arr = {}
                        arr['id'] = int(i.id)
                        arr['name'] = i.name
                        arr['request_type'] = i.request_type
                        res.append(arr)
        except Exception as e:
            error = str(e)
            pass
        return self.write(dict(code=0, msg='获取成功', data=res))


# 表格图形
class AssetTableChart(BaseHandler):
    def get(self, *args, **kwargs):
        device_id = self.get_argument('device_id', default=None, strip=True)
        template_id = self.get_argument('template_id', default=None, strip=True)
        interval = self.get_argument('interval', default=10, strip=True)
        if device_id is None:
            return self.write(dict(code=2, msg='请选择设备', data={}))
        if template_id is None:
            return self.write(dict(code=2, msg='请选择模板', data={}))
        res = {}
        error = ""
        # oid/mib
        type = 1
        mib = None
        mib_id = None
        oid = None
        unit = ''

        symbol = None
        data_type = 'str'
        num = 0
        try:
            with DBContext('w', None, True) as session:
                if template_id:
                    temp_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == template_id).first()
                    if temp_info:
                        if temp_info.request_type != 'GET':
                            return self.write(dict(code=3, msg='列表类型仅支持GET请求类型的模板，请重新选择模板', data={}))
                        else:
                            # 1为oid请求，2为mib请求
                            type = temp_info.type
                            unit = temp_info.unit if str(temp_info.unit) else ''

                            num = temp_info.num if str(temp_info.num) else 0
                            symbol = temp_info.symbol if str(temp_info.symbol) else None
                            data_type = temp_info.data_type if str(temp_info.data_type) else 'int'
                            if type == 2:
                                mib_info = session.query(AssetSnmpMib).filter(
                                    AssetSnmpMib.id == temp_info.mib_hub).first()
                                mib = mib_info.name if str(mib_info.name) else None
                                mib_id = str(temp_info.mib)
                            else:
                                oid = temp_info.oid if str(temp_info.oid) else None
                if device_id:
                    id = int(device_id)
                    name = ""
                    result = ""
                    device_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                    if device_info:
                        name = device_info.name
                        ip = device_info.ip
                        port = device_info.port
                        key_info = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device_info.key_id).first()
                        version = int(key_info.agreement) if key_info.agreement else 2
                        pwd = key_info.community if key_info.community else "public"
                        user = key_info.user if key_info.user else "admin"
                        authpwd = key_info.authpwd if key_info.authpwd else None
                        privpwd = key_info.privpwd if key_info.privpwd else None
                        auth_protocol = key_info.authkey if key_info.authkey else None
                        priv_protocol = key_info.privkey if key_info.privkey else None
                        status = device_info.status
                        result = ""
                        if status == 1:
                            if version != 3:
                                if type == 2:
                                    try:
                                        result = str(getSnmp.getSnmpMib(version, mib, mib_id, ip, port, pwd))
                                    except:
                                        result = ""
                                else:
                                    try:
                                        result = str(getSnmp.getSnmpOid(version, oid, ip, port, pwd))
                                    except:
                                        result = ""
                            else:
                                if type == 2:
                                    try:
                                        result = str(
                                            getSnmp.getSnmpMib(version, mib, mib_id, ip, port, 'public', user, authpwd,
                                                               privpwd, auth_protocol, priv_protocol))
                                    except:
                                        result = ""
                                else:
                                    try:
                                        result = str(
                                            getSnmp.getSnmpOid(version, oid, ip, port, 'public', user, authpwd, privpwd,
                                                               auth_protocol, priv_protocol))
                                    except:
                                        result = ""

                    res['name'] = name
                    # t_id = 'data'+str(template_id)
                    if str(result).isnumeric() == True:
                        # 运算结果-----------------
                        try:
                            if data_type == 'int':
                                result = int(result)
                            elif data_type == 'float':
                                result = round(result, 2)
                            else:
                                result = int(result)
                        except:
                            result = 0
                        try:
                            if symbol == '+':
                                result = result + float(num)
                            elif symbol == '-':
                                result = result - float(num)
                            elif symbol == '*':
                                result = result * float(num)
                            elif symbol == '/':
                                result = result / float(num)
                            elif symbol == '%':
                                result = result % float(num)
                            else:
                                result = result
                        except:
                            result = result
                    if result == 'None':
                        result = '-'
                    else:
                        if result:
                            result = str(result) + ' ' + str(unit)
                        else:
                            result = '-'
                    # 测试数据
                    # result = round(random.uniform(5, 100), 2)
                    res['res'] = result
                    res['temp'] = template_id
                    res['type'] = 2

        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))


# 表格表头
class AssetTableHeader(BaseHandler):
    def get(self, *args, **kwargs):
        # data = json.loads(self.request.body.decode("utf-8"))
        template_id = self.get_argument('template_id', default=None, strip=True)
        template_id = json.loads(template_id)
        res = []
        error = ""
        num = 0
        try:
            with DBContext('w', None, True) as session:
                if template_id:
                    for i in template_id:
                        temp_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == int(i)).first()
                        arr = {}
                        arr['title'] = '数值' + str(num)
                        arr['key'] = 'data' + str(num)
                        arr['align'] = 'center'
                        num += 1
                        if temp_info:
                            arr['title'] = temp_info.name
                            arr['key'] = 'data' + str(i)
                        res.append(arr)

        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=template_id))


# 列表图形
class AssetListChart(BaseHandler):
    _thread_pool = ThreadPoolExecutor(10)

    @run_on_executor(executor='_thread_pool')
    def get_chart(self, device_id, template_id):
        if device_id is None:
            return self.write(dict(code=2, msg='请选择设备', data={}))
        if template_id is None:
            return self.write(dict(code=2, msg='请选择模板', data={}))
        res = []
        error = ""
        type = 1
        mib = None
        mib_id = None
        oid = None
        unit = ''

        symbol = None
        data_type = 'str'
        num = 0
        try:
            with DBContext('w', None, True) as session:
                if template_id:
                    temp_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == template_id).first()
                    if temp_info:
                        if temp_info.request_type != 'WALK':
                            return self.write(dict(code=3, msg='列表类型仅支持WALK请求类型的模板，请重新选择模板', data={}))
                        else:
                            # 1为oid请求，2为mib请求
                            type = temp_info.type
                            unit = temp_info.unit if str(temp_info.unit) else ''
                            num = temp_info.num if str(temp_info.num) else 0
                            symbol = temp_info.symbol if str(temp_info.symbol) else None
                            data_type = temp_info.data_type if str(temp_info.data_type) else 'int'
                            if type == 2:
                                mib_info = session.query(AssetSnmpMib).filter(
                                    AssetSnmpMib.id == temp_info.mib_hub).first()
                                mib = mib_info.name if str(mib_info.name) else None
                                mib_id = str(temp_info.mib)
                            else:
                                oid = temp_info.oid if str(temp_info.oid) else None
                if device_id:
                    id = int(device_id)
                    name = ""
                    result = []
                    device_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                    if device_info:
                        name = device_info.name
                        ip = device_info.ip
                        port = device_info.port
                        key_info = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device_info.key_id).first()
                        version = int(key_info.agreement) if key_info.agreement else 2
                        pwd = key_info.community if key_info.community else "public"
                        user = key_info.user if key_info.user else "admin"
                        authpwd = key_info.authpwd if key_info.authpwd else None
                        privpwd = key_info.privpwd if key_info.privpwd else None
                        auth_protocol = key_info.authkey if key_info.authkey else None
                        priv_protocol = key_info.privkey if key_info.privkey else None
                        status = device_info.status
                        result = ""
                        if status == 1:
                            if version != 3:
                                if type == 2:
                                    try:
                                        result = getSnmp.getSnmpWalk(version, mib, mib_id, ip, port, pwd)
                                    except:
                                        result = []
                                else:
                                    try:
                                        result = getSnmp.getSnmpList(version, oid, ip, port, pwd)
                                    except:
                                        result = []
                            else:
                                if type == 2:
                                    try:
                                        result = getSnmp.getSnmpWalk(version, mib, mib_id, ip, port, 'public', user,
                                                                     authpwd, privpwd, auth_protocol, priv_protocol)
                                    except:
                                        result = []
                                else:
                                    try:
                                        result = getSnmp.getSnmpList(version, oid, ip, port, 'public', user, authpwd,
                                                                     privpwd, auth_protocol, priv_protocol)
                                    except:
                                        result = []
                            if result == None:
                                result = []
                    if result:
                        for i in result:
                            if str(i).isnumeric() == True:
                                # 运算结果-----------------
                                try:
                                    if data_type == 'int':
                                        result = int(i)
                                    elif data_type == 'float':
                                        result = round(result, 2)
                                    else:
                                        result = int(result)
                                except:
                                    result = 0
                                try:
                                    if symbol == '+':
                                        result = result + float(num)
                                    elif symbol == '-':
                                        result = result - float(num)
                                    elif symbol == '*':
                                        result = result * float(num)
                                    elif symbol == '/':
                                        result = result / float(num)
                                    elif symbol == '%':
                                        result = result % float(num)
                                    else:
                                        result = result
                                except:
                                    result = result

                                try:
                                    if data_type == 'int':
                                        result = int(result)
                                    elif data_type == 'float':
                                        result = round(result, 2)
                                    else:
                                        result = int(result)
                                except:
                                    result = 0
                                r = str(result) + ' ' + str(unit)
                            else:
                                if i:
                                    r = str(i) + ' ' + str(unit)
                                else:
                                    r = str(i)
                            #测试数据
                            # r = round(random.uniform(0, 100), 2)

                            res.append(r)

        except Exception as e:
            error = str(e)
        return res

    @gen.coroutine
    def get(self, *args, **kwargs):
        device_id = self.get_argument('device_id', default=None, strip=True)
        template_id = self.get_argument('template_id', default=None, strip=True)
        try:
            # 超过120s 返回Timeout
            msg = yield gen.with_timeout(datetime.timedelta(seconds=120), self.get_chart(device_id, template_id),
                                         quiet_exceptions=tornado.gen.TimeoutError)
            return self.write(dict(code=0, msg='获取成功', data=msg,  error=''))
        except gen.TimeoutError:
            return self.write(dict(code=-2, msg='TimeOut'))


# 图表图形
class AssetLineChart(BaseHandler):
    def get(self, *args, **kwargs):
        device_id = self.get_argument('device_id', default=None, strip=True)
        template_id = self.get_argument('template_id', default=None, strip=True)
        interval = self.get_argument('interval', default=10, strip=True)
        if device_id is None:
            return self.write(dict(code=2, msg='请选择设备', data={}))
        if template_id is None:
            return self.write(dict(code=2, msg='请选择模板', data={}))
        res = []
        error = ""
        type = 1
        mib = None
        mib_id = None
        oid = None
        unit = ''
        # 拼接x轴，首位为当前时间 m-s,时长2小时,间隔5分钟
        m = str(datetime.datetime.now().month)
        d = str(datetime.datetime.now().day)
        h = str(datetime.datetime.now().hour)
        mi = str(datetime.datetime.now().minute)
        s = str(datetime.datetime.now().second)
        x = h + ':' + mi
        try:
            with DBContext('w', None, True) as session:
                if template_id:
                    temp_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == template_id).first()
                    if temp_info:
                        if temp_info.request_type != 'WALK':
                            return self.write(dict(code=3, msg='列表类型仅支持GET请求类型的模板，请重新选择模板', data={}))
                        else:
                            # 1为oid请求，2为mib请求
                            type = temp_info.type
                            unit = temp_info.unit if str(temp_info.unit) else ''
                            if type == 2:
                                mib_info = session.query(AssetSnmpMib).filter(
                                    AssetSnmpMib.id == temp_info.mib_hub).first()
                                mib = mib_info.name if str(mib_info.name) else None
                                mib_id = str(temp_info.mib)
                            else:
                                oid = temp_info.oid if str(temp_info.oid) else None
                if device_id:
                    id = int(device_id)
                    name = ""
                    result = []
                    device_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                    if device_info:
                        name = device_info.name
                        ip = device_info.ip
                        port = device_info.port
                        key_info = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device_info.key_id).first()
                        version = int(key_info.agreement) if key_info.agreement else 2
                        pwd = key_info.community if key_info.community else "public"
                        user = key_info.user if key_info.user else "admin"
                        authpwd = key_info.authpwd if key_info.authpwd else None
                        privpwd = key_info.privpwd if key_info.privpwd else None
                        auth_protocol = key_info.authkey if key_info.authkey else None
                        priv_protocol = key_info.privkey if key_info.privkey else None
                        status = device_info.status
                        result = ""
                        if status == 1:
                            if version != 3:
                                if type == 2:
                                    try:
                                        result = getSnmp.getSnmpWalk(version, mib, mib_id, ip, port, pwd)
                                    except:
                                        result = []
                                else:
                                    try:
                                        result = getSnmp.getSnmpList(version, oid, ip, port, pwd)
                                    except:
                                        result = []
                            else:
                                if type == 2:
                                    try:
                                        result = getSnmp.getSnmpWalk(version, mib, mib_id, ip, port, 'public', user,
                                                                     authpwd, privpwd, auth_protocol, priv_protocol)
                                    except:
                                        result = []
                                else:
                                    try:
                                        result = getSnmp.getSnmpList(version, oid, ip, port, 'public', user, authpwd,
                                                                     privpwd, auth_protocol, priv_protocol)
                                    except:
                                        result = []
                            if result == None:
                                result = []
                    if result:
                        for i in result:
                            res.append(i)

        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))


# 图表图形-websocket
class ChartHandler(tornado.websocket.WebSocketHandler):
    waiters = set()  # 定义1个客户端连接池，所有客户端共用1个集合

    # 连接
    def open(self):
        try:
            # info = self.get_argument('info', default=None, strip=True)
            # # 处理接受的数据
            # res = str(info)
            # res = res.split('_')
            # device_id = res[1]
            # temple_id = res[3]
            # interval = res[5]
            # num = 1000
            # if interval:
            #     num = num * int(interval)
            #
            # self.device_id = device_id
            # self.temple_id = temple_id
            # # self.loop = tornado.ioloop.PeriodicCallback(self.check_ten_seconds, 1000,
            # #                                             io_loop=tornado.ioloop.IOLoop.instance())
            # # self.loop.start()
            # self.loop = tornado.ioloop.PeriodicCallback(self.check_msg, num, io_loop=tornado.ioloop.IOLoop.instance())
            # self.loop.start()

            self.waiters.add(self)
        except Exception as e:
            print(e)

    # 发送消息
    def on_message(self, message):  # 接收客户端消息
        try:
            # 处理接受的数据
            res = str(message)
            res = res.split('_')
            device_id = res[1]
            temple_id = res[3]
            interval = res[5]
            num_i = 1000
            if interval:
                num_i = num_i*int(interval)
            else:
                num_i = 1000
            self.check_msg(device_id, temple_id)
            self.loop = tornado.ioloop.PeriodicCallback(lambda: self.check_msg(device_id, temple_id), num_i)
            # self.loop = tornado.ioloop.PeriodicCallback(lambda: self.test_msg(), num_i)
            self.loop.start()

            # self.broadcast(1)  # 把消息广播给所有连接的客户端
            # if message == "system":
            # m = Monitor()
            # data = {"mem": m.mem(), "swap": m.swap(), "cpu": m.cpu(), "disk": m.disk(), "net": m.net(), 'dt': m.dt}
            # self.broadcast(self.waiters, json.dumps(data, ensure_ascii=False))  # 把消息广播给所有连接的客户端
        except Exception as e:
            print(e)

    # 测试数据
    def test_msg(self):
        result = round(random.uniform(0, 100), 2)
        res = json.dumps({'res': result, 'unit': '%'})
        self.write_message(res)

    def check_msg(self, device_id, temple_id):
        mib = None
        mib_id = None
        oid = None
        symbol = None
        data_type = 'int'
        unit = ""
        type = 1
        result = 0
        with DBContext('w', None, True) as session:
            temp_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == int(temple_id)).first()
            if temp_info:
                if temp_info.request_type == 'GET':
                    # 1为oid请求，2为mib请求
                    type = temp_info.type
                    unit = temp_info.unit if str(temp_info.unit) else ''

                    num = temp_info.num if str(temp_info.num) else 0
                    symbol = temp_info.symbol if str(temp_info.symbol) else None
                    data_type = temp_info.data_type if str(temp_info.data_type) else 'int'
                    if type == 2:
                        mib_info = session.query(AssetSnmpMib).filter(AssetSnmpMib.id == temp_info.mib_hub).first()
                        mib = mib_info.name if str(mib_info.name) else None
                        mib_id = str(temp_info.mib)
                    else:
                        oid = temp_info.oid if str(temp_info.oid) else None
            if device_id:
                id = int(device_id)
                device_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                if device_info:
                    ip = device_info.ip
                    port = device_info.port
                    key_info = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device_info.key_id).first()
                    version = int(key_info.agreement) if key_info.agreement else 2
                    pwd = key_info.community if key_info.community else "public"
                    user = key_info.user if key_info.user else "admin"
                    authpwd = key_info.authpwd if key_info.authpwd else None
                    privpwd = key_info.privpwd if key_info.privpwd else None
                    auth_protocol = key_info.authkey if key_info.authkey else None
                    priv_protocol = key_info.privkey if key_info.privkey else None
                    status = device_info.status
                    if status == 1:
                        if version != 3:
                            if type == 2:
                                try:
                                    result = str(getSnmp.getSnmpMib(version, mib, mib_id, ip, port, pwd))
                                except:
                                    pass
                            else:
                                try:
                                    result = str(getSnmp.getSnmpOid(version, oid, ip, port, pwd))
                                except:
                                    pass
                        else:
                            if type == 2:
                                try:
                                    result = str(
                                        getSnmp.getSnmpMib(version, mib, mib_id, ip, port, 'public', user, authpwd,
                                                           privpwd, auth_protocol, priv_protocol))
                                except:
                                    pass
                            else:
                                try:
                                    result = str(
                                        getSnmp.getSnmpOid(version, oid, ip, port, 'public', user, authpwd, privpwd,
                                                           auth_protocol, priv_protocol))
                                except:
                                    pass
                        if result == 'None':
                            result = 0
                        else:
                            if result:
                                result = result
                            else:
                                result = 0
            try:
                if data_type == 'int':
                    result = int(result)
                elif data_type == 'float':
                    result = round(result, 2)
                else:
                    result = int(result)
            except:
                result = 0
            try:
                if symbol == '+':
                    result = result + float(num)
                elif symbol == '-':
                    result = result - float(num)
                elif symbol == '*':
                    result = result * float(num)
                elif symbol == '/':
                    result = result / float(num)
                elif symbol == '%':
                    result = result % float(num)
                else:
                    result = result
            except:
                result = result

            try:
                if data_type == 'int':
                    result = int(result)
                elif data_type == 'float':
                    result = round(result, 2)
                else:
                    result = int(result)
            except:
                result = 0
        res = json.dumps({'res': result, 'unit': unit})
        self.write_message(res)

    # 关闭连接
    def on_close(self):
        try:
            self.waiters.remove(self)
            self.loop.stop()
        except Exception as e:
            print(e)

    # 跨域
    def check_origin(self, origin):
        return True


# 保存仪表盘数据
class AssetSaveDashboards(BaseHandler):
    def post(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        layout = data.get('layout', None)
        save_num = data.get('save_num', 0)
        error = ""
        try:
            if layout:
                info = json.loads(layout)
                type = info.get('type')
                ids = info.get('ids')
                if type == 2:
                    template_id = info.get('temp')
                    template_id = ",".join(str(i) for i in template_id)
                    device_id = info.get('dev')
                    device_id = ",".join(str(i) for i in device_id)
                elif type == 1:
                    template_id = info.get('temp')
                    device_id = info.get('dev')
                elif type == 3:
                    template_id = info.get('temp')
                    template_id = ",".join(str(i) for i in template_id)
                    device_id = info.get('dev')
                elif type == 4:
                    template_id = ''
                    device_id = info.get('dev')
                    device_id = ",".join(str(i) for i in device_id)
                elif type == 5:
                    template_id = ''
                    device_id = info.get('dev')

                interval = info.get('interval')
                name = info.get('name')

                with DBContext('w', None, True) as session:
                    new = AssetSnmpKanban(name=name, device_id=device_id, team_id=team_id, template_id=template_id,
                                          interval=interval, data=layout, type=type, dashboard=id, ids=ids, save_num=save_num)
                    session.add(new)
            else:
                with DBContext('w', None, True) as session:
                    new = AssetSnmpKanban(name=None, device_id=None, team_id=team_id, template_id=None,
                                          interval=None, data=None, type=None, dashboard=id, ids=None, save_num=save_num)
                    session.add(new)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='保存成功'))


# 保存仪表盘的设备数据
class AssetSaveDashboardsDev(BaseHandler):
    def post(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        data = json.loads(self.request.body.decode("utf-8"))
        id = data.get('id', None)
        error = ""
        dev_id = ''
        try:
            with DBContext('w', None, True) as session:
                last_info = session.query(AssetSnmpKanban).filter(AssetSnmpKanban.dashboard == int(id)).order_by(AssetSnmpKanban.save_num.desc()).first()
                if last_info:
                    kanban = session.query(AssetSnmpKanban).filter(AssetSnmpKanban.dashboard == int(id), AssetSnmpKanban.save_num == last_info.save_num).all()
                    if kanban:
                        for i in kanban:
                            info = session.query(AssetSnmpKanban).filter(AssetSnmpKanban.id == int(i.id)).first()
                            dev_id += str(info.device_id) + ','
                if dev_id:
                    dev_id = dev_id[:-1]
                    device_id = dev_id.split(',')
                    device_id = list(set(device_id))
                    device_id = ','.join(str(i) for i in device_id)
                if device_id:
                    session.query(AssetSnmpDashboards).filter(AssetSnmpDashboards.id == int(id)).update({'device_id': device_id})
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='保存成功'))


# 获取仪表盘数据
class AssetGetDashboards(BaseHandler):
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        res = []
        error = ""
        try:
            if id:
                with DBContext('w', None, True) as session:
                    last_kanban = session.query(AssetSnmpKanban).filter(AssetSnmpKanban.dashboard == int(id)).order_by(
                        AssetSnmpKanban.save_num.desc()).first()
                    kanban = session.query(AssetSnmpKanban).filter(AssetSnmpKanban.dashboard == int(id), AssetSnmpKanban.save_num == last_kanban.save_num).all()
                    if kanban:
                        for i in kanban:
                            if i.data:
                                res.append(i.data)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))


# 获取告警信息
class AssetGetAlarm(BaseHandler):
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        user_id = int(self.get_secure_cookie("user_id"))
        start_time = self.get_argument('start', default=None, strip=True)
        end_time = self.get_argument('end', default=None, strip=True)
        if start_time is None and end_time is None:
            start = str(time.strftime("%Y-%m-%d 00:00:00", time.localtime()))
            end = str(time.strftime("%Y-%m-%d 23:59:59", time.localtime()))
        else:
            start = str(start_time)
            end = str(end_time)
        device_arr = []
        res = []
        error = ""
        try:
            with DBContext('w', None, True) as session:
                tag_data = session.query(AssetSnmpTag).filter(AssetSnmpTag.team_id == team_id).filter(
                    func.find_in_set(user_id, AssetSnmpTag.users)).all()
                tag_id = []
                if tag_data:
                    for i in tag_data:
                        tag_id.append(i.id)
                if self.is_superuser == 0:
                    idc_data = session.query(AssetSnmpDevice).all()
                else:
                    idc_data = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.tag_id.in_(tag_id)).all()
                if idc_data:
                    for i in idc_data:
                        device_arr.append(int(i.id))

                if device_arr:
                    alarm_info = session.query(AssetSnmpAlarm).filter(AssetSnmpAlarm.device_id.in_(device_arr)).filter(between(AssetSnmpAlarm.createtime, str(start), str(end))).order_by(AssetSnmpAlarm.id.desc()).offset(
                        0).limit(100).all()
                    if alarm_info:
                        for i in alarm_info:
                            dev_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == i.device_id).first()
                            tem_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == i.template_id).first()
                            dev_name = dev_info.name if dev_info else ""
                            tem_name = tem_info.name if tem_info else ""
                            arr = {}
                            arr['status'] = i.status
                            arr['dev_name'] = dev_name
                            arr['tem_name'] = tem_name
                            arr['data'] = i.data
                            arr['describe'] = i.describe
                            arr['createtime'] = str(i.createtime)
                            res.append(arr)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))


# 获取告警图表
class AssetGetAlarmChart(BaseHandler):
    def get(self, *args, **kwargs):
        device_id = self.get_argument('device_id', default=None, strip=True)
        res = []
        error = ""
        start = str(time.strftime("%Y-%m-%d 00:00:00", time.localtime()))
        end = str(time.strftime("%Y-%m-%d 23:59:59", time.localtime()))
        try:
            if device_id:
                dev = device_id.split('_')
                if dev:
                    with DBContext('w', None, True) as session:
                        alarm_info = session.query(AssetSnmpAlarm).filter(AssetSnmpAlarm.device_id.in_(dev)).filter(between(AssetSnmpAlarm.createtime, str(start), str(end))).order_by(AssetSnmpAlarm.id.desc()).offset(
                        0).limit(50).all()
                        if alarm_info:
                            for i in alarm_info:
                                dev_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == i.device_id).first()
                                tem_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == i.template_id).first()
                                dev_name = dev_info.name if dev_info else ""
                                tem_name = tem_info.name if tem_info else ""
                                arr = {}
                                arr['status'] = i.status
                                arr['dev_name'] = dev_name
                                arr['tem_name'] = tem_name
                                arr['data'] = i.data
                                arr['describe'] = i.describe
                                arr['createtime'] = str(i.createtime)
                                res.append(arr)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, error=error))


# 历史图表记录
class AssetGetHistoryChart(BaseHandler):
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        ids = data.get('ids', None)
        type = int(data.get('type', 0))
        dev = data.get('device_id', None)
        temp = data.get('template_id', None)
        start = data.get('start', None)
        end = data.get('end', None)
        x = []
        res = []
        error = ""
        unit = ""
        try:
            if type == 2:
                template_id = ",".join(str(i) for i in temp)
                device_id = ",".join(str(i) for i in dev)
            elif type == 1:
                template_id = temp
                device_id = dev
            elif type == 3:
                template_id = ",".join(str(i) for i in temp)
                device_id = dev
            elif type == 4:
                template_id = ''
                device_id = ",".join(str(i) for i in dev)
            with DBContext('w', None, True) as session:
                if type != 4 and type != 1:
                    history_info = session.query(AssetSnmpMonitor).filter(AssetSnmpMonitor.device_id == device_id, AssetSnmpMonitor.template_id == template_id).filter(between(AssetSnmpMonitor.createtime, str(start), str(end))).order_by(AssetSnmpMonitor.id.desc()).first()
                    if history_info:
                        res = json.loads(history_info.data)
                elif type == 1:
                    h_save_num = session.query(AssetSnmpMonitor).filter(AssetSnmpMonitor.device_id == device_id,
                                                                          AssetSnmpMonitor.template_id == template_id).filter(
                        between(AssetSnmpMonitor.createtime, str(start), str(end))).order_by(
                        AssetSnmpMonitor.save_num.desc()).first()
                    history_info = session.query(AssetSnmpMonitor).filter(AssetSnmpMonitor.device_id == device_id,
                                                                          AssetSnmpMonitor.template_id == template_id, AssetSnmpMonitor.save_num == h_save_num.save_num).filter(
                        between(AssetSnmpMonitor.createtime, str(start), str(end))).order_by(
                        AssetSnmpMonitor.id.asc()).all()
                    tem_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == template_id).first()
                    unit = tem_info.unit if tem_info else ''
                    if history_info:
                        for i in history_info:
                            res.append(i.data)
                            timeArray = time.localtime(int(i.time))
                            otherStyleTime = time.strftime("%m-%d %H:%M", timeArray)
                            x.append(str(otherStyleTime))
                elif type == 4:
                    history_info = session.query(AssetSnmpAlarm).filter(AssetSnmpAlarm.device_id.in_(dev)).filter(
                        between(AssetSnmpAlarm.createtime, str(start), str(end))).order_by(
                        AssetSnmpAlarm.id.asc()).offset(
                        0).limit(50).all()
                    if history_info:
                        for i in history_info:
                            dev_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == i.device_id).first()
                            tem_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == i.template_id).first()
                            dev_name = dev_info.name if dev_info else ""
                            tem_name = tem_info.name if tem_info else ""
                            arr = {}
                            arr['status'] = i.status
                            arr['dev_name'] = dev_name
                            arr['tem_name'] = tem_name
                            arr['data'] = i.data
                            arr['describe'] = i.describe
                            arr['createtime'] = str(i.createtime)
                            res.append(arr)
        except Exception as e:
            error = str(e)
        return self.write(dict(code=0, msg='获取成功', data=res, x=x, error=error, unit=unit))


# 网口流量-websocket
class InterfaceFlow(tornado.websocket.WebSocketHandler):
    waiters = set()  # 定义1个客户端连接池，所有客户端共用1个集合

    # 连接
    def open(self):
        try:
            self.waiters.add(self)
        except Exception as e:
            print(e)

    # 发送消息
    def on_message(self, message):  # 接收客户端消息
        try:
            # 处理接受的数据
            res = str(message)
            res = res.split('_')
            device_id = res[0]
            index = res[1]
            num_i = 1000
            self.check_msg(device_id, index)
            self.loop = tornado.ioloop.PeriodicCallback(lambda: self.check_msg(device_id, index), num_i)
            # self.loop = tornado.ioloop.PeriodicCallback(lambda: self.test_msg(), num_i)
            self.loop.start()
        except Exception as e:
            print(e)

    # 测试数据
    def test_msg(self):
        inOc_info = round(random.uniform(2, 6), 2)
        ouOc_info = round(random.uniform(1, 10), 2)
        all_info = round(ouOc_info + inOc_info, 2)
        res = {'in_res': inOc_info, 'out_res': ouOc_info, 'all_res': all_info,
               'time': strftime("%H:%M:%S", localtime())}
        self.write_message(res)

    def check_msg(self, device_id, index):
        in_oid = '.1.3.6.1.2.1.2.2.1.10.'+str(index)
        out_oid = '.1.3.6.1.2.1.2.2.1.16.'+str(index)
        in_res = 0
        in_res_last = 0
        out_res = 0
        out_res_last = 0
        try:
            with DBContext('w', None, True) as session:
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == device_id).first()
                if device:
                    status = device.status
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            if status == 1:
                                # 获取接口信息
                                try:
                                    in_res = getSnmp.getSnmpOid(version, in_oid, ip, port, community)
                                    out_res = getSnmp.getSnmpOid(version, out_oid, ip, port, community)
                                except:
                                    pass
                            else:
                                pass
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            if status == 1:
                                # 获取接口信息
                                try:
                                    in_res = getSnmp.getSnmpOid(version, in_oid, ip, port, 'public', user, authpwd, privpwd,auth_protocol, priv_protocol)
                                    out_res = getSnmp.getSnmpOid(version, out_oid, ip, port, 'public', user, authpwd, privpwd,auth_protocol, priv_protocol)
                                except:
                                    pass
                            else:
                                pass
        except:
            pass

        for i in range(5):
            if i < 4:
                res = {'in_res': 0, 'out_res': 0, 'time': strftime("%H:%M:%S", localtime())}
                self.write_message(res)
                time.sleep(1)
            else:
                try:
                    with DBContext('w', None, True) as session:
                        device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == device_id).first()
                        if device:
                            status = device.status
                            ip = device.ip
                            port = device.port
                            key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                            if key:
                                version = int(key.agreement)
                                if version != 3:
                                    community = key.community if key.community else "public"
                                    if status == 1:
                                        # 获取接口信息
                                        try:
                                            in_res_last = getSnmp.getSnmpOid(version, in_oid, ip, port, community)
                                            out_res_last = getSnmp.getSnmpOid(version, out_oid, ip, port, community)
                                        except:
                                            pass
                                    else:
                                        pass
                                else:
                                    user = key.user if key.user else "admin"
                                    authpwd = key.authpwd if key.authpwd else None
                                    privpwd = key.privpwd if key.privpwd else None
                                    auth_protocol = key.authkey if key.authkey else None
                                    priv_protocol = key.privkey if key.privkey else None
                                    if status == 1:
                                        # 获取接口信息
                                        try:
                                            in_res_last = getSnmp.getSnmpOid(version, in_oid, ip, port, 'public', user,
                                                                        authpwd, privpwd, auth_protocol, priv_protocol)
                                            out_res_last = getSnmp.getSnmpOid(version, out_oid, ip, port, 'public', user,
                                                                         authpwd, privpwd, auth_protocol, priv_protocol)
                                        except:
                                            pass
                                    else:
                                        pass

                    maxValue = 4294967295
                    i_current = int(in_res_last)
                    o_current = int(out_res_last)
                    i_previous = int(in_res)
                    o_previous = int(out_res)
                    if i_current < i_previous:
                        i_current = maxValue+i_current
                    if o_current < o_previous:
                        o_current = maxValue+o_current
                    ouOc_info = round(((o_current - o_previous)*8/5/1024/1024), 2)
                    inOc_info = round(((i_current - i_previous)*8/5/1024/1024), 2)

                    res = {'in_res': inOc_info, 'out_res': ouOc_info, 'time': strftime("%H:%M:%S", localtime())}
                except:
                    res = {'in_res': 0, 'out_res': 0, 'time': strftime("%H:%M:%S", localtime())}
                self.write_message(res)

    # 关闭连接
    def on_close(self):
        try:
            self.waiters.remove(self)
            self.loop.stop()
        except Exception as e:
            print(e)

    # 跨域
    def check_origin(self, origin):
        return True


# 总字节-websocket
class InterfaceByte(tornado.websocket.WebSocketHandler):
    waiters = set()  # 定义1个客户端连接池，所有客户端共用1个集合

    # 连接
    def open(self):
        try:
            self.waiters.add(self)
        except Exception as e:
            print(e)

    # 发送消息
    def on_message(self, message):  # 接收客户端消息
        try:
            # 处理接受的数据
            res = str(message)
            res = res.split('_')
            device_id = res[0]
            index = res[1]
            num_i = 1000
            self.check_msg(device_id, index)
            self.loop = tornado.ioloop.PeriodicCallback(lambda: self.check_msg(device_id, index), num_i)
            # self.loop = tornado.ioloop.PeriodicCallback(lambda: self.test_msg(), num_i)
            self.loop.start()
        except Exception as e:
            print(e)

    # 测试数据
    def test_msg(self):
        inOc_info = round(random.uniform(1800, 2900), 2)
        ouOc_info = round(random.uniform(1700, 2600), 2)
        all_info = round(ouOc_info + inOc_info, 2)
        res = {'in_res': inOc_info, 'out_res': ouOc_info, 'all_res': all_info, 'time': strftime("%H:%M:%S", localtime())}
        self.write_message(res)

    def check_msg(self, device_id, index):
        in_oid = '.1.3.6.1.2.1.2.2.1.10.'+str(index)
        out_oid = '.1.3.6.1.2.1.2.2.1.16.'+str(index)
        in_res = 0
        out_res = 0

        try:
            with DBContext('w', None, True) as session:
                device = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == device_id).first()
                if device:
                    status = device.status
                    ip = device.ip
                    port = device.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device.key_id).first()
                    if key:
                        version = int(key.agreement)
                        if version != 3:
                            community = key.community if key.community else "public"
                            if status == 1:
                                # 获取接口信息
                                try:
                                    in_res = getSnmp.getSnmpOid(version, in_oid, ip, port, community)
                                    out_res = getSnmp.getSnmpOid(version, out_oid, ip, port, community)
                                except:
                                    pass
                            else:
                                pass
                        else:
                            user = key.user if key.user else "admin"
                            authpwd = key.authpwd if key.authpwd else None
                            privpwd = key.privpwd if key.privpwd else None
                            auth_protocol = key.authkey if key.authkey else None
                            priv_protocol = key.privkey if key.privkey else None
                            if status == 1:
                                # 获取接口信息
                                try:
                                    in_res = getSnmp.getSnmpOid(version, in_oid, ip, port, 'public', user,
                                                                authpwd, privpwd, auth_protocol, priv_protocol)
                                    out_res = getSnmp.getSnmpOid(version, out_oid, ip, port, 'public', user,
                                                                 authpwd, privpwd, auth_protocol, priv_protocol)
                                except:
                                    pass
                            else:
                                pass

            in_res = int(in_res)
            out_res = int(out_res)

            ouOc_info = round((out_res/1024/1024), 2)
            inOc_info = round((in_res/1024/1024), 2)
            all_info = round(ouOc_info+inOc_info, 2)
            res = {'in_res': inOc_info, 'out_res': ouOc_info, 'all_res': all_info, 'time': strftime("%H:%M:%S", localtime())}
        except:
            res = {'in_res': 0, 'out_res': 0, 'all_res': 0, 'time': strftime("%H:%M:%S", localtime())}
        self.write_message(res)

    # 关闭连接
    def on_close(self):
        try:
            self.waiters.remove(self)
            self.loop.stop()
        except Exception as e:
            print(e)

    # 跨域
    def check_origin(self, origin):
        return True


class Test(BaseHandler):
    def get(self, *args, **kwargs):
        cpu = self.get_argument('cpu')
        return self.write(dict(code=0, msg='获取成功', cpu=cpu))


# agent列表
class AssetAgent(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default="888", strip=True)
        limit_start = (int(page_size) - 1) * int(limit)

        team_id = int(self.get_secure_cookie("teams"))
        agent_list = []
        count = 0
        with DBContext('w') as session:
            idc_data = session.query(AssetSnmpAgent).filter(AssetSnmpAgent.team_id == team_id).order_by(AssetSnmpAgent.id).offset(
                limit_start).limit(int(limit))
            count = session.query(AssetSnmpAgent).filter(AssetSnmpAgent.team_id == team_id).count()

        for data in idc_data:
            data_dict = model_to_dict(data)
            data_dict['createtime'] = str(data_dict['createtime'])
            agent_list.append(data_dict)
        return self.write(dict(code=0, msg='获取成功', data=agent_list, count=count))

    def post(self, *args, **kwargs):
        from settings import settings

        team_id = int(self.get_secure_cookie("teams"))
        data = json.loads(self.request.body.decode("utf-8"))
        device_id = data.get('device_id', None)
        auth = data.get('token', None)
        url = data.get('url', None)

        # # 测试token
        try:
            auth_token = AuthToken()
            is_token = auth_token.decode_auth_token(auth)
            if is_token['status']:
                pass
            else:
                pass
        except:
            return self.write(dict(code=-1, msg='请输入有效Token'))
        try:
            dev = '_'.join(str(i) for i in device_id)
        except:
            dev = ""
        # 生成脚本
        try:
            databases = settings.get('databases', 0)
            db_conf = databases['default']
            dbuser = db_conf['user']
            dbpwd = db_conf['pwd']
            dbhost = db_conf['host']
            dbport = db_conf.get('port', 0)
            dbname = db_conf['name']

            script = "export import_key=%s;export repo=%s;export " \
                   "download_prefix=%s;export db_host=%s;export db_port=%s;export db_user=%s;export db_pwd=%s;export db_name=%s;export devicd_list=%s;(curl -L -o /tmp/installGateway.sh --retry 2 --retry-delay 3 -k --connect-timeout 60 " \
                   "%s)&&((sudo -E bash /tmp/installGateway.sh)||(echo Install fail with exit $?))" \
                   "||(echo Download error with exit $?)" % (auth, url, 'https://gitee.com/', dbhost, dbport, dbuser, dbpwd, dbname, dev, 'https://gitee.com/')
            with DBContext('w') as session:
                try:
                    dev2 = ','.join(str(i) for i in device_id)
                except:
                    dev2 = ""
                add_agent = AssetSnmpAgent(status=2, team_id=team_id, device_id=dev2, script=script)
                session.add(add_agent)
                session.commit()
        except:
            script = ""
        return self.write(dict(code=0, msg='获取成功', script=script))


asset_snmp_urls = [
    (r"/v1/snmp/category/", AssetCategory),
    (r"/v1/snmp/tag/", AssetTag),
    (r"/v1/snmp/key/", AssetKey),
    (r"/v1/snmp/temp/", AssetTemp),
    (r"/v1/snmp/getTagtree/", AssetTree),
    (r"/v1/snmp/getDevice/", AssetDevice),
    (r"/v1/snmp/getCategorytree/", AssetCategoryTree),
    (r"/v1/snmp/getKeytree/", AssetKeyTree),
    (r"/v1/snmp/getSurvey/", AssetGetSurvey),
    (r"/v1/snmp/getDeviceDetails/", AssetDeviceDetails),
    (r"/v1/snmp/getDeviceUsability/", AssetDeviceUsability),
    (r"/v1/snmp/getDeviceInterface/", AssetDeviceInterfaceB),
    (r"/v1/snmp/saveDeviceInterface/", AssetDeviceInterfaceB),
    (r"/v1/snmp/getDeviceProcess/", AssetDeviceProcess),
    (r"/v1/snmp/getMib/", AssetMib),
    (r"/v1/snmp/dashboards/", AssetDashboards),
    (r"/v1/snmp/kanban/", AssetDashboardsKanban),
    (r"/v1/snmp/getDeviceList/", AssetDeviceList),
    (r"/v1/snmp/getTempList/", AssetTempList),
    (r"/v1/snmp/getTableChart/", AssetTableChart),
    (r"/v1/snmp/getTableHeader/", AssetTableHeader),
    (r"/v1/snmp/getListChart/", AssetListChart),
    (r"/v1/snmp/getLineChart/", AssetLineChart),
    (r"/v1/snmp/saveDashboards/", AssetSaveDashboards),
    (r"/v1/snmp/chart/", ChartHandler),
    (r"/v1/snmp/getDashboards/", AssetGetDashboards),
    (r"/v1/snmp/getAlarm/", AssetGetAlarm),
    (r"/v1/snmp/getAlaemChart/", AssetGetAlarmChart),
    (r"/v1/snmp/getHistoryChart/", AssetGetHistoryChart),
    (r"/v1/snmp/saveDashDev/", AssetSaveDashboardsDev),
    (r"/v1/snmp/interface_flow/", InterfaceFlow),
    (r"/v1/snmp/interface_byte/", InterfaceByte),
    (r"/v1/snmp/asset_agent/", AssetAgent),
    (r"/v1/snmp/test/", Test),
]
