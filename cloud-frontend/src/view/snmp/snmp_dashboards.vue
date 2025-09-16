<style>
.grid_border{
  border:3px solid #8080805c;
  border-radius: 8px 8px 8px 8px;
}
.table table{
  width: 100% !important;
  height: 100% !important;
}
.c_title{
  margin: 5px 0px 5px 5px;
  font-size: 18px;
}
.y-title{
  font-size: 18px;
  color:#516b91;
  font-weight:bold;
}
.tab{
  font-family: Consolas,Menlo,Courier,monospace;
  font-size: 12px;
  border-collapse: collapse;
  border-spacing: 0;
  empty-cells: show;
  border: 1px solid #e9e9e9;
  width: 90%;
  margin:0 auto;
  margin-bottom: 24px;
}
.tab td{
  border: 1px solid #e9e9e9;
  padding: 8px 16px;
  text-align: left;
}

.tab th{
  background: #f7f7f7;
  white-space: nowrap;
  color: #5c6b77;
  font-weight: 600;

  border: 1px solid #e9e9e9;
  padding: 8px 16px;
  text-align: left;
}
</style>
<template>
  <Card>
    <p slot="title" style="height: 100%;">
        <span style="color:#000"><Icon type="md-speedometer" size="25"></Icon></span>
        <span style="font-weight: 600;font-size: 25px;margin-left: 10px;color: #4e4c4c;">{{name}}</span>
        <Poptip trigger="hover"  content="采集的信息最长保存90天" placement="bottom">
          <Icon type="ios-alert" color="#2d8cf0" size="27" style="margin-left: 5px"/>
        </Poptip>
    </p>
    <a href="#" slot="extra">
        <div v-if="is_setting==false">
          <Button type="info" style="margin-right: 2px" shape="circle" icon="ios-construct" @click="update">编辑看板</Button>
        </div>
        <div v-else>
          <Button shape="circle" style="margin-right: 3px" icon="md-settings" title="设置" @click="setting">设置</Button>
          <Button type="warning" style="margin-right: 3px" shape="circle" icon="md-add" @click="add_alarm">添加告警构件</Button>
          <Button type="success" style="margin-right: 3px" shape="circle" icon="ios-disc" @click="add_interface">添加网口构件</Button>
          <Button type="info" style="margin-right: 3px" shape="circle" icon="md-add" @click="add">添加构件</Button>
          <Button type="primary" style="margin-right: 3px" shape="circle" icon="md-cog" @click="save">保存设置</Button>
          <Button shape="circle" @click="cancel">取消</Button>
        </div>
    </a>
    <div v-if='layout.length>0'>
      <grid-layout
          :layout.sync="layout"
          :col-num="6"
          :autoSize="true" 
          :row-height="340"
          :is-draggable="true"
          :is-resizable="true"
          :is-mirrored="false"
          :vertical-compact="true"
          :margin="[10, 10]"
          :use-css-transforms="true"
          @layout-updated="layoutUpdatedEvent"
          @layout-ready="layoutReadyEvent"
        >
          <grid-item v-for="item in layout"
                     :x="item.x"
                     :y="item.y"
                     :w="item.w"
                     :h="item.h"
                     :i="item.i"
                     :key="item.i" @moved="movedEvent" @resized="resizedEvent" class="ivu-card ivu-card-bordered" style="border: 1px solid #ddd;">
                <Row class="ivu-card-head">
                  <Col :xs="12" :sm="12" :md="12" :lg="12"><h4 class="y-title">{{item.name}}
                    <span v-if="item.type==5">
                      <span style="color: #252525;font-weight: 500">( </span>
                      <span style="color: #ff0000;font-weight: 500">{{item.up}}</span>
                      <span style="color: #252525;font-weight: 500"> / {{item.all}})</span>
                    </span>
                    <Poptip placement="right" trigger="hover" v-if="item.type==5"  content="接收、发送流量计算采集间隔30s，请耐心等待数据加载">
                      <Icon type="md-help-circle" color="#2d8cf0" />
                    </Poptip></h4></Col>
                  <Col :xs="12" :sm="12" :md="12" :lg="12" >
                    <div style="margin-right: 2px;text-align: right;font-size: 23px;">
                      <a href="javascript:void(0);" v-if="item.type!=5" title="历史记录" class="btn-widget-delete btn" @click="history(item.i,item.type)"><Icon type="ios-calendar"/></a>
                      <a href="javascript:void(0);" title="删除" class="btn-widget-delete btn" @click="del_dash(item.i)"><Icon type="md-trash"/></a>
                      <a href="javascript:void(0);" v-if="item.type!=5" title="编辑" class="btn-widget-edit btn" @click="up_dash(item.i,item.type)"><Icon type="md-settings"/></a>
                    </div>
                  </Col>
                </Row>
                <div class="ivu-card-body">
                  <div v-if="item.type==2">
                    <!-- 表格类型 -->
                    <Table
                    class="table"
                    size="small"
                    ref="selection"
                    border
                    :max-height="255"
                    :columns="item.header"
                    :loading="item.loading"
                    :data="item.arr_info"
                     ></Table>
                  </div>
                  <div v-if="item.type==3">
                    <!-- 列表类型 -->
                    <div class="ivu-list ivu-list-small ivu-list-horizontal ivu-list-split">
                      <Table
                        class="table"
                        size="small"
                        ref="selection"
                        border
                        :max-height="255"
                        :loading="item.loading"
                        :columns="item.l_header"
                        :data="item.arr_info"
                      >
                      </Table>
                    </div>
                  </div>
                  <div v-if="item.type==1">
                    <div :id="item.ids" :style="{width: '100%', height: '250px'}"></div>
                  </div>
                  <div v-if="item.type==4">
                    <!-- 告警类型 -->
                    <Table
                    class="table"
                    size="small"
                    ref="selection"
                    border
                    :max-height="255"
                    :columns="item.header"
                    :loading="item.loading"
                    :data="item.arr_info"
                     ></Table>
                  </div>
                  <div v-if="item.type==5">
                    <!-- 网口类型 -->
                    <Table
                    class="table"
                    size="small"
                    ref="selection"
                    border
                    :max-height="255"
                    :columns="item.header"
                    :loading="item.loading"
                    :data="item.arr_info"
                     ></Table>
                  </div>
                </div>
          </grid-item>
      </grid-layout>
    </div>
    <div v-else style="text-align:center;">
     <img :src="src" alt="暂无数据，请添加构件" style="height: 400px">
    </div>
    <!-- 设置基本属性 -->
    <Modal v-model="setting_attr"  title="看板属性" :loading=true :footer-hide=true width="540" :mask-closable=false>
      <Form ref="formAttr" :model="formAttr" :rules="ruleAttr" :label-width="85">
        <FormItem label="面板名称" prop="name">
          <Input v-model="formAttr.name" :maxlength="20" placeholder='请输入面板名称'></Input>
        </FormItem>
        <FormItem label="描述" prop="describe">
          <Input v-model="formAttr.describe" type="textarea" :autosize="{minRows: 2,maxRows: 10}" :maxlength="300" placeholder="简单描述下吧"></Input>
        </FormItem>
        <FormItem>
          <Button type="primary" @click="attrSubmit('formAttr')">提交</Button>
          <Button @click="attrReset('formAttr')" style="margin-left: 8px">重置</Button>
        </FormItem>
      </Form>
    </Modal>
    <!-- 添加/修改构件 -->
    <Modal v-model="add_component" :loading=true width="540"  :mask-closable=false :footer-hide=true @on-cancel="cancle_com('formComponent')">
      <p slot="header">
        <span>{{title}}</span>
        <Poptip trigger="hover"  content="① 图形以及列表类型仅支持单个设备；② 图形以及表格类型仅支持GET请求类型的模板；③ 表格、列表类型支持多模板">
          <Icon type="md-help-circle" color="#2d8cf0" />
        </Poptip>
      </p>
      
      <Form ref="formComponent" :model="formComponent" :rules="ruleComponent" :label-width="85">
        <FormItem label="名称" prop="name">
          <Input v-model="formComponent.name" :maxlength="20" placeholder='请输入名称'></Input>
        </FormItem>
        <FormItem label="类型" prop="type">
          <Select v-model="formComponent.type" placeholder="请选择类型" @on-change="typeChange">
            <Option value="1">图形</Option>
            <Option value="2">表格</Option>
            <Option value="3">列表</Option>
          </Select>
        </FormItem>
        <FormItem label="设备" prop="device_id">
          <Select v-model="formComponent.device_id" :multiple="is_more" placeholder="请选择设备" filterable clearable>
            <Option v-for="item in device_list" :value="item.id" :key="item.id" >{{ item.name }}</Option>
          </Select>
        </FormItem>
        <FormItem label="模板" prop="template_id">
          <Select v-model="formComponent.template_id" :multiple="is_more_temp" placeholder="请选择模板" filterable clearable>
            <Option v-for="item in template_list" :value="item.id" :key="item.id" >{{ item.name }}</Option>
          </Select>
        </FormItem>

        <FormItem label="间隔(秒)" prop="interval" v-if="formComponent.type==1">
          <InputNumber  v-model="formComponent.interval" :min="5" :max="30" placeholder='请输入采集间隔'></InputNumber >
          <Poptip trigger="hover"  content="动态采集间隔，最小5s最大30s">
            <Icon type="md-help-circle" color="#2d8cf0" />
          </Poptip>
        </FormItem>

        <FormItem>
          <Button type="primary" @click="submit_com(updates)">提交</Button>
          <Button @click="cancle_com('formComponent')" style="margin-left: 8px">取消</Button>
        </FormItem>
      </Form>
    </Modal>
    <!-- 删除提示框 -->
    <Modal v-model="show_delete_dash" width="360">
        <p slot="header" style="color:#f60;text-align:center">
            <Icon type="ios-information-circle"></Icon>
            <span>删除确认</span>
        </p>
        <div style="text-align:center">
            <p>确定删除该构件?</p>
        </div>
        <div slot="footer">
            <Button type="error" size="large" long @click="del">删除</Button>
        </div>
    </Modal>
    <!-- 添加告警构件 -->
    <Modal v-model="add_alarm_com" :loading=true width="540"  :mask-closable=false :footer-hide=true @on-cancel="cancle_alarm('formAlarm')">
      <p slot="header">
        <span>告警构件</span>
      </p>
      <Form ref="formAlarm" :model="formAlarm" :rules="ruleAlarm" :label-width="85">
        <FormItem label="名称" prop="name">
          <Input v-model="formAlarm.name" :maxlength="20" placeholder='请输入名称'></Input>
        </FormItem>
        <FormItem label="设备" prop="device_id">
          <Select v-model="formAlarm.device_id" :multiple="true" placeholder="请选择设备" filterable clearable>
            <Option v-for="item in device_list" :value="item.id" :key="item.id" >{{ item.name }}</Option>
          </Select>
        </FormItem>
        <FormItem>
          <Button type="primary" @click="submit_alarm(up_alarm)">提交</Button>
          <Button @click="cancle_alarm('formAlarm')" style="margin-left: 8px">取消</Button>
        </FormItem>
      </Form>
    </Modal>
    <!-- 添加网口构件 -->
    <Modal v-model="interface_com" :loading=true width="540"  :mask-closable=false :footer-hide=true @on-cancel="cancle_interface('formInterface')">
      <p slot="header">
        <span>网口构件</span>
      </p>
      <Form ref="formInterface" :model="formInterface" :rules="ruleInterface" :label-width="85">
        <FormItem label="名称" prop="name">
          <Input v-model="formInterface.name" :maxlength="20" placeholder='请输入名称'></Input>
        </FormItem>
        <FormItem label="设备" prop="device_id">
          <Select v-model="formInterface.device_id" placeholder="请选择设备" filterable clearable>
            <Option v-for="item in device_list" :value="item.id" :key="item.id" >{{ item.name }}</Option>
          </Select>
        </FormItem>
        <FormItem>
          <Button type="primary" @click="submit_interface(up_interface)">提交</Button>
          <Button @click="cancle_interface('formInterface')" style="margin-left: 8px">取消</Button>
        </FormItem>
      </Form>
    </Modal>
    <!-- 历史记录筛选时间 -->
    <Modal v-model="time_com" :loading=true width="440"  :mask-closable=false :footer-hide=true @on-cancel="cancle_time('formHistory')">
      <p slot="header">
        <span>筛选时段</span>
      </p>
      <Form ref="formHistory" :model="formHistory" :label-width="85">
        <FormItem label="时段" prop="time">
          <div v-if="h_type == 1">
            <DatePicker type="datetimerange" v-model="formHistory.time" format="yyyy-MM-dd HH:mm" placeholder="默认展示实时数据" style="width: 280px"></DatePicker>
          </div>
          <div v-else>
            <DatePicker type="date" v-model="formHistory.time" placeholder="默认展示实时数据" style="width: 280px"></DatePicker>
          </div>
        </FormItem>
        <FormItem>
          <Button type="primary" @click="submit_time">提交</Button>
          <Button @click="cancle_time('formHistory')" style="margin-left: 8px">取消</Button>
        </FormItem>
      </Form>
    </Modal>
    <!-- 网口口流量图表 间隔4s-->
    <Drawer :title="interface_names" @on-close="close_flow()" :closable="true"  :mask-closable="false" v-model="interface_charts" width="600">
      <Row>
        <Col span="24">
          <Card>
            <span class="y-title">网口流量</span>
            <Row>
              <Col span="24">
                <div :style="{width: '100%', height: '300px'}" id="interface_flow"></div>
              </Col>
              <Col span="24">
                <table class="tab">
                  <thead>
                    <tr>
                      <th></th>
                      <th>最小</th>
                      <th>最大</th>
                      <th>平均</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td><span style="color:#00c6e4">接收流量</span></td>
                      <td>{{in_min}}M</td>
                      <td>{{in_max}}M</td>
                      <td>{{in_avg}}M</td>
                    </tr>
                    <tr>
                      <td><span style="color:#faa43a">发送流量</span></td>
                      <td>{{ou_min}}M</td>
                      <td>{{ou_max}}M</td>
                      <td>{{ou_avg}}M</td>
                    </tr>
                  </tbody>
                </table>
              </Col>
              <Col span="24" style="margin-top: 20px">
                <span class="y-title">传输字节</span>
                <Row>
                  <Col span="24">
                    <div :style="{width: '100%', height: '300px'}" id="interface_byte"></div>
                  </Col>
                  <Col span="24" style="margin-top: 10px">
                    <table class="tab">
                      <thead>
                        <tr>
                          <th></th>
                          <th>最小</th>
                          <th>最大</th>
                          <th>平均</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr>
                          <td><span style="color:#00c6e4">总字节数</span></td>
                          <td>{{alB_min}}M</td>
                          <td>{{alB_max}}M</td>
                          <td>{{alB_avg}}M</td>
                        </tr>
                        <tr>
                          <td><span style="color:#faa43a">接收字节</span></td>
                          <td>{{ouB_min}}M</td>
                          <td>{{ouB_max}}M</td>
                          <td>{{ouB_avg}}M</td>
                        </tr>
                        <tr>
                          <td><span style="color:#faa43a">发送字节</span></td>
                          <td>{{ouB_min}}M</td>
                          <td>{{ouB_max}}M</td>
                          <td>{{ouB_avg}}M</td>
                        </tr>
                      </tbody>
                    </table>
                  </Col>
                </Row>
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
    </Drawer>
  </Card>
</template>
<script>
  import { getKanban,operationDashboard,getDeviceList,getTempList,getTableChart,getTableHeader,getListChart,getLineChart,webSocketUrl,getDashboardsInfo,saveDashboards,getAlaemChart,getHistoryChart,saveDashDev,getDeviceInterface,wbUrlFlow,wbUrlByte } from '@/api/cmdb2/snmp.js'
  import VueGridLayout from 'vue-grid-layout';
  import none404 from '@/assets/images/none.png'
  import VueWebsocket from 'vue-websocket'
  export default {
    components: {
      GridLayout: VueGridLayout.GridLayout,
      GridItem: VueGridLayout.GridItem,
    },
    data () {
      const isDevice = (rule, value, callback) => {
        if (this.formComponent.type!="2") {
          if(value === ''){
            callback(new Error('请选择设备'))
          }else {
            callback()
          }
        }else {
          if(value.length<=0){
            callback(new Error('请选择设备'))
          }else {
            callback()
          }
        }
      }
      const isTemp = (rule, value, callback) => {
        if (this.formComponent.type!="2") {
          if(value === ''){
            callback(new Error('请选择模板'))
          }else {
            callback()
          }
        }else {
          if(value.length<=0){
            callback(new Error('请选择模板'))
          }else {
            if(value.length>5){
              callback(new Error('最多可选5个模板'))
            }else{
              callback()
            }
          }
        }
      }
      return {
        inB_all_num:0,
        alB_all_num:0,
        ouB_all_num:0,
        inB_all:[],
        ouB_all:[],
        alB_all:[],
        alB_min:0,
        alB_max:0,
        alB_avg:0,
        ouB_min:0,
        ouB_max:0,
        ouB_avg:0,
        ouB_min:0,
        ouB_max:0,
        ouB_avg:0,
        in_all:[],
        in_all_num:0,
        ou_all:[],
        ou_all_num:0,
        in_min:0,
        in_max:0,
        in_avg:0,
        ou_min:0,
        ou_max:0,
        ou_avg:0,
        flow_option:[],
        interface_charts:false,
        interface_names:'',
        interface_com:false,
        up_interface:false,
        w_res:'',
        g_res:'',
        h_type:"",
        time_com:false,
        time_value:'',
        formHistory:{
          time:''
        },
        alarm_idss:"",
        interface_idss:"",
        add_alarm_com:false,
        up_alarm:false,
        is_more_temp:false,
        websock:[],
        in_websock:[],
        timer:"",
        idss:"",
        updates:0,
        save_num:0,
        title:"添加构件",
        show_delete_dash:false,
        // 添加构件状态，false无占用，true已占用
        is_layout:false,
        del_id:"",
        // 拖拽布局
        layout:[],
        layoutMap: [],
        layoutColNum:6,
        is_setting:false,
        is_more:false,
        add_component:false,
        src: none404,
        device_list:[],
        template_list:[],
        kanban_data:1,
        name:"看板大盘",
        setting_attr:false,
        formAttr: {
          name: '',
          describe: '',
        },
        formInterface:{
          name: '',
          type: '5',
          device_id: '',
        },
        ruleInterface: {
          name: [{ required: true, message: "名称不能为空", trigger: "blur"}],
          device_id: [{ type:"number",required: true, message: "请选择设备", trigger: "change"}],
        },
        ruleAttr: {
          name: [{ required: true, message: "名称不能为空", trigger: "blur"}],
          describe: [{ required: true, message: "描述信息不可为空", trigger: "blur"}],
        },
        formAlarm: {
          name: '',
          type: '4',
          device_id: '',
        },
        ruleAlarm: {
          name: [{ required: true, message: "名称不能为空", trigger: "blur"}],
          device_id: [{ type:"array",required: true, message: "请选择设备", trigger: "change"}],
        },
        formComponent:{
          name:'',
          type:'1',
          device_id:'',
          template_id:'',
          interval:5,
        },
        ruleComponent: {
          name: [{ required: true, message: "名称不能为空", trigger: "blur"}],
          type: [{ required: true, message: "请选择类型", trigger: "change"}],
          device_id: [{ validator: isDevice, trigger: 'change' }],
          // device_id: [{ type:"number",required: true, message: "请选择设备", trigger: "change"}],
          // template_id: [{ type:"number",required: true, message: "请选择模板", trigger: "change"}],
          template_id: [{ validator: isTemp, trigger: 'change'}],
        },
        alarm_header:[
          {
            title: '设备名',
            key: 'dev_name',
            sortable: true,
          },
          {
            title: '模板名',
            key: 'tem_name',
            sortable: true,
          },
          {
            title: '告警级别',
            sortable: true,
            key: 'status',
            filters: [
                {
                    label: '一般',
                    value: 1
                },
                {
                    label: '严重',
                    value: 2
                },
                {
                    label: '危险',
                    value: 3
                }
            ],
            filterMultiple: true,
            filterMethod (value, row) {
                if (value === 1) {
                    return row.status == "1";
                } else if (value === 2) {
                    return row.status == "2";
                }else{
                    return row.status == "3";
                }
            },
            render: (h, params) => {
              const row = params.row;
              const color = row.status === 1 ? '#EEA456' : row.status === 2 ? '#DCD360' : '#EE5656';
              const text = row.status === 1 ? '一般' : row.status === 2 ? '严重' : '危险';
              return h('Tag', {
                  props: {
                      type: 'dot',
                      color: color
                  }
              }, text);
            }
          },
          {
            title: '此刻值',
            key: 'data'
          },
          {
            title: '描述',
            key: 'describe'
          },
          {
            title: '告警时间',
            sortable: true,
            key: 'createtime'
          },
        ],
        interface_header: [
          {
            title: '状态',
            key: 'status',
            sortable: true,
            align: 'center',
            render: (h, params) => {
            let state = params.row.status;
            if (state === 'up') {
              return h("div", [
                h("Tag", { props: { color: "success" } }, state)
              ]);
            } else if (state === 'down') {
              return h("div", [
                h("Tag", { props: { color: "error" } }, state)
              ]);
            } else {
              return h("div", [
                h("Tag", { props: { color: "warning" } }, state)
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
            title: '速率(bps)',
            key: 'speed',
            sortable: true
          },
          {
            title: '类型',
            key: 'type',
            sortable: true
          },
          {
            title: '接收流量(Mbits)/s',
            key: 'inOc_info',
            sortable: true
          },
          {
            title: '发送流量(Mbits)/s',
            key: 'ouOc_info',
            sortable: true
          },
          {
            title: '操作',
            key: 'handle',
            align: 'center',
            render: (h, params) => {
              return h('div', [
                h( 'Button',
                  {
                    props: {
                      type: 'primary',
                      icon: 'ios-pulse',
                      shape: 'circle',
                    },
                    on: {
                      click: () => {
                        this.intCharts(params.row.device_id,params.row.index,params.row.interface)
                      }
                    }
                  },'图表'
                ),
              ])
            }
          },
        ],
        h_id:"",
      }
    },
    methods: {
      // 获取看板数据
      getDashboardsInfo(){
        getDashboardsInfo(this.$route.query.id).then(res => {
          if (res.data.code === 0) {
            var result = res.data.data
            var r = []
            if (result.length>0){
              for (var i = 0; i < result.length; i++) {
                r.push(jQuery.parseJSON(result[i]))
              }
            }
            var that = this
            this.layout = r
            var layout = this.layout
            // 根据layout触发获取并渲染图表
            if(layout.length>0){
              for (var a = 0; a < layout.length; a++) {
                var result = layout[a]
                var name = result.name
                var device_id = result.dev
                var template_id = result.temp
                var interval = result.interval
                var ids = result.ids
                if(result.type==1){
                  that.lineChartInfo(name,device_id,template_id,interval,1,ids)
                }else if(result.type==2){
                  that.tableChartInfo(name,device_id,template_id,interval,1,ids)
                }else if(result.type==3){
                  that.listChartInfo(name,device_id,template_id,interval,1,ids)
                }else if(result.type==4){
                  that.alarmChartInfo(name,device_id,1,ids)
                }else if(result.type==5){
                  that.interfaceChartInfo(name,device_id,1,ids)
                }
              }
            }
          } else {
            this.$Message.error('暂无数据')
          }
        })
      },
      // 获取看板列表
      getKanban () {
        getKanban(this.$route.query.id).then(res => {
          if (res.data.code === 0) {
            this.name = res.data.name
            this.formAttr.name = res.data.name
            this.formAttr.describe = res.data.describe
            this.kanban_data = res.data.data
            this.save_num = res.data.data
          } else {
            this.$Message.error('暂无数据')
          }
        })
      },
      // 获取设备列表
      getDeviceList () {
        getDeviceList().then(res => {
          if (res.data.code === 0) {
            this.device_list = res.data.data
          } else {
            this.$Message.error('暂无数据')
          }
        })
      },
      // 获取模板列表
      getTempList () {
        getTempList().then(res => {
          if (res.data.code === 0) {
            // this.template_list = res.data.data
            var template_list = res.data.data
            var g_res = []
            var w_res = []
            if(template_list.length>0){
              for (var i = 0; i < template_list.length; i++) {
                if(template_list[i]['request_type']=='GET'){
                  g_res.push(template_list[i])
                }
              }
              for (var i = 0; i < template_list.length; i++) {
                if(template_list[i]['request_type']=='WALK'){
                  w_res.push(template_list[i])
                }
              }
            }
            this.g_res = g_res
            this.w_res = w_res
            this.template_list = g_res
          } else {
            this.$Message.error('暂无数据')
          }
        })
      },
      // 编辑按钮
      update(){
        this.is_setting=true
      },
      // 取消编辑
      cancel(){
        this.is_setting=false
      },
      // 设置
      setting(){
        this.setting_attr = true
      },
      // 基本属性设置
      attrSubmit(){
        var that = this
        that.$refs.formAttr.validate(valid => {
          if (valid) {
            const dataInfo = {
              id:that.$route.query.id,
              name: that.formAttr.name,
              describe: that.formAttr.describe
            }
            operationDashboard(dataInfo,'put').then(res => {
              if (res.data.code === 0) {
                that.$Message.success('设置成功')
                that.name = dataInfo.name
                that.formAttr.name = dataInfo.name
                that.formAttr.describe = dataInfo.describe
                that.setting_attr = false
              }else{
                that.$Message.warning(res.data.msg)
                that.setting_attr = false
              }
            })
          }
        })
      },
      // 重置基本属性
      attrReset(name) {
        this.$refs[name].resetFields();
      },
      // 添加构件
      add(){
        this.titles = "添加构件"
        this.add_component = true
        this.updates = 0
        this.idss = ""
      },
      // 构件-选择类型
      typeChange(e){
        var template_list = this.template_list
        if(e==1){
          this.template_list = this.g_res
          this.is_more=false
          this.is_more_temp=false
        }else if(e==2){
          this.template_list = this.g_res
          this.is_more=true
          this.is_more_temp=true
        }else if(e==3){
          this.template_list = this.w_res
          this.is_more=false
          this.is_more_temp=true
        }
      },
      // 遍历获取
      tablechart(device_id,template_id){
        return new Promise((resolve, reject) => {
          getTableChart(device_id,template_id).then(res => {
            resolve(res.data.data)
          })
        })
      },
      // 遍历获取
      listchart(device_id,template_id){
        return new Promise((resolve, reject) => {
          getListChart(device_id,template_id).then(res => {
            resolve(res.data.data)
          })
        })
      },
      // 遍历获取
      alarmchart(device_id){
        return new Promise((resolve, reject) => {
          getAlaemChart(device_id).then(res => {
            resolve(res.data.data)
          })
        })
      },
      // 获取网口信息
      getInterface(device_id,code){
        return new Promise((resolve, reject) => {
          getDeviceInterface(device_id,code).then(res => {
            resolve(res.data.data)
          })
        });
      },
      // 遍历获取
      linechart(device_id,template_id){
        return new Promise((resolve, reject) => {
          getLineChart(device_id,template_id).then(res => {
            resolve(res.data.data)
          })
        })
      },
      // 获取表头
      table_header(template_id){
        return new Promise((resolve, reject) => {
          getTableHeader(JSON.stringify(template_id)).then(res => {
            var header = res.data.data
            var arr = [{title: '设备名',key: 'name',align: 'center',sortable: true}]
            if(header.length>0){
              for (var i = 0; i < header.length; i++) {
                header[i]['sortable'] = true
                arr.push(header[i])
              }
            }
            resolve(arr)
          })
        })
      },
      // 获取列表头
      list_header(template_id){
        return new Promise((resolve, reject) => {
          getTableHeader(JSON.stringify(template_id)).then(res => {
            var header = res.data.data
            var arr = []
            if(header.length>0){
              for (var i = 0; i < header.length; i++) {
                header[i]['sortable'] = true
                arr.push(header[i])
              }
            }
            resolve(arr)
          })
        })
      },
      // 列表头
      list_header2(device_id){
        var device_list = this.device_list
        var name = ""
        if(device_list.length>0){
          for (var a = 0; a < device_list.length; a++) {
            if(device_list[a]['id']==device_id){
              name = device_list[a]['name']
            }
          }
        }
        return name
      },
      // 异步加载图形数据
      async line_async(device_id,template_id,ids,interval,is_up,idss){
        var that = this
        that.is_layout = true
        var layout = that.layout
        try{
          that.is_layout = false
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a]['ids']==ids){
                var index_id = 'd_'+device_id+'_t_'+template_id+'_i_'+interval
                setTimeout(() => {
                  that.charts(ids)
                },500)
                var res = that.websocket(index_id,ids,interval,is_up,idss);
              }
            }
          }
        }catch(err){
          that.is_layout = false
        }
      },
      // 时间戳转时间
      formatDateTime(inputTime) {
        var date = new Date(inputTime);
        var y = date.getFullYear();
        var m = date.getMonth() + 1;
        m = m < 10 ? ('0' + m) : m;
        var d = date.getDate();
        d = d < 10 ? ('0' + d) : d;
        var h = date.getHours();
        h = h < 10 ? ('0' + h) : h;
        var minute = date.getMinutes();
        var second = date.getSeconds();
        minute = minute < 10 ? ('0' + minute) : minute;
        second = second < 10 ? ('0' + second) : second;
        return h + ':' + minute + ':' + second;
      },
      // 图表
      // id,单位，x坐标，数值
      charts(ids,unit="",x=[],info=[]){
        let chart = echarts.init(document.getElementById(ids));
        // 设置图表的参数
        let option = {
            tooltip: {
                trigger: 'axis',
                axisPointer: {
                    type: 'cross',
                    label: {
                        backgroundColor: '#6a7985'
                    }
                }
            },
            toolbox: {
                feature: {
                    saveAsImage: {}
                }
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
                containLabel: true
            },
            xAxis: [
                {
                    type: 'category',
                    boundaryGap: false,
                    data: x
                }
            ],
            yAxis: [
                {
                    type: 'value'
                }
            ],
            series: [
                {
                    name: '总量 '+unit,
                    type: 'line',
                    stack: '总量',
                    areaStyle: {},
                    data: info
                },
                
            ]
        };
        chart.setOption(option,true);
        chart.resize()
        var layout = this.layout
        if(layout.length>0){
          for (var a = 0; a < layout.length; a++) {
            if(layout[a].ids==ids){
              layout[a].arr_info = option
            }
          }
        }
      },
      // 异步加载告警图表数据
      async alarm_async(device_id,ids,is_up,idss){
        var that = this
        that.is_layout = true
        var layout = that.layout
        try{
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a]['ids']==ids){
                that.layout[a]['loading'] = false
                let res = await that.alarmchart(device_id);
                if(res.length>0){
                  var arr = []
                  for (var k = 0; k < res.length; k++) {
                    if(is_up==0){
                      that.layout[a]['arr_info'].push(res[k])
                    }
                    arr.push(res[k])
                  }
                  if(is_up==1){
                    that.layout[a]['arr_info'] = arr
                  }
                }else{
                  that.layout[a]['arr_info'] = []
                }
              }
            }
          }
          that.is_layout = false
        }catch(err){
          that.is_layout = false
        }
      },
      // 接口进出流量计算,间隔30s
      countInterface(device_id,ids,num){
        var that = this
        var layout = that.layout
        if(layout.length>0){
          for (var a = 0; a < layout.length; a++) {
            if(layout[a]['ids']==ids){
              var index = a
              setTimeout(function(){
                getDeviceInterface(device_id,'ifInOctets').then(res => {
                  var result = []
                  var inOc_1 = res.data.data
                  for (var j = 0; j < num; j++) {
                    var inOc = layout[index]['arr_info'][j]['inOc']
                    var maxValue   = 4294967295
                    if(inOc[j]){
                      var current    = Number(inOc_1[j])
                      var previous   = Number(inOc)
                      if(current<previous){
                        current = maxValue + current
                      }
                      var inOc_info = ((current-previous)*8/30/1024/1024).toFixed(2)
                    }else{
                      var inOc_info = '0.0'
                    }
                    that.layout[index]['arr_info'][j]['inOc_info'] = inOc_info
                  }
                })
                getDeviceInterface(device_id,'ifOutOctets').then(res => {
                  var result = []
                  var ouOc_1 = res.data.data
                  for (var j = 0; j < num; j++) {
                    var ouOc = layout[index]['arr_info'][j]['ouOc']
                    var maxValue   = 4294967295
                    if(ouOc[j]){
                      var current    = Number(ouOc_1[j])
                      var previous   = Number(ouOc)
                      if(current<previous){
                        current = maxValue + current
                      }
                      var ouOc_info = ((current-previous)*8/30/1024/1024).toFixed(2)
                    }else{
                      var ouOc_info = '0.0'
                    }
                    that.layout[index]['arr_info'][j]['ouOc_info'] = ouOc_info
                  }
                })
              },30000);
            }
          }
        }
      },
      // 异步加载网口图表数据
      async interface_async(device_id,ids,is_up,idss){
        var that = this
        that.is_layout = true
        var layout = that.layout
        try{
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a]['ids']==ids){
                // 接口名，接口类型，接口索引，接口状态，速率(bps), 接口描述, 接口流量(Kbps),发送流量(Kbps)
                var list = ['ifName', 'ifType', 'ifIndex', 'ifOperStatus', 'ifSpeed', 'ifInOctets', 'ifOutOctets']
                var result = []
                var name_arr = []
                var type = []
                var indexs = []
                var status = []
                var inOc = []
                var ouOc = []
                var speed = []
                var inOc_1 = []//一秒后的数据
                var ouOc_1 = []//一秒后的数据
                for (var i = 0; i < list.length; i++) {
                  var code = list[i]
                  let res = await that.getInterface(device_id,code);
                  var info = res
                  if(code=='ifName'){
                    name_arr=info
                  }else if(code=='ifType'){
                    type = info
                  }else if(code=='ifIndex'){
                    indexs = info
                  }else if(code=='ifOperStatus'){
                    status = info
                  }else if(code=='ifSpeed'){
                    speed = info
                  }else if(code=='ifInOctets'){
                    inOc = info
                  }else if(code=='ifOutOctets'){
                    ouOc = info
                  }
                }
                var num = ouOc.length
                var up = 0
                that.layout[a]['all'] = num
                // 触发计算接口进出流量（间隔30s）
                that.countInterface(device_id,ids,num)
                for (var j = 0; j < num; j++) {
                  var arr = {}
                  arr['indexes'] = j
                  arr['device_id'] = device_id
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
                    if(status[j]=='up'){
                      up+=1
                    }
                  }else{
                    arr['status'] = ""
                  }
                  if(speed[j]){
                    arr['speed'] = speed[j]
                  }else{
                    arr['speed'] = ""
                  }
                  arr['inOc_info'] = '...'
                  arr['ouOc_info'] = '...'
                  if(inOc[j]){
                    arr['inOc'] = inOc[j]
                  }else{
                    arr['inOc'] = ""
                  }
                  if(ouOc[j]){
                    arr['ouOc'] = ouOc[j]
                  }else{
                    arr['ouOc'] = ""
                  }
                  result.push(arr)
                }
                that.layout[a]['up'] = up
                let res = result;
                if(res.length>0){
                  var arr = []
                  for (var k = 0; k < res.length; k++) {
                    if(is_up==0){
                      that.layout[a]['arr_info'].push(res[k])
                    }
                    arr.push(res[k])
                  }
                  if(is_up==1){
                    that.layout[a]['arr_info'] = arr
                  }
                }else{
                  that.layout[a]['arr_info'] = []
                }
                that.layout[a]['loading'] = false
              }
            }
          }
          that.is_layout = false
        }catch(err){
          that.is_layout = false
        }
      },
      // 异步加载列表数据
      async list_async(device_id,template_id,ids,interval,is_up){
        var that = this
        that.is_layout = true
        var layout = that.layout
        try{
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a]['ids']==ids){
                var arrs = []
                var arrays = []
                that.layout[a]['loading'] = false
                if(template_id.length>=0){
                  var id = device_id
                  for (var k = 0; k < template_id.length; k++) {
                    var t_id = template_id[k]
                    let res = await that.listchart(id,t_id);
                    arrs.push(res.length)
                    arrays.push(res)
                  }
                  var arrss = []
                  var max = Math.max.apply(null, arrs)
                  for (var f = 0; f < max; f++) {
                    var arr = {}
                    for (var k = 0; k < template_id.length; k++) {
                      var t_id = template_id[k]
                      var index = 'data'+t_id
                      if(arrays[k][f]){
                        arr[index] = arrays[k][f]
                      }else{
                        arr[index] = ""
                      }
                    }
                    arrss.push(arr)
                    if(is_up==0){
                      that.layout[a]['arr_info'].push(arr)
                    }
                  }
                  
                  if(is_up==1){
                    that.layout[a]['arr_info'] = arrss
                  }
                }else{
                  that.layout[a]['arr_info'] = []
                }
              }
            }
          }
          that.is_layout = false
        }catch(err){
          that.is_layout = false
        }
      },
      // 异步加载表格数据
      async table_async(device_id,template_id,ids,interval,is_up){
        var that = this
        that.is_layout = true
        var layout = that.layout
        try{
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a]['ids']==ids){
                var arrs = []
                that.layout[a]['loading'] = false
                if(device_id.length>=0&&template_id.length>=0){
                  for (var j = 0; j < device_id.length; j++) {
                    var id = device_id[j]
                    var arr = {}
                    for (var k = 0; k < template_id.length; k++) {
                      var t_id = template_id[k]
                      let res = await that.tablechart(id,t_id);
                      arr['name'] = res.name
                      arr['type'] = res.type
                      var index = 'data'+t_id
                      arr[index] = res.res
                      arr['temp'] = t_id
                    }
                    arrs.push(arr)
                    if(is_up==0){
                      that.layout[a]['arr_info'].push(arr)
                    }
                  }
                }
                
                if(is_up==1){
                  that.layout[a]['arr_info'] = arrs
                }
              }
            }
          }
          that.is_layout = false
        }catch(err){
          that.is_layout = false
        }
      },
      // 表格数据
      async tableChartInfo(name,device_id,template_id,interval,is_up=0,idss=""){
        // 拆分两个id组成新的唯一id标识
        var dev = device_id.join('_')
        var tem = template_id.join('_')
        var index = 'd_'+dev+'_t_'+tem
        var index = 'd_'+dev+'_t_'+tem+'_e_2'
        var that = this
        var layout = this.layout
        var layoutMap = this.layoutMap
        if(is_up==0){
          //判断是仪表盘否存在
          var is_have = 0
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a].ids==index){
                is_have = 1
              }
            }
          }
          if(is_have==1){
            this.$Message.error('该构件已存在，请勿重复添加');
            return false
          }
        }
        // 图表类型
        var type = 2
        // 仪表盘名称
        var name = name
        // 表头
        var header = await that.table_header(template_id)
        // 表格加载
        var loading = true

        if(template_id.length>0){
          var t_num = template_id.length
        }else{
          var t_num = 1
        }
        // 表格初始宽度
        if(header.length>0){
          var t_width = header.length*170
        }else{
          var t_width = 2*170
        }
        if(is_up==1){
          var arr_info = []
          for (var a = 0; a < layout.length; a++) {
            if(layout[a].ids==index){
              arr_info = layout[a]['arr_info']
            }
          }
        }else{
          var arr_info = []
        }
        // 栅格id
        var i = index
        // ********构建表格型仪表盘*****
        // 宽高
        var itemW = t_num;
        var itemH = 1;
        var addItem = {
          "x": 0,
          "y": layoutMap.length,
          "w": t_num,
          "h": 1,
          "i": i,
          "ids": i,
          "idsL": i,
          "name":name,
          "type":type,
          "header":header,
          "t_width":t_width,
          "loading":loading,
          "arr_info":arr_info,
          "dev":device_id,
          "temp":template_id,
          "interval":interval,
        };
        if(is_up==0){
          if(that.layoutMap.length){
            for(let r = 0 , rLen =that.layoutMap.length ; r < rLen; r++){
              for(let c = 0; c <= (that.layoutColNum-itemW); c++){
                let res = that.regionalTest(
                  c,
                  r,
                  itemW,
                  rLen>(r+itemH)?itemH:rLen-r
                );
                if(res.result){
                  // 更新添加数据内容
                  addItem = {
                    "x": res.x,
                    "y": res.y,
                    "w": itemW,
                    "h": itemH,
                    "type":type,
                    "i": i,
                    "ids": i,
                    "idsL": i,
                    "name":name,
                    "header":header,
                    "t_width":t_width,
                    "loading":loading,
                    "arr_info":arr_info,
                    "dev":device_id,
                    "temp":template_id,
                    "interval":interval,
                  };
                  c = that.layoutColNum+1;
                  r = rLen+1;
                }else{
                  c = res.offsetX;
                }
              }
            }
          }
          // 更新二维数组地图
          for(let itemR = 0 ; itemR < itemH ; itemR++){
            for(let itemC = 0 ; itemC < itemW ; itemC++){
              // 如果没有该行，初始化
              if(!that.layoutMap[addItem.y+itemR]){
                that.layoutMap[addItem.y+itemR] = new Array(that.layoutColNum);
                for(let jj = 0 ;jj < that.layoutColNum ; jj++){
                  that.layoutMap[addItem.y+itemR][jj] = 0;
                }
              }
              // 标记点
              that.layoutMap[addItem.y+itemR][addItem.x+itemC] = 1;
            }
          }
        }else{
          if(layout.length>0){
            for (var iss = 0; iss < layout.length; iss++) {
              if(layout[iss]['ids']==idss){
                layout[iss]['i'] = index
                layout[iss]['ids'] = index
                layout[iss]['idsL'] = index
                layout[iss]['name'] = name
                layout[iss]['interval'] = interval
                layout[iss]['dev'] = device_id
                layout[iss]['temp'] = template_id
                layout[iss]['arr_info'] = arr_info
                layout[iss]['header'] = header
                // layout[iss]['w'] = itemW
              }
            }
          }
        }
        
        if(is_up==1){
          // for (var a = 0; a < layout.length; a++) {
          //   if(layout[a].ids==index){
          //     that.layout[a] = addItem
          //   }
          // }
        }else{
          that.layout.push(addItem);
        }
        // 表数据
        that.table_async(device_id,template_id,index,interval,is_up)
      },
      // 列表数据
      async listChartInfo(name,device_id,template_id,interval,is_up=0,idss=""){
        // 拆分两个id组成新的唯一id标识
        var dev = device_id
        var tem = template_id.join('_')
        // var tem = template_id
        var index = 'd_'+dev+'_t_'+tem
        var index = 'd_'+dev+'_t_'+tem+'_e_3'
        var that = this
        var layout = this.layout
        var layoutMap = this.layoutMap
        if(is_up==0){
          //判断是仪表盘否存在
          var is_have = 0
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a].ids==index){
                is_have = 1
              }
            }
          }
          if(is_have==1){
            this.$Message.error('该构件已存在，请勿重复添加');
            return false
          }
        }
        // 图表类型
        var type = 3
        // 仪表盘名称
        var name = name
        // 列表头
        var header = that.list_header2(device_id)
        var l_header = await that.list_header(template_id)
        var loading = true
        // 所占列数
        var t_num = 2
        if(template_id.length>0){
          var t_num = template_id.length
        }else{
          var t_num = 2
        }
        var t_width = 0
        if(is_up==1){
          var arr_info = []
          for (var a = 0; a < layout.length; a++) {
            if(layout[a].ids==index){
              arr_info = layout[a]['arr_info']
            }
          }
        }else{
          var arr_info = []
        }
        // 栅格id
        var i = index
        // ********构建表格型仪表盘*****
        // 宽高
        var itemW = t_num;
        var itemH = 1;
        var addItem = {
          "x": 0,
          "y": layoutMap.length,
          "w": t_num,
          "h": 1,
          "i": i,
          "ids": i,
          "idsL": i,
          "name":name,
          "type":type,
          "header":header,
          "l_header":l_header,
          "t_width":t_width,
          "loading":loading,
          "arr_info":arr_info,
          "dev":device_id,
          "temp":template_id,
          "interval":interval,
          "moved":true
        };
        if(is_up==0){
          if(that.layoutMap.length){
            for(let r = 0 , rLen =that.layoutMap.length ; r < rLen; r++){
              for(let c = 0; c <= (that.layoutColNum-itemW); c++){
                let res = that.regionalTest(
                  c,
                  r,
                  itemW,
                  rLen>(r+itemH)?itemH:rLen-r
                );
                if(res.result){
                  // 更新添加数据内容
                  addItem = {
                    "x": res.x,
                    "y": res.y,
                    "w": itemW,
                    "h": itemH,
                    "type":type,
                    "l_header":l_header,
                    "i": i,
                    "ids": i,
                    "idsL": i,
                    "name":name,
                    "header":header,
                    "t_width":t_width,
                    "loading":loading,
                    "arr_info":arr_info,
                    "dev":device_id,
                    "temp":template_id,
                    "interval":interval,
                    "moved":true
                  };
                  c = that.layoutColNum+1;
                  r = rLen+1;
                }else{
                  c = res.offsetX;
                }
              }
            }
          }
          // 更新二维数组地图
          for(let itemR = 0 ; itemR < itemH ; itemR++){
            for(let itemC = 0 ; itemC < itemW ; itemC++){
              // 如果没有该行，初始化
              if(!that.layoutMap[addItem.y+itemR]){
                that.layoutMap[addItem.y+itemR] = new Array(that.layoutColNum);
                for(let jj = 0 ;jj < that.layoutColNum ; jj++){
                  that.layoutMap[addItem.y+itemR][jj] = 0;
                }
              }
              // 标记点
              that.layoutMap[addItem.y+itemR][addItem.x+itemC] = 1;
            }
          }
        }else{
          if(layout.length>0){
            for (var iss = 0; iss < layout.length; iss++) {
              if(layout[iss]['ids']==idss){
                layout[iss]['i'] = i
                // layout[iss]['w'] = itemW
                layout[iss]['ids'] = index
                layout[iss]['idsL'] = index
                layout[iss]['name'] = name
                layout[iss]['interval'] = interval
                layout[iss]['dev'] = device_id
                layout[iss]['temp'] = template_id
                layout[iss]['arr_info'] = arr_info
                layout[iss]['header'] = header
                layout[iss]['l_header'] = l_header
              }
            }
          }
        }
        if(is_up==1){
          // for (var a = 0; a < layout.length; a++) {
          //   if(layout[a].ids==index){
          //     that.layout[a] = addItem
          //   }
          // }
        }else{
          that.layout.push(addItem);
        }
        // 列表数据
        that.list_async(device_id,template_id,index,interval,is_up)
      },
      // 图形数据
      lineChartInfo(name,device_id,template_id,interval,is_up=0,idss=""){
        // 拆分两个id组成新的唯一id标识
        var dev = device_id
        var tem = template_id
        var index = 'd_'+dev+'_t_'+tem
        var index = 'd_'+dev+'_t_'+tem+'_e_1'
        var that = this
        var layout = this.layout
        var layoutMap = this.layoutMap
        if(is_up==0){
          //判断是仪表盘否存在
          var is_have = 0
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a].ids==index){
                is_have = 1
              }
            }
          }
          if(is_have==1){
            this.$Message.error('该构件已存在，请勿重复添加');
            return false
          }
        }
        // 图表类型
        var type = 1
        // 仪表盘名称
        var name = name
        // 列表头
        var header = ""
        var loading = true
        // 所占列数
        var t_num = 2
        var t_width = 0
        if(is_up==1){
          var arr_info = []
          for (var a = 0; a < layout.length; a++) {
            if(layout[a].ids==index){
              arr_info = layout[a]['arr_info']
            }
          }
        }else{
          var arr_info = []
        }
        // 栅格id
        var i = index
        // ********构建表格型仪表盘*****
        // 宽高
        var itemW = t_num;
        var itemH = 1;
        var addItem = {
          "x": 0,
          "y": layoutMap.length,
          "w": t_num,
          "h": 1,
          "i": i,
          "ids": i,
          "idsL": i,
          "name":name,
          "type":type,
          "header":header,
          "t_width":t_width,
          "loading":loading,
          "arr_info":arr_info,
          "interval":interval,
          "dev":device_id,
          "temp":template_id,
        };
        if(is_up==0){
          if(that.layoutMap.length){
            for(let r = 0 , rLen =that.layoutMap.length ; r < rLen; r++){
              for(let c = 0; c <= (that.layoutColNum-itemW); c++){
                let res = that.regionalTest(
                  c,
                  r,
                  itemW,
                  rLen>(r+itemH)?itemH:rLen-r
                );
                if(res.result){
                  // 更新添加数据内容
                  addItem = {
                    "x": res.x,
                    "y": res.y,
                    "w": itemW,
                    "h": itemH,
                    "type":type,
                    "i": i,
                    "ids": i,
                    "idsL": i,
                    "name":name,
                    "header":header,
                    "t_width":t_width,
                    "loading":loading,
                    "arr_info":arr_info,
                    "interval":interval,
                    "dev":device_id,
                    "temp":template_id,
                  };
                  c = that.layoutColNum+1;
                  r = rLen+1;
                }else{
                  c = res.offsetX;
                }
              }
            }
          }
          // 更新二维数组地图
          for(let itemR = 0 ; itemR < itemH ; itemR++){
            for(let itemC = 0 ; itemC < itemW ; itemC++){
              // 如果没有该行，初始化
              if(!that.layoutMap[addItem.y+itemR]){
                that.layoutMap[addItem.y+itemR] = new Array(that.layoutColNum);
                for(let jj = 0 ;jj < that.layoutColNum ; jj++){
                  that.layoutMap[addItem.y+itemR][jj] = 0;
                }
              }
              // 标记点
              that.layoutMap[addItem.y+itemR][addItem.x+itemC] = 1;
            }
          }
        }else{
          if(layout.length>0){
            for (var iss = 0; iss < layout.length; iss++) {
              if(layout[iss]['ids']==idss){
                layout[iss]['i'] = index
                layout[iss]['ids'] = index
                layout[iss]['idsL'] = index
                layout[iss]['name'] = name
                layout[iss]['interval'] = interval
                layout[iss]['dev'] = device_id
                layout[iss]['temp'] = template_id
                layout[iss]['arr_info'] = arr_info
                layout[iss]['header'] = header
              }
            }
          }
        }
        if(is_up==1){
          // for (var a = 0; a < layout.length; a++) {
          //   if(layout[a].ids==index){
          //     that.layout[a] = addItem
          //   }
          // }
        }else{
          that.layout.push(addItem);
        }
        setTimeout(() => {
          that.charts(index)
        },500)
        // 图形数据
        that.line_async(device_id,template_id,index,interval,is_up,idss)
      },
      // 告警构件
      alarmChartInfo(name,device_id,is_up=0,idss=""){
        // 拆分两个id组成新的唯一id标识
        var dev = device_id.join('_')
        var index = 'a_'+dev
        var index = 'a_'+dev+'_e_4'
        var that = this
        var layout = this.layout
        var layoutMap = this.layoutMap
        if(is_up==0){
          //判断是仪表盘否存在
          var is_have = 0
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a].ids==index){
                is_have = 1
              }
            }
          }
          if(is_have==1){
            this.$Message.error('该构件已存在，请勿重复添加');
            return false
          }
        }
        // 图表类型
        var type = 4
        // 仪表盘名称
        var name = name
        // 列表头
        var header = this.alarm_header
        var loading = true
        // 所占列数
        var t_num = 10
        var t_width = 0
        if(is_up==1){
          var arr_info = []
          for (var a = 0; a < layout.length; a++) {
            if(layout[a].ids==index){
              arr_info = layout[a]['arr_info']
            }
          }
        }else{
          var arr_info = []
        }
        var interval = 10
        var template_id = ''
        // 栅格id
        var i = index
        // ********构建表格型仪表盘*****
        // 宽高
        var itemW = t_num;
        var itemH = 1;
        var addItem = {
          "x": 0,
          "y": layoutMap.length,
          "w": t_num,
          "h": 1,
          "i": i,
          "ids": i,
          "idsL": i,
          "name":name,
          "type":type,
          "header":header,
          "t_width":t_width,
          "loading":loading,
          "arr_info":arr_info,
          "interval":interval,
          "dev":device_id,
          "temp":template_id,
        };
        if(is_up==0){
          if(that.layoutMap.length){
            for(let r = 0 , rLen =that.layoutMap.length ; r < rLen; r++){
              for(let c = 0; c <= (that.layoutColNum-itemW); c++){
                let res = that.regionalTest(
                  c,
                  r,
                  itemW,
                  rLen>(r+itemH)?itemH:rLen-r
                );
                if(res.result){
                  // 更新添加数据内容
                  addItem = {
                    "x": res.x,
                    "y": res.y,
                    "w": itemW,
                    "h": itemH,
                    "type":type,
                    "i": i,
                    "ids": i,
                    "idsL": i,
                    "name":name,
                    "header":header,
                    "t_width":t_width,
                    "loading":loading,
                    "arr_info":arr_info,
                    "interval":interval,
                    "dev":device_id,
                    "temp":template_id,
                  };
                  c = that.layoutColNum+1;
                  r = rLen+1;
                }else{
                  c = res.offsetX;
                }
              }
            }
          }
          // 更新二维数组地图
          for(let itemR = 0 ; itemR < itemH ; itemR++){
            for(let itemC = 0 ; itemC < itemW ; itemC++){
              // 如果没有该行，初始化
              if(!that.layoutMap[addItem.y+itemR]){
                that.layoutMap[addItem.y+itemR] = new Array(that.layoutColNum);
                for(let jj = 0 ;jj < that.layoutColNum ; jj++){
                  that.layoutMap[addItem.y+itemR][jj] = 0;
                }
              }
              // 标记点
              that.layoutMap[addItem.y+itemR][addItem.x+itemC] = 1;
            }
          }
        }else{
          if(layout.length>0){
            for (var iss = 0; iss < layout.length; iss++) {
              if(layout[iss]['ids']==idss){
                layout[iss]['i'] = index
                layout[iss]['ids'] = index
                layout[iss]['idsL'] = index
                layout[iss]['name'] = name
                layout[iss]['dev'] = device_id
                layout[iss]['arr_info'] = arr_info
                layout[iss]['header'] = header
              }
            }
          }
        }
        if(is_up==1){
        }else{
          addItem['loading'] = false
          that.layout.push(addItem);
        }
        // 数据
        that.alarm_async(dev,index,is_up,idss)
      },
      // 网口构件
      interfaceChartInfo(name,device_id,is_up=0,idss=""){
        // 拆分两个id组成新的唯一id标识
        var dev = device_id
        var index = 'i_'+dev+'_e_5'
        var that = this
        var layout = this.layout
        var layoutMap = this.layoutMap
        if(is_up==0){
          //判断是仪表盘否存在
          var is_have = 0
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              if(layout[a].ids==index){
                is_have = 1
              }
            }
          }
          if(is_have==1){
            this.$Message.error('该构件已存在，请勿重复添加');
            return false
          }
        }
        // 图表类型
        var type = 5
        // 仪表盘名称
        var name = name
        // 列表头
        var header = this.interface_header
        var loading = true
        // 所占列数
        var t_num = 10
        var t_width = 0
        if(is_up==1){
          var arr_info = []
          for (var a = 0; a < layout.length; a++) {
            if(layout[a].ids==index){
              arr_info = layout[a]['arr_info']
            }
          }
        }else{
          var arr_info = []
        }
        var interval = 10
        var template_id = ''
        // 栅格id
        var i = index
        // ********构建表格型仪表盘*****
        // 宽高
        var itemW = t_num;
        var itemH = 1;
        var addItem = {
          "x": 0,
          "y": layoutMap.length,
          "w": t_num,
          "h": 1,
          "i": i,
          "ids": i,
          "idsL": i,
          "name":name,
          "type":type,
          "header":header,
          "t_width":t_width,
          "loading":loading,
          "arr_info":arr_info,
          "interval":interval,
          "dev":device_id,
          "temp":template_id,
          "up":0,
          "all":0,
        };
        if(is_up==0){
          if(that.layoutMap.length){
            for(let r = 0 , rLen =that.layoutMap.length ; r < rLen; r++){
              for(let c = 0; c <= (that.layoutColNum-itemW); c++){
                let res = that.regionalTest(
                  c,
                  r,
                  itemW,
                  rLen>(r+itemH)?itemH:rLen-r
                );
                if(res.result){
                  // 更新添加数据内容
                  addItem = {
                    "x": res.x,
                    "y": res.y,
                    "w": itemW,
                    "h": itemH,
                    "type":type,
                    "i": i,
                    "ids": i,
                    "idsL": i,
                    "name":name,
                    "header":header,
                    "t_width":t_width,
                    "loading":loading,
                    "arr_info":arr_info,
                    "interval":interval,
                    "dev":device_id,
                    "temp":template_id,
                    "up":0,
                    "all":0,
                  };
                  c = that.layoutColNum+1;
                  r = rLen+1;
                }else{
                  c = res.offsetX;
                }
              }
            }
          }
          // 更新二维数组地图
          for(let itemR = 0 ; itemR < itemH ; itemR++){
            for(let itemC = 0 ; itemC < itemW ; itemC++){
              // 如果没有该行，初始化
              if(!that.layoutMap[addItem.y+itemR]){
                that.layoutMap[addItem.y+itemR] = new Array(that.layoutColNum);
                for(let jj = 0 ;jj < that.layoutColNum ; jj++){
                  that.layoutMap[addItem.y+itemR][jj] = 0;
                }
              }
              // 标记点
              that.layoutMap[addItem.y+itemR][addItem.x+itemC] = 1;
            }
          }
        }else{
          if(layout.length>0){
            for (var iss = 0; iss < layout.length; iss++) {
              if(layout[iss]['ids']==idss){
                layout[iss]['i'] = index
                layout[iss]['ids'] = index
                layout[iss]['idsL'] = index
                layout[iss]['name'] = name
                layout[iss]['dev'] = device_id
                layout[iss]['arr_info'] = arr_info
                layout[iss]['loading'] = loading
                layout[iss]['header'] = header
              }
            }
          }
        }
        if(is_up==1){
        }else{
          that.layout.push(addItem);
        }
        // 数据
        that.interface_async(dev,index,is_up,idss)
      },
      // 图形网口websocket形式获取数据
      websocket (log_key,ids,interval,down=0,idss) {
        var that = this
        var layout = that.layout
        var websock = this.websock
        if(down==1){
          if(that.websock){
            var websock = that.websock
            if(websock.length>0){
              for (var i = 0; i < websock.length; i++) {
                if(that.websock[i]['id']==idss){
                  that.websock[i]['ws'].close()
                }
              }
            }
          }
        }
        let ws = new WebSocket(webSocketUrl+'?info='+log_key)
        that.websock.push({id:ids,ws:ws})
        ws.onopen = () => {
          ws.send(log_key)
        }
        // 建立发送消息
        ws.onmessage = evt => {
          var res = jQuery.parseJSON(evt.data)
          try{
            if(layout.length>0){
              for (var a = 0; a < layout.length; a++) {
                if(layout[a]['ids']==ids){
                  var timestamp = (new Date()).getTime();
                  // x轴坐标
                  that.layout[a]['arr_info']['xAxis'][0]['data'].push(String(that.formatDateTime(timestamp)))
                  // 数值
                  that.layout[a]['arr_info']['series'][0]['data'].push(parseInt(res.res))
                  // 单位
                  that.charts(ids,res.unit,that.layout[a]['arr_info']['xAxis'][0]['data'],that.layout[a]['arr_info']['series'][0]['data'])
                }
              }
            }
          }catch(e){
            ws.close()
          }
        }
        ws.onclose = function () {
        }
        ws.onerror = (evt,e) => {
          ws.close()
        }
        var num = 1000
        if(interval){
          num = num * parseInt(interval)
        }
        // 组件销毁时调用，中断websocket链接
        this.over = () => {
          ws.close()
        }
      },
      // 添加/编辑构件触发
      submit_com(is_up=0){
        var that = this
        this.is_more_temp=false
        this.is_more=false
        that.$refs['formComponent'].validate(valid => {
          if (valid) {
            const dataInfo = {
              name: that.formComponent.name,
              type: that.formComponent.type,
              device_id: that.formComponent.device_id,
              template_id: that.formComponent.template_id,
              interval: that.formComponent.interval
            }
            var template_id = that.formComponent.template_id
            var device_id = that.formComponent.device_id
            var name = that.formComponent.name
            var interval = that.formComponent.interval
            if(that.is_layout == true){
              this.$Message.warning('请等待上一个构件添加完成');
              return false
            }
            that.add_component = false
            if(dataInfo.type=='1'){
              that.lineChartInfo(name,device_id,template_id,interval,is_up,that.idss)
              that.cancle_com('formComponent')
            }else if(dataInfo.type=='2'){
              that.tableChartInfo(name,device_id,template_id,interval,is_up,that.idss)
              that.cancle_com('formComponent')
            }else if(dataInfo.type=='3'){
              that.listChartInfo(name,device_id,template_id,interval,is_up,that.idss)
              that.cancle_com('formComponent')
            }
          }
        })
      },
      // 取消添加构件
      cancle_com(e){
        this.$refs[e].resetFields();
        this.add_component = false
        this.formComponent.name=""
        this.formComponent.type="1"
        this.formComponent.device_id=""
        this.formComponent.template_id=""
        this.formComponent.interval=5
      },
      // vue-grid-layout拖拽布局----------------
      // 生成二维数组地图
      genereatePlaneArr: function (data) {
        var map = [];
        if(Array.isArray(data)){
          for(var i = 0; i<data.length; i ++){
            var one = data[i];
            // 循环行
            for(var r = one.y ; r < ( one.y + one.h ) ; r++){
              // 循环列
              for(var c = one.x ; c < ( one.x + one.w) ; c++){
                // 检修当前行是否存在 
                if(!map[r]){
                  map[r] = new Array(this.layoutColNum);
                  for(let i = 0 ; i < this.layoutColNum ; i++){
                    map[r][i] = 0;
                  }
                }
                // 占据为1
                map[r][c] = 1;
              }
            }
          }
        }
        return map;
      },
      // 区域检测 x,y 二维数据地图起始坐标点  w,h 检测区域宽高
      regionalTest: function (x,y,w,h) {
        // 定义返回 x,y 偏移 及 是否有空位置
        let offsetX = 0,offsetY = 0,res = true;
        // 按区域循环检测 二维数组地图
        for(let r = 0; r < w ;r++){
          for(let c = 0; c <= h ;c++){
            let point = this.layoutMap[y+r]?this.layoutMap[y+r][x+c]:0;
            // 如该点被占据 记录偏移值
            if(point===1){
              res = false;
              offsetX = offsetX>(x+c)?offsetX:x+c;
              offsetY = offsetY>(y+r)?offsetY:y+r;
            }
          }
        }
        return {
          result: res,
          offsetX: offsetX,
          x: x,
          y: y
        };
      },
      // 组件更新完成生命周期
      layoutReadyEvent: function(newLayout) {
        // 当插件加载完成后  获取现在的二维地图树
        this.layoutMap = this.genereatePlaneArr(this.layout);
      },
      layoutUpdatedEvent: function(newLayout) {
        // 当插件内容布局发生变化后  获取现在的二维地图树
        this.layoutMap = this.genereatePlaneArr(this.layout);
      },
      // 移动后的事件
      movedEvent: function(i, newX, newY){
        // this.save_btn=true
      },
      // 调整大小后的事件
      resizedEvent: function(i, newH, newW, newHPx, newWPx){
        // this.save_btn=true
      },
      rnd: function (m,n) {
        return (Math.random()*(m-n+1)+n)|0;
      },
      // 单个保存
      saveDashboards(data){
        return new Promise((resolve, reject) => {
          saveDashboards(data).then(res => {
            resolve(true)
          })
        })
      },
      // 保存仪表盘内设备id
      saveDashDev(data){
        saveDashDev(data).then(res => {
          
        })
      },
      // 保存仪表盘
      async save(){
        this.is_setting = false
        var that = this
        var layout = this.layout
        var id = this.$route.query.id
        var save_num = this.save_num
        save_num = parseInt(save_num)+1
        if(layout.length>0){
          for (var a = 0; a < layout.length; a++) {
            var data = {id:id,save_num:save_num,layout:JSON.stringify(layout[a])}
            await that.saveDashboards(data)
          }
        }else{
          var data = {id:id,save_num:save_num,layout:""}
          await that.saveDashboards(data)
        }
        setTimeout(() => {
          that.saveDashDev({id:id})
        },1000)
        this.$Message.success('保存成功')
        this.save_num = save_num
      },
      // 删除仪表盘
      del_dash(id){
        this.show_delete_dash = true
        this.del_id = id
      },
      del(){
        var that = this
        var id = that.del_id
        var layout = that.layout
        var length = layout.length;
        that.show_delete_dash = false
        if(length>0){
          for (var i = 0; i < length; i++) {
            if(layout[i]['i']==id){      
              if (i == 0) {
                  if(layout[i]['type']==1){
                    if(that.websock.length>0){
                      var websock = that.websock
                      if(websock.length>0){
                        for (var i = 0; i < websock.length; i++) {
                          if(that.websock[i]['id']==id){
                            that.websock[i]['ws'].close()
                          }
                        }
                      }
                    }
                  }
                  layout.shift(); //删除并返回数组的第一个元素
                  return layout;
              }
              else if (i == length - 1) {
                  if(that.websock.length>0){
                    var websock = that.websock
                    if(websock.length>0){
                      for (var i = 0; i < websock.length; i++) {
                        if(that.websock[i]['id']==id){
                          that.websock[i]['ws'].close()
                        }
                      }
                    }
                  }
                  layout.pop();  //删除并返回数组的最后一个元素
                  return layout;
              }
              else {
                  if(that.websock.length>0){
                    var websock = that.websock
                    if(websock.length>0){
                      for (var i = 0; i < websock.length; i++) {
                        if(that.websock[i]['id']==id){
                          that.websock[i]['ws'].close()
                        }
                      }
                    }
                  }
                  layout.splice(i, 1); //删除下标为i的元素
                  return layout;
              }
            }
          }
        }
        that.layout = layout
        this.$Message.success('删除成功');
      },
      // 编辑仪表盘
      up_dash(id,type){
        var that = this
        var layout = that.layout
        this.titles = "编辑构件"
        if(type==4){
          that.add_alarm_com = true
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              // 找到图表
              if(layout[a].ids==id){
                var name = layout[a].name
                var type = String(type)
                var device_id = layout[a].dev
                const dataInfo = {
                  name: name,
                  type: 4,
                  device_id: device_id,
                }
                that.formAlarm = dataInfo
                that.up_alarm = 1
                that.alarm_idss = id
              }
            }
          }
        }else if(type==5){
          that.interface_com = true
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              // 找到图表
              if(layout[a].ids==id){
                var name = layout[a].name
                var type = String(type)
                var device_id = layout[a].dev
                const dataInfo = {
                  name: name,
                  type: 5,
                  device_id: device_id,
                }
                that.formInterface = dataInfo
                that.up_interface = 1
                that.interface_idss = id
              }
            }
          }
        }else{
          that.add_component = true
          if(layout.length>0){
            for (var a = 0; a < layout.length; a++) {
              // 找到图表
              if(layout[a].ids==id){
                var name = layout[a].name
                var type = String(type)
                that.typeChange(type)
                var device_id = layout[a].dev
                var template_id = layout[a].temp
                var interval = layout[a].interval
                const dataInfo = {
                  name: name,
                  type: type,
                  device_id: device_id,
                  template_id: template_id,
                  interval: interval
                }
                that.formComponent = dataInfo
                that.updates = 1
                that.idss = id
              }
            }
          }
        }
      },
      // 添加告警构件
      add_alarm(){
        this.add_alarm_com = true
      },
      // 添加告警构件提交
      submit_alarm(is_up=0){
        var that = this
        that.$refs['formAlarm'].validate(valid => {
          if (valid) {
            const dataInfo = {
              name: that.formAlarm.name,
              type: that.formAlarm.type,
              device_id: that.formAlarm.device_id,
            }
            var device_id = that.formAlarm.device_id
            var name = that.formAlarm.name
            if(that.is_layout == true){
              this.$Message.warning('请等待上一个构件添加完成');
              return false
            }
            that.add_alarm_com = false
            that.alarmChartInfo(name,device_id,is_up,that.alarm_idss)
            that.cancle_alarm('formAlarm')
          }
        })
      },
      // 取消添加告警构件
      cancle_alarm(e){
        this.$refs[e].resetFields();
        this.add_alarm_com = false
        this.formAlarm.name=""
        this.formAlarm.device_id=""
      },
      // history
      history(id,type){
        this.time_com = true
        this.h_id = id
        this.h_type = type
      },
      submit_time(){
        var time = this.formHistory.time
        var type = this.h_type
        var ids = this.h_id
        var that = this
        var layout = this.layout
        if(type==1){
          if(time){
            var start_time = time[0]
            if(start_time=="" || end_time==""){
              if(ids){
                for (var a = 0; a < layout.length; a++) {
                  if(layout[a]['ids']==ids){
                    var name = layout[a]['name']
                    var device_id = layout[a].dev
                    var template_id = layout[a].temp
                    var interval = layout[a].interval
                    var idss = layout[a].ids
                    if(type=='1'){
                      that.lineChartInfo(name,device_id,template_id,interval,1,idss)
                    }
                  }
                }
              }
            }else{
              var s_year = start_time.getFullYear()
              var s_month = start_time.getMonth()+1
              var s_day = start_time.getDate()
              var s_hour = start_time.getHours()
              var s_min = start_time.getMinutes()
              var s_sec = start_time.getSeconds()
              var start = s_year+'-'+s_month+'-'+s_day+' '+s_hour+':'+s_min+':'+s_sec
              var end_time = time[1]
              var e_year = end_time.getFullYear()
              var e_month = end_time.getMonth()+1
              var e_day = end_time.getDate()
              var e_hour = end_time.getHours()
              var e_min = end_time.getMinutes()
              var e_sec = end_time.getSeconds()
              var end = e_year+'-'+e_month+'-'+e_day+' '+e_hour+':'+e_min+':'+e_sec
              // 历史记录
              this.get_history(this.h_id,type,start,end)
            }
          }else{
            if(ids){
              for (var a = 0; a < layout.length; a++) {
                if(layout[a]['ids']==ids){
                  var name = layout[a]['name']
                  var device_id = layout[a].dev
                  var template_id = layout[a].temp
                  var interval = layout[a].interval
                  var idss = layout[a].ids
                  if(type=='1'){
                    that.lineChartInfo(name,device_id,template_id,interval,1,idss)
                  }
                }
              }
            }
          }
        }else{
          if(time){
            var start_time = time
            var s_year = start_time.getFullYear()
            var s_month = start_time.getMonth()+1
            var s_day = start_time.getDate()
            var s_hour = '00'
            var s_min = '00'
            var s_sec = '00'
            var start = s_year+'-'+s_month+'-'+s_day+' '+s_hour+':'+s_min+':'+s_sec
            var end = s_year+'-'+s_month+'-'+s_day+' 23:59:59'
            this.get_history(this.h_id,type,start,end)
          }else{
            if(ids){
              for (var a = 0; a < layout.length; a++) {
                if(layout[a]['ids']==ids){
                  var name = layout[a]['name']
                  var device_id = layout[a].dev
                  var template_id = layout[a].temp
                  var interval = layout[a].interval
                  var idss = layout[a].ids
                  if(type=='1'){
                    that.lineChartInfo(name,device_id,template_id,interval,1,idss)
                  }else if(type=='2'){
                    that.tableChartInfo(name,device_id,template_id,interval,1,idss)
                  }else if(type=='3'){
                    that.listChartInfo(name,device_id,template_id,interval,1,idss)
                  }else if(type=='4'){
                    that.alarmChartInfo(name,device_id,1,ids)
                  }
                }
              }
            }
          }
        }
        this.time_com = false
      },
      cancle_time(e){
        this.time_com = false
        this.formHistory.time = ""
      },
      historychart(dataInfo){
        return new Promise((resolve, reject) => {
          getHistoryChart(dataInfo).then(res => {
            resolve(res.data)
          })
        })
      },
      // 获取历史记录
      async get_history(id,type,start,end){
        var layout = this.layout
        var that = this
        if(layout.length>0){
          for (var a = 0; a < layout.length; a++) {
            // 找到图表
            if(layout[a].ids==id){
              that.layout[a]['loading'] = true
              var type = String(type)
              var device_id = layout[a].dev
              var template_id = layout[a].temp
              var dataInfo = {ids:id,type:type,device_id:device_id,template_id:template_id,start:start,end:end}
              var res = await that.historychart(dataInfo)
              that.layout[a]['arr_info'] = res.data
              that.layout[a]['loading'] = false
              var x = res.x
              var unit = res.unit
              if(type=="1"){
                if(that.websock){
                  var websock = that.websock
                  if(websock.length>0){
                    for (var i = 0; i < websock.length; i++) {
                      if(that.websock[i]['id']==id){
                        that.websock[i]['ws'].close()
                      }
                    }
                  }
                }
                that.charts(id,unit,x,res.data)
              }
            }
          }
        }
      },
      // 添加网口构件
      add_interface(){
        this.interface_com = true
      },
      // 提交添加网口构件
      submit_interface(is_up=0){
        var that = this
        that.$refs['formInterface'].validate(valid => {
          if (valid) {
            const dataInfo = {
              name: that.formInterface.name,
              type: that.formInterface.type,
              device_id: that.formInterface.device_id,
            }
            var device_id = that.formInterface.device_id
            var name = that.formInterface.name
            if(that.is_layout == true){
              this.$Message.warning('请等待上一个构件添加完成');
              return false
            }
            that.interface_com = false
            that.interfaceChartInfo(name,device_id,is_up,that.interval_idss)
            that.cancle_interface('formInterface')
          }
        })
      },
      cancle_interface(e){
        this.$refs[e].resetFields();
        this.interface_com = false
        this.formInterface.name=""
        this.formInterface.device_id=""
      },
      // 接口的图表
      intCharts(device_id,index,name){
        this.interface_names = name
        this.interface_charts = true
        var info = device_id+'_'+index
        setTimeout(() => {
          this.intEchartsFlow()
          this.intEchartsByte()
        },500)
        this.interface_wb(info)
        this.interface_by(info)
      },
      // 图形展示
      intEchartsFlow(x = [],i = [],o = []){
        let chart = echarts.init(document.getElementById('interface_flow'));
        let option = {
            tooltip: {
                trigger: 'axis',
                axisPointer: {
                    type: 'cross',
                    label: {
                        backgroundColor: '#6a7985'
                    }
                }
            },
            legend: {
                data: ['流入(M)', '流出(M)']
            },
            toolbox: {
                feature: {
                    saveAsImage: {}
                }
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
                containLabel: true
            },
            xAxis: [
                {
                    type: 'category',
                    boundaryGap: false,
                    data: x
                }
            ],
            color:['#00c6e4','#faa43a'],
            yAxis: [
                {
                    type: 'value',
                    axisLabel:{
                        formatter: '{value} M'
                    },
                }
            ],
            series: [
                {
                    name: '流入(M)',
                    type: 'line',
                    stack: '总量',
                    areaStyle: {},
                    emphasis: {
                        focus: 'series'
                    },
                    data: i
                },
                {
                    name: '流出(M)',
                    type: 'line',
                    stack: '总量',
                    areaStyle: {},
                    emphasis: {
                        focus: 'series'
                    },
                    data: o
                },
                
            ]
        };
        chart.setOption(option,true);
        this.flow_option = option
      },
      intEchartsByte(x = [],i = [],o = [],a=[]){
        let chart = echarts.init(document.getElementById('interface_byte'));
        let option = {
            tooltip: {
                trigger: 'axis',
                axisPointer: {
                    type: 'cross',
                    label: {
                        backgroundColor: '#6a7985'
                    }
                }
            },
            legend: {
                data: ['接收字节', '发送字节', '总字节数']
            },
            toolbox: {
                feature: {
                    saveAsImage: {}
                }
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
                containLabel: true
            },
            xAxis: [
                {
                    type: 'category',
                    boundaryGap: false,
                    data: x
                }
            ],
            color:['#00c6e4','#faa43a','#5da5da'],
            yAxis: [
                {
                    type: 'value',
                    axisLabel:{
                        formatter: '{value} M'
                    },
                }
            ],
            series: [
                {
                    name: '接收字节',
                    type: 'line',
                    stack: '总量',
                    areaStyle: {},
                    emphasis: {
                        focus: 'series'
                    },
                    data: i
                },
                {
                    name: '发送字节',
                    type: 'line',
                    stack: '总量',
                    areaStyle: {},
                    emphasis: {
                        focus: 'series'
                    },
                    data: o
                },
                {
                    name: '总字节数',
                    type: 'line',
                    stack: '总量',
                    areaStyle: {},
                    emphasis: {
                        focus: 'series'
                    },
                    data: a
                }
            ]
        };
        chart.setOption(option,true);
      },
      // 关闭流量数据
      close_flow(){
        var that = this
        var websock = that.in_websock
        if(websock.length>0){
          for (var i = 0; i < websock.length; i++) {
            that.in_websock[i]['ws'].close()
          }
        }
      },
      // 图形网口websocket形式获取数据
      interface_wb(info){
        var that = this
        var websock = that.in_websock
        let ws = new WebSocket(wbUrlFlow)
        that.in_websock.push({ws:ws})

        that.in_all = []
        that.ou_all = []
        that.in_all_num = 0
        that.ou_all_num = 0
        that.in_avg = 0
        that.ou_avg = 0
        that.in_max = 0
        that.ou_max = 0
        that.in_min = 0
        that.ou_min = 0
        ws.onopen = () => {
          ws.send(info)
        }
        // 建立发送消息
        ws.onmessage = evt => {
          var res = jQuery.parseJSON(evt.data)
          try{
            // x轴坐标
            that.flow_option['xAxis'][0]['data'].push(res.time)
            // 数值
            that.flow_option['series'][0]['data'].push(Number(res.in_res))
            that.flow_option['series'][1]['data'].push(Number(res.out_res))
            if(Number(res.in_res)>that.in_max){
              that.in_max = res.in_res
            }
            if(Number(res.out_res)>that.ou_max){
              that.ou_max = res.out_res
            }

            // if(Number(res.in_res)<that.in_min){
            //   that.in_min = res.in_res
            // }
            // if(Number(res.out_res)<that.ou_min){
            //   that.ou_min = res.out_res
            // }
            that.in_all_num = that.in_all_num+Number(res.in_res)
            that.ou_all_num = that.ou_all_num+Number(res.out_res)
            that.in_all.push(res.in_res)
            that.ou_all.push(res.out_res)
            that.intEchartsFlow(that.flow_option['xAxis'][0]['data'],that.flow_option['series'][0]['data'],that.flow_option['series'][1]['data'])
            that.in_avg = ((that.in_all_num)/(that.in_all.length)).toFixed(2)
            that.ou_avg = ((that.ou_all_num)/(that.ou_all.length)).toFixed(2)

            that.in_min = Math.min.apply(null, that.flow_option['series'][0]['data'])
            that.ou_min = Math.min.apply(null, that.flow_option['series'][1]['data'])
          }catch(e){
            ws.close()
          }
        }
        ws.onclose = function () {
        }
        ws.onerror = (evt,e) => {
          ws.close()
        }
        // 组件销毁时调用，中断websocket链接
        this.over = () => {
          ws.close()
        }
      },
      interface_by(info){
        var that = this
        var websock = that.in_websock
        let ws = new WebSocket(wbUrlByte)
        that.in_websock.push({ws:ws})

        that.inB_all = []
        that.ouB_all = []
        that.alB_all = []
        that.inB_all_num = 0
        that.ouB_all_num = 0
        that.alB_all_num = 0
        that.inB_avg = 0
        that.ouB_avg = 0
        that.alB_avg = 0
        that.inB_max = 0
        that.ouB_max = 0
        that.alB_max = 0
        that.inB_min = 0
        that.ouB_min = 0
        that.alB_min = 0
        var x = []
        var a = []
        var i = []
        var o = []
        ws.onopen = () => {
          ws.send(info)
        }
        // 建立发送消息
        ws.onmessage = evt => {
          var res = jQuery.parseJSON(evt.data)
          // const a_l = res.all_res
          // const i_n = res.in_res
          // const o_u = res.ou_res
          try{
            // const a_l = res.all_res
            // const i_n = res.in_res
            // const o_u = res.ou_res
            // that.alB_min = a_l
            // that.inB_min = i_n
            // that.ouB_min = o_u
            // x轴坐标
            x.push(res.time)
            // 数值
            i.push(Number(res.in_res))
            o.push(Number(res.out_res))
            a.push(Number(res.all_res))
            if(Number(res.in_res)>that.inB_max){
              that.inB_max = res.in_res
            }
            if(Number(res.out_res)>that.ouB_max){
              that.ouB_max = res.out_res
            }
            if(Number(res.all_res)>that.alB_max){
              that.alB_max = res.all_res
            }
            // if(Number(res.in_res)<that.inB_min){
            //   that.inB_min = res.in_res
            // }
            // if(Number(res.out_res)<that.ouB_min){
            //   that.ouB_min = res.out_res
            // }
            // if(Number(res.all_res)<that.alB_min){
            //   that.alB_min = res.all_res
            // }

            that.inB_all_num = that.inB_all_num+Number(res.in_res)
            that.ouB_all_num = that.ouB_all_num+Number(res.out_res)
            that.alB_all_num = that.alB_all_num+Number(res.all_res)
            that.inB_all.push(res.in_res)
            that.ouB_all.push(res.out_res)
            that.alB_all.push(res.all_res)
            that.intEchartsByte(x,i,o,a)
            that.inB_avg = ((that.inB_all_num)/(that.inB_all.length)).toFixed(2)
            that.ouB_avg = ((that.ouB_all_num)/(that.ouB_all.length)).toFixed(2)
            that.alB_avg = ((that.alB_all_num)/(that.alB_all.length)).toFixed(2)

            that.alB_min = Math.min.apply(null, a)
            that.ouB_min = Math.min.apply(null, o)
            that.inB_min = Math.min.apply(null, i)
          }catch(e){
            ws.close()
          }
        }
        ws.onclose = function () {
        }
        ws.onerror = (evt,e) => {
          ws.close()
        }
        // 组件销毁时调用，中断websocket链接
        this.over = () => {
          ws.close()
        }
      },
    },
    created () {
      if (typeof (WebSocket) === 'undefined') {
        alert('您的浏览器不支持socket')
      } else {
        // this.initWebsocket()  // 初始化websocket
      }
    },
    beforeDestroy() { 
      var that = this
      if(that.websock){
        var websock = that.websock
        if(websock.length>0){
          for (var i = 0; i < websock.length; i++) {
            that.websock[i]['ws'].close()
          }
        }
      }
      var websock = that.in_websock
      if(websock.length>0){
        for (var i = 0; i < websock.length; i++) {
          that.in_websock[i]['ws'].close()
        }
      }
    },
    mounted(){
      this.getKanban()
      this.getDeviceList()
      this.getDashboardsInfo()
      this.getTempList()
    }
  }
</script>
<style lang="less" scoped>
  .search-con {
    padding: 10px 0;
    .search {
      &-col {
        display: inline-block;
        width: 160px;
      }
      &-input {
        display: inline-block;
        width: 250px;
        margin-left: 1px;
      }
      &-input-long {
        display: inline-block;
        width: 480px;
        margin-left: 1px;
      }
      &-btn {
        margin-left: 2px;
      }
    }
  }
</style>