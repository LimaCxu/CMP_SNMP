# 导入高层 API
import json
import time

from pysnmp.hlapi import *
import subprocess
import pysnmp_mibs

# 公共参数
def com(ip, port):
    # 初始化引擎
    engine = SnmpEngine()
    # 配置目标主机
    target = UdpTransportTarget((ip, port))
    # 实例化上下文对象
    context = ContextData()

    return engine, target, context


# mib
def getMib(ip, port, data, snmpMib, mib):
    res = com(ip, port)
    engine = res[0]
    target = res[1]
    context = res[2]
    # ObjectIdentity 类负责 MIB 对象的识别。
    # 指定要查询的 OID 对象或名称
    sysname = ObjectIdentity(snmpMib, mib, 0)
    # 使用 ObjectType 类初始化查询对象
    obj1 = ObjectType(sysname)
    # 使用 getCMD 方法进行查询，返回结果是一个迭代器，需要使用 next() 来取值
    g = getCmd(engine, data, target, context, obj1)
    # 取值
    _, _, _, result = next(g)
    # 打印输出
    for i in result:
        return i[1]


# oid
def getOid(ip, port, data, oid):
    # return data
    res = com(ip, port)
    engine = res[0]
    target = res[1]
    context = res[2]
    # ObjectIdentity 类负责 MIB 对象的识别。
    # 指定要查询的 OID 对象或名称
    sysname = ObjectIdentity(oid)
    # 使用 ObjectType 类初始化查询对象
    obj1 = ObjectType(sysname)
    # 使用 getCMD 方法进行查询，返回结果是一个迭代器，需要使用 next() 来取值
    g = getCmd(engine, data, target, context, obj1)
    # 取值
    _, _, _, result = next(g)
    # 打印输出
    for i in result:
        return i[1]


# walk
def getList(ip, port, data, oid):
    res = com(ip, port)
    engine = res[0]
    target = res[1]
    context = res[2]
    # 接口列表的 OID 值
    ifaceListOid = ObjectType(ObjectIdentity(oid))
    g = nextCmd(engine, data, target, context, ifaceListOid, lexicographicMode=False)

    #手动迭代并输出内容，并进行迭代器终止的判断
    try:
        s = []
        for a, b, c, d in g:
            s.append(str(d[0][1]))
        return s
        # while True:
        #     errorIndication, errorStatus, errorIndex, varBinds = next(g)
        #     a = []
        #     for iface in varBinds:
        #         print(str(iface))
    except:
        pass
        # print('Get interface list done.')


# 自定义mib文件，walk
def getNextMib(ip, port, data, mib, oid):
    res = com(ip, port)
    engine = res[0]
    target = res[1]
    context = res[2]
    # 接口列表的 MIB 值
    ifaceListMid = ObjectType(ObjectIdentity(mib, oid))
    g = nextCmd(engine, data, target, context, ifaceListMid, lexicographicMode=False)

    #手动迭代并输出内容，并进行迭代器终止的判断
    try:
        s = []
        for a, b, c, d in g:
            if d[0][1]:
                res = d[0][1]
                s.append(str(res))
            else:
                s.append(str(d[0][1]))
        return s
        # while True:
        #     errorIndication, errorStatus, errorIndex, varBinds = next(g)
        #     a = []
        #     for iface in varBinds:
        #         print(str(iface))
    except:
        pass
        # print('Get interface list done.')



def snmpV1(snmpMib, mib, ip, port, pwd, type, oid):
    # V1
    data = CommunityData(pwd, mpModel=0)
    if type == 'mib':
        res = getMib(ip, port, data, snmpMib, mib)
    elif type == 'oid':
        res = getOid(ip, port, data, oid)
    elif type == 'mibtext':
        res = getNextMib(ip, port, data, mib, oid)
    else:
        res = getList(ip, port, data, oid)
    return res


def snmpV2(snmpMib, mib, ip, port, pwd, type, oid):
    # V2
    data = CommunityData(pwd, mpModel=1)
    if type == 'mib':
        res = getMib(ip, port, data, snmpMib, mib)
    elif type == 'oid':
        res = getOid(ip, port, data, oid)
    elif type == 'mibtext':
        res = getNextMib(ip, port, data, mib, oid)
    else:
        res = getList(ip, port, data, oid)
    return res


def snmpV3(snmpMib, mib, ip, port, user, authKey, privKey, authProtocol, privProtocol, type, oid):
    # return authKey
    # V3
    # md5
    if authProtocol == 'md5':
        if privProtocol == 'des':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACMD5AuthProtocol,
                privProtocol=usmDESPrivProtocol,
            )
        elif privProtocol == '3des':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACMD5AuthProtocol,
                privProtocol=usm3DESEDEPrivProtocol,
            )
        elif privProtocol == 'aes128':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACMD5AuthProtocol,
                privProtocol=usmAesCfb128Protocol,
            )
        elif privProtocol == 'aes192':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACMD5AuthProtocol,
                privProtocol=usmAesCfb192Protocol,
            )
        elif privProtocol == 'des':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACMD5AuthProtocol,
                privProtocol=usmAesCfb256Protocol,
            )
        else:
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=None,
                authProtocol=usmHMACMD5AuthProtocol,
                privProtocol=usmNoPrivProtocol,
            )
    # sha
    if authProtocol == 'sha':
        if privProtocol == 'des':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACSHAAuthProtocol,
                privProtocol=usmDESPrivProtocol,
            )
        elif privProtocol == '3des':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACSHAAuthProtocol,
                privProtocol=usm3DESEDEPrivProtocol,
            )
        elif privProtocol == 'aes128':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACSHAAuthProtocol,
                privProtocol=usmAesCfb128Protocol,
            )
        elif privProtocol == 'aes192':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACSHAAuthProtocol,
                privProtocol=usmAesCfb192Protocol,
            )
        elif privProtocol == 'des':
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=privKey,
                authProtocol=usmHMACSHAAuthProtocol,
                privProtocol=usmAesCfb256Protocol,
            )
        else:
            data = UsmUserData(
                userName=user,
                authKey=authKey,
                privKey=None,
                authProtocol=usmHMACSHAAuthProtocol,
                privProtocol=usmNoPrivProtocol,
            )

    # no auth no priv
    if authProtocol is None and privProtocol is None:
        data = UsmUserData(
            userName=user,
            authKey=None,
            privKey=None,
            authProtocol=usmNoAuthProtocol,
            privProtocol=usmNoPrivProtocol,
        )
    if type == 'mib':
        res = getMib(ip, port, data, snmpMib, mib)
    elif type == 'oid':
        res = getOid(ip, port, data, oid)
    elif type == 'mibtext':
        res = getNextMib(ip, port, data, mib, oid)
    else:
        res = getList(ip, port, data, oid)
    return res


# snmp的get指令mib
def getSnmpMib(version, snmpMib, mib, ip, port="161", pwd="pulic", user=None, authKey=None, privKey=None, authProtocol=None, privProtocol=None):
    """
    version:版本（1,2,3）
    snmpMib: mib库
    mib: MIB对象
    ip:IP地址
    port:端口号
    """
    if version == 1:
        return snmpV1(snmpMib, mib, ip, port, pwd, 'mib', '')
    elif version == 2:
        return snmpV2(snmpMib, mib, ip, port, pwd, 'mib', '')
    elif version == 3:
        return snmpV3(snmpMib, mib, ip, port, user, authKey, privKey, authProtocol, privProtocol, 'mib', '')
    else:
        return False


# snmp的get指令oid
def getSnmpOid(version, oid, ip, port="161", pwd="pulic", user=None, authKey=None, privKey=None, authProtocol=None, privProtocol=None):
    """
    version:版本（1,2,3）
    oid: oid
    ip:IP地址
    port:端口号
    """
    if version == 1:
        return snmpV1("", "", ip, port, pwd, 'oid', oid)
    elif version == 2:
        return snmpV2("", "", ip, port, pwd, 'oid', oid)
    elif version == 3:
        # snmpV3('', '', ip, port, user, authKey, privKey, authProtocol, privProtocol, type, oid)
        return snmpV3("", "", ip, port, user, authKey, privKey, authProtocol, privProtocol, 'oid', oid)
    else:
        return False


# snmp的WALK
def getSnmpList(version, oid, ip, port="161", pwd="pulic", user=None, authKey=None, privKey=None, authProtocol=None, privProtocol=None):
    """
    version:版本（1,2,3）
    oid: oid
    ip:IP地址
    port:端口号
    """
    if version == 1:
        return snmpV1('', '', ip, port, pwd, 'walk', oid)
    elif version == 2:
        return snmpV2('', '', ip, port, pwd, 'walk', oid)
    elif version == 3:
        # snmpV3(snmpMib, mib, ip, port, user, authKey, privKey, authProtocol, privProtocol, type, oid)
        return snmpV3('', '', ip, port, user, authKey, privKey, authProtocol, privProtocol, 'walk', oid)
    else:
        return False


# snmpwalk
def getSnmpWalk(version, mib, oid, ip, port="161", pwd="pulic", user=None, authKey=None, privKey=None, authProtocol=None, privProtocol=None):
    """
    version:版本（1,2,3）
    oid: oid
    ip:IP地址
    port:端口号
    """
    if version == 1:
        return snmpV1('', mib, ip, port, pwd, 'mibtext', oid)
    elif version == 2:
        return snmpV2('', mib, ip, port, pwd, 'mibtext', oid)
    elif version == 3:
        return snmpV3('', mib, ip, port, user, authKey, privKey, authProtocol, privProtocol, 'mibtext', oid)
    else:
        return False
    # if version == 1:
    #     modelCommand = 'snmpwalk  -c %s -v 1 %s:%s %s' % (pwd, ip, port, oid)
    # elif version == 2:
    #     modelCommand = 'snmpwalk  -c %s -v 2c %s:%s %s' % (pwd, ip, port, oid)
    # else:
    #     if authKey and privKey is None:
    #         # snmpwalk -v 3 -u admin -a SHA -A 'Abc123!@#' -x des -X 'Abc123!@#$' -l authPriv 172.16.100.254:161 1.3.6.1.2.1.1.5.0
    #         modelCommand = 'snmpwalk -v 3 -u %s -a %s -A %s -l auth %s:%s %s' % (user, authProtocol, authKey, ip, port, oid)
    #     elif authKey and privKey:
    #         modelCommand = 'snmpwalk -v 3 -u %s -a %s -A %s -x %s -X %s -l authPriv %s:%s %s' % (user, authProtocol, authKey, privProtocol, privKey, ip, port, oid)
    #     else:
    #         modelCommand = 'snmpwalk -v 3 -u %s %s:%s %s' % (user, ip, port, oid)
    #
    # # cp = subprocess.run(modelCommand, shell=True, capture_output=True, encoding='utf-8')
    # cp = subprocess.run(modelCommand, shell=True, encoding='utf-8')
    # res = str(cp.stdout)
    # res = res.split('\n')[:-1]
    # result = []
    # for i in res:
    #     r = i.split(': ')
    #     result.append(r[1])
    # #
    # return result
    # print(modelCommand)


if __name__ == "__main__":
    version = 2
    oid = '.1.3.6.1.2.1.25.5.1.1.2'
    oid = '.1.3.6.1.2.1.2.2.1.16.1'
    ip = '172.16.100.251'
    port = '161'
    pwd = 'public'
    user = 'admin'
    authKey = 'Abc123!@#'
    # authKey = '123456md5'
    privKey = 'Abc123!@#$'
    # privKey = None
    authProtocol = 'md5'
    privProtocol = '3des'
    # privProtocol = None
    # print(getSnmpList(version, oid, ip, port, pwd, user, authKey, privKey, authProtocol, privProtocol))
    # res = getSnmpList(version, oid, ip, port, pwd)
    # res = getSnmpWalk(version, 'SNMPv2-MIB', 'sysName', ip, port, pwd, user, authKey, privKey, authProtocol, privProtocol)
    res = getSnmpWalk(version, 'IF-MIB', 'ifOutOctets', ip, port, pwd)
    print(res)
    # res = getSnmpList(version, '.1.3.6.1.2.1.1.1.0', ip, port, pwd)
    # res = getSnmpWalk(version, oid, ip, port, pwd)
    # res = getSnmpMib(version, 'HOST-RESOURCES-MIB', 'hrProcessorLoad', ip, port, pwd)
    # res = getSnmpMib(version, 'HOST-RESOURCES-MIB', 'hrMemorySize', ip, port, pwd, user, authKey, privKey, authProtocol, privProtocol)
    # res = getSnmpOid(version, '1.3.6.1.2.1.25.2.3.1.6.58', 'hrMemorySize', ip, port, pwd, user, authKey, privKey, authProtocol, privProtocol)
    res = getSnmpOid(version, oid, ip, port, pwd)

    print(res)
    # for i in res:
    #     print(i)
    # print(len(res))
    # print(getSnmpOid(version, oid, ip, port, pwd, user, authKey, privKey, authProtocol, privProtocol))
    # version = 2
    # oid = 'sysName'
    # ip = '172.16.20.70'
    # port = '161'
    # pwd = 'public'
    # print(getSnmpMib(version, 'SNMPv2-MIB', oid, ip, port, pwd, user, authKey, privKey, authProtocol, privProtocol))