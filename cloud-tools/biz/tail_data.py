#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2019/3/21 14:16
# @Author  : Fred Yangxiaofei
# @File    : tail_data.py
# @Role    : Tornado PeriodicCallback 定时执行

import datetime
from libs.remind.remind_tail_data import main as remind_tail_data
from libs.zabbix.get_hosts import main as get_zabbix_hosts
from websdk.db_context import DBContext
# from biz.paid_write_redis import save_data as paid_save_data
# from biz.paid_write_redis import check_reminder as paid_reminder
# from biz.promethues_write_redis import save_data as promethues_tail_data


def tail_data():
    """
    :return:
    """
    # Promethues报警信息
    # promethues_tail_data()
    d_time = datetime.datetime.strptime(str(datetime.datetime.now().date()) + '9:00', '%Y-%m-%d%H:%M')
    d_time1 = datetime.datetime.strptime(str(datetime.datetime.now().date()) + '10:10', '%Y-%m-%d%H:%M')
    n_time = datetime.datetime.now()
    if n_time > d_time and n_time < d_time1: remind_tail_data()

    # 拉取监控项
    start_time = datetime.datetime.strptime(str(datetime.datetime.now().date()) + '00:30', '%Y-%m-%d%H:%M')
    end_time = datetime.datetime.strptime(str(datetime.datetime.now().date()) + '03:30', '%Y-%m-%d%H:%M')
    now_time = datetime.datetime.now()
    if now_time > start_time and now_time < end_time:
        with DBContext('w', None, True) as session:
            get_zabbix_hosts()
if __name__ == '__main__':
    tail_data()
