from pysnmp.entity.rfc3413.oneliner import cmdgen
from pysnmp.hlapi import *

def snmpOid(ip, port, pwd, oid):
    cg = cmdgen.CommandGenerator()  ##获得CommandGenerator对象
    errorIndication, errorStatus, errorIndex, varBinds = cg.getCmd(
        # 0代表v1,1代表v2c
        cmdgen.CommunityData('admin', pwd, 1),  ##社区信息，my-agent ,public 表示社区名,1表示snmp v2c版本，0为v1版本
        cmdgen.UdpTransportTarget((ip, port)),  ##这是传输的通道，传输到IP 192.168.70.237, 端口 161上(snmp标准默认161 UDP端口)
        oid  ##传送的OID,个人认为MIB值
    )
    return str(varBinds[0][1])  ##varBinds返回是一个stulp，含有MIB值和获得值

def snmpMib(ip, port, pwd, mib):
    g = getCmd(
        SnmpEngine(),
        CommunityData(pwd),
        UdpTransportTarget((ip, port)),
        ContextData(),
        ObjectType(ObjectIdentity('SNMPv2-MIB', mib, 0))
    )
    if g:
        for (a, b, c, d) in g:
            return str(d[0][1])

# if __name__ == '__main__':
#     snmpget('172.16.20.70', '161', 'public', '1.3.6.1.2.1.1.5.0')