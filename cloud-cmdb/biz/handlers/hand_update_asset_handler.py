#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2019/5/15 13:53
# @Author  : Fred Yangxiaofei
# @File    : hand_update_asset_handler.py
# @Role    : 手动更新资产
# 防止由于每个人习惯不同，可能引起未知的异常Bug导致主程序卡死的问题,使用异步方法


import json
from libs.base_handler import BaseHandler
from models.server import Server, AdminUser
from websdk.db_context import DBContext
import tornado.web
from tornado import gen
from concurrent.futures import ThreadPoolExecutor
from tornado.concurrent import run_on_executor
from libs.server.collect_asset_info import get_server_sysinfo
from libs.server.server_common import update_asset, rsync_public_key
from websdk.web_logs import ins_log
import datetime
from static import loginfo

class HandUpdateAssetHandler(BaseHandler):
    _thread_pool = ThreadPoolExecutor(1)

    @run_on_executor(executor='_thread_pool')
    def asset_update(self, id_list):
        # 检查下状态，是true的话直接推送资产
        with DBContext('r', None, True) as session:
            for i in id_list:
                server_list = session.query(Server.ip, Server.port, AdminUser.system_user,
                                            AdminUser.user_key, Server.state).outerjoin(AdminUser,
                                                                                        AdminUser.admin_user == Server.admin_user).filter(
                    Server.id == i).all()
                # server_list = [('47.100.231.147', 22, 'root', '-----BEGIN RSA PRIVATE KEYxxxxxEND RSA PRIVATE KEY-----', 'false')]
                ins_log.read_log('info', '手动触发更新资产')
                rsync_sucess_list = rsync_public_key(server_list)
                if rsync_sucess_list:
                    asset_data = get_server_sysinfo(server_list)
                    ins_log.read_log('info', '资产信息：{}'.format(asset_data))
                    update_asset(asset_data)

    @gen.coroutine
    def post(self, *args, **kwargs):
        data = json.loads(self.request.body.decode("utf-8"))
        id_list = data.get('id_list', None)
        if not id_list:
            return self.write(dict(code=1, msg='关键参数不能为空'))

        try:
            # 超过120s 返回Timeout
            yield gen.with_timeout(datetime.timedelta(seconds=120), [self.asset_update(id_list)],
                                   quiet_exceptions=tornado.gen.TimeoutError)
        except gen.TimeoutError:
            return self.write(dict(code=-2, msg='更新超时'))

        uId_info = int(self.get_secure_cookie("user_id"))
        tId_info = int(self.get_secure_cookie("teams"))
        params_info = data
        error_info = []
        func_info = 'HandUpdateAssetHandler'
        method_info = 'POST'
        result_info = []
        code_info = '手动更新资产'
        loginfo.create_log(uId_info, tId_info, params_info, code_info, func_info, error_info, result_info, method_info)
        return self.write(dict(code=0, msg='任务执行完成'))


asset_hand_server_urls = [
    (r"/v1/cmdb/server/asset_update/", HandUpdateAssetHandler)
]
