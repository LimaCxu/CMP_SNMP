import axios from '@/libs/api.request';
import config from '@/config';


// 获取分类列表
export const getCategory = (page, limit, value) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/category/',
		method: 'get',
		params: {
			page,
			limit,
			value
		}
	});
};
// 添加/更新分类
export const operationCategory = (data, meth) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/category/',
		method: meth,
		data
	});
};
// 获取标签列表
export const getTag = (page, limit, value) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/tag/',
		method: 'get',
		params: {
			page,
			limit,
			value
		}
	});
};
// 添加/更新标签
export const operationTag = (data, meth) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/tag/',
		method: meth,
		data
	});
};
// 获取凭证列表
export const getKey = (page, limit, value) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/key/',
		method: 'get',
		params: {
			page,
			limit,
			value
		}
	});
};
// 添加/更新凭证
export const operationKey = (data, meth) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/key/',
		method: meth,
		data
	});
};
// 获取模板列表
export const getTemp = (page, limit, value) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/temp/',
		method: 'get',
		params: {
			page,
			limit,
			value
		}
	});
};
// 获取MIB库列表
export const getMib = () => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getMib/',
		method: 'get',
	});
};
// 添加/更新模板
export const operationTemp = (data, meth) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/temp/',
		method: meth,
		data
	});
};
// 获取标签树
export const getTagtree = () => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getTagtree/',
		method: 'get',
	});
};
// 获取分类树
export const getCategorytree = () => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getCategorytree/',
		method: 'get',
	});
};
// 获取凭证树
export const getKeytree = () => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getKeytree/',
		method: 'get',
	});
};
// 获取设备
export const getDevice = (tag, page, limit, key, value) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDevice/',
		method: 'get',
		params: {
			tag,
			page,
			limit,
			key,
			value
		}
	});
};
// 添加/更新设备
export const operationDevice = (data, meth) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDevice/',
		method: meth,
		data
	});
};
// 拉取设备概况信息
export const getSurvey = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getSurvey/',
		method: 'post',
		data
	});
};
// 获取设备基本信息
export const getDeviceDetails = (id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDeviceDetails/',
		method: 'get',
		params: {
			id
		}
	});
};
// 获取设备可用性
export const getDeviceUsability = (id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDeviceUsability/',
		method: 'get',
		params: {
			id
		}
	});
};
// 获取设备接口信息
export const getDeviceInterface = (id,code) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDeviceInterface/',
		method: 'get',
		params: {
			id,code
		}
	});
};
// 保存设备接口信息
export const saveDeviceInterface = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/saveDeviceInterface/',
		method: 'put',
		data
	});
};
// 获取设备信息状态
export const getDeviceInterfaceStatus = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDeviceInterface/',
		method: 'post',
		data
	});
};
// 获取设备进程/软件信息
export const getDeviceProcess = (id,code) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDeviceProcess/',
		method: 'get',
		params:{
			id,code
		}
	});
};
// 获取安装的软件信息状态
export const getDeviceSoftStatus = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDeviceProcess/',
		method: 'post',
		data
	});
};
// 保存安装的软件信息
export const saveDeviceSoft = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDeviceProcess/',
		method: 'put',
		data
	});
};
// 仪表盘列表
export const getDashboards = () => {
	return axios.request({
		url: '/cmdb2/v1/snmp/dashboards/',
		method: 'get',
	});
};
// 设置仪表盘
export const operationDashboard = (data, meth) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/dashboards/',
		method: meth,
		data
	});
};
// 看板列表
export const getKanban = (id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/kanban/',
		method: 'get',
		params:{
			id
		}
	});
};
// 设备列表
export const getDeviceList = () => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDeviceList/',
		method: 'get',
	});
};
// 模板列表
export const getTempList = (code) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getTempList/',
		method: 'get',
		params:{
			code
		}
	});
};
// 表格图形
export const getTableChart = (device_id,template_id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getTableChart/',
		method: 'get',
		params:{
			device_id,template_id
		}
	});
};
// 获取表头
export const getTableHeader = (template_id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getTableHeader/',
		method: 'get',
		params:{template_id}
	});
};
// 列表图形
export const getListChart = (device_id,template_id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getListChart/',
		method: 'get',
		params:{
			device_id,template_id
		}
	});
};
// 图形
export const getLineChart = (device_id,template_id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getLineChart/',
		method: 'get',
		params:{
			device_id,template_id
		}
	});
};
// 保存
export const saveDashboards = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/saveDashboards/',
		method: 'post',
		data
	});
};
// 获取
export const getDashboardsInfo = (id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getDashboards/',
		method: 'get',
		params:{
			id
		}
	});
};
// 获取告警信息
export const getAlarm = (start,end) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getAlarm/',
		method: 'get',
		params:{
			start,end
		}
	});
};
// 获取告警信息图表
export const getAlaemChart = (device_id) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getAlaemChart/',
		method: 'get',
		params:{
			device_id
		}
	});
};
// 获取历史记录
export const getHistoryChart = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/getHistoryChart/',
		method: 'post',
		data
	});
};
// 保存仪表盘中设备id
export const saveDashDev = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/saveDashDev/',
		method: 'post',
		data
	});
};
// 删除仪表盘
export const delDashboards = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/dashboards/',
		method: 'delete',
		data
	});
};
// agent列表
export const assetAgent = (page,limit) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/asset_agent/',
		method: 'get',
		params: {
			page,
			limit
		}
	});
};
export const assetOpeAgent = (data) => {
	return axios.request({
		url: '/cmdb2/v1/snmp/asset_agent/',
		method: 'post',
		data
	});
};
// WEB Socket
// export const webSocketUrl = 'ws://cmdb.opendevops.cn:8002/v1/cmdb/ws/terminal' 内网
// export const webSocketUrl = 'ws://demo.opendevops.cn/api/cmdb/v1/cmdb/ws/terminal' // 外网
// const theDomain = process.env.NODE_ENV === 'development' ? 'demo.opendevops.cn' : config.domainName.pro;
const theDomain = process.env.NODE_ENV === 'development' ? config.domainName.pro : config.domainName.pro
// const theDomain = process.env.NODE_ENV === 'development' ? config.domainName.dev : config.domainName.pro
// const wsuri = '/cmdb/v1/cmdb/ws/terminal';
const ws = config.isHttps ? 'wss' : 'ws';
export const webSocketUrl = ws + '://' + theDomain+ '/api'  + '/cmdb2/v1/snmp/chart/'
export const wbUrlFlow = ws + '://' + theDomain+ '/api'  + '/cmdb2/v1/snmp/interface_flow/'
export const wbUrlByte = ws + '://' + theDomain+ '/api'  + '/cmdb2/v1/snmp/interface_byte/'
// export const webSocketUrl = ws + '://demo-init.opendevops.cn/api'  + '/cmdb2/v1/snmp/chart/'