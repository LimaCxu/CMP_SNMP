#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Contact : 191715030@qq.com
Author  : shenshuo
Date    : 2018/10/29
Desc    : 应用相关逻辑
"""

import json
import random

import shortuuid
import base64
import time, datetime

import tornado
from tornado.web import RequestHandler
from websdk.jwt_token import gen_md5
from websdk.tools import check_password
from libs.base_handler import BaseHandler
from libs.base_handler1 import BaseHandler as base1
from sqlalchemy import or_, func, between
from models.admin import OperationRecord, Users, model_to_dict, HistoryRecode, TerminalInfo, TerminalOptions, HospitalOptions
from websdk.db_context import DBContext
from websdk.base_handler import LivenessProbe
from dateutil.relativedelta import relativedelta
#
from websdk.utils import SendMail
from .configs_init import configs_init
from websdk.consts import const
from websdk.tools import convert
from websdk.cache_context import cache_conn
from websdk.jwt_token import AuthToken


class LogHandler(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=10, strip=True)
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)
        start_date = self.get_argument('start_date', default=None, strip=True)
        end_date = self.get_argument('end_date', default=None, strip=True)
        limit_start = (int(page_size) - 1) * int(limit)

        if not start_date:
            start_date = datetime.date.today() - relativedelta(months=+1)
        if not end_date:
            end_date = datetime.date.today() + datetime.timedelta(days=1)

        start_time_tuple = time.strptime(str(start_date), '%Y-%m-%d')
        end_time_tuple = time.strptime(str(end_date), '%Y-%m-%d')
        log_list = []

        with DBContext('r') as session:
            if key and value:
                count = session.query(OperationRecord).filter(OperationRecord.ctime > start_time_tuple,
                                                              OperationRecord.ctime < end_time_tuple).filter_by(
                    **{key: value}).count()
                log_info = session.query(OperationRecord).filter(OperationRecord.ctime > start_time_tuple,
                                                                 OperationRecord.ctime < end_time_tuple).filter_by(
                    **{key: value}).order_by(-OperationRecord.ctime)
            else:
                count = session.query(OperationRecord).filter(OperationRecord.ctime > start_time_tuple,
                                                              OperationRecord.ctime < end_time_tuple).count()
                log_info = session.query(OperationRecord).filter(OperationRecord.ctime > start_time_tuple,
                                                                 OperationRecord.ctime < end_time_tuple).order_by(
                    -OperationRecord.ctime).offset(limit_start).limit(int(limit))

        for msg in log_info:
            data_dict = model_to_dict(msg)
            data_dict['ctime'] = str(data_dict['ctime'])
            log_list.append(data_dict)

        return self.write(dict(code=0, msg='获取日志成功', count=count, data=log_list))


class UserRegisterHandler(RequestHandler):
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        username = data.get('username', None)
        nickname = data.get('nickname', None)
        password = data.get('password', None)
        department = data.get('department', None)
        tel = data.get('tel', None)
        wechat = data.get('wechat', None)
        no = data.get('no', None)
        email = data.get('email', None)
        user_state = data.get('user_state', '20')
        if not username or not nickname or not department or not tel or not wechat or not no or not email:
            return self.write(dict(code=-1, msg='参数不能为空'))

        with DBContext('r') as session:
            user_info1 = session.query(Users).filter(Users.username == username).first()
            user_info2 = session.query(Users).filter(Users.tel == tel).first()
            user_info3 = session.query(Users).filter(Users.email == email).first()
            user_info4 = session.query(Users).filter(Users.nickname == nickname).first()

        if user_info1:
            return self.write(dict(code=-2, msg='用户名已注册'))

        if user_info2:
            return self.write(dict(code=-3, msg='手机号已注册'))

        if user_info3:
            return self.write(dict(code=-4, msg='邮箱已注册'))

        if user_info4:
            return self.write(dict(code=-4, msg='昵称已注册'))

        if not password:
            the_password = shortuuid.uuid()
        else:
            if not check_password(password):
                return self.write(dict(code=-5, msg='密码复杂度必须为： 超过8位，包含数字，大小写字母 等'))
            the_password = password

        password = gen_md5(the_password)

        mfa = base64.b32encode(bytes(str(shortuuid.uuid() + shortuuid.uuid())[:-9], encoding="utf-8")).decode("utf-8")

        redis_conn = cache_conn()
        configs_init('all')
        config_info = redis_conn.hgetall(const.APP_SETTINGS)
        config_info = convert(config_info)
        obj = SendMail(mail_host=config_info.get(const.EMAIL_HOST), mail_port=config_info.get(const.EMAIL_PORT),
                       mail_user=config_info.get(const.EMAIL_HOST_USER),
                       mail_password=config_info.get(const.EMAIL_HOST_PASSWORD),
                       mail_ssl=True if config_info.get(const.EMAIL_USE_SSL) == '1' else False,
                       mail_tls=True if config_info.get(const.EMAIL_USE_TLS) == '1' else False)

        with DBContext('w', None, True) as session:
            session.add(Users(username=username, password=password, nickname=nickname, department=department, tel=tel,
                              wechat=wechat, no=no, email=email, google_key=mfa, superuser='10', status=user_state))

        obj.send_mail(email, '用户注册成功', '密码为：{} \n MFA：{}'.format(the_password, mfa), subtype='plain')
        return self.write(dict(code=0, msg='恭喜你！ 注册成功，赶紧联系管理员给你添加权限吧！！！', mfa=mfa))


class PasswordHandler(BaseHandler):

    def patch(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        old_password = data.get('old_password', None)
        new_password1 = data.get('new_password1', None)
        new_password2 = data.get('new_password2', None)
        username = self.get_current_user()
        if not check_password(new_password1):
            return self.write(dict(code=-5, msg='密码复杂度必须为： 超过8位，包含数字，大小写字母 等'))

        if not old_password or not new_password1 or not new_password2 or not username:
            return self.write(dict(code=-1, msg='不能有空值'))

        if new_password1 != new_password2:
            return self.write(dict(code=-2, msg='新密码输入不一致'))

        with DBContext('r') as session:
            user_info = session.query(Users).filter(Users.username == username).first()

        if user_info.password != gen_md5(old_password):
            return self.write(dict(code=-3, msg='密码错误'))

        with DBContext('w', None, True) as session:
            session.query(Users).filter(Users.username == username).update({Users.password: gen_md5(new_password1)})

        return self.write(dict(code=0, msg='修改成功'))


class ResetMFAHandler(BaseHandler):
    def put(self, *args, **kwargs):
        if self.is_superuser is not 0:
            return self.write(dict(code=-1, msg='不是超级管理员，没有权限'))

        data = json.loads(self.request.body.decode("utf-8"))
        user_list = data.get('user_list', None)

        if len(user_list) < 1:
            return self.write(dict(code=-1, msg='用户不能为空'))

        redis_conn = cache_conn()
        configs_init('all')
        config_info = redis_conn.hgetall(const.APP_SETTINGS)
        config_info = convert(config_info)
        obj = SendMail(mail_host=config_info.get(const.EMAIL_HOST), mail_port=config_info.get(const.EMAIL_PORT),
                       mail_user=config_info.get(const.EMAIL_HOST_USER),
                       mail_password=config_info.get(const.EMAIL_HOST_PASSWORD),
                       mail_ssl=True if config_info.get(const.EMAIL_USE_SSL) == '1' else False,
                       mail_tls=True if config_info.get(const.EMAIL_USE_TLS) == '1' else False)

        with DBContext('w', None, True) as session:
            for user_id in user_list:
                mfa = base64.b32encode(bytes(str(shortuuid.uuid() + shortuuid.uuid())[:-9], encoding="utf-8")).decode(
                    "utf-8")
                session.query(Users).filter(Users.user_id == user_id).update({Users.last_ip: '', Users.google_key: mfa})
                mail_to = session.query(Users.email).filter(Users.user_id == user_id).first()

                obj.send_mail(mail_to[0], '重置MFA', mfa, subtype='plain')

        return self.write(dict(code=0, msg='重置MFA成功，新的MFA已经发送到邮箱'))


class ResetPasswordHandler(BaseHandler):
    def put(self, *args, **kwargs):
        if self.is_superuser is not 0:
            return self.write(dict(code=-1, msg='不是超级管理员，没有权限'))

        data = json.loads(self.request.body.decode("utf-8"))
        user_list = data.get('user_list', None)

        if len(user_list) < 1:
            return self.write(dict(code=-2, msg='用户不能为空'))

        redis_conn = cache_conn()
        configs_init('all')
        config_info = redis_conn.hgetall(const.APP_SETTINGS)
        config_info = convert(config_info)
        obj = SendMail(mail_host=config_info.get(const.EMAIL_HOST), mail_port=config_info.get(const.EMAIL_PORT),
                       mail_user=config_info.get(const.EMAIL_HOST_USER),
                       mail_password=config_info.get(const.EMAIL_HOST_PASSWORD),
                       mail_ssl=True if config_info.get(const.EMAIL_USE_SSL) == '1' else False,
                       mail_tls=True if config_info.get(const.EMAIL_USE_TLS) == '1' else False)

        with DBContext('w', None, True) as session:
            for user_id in user_list:
                md5_password = shortuuid.uuid()
                new_password = gen_md5(md5_password)
                session.query(Users).filter(Users.user_id == user_id).update(
                    {Users.password: new_password})
                mail_to = session.query(Users.email).filter(Users.user_id == user_id).first()

                obj.send_mail(mail_to[0], '修改密码', md5_password, subtype='plain')
        return self.write(dict(code=0, msg='重置密码成功，新密码已经发送到邮箱'))


class TokenHandler(BaseHandler):
    ### 获取长期令牌
    def put(self, *args, **kwargs):
        if self.is_superuser is not 0:
            return self.write(dict(code=-1, msg='不是超级管理员，没有权限'))

        data = json.loads(self.request.body.decode("utf-8"))
        user_list = data.get('user_list', None)

        if len(user_list) != 1:
            return self.write(dict(code=-2, msg='一次只能选择一个用户，且不能为空'))

        user_id = user_list[0]
        with DBContext('r') as session:
            user_info = session.query(Users).filter(Users.user_id == user_id).first()

        ### 生成token
        if user_info.superuser == '0':
            is_superuser = 0
        else:
            is_superuser = int(user_info.superuser)

        token_info = dict(user_id=user_id, username=user_info.username, nickname=user_info.nickname,
                          is_superuser=is_superuser, exp_time=1100)
        auth_token = AuthToken()
        auth_key = auth_token.encode_auth_token(**token_info)

        redis_conn = cache_conn()
        configs_init('all')
        config_info = redis_conn.hgetall(const.APP_SETTINGS)
        config_info = convert(config_info)
        obj = SendMail(mail_host=config_info.get(const.EMAIL_HOST), mail_port=config_info.get(const.EMAIL_PORT),
                       mail_user=config_info.get(const.EMAIL_HOST_USER),
                       mail_password=config_info.get(const.EMAIL_HOST_PASSWORD),
                       mail_ssl=True if config_info.get(const.EMAIL_USE_SSL) == '1' else False,
                       mail_tls=True if config_info.get(const.EMAIL_USE_TLS) == '1' else False)

        with DBContext('w', None, True) as session:
            mail_to = session.query(Users.email).filter(Users.user_id == self.get_current_id()).first()

        if mail_to[0] == user_info.email:
            obj.send_mail(mail_to[0], '令牌，有效期三年', auth_key.decode(), subtype='plain')
        else:
            obj.send_mail(mail_to[0], '令牌，有效期三年', auth_key.decode(), subtype='plain')
            obj.send_mail(user_info.email, '令牌，有效期三年', auth_key.decode(), subtype='plain')
        return self.write(dict(code=0, msg='Token已经发送到邮箱', data=auth_key.decode()))


# 通行记录
class recodeHandler(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=15, strip=True)
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)
        start_date = self.get_argument('start', default=None, strip=True)
        end_date = self.get_argument('end', default=None, strip=True)
        count = 0
        limit_start = (int(page_size) - 1) * int(limit)
        log_list = []
        with DBContext('r') as session:
            if key and value:
                if start_date and end_date:
                    if key == 'sn_no':
                        count = session.query(HistoryRecode).filter(or_(HistoryRecode.sn_no.like('%{}%'.format(value)))).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).count()
                        log_info = session.query(HistoryRecode).filter(or_(HistoryRecode.sn_no.like('%{}%'.format(value)))).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).order_by(-HistoryRecode.pass_time).offset(limit_start).limit(int(limit))

                    elif key == 'user_name':
                        count = session.query(HistoryRecode).filter(or_(HistoryRecode.user_name.like('%{}%'.format(value)))).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).count()
                        log_info = session.query(HistoryRecode).filter(or_(HistoryRecode.user_name.like('%{}%'.format(value)))).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).order_by(-HistoryRecode.pass_time).offset(limit_start).limit(int(limit))
                    elif key == 'id_no':
                        count = session.query(HistoryRecode).filter(or_(HistoryRecode.id_no.like('%{}%'.format(value)))).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).count()
                        log_info = session.query(HistoryRecode).filter(or_(HistoryRecode.id_np.like('%{}%'.format(value)))).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).offset(limit_start).limit(int(limit))
                    elif key == 'check_result':
                        if value == '绿' or value == '绿码':
                            value = '3'
                        elif value == '黄' or value == '黄码':
                            value = '2'
                        elif value == '红' or value == '红码':
                            value = '1'
                        else:
                            value = '黑'
                        count = session.query(HistoryRecode).filter(HistoryRecode.check_result == value).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).count()
                        log_info = session.query(HistoryRecode).filter(HistoryRecode.check_result == value).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).order_by(-HistoryRecode.pass_time).offset(limit_start).limit(int(limit))
                else:
                    if key == 'sn_no':
                        count = session.query(HistoryRecode).filter(
                            or_(HistoryRecode.sn_no.like('%{}%'.format(value)))).count()
                        log_info = session.query(HistoryRecode).filter(
                            or_(HistoryRecode.sn_no.like('%{}%'.format(value)))).order_by(
                            -HistoryRecode.pass_time).offset(limit_start).limit(int(limit))
                    elif key == 'user_name':
                        count = session.query(HistoryRecode).filter(
                            or_(HistoryRecode.user_name.like('%{}%'.format(value)))).count()
                        log_info = session.query(HistoryRecode).filter(
                            or_(HistoryRecode.user_name.like('%{}%'.format(value)))).order_by(
                            -HistoryRecode.pass_time).offset(limit_start).limit(int(limit))
                    elif key == 'id_no':
                        count = session.query(HistoryRecode).filter(
                            or_(HistoryRecode.id_no.like('%{}%'.format(value)))).count()
                        log_info = session.query(HistoryRecode).filter(
                            or_(HistoryRecode.id_no.like('%{}%'.format(value)))).order_by(-HistoryRecode.pass_time).offset(limit_start).limit(int(limit))
                    elif key == 'check_result':
                        if value == '绿' or value == '绿码':
                            value = '3'
                        elif value == '黄' or value == '黄码':
                            value = '2'
                        elif value == '红' or value == '红码':
                            value = '1'
                        else:
                            value = '黑'
                        count = session.query(HistoryRecode).filter(HistoryRecode.check_result == value).count()
                        log_info = session.query(HistoryRecode).filter(HistoryRecode.check_result == value).order_by(-HistoryRecode.pass_time).offset(limit_start).limit(int(limit))
            else:
                if start_date and end_date:
                    count = session.query(HistoryRecode).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).count()
                    log_info = session.query(HistoryRecode).filter(between(HistoryRecode.pass_time, str(start_date), str(end_date))).order_by(-HistoryRecode.create_time).offset(limit_start).limit(int(limit))
                else:
                    count = session.query(HistoryRecode).count()
                    log_info = session.query(HistoryRecode).order_by(-HistoryRecode.create_time).offset(limit_start).limit(int(limit))
        try:
            for msg in log_info:
                data_dict = model_to_dict(msg)
                data_dict['create_time'] = str(data_dict['create_time'])
                data_dict['pass_time'] = str(data_dict['pass_time'])
                birthday = data_dict['birthday']
                if birthday:
                    data_dict['birthday'] = str(data_dict['birthday'])
                else:
                    data_dict['birthday'] = ''
                check_type = data_dict['check_type']
                sex = data_dict['sex']
                check_result = data_dict['check_result']
                if check_type == '01':
                    data_dict['check_type'] = '身份证'
                elif check_type == '07':
                    data_dict['check_type'] = '电子健康卡'
                else:
                    data_dict['check_type'] = '其他'

                if sex == 1:
                    data_dict['sex'] = '男'
                elif sex == '2':
                    data_dict['sex'] = '女'
                else:
                    data_dict['sex'] = ''

                if check_result == 1:
                    data_dict['check_result'] = '红码'
                elif check_result == 2:
                    data_dict['check_result'] = '黄码'
                else:
                    data_dict['check_result'] = '绿码'
                log_list.append(data_dict)
        except:
            log_list = []
        return self.write(dict(code=0, msg='获取成功', count=count, data=log_list, key=key, value=value))


# 终端信息
class terminalHandler(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=10, strip=True)
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)
        status = self.get_argument('status', default=None, strip=True)

        limit_start = (int(page_size) - 1) * int(limit)
        log_list = []
        count = 0
        try:
            with DBContext('r') as session:
                if key and value:
                    if status:
                        if key == 'terminal_sn':
                            count = session.query(TerminalInfo).filter(or_(TerminalInfo.terminal_sn.like('%{}%'.format(value)))).filter(
                                TerminalInfo.status == int(status)).count()
                            log_info = session.query(TerminalInfo).filter(or_(TerminalInfo.terminal_sn.like('%{}%'.format(value)))).filter(
                                TerminalInfo.status == int(status)).order_by(TerminalInfo.terminal_sn)
                        elif key == 'terminal_name':
                            count = session.query(TerminalInfo).filter(
                                or_(TerminalInfo.terminal_name.like('%{}%'.format(value)))).filter(
                                TerminalInfo.status == int(status)).count()
                            log_info = session.query(TerminalInfo).filter(
                                or_(TerminalInfo.terminal_name.like('%{}%'.format(value)))).filter(
                                TerminalInfo.status == int(status)).order_by(TerminalInfo.terminal_sn)
                        else:
                            count = session.query(TerminalInfo).filter_by(**{key: value}).filter(TerminalInfo.status == int(status)).count()
                            log_info = session.query(TerminalInfo).filter_by(**{key: value}).filter(TerminalInfo.status == int(status)).order_by(TerminalInfo.terminal_sn)
                    else:
                        if key == 'terminal_sn':
                            count = session.query(TerminalInfo).filter(
                                or_(TerminalInfo.terminal_name.like('%{}%'.format(value)))).count()
                            log_info = session.query(TerminalInfo).filter(
                                or_(TerminalInfo.terminal_name.like('%{}%'.format(value)))).order_by(
                                TerminalInfo.terminal_sn)
                        elif key == 'terminal_name':
                            count = session.query(TerminalInfo).filter(
                                or_(TerminalInfo.terminal_name.like('%{}%'.format(value)))).count()
                            log_info = session.query(TerminalInfo).filter(
                                or_(TerminalInfo.terminal_name.like('%{}%'.format(value)))).order_by(
                                TerminalInfo.terminal_sn)
                        else:
                            count = session.query(TerminalInfo).filter_by(**{key: value}).count()
                            log_info = session.query(TerminalInfo).filter_by(**{key: value}).order_by(TerminalInfo.terminal_sn)
                else:
                    if status:
                        count = session.query(TerminalInfo).filter(TerminalInfo.status == int(status)).count()
                        log_info = session.query(TerminalInfo).order_by(TerminalInfo.terminal_sn).filter(TerminalInfo.status == int(status)).offset(limit_start).limit(int(limit))
                    else:
                        count = session.query(TerminalInfo).count()
                        log_info = session.query(TerminalInfo).order_by(TerminalInfo.terminal_sn).offset(limit_start).limit(int(limit))
            for msg in log_info:
                data_dict = model_to_dict(msg)
                data_dict['create_time'] = str(data_dict['create_time'])
                data_dict['update_time'] = str(data_dict['update_time'])
                log_list.append(data_dict)
        except:
            pass
        return self.write(dict(code=0, msg='获取成功', count=count, data=log_list))


# 终端参数信息
class terminalOpHandler(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=10, strip=True)
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)

        limit_start = (int(page_size) - 1) * int(limit)
        log_list = []
        count = 0
        try:
            with DBContext('r') as session:
                if key and value:
                    if key == 'config_key':
                        count = session.query(TerminalOptions).filter(
                                or_(TerminalOptions.config_key.like('%{}%'.format(value)))).count()
                        log_info = session.query(TerminalOptions).filter(
                                or_(TerminalOptions.config_key.like('%{}%'.format(value)))).order_by(TerminalOptions.order_num)
                    elif key == 'config_name':
                        count = session.query(TerminalOptions).filter(
                                or_(TerminalOptions.config_name.like('%{}%'.format(value)))).count()
                        log_info = session.query(TerminalOptions).filter(
                                or_(TerminalOptions.config_name.like('%{}%'.format(value)))).order_by(TerminalOptions.order_num)
                    elif key == 'config_scope':
                        count = session.query(TerminalOptions).filter(
                                or_(TerminalOptions.config_scope.like('%{}%'.format(value)))).count()
                        log_info = session.query(TerminalOptions).filter(
                                or_(TerminalOptions.config_scope.like('%{}%'.format(value)))).order_by(TerminalOptions.order_num)
                    else:
                        count = session.query(TerminalOptions).filter_by(**{key: value}).count()
                        log_info = session.query(TerminalOptions).filter_by(**{key: value}).order_by(TerminalOptions.order_num)
                else:
                    count = session.query(TerminalOptions).count()
                    log_info = session.query(TerminalOptions).order_by(TerminalOptions.order_num).offset(limit_start).limit(int(limit))
            for msg in log_info:
                data_dict = model_to_dict(msg)
                con_type = data_dict['config_type']
                config_options = data_dict['config_options']
                config_default = data_dict['config_default']
                if con_type == 'Y':
                    data_dict['config_type'] = '是'
                else:
                    data_dict['config_type'] = '否'

                if config_options is None:
                    default = ""
                else:
                    a = config_options.split(',')
                    b = config_default.split(',')
                    default = ""
                    if a:
                        for j in a:
                            op = j.split(':')
                            for k in b:
                                if k == op[0]:
                                    default = op[1]
                data_dict['config_default'] = default
                log_list.append(data_dict)
        except:
            pass
        return self.write(dict(code=0, msg='获取成功', count=count, data=log_list))


# 统计数据信息
class empNumberOpHandler(BaseHandler):
    def get(self, *args, **kwargs):
        now = str(time.strftime("%Y-%m-%d", time.localtime()))
        def_start = now+' 00:00:00'
        def_end = now+' 23:59:59'
        start = self.get_argument('start', default=def_start, strip=True)
        end = self.get_argument('end', default=def_end, strip=True)
        go_person = 0
        tem_person = 0
        ico_person = 0
        dev_num = 0
        try:
            with DBContext('r') as session:
                # 通行总人数
                go_person = session.query(HistoryRecode).filter(between(HistoryRecode.pass_time, str(start), str(end))).count()
                # 绿码
                green = session.query(HistoryRecode).filter(between(HistoryRecode.pass_time, str(start), str(end))).filter(HistoryRecode.check_result == '3').count()
                # 黄码
                yellow = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).filter(
                    HistoryRecode.check_result == '2').count()
                # 红码
                red = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).filter(
                    HistoryRecode.check_result == '1').count()
                # 体温异常人数
                tem_person = session.query(HistoryRecode).filter(between(HistoryRecode.pass_time, str(start), str(end))).filter(HistoryRecode.temperature>='37.0').count()
                # 红黄码人数
                ico_person = session.query(HistoryRecode).filter(between(HistoryRecode.pass_time, str(start), str(end))).filter(HistoryRecode.check_result != '3').count()
                # 在线设备数
                all_num = session.query(TerminalInfo).count()
                up_num = session.query(TerminalInfo).filter(TerminalInfo.status == '2').count()
                dev_num = str(all_num)+' / '+str(up_num)
        except:
            pass
        return self.write(dict(code=0, msg='获取成功', go_person=go_person, tem_person=tem_person, ico_person=ico_person, dev_num=dev_num, green=green, yellow=yellow, red=red))


# 通行记录多条统计
class infoNumberHandler(BaseHandler):
    def get(self, *args, **kwargs):
        now = str(time.strftime("%Y-%m-%d", time.localtime()))
        def_start = now+' 00:00:00'
        def_end = now+' 23:59:59'
        start = self.get_argument('start', default=def_start, strip=True)
        end = self.get_argument('end', default=def_end, strip=True)
        x = []
        green_info = []
        yellow_info = []
        red_info = []
        try:
            s_end = str(start).split(' ')
            e_end = str(end).split(' ')
            start_time = time.mktime(time.strptime(str(s_end[0]), '%Y-%m-%d'))
            end_time = time.mktime(time.strptime(str(e_end[0]), '%Y-%m-%d'))
            # 间隔天数
            count_days = int((end_time - start_time) / (24 * 60 * 60))
            with DBContext('r') as session:
                if count_days == 1:
                    for i in range(count_days+1):
                        in_time = int(start_time) + (24 * 60 * 60 * i)
                        timeArray = time.localtime(in_time)
                        otherStyleTime = time.strftime("%Y-%m-%d", timeArray)
                        s_time = str(otherStyleTime) + ' 00:00:00'
                        e_time = str(otherStyleTime) + ' 23:59:59'
                        g_per = session.query(HistoryRecode).filter(
                            between(HistoryRecode.pass_time, str(s_time), str(e_time))).filter(
                            HistoryRecode.check_result == '3').count()
                        y_per = session.query(HistoryRecode).filter(
                            between(HistoryRecode.pass_time, str(s_time), str(e_time))).filter(
                            HistoryRecode.check_result == '2').count()
                        r_per = session.query(HistoryRecode).filter(
                            between(HistoryRecode.pass_time, str(s_time), str(e_time))).filter(
                            HistoryRecode.check_result == '1').count()

                        green_info.append(int(g_per))
                        yellow_info.append(int(y_per))
                        red_info.append(int(r_per))
                        x.append(str(otherStyleTime))
                elif count_days > 1:
                    for i in range(count_days):
                        in_time = int(start_time) + (24 * 60 * 60 * i)
                        timeArray = time.localtime(in_time)
                        otherStyleTime = time.strftime("%Y-%m-%d", timeArray)
                        s_time = str(otherStyleTime) + ' 00:00:00'
                        e_time = str(otherStyleTime) + ' 23:59:59'
                        g_per = session.query(HistoryRecode).filter(
                            between(HistoryRecode.pass_time, str(s_time), str(e_time))).filter(
                            HistoryRecode.check_result == '3').count()
                        y_per = session.query(HistoryRecode).filter(
                            between(HistoryRecode.pass_time, str(s_time), str(e_time))).filter(
                            HistoryRecode.check_result == '2').count()
                        r_per = session.query(HistoryRecode).filter(
                            between(HistoryRecode.pass_time, str(s_time), str(e_time))).filter(
                            HistoryRecode.check_result == '1').count()

                        green_info.append(int(g_per))
                        yellow_info.append(int(y_per))
                        red_info.append(int(r_per))
                        x.append(str(otherStyleTime))
                else:
                    g_per = session.query(HistoryRecode).filter(
                        between(HistoryRecode.pass_time, str(start), str(end))).filter(
                        HistoryRecode.check_result == '3').count()
                    y_per = session.query(HistoryRecode).filter(
                        between(HistoryRecode.pass_time, str(start), str(end))).filter(
                        HistoryRecode.check_result == '2').count()
                    r_per = session.query(HistoryRecode).filter(
                        between(HistoryRecode.pass_time, str(start), str(end))).filter(
                        HistoryRecode.check_result == '1').count()
                    x.append(str(s_end[0]))
                    green_info.append(int(g_per))
                    yellow_info.append(int(y_per))
                    red_info.append(int(r_per))
        except:
            pass
        return self.write(dict(code=0, msg='获取成功', x=x, green_info=green_info, yellow_info=yellow_info, red_info=red_info,count_days=count_days))


# 通行介质统计
class medNumberHandler(BaseHandler):
    def get(self, *args, **kwargs):
        now = str(time.strftime("%Y-%m-%d", time.localtime()))
        def_start = now+' 00:00:00'
        def_end = now+' 23:59:59'
        start = self.get_argument('start', default=def_start, strip=True)
        end = self.get_argument('end', default=def_end, strip=True)
        id_type = 0
        sh_type = 0
        ic_type = 0
        try:
            with DBContext('r') as session:
                id_type = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).filter(
                    HistoryRecode.check_type == '04').count()
                sh_type = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).filter(
                    HistoryRecode.check_type == '01').count()
                ic_type = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).filter(
                    HistoryRecode.check_type == '07').count()
        except:
            pass

        return self.write(dict(code=0, msg='获取成功', id_type=id_type, sh_type=sh_type, ic_type=ic_type))


# 设备状态
class devHandler(BaseHandler):
    def get(self, *args, **kwargs):
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=10, strip=True)
        limit_start = (int(page_size) - 1) * int(limit)
        log_list = []
        count = 0
        try:
            with DBContext('r') as session:
                count = session.query(TerminalInfo).count()
                log_info = session.query(TerminalInfo).order_by(TerminalInfo.terminal_sn).offset(limit_start).limit(
                    int(limit))

            for msg in log_info:
                data_dict = model_to_dict(msg)
                data_dict['create_time'] = str(data_dict['create_time'])
                data_dict['update_time'] = str(data_dict['update_time'])
                log_list.append(data_dict)
        except:
            pass
        return self.write(dict(code=0, msg='获取成功', count=count, data=log_list))


# 设备信息接口
class devApiHandler(RequestHandler):
    def get(self, *args, **kwargs):
        data = []
        code = 200
        try:
            with DBContext('r') as session:
                log_info = session.query(TerminalInfo).order_by(TerminalInfo.terminal_sn)
                for msg in log_info:
                    arr = {}
                    arr['sn'] = str(msg.terminal_sn if msg.terminal_sn else '')
                    arr['name'] = str(msg.terminal_name if msg.terminal_name else '')
                    arr['status'] = str(msg.status if msg.status else '')
                    arr['ip'] = str(msg.terminal_ip if msg.terminal_ip else '')
                    arr['location'] = str(msg.terminal_address if msg.terminal_address else '')
                    arr['model'] = str(msg.terminal_model if msg.terminal_model else '')
                    data.append(arr)
        except:
            code = 400
        return self.write(dict(code=code, msg='获取成功', data=data))


# 通行人接口
class personCheck(RequestHandler):
    def get(self, *args, **kwargs):
        nowtemp = str(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
        t = self.get_argument('t', default=nowtemp, strip=True)
        page_size = 1
        limit = 10
        limit_start = (int(page_size) - 1) * int(limit)
        data = []
        code = 200
        try:
            with DBContext('r') as session:
                nowtemp = str(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
                temp = time.strptime(t, "%Y-%m-%d %H:%M:%S")
                temps = int(time.mktime(temp))+5
                timeArray = time.localtime(temps)
                otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
                # log_info = session.query(HistoryRecode).filter(between(HistoryRecode.pass_time, str(start), str(end))).order_by(-HistoryRecode.pass_time).offset(limit_start).limit(int(limit))
                # log_info = session.query(HistoryRecode).filter(between(HistoryRecode.pass_time, str(t), str(otherStyleTime))).order_by(-HistoryRecode.pass_time).offset(limit_start).limit(int(limit))
                log_info = session.query(HistoryRecode).filter(HistoryRecode.pass_time > str(t)).filter(
                    HistoryRecode.pass_time <= str(otherStyleTime)).order_by(-HistoryRecode.pass_time).offset(
                    limit_start).limit(int(limit))

                for msg in log_info:
                    arr = {}
                    arr['checkResult'] = str(msg.check_result if msg.check_result else '')
                    arr['checkType'] = str(msg.check_type if msg.check_type else '')
                    arr['deviceSN'] = str(msg.sn_no if msg.sn_no else '')
                    try:
                        passtime = str(msg.pass_time).split(' ')
                        arr['passTime'] = passtime[1]
                    except:
                        arr['passTime'] = ''
                    arr['phone'] = str(msg.phone_number if msg.phone_number else '')
                    arr['sex'] = str(msg.sex if msg.sex else '')
                    arr['temperature'] = str(msg.temperature if msg.temperature else '')
                    arr['userName'] = str(msg.user_name if msg.user_name else '')
                    data.append(arr)
        except:
            code = 400
        return self.write(dict(code=code, msg='获取成功', data=data))


# 通行人数统计
class personTotalCheck(RequestHandler):
    def get(self, *args, **kwargs):
        now = str(time.strftime("%Y-%m-%d", time.localtime()))
        def_start = now + ' 00:00:00'
        def_end = now + ' 23:59:59'
        start = def_start
        end = def_end

        go_person = 0
        green = 0
        yellow = 0
        red = 0
        code = 200
        info = {}
        try:
            with DBContext('r') as session:
                # 通行总人数
                go_person = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).count()
                # 绿码
                green = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).filter(
                    HistoryRecode.check_result == '3').count()
                # 黄码
                yellow = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).filter(
                    HistoryRecode.check_result == '2').count()
                # 红码
                red = session.query(HistoryRecode).filter(
                    between(HistoryRecode.pass_time, str(start), str(end))).filter(
                    HistoryRecode.check_result == '1').count()
                info = {}
                info['totalCount'] = go_person
                info['green'] = green
                info['yellow'] = yellow
                info['red'] = red
                # arr.append(info)
        except:
            code = 400
            info = {}
            info['totalCount'] = go_person
            info['green'] = green
            info['yellow'] = yellow
            info['red'] = red
            # arr.append(info)
        return self.write(dict(code=code, msg='获取成功', data=info))


# 维护信息
class maintInfoCheck(RequestHandler):
    def get(self, *args, **kwargs):
        code = 200
        username = ''
        hospitalCode = '01'

        try:
            with DBContext('r') as session:
                # 通行总人数
                user = session.query(Users).filter(Users.superuser == '0').first()
                # 绿码
                hospital = session.query(HospitalOptions).filter(HospitalOptions.hospital_code == '01').first()
                if hospital:
                    hospitalCode = str(hospital.hospital_code)
                else:
                    hospitalCode = '01'
                username = str(user.nickname)
                info = {}
                info['hospitalCode'] = hospitalCode
                info['username'] = username
        except Exception as e:
            code = 400
            info = {}
            info['hospitalCode'] = hospitalCode
            info['username'] = username
            info['error'] = str(e)
        return self.write(dict(code=code, msg='获取成功', data=info))


# 驾驶舱（判断登录状态）
class cockpitHandler(BaseHandler):
    def get(self, *args, **kwargs):
        user_id = int(self.get_secure_cookie("user_id"))
        code = 0
        msg = ""
        try:
            if user_id:
                code = 0
            else:
                code = 400
        except Exception as e:
            msg = str(e)
            code = 400
        return self.write(dict(code=code, msg=msg))

app_mg_urls = [
    (r"/v2/app/opt_log/", LogHandler),
    (r"/register/", UserRegisterHandler),
    (r"/v2/accounts/password/", PasswordHandler),
    (r"/v2/accounts/reset_mfa/", ResetMFAHandler),
    (r"/v2/accounts/reset_pw/", ResetPasswordHandler),
    (r"/v2/accounts/token/", TokenHandler),
    (r"/are_you_ok/", LivenessProbe),
    (r"/v2/accounts/recode/", recodeHandler),
    (r"/v2/accounts/terminal/", terminalHandler),
    (r"/v2/accounts/terminalOp/", terminalOpHandler),
    (r"/v2/accounts/empNumber/", empNumberOpHandler),
    (r"/v2/accounts/infoNumber/", infoNumberHandler),
    (r"/v2/accounts/medNumber/", medNumberHandler),
    (r"/v2/accounts/devInfo/", devHandler),
    (r"/deviceinfo/", devApiHandler),
    (r"/personcheck/", personCheck),
    (r"/personcount/", personTotalCheck),
    (r"/maintinfo/", maintInfoCheck),
    (r"/cockpit/", cockpitHandler),
]

if __name__ == "__main__":
    pass
