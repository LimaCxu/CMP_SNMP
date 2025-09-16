"""
采集监控项
"""
import json
import time

from models.server import AssetSnmpKey, AssetSnmpDevice, AssetSnmpTemp, AssetSnmpDashboards, AssetSnmpKanban, AssetSnmpMonitor, AssetSnmpMib, AssetSnmpAlarm
from libs.db_context import DBContext
from static import getSnmp

def mains():
    # 取出看板
    with DBContext('w') as session:
        dashboard = session.query(AssetSnmpDashboards).all()
        if dashboard:
            for ds in dashboard:
                ids = int(ds.id)
                last_kanban = session.query(AssetSnmpKanban).filter(AssetSnmpKanban.dashboard == int(ids)).order_by(
                    AssetSnmpKanban.save_num.desc()).first()
                if last_kanban:
                    kanban = session.query(AssetSnmpKanban).filter(AssetSnmpKanban.dashboard == int(ids),
                                                                   AssetSnmpKanban.save_num == last_kanban.save_num).all()
                else:
                    kanban = None
                if kanban:
                    for i in kanban:
                        kanban_id = i.id
                        device_id = i.device_id
                        template_id = i.template_id
                        type = int(i.type)
                        save_num = int(i.save_num)
                        types = None

                        unit = ''
                        mib = None
                        mib_id = None
                        oid = None
                        symbol = None

                        same = None
                        same_data = None
                        serious = None
                        serious_data = None
                        risk = None
                        risk_data = None

                        data_type = 'str'
                        num = 0
                        if type == 1:
                            # 图表
                            temp_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == int(template_id)).first()
                            if temp_info:
                                if temp_info.request_type == 'GET':
                                    # 1为oid请求，2为mib请求
                                    types = temp_info.type
                                    unit = temp_info.unit if str(temp_info.unit) else ''
                                    # 告警信息
                                    same = temp_info.same if str(temp_info.same) else None
                                    same_data = temp_info.same_data if str(temp_info.same_data) else None
                                    serious = temp_info.serious if str(temp_info.serious) else None
                                    serious_data = temp_info.serious_data if str(temp_info.serious_data) else None
                                    risk = temp_info.risk if str(temp_info.risk) else None
                                    risk_data = temp_info.risk_data if str(temp_info.risk_data) else None

                                    num = temp_info.num if str(temp_info.num) else 0
                                    symbol = temp_info.symbol if str(temp_info.symbol) else None
                                    data_type = temp_info.data_type if str(temp_info.data_type) else 'int'
                                    if types == 2:
                                        mib_info = session.query(AssetSnmpMib).filter(AssetSnmpMib.id == temp_info.mib_hub).first()
                                        mib = mib_info.name if str(mib_info.name) else None
                                        mib_id = str(temp_info.mib)
                                    else:
                                        oid = temp_info.oid if str(temp_info.oid) else None
                            if device_id:
                                id = int(device_id)
                                device_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                                if device_info:
                                    ip = device_info.ip
                                    port = device_info.port
                                    key_info = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device_info.key_id).first()
                                    version = int(key_info.agreement) if key_info.agreement else 2
                                    pwd = key_info.community if key_info.community else "public"
                                    user = key_info.user if key_info.user else "admin"
                                    authpwd = key_info.authpwd if key_info.authpwd else None
                                    privpwd = key_info.privpwd if key_info.privpwd else None
                                    auth_protocol = key_info.authkey if key_info.authkey else None
                                    priv_protocol = key_info.privkey if key_info.privkey else None
                                    status = device_info.status
                                    if status == 1:
                                        if version != 3:
                                            if types == 2:
                                                try:
                                                    result = str(getSnmp.getSnmpMib(version, mib, mib_id, ip, port, pwd))
                                                except:
                                                    pass
                                            else:
                                                try:
                                                    result = str(getSnmp.getSnmpOid(version, oid, ip, port, pwd))
                                                except:
                                                    pass
                                        else:
                                            if types == 2:
                                                try:
                                                    result = str(
                                                        getSnmp.getSnmpMib(version, mib, mib_id, ip, port, 'public', user, authpwd,
                                                                        privpwd, auth_protocol, priv_protocol))
                                                except:
                                                    pass
                                            else:
                                                try:
                                                    result = str(
                                                        getSnmp.getSnmpOid(version, oid, ip, port, 'public', user, authpwd, privpwd,
                                                                        auth_protocol, priv_protocol))
                                                except:
                                                    pass
                                        if result == 'None':
                                            result = 0
                                        else:
                                            if result:
                                                result = result
                                            else:
                                                result = 0
                            try:
                                if data_type == 'int':
                                    result = int(result)
                                elif data_type == 'float':
                                    result = round(result, 2)
                                else:
                                    result = int(result)
                            except:
                                result = 0
                            try:
                                if symbol == '+':
                                    result = result + float(num)
                                elif symbol == '-':
                                    result = result - float(num)
                                elif symbol == '*':
                                    result = result * float(num)
                                elif symbol == '/':
                                    result = result / float(num)
                                elif symbol == '%':
                                    result = result % float(num)
                                else:
                                    result = result
                            except:
                                result = result

                            try:
                                if data_type == 'int':
                                    result = int(result)
                                elif data_type == 'float':
                                    result = round(result, 2)
                                else:
                                    result = int(result)
                            except:
                                result = 0
                            # 一般告警
                            if same and same_data:
                                if same == '>':
                                    if float(result) > float(same_data):
                                        describe = '值大于：' + str(same_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id,
                                                               data=result,
                                                               describe=describe, status=1)
                                        session.add(alarm)
                                        session.commit()
                                elif same == '=':
                                    if float(result) == float(same_data):
                                        describe = '值等于：' + str(same_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id,
                                                               data=result,
                                                               describe=describe, status=1)
                                        session.add(alarm)
                                        session.commit()
                                elif same == '<':
                                    if float(result) < float(same_data):
                                        describe = '值小于：' + str(same_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id,
                                                               data=result,
                                                               describe=describe, status=1)
                                        session.add(alarm)
                                        session.commit()

                            # 严重告警
                            if serious and serious_data:
                                if serious == '>':
                                    if float(result) > float(serious_data):
                                        describe = '值大于：' + str(serious_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id,
                                                               data=result,
                                                               describe=describe, status=2)
                                        session.add(alarm)
                                        session.commit()
                                elif serious == '=':
                                    if float(result) == float(serious_data):
                                        describe = '值等于：' + str(serious_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id,
                                                               data=result,
                                                               describe=describe, status=2)
                                        session.add(alarm)
                                        session.commit()
                                elif serious == '<':
                                    if float(result) < float(serious_data):
                                        describe = '值小于：' + str(serious_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id, data=result,
                                                               describe=describe, status=2)
                                        session.add(alarm)
                                        session.commit()
                            # 危险告警
                            if risk and risk_data:
                                describe = ''
                                if risk == '>':
                                    if float(result) > float(risk_data):
                                        describe = '值大于：' + str(risk_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id,
                                                               data=result,
                                                               describe=describe, status=3)
                                        session.add(alarm)
                                        session.commit()
                                elif risk == '=':
                                    if float(result) == float(risk_data):
                                        describe = '值等于：' + str(risk_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id,
                                                               data=result,
                                                               describe=describe, status=3)
                                        session.add(alarm)
                                        session.commit()
                                elif risk == '<':
                                    if float(result) < float(risk_data):
                                        describe = '值小于：' + str(risk_data)
                                        # 保存数据
                                        alarm = AssetSnmpAlarm(device_id=device_id, template_id=template_id, data=result,
                                                               describe=describe, status=3)
                                        session.add(alarm)
                                        session.commit()
                            # 保存数据
                            news = AssetSnmpMonitor(kanban_id=int(i.id), save_num=save_num, data=json.dumps(result), time=int(time.time()), device_id=device_id, template_id=template_id)
                            session.add(news)
                            session.commit()
                        if type == 2:
                            # 表格
                            temp = template_id.split(',')
                            dev = device_id.split(',')
                            arr_info = []

                            data_type = 'int'
                            try:
                                if dev:
                                    for d in dev:
                                        res = {}
                                        id = int(d)
                                        if temp:
                                            for t in temp:
                                                t_id = int(t)
                                                temp_info = session.query(AssetSnmpTemp).filter(AssetSnmpTemp.id == t_id).first()
                                                if temp_info:
                                                    if temp_info.request_type == 'GET':
                                                        temp_name = temp_info.name
                                                        # 1为oid请求，2为mib请求
                                                        types = temp_info.type
                                                        unit = temp_info.unit if str(temp_info.unit) else ''
                                                        # 告警信息
                                                        same = temp_info.same if str(temp_info.same) else None
                                                        same_data = temp_info.same_data if str(temp_info.same_data) else None
                                                        serious = temp_info.serious if str(temp_info.serious) else None
                                                        serious_data = temp_info.serious_data if str(temp_info.serious_data) else None
                                                        risk = temp_info.risk if str(temp_info.risk) else None
                                                        risk_data = temp_info.risk_data if str(temp_info.risk_data) else None

                                                        # 运算值信息
                                                        num = temp_info.num if str(temp_info.num) else 0
                                                        symbol = temp_info.symbol if str(temp_info.symbol) else None
                                                        data_type = temp_info.data_type if str(temp_info.data_type) else 'int'
                                                        if types == 2:
                                                            mib_info = session.query(AssetSnmpMib).filter(AssetSnmpMib.id == temp_info.mib_hub).first()
                                                            mib = mib_info.name if str(mib_info.name) else None
                                                            mib_id = str(temp_info.mib)
                                                        else:
                                                            oid = temp_info.oid if str(temp_info.oid) else None
                                                if d:
                                                    name = ""
                                                    result = ""
                                                    device_info = session.query(AssetSnmpDevice).filter(AssetSnmpDevice.id == id).first()
                                                    if device_info:
                                                        name = device_info.name
                                                        ip = device_info.ip
                                                        port = device_info.port
                                                        key_info = session.query(AssetSnmpKey).filter(AssetSnmpKey.id == device_info.key_id).first()
                                                        version = int(key_info.agreement) if key_info.agreement else 2
                                                        pwd = key_info.community if key_info.community else "public"
                                                        user = key_info.user if key_info.user else "admin"
                                                        authpwd = key_info.authpwd if key_info.authpwd else None
                                                        privpwd = key_info.privpwd if key_info.privpwd else None
                                                        auth_protocol = key_info.authkey if key_info.authkey else None
                                                        priv_protocol = key_info.privkey if key_info.privkey else None
                                                        status = device_info.status
                                                        result = ""
                                                        if status == 1:
                                                            if version != 3:
                                                                if types == 2:
                                                                    try:
                                                                        result = str(getSnmp.getSnmpMib(version, mib, mib_id, ip, port, pwd))
                                                                    except:
                                                                        result = ""
                                                                else:
                                                                    try:
                                                                        result = str(getSnmp.getSnmpOid(version, oid, ip, port, pwd))
                                                                    except:
                                                                        result = ""
                                                            else:
                                                                if types == 2:
                                                                    try:
                                                                        result = str(getSnmp.getSnmpMib(version, mib, mib_id, ip, port, 'public', user, authpwd, privpwd, auth_protocol, priv_protocol))
                                                                    except:
                                                                        result = ""
                                                                else:
                                                                    try:
                                                                        result = str(getSnmp.getSnmpOid(version, oid, ip, port, 'public', user, authpwd, privpwd, auth_protocol, priv_protocol))
                                                                    except:
                                                                        result = ""
                                                            if result == 'None':
                                                                result = ''
                                                            else:
                                                                if result:
                                                                    result = result
                                                                else:
                                                                    result = ''
                                                    res['name'] = name
                                                    # t_id = 'data'+str(template_id)
                                                    if str(result).isnumeric() == True:
                                                        # 运算结果-----------------
                                                        try:
                                                            if data_type == 'int':
                                                                result = int(result)
                                                            elif data_type == 'float':
                                                                result = round(result, 2)
                                                            else:
                                                                result = int(result)
                                                        except:
                                                            result = 0
                                                        try:
                                                            if symbol == '+':
                                                                result = result + float(num)
                                                            elif symbol == '-':
                                                                result = result - float(num)
                                                            elif symbol == '*':
                                                                result = result * float(num)
                                                            elif symbol == '/':
                                                                result = result / float(num)
                                                            elif symbol == '%':
                                                                result = result % float(num)
                                                            else:
                                                                result = result
                                                        except:
                                                            result = result
                                                        # 一般告警
                                                        if same and same_data:
                                                            if same == '>':
                                                                if float(result) > float(same_data):
                                                                    describe = '值大于：'+str(same_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=1)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif same == '=':
                                                                if float(result) == float(same_data):
                                                                    describe = '值等于：'+str(same_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=1)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif same == '<':
                                                                if float(result) < float(same_data):
                                                                    describe = '值小于：'+str(same_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=1)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                        # 严重告警
                                                        if serious and serious_data:
                                                            if serious == '>':
                                                                if float(result) > float(serious_data):
                                                                    describe = '值大于：' + str(serious_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=2)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif serious == '=':
                                                                if float(result) == float(serious_data):
                                                                    describe = '值等于：' + str(serious_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=2)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif serious == '<':
                                                                if float(result) < float(serious_data):
                                                                    describe = '值小于：' + str(serious_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=2)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                        # 危险告警
                                                        if risk and risk_data:
                                                            if risk == '>':
                                                                if float(result) > float(risk_data):
                                                                    describe = '值大于：' + str(risk_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=3)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif risk == '=':
                                                                if float(result) == float(risk_data):
                                                                    describe = '值等于：' + str(risk_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=3)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif risk == '<':
                                                                if float(result) < float(risk_data):
                                                                    describe = '值小于：' + str(risk_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id, data=result, describe=describe, status=3)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                    if result == 'None':
                                                        result = '-'
                                                    else:
                                                        if result:
                                                            result = str(result) +' '+ str(unit)
                                                        else:
                                                            result = '-'
                                                    index = 'data' + str(t_id)
                                                    res[index] = result
                                                    res['temp'] = t_id
                                                    res['type'] = 2
                                            arr_info.append(res)
                            except:
                                pass
                            # 保存数据
                            news = AssetSnmpMonitor(kanban_id=int(i.id), save_num=save_num, data=json.dumps(arr_info), time=int(time.time()), device_id=device_id, template_id=template_id)
                            session.add(news)
                            session.commit()
                        elif type == 3:
                            # 列表
                            arrs = []
                            arrays = []
                            try:
                                temp = template_id.split(',')
                                if temp:
                                    for t in temp:
                                        res = []
                                        t_id = int(t)
                                        temp_info = session.query(AssetSnmpTemp).filter(
                                            AssetSnmpTemp.id == t_id).first()
                                        if temp_info:
                                            if temp_info.request_type == 'WALK':
                                                num = temp_info.num if str(temp_info.num) else 0
                                                symbol = temp_info.symbol if str(temp_info.symbol) else None
                                                data_type = temp_info.data_type if str(temp_info.data_type) else 'int'
                                                # 告警信息
                                                same = temp_info.same if str(temp_info.same) else None
                                                same_data = temp_info.same_data if str(temp_info.same_data) else None
                                                serious = temp_info.serious if str(temp_info.serious) else None
                                                serious_data = temp_info.serious_data if str(
                                                    temp_info.serious_data) else None
                                                risk = temp_info.risk if str(temp_info.risk) else None
                                                risk_data = temp_info.risk_data if str(temp_info.risk_data) else None

                                                # 1为oid请求，2为mib请求
                                                types = temp_info.type
                                                unit = temp_info.unit if str(temp_info.unit) else ''
                                                if types == 2:
                                                    mib_info = session.query(AssetSnmpMib).filter(
                                                        AssetSnmpMib.id == temp_info.mib_hub).first()
                                                    mib = mib_info.name if str(mib_info.name) else None
                                                    mib_id = str(temp_info.mib)
                                                else:
                                                    oid = temp_info.oid if str(temp_info.oid) else None
                                        if device_id:
                                            id = int(device_id)
                                            name = ""
                                            result = []
                                            device_info = session.query(AssetSnmpDevice).filter(
                                                AssetSnmpDevice.id == id).first()
                                            if device_info:
                                                name = device_info.name
                                                ip = device_info.ip
                                                port = device_info.port
                                                key_info = session.query(AssetSnmpKey).filter(
                                                    AssetSnmpKey.id == device_info.key_id).first()
                                                version = int(key_info.agreement) if key_info else 2
                                                pwd = key_info.community if key_info else "public"
                                                user = key_info.user if key_info else "admin"
                                                authpwd = key_info.authpwd if key_info else None
                                                privpwd = key_info.privpwd if key_info else None
                                                auth_protocol = key_info.authkey if key_info else None
                                                priv_protocol = key_info.privkey if key_info else None
                                                status = device_info.status
                                                result = ""
                                                if status == 1:
                                                    if version != 3:
                                                        if types == 2:
                                                            try:
                                                                result = getSnmp.getSnmpWalk(version, mib, mib_id, ip,
                                                                                             port, pwd)
                                                            except:
                                                                result = []
                                                        else:
                                                            try:
                                                                result = getSnmp.getSnmpList(version, oid, ip, port,
                                                                                             pwd)
                                                            except:
                                                                result = []
                                                    else:
                                                        if types == 2:
                                                            try:
                                                                result = getSnmp.getSnmpWalk(version, mib, mib_id, ip,
                                                                                             port, 'public', user,
                                                                                             authpwd, privpwd,
                                                                                             auth_protocol,
                                                                                             priv_protocol)
                                                            except:
                                                                result = []
                                                        else:
                                                            try:
                                                                result = getSnmp.getSnmpList(version, oid, ip, port,
                                                                                             'public', user, authpwd,
                                                                                             privpwd, auth_protocol,
                                                                                             priv_protocol)
                                                            except:
                                                                result = []
                                                    if result == None:
                                                        result = []
                                            if result:
                                                for i in result:
                                                    if str(i).isnumeric() == True:
                                                        # 运算结果-----------------
                                                        try:
                                                            if data_type == 'int':
                                                                result = int(i)
                                                            elif data_type == 'float':
                                                                result = round(result, 2)
                                                            else:
                                                                result = int(result)
                                                        except:
                                                            result = 0
                                                        try:
                                                            if symbol == '+':
                                                                result = result + float(num)
                                                            elif symbol == '-':
                                                                result = result - float(num)
                                                            elif symbol == '*':
                                                                result = result * float(num)
                                                            elif symbol == '/':
                                                                result = result / float(num)
                                                            elif symbol == '%':
                                                                result = result % float(num)
                                                            else:
                                                                result = result
                                                        except:
                                                            result = result

                                                        try:
                                                            if data_type == 'int':
                                                                result = int(result)
                                                            elif data_type == 'float':
                                                                result = round(result, 2)
                                                            else:
                                                                result = int(result)
                                                        except:
                                                            result = 0
                                                        # 一般告警
                                                        if same and same_data:
                                                            if same == '>':
                                                                if float(result) > float(same_data):
                                                                    describe = '值大于：' + str(same_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=1)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif same == '=':
                                                                if float(result) == float(same_data):
                                                                    describe = '值等于：' + str(same_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=1)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif same == '<':
                                                                if float(result) < float(same_data):
                                                                    describe = '值小于：' + str(same_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=1)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                        # 严重告警
                                                        if serious and serious_data:
                                                            if serious == '>':
                                                                if float(result) > float(serious_data):
                                                                    describe = '值大于：' + str(serious_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=2)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif serious == '=':
                                                                if float(result) == float(serious_data):
                                                                    describe = '值等于：' + str(serious_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=2)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif serious == '<':
                                                                if float(result) < float(serious_data):
                                                                    describe = '值小于：' + str(serious_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=2)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                        # 危险告警
                                                        if risk and risk_data:
                                                            if risk == '>':
                                                                if float(result) > float(risk_data):
                                                                    describe = '值大于：' + str(risk_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=3)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif risk == '=':
                                                                if float(result) == float(risk_data):
                                                                    describe = '值等于：' + str(risk_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=3)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                            elif risk == '<':
                                                                if float(result) < float(risk_data):
                                                                    describe = '值小于：' + str(risk_data)
                                                                    # 保存数据
                                                                    alarm = AssetSnmpAlarm(device_id=id, template_id=t_id,
                                                                                           data=result,
                                                                                           describe=describe, status=3)
                                                                    session.add(alarm)
                                                                    session.commit()
                                                        r = str(result) + ' ' + str(unit)
                                                    else:
                                                        if i:
                                                            r = str(i) + ' ' + str(unit)
                                                        else:
                                                            r = str(i)
                                                    res.append(r)
                                        arrs.append(int(len(res)))
                                        arrays.append(res)
                                    arrss = []
                                    max_info = max(arrs)
                                    for f in range(max_info):
                                        arr = {}
                                        for k in range(len(temp)):
                                            t_ids = temp[k]
                                            index = 'data'+str(t_ids)
                                            try:
                                                if arrays[k][f]:
                                                    arr[index] = arrays[k][f]
                                                else:
                                                    arr[index] = ""
                                            except:
                                                arr[index] = ""
                                        arrss.append(arr)
                                    # 保存数据
                                    news = AssetSnmpMonitor(kanban_id=int(kanban_id), save_num=save_num, data=json.dumps(arrss), time=int(time.time()), device_id=device_id, template_id=template_id)
                                    session.add(news)
                                    session.commit()
                            except Exception as e:
                                # 保存数据
                                news = AssetSnmpMonitor(data=str(e),
                                                        time=int(time.time()))
                                session.add(news)
                                session.commit()

if __name__ == '__main__':
    mains()