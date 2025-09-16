<style>
  .box{
    display:flex;
    align-items:center;
    margin-left:40%;
  }
  .line{
    border-top:1px solid #000;
    flex-grow:1;
  }
  .text{
    margin:0 10px;
  }
  .card {
    margin-bottom:15px;
    border-radius:2px;
    background-color:#fff;
    border:1px solid #e8eaec;
    box-shadow:0 1px 2px 0 rgba(0,0,0,.05)
  }
  .card:last-child {
    margin-bottom:0
  }
  .card-header {
    position:relative;
    height:88px;
    line-height:42px;
    padding:0 15px;
    border-bottom:1px solid #f6f6f6;
    color:#fff;
    border-radius:2px 2px 0 0;
    font-size:14px;
    background-color:#2e95df;
  }
  .card-body {
    position:relative;
    padding:10px 15px;
    line-height:24px;
    height: 370px;
  }
  .cost-summary-row{
    display: flex;
    margin-top: 4px;
  }
  .cost-item{
    margin-right: 50px;
    font-size: 15px;
  }
  .col-body {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 240px;
    font-size: 12px;
  }
  .empty-text text-muted{
    height: 172px;
    justify-content: center;
    align-items: center;
    display: flex;
  }
</style>
<template>
  <div>
    <Row :gutter="10">
      <i-col :md="24" :lg="24" style="margin-bottom: 10px;">
        <Row :gutter="10" style="background:#fff;padding:20px;border:1px solid #eee;border-radius:5px;">
          <div class="search-con search-con-top" style="margin-left: 5px;">
            资产名：
            <Select v-model="searchKey" @on-change="changeSearch" class="search-col" placeholder="请选择资产名">
              <Option v-for="item in idc_items" v-if="item.title !== ''" :value="item.id" :key="`search-col-${item.id}`">{{ item.title }}</Option>
            </Select>&nbsp;
            <Select v-model="yearKey" class="search-col" style="width:100px" placeholder="请选择年份">
              <Option v-for="item in year_list" :value="item.id" :key="`search-col-${item.id}`">{{ item.title }}</Option>
            </Select>&nbsp;
            <Select v-model="monthKey" class="search-col" style="width:100px" placeholder="请选择月份">
              <Option v-for="item in month_list" :value="item.id" :key="`search-col-${item.id}`">{{ item.title }}</Option>
            </Select>&nbsp;
            <Button @click="handleSearch" class="search-btn" type="primary">搜索</Button>
            <!-- <Button @click="handleSearch" class="search-btn" type="primary">重置</Button> -->
            <Button type="primary" class="search-btn" @click="exportData(2)">
              <Icon type="ios-download-outline"></Icon>导出数据(PDF)
            </Button>
          </div>
          <div v-show="is_show">
            <i-col :md="24" :lg="8" style="margin-bottom: 10px;">
              <Card >
                <p slot="title">
                  <Icon type="md-calendar" />
                  每月成本支出规模
                </p>
                <div id="spend" :style="{width: '100%', height: '240px'}"></div>
                <Spin fix v-if="one_show1">
                  <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                  <div>Loading</div>
                </Spin>
              </Card>
            </i-col>
            <i-col :md="48" :lg="16" style="margin-bottom: 10px;">
              <Card >
                <p slot="title">
                  <Icon type="logo-usd" />
                  后付费成本支出（公有云）
                </p>
                <div class="box">
                  <span class="text">{{yesterday}} 元<br><span style="color:#808695">昨日支出</span></span>
                  <Divider type="vertical" />
                  <span class="text">{{today}} 元<br><span style="color:#808695">今日支出</span></span>
                  <Divider type="vertical" />
                  <span class="text">{{all}} 元<br><span style="color:#808695">本月支出</span></span>
                </div>
                <div id="pay" :style="{width: '100%', height: '193px'}"></div>
                <Spin fix v-if="one_show2">
                  <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                  <div>Loading</div>
                </Spin>
              </Card>
            </i-col>
          </div>
          <!-- <i-col :md="24" :lg="8" style="margin-bottom: 10px;">
            <Card >
              <p slot="title">
                <Icon type="logo-buffer" />
                成本优化
              </p>
            </Card>
          </i-col> -->
        </Row>
      </i-col>
      <i-col :md="24" :lg="24" style="margin-bottom: 10px;">
        <Row :gutter="10" style="background:#fff;padding:20px;border:1px solid #eee;border-radius:5px;">
          <div class="card" v-show="al_show">
            <div class="card-header">
              <Icon custom="icon iconfont icon-aliyun" size="20" /><span style="margin-left:10px;font-size:15px;">阿里云</span><br>
              <div class="cost-summary-row">
                <div class="cost-item">规模成本：
                  <span>{{aly_all}}</span>元/月
                </div>
                <div class="cost-item">后付费支出：{{a_yesterday}} 元（昨日）/
                  <span>{{a_today}}</span>元（今日）
                </div>
              </div>
            </div>
            <div class="card-body">
              <Col span="12">
                <Card shadow>
                  <p slot="title">成本支出规模(月)</p>
                  <div id="aly" :style="{width: '100%', height: '240px'}"></div>
                  <Spin fix v-if="a_show1">
                    <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                    <div>Loading</div>
                  </Spin>
                </Card>
              </Col>
              <Col span="12" >
                <Card shadow>
                  <p slot="title">后付费支出(月)</p>
                  <div class="box">
                    <span class="text">{{a_yesterday}} 元<br><span style="color:#808695">昨日支出</span></span>
                    <Divider type="vertical" />
                    <span class="text">{{a_today}} 元<br><span style="color:#808695">今日支出</span></span>
                    <Divider type="vertical" />
                    <span class="text">{{a_all}} 元<br><span style="color:#808695">本月支出</span></span>
                  </div>
                  <div id="aly_pay" :style="{width: '100%', height: '193px'}"></div>
                  <Spin fix v-if="a_show2">
                    <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                    <div>Loading</div>
                  </Spin>
                </Card>
              </Col>
            </div>
          </div>
          
          <div class="card" v-show="qq_show">
            <div class="card-header">
              <Icon custom="icon iconfont icon-tengxunyun" size="25" /><span style="margin-left:10px;font-size:15px;">腾讯云</span><br>
              <div class="cost-summary-row">
                <div class="cost-item">规模成本：
                  <span>{{qq_all}}</span>元/月
                </div>

              </div>
            </div>
            <div class="card-body">
              <Col span="12">
                <Card shadow>
                  <p slot="title">成本支出规模(月)</p>
                  <div id="qq" :style="{width: '100%', height: '240px'}"></div>
                  <Spin fix v-if="q_show">
                    <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                    <div>Loading</div>
                  </Spin>
                </Card>
              </Col>
              <Col span="12" >
                <Card shadow>
                  <p slot="title">后付费支出(月)</p>
                  <div class='col-body'>
                    <div class="empty-text text-muted" style='color:#A9A9A9;'>腾讯云账户暂不支持后付费消费分析</div>
                  </div>
                  <!-- <div id="qq_pay" :style="{width: '100%', height: '193px'}"></div> -->
                </Card>
              </Col>
            </div>
          </div>

          <div class="card" v-show="hw_show">
            <div class="card-header">
              <Icon custom="icon iconfont icon-huaweiyun-danti" size="25" /><span style="margin-left:10px;font-size:15px;">华为云</span><br>
              <div class="cost-summary-row">
                <div class="cost-item">规模成本：
                  <span>{{hw_all}}</span>元/月
                </div>
              </div>
            </div>
            <div class="card-body">
              <Col span="12">
                <Card shadow>
                  <p slot="title">成本支出规模(月)</p>
                  <div id="hw" :style="{width: '100%', height: '240px'}"></div>
                  <Spin fix v-if="h_show"> 
                    <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                    <div>Loading</div>
                  </Spin>
                </Card>
              </Col>
              <Col span="12" >
                <Card shadow>
                  <p slot="title">后付费支出(月)</p>
                  <div class='col-body'>
                    <div class="empty-text text-muted" style='color:#A9A9A9;'>华为云账户暂不支持后付费消费分析</div>
                  </div>
                </Card>
              </Col>
            </div>
          </div>

          <div class="card" v-show="aws_show">
            <div class="card-header">
              <Icon custom="icon iconfont icon-aws" size="25" /><span style="margin-left:10px;font-size:15px;">AWS</span><br>
              <div class="cost-summary-row">
                <div class="cost-item">规模成本：
                  <span>{{aws_all}}</span>元/月
                </div>
                
              </div>
            </div>
            <div class="card-body">
              <Col span="12">
                <Card shadow>
                  <p slot="title">成本支出规模(月)</p>
                  <div id="aws" :style="{width: '100%', height: '240px'}"></div>
                </Card>
              </Col>
              <Col span="12" >
                <Card shadow>
                  <p slot="title">后付费支出(月)</p>
                  <div class='col-body'>
                    <div class="empty-text text-muted" style='color:#A9A9A9;'>AWS账户暂不支持后付费消费分析</div>
                  </div>
                </Card>
              </Col>
            </div>
          </div>
        </Row>
      </i-col>
    </Row>
  </div>
</template>

<script>
var rateChart;
var myChart;
var alyChart;
var alypostChart;
var qqChart;
var hwChart;
import {getBill,getPostpay,getAlypay,getAlypostpay,getQqpay,getHwpay,getIdclist,getConfiginfo } from "@/api/cmdb2/server.js";
export default {
  data () {
    return {
      one_show1:true,
      one_show2:true,
      a_show1:true,
      a_show2:true,
      q_show:true,
      h_show:true,
      tagTreeData: [],
      idc_items:[
        {
          'title':'所有',
          'id':0
        }
      ],
      year_list:[
        {
          'title':'2020',
          'id':2020
        }
      ],
      month_list:[
        {
          'title':'1月',
          'id':1
        },
        {
          'title':'2月',
          'id':2
        },
        {
          'title':'3月',
          'id':3
        },
        {
          'title':'4月',
          'id':4
        },
        {
          'title':'5月',
          'id':5
        },
        {
          'title':'6月',
          'id':6
        },
        {
          'title':'7月',
          'id':7
        },
        {
          'title':'8月',
          'id':8
        },
        {
          'title':'9月',
          'id':9
        },
        {
          'title':'10月',
          'id':10
        },
        {
          'title':'11月',
          'id':11
        },
        {
          'title':'12月',
          'id':12
        },
      ],
      yesterday:'0.00',
      today:'0.00',
      all:'0.00',
      searchKey:"",
      yearKey:"",
      monthKey:"",
      a_yesterday:'0.00',
      a_today:'0.00',
      a_all:'0.00',
      aly_all:'0.00',
      qq_all:'0.00',
      hw_all:'0.00',
      aws_all:'0.00',
      is_show:true,
      al_show:true,
      qq_show:true,
      hw_show:true,
      aws_show:true,
      type:'',
      id:'0'
    }
  },
  methods: {
    getConfiginfo(key) {
      getConfiginfo(this.id).then(res => {
        if (res.data.code === 0) {
          let type = res.data.data;
          this.type=type
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 搜索框选中事件
    changeSearch(data){
      this.id = data
      this.getConfiginfo()
    },

    // getYear(){
    //   let myDate = new Date();
    //   let tYear = myDate.getFullYear();

    //   let list = []
    //   for (var i = 3; i >= 0; i--) {
    //     year = tYear - i
    //     arr = {}
    //     arr['title'] = year
    //     arr['id'] = year
    //     list.push(arr)
    //   }
    //   this.year_list = list
    // },
    // 获取本月总账单
    getBill(year,month) {
      getBill(year,month).then(res => {
        if (res.data.code === 0) {
          let list = res.data.data[0];
          this.initEchart(list.machine,list.cdn,list.oss,list.all)
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    //获取资产列表
    getIdclist(key) {
      getIdclist(key).then(res => {
        if (res.data.code === 0) {
          let list = res.data.data;
          this.idc_items=res.data.data
          this.year_list=res.data.year
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    setDefaultSearchKey () {
      var myDate = new Date();
      var tYear = myDate.getFullYear();
      var tMonth = myDate.getMonth()+1;

      this.searchKey = 
        this.idc_items[0].id 
      this.yearKey = 
        Number(tYear)
      this.monthKey = 
        this.month_list[(Number(tMonth)-1)].id 
    },
    // 获取本月后付费总计
    getPostpay(year,month) {
      getPostpay(year,month).then(res => {
        if (res.data.code === 0) {
          let chartName=[]
          let chartValue=[]
          
          let list = res.data.data;
          for (let i = 0; i < list.length; i++) {
            var name = list[i].title;
            var value = Number(list[i].count).toFixed(2);
            // value = value.toFixed(2)
            chartName.push(name);
            chartValue.push(value);
          }
          this.costEchart(chartName,chartValue)
          this.yesterday =  Number(res.data.yesterday).toFixed(2);
          this.today =  Number(res.data.today).toFixed(2);
          this.all =  Number(res.data.all).toFixed(2);
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 每月成本支出规模
    initEchart(machine,cdn,oss,all) {
      // if(all == 0){
      all = Number(all).toFixed(2)
      // }
      if (myChart != null && myChart != "" && myChart != undefined) {
          myChart.dispose();//销毁
      }
      //获取DOM节点并初始化
      let myChart = echarts.init(document.getElementById('spend'));
      let option = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              orient: 'vertical',
              right: 5,
              top:100,
              data: ['主机', 'CDN', '对象储存']
          },
          graphic: [{　　　　　　　　　　　　　
              type: 'text',
              left: '31%',　　　　　　　　　　
              top: '44%',
              style: {　　　　　　　　　　　　　　　　
                  text: [all,'元/月'].join('\n\n'),
                  textAlign: 'center',
                  fill: '#000',　　　　　　　　//文字的颜色
                  width: 30,
                  height: 30,
                  fontSize: 18,
                  color: "#4d4f5c",
                  fontFamily: "Microsoft YaHei"
              }
          }, 
          // {
          //     type: 'text',
          //     left: '31%',
          //     top: '53%',
          //     style: {
          //         text: '元/月',
          //         textAlign: 'center',
          //         fill: '#999',
          //         width: 30,
          //         height: 30,
          //         fontSize: 18,
          //     }
          // }
          ],
          color: ['#1790cf','#FF0033','#66CC66'], 
          series: [
              {
                  name: '成本支出',
                  type: 'pie',
                  center : [ '35%', '50%' ],
                  radius: ['50%', '70%'],
                  avoidLabelOverlap: false,
                  label: {
                      show: false,
                      position: 'center'
                  },
                  emphasis: {
                      label: {
                          show: true,
                          fontSize: '30',
                          fontWeight: 'bold'
                      }
                  },
                  labelLine: {
                      show: false
                  },
                  data: [
                      {value: machine, name: '主机',label: { show: false }},
                      {value: cdn, name: 'CDN',label: { show: false }},
                      {value: oss, name: '对象储存',label: { show: false }},
                  ]
              }
          ]
      };
      // 设置图表的参数
      myChart.setOption(option,true);
      this.one_show1=false
    },
    // 后付费成本支出
    costEchart(chartName,chartValue){
      if (rateChart != null && rateChart != "" && rateChart != undefined) {
          rateChart.dispose();//销毁
      }
      let rateChart = echarts.init(document.getElementById('pay'));
      let option = {
          color: '#1790cf',
          xAxis: {
              // show: false,
              type: 'category',
              data: chartName
          },
          yAxis: {
              type: 'value',
              axisLine:{
                  show:false
              },
              axisTick:{ show:false },
              splitLine:{ 
                show:true, 
                lineStyle:{ type:'dashed'}
              } 
          },
          tooltip: {
              trigger: 'axis',
              axisPointer:{
                  type:'none'
              },
              formatter: function(params){
                let res= '<div><span>'+params[0].axisValue+'日支出：</span>'+params[0].data+'元</div>';
                return res
              }
          },
          series: [{
              name: '成本支出',
              data: chartValue,
              type: 'bar',
              showBackground: false,
              backgroundStyle: {
                  color: 'rgba(220, 220, 220, 0.8)'
              }
          }]
      };
      rateChart.setOption(option,true);
      this.one_show2=false
    },
    // 阿里云本月账单
    getAlypay(year,month) {
      getAlypay(year,month,this.id).then(res => {
        if (res.data.code === 0) {
          let aly_list = res.data.data[0];
          this.aly_all = aly_list.all
          this.alyEchart(aly_list.machine,aly_list.cdn,aly_list.oss,aly_list.all)
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 腾讯云本月账单
    getQqpay(year,month) {
      getQqpay(year,month,this.id).then(res => {
        if (res.data.code === 0) {
          let qq_list = res.data.data[0];
          this.qq_all = qq_list.all
          this.qqEchart(qq_list.machine,qq_list.cdn,qq_list.oss,qq_list.all)
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 华为云本月账单
    getHwpay(year,month) {
      getHwpay(year,month,this.id).then(res => {
        if (res.data.code === 0) {
          let hw_list = res.data.data[0];
          this.hw_all = hw_list.all
          this.hwEchart(hw_list.machine,hw_list.cdn,hw_list.oss,hw_list.all)
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 阿里云
    alyEchart(machine,cdn,oss,all) {
      // if(all == 0){
      all = Number(all).toFixed(2)
      // }
      if (alyChart != null && alyChart != "" && alyChart != undefined) {
          alyChart.dispose();//销毁
      }
      //获取DOM节点并初始化
      let alyChart = echarts.init(document.getElementById('aly'));
      let option = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              orient: 'vertical',
              right: 40,
              top:100,
              data: ['主机', 'CDN', '对象储存']
          },
          graphic: [{　　　　　　　　　　　　　
              type: 'text',
              left: '32%',　　　　　　　　　　
              top: '44%',
              style: {　　　　　　　　　　　　　　　　
                  text: [all,'元/月'].join('\n\n'),
                  textAlign: 'center',
                  fill: '#000',　　　　　　　　//文字的颜色
                  width: 30,
                  height: 30,
                  fontSize: 18,
                  color: "#4d4f5c",
                  fontFamily: "Microsoft YaHei"
              }
          }, 
          // {
          //     type: 'text',
          //     left: '32%',
          //     top: '53%',
          //     style: {
          //         text: '元/月',
          //         textAlign: 'center',
          //         fill: '#999',
          //         width: 30,
          //         height: 30,
          //         fontSize: 18,
          //     }
          // }
          ],
          color: ['#1790cf','#FF0033','#66CC66'], 
          series: [
              {
                  name: '成本支出',
                  type: 'pie',
                  center : [ '35%', '50%' ],
                  radius: ['50%', '70%'],
                  avoidLabelOverlap: false,
                  label: {
                      show: false,
                      position: 'center'
                  },
                  emphasis: {
                      label: {
                          show: true,
                          fontSize: '30',
                          fontWeight: 'bold'
                      }
                  },
                  labelLine: {
                      show: false
                  },
                  data: [
                      {value: machine, name: '主机',label: { show: false }},
                      {value: cdn, name: 'CDN',label: { show: false }},
                      {value: oss, name: '对象储存',label: { show: false }},
                  ]
              }
          ]
      };
      // 设置图表的参数
      alyChart.setOption(option,true);
      this.a_show1=false
    },
    // 腾讯云
    qqEchart(machine,cdn,oss,all) {
      // if(all == 0){
      all = Number(all).toFixed(2)
      // }
      if (qqChart != null && qqChart != "" && qqChart != undefined) {
          qqChart.dispose();//销毁
      }
      //获取DOM节点并初始化
      let qqChart = echarts.init(document.getElementById('qq'));
      let option = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              orient: 'vertical',
              right: 40,
              top:100,
              data: ['主机', 'CDN', '对象储存']
          },
          graphic: [{　　　　　　　　　　　　　
              type: 'text',
              left: '32%',　　　　　　　　　　
              top: '44%',
              style: {　　　　　　　　　　　　　　　　
                  text: [all,'元/月'].join('\n\n'),
                  textAlign: 'center',
                  fill: '#000',　　　　　　　　//文字的颜色
                  width: 30,
                  height: 30,
                  fontSize: 18,
                  color: "#4d4f5c",
                  fontFamily: "Microsoft YaHei"
              }
          }, 
          // {
          //     type: 'text',
          //     left: '32%',
          //     top: '53%',
          //     style: {
          //         text: '元/月',
          //         textAlign: 'center',
          //         fill: '#999',
          //         width: 30,
          //         height: 30,
          //         fontSize: 18,
          //     }
          // }
          ],
          color: ['#1790cf','#FF0033','#66CC66'], 
          series: [
              {
                  name: '成本支出',
                  type: 'pie',
                  center : [ '35%', '50%' ],
                  radius: ['50%', '70%'],
                  avoidLabelOverlap: false,
                  label: {
                      show: false,
                      position: 'center'
                  },
                  emphasis: {
                      label: {
                          show: true,
                          fontSize: '30',
                          fontWeight: 'bold'
                      }
                  },
                  labelLine: {
                      show: false
                  },
                  data: [
                      {value: machine, name: '主机',label: { show: false }},
                      {value: cdn, name: 'CDN',label: { show: false }},
                      {value: oss, name: '对象储存',label: { show: false }},
                  ]
              }
          ]
      };
      // 设置图表的参数
      qqChart.setOption(option,true);
      this.q_show=false
    },
    // 华为云
    hwEchart(machine,cdn,oss,all) {
      // if(all == 0){
      all = Number(all).toFixed(2)
      // }
      if (hwChart != null && hwChart != "" && hwChart != undefined) {
          hwChart.dispose();//销毁
      }
      //获取DOM节点并初始化
      let hwChart = echarts.init(document.getElementById('hw'));
      let option = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              orient: 'vertical',
              right: 40,
              top:100,
              data: ['主机', 'CDN', '对象储存']
          },
          graphic: [{　　　　　　　　　　　　　
              type: 'text',
              left: '32%',　　　　　　　　　　
              top: '44%',
              style: {　　　　　　　　　　　　　　　　
                  text: [all,'元/月'].join('\n\n'),
                  textAlign: 'center',
                  fill: '#000',　　　　　　　　//文字的颜色
                  width: 30,
                  height: 30,
                  fontSize: 18,
                  color: "#4d4f5c",
                  fontFamily: "Microsoft YaHei"
              }
          }, 
          // {
          //     type: 'text',
          //     left: '32%',
          //     top: '53%',
          //     style: {
          //         text: '元/月',
          //         textAlign: 'center',
          //         fill: '#999',
          //         width: 30,
          //         height: 30,
          //         fontSize: 18,
          //     }
          // }
          ],
          color: ['#1790cf','#FF0033','#66CC66'], 
          series: [
              {
                  name: '成本支出',
                  type: 'pie',
                  center : [ '35%', '50%' ],
                  radius: ['50%', '70%'],
                  avoidLabelOverlap: false,
                  label: {
                      show: false,
                      position: 'center'
                  },
                  emphasis: {
                      label: {
                          show: true,
                          fontSize: '30',
                          fontWeight: 'bold'
                      }
                  },
                  labelLine: {
                      show: false
                  },
                  data: [
                      {value: machine, name: '主机',label: { show: false }},
                      {value: cdn, name: 'CDN',label: { show: false }},
                      {value: oss, name: '对象储存',label: { show: false }},
                  ]
              }
          ]
      };
      // 设置图表的参数
      hwChart.setOption(option,true);
      this.h_show=false
    },
    // 阿里云后付费
    getAlypostpay(year,month) {
      getAlypostpay(year,month,this.id).then(res => {
        if (res.data.code === 0) {
          let chartName=[]
          let chartValue=[]
          
          let aly_list = res.data.data;
          for (let i = 0; i < aly_list.length; i++) {
            var name = aly_list[i].title;
            var value = Number(aly_list[i].count).toFixed(2);
            chartName.push(name);
            chartValue.push(value);
          }
          this.alypayEchart(chartName,chartValue)
          this.a_yesterday =  Number(res.data.yesterday).toFixed(2);
          this.a_today =  Number(res.data.today).toFixed(2);
          this.a_all =  Number(res.data.all).toFixed(2);
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 阿里云后付费
    alypayEchart(chartName,chartValue){
      if (alypostChart != null && alypostChart != "" && alypostChart != undefined) {
          alypostChart.dispose();//销毁
      }
      let alypostChart = echarts.init(document.getElementById('aly_pay'));
      let option = {
          color: '#1790cf',
          xAxis: {
              // show: false,
              type: 'category',
              data: chartName
          },
          yAxis: {
              type: 'value',
              axisLine:{
                  show:false
              },
              axisTick:{ show:false },
              splitLine:{ 
                show:true, 
                lineStyle:{ type:'dashed'}
              } 
          },
          tooltip: {
              trigger: 'axis',
              axisPointer:{
                  type:'none'
              },
              formatter: function(params){
                let res= '<div><span>'+params[0].axisValue+'日支出：</span>'+params[0].data+'元</div>';
                return res
              }
          },
          series: [{
              name: '成本支出',
              data: chartValue,
              type: 'bar',
              showBackground: false,
              backgroundStyle: {
                  color: 'rgba(220, 220, 220, 0.8)'
              }
          }]
      };
      alypostChart.setOption(option,true);
      this.a_show2=false
    },
    // 搜索
    handleSearch () {
      // console.log(this.searchKey,this.yearKey,this.monthKey)
      if(this.searchKey==0){
        this.one_show1=true
        this.one_show2=true
        this.a_show1=true
        this.a_show2=true
        this.q_show=true
        this.h_show=true
        this.getBill(this.yearKey,this.monthKey)
        this.getPostpay(this.yearKey,this.monthKey)
        this.getAlypay(this.yearKey,this.monthKey)
        this.getQqpay(this.yearKey,this.monthKey)
        this.getHwpay(this.yearKey,this.monthKey)
        this.getAlypostpay(this.yearKey,this.monthKey)
        this.is_show=true
        this.al_show=true
        this.qq_show=true
        this.hw_show=true
        this.aws_show=true
      }else{
        this.is_show=false
        if(this.type=='阿里云'){
          this.al_show=true
          this.qq_show=false
          this.hw_show=false
          this.aws_show=false

          this.a_show1=true
          this.a_show2=true
          this.getAlypay(this.yearKey,this.monthKey)
          this.getAlypostpay(this.yearKey,this.monthKey)
        }else if(this.type=='腾讯云'){
          this.al_show=false
          this.qq_show=true
          this.hw_show=false
          this.aws_show=false

          this.q_show=true
          this.getQqpay(this.yearKey,this.monthKey)
        
        }else if(this.type=='华为云'){
          this.al_show=false
          this.qq_show=false
          this.hw_show=true
          this.aws_show=false

          this.h_show=true
          this.getHwpay(this.yearKey,this.monthKey)
       
        }else if(this.type=='AWS'){
          this.al_show=false
          this.qq_show=false
          this.hw_show=false
          this.aws_show=true
        }else{
          this.$Message.error('资产信息不存在');
        }
      }
      
    }
  },
  mounted () {
    this.$nextTick(() => {
      this.initEchart();
      this.costEchart();
      this.alyEchart();
      this.alypayEchart();
      this.qqEchart();
      this.hwEchart();
    });

    this.getBill();
    this.getPostpay();

    this.getAlypay();
    this.getAlypostpay();
    this.getQqpay();
    this.getHwpay();
    this.getIdclist();
    this.setDefaultSearchKey();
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
