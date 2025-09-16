<style>
.ivu-breadcrumb>span:last-child {
    font-weight: 0;
    color: #9c9b9b;
}
.ivu-breadcrumb > span:last-child{
	font-weight: 0;
    color: #9c9b9b;
}
.ivu-breadcrumb>span:last-child {
	font-weight: 0;
    color: #9c9b9b;
}
.ivu-breadcrumb > span:last-child {
    font-weight: 100 !important;
    color: #9c9b9b;
}
.ivu-breadcrumb>span:last-child {
    font-weight: 100;
    color: #9c9b9b;
}
</style>
<template>
    <Tabs @on-click="changeTabs" :animated="false">
        <TabPane label="概况" name="usability" icon="ios-barcode">
			<Row style="padding:20px">
		        <Col span="11">
		        	<div class="ivu-card ivu-card-bordered" style="border-radius: 10px 10px 10px 10px;">
			            <div class="ivu-card-head" style="background-color: #ff9900; color: #fff;border-radius: 10px 10px 0px 0px;">
			                <Icon type="md-barcode" color="#fff" size="25"/>
			                <span style="color: #fff;font-size: 18px;font-weight: 600;margin-left: 10px">设备参数</span>
			                <Button shape="circle" icon="md-sync" title="刷新参数" @click="redevice()" style="float: right;margin-right:10px"></Button>
			            </div>
			            <div class="ivu-card-body">
			                <Row :gutter="40">
			                  	<Col span="8" style="border-right:1px solid #ddd;text-align: right;font-size: 15px;color:#9c9b9b">
				                    <p style="margin-bottom: 10px;">状态</p>
				                    <p style="margin-bottom: 10px;">IP地址</p>
				                    <p style="margin-bottom: 10px;">轮询协议</p>
				                    <p style="margin-bottom: 10px;">设备分类</p>
				                    <p style="margin-bottom: 10px;">设备标签</p>
				                    <p style="margin-bottom: 10px;">监视方式</p>
				                    <p style="margin-bottom: 10px;">连接诊断间隔 (分)</p>
				                    <p style="margin-bottom: 10px;" v-show="details.memory">内存大小</p>
				                    <p style="margin-bottom: 10px;" v-show="details.cpu">CPU</p>
				                    <p style="margin-bottom: 10px;" v-show="details.SysDesc">系统描述</p>
			                  	</Col>
			                  	<Col span="12" style="text-align: left;font-size: 15px;">
				                    <p style="margin-bottom: 10px;">
				                    	<span v-if="details.status">
				                    		<span v-if="details.status==1">
				                    			<Icon type="md-checkmark-circle" color="#19be6b"/>在线
				                    		</span>
				                    		<span v-else-if="details.status==2">
				                    			<Icon type="md-remove-circle" color="#ff9900"/>离线
				                    		</span>
				                    		<span v-else>
				                    			<Icon type="md-close-circle" color="#ed4014"/>异常
				                    		</span>
				                    	</span>
				                    	<span v-else>
				                    		<Icon type="ios-loading" />
				                    	</span>
				                    </p>
				                    <p style="margin-bottom: 10px;">
				                    	<span v-if="details.ip">
				                    		{{details.ip}}
				                    	</span>
				                    	<span v-else>
				                    		<Icon type="md-alert" color="#ff9900"/>
				                    	</span>
				                    </p>
				                    <p style="margin-bottom: 10px;">IP地址</p>
				                    <p style="margin-bottom: 10px;">
				                    	<span v-if="details.category">
				                    		{{details.category}}
				                    	</span>
				                    	<span v-else>
				                    		<Icon type="md-alert" color="#ff9900"/>
				                    	</span>
				                    </p>
				                    <p style="margin-bottom: 10px;">
				                    	<span v-if="details.tag">
				                    		{{details.tag}}
				                    	</span>
				                    	<span v-else>
				                    		<Icon type="md-alert" color="#ff9900"/>
				                    	</span>
				                    </p>
				                    <p style="margin-bottom: 10px;">SNMP</p>
				                    <p style="margin-bottom: 10px;">10</p>
				                    <p style="margin-bottom: 10px;" v-show="details.memory">
				                    	<span v-if="details">
				                    		<span v-if="details.memory">
				                    			{{details.memory}}
				                    		</span>
				                    		<span v-else>
				                    			<Icon type="md-alert" color="#ff9900"/>
				                    		</span>
				                    	</span>
				                    	<span v-else>
				                    		<Icon type="ios-loading" />
				                    	</span>
				                    </p>
				                    <p style="margin-bottom: 10px;" v-show="details.cpu">
				                    	<span v-if="details">
				                    		<span v-if="details.cpu">
				                    			{{details.cpu}}
				                    		</span>
				                    		<span v-else>
				                    			<Icon type="md-alert" color="#ff9900"/>
				                    		</span>
				                    	</span>
				                    	<span v-else>
				                    		<Icon type="ios-loading" />
				                    	</span>
				                    </p>
				                    <p style="margin-bottom: 10px;" v-show="details.SysDesc">
				                    	<span v-if="details">
				                    		<span v-if="details.SysDesc">
				                    			{{details.SysDesc}}
				                    		</span>
				                    		<span v-else>
				                    			<Icon type="md-alert" color="#ff9900"/>
				                    		</span>
				                    	</span>
				                    	<span v-else>
				                    		<Icon type="ios-loading" />
				                    	</span>
				                    </p>
			                  	</Col>
			                </Row>
			            </div>
		        	</div>
		        </Col>
		        <Col span="12" offset="1">
		            <div class="ivu-card ivu-card-bordered" style="border-radius: 10px 10px 10px 10px;">
			            <div class="ivu-card-head" style="background-color:#ff7100; color: #fff;border-radius: 10px 10px 0px 0px;">
			                <Icon type="ios-calendar" color="#fff" size="25"/>
			                <span style="color: #fff;font-size: 18px;font-weight: 600;margin-left: 10px">可用性时间线(今天)</span>
			                <Button shape="circle" icon="md-sync" title="刷新" @click="reusability()" style="float: right;margin-right:10px"></Button>
			            </div>
			            <div class="ivu-card-body">
			                <Row :gutter="40">
			                  	<Col span="24" style="border-right:1px solid #ddd;text-align: right;font-size: 15px;color:#9c9b9b">
				                    <Breadcrumb separator=" " style="float: left;margin-left: 5px">
				                      <BreadcrumbItem v-for="count in 25" >
				                      	<span style="color: #9c9b9b;font-size: 10px;font-weight: 100 !important;">{{count-1}}</span>
				                      </BreadcrumbItem>
				                    </Breadcrumb>
					                <Progress :title="pro_content" hide-info :percent="time_pro" :stroke-width="20" status="active" :stroke-color="pro_color"/>
					                <Card dis-hover style="margin-top: 10px" :bordered="false">
					                	<div v-show="history">
						                	<div class="ivu-card-head" style="text-align: left;border-top: 1px solid #e8eaec;padding: 8px 8px;line-height: 1;margin-bottom: 5px;">
						                		<span>停用历史</span>
						                		<Button style="margin-left: 83%;" @click="change_use">切换</Button>
						                	</div>
							                <Table
							                max-height="237"
									        size="small"
									        ref="selection"
									        border
									        :columns="columns_pro"
									        :data="pro_table"
									         ></Table>
								     	</div>
								     	<div v-show="historyb">
								     		<div class="ivu-card-head" style="text-align: left;border-top: 1px solid #e8eaec;padding: 8px 8px;line-height: 1;margin-bottom: 5px;">
								     			<span>可用性</span>
								     			<Button style="margin-left: 83%;" v-if="pro_table.length>0" @click="change_use">切换</Button>
								     		</div>
							                
								     		<div id="use_chart" :style="{width: '100%', height: '237px'}"></div>
								     	</div>
						            </Card>
			                  	</Col>
			                </Row>
			            </div>
		        	</div>
		        </Col>
		    </Row>
        </TabPane>
        <!-- v-if="Number(details.interface) > 0" -->
        <!-- <TabPane label="网口" name="interface" icon="md-git-network" >
			<Row>
				<Col span="24">
					<Card>
						<p slot="title" style="height: 100%">
							<span style="color:#000">网口(</span><span style="color: red">{{int_up}}</span><span style="color:#000">/{{int_all}})</span>
							<Button shape="circle" type="primary" icon="md-search" title="发现网口数据" @click="findint()" style="float: right;margin-right:10px"></Button>
						</p>
			            <Table
		                max-height="1000"
				        size="large"
				        :loading="int_loading"
				        border
				        stripe 
				        :columns="columns_int"
				        :data="interface_info"
				         ></Table>
			        </Card>
				</Col>
			</Row>
        </TabPane>
        <TabPane label="活动进程" name="process" icon="md-arrow-dropright-circle" v-if="details.category_id==1">
			<Row>
				<Col span="24">
					<Card>
						<p slot="title" style="height: 100%">
							<span style="color:#000">活动进程(</span><span style="color: red">{{process_num}}</span><span style="color:#000">)</span>
							<Button shape="circle" type="primary" icon="md-sync" title="刷新" @click="getDevicePro()" style="float: right;margin-right:10px"></Button>
						</p>
			            <Table
		                max-height="1000"
				        size="large"
				        :loading="pro_loading"
				        border
				        stripe 
				        :columns="columns_process"
				        :data="process_info"
				         ></Table>
			        </Card>
				</Col>
			</Row>
        </TabPane>
        <TabPane label="安装的软件" name="software" icon="ios-cube" v-if="details.category_id==1">
			<Row>
				<Col span="24">
					<Card>
						<p slot="title" style="height: 100%">
							<span style="color:#000">安装的软件(</span><span style="color: red">{{soft_num}}</span><span style="color:#000">)</span>
							<Button shape="circle" type="primary" icon="md-search" title="发现安装的软件" @click="findSoft()" style="float: right;margin-right:10px"></Button>
						</p>
			            <Table
		                max-height="1000"
				        size="large"
				        :loading="soft_loading"
				        border
				        stripe 
				        :columns="columns_soft"
				        :data="soft_info"
				         ></Table>
			        </Card>
				</Col>
			</Row>
        </TabPane> -->
    </Tabs>
</template>
<script>
	import axios from '@/libs/api.request';
	import { getSurvey,getDeviceDetails,getDeviceUsability,getDeviceInterface,getDeviceInterfaceStatus,saveDeviceInterface,getDeviceProcess,getDeviceSoftStatus,saveDeviceSoft } from "@/api/cmdb2/snmp.js";
    export default {
        data(){
        	return{
        		details:[],
        		time_pro:0,
        		pro_color:'#19be6b',
        		pro_content:'设备在线',
        		pro_table:[],
        		history:false,
        		historyb:true,
        		columns_pro: [
		          	{
		              	title: '轮询时间',
		              	key: 'time',
		              	sortable: true
		          	},
		          	{
		              	title: '结果',
		              	key: 'error',
		              	sortable: true
		          	},
		        ],
		        is_interface: false, // 网口加载状态
		        is_process: false, // 进程加载状态
		        is_soft: false, // 软件加载状态
		        interface_info: [],
		        process_info: [],
		        soft_info: [],
		        interface_status:0,
		        soft_status:0,
		        int_loading:true,
		        pro_loading:true,
		        soft_loading:true,
		        int_up:0,
		        int_all:0,
		        process_num:0,
		        soft_num:0,
		        columns_int: [
		          	{
		              	title: '工作状态',
		              	key: 'status',
		              	sortable: true,
		              	align: 'center',
		              	render: (h, params) => {
				            let state = params.row.status;
				            if (state === 'up') {
				              return h("div", [
				                h("Tag", { props: { color: "success" } }, '正常')
				              ]);
				            } else if (state === 'down') {
				              return h("div", [
				                h("Tag", { props: { color: "warning" } }, "异常")
				              ]);
				            } else {
				              return h("div", [
				                h("Tag", { props: { color: "primary" } }, '未知')
				              ]);
				            }
				        },
		          	},
		          	{
		              	title: '网口索引',
		              	key: 'index',
		              	sortable: true
		          	},
		          	{
		              	title: '网口名',
		              	key: 'interface',
		              	sortable: true
		          	},
		          	{
		              	title: '类型',
		              	key: 'type',
		              	sortable: true
		          	},
		          	// {
		           //    	title: '接收字节',
		           //    	key: 'in',
		           //    	sortable: true
		          	// },
		          	// {
		           //    	title: '发送字节',
		           //    	key: 'out',
		           //    	sortable: true
		          	// },
		          	// {
		           //    	title: '操作',
		           //    	key: 'handle',
		           //    	align: 'center',
		           //    	render: (h, params) => {
			          //     return h('div', [
			          //       h( 'Button',
			          //         {
			          //           props: {
			          //             type: 'primary',
			          //             icon: 'ios-pulse',
			          //             shape: 'circle',
			          //           },
			          //           on: {
			          //             click: () => {
			          //               this.intCharts(params.row.index)
			          //             }
			          //           }
			          //         },'图表'
			          //       ),
			          //     ])
			          //   }
		          	// },
		        ],
		        columns_process: [
		          	{
		              	title: '进程索引',
		              	key: 'index',
		              	sortable: true
		          	},
		          	{
		              	title: '进程名称',
		              	key: 'name',
		              	sortable: true
		          	},
		          	{
		              	title: '类型',
		              	key: 'type',
		              	sortable: true
		          	},
		          	{
		              	title: '路径',
		              	key: 'path',
		              	sortable: true
		          	},
		        ],
		        columns_soft: [
		          	{
		              	title: '名称',
		              	key: 'name',
		              	sortable: true
		          	},
		          	// {
		           //    	title: '安装日期',
		           //    	key: 'time',
		           //    	sortable: true
		          	// },
		        ],
        	}
        },
        methods: {
        	// 获取概况信息
        	getSurvey (id) {
	          getSurvey({id:this.$route.query.id}).then(res => {
	            if (res.data.code === 0) {
	               
	            } else {
	              this.$Message.error('设备连接失败')
	            }
	          })
	        },
	        // 获取设备基本信息
	        getDeviceDetails (id) {
	          getDeviceDetails(this.$route.query.id).then(res => {
	            if (res.data.code === 0) {
	               this.details = res.data.data
	               if(this.details.status!=1){
	               	this.pro_color = '#ff9900'
	               	this.pro_content = '设备离线'
	               }else{
	               	this.getSurvey()
	               }
	               this.get_timepro()
	            } else {
	              // this.$Message.error('设备连接失败')
	            }
	          })
	        },
	        // 可用性图表切换
	        change_use(){
	        	var history = this.history
	        	var historyb = this.historyb

	        	if(history==true){
	        		this.historyb=true
	        		this.history=false
	        	}else{
	        		this.historyb=false
	        		this.history=true
	        	}
	        },
	        // 刷新设备参数
	        redevice(){
	        	this.details = []
	        	this.getSurvey()
	        	this.getDeviceDetails()
	        	this.$Message.success('刷新成功')
	        },
	        // 刷新可用性
	        reusability(){
	        	this.get_timepro()
	        	this.$Message.success('刷新成功')
	        },
	        // 获取历史停用数据
	        getDeviceUsability (id) {
	          getDeviceUsability(this.$route.query.id).then(res => {
	            if (res.data.code === 0) {
	               this.pro_table = res.data.data
	            } else {
	              
	            }
	          })
	        },
	        // 可用性时间轴
	        get_timepro(){
	        	var date = new Date
				var h = Number(date.getHours());
	        	var now_pro = (100/25)*h
	        	this.time_pro = now_pro
	        	this.getDeviceUsability()
	        	if(this.details.status==1){
	               	var num = 100
	            }else{
	            	var num = 0
	            }
	        	let Chart = echarts.init(document.getElementById('use_chart'));
	        	let option = {
				    tooltip: {
				        formatter: '{a} <br/>{b} : {c}%'
				    },
				    toolbox: {
				        feature: {
				            restore: {},
				            saveAsImage: {}
				        }
				    },
				    series: [
				        {
				        	radius: "100%",
				            startAngle: 200,
				            endAngle: -20,
				            name: '可用性(%)',
				            type: 'gauge',
				            detail: {formatter: '{value}%'},
				            data: [{value: num}]
				        }
				    ]
				};
				Chart.setOption(option,true);
	        },
	        // (旧)获取设备网口信息
	        // getDeviceInterface (id) {
	        //   getDeviceInterface(this.$route.query.id).then(res => {
	        //     if (res.data.code === 0) {
	        //        this.details.status = res.data.status
	        //        this.interface_status = 1
	        //        this.interface_info = res.data.data
	        //        this.int_loading = false

	        //        var int_up = 0
	        //        var res = res.data.data
			      //  this.int_all = res.length
			      //  if(res){
			      //  	 for (var i = 0; i < res.length; i++) {
			      //  	 	if(res[i]['status']=='up'){
			      //  	 		int_up+=1
			      //  	 	}
			      //  	 }
			      //  }
			      //  this.int_up = int_up
	        //        this.$Message.success('获取成功')
	        //     } else {
	        //       // this.$Message.error('设备连接失败')
	        //     }
	        //   })
	        // },
	        // 获取网口信息
	        getInterface(code){
	        	return new Promise((resolve, reject) => {
	        		getDeviceInterface(this.$route.query.id,code).then(res => {
	        			resolve(res.data.data)
	        		})
        		});
	        },
	        // 获取进程/软件信息
	        getProcess(code){
	        	return new Promise((resolve, reject) => {
	        		getDeviceProcess(this.$route.query.id,code).then(res => {
	        			resolve(res.data.data)
	        		})
        		});
	        },
	        // 获取网口信息
	        async getDeviceInterfaces(){
	        	var that = this
	        	var num = this.details.interface
	        	var list = ['ifName', 'ifType', 'ifIndex', 'ifOperStatus']
	        	var result = []
	        	var name_arr = []
	        	var type = []
	        	var indexs = []
	        	var status = []

	        	for (var i = 0; i < list.length; i++) {
			    	var code = list[i]
			    	let res = await that.getInterface(code);
			    	var info = res
		            if(code=='ifName'){
		              	name_arr=info
		            }else if(code=='ifType'){
		              	type = info
		            }else if(code=='ifIndex'){
		              	indexs = info
		            }else if(code=='ifOperStatus'){
		              	status = info
		            }
			    }
			    for (var j = 0; j < num; j++) {
			    	var arr = {}
			    	if(name_arr[j]){
			    		arr['interface'] = name_arr[j]
			    	}else{
			    		arr['interface'] = ""
			    	}
			    	if(type[j]){
			    		arr['type'] = type[j]
			    	}else{
			    		arr['type'] = ""
			    	}
			    	if(indexs[j]){
			    		arr['index'] = indexs[j]
			    	}else{
			    		arr['index'] = ""
			    	}
			    	if(status[j]){
			    		arr['status'] = status[j]
			    	}else{
			    		arr['status'] = ""
			    	}
			    	result.push(arr)
			    }
			    that.interface_info = result
	        	if(result.length>0){
	               	var int_up = 0
	               	that.int_all = result.length
	               	if(result){
	               	 	for (var i = 0; i < result.length; i++) {
	               	 		if(result[i]['status']=='up'){
	               	 			int_up+=1
	               	 		}
	               	 	}
	               	}
	               	that.int_up = int_up
	        		saveDeviceInterface({id:this.$route.query.id,result: JSON.stringify(result)}).then(res => {
			            this.int_loading = false
			        })
	        	}else{
	        		this.int_loading = false
	        	}
	        },
	        // 获取设备网口信息状态
	        getDeviceInterfaceStatus (id) {
	          getDeviceInterfaceStatus({id:this.$route.query.id}).then(res => {
	            if (res.data.code === 0) {
	               this.is_interface = true
	               this.details.status = res.data.status
	               this.interface_status = res.data.data
	               // 无网口信息，重新拉取
	               if(this.interface_status==0){
	                 this.getDeviceInterfaces()
	               }else{
	               	 this.interface_info = res.data.result
	               	 var res = res.data.result
	               	 var int_up = 0
	               	 this.int_all = res.length
	               	 if(res){
	               	 	for (var i = 0; i < res.length; i++) {
	               	 		if(res[i]['status']=='up'){
	               	 			int_up+=1
	               	 		}
	               	 	}
	               	 }
	               	 this.int_up = int_up
	               	 this.int_loading = false
	               }
	            } else {
	              // this.$Message.error('设备连接失败')
	            }
	          })
	        },

	        // 重发现网口数据
	        findint(){
	        	this.int_up=0
	        	this.int_all=0
	        	this.int_loading = true
	        	this.getDeviceInterfaces()
	        },
	        // 重发现安装的软件
	        findint(){
	        	this.int_loading = true
	        	this.getDeviceSoftware()
	        },
	        // 网口图表
	        intCharts(id){
	        	console.log(id)
	        },
	        // 获取设备进程
	        async getDevicePro(){
	        	var that = this
	        	this.pro_loading = true
	        	var list = ['hrSWRunName', 'hrSWRunType', 'hrSWRunIndex', 'hrSWRunPath']
	        	var result = []
	        	var name_arr = []
	        	var type = []
	        	var indexs = []
	        	var path = []

	        	for (var i = 0; i < list.length; i++) {
			    	var code = list[i]
			    	let res = await that.getProcess(code);
			    	var info = res
		            if(code=='hrSWRunName'){
		              	name_arr=info
		            }else if(code=='hrSWRunType'){
		              	type = info
		            }else if(code=='hrSWRunIndex'){
		              	indexs = info
		            }else if(code=='hrSWRunPath'){
		              	path = info
		            }
			    }
			    for (var j = 0; j < name_arr.length; j++) {
			    	var arr = {}
			    	if(name_arr[j]){
			    		arr['name'] = name_arr[j]
			    	}else{
			    		arr['name'] = ""
			    	}
			    	if(type[j]){
			    		arr['type'] = type[j]
			    	}else{
			    		arr['type'] = ""
			    	}
			    	if(indexs[j]){
			    		arr['index'] = indexs[j]
			    	}else{
			    		arr['index'] = ""
			    	}
			    	if(path[j]){
			    		arr['path'] = path[j]
			    	}else{
			    		arr['path'] = ""
			    	}
			    	result.push(arr)
			    }
			    that.process_info = result
			    that.process_num = result.length
	        	this.pro_loading = false
	        	this.is_process = true
	        },
	        // 获取设备安装的软件
	        async getDeviceSoftware(){
	        	var that = this
	        	this.soft_loading = true
	        	var num = this.details.interface
	        	var list = ['hrSWInstalledName']
	        	var result = []
	        	var name_arr = []
	        	var time = []


	        	for (var i = 0; i < list.length; i++) {
			    	var code = list[i]
			    	let res = await that.getProcess(code);
			    	var info = res
		            if(code=='hrSWInstalledName'){
		              	name_arr=info
		            }
			    }
			    for (var j = 0; j < name_arr.length; j++) {
			    	var arr = {}
			    	if(name_arr[j]){
			    		arr['name'] = name_arr[j]
			    	}else{
			    		arr['name'] = ""
			    	}
			    	
			    	result.push(arr)
			    }
			    that.soft_info = result
			    this.soft_num = result.length
	        	this.soft_loading = false
	        	this.is_soft = true
	        	saveDeviceSoft({id:this.$route.query.id,result: JSON.stringify(result)}).then(res => {
		            if (res.data.code === 0) {
		               	this.soft_loading = false
		            } else {
		            	this.soft_loading = false
		            }
		        })
	        },
	        // 获取设备软件信息状态
	        getDeviceSoftStatus (id) {
	          getDeviceSoftStatus({id:this.$route.query.id}).then(res => {
	            if (res.data.code === 0) {
	               this.is_soft = true
	               this.details.status = res.data.status
	               this.soft_status = res.data.data
	               // 无网口信息，重新拉取
	               if(this.soft_status==0){
	                 this.getDeviceSoftware()
	               }else{
	               	 this.soft_info = res.data.result
	               	 var result = res.data.result
	               	 this.soft_num = result.length
	               	 this.soft_loading = false
	               }
	            } else {
	              // this.$Message.error('设备连接失败')
	            }
	          })
	        },
	        // 标签切换事件
        	changeTabs(name){
        		if(name=='interface'){
        			if(this.is_interface == false && this.details.status==1){
        				this.getDeviceInterfaceStatus()
        			}else{
        				this.int_loading=false
				        this.pro_loading=false
				        this.soft_loading=false
        			}
        		}else if(name=='process'){
        			if(this.is_process == false && this.details.status==1){
        				this.getDevicePro()
        			}else{
        				this.int_loading=false
				        this.pro_loading=false
				        this.soft_loading=false
        			}
        		}else if(name=='software'){
        			if(this.is_soft == false && this.details.status==1){
        				this.getDeviceSoftStatus()
        			}else{
        				this.int_loading=false
				        this.pro_loading=false
				        this.soft_loading=false
        			}
        		}
        	}
        },
        mounted() {
		    // this.getSurvey()
		    this.getDeviceDetails()
		}
    }
</script>
<style lang="less" scoped>
  .search-con {
    padding: 10px 0;
    .search {
      &-col {
        display: inline-block;
        width: 200px;
      }
      &-input {
        display: inline-block;
        width: 200px;
        margin-left: 2px;
      }
      &-btn {
        margin-left: 2px;
      }
    }
  }
</style>