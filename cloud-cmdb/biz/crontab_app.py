#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Role    : 一些定时执行的程序
import tornado
from websdk.application import Application as myApplication
from biz.timed_program import tail_data as my_timed_program
from biz.snmp_charts import mains as chartsJob
from biz.snmp_job import runs as snmpJob
from biz.clean_snmp import clean as cleanSnmp


class Application(myApplication):
    def __init__(self, **settings):
        urls = []
        my_program_callback = tornado.ioloop.PeriodicCallback(my_timed_program, 3600000)  #1小时
        my_program_callback.start()
        # 轮询snmp
        snmp_job = tornado.ioloop.PeriodicCallback(snmpJob, 600000)  #10分钟
        snmp_job.start()
        # # 采集监控
        charts_job = tornado.ioloop.PeriodicCallback(chartsJob, 30000)  #30秒钟
        charts_job.start()
        # # 清理历史数据
        clean_job = tornado.ioloop.PeriodicCallback(cleanSnmp, 43200000)  #12小时
        clean_job.start()
        # # 周期任务，每隔2秒执行一次，向上随机波动2000*0.1=0.2毫秒
        # PeriodicCallback(lambda: check_file(watch, 'test.txt'), callback_time=2000, jitter=0.1).start()
        # tornado.ioloop.PeriodicCallback(snmpJob, 60000).start()
        # tornado.ioloop.IOLoop.instance().start()
        super(Application, self).__init__(urls, **settings)


if __name__ == '__main__':
    pass
