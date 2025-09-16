"""
清理历史数据
"""
import time
from models.server import AssetSnmpMonitor
from libs.db_context import DBContext
from sqlalchemy import between


def clean():
    now_time = int(time.time())  # 获取当前时间
    # 将当前两周之前的时间戳转为时间字符串
    start_time = time.strftime('%Y-%m-%d 00:00:00', time.localtime(now_time - 90 * 24 * 3600))
    end_time = time.strftime('%Y-%m-%d 23:59:59', time.localtime(now_time - 90 * 24 * 3600))

    with DBContext('w') as session:
        session.query(AssetSnmpMonitor).filter(between(AssetSnmpMonitor.createtime, str(start_time), str(end_time))).delete(synchronize_session=False)
        session.commit()

if __name__ == '__main__':
    clean()