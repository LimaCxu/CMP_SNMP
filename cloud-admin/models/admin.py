#!/usr/bin/env python
# -*-coding:utf-8-*-
"""
author : shenshuo
date   : 2018年10月23日
desc   : 管理后台数据库
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Date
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


class OperationRecord(Base):
    __tablename__ = 'operation_record'

    ### 操作记录
    id = Column('id', Integer, primary_key=True, autoincrement=True)
    username = Column('username', String(50), index=True)
    nickname = Column('nickname', String(100))
    login_ip = Column('login_ip', String(20))
    method = Column('method', String(10))
    uri = Column('uri', String(255))
    data = Column('data', Text())
    ctime = Column('ctime', DateTime(), default=datetime.now, onupdate=datetime.now)


class Users(Base):
    __tablename__ = 'mg_users'

    ### 用户表
    user_id = Column('user_id', Integer, primary_key=True, autoincrement=True)
    username = Column('username', String(50), unique=True)
    password = Column('password', String(100))
    nickname = Column('nickname', String(100), unique=True, index=True)
    email = Column('email', String(80), unique=True)  ### 邮箱
    tel = Column('tel', String(11), index=True)  ### 手机号
    wechat = Column('wechat', String(50))  ### 微信号
    no = Column('no', String(50))  ### 工号
    department = Column('department', String(50), index=True, default='unkown')  ### 部门
    google_key = Column('google_key', String(80))  ### 谷歌认证秘钥
    superuser = Column('superuser', String(5), default='10', index=True)  ### 超级用户  0代表超级用户
    status = Column('status', String(5), default='0')
    last_ip = Column('last_ip', String(20), default='')
    last_login = Column('last_login', DateTime(), default=datetime.now, onupdate=datetime.now)
    ctime = Column('ctime', DateTime(), default=datetime.now)
    auth_key = Column('auth_key', Text)


class Roles(Base):
    __tablename__ = 'mg_roles'

    ### 角色表
    role_id = Column('role_id', Integer, primary_key=True, autoincrement=True)
    role_name = Column('role_name', String(128), index=True)
    t_id = Column('t_id', Integer)  # 团队id
    description = Column('description', Text)
    status = Column('status', String(5), default='0')
    is_admin = Column('is_admin', Integer, default='0')# 1为主管理员0为其他
    ctime = Column('ctime', DateTime(), default=datetime.now, onupdate=datetime.now)


class UserRoles(Base):
    __tablename__ = 'mg_user_roles'

    ### 用户角色关联表
    user_role_id = Column('user_role_id', Integer, primary_key=True, autoincrement=True)
    role_id = Column('role_id', String(11), index=True)
    user_id = Column('user_id', String(11), index=True)
    status = Column('status', String(5), default='0')
    utime = Column('utime', DateTime(), default=datetime.now, onupdate=datetime.now)
    ctime = Column('ctime', DateTime(), default=datetime.now)


class Components(Base):
    __tablename__ = 'mg_components'

    ### 组件表
    comp_id = Column('comp_id', Integer, primary_key=True, autoincrement=True)
    component_name = Column('component_name', String(60))
    status = Column('status', String(5), default='0')


class RolesComponents(Base):
    __tablename__ = 'mg_roles_components'

    ### 角色与前端组件关联表
    role_comp_id = Column('role_comp_id', Integer, primary_key=True, autoincrement=True)
    role_id = Column('role_id', String(11), index=True)
    comp_id = Column('comp_id', String(11), index=True)
    status = Column('status', String(5), default='0')


class Menus(Base):
    __tablename__ = 'mg_menus'

    ### 前端路由权限
    menu_id = Column('menu_id', Integer, primary_key=True, autoincrement=True)
    c_id = Column('c_id', Integer, default='0')
    func_id = Column('func_id', Integer, default='0')
    menu_name = Column('menu_name', String(60))
    name = Column('name', String(60))
    status = Column('status', String(5), default='0')
    is_show = Column('is_show', Integer, default='0')


class RoleMenus(Base):
    __tablename__ = 'mg_role_menus'

    ### 角色与前端路由关联
    role_menu_id = Column('role_menu_id', Integer, primary_key=True, autoincrement=True)
    role_id = Column('role_id', String(11), index=True)
    menu_id = Column('menu_id', String(11), index=True)
    status = Column('status', String(5), default='0')


class Functions(Base):
    __tablename__ = 'mg_functions'

    ### 权限表
    func_id = Column('func_id', Integer, primary_key=True, autoincrement=True)
    # c_id = Column('c_id', Integer)
    func_name = Column('func_name', String(128))
    app_code = Column('app_code', String(128))
    uri = Column('uri', String(255))
    method_type = Column('method_type', String(10), index=True)
    parameters = Column('parameters', Text(), default='')
    status = Column('status', String(5), default='0')
    utime = Column('utime', DateTime(), default=datetime.now, onupdate=datetime.now)
    ctime = Column('ctime', DateTime(), default=datetime.now)


class RoleFunctions(Base):
    __tablename__ = 'mg_role_functions'

    ### 角色权限关联表
    id = Column('id', Integer, primary_key=True, autoincrement=True)
    role_id = Column('role_id', String(11), index=True)
    func_id = Column('func_id', String(11), index=True)
    status = Column('status', String(5), default='0')


class LoginLog(Base):
    __tablename__ = 'mg_login_log'

    ### 登录日志表
    id = Column('id', Integer, primary_key=True, autoincrement=True)
    user_id = Column('user_id', Integer)# 用户id
    ip = Column('ip', String(50))# 登录IP
    address = Column('address', String(50))# 地区
    time = Column('time', Integer)# 登录时间


class Teams(Base):
    __tablename__ = 'mg_teams'

    ### 团队
    id = Column('id', Integer, primary_key=True, autoincrement=True)
    user_id = Column('user_id', Integer)# 创建人
    name = Column('name', String(50))# 团队名称
    time = Column('time', Integer)# 创建时间
    color = Column('color', String(50))# 头像颜色
    is_del = Column('is_del', Integer, default='0')# 0默认1已删除
    # is_del = Column('time', Integer)# 0默认1已删除


class TeamsMember(Base):
    __tablename__ = 'mg_teams_member'

    ### 团队成员表
    id = Column('id', Integer, primary_key=True, autoincrement=True)
    t_id = Column('t_id', Integer)# 团队id
    user_id = Column('user_id', Integer)# 人员id
    time = Column('time', Integer)# 加入时间

class HistoryRecode(Base):
    __tablename__ = 'sc_prevention_recode'

    ### 通行记录表
    uuid = Column('uuid', String(32), primary_key=True)
    sn_no = Column('sn_no', String(20))
    user_name = Column('user_name', String(50), default=None)
    id_no = Column('id_no', String(20), default=None)
    temperature = Column('temperature', String(10), default=None)
    check_type = Column('check_type', String(2), default=None)
    check_result = Column('check_result', String(1), default=None)
    hospital_code = Column('hospital_code', String(32), default=None)
    create_time = Column('create_time', DateTime(), default=datetime.now)
    sex = Column('sex', String(1), default=None)
    birthday = Column('birthday', Date(), default=None)
    home_address = Column('home_address', String(100), default=None)
    phone_number = Column('phone_number', String(20), default=None)
    nation = Column('nation', String(10), default=None)
    pass_time = Column('pass_time', DateTime(), default=None)


class TerminalInfo(Base):
    __tablename__ = 'sys_terminal_info'

    ### 终端信息
    hospital_code = Column('hospital_code', String(32))
    id = Column('id', String(32), primary_key=True)
    terminal_sn = Column('terminal_sn', String(64), default=None)
    terminal_name = Column('terminal_name', String(64), default=None)
    terminal_model = Column('terminal_model', String(64), default=None)
    terminal_ip = Column('terminal_ip', String(100), default=None)
    terminal_address = Column('terminal_address', String(100), default=None)
    terminal_type = Column('terminal_type', String(100), default=None)
    remark = Column('remark', String(500), default=None)
    create_id = Column('create_id', String(64), default=None)
    create_by = Column('create_by', String(64), default=None)
    create_time = Column('create_time', DateTime(), default=datetime.now)
    update_id = Column('update_id', String(64), default=None)
    update_by = Column('update_by', String(64), default=None)
    update_time = Column('update_time', DateTime(), default=datetime.now)
    status = Column('STATUS', String(10), default=None)

class TerminalOptions(Base):
    __tablename__ = 'sys_terminal_config_options'

    ### 终端参数信息
    id = Column('id', String(32), primary_key=True)
    config_key = Column('config_key', String(100), default=None)
    config_name = Column('config_name', String(100))
    config_options = Column('config_options', String(500), default=None)
    config_scope = Column('config_scope', String(50))
    config_default = Column('config_default', String(100), default=None)
    config_type = Column('config_type', String(1), default='N')
    remark = Column('remark', String(500), default=None)
    control_type = Column('control_type', String(10), default=None)
    order_num = Column('order_num', String(4), default=0)
    config_category = Column('config_category', String(20), default=None)


class HospitalOptions(Base):
    __tablename__ = 'sys_hospital'

    ### 医院信息信息
    id = Column('id', String(32), primary_key=True)
    hospital_code = Column('hospital_code', String(32))
    hosp_name = Column('hosp_name', String(50), default=None)
    hosp_short_name = Column('hosp_short_name', String(20), default=None)
    hosp_enshort_name = Column('hosp_enshort_name', String(20), default=None)
    hosp_level = Column('hosp_level', String(10), default=None)
    hosp_phone = Column('hosp_phone', String(20), default=None)
    hosp_type_code = Column('hosp_type_code', String(10), default=None)
    hosp_property_code = Column('hosp_property_code', String(10), default=None)
    hosp_area_code = Column('hosp_area_code', String(20), default=None)
    hosp_area_name = Column('hosp_area_name', String(100), default=None)
    manager_name = Column('manager_name', String(30), default=None)
    manager_phone = Column('manager_phone', String(20), default=None)
    linkman_name = Column('linkman_name', String(30), default=None)
    linkman_phone = Column('linkman_phone', String(20), default=None)
    link_address = Column('link_address', String(100), default=None)
    hosp_state = Column('hosp_state', Integer, default=None)
    his_hospital_id = Column('his_hospital_id', String(50), default=None)
    his_user_code = Column('his_user_code', String(50), default=None)
    his_user_name = Column('his_user_name', String(32), default=None)
    create_id = Column('create_id', String(64), default='')
    create_by = Column('create_by', String(64), default='')
    create_time = Column('create_time', DateTime(), default=datetime.now)
    update_id = Column('update_id', String(64), default='')
    update_by = Column('update_by', String(64), default='')
    update_time = Column('update_time', DateTime(), default=datetime.now)
    remark = Column('remark', String(500), default=None)
    hospital_content = Column('hospital_content', Text, default=None)
    LONGITUDE = Column('LONGITUDE', String(50), default=None)
    LATITUDE = Column('LATITUDE', String(50), default=None)
    HOSP_INTRODUCTION = Column('HOSP_INTRODUCTION', Text, default=None)
    HOSP_ADDRESS = Column('HOSP_ADDRESS', String(100), default=None)
    parent_id = Column('parent_id', String(32), default=None)
    ancestors = Column('ancestors', Text, default=None)