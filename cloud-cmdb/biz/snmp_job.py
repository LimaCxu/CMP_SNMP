"""
多线程+轮询（10分钟间隔）检测连接状态
"""
import threading
import queue
import time
from models.server import AssetSnmpKey, AssetSnmpDevice, AssetSnmpLog
from libs.db_context import DBContext
from static import getSnmp


start_time = time.time()
myq = queue.Queue()
rq = queue.Queue()
ip_addr = []
with DBContext('w') as session:
    device = session.query(AssetSnmpDevice).all()
    for i in device:
        arr = {}
        arr['ip'] = i.ip
        arr['id'] = i.id
        arr['port'] = i.port
        key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == i.key_id).first()
        if key:
            arr['version'] = int(key.agreement)
            arr['pwd'] = key.community if key.community else "public"
            arr['user'] = key.user if key.user else "admin"
            arr['authpwd'] = key.authpwd if key.authpwd else None
            arr['privpwd'] = key.privpwd if key.privpwd else None
            arr['auth_protocol'] = key.authkey if key.authkey else None
            arr['priv_protocol'] = key.privkey if key.privkey else None
        else:
            arr['version'] = 2
            arr['pwd'] = 'public'
            arr['user'] = "admin"
            arr['authpwd'] = None
            arr['privpwd'] = None
            arr['auth_protocol'] = None
            arr['priv_protocol'] = None
        ip_addr.append(arr)
oids = ["sysName"]
# 把host和oid组成任务
for host in ip_addr:
    for oid in oids:
        myq.put((host['pwd'], host['ip'], host['port'], oid, host['id'], host['version'], host['user'], host['authpwd'], host['privpwd'], host['auth_protocol'], host['priv_protocol']))

def sysName(pwd, ip, port, mib, id, version, user, authpwd, privpwd, auth_protocol, priv_protocol):
    try:
        if version != 3:
            server_name = str(getSnmp.getSnmpMib(int(version), 'SNMPv2-MIB', mib, ip, port, pwd))
        else:
            server_name = str(getSnmp.getSnmpMib(int(version), 'SNMPv2-MIB', mib, ip, port, 'public', user, authpwd, privpwd, auth_protocol, priv_protocol))

        with DBContext('w') as session:
            if server_name != 'None':
                session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).update({'status': 1, 'server_name': server_name})
                session.commit()
            else:
                session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).update({'status': 2})
                session.commit()
                logs = AssetSnmpLog(device_id=id, error='连接失败，请检查主机状态', code='ClientDI')
                session.add(logs)
                session.commit()
            return server_name
    except Exception as e:
        with DBContext('w') as session:
            session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).update({'status': 2})
            session.commit()
            logs = AssetSnmpLog(device_id=id, error='连接失败，请检查主机状态', code='ClientDI')
            session.add(logs)
            session.commit()
        return '连接失败'


def job():
    while True:
        try:
            # 死循环从队列中获取任务，直到队列任务为空
            pwd, ip, port, oid, id, version, user, authpwd, privpwd, auth_protocol, priv_protocol = myq.get(block=False)
            ret = sysName(pwd, ip, port, oid, id, version, user, authpwd, privpwd, auth_protocol, priv_protocol)
            print(ret)
            rq.put((ip, id, str(ret), (int(time.time()) - int(start_time))))
        except queue.Empty:
            break


def runs():
    global myq
    global rq
    global ip_addr

    thread_arr = []
    num = int(len(ip_addr))
    # 开启多线程
    num_thread = num
    for i in range(num_thread):
        t = threading.Thread(target=job, kwargs={})
        t.setDaemon(True)
        t.start()
        thread_arr.append(t)

    # 等待任务执行完毕
    for i in range(num_thread):
        thread_arr[i].join()
    while True:
        try:
            info = rq.get(block=False)
        except queue.Empty:
            # 重新赋值队列
            myq = queue.Queue()
            rq = queue.Queue()
            ip_addr = []
            with DBContext('w') as session:
                device = session.query(AssetSnmpDevice).all()
                for i in device:
                    arr = {}
                    arr['ip'] = i.ip
                    arr['id'] = i.id
                    arr['port'] = i.port
                    key = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == i.key_id).first()
                    if key:
                        arr['version'] = int(key.agreement)
                        arr['pwd'] = key.community if key.community else "public"
                        arr['user'] = key.user if key.user else "admin"
                        arr['authpwd'] = key.authpwd if key.authpwd else None
                        arr['privpwd'] = key.privpwd if key.privpwd else None
                        arr['auth_protocol'] = key.authkey if key.authkey else None
                        arr['priv_protocol'] = key.privkey if key.privkey else None
                    else:
                        arr['version'] = 2
                        arr['pwd'] = 'public'
                        arr['user'] = "admin"
                        arr['authpwd'] = None
                        arr['privpwd'] = None
                        arr['auth_protocol'] = None
                        arr['priv_protocol'] = None
                    ip_addr.append(arr)
            # 把host和oid组成任务
            for host in ip_addr:
                for oid in oids:
                    myq.put((host['pwd'], host['ip'], host['port'], oid, host['id'], host['version'], host['user'], host['authpwd'], host['privpwd'], host['auth_protocol'], host['priv_protocol']))
            break


if __name__ == '__main__':
    runs()