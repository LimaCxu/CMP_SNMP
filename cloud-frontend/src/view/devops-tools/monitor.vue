<style>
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
    width: 100%;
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
  .host{
    color: #999 !important;
    font-size:15px;
  }
  .grid_border{
    /*background-color:#e8eaec70;*/
    /*dotted*/
    border:3px solid #8080805c;
    border-radius: 8px 8px 8px 8px;
  }
  .btn{
    float:right;
    margin-right: 3px;
    color: #515a6e;
    font-size: 20px;
  }
  .c_title{
    margin: 5px 0px 5px 5px;
    font-size: 18px;
  }
</style>
<template>
  <div>
    <Card shadow>
      <table class="tab">
        <thead>
          <tr>
            <th colspan=2>主机信息</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><span class="host">主机名称：</span><span style="font-size:15px;">{{host_info.host_name}}</span></td>
            <td><span class="host">IP：</span><span style="font-size:15px;">{{host_info.ip}}</span></td>
          </tr>
          <tr>
            <td><span class="host">Zabbix地址：</span><span style="font-size:15px;">{{host_info.zabbix_url}}</span></td>
            <td><span class="host">组名称：</span><span style="font-size:15px;">{{host_info.group_name}}</span></td>
          </tr>
        </tbody>
      </table>
      <Button type="primary" shape="circle" icon="md-cog" style="margin-left:10px;float:right;" @click="save" v-show="save_btn">保存设置</Button>
      <Button type="primary" shape="circle" icon="md-settings" style="float:right;" @click="setting">设置仪表盘</Button>
      <Button icon="md-sync" style="margin-bottom: 10px;margin-right: 10px" title="刷新" @click="refresh"></Button><br>
      <div id="setting" style="display: none">
        <Form :model="formItem" :label-width="80" style="margin-top:10px">
          <Row>
            <Col span="22">
              <FormItem label="名称">
                <Input v-model="names" :clearable="false" placeholder="图表名称" @on-blur="changeNames($event)"></Input>
              </FormItem>
            </Col>
          </Row>
          <Row>
            <Col span="22">
              <FormItem label="监控项">
                <Select v-model="model12"  filterable multiple :label-in-value="true" @on-change="monitor_select" ref="monitor_sel">
                  <Option v-for="item in monitor_items" :value="item.item_id" :key="item.name" >{{ item.name }}</Option>
                </Select>
              </FormItem>
            </Col>
          </Row>
          
          <Row style="margin-left: 33px">
            <Col span="22">
              <table class="tab" v-show="is_show">
                <thead>
                  <tr>
                    <th colspan="3">
                      监控区间：
                      <DatePicker 
                        :value="dateValue" 
                        @on-change="changeDate" 
                        :options="options3" 
                        type="datetimerange" 
                        format="yyyy-MM-dd HH:mm:ss" 
                        placeholder="选择日期"
                        clearable="true"
                        style=" margin-left: 2px; width: 360px">
                      </DatePicker>
                    </th>
                  </tr>
                  <tr>
                    <th>标题</th>
                    <th>名称</th>
                    <th>颜色</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="i in show_items">
                    <td contentEditable="true" @blur="changeTitle($event,i.index)"></td>
                    <td>{{i.name}}</td>
                    <td><ColorPicker :value="i.color" recommend @on-change="change_color(...arguments, i.index)"/></td>
                  </tr>
                </tbody>
              </table>
            </Col>
          </Row>
        </Form>
      </div>
      <div id="u_setting" style="display: none">
        <Form :model="formItem" :label-width="80" style="margin-top:10px">
          <Row>
            <Col span="22">
              <FormItem label="名称">
                <Input v-model="names2" :clearable="false" placeholder="图表名称" @on-blur="changeNames2($event)"></Input>
              </FormItem>
            </Col>
          </Row>
          <Row>
            <Col span="22">
              <FormItem label="监控项">
                <Select v-model="monitors"  filterable multiple :label-in-value="true" @on-change="monitor_select2(...arguments, s_id)" ref="monitor_sel">
                  <Option v-for="item in monitor_items" :value="item.item_id" :key="item.item_id" >{{ item.name }}</Option>
                </Select>
              </FormItem>
            </Col>
          </Row>
          
          <Row style="margin-left: 33px">
            <Col span="22">
              <table class="tab" v-show="is_show2">
                <thead>
                  <tr>
                    <th colspan="3">
                      监控区间：
                      <DatePicker 
                        :value="dateValue2" 
                        @on-change="changeDate2" 
                        :options="options4" 
                        type="datetimerange" 
                        format="yyyy-MM-dd HH:mm:ss" 
                        placeholder="选择日期"
                        clearable="true"
                        style=" margin-left: 2px; width: 360px">
                      </DatePicker>
                    </th>
                  </tr>
                  <tr>
                    <th>标题</th>
                    <th>名称</th>
                    <th>颜色</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="i in show_items2">
                    <td contentEditable="true" @blur="changeTitle2($event,i.index)">{{i.title}}</td>
                    <td>{{i.name}}</td>
                    <td><ColorPicker :value="i.color" recommend @on-change="change_color2(...arguments, i.index)"/></td>
                  </tr>
                </tbody>
              </table>
            </Col>
          </Row>
        </Form>
      </div>
    </Card>
    
    <Card shadow style="margin-top:10px">
      <Spin fix v-show="loading">
        <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
        <div>Loading</div>
      </Spin>
      <div v-if="is_show_view>0">
        <grid-layout
              :layout.sync="layout"
              :col-num="2"
              :row-height="300"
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
                  <Col :xs="12" :sm="12" :md="12" :lg="12"><h4 class="y-title">{{item.names}}</h4></Col>
                  <Col :xs="12" :sm="12" :md="12" :lg="12" >
                    <div style="margin-right: 2px">
                      <a href="javascript:void(0);" title="删除" @click="del(item.i)" class="btn-widget-delete btn"><Icon type="md-trash"/></a>
                      <a href="javascript:void(0);" title="编辑" @click="update(item.i)" class="btn-widget-edit btn"><Icon type="md-settings"/></a>
                    </div>
                  </Col>
                </Row>
              <div :id="item.ids" :style="{width: '100%', height: '250px'}"></div>
          </grid-item>
        </grid-layout>
      </div>
      <div v-else style="text-align: center;">
        <img :src="src" alt="暂无数据" style="height: 400px">
      </div>
    </Card>
  </div>
</template>
<script>
  import { getItems, getDashboard} from "@/api/devops-tools";
  import axios from '@/libs/api.request';
  import VueGridLayout from 'vue-grid-layout';
  import none404 from '@/assets/images/none.png'
  var data = new Date(); 
  var start_day = data.getFullYear()+"-"+(data.getMonth()+1)+"-"+data.getDate()+" 00:00:00"
  // var end_day = data.getFullYear()+"-"+(data.getMonth()+1)+"-"+(data.getDate())+" 23:59:59"
  var end_day = data.getFullYear()+"-"+(data.getMonth()+1)+"-"+data.getDate()+" "+data.getHours()+":"+data.getMinutes()+":"+data.getSeconds()
  export default {
    components: {
      GridLayout: VueGridLayout.GridLayout,
      GridItem: VueGridLayout.GridItem,
    },
    data () {
      return {
        src: none404,
        is_show_view:0,
        s_id:"",
        loading:true,
        monitor_items : [],
        host_info:[],
        formItem: {
            input: '',
            select: '',
        },
        show_items:[],
        show_items2:[],
        color_arr:[],
        color_arr2:[],
        model12:"",
        layout: [],
        layoutMap: [],
        layoutColNum:2,
        dateValue: [start_day, end_day],
        dateValue2: [start_day, end_day],
        options3: {
          shortcuts: [
              {
                  text: '1小时前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 );
                      return [start, end];
                  }
              },
              {
                  text: '3小时前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 3 );
                      return [start, end];
                  }
              },
              {
                  text: '12小时前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 12 );
                      return [start, end];
                  }
              },
              {
                  text: '24小时前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 24 );
                      return [start, end];
                  }
              },
              {
                  text: '实时',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      var s=String(start_day)
                      s = s.substring(0,19);    
                      s = s.replace(/-/g,'/')
                      var timestamp = new Date(s).getTime();
                      start.setTime(timestamp);
                      return [start, end];
                  }
              },
              {
                  text: '1周前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7);
                      return [start, end];
                  }
              },
              {
                  text: '1个月前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 24 * 30);
                      return [start, end];
                  }
              },
              {
                  text: '3个月前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 24 * 90);
                      return [start, end];
                  }
              }
          ],
          disabledDate (date) {
            return date && date.valueOf() > Date.now() ;
          }
        },
        options4: {
          shortcuts: [
              {
                  text: '1小时前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 );
                      return [start, end];
                  }
              },
              {
                  text: '3小时前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 3 );
                      return [start, end];
                  }
              },
              {
                  text: '12小时前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 12 );
                      return [start, end];
                  }
              },
              {
                  text: '24小时前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 24 );
                      return [start, end];
                  }
              },
              {
                  text: '实时',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      var d = new Date();
                      var s=String(start_day)
                      s = s.substring(0,19);    
                      s = s.replace(/-/g,'/')
                      var timestamp = new Date(s).getTime();
                      start.setTime(timestamp);
                      return [start, end];
                  }
              },
              {
                  text: '1周前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7);
                      return [start, end];
                  }
              },
              {
                  text: '1个月前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 24 * 30);
                      return [start, end];
                  }
              },
              {
                  text: '3个月前',
                  value () {
                      const end = new Date();
                      const start = new Date();
                      start.setTime(start.getTime() - 3600 * 1000 * 24 * 90);
                      return [start, end];
                  }
              }
          ],
          disabledDate (date) {
            return date && date.valueOf() > Date.now() ;
          }
        },
        is_show:false,
        is_show2:false,
        save_btn:false,
        names:"",
        names2:"",
        monitors:"",
        chart_name:"",
        chart_name2:"",
      }
    },
    methods: {
      // 时间
      changeDate(value) {
        this.dateValue=value
      },
      // 时间
      changeDate2(value) {
        this.dateValue2=value
      },
      // 标题
      changeTitle(e,key){
        var val = e.target.textContent
        var arr = this.show_items
        arr[key]['title']=val
        this.show_items=arr
      },
      // 标题
      changeTitle2(e,key){
        var val = e.target.textContent
        var arr = this.show_items2
        arr[key]['title']=val
        this.show_items2=arr
      },
      // 名称
      changeNames(e){
        // console.log(e)
        var val = e.target.value
        this.chart_name=val
      },
      // 名称
      changeNames2(e){
        var val = e.target.value
        this.chart_name2=val
      },
      //获取zabbix的监控项
      getItems (id) {
        getItems(this.$route.query.id).then(res => {
          if (res.data.code === 0) {
            this.monitor_items = res.data.data
            this.host_info = res.data.hosts
          } else {
            this.$Message.error(`${res.data.msg}`)
          }
        })
      },
      // 刷新
      refresh(){
        this.getDashboard()
        this.$Message.success('刷新成功')
      },
      //获取zabbix的仪表盘
      getDashboard () {
        var id = this.$route.query.id
        var cid = this.$route.query.cid
        var thats = this
        getDashboard(id,cid).then(res => {
          if (res.data.code === 0) {
            let list = $.parseJSON(res.data.data)
            if(list.length>=0){
              thats.loading = false
            }
            thats.layout = list
            thats.is_show_views()
            var that = thats
            list.forEach((item,index)=>{
              setTimeout(() => {
                that.charts(item.ids,item.option)
              },500)
            })
          } else {
            this.$Message.error('Zabbix连接失败')
          }
        })
        
      },
      // 选中颜色
      change_color(e,key){
        var arr = this.show_items
        arr[key]['color']=e
        this.show_items=arr
        var color = this.color_arr
        color[key]=e
        this.color_arr=color
      },
      // 选中颜色
      change_color2(e,key){
        var arr = this.show_items2
        arr[key]['color']=e
        this.show_items2=arr
        var color = this.color_arr2
        color[key]=e
        this.color_arr2=color
      },
      // 随机颜色
      color(){
        let color = []
        for (var i = 0; i < 20; i++) {
          var c = '#'+Math.floor(Math.random()*0xffffff).toString(16);
          color.push(c)
        }
        this.color_arr = color
        this.color_arr2 = color
      },
      // 监控项选中事件
      monitor_select(value){
        if(value.length>10){
          layer.msg('最多只展示10个监控项！')
          return false;
          // this.$Message.warning('最多只展示10个监控项！');
          value.pop();
        }
        if(value.length>0){
          this.is_show=true
        }else{
          this.is_show=false
        }
        
        var color = this.color_arr
        var items = this.show_items
        var data = this.monitor_items
        // 删除事件
        if(value.length<items.length){
          var arr = []
          for (var i =  0; i < items.length; i++) {
            for(var j = 0; j < value.length; j++){
              if(items[i]['key']==value[j]['value']){
                arr.push(items[i])
              }
            }
          }
          this.show_items=arr
        }else{
          var arr = []
          for (var i =  0; i < value.length; i++) {
            var s = {}
            s['name']=value[i]['label']
            s['key']=value[i]['value']
            s['color']=color[i]
            s['index']=i
            // s['date']=JSON.stringify(this.dateValue)
            s['title']=""
            arr.push(s)
          }
          this.show_items=arr
        }
      },
      monitor_select2(value,id){
        if(value.length>10){
          layer.msg('最多只展示10个监控项！')
          return false;
          value.pop();
        }
        if(value.length>0){
          this.is_show2=true
        }else{
          this.is_show2=false
        }
        var layout = this.layout
        var length = layout.length;
        var now = []
        for (var i = 0; i < length; i++) {
          if(layout[i]['i']==id){
            now = layout[i]
          }
        }
        // 颜色
        var colors = now['option']['color']

        // 图例
        var legend = now['option']['legend']['data2']
        var monitors = String(now.monitors).split('_');
        var ret = []
        for (var i = 0; i < monitors.length; i++) {
          ret.push(Number(monitors[i]))
        }
        // 选中项
        var monitors_it = ret

        var color = this.color_arr2
        var items = this.show_items2
        var data = this.monitor_items

        // 删除事件
        if(value.length<items.length){
          var arr = []
          for (var i =  0; i < items.length; i++) {
            for(var j = 0; j < value.length; j++){
              if(items[i]['key']==value[j]['value']){
                arr.push(items[i])
              }
            }
          }
          this.show_items2=arr
        }else{
          var arr = []
          for (var i =  0; i < value.length; i++) {
            var s = {}
            s['name']=value[i]['label']
            s['key']=value[i]['value']
            
            s['index']=i
            var is_true = 0
            // s['date']=JSON.stringify(this.dateValue)
            for (var j =  0; j < monitors_it.length; j++) {
              if(monitors_it[j]==value[i]['value']){
                is_true = 1
              }
            }
            if(is_true==1){
              s['color']=colors[i]
              s['title']=legend[i]
            }else{
              s['color']=color[i]
              s['title']=""
            }
            arr.push(s)
          }
          this.show_items2=arr
        }
      },
      // 删除仪表盘
      del(id){
        var that = this
        var layout = this.layout
        layer.open({
          title:"提示信息",
          type: 1, 
          btn: ['确定', '取消'],
          content: '<span>&nbsp;&nbsp;&nbsp;&nbsp;确定删除？</span>',
          yes: function(index){
            layer.close(index);
            var length = layout.length;
            for (var i = 0; i < length; i++) {
              if(layout[i]['i']==id){
                if (i == 0) {
                    layout.shift(); //删除并返回数组的第一个元素
                    that.is_show_views()
                    return layout;
                }
                else if (i == length - 1) {
                    layout.pop();  //删除并返回数组的最后一个元素
                    that.is_show_views()
                    return layout;
                }
                else {
                    layout.splice(i, 1); //删除下标为i的元素
                    that.is_show_views()
                    return layout;
                }
              }
            }
            that.layout = layout
            that.is_show_views()
          },
        });
        that.save_btn=true
      },
      is_show_views(){
        var layout = this.layout
        this.is_show_view = layout.length
      },
      // 编辑仪表盘
      update(id){
        var that = this
        var layoutMap = that.layoutMap
        that.s_id = id
        var layout = that.layout
        var length = layout.length;
        var now = []
        for (var i = 0; i < length; i++) {
          if(layout[i]['i']==id){
            now = layout[i]
          }
        }
        // 时间
        var is_start = now.is_start
        var is_end = now.is_end
        if(is_start==1&&is_end==1){
          var start_time = start_day
          var end_time = end_day
        }else if(is_end==1&&is_start==0){
          var start_time = now.s_time
          var end_time = end_day
        }else if(is_start==1&&is_end==0){
          var start_time = start_day
          var end_time = now.e_time
        }else{
          var start_time = now.s_time
          var end_time = now.e_time
        }
        var monitors = String(now.monitors).split('_');
        var ret = []
        for (var i = 0; i < monitors.length; i++) {
          ret.push(Number(monitors[i]))
        }
        // 选中项
        var monitors_it = ret
        var items = that.monitor_items
        var names = []
        items.forEach((item,index)=>{
          for (var i =0; i <monitors_it.length; i++) {
            if (item['item_id'] == monitors_it[i]) {
              names.push(item['name'])
            }
          }
        })
        that.monitors = monitors_it
        // 名称
        that.names2 = now.names
        // 颜色
        var colors = now['option']['color']
        // 图例
        var legend = now['option']['legend']['data2']
        // 时间
        that.dateValue2 = [start_time,end_time]
        if(legend.length>0){
          that.is_show2=true
        }

        var show_items2 = []
        for (var i = 0; i < legend.length; i++) {
          var s = {}
          var k = {}
          s['name']=names[i]
          s['key']=monitors_it[i]
          s['color']=colors[i]
          s['index']=monitors_it[i]
          s['title']=legend[i]
          show_items2.push(s)
        }
        that.show_items2 = show_items2
        layer.open({
          title: '编辑',
          type: 1, 
          area: ['550px','400px'],
          maxmin:true,
          btn: ['确定','取消'],
          yes: function(ind){

            var host_id = that.$route.query.id
            var cid = that.$route.query.cid
            var data_info = JSON.stringify(that.show_items2)
            var data_arr = that.show_items2
            if(data_arr.length==0){
              layer.msg('请选择监控项')
              return false
            }
            var lo = layer.load(2);
            var section = that.dateValue2
            var s_time = ""
            var e_time = ""

            if(section.length>0){
              var s_time = section[0]
              var e_time = section[1]
            }

            var data = {data:data_info,host_id:host_id,s_time:s_time,e_time:e_time,cid:cid}
            axios.request({
              url: '/tools/v1/zabbix/dashboard/',
              method: 'post',
              data
            }).then(res => {
              
              var index = res.data.index1
              var is_start = res.data.is_start
              var is_end = res.data.is_end
              var monitors = res.data.index
              var names = that.chart_name2
              var status = 0
              if(layout.length>=0){
                for (var i = 0; i < layout.length; i++) {
                  if(layout[i]['i']==index){
                    status=1
                  }
                }
              }
              // if(status==1){
              //   layer.msg('已存在相同监控数据')
              //   return false
              // }
              // 图表数据
              var ids = 'm'+index
              var colors = res.data.colors
              var legend = res.data.legend
              var leg = res.data.leg
              var server = res.data.server
              var x = res.data.x
              var units = res.data.units
              let option = {
                  title:{},
                  color:colors,
                  tooltip: {
                      trigger: 'axis',
                      axisPointer: {
                          type: 'cross',
                          label: {
                              backgroundColor: '#6a7985'
                          }
                      },
                  },
                  legend: {
                      data: legend,
                      data2: leg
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
                      containLabel: 'true'
                  },
                  xAxis: [
                      {
                          type: 'category',
                          boundaryGap: 'false',
                          data: x
                      }
                  ],
                  yAxis: [
                      {
                          type: 'value'
                      }
                  ],
                  series: server
              };
              for (var i = 0; i < length; i++) {
                if(layout[i]['i']==id){
                  layout[i]['i'] = index
                  layout[i]['ids'] = 'm'+index
                  layout[i]['idsL'] = 'l'+index
                  layout[i]['names'] = names
                  layout[i]['option'] = option
                  layout[i]['s_time'] = s_time
                  layout[i]['e_time'] = e_time
                  layout[i]['monitors'] = monitors
                  layout[i]['is_start'] = is_start
                  layout[i]['is_end'] = is_end
                }
              }
              layer.close(lo);
              layer.close(ind);
              that.layout=layout
              
              that.show_items2=[]
              // that.names2=""
              // that.chart_name2=""
              
              that.is_show2 = false
              that.$refs.monitor_sel.clearSingleSelect()
              that.monitors=""
              that.dateValue2=[start_day, end_day]
              setTimeout(() => {
                that.charts(ids,option)
              },500)
              that.save_btn=true
            })
          },
          content: $('#u_setting') //这里content是一个普通的String
        });
      },
      // 设置仪表盘
      setting () {
        var that = this
        var layout = this.layout
        var layoutMap = this.layoutMap
        layer.open({
          title: '仪表盘设置',
          type: 1, 
          area: ['550px','400px'],
          maxmin:true,
          btn: ['添加构件'],
          yes: function(ind){
            var data_info = JSON.stringify(that.show_items)
            var data_arr = that.show_items
            if(data_arr.length==0){
              layer.msg('请选择监控项')
              return false
            }
            var section = that.dateValue
            var s_time = ""
            var e_time = ""

            if(section.length>0){
              var s_time = section[0]
              var e_time = section[1]
            }
            if(that.show_items.length<=0){
              return false
            }
            that.save_btn=true
            var host_id = that.$route.query.id
            var cid = that.$route.query.cid

            var data = {data:data_info,host_id:host_id,s_time:s_time,e_time:e_time,cid:cid}
            axios.request({
              url: '/tools/v1/zabbix/dashboard/',
              method: 'post',
              data
            }).then(res => {
              var index = res.data.index1
              var is_start = res.data.is_start
              var is_end = res.data.is_end
              var monitors = res.data.index
              var names = that.chart_name
              var status = 0
              if(layout.length>=0){
                for (var i = 0; i < layout.length; i++) {
                  if(layout[i]['i']==index){
                    status=1
                  }
                }
              }
              if(status==1){
                layer.msg('已存在相同监控数据')
                return false
              }
              // 宽高
              var itemW = 1;
              var itemH = 1;
              // 图表数据
              var ids = 'm'+index
              var colors = res.data.colors
              var legend = res.data.legend
              var leg = res.data.leg
              var server = res.data.server
              var x = res.data.x
              var units = res.data.units
              let option = {
                  title:{},
                  color:colors,
                  tooltip: {
                      trigger: 'axis',
                      axisPointer: {
                          type: 'cross',
                          label: {
                              backgroundColor: '#6a7985'
                          }
                      },
                      // formatter: function (c) {
                      //   var res = "<div><p>"  + c[0].name + "</p></div>";
                      //   c.forEach((item,index)=>{
                      //     var unit = units[index]
                      //     if (item['data'] !== undefined) {
                      //         res +=
                      //           "<p>" + item.marker  + item.seriesName + ":" + item.data +" "+unit+ "</p>";
                      //       }
                      //   })
                      //   return res 
                      // },
                  },
                  legend: {
                      data: legend,
                      data2: leg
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
                      containLabel: 'true'
                  },
                  xAxis: [
                      {
                          type: 'category',
                          boundaryGap: 'false',
                          data: x
                      }
                  ],
                  yAxis: [
                      {
                          type: 'value'
                      }
                  ],
                  series: server
              };
              var addItem = {
                "x": 0,
                "y": layoutMap.length,
                "w": 1,
                "h": 1,
                "i": index,
                "ids": 'm'+index,
                "idsL": 'l'+index,
                "names":names,
                "option":option,
                "s_time":s_time,
                "e_time":e_time,
                "monitors":monitors,
                "is_start":is_start,
                "is_end":is_end,
              };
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
                        // "i": parseInt(that.layout[that.layout.length-1].i)+1
                        "i": index,
                        "ids": 'm'+index,
                        "idsL": 'l'+index,
                        "names":names,
                        "option":option,
                        "s_time":s_time,
                        "e_time":e_time,
                        "monitors":monitors,
                        "is_start":is_start,
                        "is_end":is_end,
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
                    for(let i = 0 ;i < that.layoutColNum ; i++){
                      that.layoutMap[addItem.y+itemR][i] = 0;
                    }
                  }
                  // 标记点
                  that.layoutMap[addItem.y+itemR][addItem.x+itemC] = 1;
                }
              }
              that.layout.push(addItem);
              layer.close(ind);
              that.show_items=[]
              that.names=""
              that.chart_name=""
              that.is_show = false
              that.$refs.monitor_sel.clearSingleSelect()
              that.model12=""
              that.dateValue=[start_day, end_day]
              that.is_show_views()
              setTimeout(() => {
                that.charts(ids,option)
              },500)
            });
          },
          content: $('#setting') //这里content是一个普通的String
        });
        
      },
      // 统计图
      charts(ids,option){
        let chart = echarts.init(document.getElementById(ids));
        // 设置图表的参数
        chart.setOption(option,true);
      },
      // 保存仪表盘
      save(){
        var that = this
        layer.open({
          title:"提示信息",
          type: 1, 
          btn: ['确定', '取消'],
          content: '<span>&nbsp;&nbsp;&nbsp;&nbsp;确定保存仪表盘？</span>',
          yes: function(index){
            layer.close(index);
            
            var arr = that.layout
            for (var i = 0; i < arr.length; i++) {
              arr[i]['moved']="false"
            }
            var data_info = JSON.stringify(arr)
            var host_id = that.$route.query.id
            var cid = that.$route.query.cid
            var data = {data:data_info,host_id:host_id,cid:cid}
            axios.request({
              url: '/tools/v1/zabbix/save/',
              method: 'post',
              data
            }).then(res => {
              var msg = res.data.code
              if(msg==0){
                that.$Message.success('保存成功')
                that.save_btn=false
              }else{
                that.$Message.error('保存失败')
              }
            });
          },
        });
      },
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
        this.save_btn=true
          // console.log("MOVED i=" + i + ", X=" + newX + ", Y=" + newY);
      },
      // 调整大小后的事件
      resizedEvent: function(i, newH, newW, newHPx, newWPx){
        this.save_btn=true
          // console.log("RESIZED i=" + i + ", H=" + newH + ", W=" + newW + ", H(px)=" + newHPx + ", W(px)=" + newWPx);
      },
      rnd: function (m,n) {
        return (Math.random()*(m-n+1)+n)|0;
      }
    },
    mounted(){
      this.getItems()
      this.color()
      this.getDashboard()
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
        width: 280px;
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