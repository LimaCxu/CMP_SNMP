#!/usr/bin/env python
# -*-coding:utf-8-*-
"""
author : shenshuo
date   : 2017年11月20日11:10:29
role   : 用户管理API

status = '0'    正常
status = '10'   逻辑删除
status = '20'   禁用
"""
import hashlib
import json
import random
import time
from websdk.jwt_token import AuthToken
import psutil
import shortuuid
import base64
from websdk.jwt_token import gen_md5
from websdk.tools import check_password
from libs.base_handler import BaseHandler
from websdk.db_context import DBContext
from models.admin import Users, UserRoles,model_to_dict, LoginLog, OperationRecord, Teams, TeamsMember, Roles, Menus, RoleMenus, RoleFunctions, Functions, Components, RolesComponents
from websdk.consts import const
from websdk.cache_context import cache_conn
from websdk.tools import is_mail
from websdk.tools import is_tel
from websdk.web_logs import ins_log

class UserHandler(BaseHandler):
    def get(self, *args, **kwargs):
        key = self.get_argument('key', default=None, strip=True)
        value = self.get_argument('value', default=None, strip=True)
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=30, strip=True)
        limit_start = (int(page_size) - 1) * int(limit)
        user_list = []
        with DBContext('r') as session:
            if key and value:
                count = session.query(Users).filter(Users.status != '10').filter_by(**{key: value}).count()
                user_info = session.query(Users).filter(Users.status != '10').filter_by(**{key: value}).order_by(
                    Users.user_id).offset(limit_start).limit(int(limit))
            else:
                count = session.query(Users).filter(Users.status != '10').count()
                user_info = session.query(Users).filter(Users.status != '10').order_by(Users.user_id).offset(
                    limit_start).limit(int(limit))

            all_user = session.query(Users).filter(Users.status != '10').all()
            if int(limit) > 200:
                user_info = all_user

        for msg in user_info:
            data_dict = model_to_dict(msg)
            data_dict.pop('password')
            data_dict.pop('google_key')
            data_dict['last_login'] = str(data_dict['last_login'])
            data_dict['ctime'] = str(data_dict['ctime'])
            user_list.append(data_dict)

        redis_conn = cache_conn()
        redis_conn.delete(const.USERS_INFO) ### 清空集合数据
        with redis_conn.pipeline(transaction=False) as p:
            for msg in all_user:
                data_dict = model_to_dict(msg)
                data_dict.pop('password')
                data_dict.pop('google_key')
                data_dict['last_login'] = str(data_dict['last_login'])
                data_dict['ctime'] = str(data_dict['ctime'])
                nickname_key = bytes(data_dict['nickname'] + '__contact', encoding='utf-8')
                p.hmset(nickname_key, {"tel": data_dict["tel"], "email": data_dict["email"]})
                p.sadd(const.USERS_INFO, json.dumps(data_dict))
            p.execute()
        self.write(dict(code=0, msg='获取用户成功', count=count, data=user_list))

    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        username = data.get('username', None)
        nickname = data.get('nickname', None)
        password = data.get('password', None)
        department = data.get('department', None)
        tel = data.get('tel', None)
        # wechat = data.get('wechat', None)
        # no = data.get('no', None)
        email = data.get('email', None)
        user_state = data.get('user_state', '0')
        if not username or not nickname or not department or not tel or not email:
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
            password = 'c863619b0a2141d51f8b7929e1e70658'
        else:
            if not check_password(password):
                return self.write(dict(code=-5, msg='密码复杂度： 超过8位，英文加数字，大小写，没有特殊符号'))
            password = gen_md5(password)

        mfa = base64.b32encode(bytes(str(shortuuid.uuid() + shortuuid.uuid())[:-9], encoding="utf-8")).decode("utf-8")
        # 创建用户
        with DBContext('w', None, True) as session:
            user = Users(username=username, password=password, nickname=nickname, department=department, tel=tel, email=email, google_key=mfa, superuser='10', status=user_state)
            session.add(user)
            session.flush()
            user_id = user.user_id
            session.commit()
        # try:
        #     # 创建默认团队
        #     with DBContext('w', None, True) as session:
        #         color = ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#00FFFF', '#FF00FF', '#C0C0C0', '#A52A2A',
        #                  '#FF9900', '#FF00CC', '#2d8cf0', '#5cadff', '#2b85e4', '#2db7f5', '#19be6b', '#ed4014',
        #                  '#17233d', '#515a6e', '#808695']
        #         c = random.sample(color, 1)
        #         team = Teams(user_id=user_id, name=str(department), color=c, time=int(time.time()), is_del=0)
        #         session.add(team)
        #         session.flush()
        #         t_id = team.id
        #         session.commit()
        #     # 给团队默认角色组
        #     with DBContext('w', None, True) as session:
        #         admin_role = Roles(role_name='主管理员', status=0, t_id=t_id, is_admin=1, description='团队主管理员，默认拥有团队所有权限，每个团队只可以有一个主管理员，但此身份可以转移给其他成员')
        #         session.add(admin_role)
        #         session.flush()
        #         admin_id = admin_role.role_id
        #         session.commit()
        #         # 创始人拥有主管理员权限
        #         user_role = UserRoles(role_id=admin_id, user_id=user_id, status=0)
        #         session.add(user_role)
        #         session.commit()
        #
        #         server_role = Roles(role_name='资产管理员', status=0, t_id=t_id, is_admin=0, description='负责管理团队资产信息，以及监控数据管理')
        #         session.add(server_role)
        #         session.flush()
        #         server_id = server_role.role_id
        #         session.commit()
        #     # 给角色组分配菜单权限和功能权限
        #     with DBContext('w', None, True) as session:
        #         menu_list = session.query(Menus).filter(Menus.is_show == 0).all()
        #         if menu_list:
        #             for i in menu_list:
        #                 a_menu_role = RoleMenus(role_id=admin_id, menu_id=i.menu_id)
        #                 session.add(a_menu_role)
        #                 session.commit()
        #                 if i.func_id:
        #                     # 授权功能
        #                     func_id = int(i.func_id)
        #                     func_arr = getFuncChild(func_id)
        #                     if func_arr:
        #                         for f in func_arr:
        #                             func_role = RoleFunctions(role_id=admin_id, func_id=int(f), status=0)
        #                             session.add(func_role)
        #                             session.commit()
        #         # 资产管理员拥有的菜单
        #         server_menu = session.query(Menus).filter(Menus.name == '资产管理').first()
        #         zb_menu = session.query(Menus).filter(Menus.name == '监控告警').first()
        #         home_menu = session.query(Menus).filter(Menus.name == '首页').first()
        #         ser_menu_id = []
        #         ser_menu_id.append(int(server_menu.menu_id))
        #         ser_menu_id.append(int(zb_menu.menu_id))
        #         ser_menu_id.append(int(home_menu.menu_id))
        #         server_func_id = []
        #         server_func_id.append(int(server_menu.func_id))
        #         server_func_id.append(int(zb_menu.func_id))
        #         server_func_id.append(int(home_menu.func_id))
        #         if ser_menu_id:
        #             for m in ser_menu_id:
        #                 s_menu = RoleMenus(role_id=server_id, menu_id=m, status=0)
        #                 session.add(s_menu)
        #                 session.commit()
        #         ser_menu_all = session.query(Menus).filter(Menus.c_id.in_(ser_menu_id)).all()
        #         if ser_menu_all:
        #             for m in ser_menu_all:
        #                 server_func_id.append(int(m.func_id))
        #                 server_menu = RoleMenus(role_id=server_id, menu_id=m.menu_id, status=0)
        #                 session.add(server_menu)
        #                 session.commit()
        #         if server_func_id:
        #             for i in server_func_id:
        #                 # 授权功能
        #                 if i:
        #                     func_id = int(i)
        #                     func_arr = getFuncChild(func_id)
        #                     if func_arr:
        #                         for f in func_arr:
        #                             func_role = RoleFunctions(role_id=server_id, func_id=int(f), status=0)
        #                             session.add(func_role)
        #                             session.commit()
        # except Exception as e:
        #     ins_log.read_log('error', '错误日志:{err}'.format(err=e))
        self.write(dict(code=0, msg='如果没填写密码 则新用户密码为：leisurecloud'))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        user_id = data.get('user_id', None)
        if not user_id:
            return self.write(dict(code=-1, msg='不能为空'))

        with DBContext('w', None, True) as session:
            user_info = session.query(Users.superuser).filter(Users.user_id == user_id).first()
            if int(user_info[0]) == '0':
                return self.write(dict(code=-2, msg='系统管理员用户无法删除'))

            session.query(Users).filter(Users.user_id == user_id).delete(synchronize_session=False)
            session.query(UserRoles).filter(UserRoles.user_id == user_id).delete(synchronize_session=False)

        self.write(dict(code=0, msg='删除成功'))

    def put(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        key = data.get('key', None)
        value = data.get('value', None)
        user_id = data.get('user_id', None)

        if not key or not value or not user_id:
            return self.write(dict(code=-1, msg='不能为空'))

        try:
            with DBContext('w', None, True) as session:
                user_info = session.query(Users.superuser).filter(Users.user_id == user_id).first()
                if int(user_info[0]) == 0:
                    return self.write(dict(code=-2, msg='系统管理员用户无法更改'))
                session.query(Users).filter(Users.user_id == user_id).update({key: value})
        except Exception as e:
            return self.write(dict(code=-2, msg='修改失败，请检查数据是否合法或者重复'))

        self.write(dict(code=0, msg='编辑成功'))

    def patch(self, *args, **kwargs):
        """禁用、启用"""
        data = json.loads(self.request.body.decode("utf-8"))
        user_id = str(data.get('user_id', None))
        msg = '用户不存在'

        if not user_id:
            return self.write(dict(code=-1, msg='不能为空'))

        with DBContext('r') as session:
            user_info = session.query(Users.superuser).filter(Users.user_id == user_id).first()
            if int(user_info[0]) == 0:
                return self.write(dict(code=-2, msg='系统管理员用户无法更改状态'))
            user_status = session.query(Users.status).filter(Users.user_id == user_id, Users.status != 10).first()
        if not user_status:
            return self.write(dict(code=-2, msg=msg))

        if user_status[0] == '0':
            msg = '用户禁用成功'
            new_status = '20'

        elif user_status[0] == '20':
            msg = '用户启用成功'
            new_status = '0'
        else:
            new_status = '10'

        with DBContext('w', None, True) as session:
            session.query(Users).filter(Users.user_id == user_id, Users.status != '10').update(
                {Users.status: new_status})

        return self.write(dict(code=0, msg=msg))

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
class UserTreeHandler(BaseHandler):
    def get(self, *args, **kwargs):
        user_list = []
        with DBContext('r') as session:
            user_info = session.query(Users).filter(Users.status == '0').all()

        for msg in user_info:
            data_dict = model_to_dict(msg)
            user_list.append(data_dict)

        _tree = [{"label": "all", "children": []}]
        if user_list:
            tmp_tree = {"department": {}, "nickname": {}}

            for t in user_list:
                department, nickname, user_id = t["department"], t['nickname'], t['user_id']

                # 因为是第一层所以没有parent
                tmp_tree["department"][department] = {"label": department, "parent": "all", "children": [],
                                                      "id": shortuuid.uuid()}

                tmp_tree["nickname"][department + "|" + nickname] = {
                    "label": nickname, "parent": department, "department": department, "id": nickname
                }

            for tmp_group in tmp_tree["nickname"].values():
                tmp_tree["department"][tmp_group["parent"]]["children"].append(tmp_group)

            for tmp_git in tmp_tree["department"].values():
                _tree[0]["children"].append(tmp_git)

            return self.write(dict(code=0, msg='获取用户Tree成功', data=_tree[0]["children"]))
        else:
            return self.write(dict(code=0, msg='获取用户Tree失败', data=_tree[0]["children"]))


class LoginInfo(BaseHandler):
    # 登录信息
    def get(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        with DBContext('r') as session:
            try:
                user_info = session.query(Users).filter(Users.user_id == user_id).first()
                login_count = session.query(LoginLog).filter(LoginLog.user_id == user_id).count()
                info = session.query(LoginLog).filter(LoginLog.user_id == user_id).order_by(-LoginLog.time).first()
                if info.time:
                    timeStamp = int(info.time)
                    timeArray = time.localtime(timeStamp)
                    otherStyleTime = time.strftime("%m-%d %H:%M:%S", timeArray)
                else:
                    otherStyleTime = ""
                oper_count = session.query(OperationRecord).filter(OperationRecord.username == user_info.username).count()
                user_name = user_info.nickname
                l_count = login_count
                o_count = oper_count
                res = {'user_name': user_name, 'l_count': l_count, 'o_count': o_count, 'time': otherStyleTime, 'addr': info.address, 'ip': info.ip}
                code = 0
            except:
                res = {}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class LoginList(BaseHandler):
    # 登录信息列表
    def get(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        page_size = self.get_argument('page', default=1, strip=True)
        limit = self.get_argument('limit', default=10, strip=True)
        limit_start = (int(page_size) - 1) * int(limit)
        list = []
        count = 0
        code = 400
        with DBContext('r') as session:
            try:
                count = session.query(LoginLog).filter(LoginLog.user_id == user_id).count()
                login_info = session.query(LoginLog).filter(LoginLog.user_id == user_id).order_by(-LoginLog.time).offset(limit_start).limit(int(limit))
                if login_info:
                    for i in login_info:
                        arr = {}
                        if i.time:
                            timeStamp = int(i.time)
                            timeArray = time.localtime(timeStamp)
                            otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
                        else:
                            otherStyleTime = ""
                        arr['time'] = otherStyleTime
                        arr['ip'] = i.ip
                        arr['address'] = i.address
                        list.append(arr)
                    code = 0
            except:
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=list, count=count))


class UserInfo(BaseHandler):
    def get(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        res = {}
        code = 400
        with DBContext('r') as session:
            try:
                user_info = session.query(Users).filter(Users.user_id == user_id).first()

                if user_info:
                    email = user_info.email
                    nickname = user_info.nickname
                    username = user_info.username
                    phone = user_info.tel
                    token = user_info.auth_key

                    s = '*'
                    string = list(phone)
                    for i in range(2, 7):
                        string[i] = s
                    tel = ''.join(string)
                res = {'email': email, 'nickname': nickname, 'username': username, 'phone': tel, 'token': token}
                code = 0
            except:
                res = {}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class UpdateNickname(BaseHandler):
    # 修改昵称
    def post(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        info = json.loads(self.request.body.decode("utf-8"))
        nickname = info.get('nickname', None)
        code = 400
        with DBContext('r') as session:
            try:
                user_info = session.query(Users).filter(Users.user_id == user_id).first()
                if user_info:
                    user_info.nickname = nickname
                    session.commit()
                code = 0
            except:
                code = 400
        return self.write(dict(code=code, msg='修改成功'))


class verificationPwd(BaseHandler):
    # 验证密码
    def post(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        info = json.loads(self.request.body.decode("utf-8"))
        password = str(info.get('password', None))
        code = 400
        if password:
            pwd = hashlib.md5(password.encode(encoding='UTF-8')).hexdigest()

            with DBContext('r') as session:
                try:
                    user_info = session.query(Users).filter(Users.user_id == user_id).first()
                    if user_info:
                        if str(user_info.password) == pwd:
                            code = 0
                except:
                    code = 400
        return self.write(dict(code=code, msg='验证成功'))


class SendEmail(BaseHandler):
    # 发送验证码
    def get(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        email = self.get_argument('email', default=None, strip=True)
        code = 'SSHRRFHXQANGQBDJ'
        # info = json.loads(self.request.body.decode("utf-8"))
        # password = str(info.get('password', None))
        # code = 400
        # if password:
        #     pwd = hashlib.md5(password.encode(encoding='UTF-8')).hexdigest()
        #
        #     with DBContext('r') as session:
        #         try:
        #             user_info = session.query(Users).filter(Users.user_id == user_id).first()
        #             if user_info:
        #                 if str(user_info.password) == pwd:
        #                     code = 0
        #         except:
        #             code = 400
        return self.write(dict(code=0, msg='验证成功'))


class CreateTeam(BaseHandler):
    # 创建团队
    def get(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        name = self.get_argument('name', default='我的团队', strip=True)
        code = 400
        res = {}
        with DBContext('w') as session:
            try:
                myteams = session.query(Teams).filter(Teams.user_id == user_id, Teams.name == name).first()
                if myteams:
                    code = 300
                else:
                    color = ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#00FFFF', '#FF00FF', '#C0C0C0', '#A52A2A',
                             '#FF9900', '#FF00CC', '#2d8cf0', '#5cadff', '#2b85e4', '#2db7f5', '#19be6b', '#ed4014',
                             '#17233d', '#515a6e', '#808695']
                    c = random.sample(color, 1)
                    teams = Teams(user_id=int(user_id), name=str(name), time=int(time.time()), color=c)
                    session.add(teams)
                    session.flush()
                    id = teams.role_id
                    session.commit()
                    code = 0
                res = {}
                team_res = []
                # 我的团队列表
                myteams = session.query(Teams.id, Teams.name, Teams.color).outerjoin(TeamsMember, TeamsMember.user_id == Teams.user_id).filter(Teams.user_id == user_id).all()
                team_res = []
                team_id = self.get_secure_cookie("teams")
                try:
                    if myteams:
                        for i in myteams:
                            arr = {}
                            arr['id'] = i.id
                            arr['name'] = i.name
                            name = str(i.name)
                            arr['avator'] = name[0]
                            arr['color'] = i.color
                            if int(i.id) == int(team_id):
                                arr['active'] = 1
                            else:
                                arr['active'] = 0
                            team_res.append(arr)
                except:
                    team_res = []

                # 默认追加一个团队总管理员权限
                roles = Roles(role_name='主管理员', t_id=id, description='团队创建者者默认拥有团队的完整管理权限，每个团队只允许拥有一个主管理员。', status='0')
                session.add(roles)
                session.commit()
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='创建成功', res=res, team_res=team_res))


class GetTeamList(BaseHandler):
    # 查看我的团队列表
    def get(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        team_id = self.get_secure_cookie("teams")
        code = 400
        res = []
        with DBContext('w') as session:
            try:
                myteams = session.query(Teams).outerjoin(TeamsMember, TeamsMember.user_id == Teams.user_id).filter(Teams.user_id == user_id).all()
                if myteams:
                   for i in myteams:
                        arr = {}
                        arr['id'] = i.id
                        member_count = session.query(TeamsMember).filter(TeamsMember.t_id == i.id).count()
                        arr['member'] = int(member_count)+1
                        arr['name'] = i.name
                        name = str(i.name)
                        arr['avator'] = name[0]
                        arr['color'] = i.color
                        arr['is_del'] = i.is_del

                        create_time = i.time
                        timeArray = time.localtime(create_time)
                        cTime = time.strftime("%Y--%m--%d %H:%M:%S", timeArray)
                        arr['time'] = cTime
                        if int(i.id) == int(team_id):
                            arr['active'] = 1
                        else:
                            arr['active'] = 0

                        # 判断当前用户是否为该团队的创始人
                        t_info = session.query(Teams).filter(Teams.id == i.id, Teams.user_id == user_id).first()
                        if t_info:
                            is_admin = 1
                        else:
                            is_admin = 0
                        arr['is_admin'] = is_admin
                        res.append(arr)
                code = 0
            except Exception as e:
                res = [{'error': str(e)}]
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class GetTeam(BaseHandler):
    # 查看当前所在团队信息
    def get(self, *args, **kwargs):
        user_id = self.get_secure_cookie("user_id")
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        res = {}
        with DBContext('w') as session:
            try:
                myteams = session.query(Teams).filter(Teams.id == team_id).first()
                if myteams:
                   name = str(myteams.name)
                   avator = name[0]
                   create_time = myteams.time
                   timeArray = time.localtime(create_time)
                   cTime = time.strftime("%Y--%m--%d %H:%M:%S", timeArray)

                   member = session.query(TeamsMember).filter(TeamsMember.t_id == team_id).count()
                   memberNum = int(member)+1
                   # 团队创始人信息
                   c_team = session.query(Users.nickname).filter(Users.user_id == int(user_id)).first()
                   c_nickname = ""
                   c_avator = ""
                   if c_team:
                       c_nickname = str(c_team.nickname)
                       c_avator = c_nickname[0]
                   res = {'id': team_id, 'name': name, 'color': myteams.color, 'avator': avator, 'time': cTime, 'c_avator': c_avator, 'c_nickname': c_nickname, 'memberNum': memberNum}
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res, team_id=team_id))


class GetTeamMember(BaseHandler):
    # 查看当前所在团队成员信息
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        res = []
        with DBContext('w') as session:
            try:
                team_info = session.query(Teams).filter(Teams.id == team_id).first()
                c_user = session.query(Users).filter(Users.user_id == team_info.user_id, Users.status == 0).all()
                for j in c_user:
                    arrs = {}
                    nickname = str(j.nickname)
                    arrs['nickname'] = nickname
                    arrs['avator'] = nickname[0]
                    arrs['email'] = str(j.email)
                    arrs['phone'] = str(j.tel)
                    arrs['is_admin'] = 1
                    arrs['user_id'] = j.user_id
                    # 最后登录时间
                    login_info = session.query(LoginLog).filter(LoginLog.user_id == team_info.user_id).order_by(-LoginLog.id).first()
                    if login_info:
                        arrs['ip'] = login_info.ip
                        arrs['address'] = login_info.address
                        timeArray = time.localtime(int(login_info.time))
                        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
                        arrs['time'] = otherStyleTime
                    else:
                        arrs['ip'] = ""
                        arrs['address'] = ""
                        arrs['time'] = ""
                    res.append(arrs)
                teams = session.query(TeamsMember).filter(TeamsMember.t_id == team_id).all()
                if teams:
                   for i in teams:
                        mem_user = session.query(Users).filter(Users.user_id == i.user_id, Users.status == 0).first()

                        arr = {}
                        if mem_user:
                            nickname = str(mem_user.nickname)
                            arr['nickname'] = nickname
                            arr['avator'] = nickname[0]
                            arr['email'] = str(mem_user.email)
                            arr['phone'] = str(mem_user.tel)
                            arr['user_id'] = i.user_id
                            arr['is_admin'] = 0
                            # 最后登录时间
                            login_info = session.query(LoginLog).filter(LoginLog.user_id == int(mem_user.user_id)).order_by(-LoginLog.id).first()
                            if login_info:
                                arr['ip'] = login_info.ip
                                arr['address'] = login_info.address
                                timeArray = time.localtime(int(login_info.time))
                                otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
                                arr['time'] = otherStyleTime
                            else:
                                arr['ip'] = ""
                                arr['address'] = ""
                                arr['time'] = ""
                        res.append(arr)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res, team_id=team_id))


class GetTeamRole(BaseHandler):
    # 查看当前所在团队的角色组信息
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        res = []
        with DBContext('w') as session:
            try:
                roles = session.query(Roles.role_id, Roles.role_name, Roles.description, Roles.is_admin).filter(Roles.t_id == team_id, Roles.status == 0).all()
                for j in roles:
                    role_user = session.query(Users.nickname, Users.user_id).outerjoin(UserRoles, UserRoles.user_id == Users.user_id).filter(UserRoles.role_id == int(j.role_id), UserRoles.status == 0).all()
                    user_info = []
                    for i in role_user:
                        u = {}
                        nickname = str(i.nickname)
                        avator = nickname[0]
                        u['nickname'] = nickname
                        u['avator'] = avator
                        u['user_id'] = i.user_id
                        user_info.append(u)
                    arrs = {}
                    arrs['role_id'] = j.role_id
                    arrs['role_name'] = str(j.role_name)
                    arrs['description'] = str(j.description)
                    arrs['user_info'] = user_info
                    arrs['member'] = len(user_info)
                    arrs['is_admin'] = int(j.is_admin)
                    res.append(arrs)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class GetRoleUser(BaseHandler):
    # 查看当前角色组内成员信息
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        # 权限成员
        res = []
        # 团队成员
        mem = []
        with DBContext('w') as session:
            try:
                # 在角色组内的成员id
                in_u = []
                lists = session.query(Users.user_id, Users.nickname).outerjoin(UserRoles, UserRoles.user_id == Users.user_id).filter(UserRoles.role_id == id, UserRoles.status == 0).all()
                if lists:
                    for j in lists:
                        u = {}
                        nickname = str(j.nickname)
                        avator = nickname[0]
                        u['nickname'] = nickname
                        u['avator'] = avator
                        u['user_id'] = j.user_id
                        in_u.append(j.user_id)
                        res.append(u)
                c_user = session.query(Teams).filter(Teams.id == team_id).first()
                m_user = session.query(TeamsMember).filter(TeamsMember.t_id == team_id).all()
                u_arr = []
                if c_user:
                    u_arr.append(int(c_user.user_id))
                if m_user:
                    for i in m_user:
                        u_arr.append(int(i.user_id))
                array = list(set(in_u).union(set(u_arr)))
                if array:
                    for item in array:
                        u_info = session.query(Users.user_id, Users.nickname).filter(Users.user_id == item).first()
                        arr = {}
                        nickname = str(u_info.nickname)
                        avator = nickname[0]
                        arr['nickname'] = nickname
                        arr['avator'] = avator
                        arr['user_id'] = u_info.user_id
                        mem.append(arr)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res, mem=mem))


class getRoleAdmin(BaseHandler):
    # 查看当前角色组内管理员信息
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        code = 400
        # 权限成员
        res = []
        # 团队成员
        mem = []
        with DBContext('w') as session:
            try:
                # 管理员信息
                role = session.query(UserRoles).filter(UserRoles.role_id == id).first()
                i_u = []
                if role:
                    admin_info = session.query(Users).filter(Users.user_id == role.user_id).all()
                    if admin_info:
                        for j in admin_info:
                            u = {}
                            nickname = str(j.nickname)
                            avator = nickname[0]
                            u['nickname'] = nickname
                            u['avator'] = avator
                            u['user_id'] = j.user_id
                            i_u.append(int(j.user_id))
                            res.append(u)
                roles = session.query(Roles).filter(Roles.role_id == id).first()
                m_user = session.query(TeamsMember).filter(TeamsMember.t_id == roles.t_id).all()
                m_u = []
                if m_user:
                    for item in m_user:
                        m_u.append(int(item.user_id))
                t_u = session.query(Teams).filter(Teams.id == roles.t_id).first()
                m_u.append(int(t_u.user_id))
                array = list(set(m_u).union(set(i_u)))
                if array:
                    for item in array:
                        u_info = session.query(Users.user_id, Users.nickname).filter(Users.user_id == item).first()
                        arr = {}
                        nickname = str(u_info.nickname)
                        avator = nickname[0]
                        arr['nickname'] = nickname
                        arr['avator'] = avator
                        arr['user_id'] = u_info.user_id
                        mem.append(arr)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res, mem=mem))


class getMenu(BaseHandler):
    # 查看当前团队的菜单列表
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        res = []
        with DBContext('w') as session:
            try:
                # 当前团队的角色组
                team_role = session.query(Roles).filter(Roles.t_id == team_id).all()
                role_arr = []
                if team_role:
                    for i in team_role:
                        role_arr.append(int(i.role_id))
                # 菜单列表
                menu_list = session.query(Menus).filter(Menus.c_id == 0, Menus.is_show == 0).all()
                if menu_list:
                    for i in menu_list:
                        menu = session.query(Menus).filter(Menus.c_id == i.menu_id, Menus.is_show == 0).all()
                        c_menu = []
                        r_list = []
                        if menu:
                            for j in menu:
                                array = {}
                                array['name'] = j.name
                                array['menu_id'] = int(j.menu_id)
                                # 拥有该菜单权限的角色组
                                role = session.query(RoleMenus).filter(RoleMenus.role_id.in_(role_arr)).filter(RoleMenus.menu_id == j.menu_id).all()
                                role_list = []
                                if role:
                                    for k in role:
                                        l = {}
                                        mem = session.query(Roles).filter(Roles.role_id == k.role_id).first()
                                        role_name = str(mem.role_name)
                                        l['name'] = role_name
                                        l['avator'] = role_name[0]
                                        role_list.append(l)
                                array['role_list'] = role_list
                                c_menu.append(array)
                        else:
                            role = session.query(RoleMenus).filter(RoleMenus.role_id.in_(role_arr)).filter(RoleMenus.menu_id == i.menu_id).all()

                            if role:
                                for k in role:
                                    l = {}
                                    mem = session.query(Roles).filter(Roles.role_id == k.role_id).first()
                                    role_name = str(mem.role_name)
                                    l['name'] = role_name
                                    l['avator'] = role_name[0]
                                    r_list.append(l)

                        arr = {}
                        arr['name'] = i.name
                        arr['menu_id'] = int(i.menu_id)
                        arr['c_menu'] = c_menu
                        arr['r_list'] = r_list
                        arr['count'] = len(c_menu)+1
                        res.append(arr)

                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class giveMenu(BaseHandler):
    # 查看拥有当前菜单权限的角色信息
    def get(self, *args, **kwargs):
        id = self.get_argument('id', default=None, strip=True)
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        # 总角色
        res = []
        # 拥有权限角色
        mem = []
        with DBContext('w') as session:
            try:
                # 当前团队内所有角色组
                role = session.query(Roles).filter(Roles.t_id == team_id, Roles.is_admin == 0).all()
                role_id = []
                if role:
                    for i in role:
                        arr = {}
                        name = str(i.role_name)
                        roleId = int(i.role_id)
                        arr['name'] = name
                        arr['avator'] = name[0]
                        arr['id'] = roleId
                        role_id.append(roleId)
                        res.append(arr)
                # 拥有该菜单的角色组
                have_role = session.query(RoleMenus).filter(RoleMenus.role_id.in_(role_id)).filter(RoleMenus.status == 0, RoleMenus.menu_id == int(id)).all()
                if have_role:
                    for i in have_role:
                        roleId = int(i.role_id)
                        role_info = session.query(Roles).filter(Roles.role_id == roleId).first()
                        arr = {}
                        name = str(role_info.role_name)
                        arr['name'] = name
                        arr['avator'] = name[0]
                        arr['id'] = roleId
                        mem.append(arr)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res, mem=mem))


class MenuRole(BaseHandler):
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        role_list = data.get('role_list', None)
        menu_id = data.get('menu_id', None)

        role_list = list(set(role_list))

        if not menu_id:
            return self.write(dict(code=-1, msg='角色不能为空'))

        if not role_list:
            return self.write(dict(code=-1, msg='选择的角色组不能为空'))
        with DBContext('w', None, True) as session:
            new_menus = [RoleMenus(menu_id=menu_id, role_id=i, status='0') for i in role_list]
            session.add_all(new_menus)

        return self.write(dict(code=0, msg='菜单授权成功'))

    def delete(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        role_list = data.get('role_list', None)
        menu_id = data.get('menu_id', None)
        role_list = list(set(role_list))

        if not menu_id:
            return self.write(dict(code=-1, msg='角色不能为空'))

        if not role_list:
            return self.write(dict(code=-1, msg='选择的角色组不能为空'))

        ## 删除
        with DBContext('w', None, True) as session:
            session.query(RoleMenus).filter(RoleMenus.menu_id == menu_id,
                                            RoleMenus.role_id.in_(role_list)).delete(synchronize_session=False)

        self.write(dict(code=0, msg='从菜单中删除角色成功'))


class getMenuFunc1(BaseHandler):
    # 查看当前团队的菜单列表-关联功能
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        res = []
        menu_arr = []
        with DBContext('w') as session:
            try:
                # 当前团队的角色组
                team_role = session.query(Roles).filter(Roles.t_id == team_id).all()
                role_arr = []
                if team_role:
                    for i in team_role:
                        role_arr.append(int(i.role_id))
                # 一级菜单列表
                menu_list = session.query(Menus).filter(Menus.c_id == 0, Menus.is_show == 0).all()
                if menu_list:
                    for i in menu_list:
                        row = 0
                        # 二级菜单
                        menu = session.query(Menus).filter(Menus.c_id == i.menu_id, Menus.is_show == 0).all()
                        c_menu = []
                        r_list = []
                        menu_arr.append(int(i.menu_id))
                        # 二级菜单数量
                        menu_count = len(menu)
                        if menu:
                            # 获取菜单列表绑定的功能列表信息
                            for j in menu:
                                array = {}
                                array['name'] = j.name
                                func_arr = []
                                menu_arr.append(int(j.menu_id))
                                # 功能列表
                                func = session.query(Functions).filter(Functions.app_code == int(j.func_id)).all()
                                # func_count = len(func)
                                menu_count += len(func)
                                if func:
                                    for k in func:
                                        f_arr = {}
                                        f_arr['func_name'] = k.func_name
                                        f_arr['func_id'] = k.func_id
                                        # 拥有该菜单权限的角色组
                                        role = session.query(RoleFunctions).filter(
                                            RoleFunctions.role_id.in_(role_arr)).filter(
                                            RoleFunctions.func_id == k.func_id).all()
                                        role_list = []
                                        if role:
                                            for r in role:
                                                l = {}
                                                mem = session.query(Roles).filter(Roles.role_id == r.role_id).first()
                                                role_name = str(mem.role_name)
                                                l['name'] = role_name
                                                l['avator'] = role_name[0]
                                                role_list.append(l)
                                        f_arr['role_list'] = role_list
                                        func_arr.append(f_arr)
                                    array['func'] = func_arr
                                    array['count'] = len(func_arr)
                                c_menu.append(array)

                        else:
                            # 功能列表
                            func = session.query(Functions).filter(Functions.app_code == int(i.func_id)).all()
                            if func:
                                for f in func:
                                    f_arr = {}
                                    f_arr['func_name'] = f.func_name
                                    f_arr['func_id'] = f.func_id
                                    func_arr = []
                                    role = session.query(RoleFunctions).filter(
                                        RoleFunctions.role_id.in_(role_arr)).filter(
                                        RoleFunctions.func_id == f.func_id).all()
                                    if role:
                                        for k in role:
                                            l = {}
                                            mem = session.query(Roles).filter(Roles.role_id == k.role_id).first()
                                            role_name = str(mem.role_name)
                                            l['name'] = role_name
                                            l['avator'] = role_name[0]
                                            func_arr.append(l)
                                    f_arr['role_list'] = func_arr
                                    r_list.append(f_arr)

                        row += menu_count
                        arr = {}
                        arr['name'] = i.name
                        arr['c_menu'] = c_menu
                        arr['r_list'] = r_list
                        arr['count'] = row+3
                        res.append(arr)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class giveMenuFunc(BaseHandler):
    # 获取角色组功能
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        menu_id = self.get_argument('menu_id', default=None, strip=True)
        res = []
        code = 400
        with DBContext('w') as session:
            try:
                # 当前团队的角色组
                team_role = session.query(Roles).filter(Roles.t_id == team_id).all()
                role_arr = []
                if team_role:
                    for i in team_role:
                        role_arr.append(int(i.role_id))
                # 当前菜单信息
                menu = session.query(Menus).filter(Menus.menu_id == menu_id).first()
                if menu:
                    # 菜单绑定的功能信息
                    func = session.query(Functions).filter(Functions.app_code == int(menu.func_id)).all()
                    for i in func:
                        arr = {}
                        arr['func_id'] = i.func_id
                        arr['func_name'] = i.func_name
                        func_arr = []
                        # 拥有当前功能的角色组
                        role = session.query(RoleFunctions).filter(RoleFunctions.role_id.in_(role_arr)).filter(RoleFunctions.func_id == i.func_id).all()
                        if role:
                            for r in role:
                                mem = session.query(Roles).filter(Roles.role_id == r.role_id, Roles.status == 0).first()
                                if mem:
                                    func_arr.append(int(mem.role_id))
                        arr['mem'] = func_arr
                        arr['count'] = len(func_arr)
                        res.append(arr)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class getMem2(BaseHandler):
    # 获取非管理员成员
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        res = []
        code = 400
        with DBContext('w') as session:
            try:
                # 主管理员信息
                admin_role = session.query(UserRoles).outerjoin(Roles, Roles.role_id == UserRoles.role_id).filter(Roles.is_admin == 1, Roles.t_id == team_id).first()
                # 创始人信息
                c_user = session.query(Teams).filter(Teams.id == team_id).first()
                # 成员信息
                j_user = session.query(TeamsMember).filter(TeamsMember.t_id == team_id).all()
                # 非主管理员的成员id
                u_arr = []
                if c_user:
                    if int(c_user.user_id) != int(admin_role.user_id):
                        u_arr.append(int(c_user.user_id))
                if j_user:
                    for i in j_user:
                        if int(i.user_id) != int(admin_role.user_id):
                            u_arr.append(int(i.user_id))
                if u_arr:
                    user_info = session.query(Users).filter(Users.user_id.in_(u_arr)).all()
                    if user_info:
                        for i in user_info:
                            arr = {}
                            arr['name'] = str(i.nickname)
                            arr['user_id'] = int(i.user_id)
                            res.append(arr)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class getMem(BaseHandler):
    # 获取非主管理角色组
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        res = []
        code = 400
        with DBContext('w') as session:
            try:
                # 主管理员信息
                role = session.query(Roles).filter(Roles.is_admin == 0, Roles.t_id == team_id).all()
                if role:
                    for i in role:
                        arr = {}
                        arr['name'] = i.role_name
                        arr['role_id'] = i.role_id
                        res.append(arr)
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='获取成功', data=res))


class changeMem(BaseHandler):
    # 授权成员角色功能
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        role_list = data.get('list', None)
        func_id = data.get('func_id', None)
        # 拥有的权限
        role = data.get('role', None)
        all = role + role_list
        res = []
        code = 400
        if func_id is None:
            return self.write(dict(code=code, msg='数据异常'))
        with DBContext('w') as session:
            try:
                if role_list:
                    session.query(RoleFunctions).filter(RoleFunctions.func_id == func_id).filter(RoleFunctions.role_id.in_(all)).delete(synchronize_session=False)
                    session.commit()
                    for i in role_list:
                        role_have = session.query(RoleFunctions).filter(RoleFunctions.func_id == func_id, RoleFunctions.role_id == i).first()
                        if role_have is None:
                            session.add(RoleFunctions(func_id=func_id, role_id=i))
                    session.commit()
                else:
                    session.query(RoleFunctions).filter(RoleFunctions.func_id == func_id).filter(
                        RoleFunctions.role_id.in_(role)).delete(synchronize_session=False)
                    session.commit()
                code = 0
            except Exception as e:
                res = {'error': str(e)}
                code = 400
        return self.write(dict(code=code, msg='授权成功'))


class createMember(BaseHandler):
    # 创建成员
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        username = data.get('username', None)
        nickname = data.get('nickname', None)
        phone = data.get('phone', None)
        email = data.get('email', None)
        password = data.get('password', None)
        role = data.get('role', None)
        # 当前团队id
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        if username is None:
            return self.write(dict(code=code, msg='用户名不可为空'))
        if nickname is None:
            return self.write(dict(code=code, msg='昵称不可为空'))
        if phone is None:
            return self.write(dict(code=code, msg='手机号码不可为空'))
        if email is None:
            return self.write(dict(code=code, msg='邮箱不可为空'))
        if password is None:
            return self.write(dict(code=code, msg='密码不可为空'))
        if role is None:
            return self.write(dict(code=code, msg='角色组不可为空'))

        with DBContext('r') as session:
            user_info1 = session.query(Users).filter(Users.username == username).first()
            user_info2 = session.query(Users).filter(Users.tel == int(phone)).first()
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
        try:
            # 添加用户
            with DBContext('w', None, True) as session:
                password = gen_md5(password)
                user = Users(username=username, nickname=nickname, email=email, tel=phone, password=password, superuser='20', status=0)
                session.add(user)
                session.flush()
                user_id = user.user_id
                session.commit()
            # 将成员添加到团队内
            with DBContext('w', None, True) as session:
                mem_info = TeamsMember(user_id=user_id, t_id=team_id, time=int(time.time()))
                session.add(mem_info)
                session.commit()
            # 根据角色组给用户分配权限
            if role:
                for i in role:
                    with DBContext('w', None, True) as session:
                        role_info = UserRoles(user_id=user_id, role_id=i, status=0)
                        session.add(role_info)
                        session.commit()
            code = 0
        except Exception as e:
            code = str(e)
        return self.write(dict(code=code, msg='添加成功'))


class saveEmail(BaseHandler):
    # 修改邮箱
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        email = data.get('email', None)
        user_id = int(self.get_secure_cookie("user_id"))
        if email is None:
            return self.write(dict(code=-4, msg='请输入邮箱'))
        code = 400
        try:
            with DBContext('r') as session:
                user_info3 = session.query(Users).filter(Users.email == email).first()
            if user_info3:
                return self.write(dict(code=2, msg="邮箱信息重复"))
            with DBContext('w', None, True) as session:
                session.query(Users).filter(Users.user_id == user_id, Users.status != '10').update(
                    {Users.email: email})
            code = 0
        except:
            code = 400

        return self.write(dict(code=code, msg='设置成功'))


class savePhone(BaseHandler):
    # 修改手机号码
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        phone = data.get('phone', None)
        user_id = int(self.get_secure_cookie("user_id"))
        if phone is None:
            return self.write(dict(code=-4, msg='请输入手机号码'))
        code = 400
        try:
            with DBContext('r') as session:
                user_info3 = session.query(Users).filter(Users.tel == int(phone)).first()
            if user_info3:
                return self.write(dict(code=2, msg="手机号码重复"))
            with DBContext('w', None, True) as session:
                session.query(Users).filter(Users.user_id == user_id, Users.status != '10').update(
                    {Users.tel: phone})
            code = 0
        except:
            code = 400

        return self.write(dict(code=code, msg='设置成功'))


class haveTeam(BaseHandler):
    # 判断当前团队是否分配权限了
    def get(self, *args, **kwargs):
        team_id = int(self.get_secure_cookie("teams"))
        code = 400
        try:
            with DBContext('r') as session:
                teams = session.query(Roles).filter(Roles.t_id == team_id, Roles.status == 0, Roles.is_admin==1).first()
                if teams:
                   code = 400
                else:
                   code = 0
        except:
            code = 400

        return self.write(dict(code=code))


class createRoles(BaseHandler):
    # 创建默认角色
    def get(self, *args, **kwargs):
        t_id = int(self.get_secure_cookie("teams"))
        code = 400
        try:
            with DBContext('r') as session:
                a_role = session.query(Roles).filter(Roles.t_id == t_id, Roles.status == 0, Roles.role_name == '主管理员' , Roles.is_admin == 1).first()
                s_role = session.query(Roles).filter(Roles.t_id == t_id, Roles.status == 0, Roles.role_name == '资产管理员').first()
                if a_role is None:
                    admin_role = Roles(role_name='主管理员', status=0, t_id=t_id, is_admin=1,
                                       description='团队主管理员，默认拥有团队所有权限，每个团队只可以有一个主管理员，但此身份可以转移给其他成员')
                    session.add(admin_role)
                    session.commit()
                if s_role is None:
                    server_role = Roles(role_name='资产管理员', status=0, t_id=t_id, is_admin=0,
                                        description='负责管理团队资产信息，以及监控数据管理')
                    session.add(server_role)
                    session.commit()
                code = 0
        except Exception as e:
            code = 400
        return self.write(dict(code=code))


class createUserRoles(BaseHandler):
    # 给角色组赋予权限
    def get(self, *args, **kwargs):
        t_id = int(self.get_secure_cookie("teams"))
        code = 400
        try:
            with DBContext('r') as session:
                teams = session.query(Teams).filter(Teams.id == t_id, Teams.is_del == 0).first()
                if teams:
                    user_id = teams.user_id
                else:
                    user_id = int(self.get_secure_cookie("user_id"))
                a_role = session.query(Roles).filter(Roles.t_id == t_id, Roles.status == 0, Roles.role_name == '主管理员', Roles.is_admin == 1).first()
                if a_role:
                    admin_id = int(a_role.role_id)
                    user_role = UserRoles(role_id=admin_id, user_id=user_id, status=0)
                    session.add(user_role)
                    session.commit()
                code = 0
        except Exception as e:
            code = 400
        return self.write(dict(code=code))


class createMenuRoles(BaseHandler):
    # 给角色组赋予权限
    def get(self, *args, **kwargs):
        t_id = int(self.get_secure_cookie("teams"))
        code = 400
        try:
            with DBContext('r') as session:
                a_role = session.query(Roles).filter(Roles.t_id == t_id, Roles.status == 0, Roles.role_name == '主管理员', Roles.is_admin == 1).first()
                s_role = session.query(Roles).filter(Roles.t_id == t_id, Roles.status == 0, Roles.role_name == '资产管理员').first()
                # 菜单信息
                menu_list = session.query(Menus).filter(Menus.is_show == 0).all()
                if menu_list:
                    for i in menu_list:
                        if a_role:
                            admin_id = int(a_role.role_id)
                            a_menu_role = RoleMenus(role_id=admin_id, menu_id=i.menu_id)
                            session.add(a_menu_role)
                            session.commit()
                            if i.func_id:
                                # 授权功能
                                func_id = int(i.func_id)
                                func_arr = getFuncChild(func_id)
                                if func_arr:
                                    for f in func_arr:
                                        func_role = RoleFunctions(role_id=admin_id, func_id=int(f), status=0)
                                        session.add(func_role)
                                        session.commit()
                # 资产管理员拥有的菜单
                server_menu = session.query(Menus).filter(Menus.name == '资产管理').first()
                zb_menu = session.query(Menus).filter(Menus.name == '监控告警').first()
                home_menu = session.query(Menus).filter(Menus.name == '首页').first()
                sys_menu = session.query(Menus).filter(Menus.name == '系统管理').first()
                cos_menu = session.query(Menus).filter(Menus.name == '计费运营').first()
                ser_menu_id = []
                ser_menu_id.append(int(server_menu.menu_id))
                ser_menu_id.append(int(zb_menu.menu_id))
                ser_menu_id.append(int(home_menu.menu_id))
                ser_menu_id.append(int(sys_menu.menu_id))
                ser_menu_id.append(int(cos_menu.menu_id))
                server_func_id = []
                server_func_id.append(int(server_menu.func_id))
                server_func_id.append(int(zb_menu.func_id))
                server_func_id.append(int(home_menu.func_id))
                server_func_id.append(int(sys_menu.func_id))
                server_func_id.append(int(cos_menu.func_id))
                if s_role:
                    server_id = int(s_role.role_id)
                    if ser_menu_id:
                        for m in ser_menu_id:
                            s_menu = RoleMenus(role_id=server_id, menu_id=m, status=0)
                            session.add(s_menu)
                            session.commit()
                    ser_menu_all = session.query(Menus).filter(Menus.c_id.in_(ser_menu_id)).filter(Menus.is_show == 0).all()
                    if ser_menu_all:
                        for m in ser_menu_all:
                            server_func_id.append(int(m.func_id))
                            server_menu = RoleMenus(role_id=server_id, menu_id=m.menu_id, status=0)
                            session.add(server_menu)
                            session.commit()
                    if server_func_id:
                        for i in server_func_id:
                            # 授权功能
                            if i:
                                func_id = int(i)
                                func_arr = getFuncChild(func_id)
                                if func_arr:
                                    for f in func_arr:
                                        # 判断方法权限不存在时添加：
                                        is_have = session.query(RoleFunctions).filter(RoleFunctions.role_id == server_id, RoleFunctions.func_id == int(f), RoleFunctions.status == 0).first()
                                        if is_have is None:
                                            func_role = RoleFunctions(role_id=server_id, func_id=int(f), status=0)
                                            session.add(func_role)
                                            session.commit()
                code = 0
        except Exception as e:
            code = 400
        return self.write(dict(code=code))


class createCompRoles(BaseHandler):
    # 授权角色组组件
    def get(self, *args, **kwargs):
        t_id = int(self.get_secure_cookie("teams"))
        code = 400
        try:
            with DBContext('r') as session:
                a_role = session.query(Roles).filter(Roles.t_id == t_id, Roles.status == 0, Roles.role_name == '主管理员', Roles.is_admin == 1).first()
                s_role = session.query(Roles).filter(Roles.t_id == t_id, Roles.status == 0, Roles.role_name == '资产管理员').first()
                # 授权所有组件
                components = session.query(Components).filter(Components.status == 0).all()
                if components:
                    for i in components:
                        if s_role:
                            server_id = int(s_role.role_id)
                            com_role_s = RolesComponents(role_id=server_id, comp_id=int(i.comp_id), status=0)
                            session.add(com_role_s)
                        if a_role:
                            admin_id = int(a_role.role_id)
                            com_role_a = RolesComponents(role_id=admin_id, comp_id=int(i.comp_id), status=0)
                            session.add(com_role_a)
                        session.commit()
                code = 0
        except Exception as e:
            code = 400
        return self.write(dict(code=code))


class giveRole(BaseHandler):
    # 分配默认权限
    def get(self, *args, **kwargs):
        t_id = int(self.get_secure_cookie("teams"))
        code = 400
        try:
            with DBContext('r') as session:
                teams = session.query(Teams).filter(Teams.id == t_id, Teams.is_del == 0).first()
                if teams:
                    user_id = teams.user_id
                else:
                    user_id = int(self.get_secure_cookie("user_id"))
            # 给团队默认角色组
            with DBContext('w', None, True) as session:
                admin_role = Roles(role_name='主管理员', status=0, t_id=t_id, is_admin=1,
                                   description='团队主管理员，默认拥有团队所有权限，每个团队只可以有一个主管理员，但此身份可以转移给其他成员')
                session.add(admin_role)
                session.flush()
                admin_id = admin_role.role_id
                session.commit()
                # 创始人拥有主管理员权限
                user_role = UserRoles(role_id=admin_id, user_id=user_id, status=0)
                session.add(user_role)
                session.commit()

                server_role = Roles(role_name='资产管理员', status=0, t_id=t_id, is_admin=0,
                                    description='负责管理团队资产信息，以及监控数据管理')
                session.add(server_role)
                session.flush()
                server_id = server_role.role_id
                session.commit()
            # 给角色组分配菜单权限和功能权限
            with DBContext('w', None, True) as session:
                menu_list = session.query(Menus).filter(Menus.is_show == 0).all()
                if menu_list:
                    for i in menu_list:
                        a_menu_role = RoleMenus(role_id=admin_id, menu_id=i.menu_id)
                        session.add(a_menu_role)
                        session.commit()
                        if i.func_id:
                            # 授权功能
                            func_id = int(i.func_id)
                            func_arr = getFuncChild(func_id)
                            if func_arr:
                                for f in func_arr:
                                    func_role = RoleFunctions(role_id=admin_id, func_id=int(f), status=0)
                                    session.add(func_role)
                                    session.commit()
                # 资产管理员拥有的菜单
                server_menu = session.query(Menus).filter(Menus.name == '资产管理').first()
                zb_menu = session.query(Menus).filter(Menus.name == '监控告警').first()
                home_menu = session.query(Menus).filter(Menus.name == '首页').first()
                ser_menu_id = []
                ser_menu_id.append(int(server_menu.menu_id))
                ser_menu_id.append(int(zb_menu.menu_id))
                ser_menu_id.append(int(home_menu.menu_id))
                server_func_id = []
                server_func_id.append(int(server_menu.func_id))
                server_func_id.append(int(zb_menu.func_id))
                server_func_id.append(int(home_menu.func_id))
                if ser_menu_id:
                    for m in ser_menu_id:
                        s_menu = RoleMenus(role_id=server_id, menu_id=m, status=0)
                        session.add(s_menu)
                        session.commit()
                ser_menu_all = session.query(Menus).filter(Menus.c_id.in_(ser_menu_id)).all()
                if ser_menu_all:
                    for m in ser_menu_all:
                        server_func_id.append(int(m.func_id))
                        server_menu = RoleMenus(role_id=server_id, menu_id=m.menu_id, status=0)
                        session.add(server_menu)
                        session.commit()
                if server_func_id:
                    for i in server_func_id:
                        # 授权功能
                        if i:
                            func_id = int(i)
                            func_arr = getFuncChild(func_id)
                            if func_arr:
                                for f in func_arr:
                                    func_role = RoleFunctions(role_id=server_id, func_id=int(f), status=0)
                                    session.add(func_role)
                                    session.commit()
                # 授权所有组件
                components = session.query(Components).filter(Components.status == 0).all()
                if components:
                    for i in components:
                        com_role_s = RolesComponents(role_id=server_id, comp_id=int(i.comp_id), status=0)
                        session.add(com_role_s)
                        com_role_a = RolesComponents(role_id=admin_id, comp_id=int(i.comp_id), status=0)
                        session.add(com_role_a)
                        session.commit()
            code = 400
            msg = {}
        except Exception as e:
            code = 400
            msg = {'error': str(e)}
        return self.write(dict(code=code, msg=msg))


class getMonitor(BaseHandler):
    # 宿主机监控
    def get(self, *args, **kwargs):
        code = 400
        res = []
        try:
            cpu = (str(psutil.cpu_percent(1)))
            memory = (int(psutil.virtual_memory().total - psutil.virtual_memory().free) / float(psutil.virtual_memory().total)) * 100
            memory = int(memory)
            net = psutil.net_io_counters()
            bytes_sent = '{0:.2f}'.format(net.bytes_recv / 1024 / 1024)
            bytes_rcvd = '{0:.2f}'.format(net.bytes_sent / 1024 / 1024)

            res = {'cpu': cpu, 'memory': memory, 'in': bytes_sent, 'out': bytes_rcvd}
            code = 0
        except Exception as e:
            code = 400
        return self.write(dict(code=code, res=res))


class reToken(BaseHandler):
    def get(self, *args, **kwargs):
        user_id = int(self.get_secure_cookie("user_id"))
        try:
            with DBContext('w', None, True) as session:
                user_info = session.query(Users).filter(Users.user_id == int(user_id)).first()
                token_info = dict(user_id=user_id, username=user_info.username, nickname=user_info.nickname,
                                  email=user_info.email, is_superuser=int(user_info.superuser), exp_time=1100)
                auth_token = AuthToken()
                auth_key = auth_token.encode_auth_token_v2(**token_info)

                session.query(Users).filter(Users.user_id == int(user_id)).update({'auth_key': str(auth_key.decode())})
                session.commit()
                auth_key = auth_key.decode()
            code = 0
        except:
            code = 1
        return self.write(dict(code=code, res=auth_key))


user_mg_urls = [
    (r"/v2/accounts/user/", UserHandler),
    (r"/v2/accounts/user/tree/", UserTreeHandler),
    (r"/v2/accounts/login_info/", LoginInfo),
    (r"/v2/accounts/login_list/", LoginList),
    (r"/v2/accounts/user_info/", UserInfo),
    (r"/v2/accounts/update_nickname/", UpdateNickname),
    (r"/v2/accounts/verification_pwd/", verificationPwd),
    (r"/v2/accounts/send_email/", SendEmail),
    (r"/v2/accounts/create_team/", CreateTeam),
    (r"/v2/accounts/get_team_list/", GetTeamList),
    (r"/v2/accounts/get_team/", GetTeam),
    (r"/v2/accounts/get_team_member/", GetTeamMember),
    (r"/v2/accounts/get_team_role/", GetTeamRole),
    (r"/v2/accounts/get_role_user/", GetRoleUser),
    (r"/v2/accounts/get_role_admin/", getRoleAdmin),
    (r"/v2/accounts/get_menu/", getMenu),
    (r"/v2/accounts/give_menu/", giveMenu),
    (r"/v2/accounts/menu_role/", MenuRole),
    (r"/v2/accounts/give_menu_func/", giveMenuFunc),
    (r"/v2/accounts/get_mem/", getMem),
    (r"/v2/accounts/change_mem/", changeMem),
    (r"/v2/accounts/create_member/", createMember),
    (r"/v2/accounts/save_phone/", savePhone),
    (r"/v2/accounts/save_email/", saveEmail),
    (r"/v2/accounts/have_team/", haveTeam),
    (r"/v2/accounts/give_role/", giveRole),
    (r"/v2/accounts/create_role/", createRoles),
    (r"/v2/accounts/create_user_role/", createUserRoles),
    (r"/v2/accounts/create_menu_role/", createMenuRoles),
    (r"/v2/accounts/create_comp_role/", createCompRoles),
    (r"/v2/accounts/monitor/", getMonitor),
    (r"/v2/accounts/reToken/", reToken),
]

if __name__ == "__main__":
    pass
