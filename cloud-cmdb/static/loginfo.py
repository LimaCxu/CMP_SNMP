import datetime
import time

from models.server import AssetLog
from libs.db_context import DBContext
from libs.web_logs import ins_log

def create_log(user_id, t_id, params, code, func, error, result, method):
    try:
        with DBContext('r') as session:
            now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log = AssetLog(user_id=user_id, t_id=t_id, params=params, code=code, func=func, error=error, time=int(time.time()), c_time=now, result=result, method=method)
            session.add(log)
            session.commit()
    except Exception as e:
        ins_log.read_log('error', e)


if __name__ == '__main__':
    create_log()