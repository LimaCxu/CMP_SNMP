#!/usr/bin/env python
# -*-coding:utf-8-*-
"""
author : shenshuo
date   : 2017年11月21日
role   : 用户登录
"""

import json
import random
import time

from libs.base_handler import BaseHandler
from tornado.web import RequestHandler, HTTPError
from websdk.jwt_token import AuthToken, gen_md5
from websdk.tools import is_mail
from websdk.tools import is_tel
from libs.my_verify import MyVerify
from websdk.utils import mail_login
import pyotp
from websdk.db_context import DBContext
from models.admin import Users, Components, RolesComponents, Menus, RoleMenus, UserRoles, LoginLog, Teams, TeamsMember, Roles,Functions,RoleFunctions
from .configs_init import configs_init
from websdk.consts import const
from websdk.cache_context import cache_conn

from websdk.tools import convert
from ast import literal_eval
### LDAP
from websdk.ldap import LdapApi
# 获取ip
from static import get_ip

class LoginHandler(RequestHandler):
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        username = data.get('username', None)
        password = data.get('password', None)
        dynamic = data.get('dynamic', None)

        if not username or not password: return self.write(dict(code=-1, msg='账号密码不能为空'))

        redis_conn = cache_conn()
        configs_init('all')
        if is_mail(username):
            with DBContext('r') as session:
                user_info = session.query(Users).filter(Users.email == username, Users.password == gen_md5(password),
                                                        Users.status != '10').first()
            # login_mail = redis_conn.hget(const.APP_SETTINGS, const.EMAILLOGIN_DOMAIN)
            # if login_mail:
            #     if is_mail(username, login_mail.decode('utf-8')):
            #         email = username
            #         username = email.split("@")[0]
            #         email_server = redis_conn.hget(const.APP_SETTINGS, const.EMAILLOGIN_SERVER).decode('utf-8')
            #         if not email_server:
            #             return self.write(dict(code=-9, msg='请配置邮箱服务的SMTP服务地址'))
            #
            #         if not mail_login(email, password, email_server):
            #             return self.write(dict(code=-2, msg='邮箱登陆认证失败'))
            #
            #         with DBContext('r') as session:
            #             user_info = session.query(Users).filter(Users.email == email, Users.username == username,
            #                                                     Users.status != '10').first()
            #         if not user_info:
            #             return self.write(dict(code=-3, msg='邮箱认证通过，请根据邮箱完善用户信息', username=username, email=email))
        elif is_tel(username):
            with DBContext('r') as session:
                user_info = session.query(Users).filter(Users.tel == username, Users.password == gen_md5(password),
                                                        Users.status != '10').first()
        else:
            with DBContext('r') as session:
                user_info = session.query(Users).filter(Users.username == username, Users.password == gen_md5(password),
                                                        Users.status != '10').first()

            if not user_info:
                # redis_conn = cache_conn()
                # configs_init('all')
                ldap_login = redis_conn.hget(const.APP_SETTINGS, const.LDAP_ENABLE)
                ldap_login = convert(ldap_login)
                if ldap_login != '1':
                    return self.write(dict(code=-4, msg='账号密码错误'))

                ### 如果开启了LDAP认证 则进行LDAP认证
                else:
                    ####
                    config_info = redis_conn.hgetall(const.APP_SETTINGS)
                    config_info = convert(config_info)
                    ldap_ssl = True if config_info.get(const.LDAP_USE_SSL) == '1' else False

                    obj = LdapApi(config_info.get(const.LDAP_SERVER_HOST), config_info.get(const.LDAP_ADMIN_DN),
                                  config_info.get(const.LDAP_ADMIN_PASSWORD),
                                  int(config_info.get(const.LDAP_SERVER_PORT, 389)),
                                  ldap_ssl)

                    ldap_pass_info = obj.ldap_auth(username, password, config_info.get(const.LDAP_SEARCH_BASE),
                                                   config_info.get(const.LDAP_SEARCH_FILTER))

                    if ldap_pass_info[0]:
                        with DBContext('r') as session:
                            if not ldap_pass_info[2]:
                                return self.write(dict(code=-11, msg='LDAP认证成功，但是没有找到用户邮箱，请完善！'))
                            else:
                                user_info = session.query(Users).filter(Users.email == ldap_pass_info[2],
                                                                        Users.username == username,
                                                                        Users.status != '10').first()
                            if not user_info:
                                return self.write(dict(code=-3, msg='LDAP认证通过，完善用户信息', username=ldap_pass_info[1],
                                                       email=ldap_pass_info[2]))
                    else:
                        return self.write(dict(code=-4, msg='账号密码错误'))

        if 'user_info' not in dir():
            return self.write(dict(code=-4, msg='账号异常'))

        if user_info.status != '0':
            return self.write(dict(code=-4, msg='账号被禁用'))

        # is_superuser = True if user_info.superuser == '0' else False
        is_superuser = int(user_info.superuser)

        ### 如果被标记为必须动态验证切没有输入动态密钥，则跳转到二维码添加密钥的地方
        ### 默认为 True， False 则全局禁用MFA
        mfa_global = False if convert(redis_conn.hget(const.APP_SETTINGS, const.MFA_GLOBAL)) == '1' else True
        if mfa_global and user_info.google_key:
            if not dynamic:
                ### 第一次不带MFA的认证
                return self.write(dict(code=1, msg='跳转二次认证'))
            else:
                ### 二次认证
                t_otp = pyotp.TOTP(user_info.google_key)
                if t_otp.now() != str(dynamic):
                    return self.write(dict(code=-5, msg='MFA错误'))

        user_id = str(user_info.user_id)
        ### 生成token 并写入cookie
        # token_exp_hours = redis_conn.hget(const.APP_SETTINGS, const.TOKEN_EXP_TIME)
        # if token_exp_hours and convert(token_exp_hours):
        #     token_info = dict(user_id=user_id, username=user_info.username, nickname=user_info.nickname,
        #                       email=user_info.email, is_superuser=is_superuser, exp_hours=token_exp_hours)
        # else:

        if user_info.auth_key is None:
            token_info = dict(user_id=user_id, username=user_info.username, nickname=user_info.nickname,
                              email=user_info.email, is_superuser=is_superuser, exp_time=1100)
            auth_token = AuthToken()
            auth_key = auth_token.encode_auth_token(**token_info)
            with DBContext('w', None, True) as session:
                session.query(Users).filter(Users.user_id == int(user_id)).update({'auth_key': str(auth_key.decode())})
                session.commit()
            auth_key = auth_key.decode()
            self.set_cookie('auth_key', auth_key, expires_days=1)
        elif user_info.auth_key:
            auth_token = AuthToken()
            is_token = auth_token.decode_auth_token(user_info.auth_key)
            try:
                if is_token['status']:
                    token_info = dict(user_id=user_id, username=user_info.username, nickname=user_info.nickname,
                                      email=user_info.email, is_superuser=is_superuser, exp_time=1100)
                    auth_token = AuthToken()
                    auth_key = auth_token.encode_auth_token(**token_info)
                    with DBContext('w', None, True) as session:
                        session.query(Users).filter(Users.user_id == int(user_id)).update(
                            {'auth_key': str(auth_key.decode())})
                        session.commit()
                    auth_key = auth_key.decode()
                else:
                    auth_key = user_info.auth_key
            except:
                auth_key = user_info.auth_key
            self.set_cookie('auth_key', auth_key, expires_days=1)
        else:
            token_exp_hours = redis_conn.hget(const.APP_SETTINGS, const.TOKEN_EXP_TIME)
            if token_exp_hours and convert(token_exp_hours):
                token_info = dict(user_id=user_id, username=user_info.username, nickname=user_info.nickname,
                                  email=user_info.email, is_superuser=is_superuser, exp_hours=token_exp_hours)
            else:
                token_info = dict(user_id=user_id, username=user_info.username, nickname=user_info.nickname,
                                  email=user_info.email, is_superuser=is_superuser, exp_time=1100)
            auth_token = AuthToken()
            auth_key = auth_token.encode_auth_token(**token_info)
            auth_key = auth_key.decode()


        login_ip_list = self.request.headers.get("X-Forwarded-For")
        if login_ip_list:
            login_ip = login_ip_list.split(",")[0]
            with DBContext('w', None, True) as session:
                session.query(Users).filter(Users.user_id == user_id).update({Users.last_ip: login_ip})
                session.commit()
        # 角色信息
        role_name = ''
        try:
            role_info = session.query(Roles).outerjoin(UserRoles, UserRoles.user_id == user_id).filter(Roles.role_id == UserRoles.role_id, UserRoles.status == 0).first()
            role_name = role_info.role_name
        except:
            role_name = ''
        self.set_secure_cookie("nickname", user_info.nickname)
        self.set_secure_cookie("username", user_info.username)
        self.set_secure_cookie("role_name", role_name)
        self.set_secure_cookie("user_id", str(user_info.user_id))


        ### 后端权限写入缓存
        my_verify = MyVerify(user_id, is_superuser)
        my_verify.write_verify()
        ### 前端权限写入缓存
        # get_user_rules(user_id, is_superuser)
        # 写入登录日志
        with DBContext('w', None, True) as session:
            try:
                ip_info = get_ip.getip()
                ip = ip_info['ip']
                address = ip_info['address']
            except:
                ip = ""
                address = ""

            log = LoginLog(user_id=user_info.user_id, ip=ip, time=int(time.time()), address=address)
            session.add(log)
            session.commit()
        # 默认进入用户的第一个团队,如果没有则进入用户已加入的团队，如果还没有则默认创建一个
        with DBContext('w', None, True) as session:
            teams = session.query(Teams).filter(Teams.user_id == user_id).order_by(Teams.id).first()
            # 总管理员默认创建一个团队，如有则不创建
            if is_superuser == 0:
                if teams:
                    t_id = teams.id
                else:
                    try:
                        # 创建默认团队
                        with DBContext('w', None, True) as session:
                            color = ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#00FFFF', '#FF00FF', '#C0C0C0', '#A52A2A',
                                     '#FF9900', '#FF00CC', '#2d8cf0', '#5cadff', '#2b85e4', '#2db7f5', '#19be6b', '#ed4014',
                                     '#17233d', '#515a6e', '#808695']
                            c = random.sample(color, 1)
                            team = Teams(user_id=user_id, name='我的团队', color=c, time=int(time.time()), is_del=0)
                            session.add(team)
                            session.flush()
                            t_id = team.id
                            session.commit()
                    except Exception as e:
                        pass
            else:
                if teams:
                    t_id = teams.id
                else:
                    join_team = session.query(TeamsMember).filter(TeamsMember.user_id == user_id).order_by(TeamsMember.id).first()
                    if teams:
                        t_id = teams.id
                    else:
                        if join_team:
                            t_id = join_team.t_id
                        else:
                            t_id = 0;
                        # ins_log.read_log('error', '错误日志:{err}'.format(err=e))
            # teams = session.query(Teams).filter(Teams.user_id == user_id).order_by(Teams.id).first()
            # if teams:
            #     t_id = teams.id
            # else:
            #     join_teams = session.query(TeamsMember).filter(TeamsMember.user_id == user_id).order_by(TeamsMember.id).first()
            #     if join_teams:
            #         t_id = join_teams.t_id
            #     else:
            #         color = ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#00FFFF', '#FF00FF', '#C0C0C0', '#A52A2A',
            #                  '#FF9900', '#FF00CC', '#2d8cf0', '#5cadff', '#2b85e4', '#2db7f5', '#19be6b', '#ed4014', '#17233d', '#515a6e', '#808695']
            #         c =  random.sample(color, 1)
            #         create_teams = Teams(user_id=user_id, time=int(time.time()), name="我的团队", color=c)
            #         session.add(create_teams)
            #         session.flush()
            #         t_id = create_teams.id
            #         session.commit()
            #
            #         # 默认追加一个团队总管理员权限
            #         roles = Roles(role_name='主管理员', t_id=t_id, description='团队创建者者默认拥有团队的完整管理权限，每个团队只允许拥有一个主管理员。',
            #                       status='0')
            #         session.add(roles)
            #         session.commit()
            #         # t = session.query(Teams).filter(Teams.user_id == user_id).order_by(-Teams.id).first()
            #         # t_id = t.id
        #############################################################################################
        # 我的团队列表
        myteams = session.query(Teams.id, Teams.name, Teams.color).outerjoin(TeamsMember, TeamsMember.user_id == Teams.user_id).filter(Teams.user_id == user_id).all()
        team_res = []
        try:
            if myteams:
                for i in myteams:
                    arr = {}
                    arr['id'] = i.id
                    arr['name'] = i.name
                    name = str(i.name)
                    arr['avator'] = name[0]
                    arr['color'] = i.color
                    if int(i.id) == int(t_id):
                        arr['active'] = 1
                    else:
                        arr['active'] = 0
                    team_res.append(arr)
        except:
            team_res = []
        # 当前团队信息
        team_info = {}
        with DBContext('w') as session:
            try:
                myteams = session.query(Teams).filter(Teams.id == int(t_id)).first()
                if myteams:
                   team_info = {'id': int(t_id), 'name': myteams.name}
            except Exception as e:
                team_info = {'error': str(e)}
        self.set_secure_cookie("teams", str(t_id))
        # return self.request
        return self.write(dict(code=0, auth_key=auth_key, username=user_info.username,
                               nickname=user_info.nickname, teams=int(t_id), teamList=team_res, teamInfo=team_info, roleName=role_name, msg='登录成功'))
# 根据func_id获取所有子级
def getFuncChild(func_id):
    res = []
    try:
        if func_id:
            with DBContext('r') as session:
                lists = session.query(Functions).filter(Functions.app_code == func_id, Functions.status == 0).all()
                if lists:
                    for i in lists:
                        if int(i.app_code) == func_id:
                            res.append(i.func_id)
                            res.extend(getFuncChild(i.func_id))
                        else:
                            res.append(i.func_id)
    except:
        res = []
    return res

class LogoutHandler(BaseHandler):
    def get(self):
        self.clear_all_cookies()
        raise HTTPError(401, 'logout')

    def post(self):
        self.clear_all_cookies()
        raise HTTPError(401, 'logout')


class AuthorizationHandler(BaseHandler):
    async def get(self, *args, **kwargs):

        page_data, component_data = {'all': False}, {'all': False}

        with DBContext('r') as session:

            if self.request_is_superuser == 0:
                components_info = session.query(Components.component_name).filter(Components.status == '0').all()
                page_data['all'] = True
                for msg in components_info: component_data[msg[0]] = True

            else:
                this_menus = session.query(Menus.menu_name,Menus.menu_id).outerjoin(RoleMenus,
                                                                      Menus.menu_id == RoleMenus.menu_id).outerjoin(
                    UserRoles, RoleMenus.role_id == UserRoles.role_id).filter(UserRoles.user_id == self.request_user_id,
                                                                              UserRoles.status == '0',
                                                                              Menus.status == '0').all()

                this_components = session.query(Components.component_name).all()
                m_arr = []
                arr = []
                if this_menus:
                    for i in this_menus:
                        menu_info = session.query(Menus).filter(Menus.menu_id == int(i[1])).first()
                        arr.append(int(i[1]))
                        if menu_info.c_id != 0:
                            m_arr.append(int(menu_info.c_id))
                        else:
                            m_arr.append(int(menu_info.menu_id))
                if m_arr:
                    m_arr = list(set(m_arr))
                    m_arr = m_arr + arr
                    m_arr = list(set(m_arr))
                    for k in m_arr:
                        info = session.query(Menus).filter(Menus.menu_id == k).first()
                        page_data[info.menu_name] = True

                # for p in this_menus: page_data[p[0]] = True
                for c in this_components: component_data[c[0]] = True

        data = dict(rules=dict(page=page_data, component=component_data))
        return self.write(dict(data=data, code=0, msg='获取前端权限成功'))


# class AuthorizationHandler(BaseHandler):
#     def get(self, *args, **kwargs):
#         user_id = self.get_current_id()
#
#         redis_conn = cache_conn()
#         page = redis_conn.hget("{}_rules".format(user_id), 'page')
#         component = redis_conn.hget("{}_rules".format(user_id), 'component')
#
#         data = dict(rules=dict(page=literal_eval(convert(page)), component=literal_eval(convert(component))))
#         return self.write(dict(data=data, code=0, msg='获取前端权限成功'))


def get_user_rules(user_id, is_superuser=False):
    page_data = {}
    component_data = {}

    with DBContext('r') as session:

        if is_superuser == 0:
            components_info = session.query(Components.component_name).filter(Components.status == '0').all()
            page_data['all'] = True
            component_data['all'] = True
            for msg in components_info:
                component_data[msg[0]] = True

        else:
            this_menus = session.query(Menus.menu_name).outerjoin(RoleMenus,
                                                                  Menus.menu_id == RoleMenus.menu_id).outerjoin(
                UserRoles, RoleMenus.role_id == UserRoles.role_id).filter(UserRoles.user_id == user_id,
                                                                          UserRoles.status == '0',
                                                                          Menus.status == '0').all()

            this_components = session.query(Components.component_name).outerjoin(RolesComponents,
                                                                                 Components.comp_id == RolesComponents.comp_id
                                                                                 ).outerjoin(
                UserRoles, RolesComponents.role_id == UserRoles.role_id).filter(UserRoles.user_id == user_id,
                                                                                UserRoles.status == '0',
                                                                                Components.status == '0').all()

            ## 如果不是超级用户 插入一个没有权限的
            page_data['all'] = False
            component_data['all'] = False
            for p in this_menus:
                page_data[p[0]] = True

            for c in this_components:
                component_data[c[0]] = True

    redis_conn = cache_conn()
    redis_conn.hmset("{}_rules".format(user_id), dict(page=page_data, component=component_data))


login_urls = [
    (r"/login/", LoginHandler),
    (r"/logout/", LogoutHandler),
    (r"/authorization/", AuthorizationHandler),
]

if __name__ == "__main__":
    pass
