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
    height: 400px;
    margin-top: 33px;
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
            <Button @click="handleSearch" class="search-btn" type="primary">搜索</Button>
            <Button type="primary" class="search-btn" @click="exportData(2)">
              <Icon type="ios-download-outline"></Icon>导出数据(PDF)
            </Button>
          </div>
          <div v-show="is_show">
            <i-col :md="48" :lg="16" style="margin-bottom: 10px;">
              <Card >
                <p slot="title">
                  <Icon type="logo-usd" />
                  消费趋势
                </p>
                <div v-if="all_hide">
                  <Spin fix>账户暂无产品消费数据</Spin>
                </div>
                <div id="all" :style="{width: '100%', height: '240px'}"></div>
                <Spin fix v-if="all_isshow1">
                  <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                  <div>Loading</div>
                </Spin>
              </Card>
            </i-col>
            <i-col :md="24" :lg="8" style="margin-bottom: 10px;">
              <Card >
                <p slot="title">
                  <Icon type="md-calendar" />
                  产品消费分布
                </p>
                <div v-if="all_hide">
                  <Spin fix>账户暂无产品消费数据</Spin>
                </div>
                <div id="all_pay" :style="{width: '100%', height: '240px'}">
                </div>
                <Spin fix v-if="all_isshow2">
                  <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                  <div>Loading</div>
                </Spin>
              </Card>
            </i-col>
          </div>
        </Row>
      </i-col>
      <i-col :md="24" :lg="24" style="margin-bottom: 10px;">
        <Row :gutter="10" style="background:#fff;padding:20px;border:1px solid #eee;border-radius:5px;">
          <div class="card" v-show="al_show">
            <div class="card-header">
              <Icon custom="icon iconfont icon-aliyun" size="20" /><span style="margin-left:10px;font-size:15px;">阿里云</span><br>
              <div class="cost-summary-row">
                <div class="cost-item">总计消费：
                  <span>{{al_all}}</span>元
                </div>
                <Button @click="change">切换</Button>
                <!-- <Button @click="img">预览</Button>
                <Button @click="hm">截图</Button> -->
              </div> 
              <div>
                <div id="aly_pdf" style="display: none">
                  <img src="" alt="" id="aly_img1" ><br>
                  <img src="" alt="" id="aly_img2" ><br>
                  <!-- <Table border show-summary :loading="loading" ref="al_tab"  :columns="columns_al_1" :data="data_al"></Table> -->
                  <!-- <Spin fix>
                    <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                    <div>Loading</div>
                  </Spin> -->
                </div>
                <div id="end" style="display: none">
                  <img src="" alt="" id="img" ><br>
                </div>
                <Dropdown style="float:right;margin-right:20px" @on-click="csvAly">
                  <Button type="primary">
                      导出
                      <Icon type="ios-download-outline"></Icon>
                  </Button>
                  <DropdownMenu slot="list">
                      <DropdownItem name="csv">CSV</DropdownItem>
                      <DropdownItem name="excel">Excel</DropdownItem>
                      <!-- <DropdownItem name="pdf">PDF</DropdownItem> -->
                  </DropdownMenu>
                </Dropdown>
              </div> 
            </div>
            <div class="card-body" >
              <div v-show="al_table">
                <div id="al_tab">
                  <Col span="24">
                    <Table border highlight-row show-summary :loading="loading" ref="al_tab" max-height="320" :columns="columns_al" :data="data_al"></Table>
                  </Col>
                </div>
              </div>
              <div v-show="al_chart">
                <Col span="12">
                  <div id="aly_sale">
                    <Card shadow >
                      <p slot="title">消费趋势</p>
                      <div v-if="aly_hide">
                        <Spin fix>账户暂无产品消费数据</Spin>
                      </div>
                      <div id="aly" :style="{width: '100%', height: '300px'}"></div>
                      <Spin fix v-if="al_isshow1">
                        <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                        <div>Loading</div>
                      </Spin>
                    </Card>
                  </div>
                </Col>
                <Col span="12">
                  <div ref="aly_pro">
                    <Card shadow >
                      <p slot="title">产品消费分布</p>
                      <div v-if="aly_hide">
                        <Spin fix>账户暂无产品消费数据</Spin>
                      </div>
                      <div id="aly_pay" :style="{width: '100%', height: '300px'}">
                      </div>
                      <Spin fix v-if="al_isshow2">
                        <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                        <div>Loading</div>
                      </Spin>
                    </Card>
                  </div>
                </Col>
              </div>
            </div>
          </div>
          
          <div class="card" v-show="qq_show">
            <div class="card-header">
              <Icon custom="icon iconfont icon-tengxunyun" size="25" /><span style="margin-left:10px;font-size:15px;">腾讯云</span><br>
              <div class="cost-summary-row">
                <div class="cost-item">规模成本：
                  <span>{{qq_all}}</span>元
                </div>
                <Button @click="qchange">切换</Button>
              </div>
              <div>
                <Dropdown style="float:right;margin-right:20px" @on-click="csvQq">
                  <Button type="primary">
                      导出
                      <Icon type="ios-download-outline"></Icon>
                  </Button>
                  <DropdownMenu slot="list">
                      <DropdownItem name="csv">CSV</DropdownItem>
                      <DropdownItem name="excel">Excel</DropdownItem>
                  </DropdownMenu>
                </Dropdown>
              </div>
            </div>
            <div class="card-body">
              <div v-show="qq_table">
                <Col span="24">
                  <Table border highlight-row show-summary :loading="qloading" ref="qq_tab" max-height="320" :columns="columns_qq" :data="data_qq"></Table>
                </Col>
              </div>
              <div v-show="qq_chart">
                <Col span="12">
                  <Card shadow>
                    <p slot="title">消费趋势</p>
                    <div v-if="qq_hide">
                      <Spin fix>账户暂无产品消费数据</Spin>
                    </div>
                    <div id="qq" :style="{width: '100%', height: '300px'}"></div>
                    <Spin fix v-if="qq_isshow1">
                      <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                      <div>Loading</div>
                    </Spin>
                  </Card>
                </Col>
                <Col span="12">
                  <Card shadow>
                    <p slot="title">产品消费分布</p>
                    <div v-if="qq_hide">
                      <Spin fix>账户暂无产品消费数据</Spin>
                    </div>
                    <div id="qq_pay" :style="{width: '100%', height: '300px'}">
                    </div>
                    <Spin fix v-if="qq_isshow2">
                      <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                      <div>Loading</div>
                    </Spin>
                  </Card>
                </Col>
              </div>
            </div>
          </div>

          <div class="card" v-show="hw_show">
            <div class="card-header">
              <Icon custom="icon iconfont icon-tengxunyun" size="25" /><span style="margin-left:10px;font-size:15px;">华为云</span><br>
              <div class="cost-summary-row">
                <div class="cost-item">规模成本：
                  <span>{{hw_all}}</span>元
                </div>
                <Button @click="hchange">切换</Button>
              </div>
              <div>
                <Dropdown style="float:right;margin-right:20px" @on-click="csvHw">
                  <Button type="primary">
                      导出
                      <Icon type="ios-download-outline"></Icon>
                  </Button>
                  <DropdownMenu slot="list">
                      <DropdownItem name="csv">CSV</DropdownItem>
                      <DropdownItem name="excel">Excel</DropdownItem>
                  </DropdownMenu>
                </Dropdown>
              </div>
            </div>
            <div class="card-body">
              <div v-show="hw_table">
                <Col span="24">
                  <Table border highlight-row show-summary :loading="hloading" ref="hw_tab" max-height="320" :columns="columns_hw" :data="data_hw"></Table>
                </Col>
              </div>
              <div v-show="hw_chart">
                <Col span="12">
                  <Card shadow>
                    <p slot="title">消费趋势</p>
                    <div v-if="hw_hide">
                      <Spin fix>账户暂无产品消费数据</Spin>
                    </div>
                    <div id="hw" :style="{width: '100%', height: '300px'}"></div>
                    <Spin fix v-if="hw_isshow1">
                      <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                      <div>Loading</div>
                    </Spin>
                  </Card>
                </Col>
                <Col span="12">
                  <Card shadow>
                    <p slot="title">产品消费分布</p>
                    <div v-if="hw_hide">
                      <Spin fix>账户暂无产品消费数据</Spin>
                    </div>
                    <div id="hw_pay" :style="{width: '100%', height: '300px'}">
                    </div>
                    <Spin fix v-if="hw_isshow2">
                      <Icon type="ios-loading" size=18 class="demo-spin-icon-load"></Icon>
                      <div>Loading</div>
                    </Spin>
                  </Card>
                </Col>
              </div>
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
                  <p slot="title">产品消费分布</p>
                  <div id="aws" :style="{width: '100%', height: '240px'}"></div>
                </Card>
              </Col>
              <Col span="12" >
                <Card shadow>
                  <p slot="title">消费趋势</p>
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
import html2canvas from 'html2canvas';
import axios from '@/libs/api.request';
import excel from '@/libs/excel';
import pdf from '@/libs/pdf';
import JsPDF from 'jspdf'
import {getIdclist,getConfiginfo,getLog } from "@/api/cmdb2/server.js";
export default {
  data () {
    return {
      all_hide:true,
      loading:true,
      qloading:true,
      hloading:true,
      aloading:true,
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
      al_isshow1:true,
      al_isshow2:true,
      qq_isshow1:true,
      qq_isshow2:true,
      hw_isshow1:true,
      hw_isshow2:true,
      all_isshow1:true,
      all_isshow2:true,
      yesterday:'0.00',
      today:'0.00',
      all:'0.00',
      searchKey:"",
      yearKey:"",
      qq_all:'0.00',
      hw_all:'0.00',
      aws_all:'0.00',
      a_all:'0.00',
      is_show:true,
      al_show:true,
      qq_show:true,
      hw_show:true,
      aws_show:true,
      type:'',
      id:'0',
      x:[],
      y:[],
      aly:[],
      al_all:'0.00',
      aly_hide:false,
      qq_hide:false,
      hw_hide:false,
      al_chart:true,
      qq_chart:true,
      hw_chart:true,
      all_chart:true,
      al_table:false,
      qq_table:false,
      hw_table:false,
      all_table:false,
      columns_al: [
          {
              title: '产品',
              key: 'name',
              sortable: true
          },
          {
              title: '账期',
              key: 'date',
              sortable: true
          },
          {
              title: '账单类型',
              key: 's_value',
              filters: [
                {
                    label: '预付费',
                    value: 1
                },
                {
                    label: '后付费',
                    value: 2
                }
              ],
              filterMultiple: false,
              filterMethod (value, row) {
                  if (value === 1) {
                      return row.s_value == '预付费';
                  } else if (value === 2) {
                      return row.s_value == '后付费';
                  }
              }
          },
          {
              title: '支付金额(¥)',
              key: 'pay',
              sortable: true
          },
          {
              title: '原价(¥)',
              key: 'p_value',
              sortable: true
          },
          {
              title: '优惠价格(¥)',
              key: 'i_value',
              sortable: true
          },
          {
              title: '抹零优惠(¥)',
              key: 'r_value',
              sortable: true
          }
      ],
      columns_al_1: [
          {
              title: '产品',
              key: 'name',
          },
          {
              title: '账期',
              key: 'date',
          },
          {
              title: '账单类型',
              key: 's_value',
          },
          {
              title: '支付金额(¥)',
              key: 'pay',
          },
          {
              title: '原价(¥)',
              key: 'p_value',
          },
          {
              title: '优惠价格(¥)',
              key: 'i_value',
          },
          {
              title: '抹零优惠(¥)',
              key: 'r_value',
          }
      ],
      columns_qq: [
          {
              title: '产品',
              key: 'name',
              sortable: true
          },
          {
              title: '账期',
              key: 'date',
              sortable: true
          },
          {
              title: '账单类型',
              key: 's_value',
          },
          {
              title: '支付金额(¥)',
              key: 'pay',
              sortable: true
          },
          {
              title: '原价(¥)',
              key: 'p_value',
              sortable: true
          },
          {
              title: '优惠价格(¥)',
              key: 'i_value',
              sortable: true
          },
      ],
      columns_hw: [
          {
              title: '产品',
              key: 'name',
              sortable: true
          },
          {
              title: '账期',
              key: 'date',
              sortable: true
          },
          {
              title: '账单类型',
              key: 's_value',
              filters: [
                {
                    label: '包周期',
                    value: 1
                },
                {
                    label: '按需',
                    value: 2
                }
              ],
              filterMultiple: false,
              filterMethod (value, row) {
                  if (value === 1) {
                      return row.s_value == '包周期';
                  } else if (value === 2) {
                      return row.s_value == '按需';
                  }
              }
          },
          {
              title: '支付金额(¥)',
              key: 'pay',
              sortable: true
          },
          {
              title: '消费类型',
              key: 'p_value',
              filters: [
                {
                    label: '消费',
                    value: 1
                },
                {
                    label: '退订',
                    value: 2
                }
              ],
              filterMultiple: false,
              filterMethod (value, row) {
                  if (value === 1) {
                      return row.p_value == '消费';
                  } else if (value === 2) {
                      return row.p_value == '退订';
                  }
              }
          },
          {
              title: '优惠价格(¥)',
              key: 'i_value',
              sortable: true
          },
      ],
      columns_all: [
          {
              title: '云厂商',
              key: 'name',
              sortable: true
          },
          {
              title: '账期',
              key: 'date',
              sortable: true
          },
          {
              title: '支付金额(¥)',
              key: 'pay',
              sortable: true
          },
      ],
      data_al:[],
      data_qq:[],
      data_hw:[],
      data_all:[],
    }
  },
  methods: {
    img(){
      //页面层-图片
      var index = layer.open({
        type: 1,
        title: false,
        closeBtn: 0,
        area: ['auto'],
        skin: 'layui-layer-nobg', //没有背景色
        shadeClose: true,
        content: $('#aly_pdf')
      });
      return index
    },
    hm(){
      let shareContent = document.getElementById('aly_sale')
      html2canvas(shareContent).then((canvas) => {
        var pageData = canvas.toDataURL("image/jpeg", 1.0);
        $('#aly_img1').attr('src',pageData);
      });
      html2canvas(this.$refs.aly_pro).then((canvas) => {
        var pageData = canvas.toDataURL("image/jpeg", 1.0);
        $('#aly_img2').attr('src',pageData);
      });
    },
    csvAly(name_info){
      // 数据不存在或未加载完成
      var hide = this.aly_hide
      var show = this.al_isshow2
      if(hide==true){
        this.$Message.error('暂无数据，无法导出');
        return false
      }
      if(show==true){
        this.$Message.warning('数据未加载完，请稍后重试');
        return false
      }
      var name = this.type
      var year = this.yearKey
      var date = new Date
      var year_data = date.getFullYear()
      var file_name = ""
      if(name){
        file_name += year_data+"年-"+name
      }else{
        file_name += year_data+"年-阿里云"
      }
      file_name+="-费用信息"
      if(name_info=='csv'){
        this.$refs.al_tab.exportCsv({
            filename: file_name,
            original: false
        });
      }else if(name_info=='excel'){
        const param = {
           title: ['产品','账期','账单类型','支付金额(¥)','原价(¥)','优惠价格(¥)','抹零优惠(¥)'],
           key: ['name','date','s_value','pay','p_value','i_value','r_value'],
           data: this.data_al,
           autoWidth: true,
           filename: file_name
        };
        excel.export_array_to_excel(param);
      }else if(name_info=='pdf'){
        this.hm();
        var index = layer.open({
          type: 1,
          title: false,
          closeBtn: 0,
          area: ['auto'],
          skin: 'layui-layer-nobg', //没有背景色
          shadeClose: true,
          content: $('#aly_pdf')
        });

        let shareContent = document.getElementById('aly_pdf'),//需要截图的包裹的（原生的）DOM 对象
        width = shareContent.clientWidth, //获取dom 宽度
        height = shareContent.clientHeight, //获取dom 高度
        canvas = document.createElement("canvas"), //创建一个canvas节点
        scale = 2; //定义任意放大倍数 支持小数
        canvas.width = width * scale; //定义canvas 宽度 * 缩放
        canvas.height = height * scale; //定义canvas高度 *缩放
        canvas.style.width = shareContent.clientWidth * scale + "px";
        canvas.style.height = shareContent.clientHeight * scale + "px";
        canvas.getContext("2d").scale(scale, scale); //获取context,设置scale
        let opts = {
            scale: scale, // 添加的scale 参数
            canvas: canvas, //自定义 canvas
            logging: false, //日志开关，便于查看html2canvas的内部执行流程
            width: width/4, //dom 原始宽度
            height: height/4,
            useCORS: true, // 【重要】开启跨域配置
        };
        // pdf.downloadPDF(shareContent,file_name)
        this.getPdf('aly_pdf',canvas,opts,file_name)
        // html2canvas(shareContent,opt).then((canvas) => {
        //   var pageData = canvas.toDataURL("image/jpeg", 1.0);
        //   $('#img').attr('src',pageData);
        //   layer.open({
        //     type: 1,
        //     title: false,
        //     closeBtn: 0,
        //     area: ['auto'],
        //     skin: 'layui-layer-nobg', //没有背景色
        //     shadeClose: true,
        //     content: $('#end')
        //   });
          

        //   // var contentWidth = canvas.width;
        //   // var contentHeight = canvas.height;
        //   // //一页pdf显示html页面生成的canvas高度;
        //   // var pageHeight = (contentWidth / 592.28) * 841.89;
        //   // //未生成pdf的html页面高度
        //   // var leftHeight = contentHeight;
        //   // //页面偏移
        //   // var position = 0;
        //   // //a4纸的尺寸[595.28,841.89]，html页面生成的canvas在pdf中图片的宽高
        //   // var imgWidth = 595.28;
        //   // var imgHeight = (592.28 / contentWidth) * contentHeight;
        //   // var pageData = canvas.toDataURL("image/jpeg", 1.0);
        //   // var PDF = new JsPDF("", "pt", "a4");
        //   // PDF.addImage(pageData, "JPEG", 0, 0, imgWidth, imgHeight);
        //   // if (leftHeight < pageHeight) {
        //   //     PDF.addImage(pageData, "JPEG", 0, 0, imgWidth, imgHeight);
        //   // } else {
        //   //     while (leftHeight > 0) {
        //   //         PDF.addImage(pageData, "JPEG", 0, position, imgWidth, imgHeight);
        //   //         leftHeight -= pageHeight;
        //   //         position -= 841.89;
        //   //         if (leftHeight > 0) {
        //   //             PDF.addPage();
        //   //         }
        //   //     }
        //   // }
        //   layer.close(index);
        //   // PDF.save(file_name + ".pdf");
           
        // });
        // let shareContent = document.getElementById('aly_sale'),//需要截图的包裹的（原生的）DOM 对象
        // width = shareContent.clientWidth, //获取dom 宽度
        // height = shareContent.clientHeight, //获取dom 高度
        // canvas = document.createElement("canvas"), //创建一个canvas节点
        // scale = 2; //定义任意放大倍数 支持小数
        // canvas.width = width * scale; //定义canvas 宽度 * 缩放
        // canvas.height = height * scale; //定义canvas高度 *缩放
        // canvas.style.width = shareContent.clientWidth * scale + "px";
        // canvas.style.height = shareContent.clientHeight * scale + "px";
        // canvas.getContext("2d").scale(scale, scale); //获取context,设置scale
        // let opts = {
        //     scale: scale, // 添加的scale 参数
        //     canvas: canvas, //自定义 canvas
        //     logging: false, //日志开关，便于查看html2canvas的内部执行流程
        //     width: width/4, //dom 原始宽度
        //     height: height/4,
        //     useCORS: true, // 【重要】开启跨域配置
        // };
        // // this.$refs.aly_sale
        // html2canvas(shareContent, opts).then(() => {
        //     var PDF = new JsPDF("", "pt", "a4");
        //     var pageData = canvas.toDataURL("image/jpeg", 1.0);
        //     // $('#aly_img1').attr('src',pageData);
        //     var contentWidth = canvas.width;
        //     var contentHeight = canvas.height;
        //     //一页pdf显示html页面生成的canvas高度;
        //     var pageHeight = (contentWidth / 592.28) * 841.89;
        //     //未生成pdf的html页面高度
        //     var leftHeight = contentHeight;
        //     //页面偏移
        //     var position = 0;
        //     //a4纸的尺寸[595.28,841.89]，html页面生成的canvas在pdf中图片的宽高
        //     var imgWidth = 595.28;
        //     var imgHeight = (592.28 / contentWidth) * contentHeight;
        //     var pageData = canvas.toDataURL("image/jpeg", 1.0);
        //     if (leftHeight < pageHeight) {
        //         PDF.addImage(pageData, "JPEG", 0, 0, imgWidth, imgHeight);
        //     } else {
        //         while (leftHeight > 0) {
        //             PDF.addImage(pageData, "JPEG", 0, position, imgWidth, imgHeight);
        //             leftHeight -= pageHeight;
        //             position -= 841.89;
        //             if (leftHeight > 0) {
        //                 PDF.addPage();
        //             }
        //         }
        //     }
        //     PDF.save(file_name + ".pdf"); // 这里是导出的文件名
        // });
        // html2canvas(this.$refs.aly_pro, opts).then(() => {
        //     var contentWidth = canvas.width;
        //     var contentHeight = canvas.height;
        //     //一页pdf显示html页面生成的canvas高度;
        //     var pageHeight = (contentWidth / 592.28) * 841.89;
        //     //未生成pdf的html页面高度
        //     var leftHeight = contentHeight;
        //     //页面偏移
        //     var position = 0;
        //     //a4纸的尺寸[595.28,841.89]，html页面生成的canvas在pdf中图片的宽高
        //     var imgWidth = 595.28;
        //     var imgHeight = (592.28 / contentWidth) * contentHeight;
        //     var pageData = canvas.toDataURL("image/jpeg", 1.0);
        //     $('#aly_img2').attr('src',pageData);
        //     if (leftHeight < pageHeight) {
        //         PDF.addImage(pageData, "JPEG", 0, 0, imgWidth, imgHeight);
        //     } else {
        //         while (leftHeight > 0) {
        //             PDF.addImage(pageData, "JPEG", 0, position, imgWidth, imgHeight);
        //             leftHeight -= pageHeight;
        //             position -= 841.89;
        //             if (leftHeight > 0) {
        //                 PDF.addPage();
        //             }
        //         }
        //     }
        // });
        
      }
      
    },
    csvQq(name_info){
      // 数据不存在或未加载完成
      var hide = this.qq_hide
      var show = this.qq_isshow2
      if(hide==true){
        this.$Message.error('暂无数据，无法导出');
        return false
      }
      if(show==true){
        this.$Message.warning('数据未加载完，请稍后重试');
        return false
      }
      var name = this.type
      var year = this.yearKey
      var date = new Date
      var year_data = date.getFullYear()
      var file_name = ""
      if(name){
        file_name += year_data+"年-"+name
      }else{
        file_name += year_data+"年-腾讯云"
      }
      file_name+="-费用信息"
      if(name_info=='csv'){
        this.$refs.qq_tab.exportCsv({
            filename: file_name,
            original: false
        });
      }else if(name_info=='excel'){
        const param = {
           title: ['产品','账期','账单类型','支付金额(¥)','原价(¥)','优惠价格(¥)'],
           key: ['name','date','s_value','pay','p_value','i_value'],
           data: this.data_qq,
           autoWidth: true,
           filename: file_name
        };
        excel.export_array_to_excel(param);
      }
    },
    csvHw(name_info){
      // 数据不存在或未加载完成
      var hide = this.hw_hide
      var show = this.hw_isshow2
      if(hide==true){
        this.$Message.error('暂无数据，无法导出');
        return false
      }
      if(show==true){
        this.$Message.warning('数据未加载完，请稍后重试');
        return false
      }
      var name = this.type
      var year = this.yearKey
      var date = new Date
      var year_data = date.getFullYear()
      var file_name = ""
      if(name){
        file_name += year_data+"年-"+name
      }else{
        file_name += year_data+"年-华为云"
      }
      file_name+="-费用信息"
      if(name_info=='csv'){
        this.$refs.hw_tab.exportCsv({
            filename: file_name,
            original: false
        });
      }else if(name_info=='excel'){
        const param = {
           title: ['产品','账期','账单类型','支付金额(¥)','消费类型','优惠价格(¥)'],
           key: ['name','date','s_value','pay','p_value','i_value'],
           data: this.data_hw,
           autoWidth: true,
           filename: file_name
        };
        excel.export_array_to_excel(param);
      }
    },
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
    change () {
      var tab = this.al_table
      var char = this.al_chart
      if(char==true){
        this.al_table=true
        this.al_chart=false
      }else{
        this.al_table=false
        this.al_chart=true
      }
    },
    qchange () {
      var tab = this.qq_table
      var char = this.qq_chart
      if(char==true){
        this.qq_table=true
        this.qq_chart=false
      }else{
        this.qq_table=false
        this.qq_chart=true
      }
    },
    hchange () {
      var tab = this.hw_table
      var char = this.hw_chart
      if(char==true){
        this.hw_table=true
        this.hw_chart=false
      }else{
        this.hw_table=false
        this.hw_chart=true
      }
    },
    achange () {
      var tab = this.all_table
      var char = this.all_chart
      if(char==true){
        this.all_table=true
        this.all_chart=false
      }else{
        this.all_table=false
        this.all_chart=true
      }
    },
    // 阿里云数据
    async Aly() {
      var that = this
      function myGet(year,month,id){
        return new Promise((resolve, reject) => {
          axios.request({
            url: '/cmdb2//v1/cmdb/get_aly_bill/',
            method: 'get',
            params: {
              year,month,id
            }
          }).then(res => {
            resolve(res)
          });
        });
      }
      var year = this.yearKey
      var id = this.id
      // 追加数组
      let list = [];
      let tab = [];
      for (var i = 0; i < 12; i++) {
        var month = i+1
        let res = await myGet(year,month,id);
        list.push(res.data.data);
        if(res.data.table.length>0){
          tab.push(res.data.table);
        }
      }
      
      var data_info = JSON.stringify(list)
      var table = JSON.stringify(tab)
      var data = {data:data_info,table:table,year:year}
      // 整合数据
      var result_al = axios.request({
        url: '/cmdb2//v1/cmdb/use_bill/',
        method: 'post',
        data
      });
      result_al.then(res => {
        var info = res.data.data
        let x = res.data.x;
        let y = res.data.y;
        let aly = res.data.data;
        let pro = res.data.pro;
        let all = res.data.all;
        this.al_all = all
        that.data_al=res.data.table
        that.loading=false
        this.alyEchart(x,y,aly,pro,all)
      })
    },
    // 腾讯云数据
    async Qqy() {
      var that = this
      function myGet(year,month,id){
        return new Promise((resolve, reject) => {
          axios.request({
            url: '/cmdb2//v1/cmdb/get_qq_bill/',
            method: 'get',
            params: {
              year,month,id
            }
          }).then(res => {
            resolve(res)
          });
        });
      }
      var year = this.yearKey
      var id = this.id
      // 追加数组
      let list = [];
      let tab = [];
      for (var i = 0; i < 12; i++) {
        var month = i+1
        let res = await myGet(year,month,id);
        list.push(res.data.data);
        if(res.data.table.length>0){
          tab.push(res.data.table);
        }
      }
      
      var data_info = JSON.stringify(list)
      var table = JSON.stringify(tab)
      var data = {data:data_info,table:table,year:year}
      // 整合数据
      var result_al = axios.request({
        url: '/cmdb2//v1/cmdb/use_bill/',
        method: 'post',
        data
      });
      result_al.then(res => {
        var info = res.data.data
        let x = res.data.x;
        let y = res.data.y;
        let qq = res.data.data;
        let pro = res.data.pro;
        let all = res.data.all;
        this.qq_all = all
        that.data_qq=res.data.table
        that.qloading=false
        this.qqEchart(x,y,qq,pro,all)
      })
    },
    // 华为云数据
    async Hwy() {
      var that = this
      function myGet(year,month,id){
        return new Promise((resolve, reject) => {
          axios.request({
            url: '/cmdb2//v1/cmdb/get_hw_bill/',
            method: 'get',
            params: {
              year,month,id
            }
          }).then(res => {
            resolve(res)
          });
        });
      }
      var year = this.yearKey
      var id = this.id
      // 追加数组
      let list = [];
      let tab = [];
      for (var i = 0; i < 12; i++) {
        var month = i+1
        let res = await myGet(year,month,id);
        list.push(res.data.data);
        if(res.data.table.length>0){
          tab.push(res.data.table);
        }
      }
      
      var data_info = JSON.stringify(list)
      var table = JSON.stringify(tab)
      var data = {data:data_info,table:table,year:year}
      // 整合数据
      var result_al = axios.request({
        url: '/cmdb2//v1/cmdb/use_bill/',
        method: 'post',
        data
      });
      result_al.then(res => {
        var info = res.data.data
        let x = res.data.x;
        let y = res.data.y;
        let hw = res.data.data;
        let pro = res.data.pro;
        let all = res.data.all;
        this.hw_all = all
        that.data_hw=res.data.table
        that.hloading=false
        this.hwEchart(x,y,hw,pro,all)
      })
    },
    // 总数据
    async All() {
      var that = this
      function myGet(year,month,id){
        return new Promise((resolve, reject) => {
          axios.request({
            url: '/cmdb2//v1/cmdb/get_all_bill/',
            method: 'get',
            params: {
              year,month,id
            }
          }).then(res => {
            resolve(res)
          });
        });
      }
      var year = this.yearKey
      var id = this.id
      // 追加数组
      let list = [];
      let tab = [];
      for (var i = 0; i < 12; i++) {
        var month = i+1
        let res = await myGet(year,month,id);
        list.push(res.data.data);
        if(res.data.table.length>0){
          tab.push(res.data.table);
        }
      }
      
      var data_info = JSON.stringify(list)
      var table = JSON.stringify(tab)
      var data = {data:data_info,table:table,year:year}
      // 整合数据
      var result_al = axios.request({
        url: '/cmdb2//v1/cmdb/use_bill/',
        method: 'post',
        data
      });
      result_al.then(res => {
        var info = res.data.data
        let x = res.data.x;
        let y = res.data.y;
        let a = res.data.data;
        let pro = res.data.pro;
        let all = res.data.all;
        this.a_all = all
        that.data_all=res.data.table
        that.aloading=false
        this.allEchart(x,y,a,pro,all)
      })
    },
    // 搜索框选中事件
    changeSearch(data){
      this.id = data
      this.getConfiginfo()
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
    // 添加操作日志
    getLog(){
      getLog().then(res => {
        
      });
    },
    setDefaultSearchKey () {
      var myDate = new Date();
      var tYear = myDate.getFullYear();
      var tMonth = myDate.getMonth()+1;

      this.searchKey = 
        this.idc_items[0].id 
      this.yearKey = 
        this.year_list[(this.year_list.length)-1].id 
      this.monthKey = 
        this.month_list[(Number(tMonth)-1)].id 
    },
    // 阿里云年度账单图表
    alyEchart(x,y,aly,pro,all) {
      // 数据为空显示
      if(pro.length==0){
        this.aly_hide = true
      }else{
        this.aly_hide = false
      }
      all = Number(all).toFixed(2)
      if (alyChart != null && alyChart != "" && alyChart != undefined) {
          alyChart.dispose();//销毁
      }
      this.al_isshow1 = false
      this.al_isshow2 = false
      //获取DOM节点并初始化
      let alyChart = echarts.init(document.getElementById('aly'));
      let option = {
          tooltip: {
              trigger: 'axis',
              axisPointer: {            // 坐标轴指示器，坐标轴触发有效
                  type: 'shadow'        // 默认为直线，可选为：'line' | 'shadow'
              }
          },
          // clolr:['#FF9900','#FFFF00','##0099CC','#CCCCCC','#FF6666','#FF0033','#0066CC','#99CC66','#003399','#FF6600','#FF99CC','#CCCC99'],
          legend: {
              icon: "circle",
              itemWidth: 10,
              itemHeight: 10,
              data: y
          },
          grid: {
              left: '3%',
              right: '4%',
              bottom: '3%',
              containLabel: true
          },
          xAxis: {
              type: 'category',
               data: x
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
          series: aly
      };
      // 设置图表的参数
      
      alyChart.setOption(option,true);
      let aly_payChart = echarts.init(document.getElementById('aly_pay'));
      let opt = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              icon: "circle",
              itemWidth: 10,
              itemHeight: 10,
              orient: 'vertical',
              right: 40,
              top:100,
              data: y
          },
          series: [
              {
                  name: '费用',
                  type: 'pie',
                  minAngle: 5,
                  avoidLabelOverlap: true,
                  center : [ '35%', '50%' ],
                  radius: ['50%', '70%'],
                  label: {
                      show: true,
                      position: 'outside',
                      normal:{
                        formatter: '{b}：{c}',
                      },
                  },
                  emphasis: {
                      label: {
                          show: true,
                          fontSize: '12',
                          fontWeight: 'bold'
                      }
                  },
                  labelLine: {
                    normal: {
                      show: true,
                      length: 10,
                      length2: 5,
                      lineStyle: {
                          color: '#333'
                      }
                    }
                  },
                  data: pro
              }
          ]
      };
      aly_payChart.setOption(opt,true);
    },
    // 腾讯云年度账单图表
    qqEchart(x,y,qq,pro,all) {
      // 数据为空显示
      if(pro.length==0){
        this.qq_hide = true
      }else{
        this.qq_hide = false
      }
      all = Number(all).toFixed(2)
      if (qqChart != null && qqChart != "" && qqChart != undefined) {
          qqChart.dispose();//销毁
      }
      this.qq_isshow1 = false
      this.qq_isshow2 = false
      //获取DOM节点并初始化
      let qqChart = echarts.init(document.getElementById('qq'));
      let option = {
          tooltip: {
              trigger: 'axis',
              axisPointer: {            // 坐标轴指示器，坐标轴触发有效
                  type: 'shadow'        // 默认为直线，可选为：'line' | 'shadow'
              }
          },
          // clolr:['#FF9900','#FFFF00','##0099CC','#CCCCCC','#FF6666','#FF0033','#0066CC','#99CC66','#003399','#FF6600','#FF99CC','#CCCC99'],
          legend: {
              icon: "circle",
              itemWidth: 10,
              itemHeight: 10,
              data: y
          },
          grid: {
              left: '3%',
              right: '4%',
              bottom: '3%',
              containLabel: true
          },
          xAxis: {
              type: 'category',
               data: x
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
          series: qq
      };
      // 设置图表的参数
      
      qqChart.setOption(option,true);
      
      

      let qq_payChart = echarts.init(document.getElementById('qq_pay'));
      let opt = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              icon: "circle",
              itemWidth: 10,
              itemHeight: 10,
              orient: 'vertical',
              right: 40,
              top:100,
              data: y
          },
          series: [
              {
                  name: '费用',
                  type: 'pie',
                  minAngle: 5,
                  avoidLabelOverlap: true,
                  center : [ '35%', '50%' ],
                  radius: ['50%', '70%'],
                  label: {
                      show: true,
                      position: 'outside',
                      normal:{
                        formatter: '{b}：{c}',
                      },
                  },
                  emphasis: {
                      label: {
                          show: true,
                          fontSize: '12',
                          fontWeight: 'bold'
                      }
                  },
                  labelLine: {
                    normal: {
                      show: true,
                      length: 10,
                      length2: 5,
                      lineStyle: {
                          color: '#333'
                      }
                    }
                  },
                  data: pro
              }
          ]
      };
      qq_payChart.setOption(opt,true);
    },
    // 华为云年度账单图表
    hwEchart(x,y,hw,pro,all) {
      // 数据为空显示
      if(pro.length==0){
        this.hw_hide = true
      }else{
        this.hw_hide = false
      }
      all = Number(all).toFixed(2)
      if (hwChart != null && hwChart != "" && hwChart != undefined) {
          hwChart.dispose();//销毁
      }
      this.hw_isshow1 = false
      this.hw_isshow2 = false
      //获取DOM节点并初始化
      let hwChart = echarts.init(document.getElementById('hw'));
      let option = {
          tooltip: {
              trigger: 'axis',
              axisPointer: {            // 坐标轴指示器，坐标轴触发有效
                  type: 'shadow'        // 默认为直线，可选为：'line' | 'shadow'
              }
          },
          legend: {
              icon: "circle",
              itemWidth: 10,
              itemHeight: 10,
              data: y
          },
          grid: {
              left: '3%',
              right: '4%',
              bottom: '3%',
              containLabel: true
          },
          xAxis: {
              type: 'category',
               data: x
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
          series: hw
      };
      // 设置图表的参数
      
      hwChart.setOption(option,true);
      
      

      let hw_payChart = echarts.init(document.getElementById('hw_pay'));
      let opt = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              icon: "circle",
              itemWidth: 10,
              itemHeight: 10,
              orient: 'vertical',
              right: 40,
              top:100,
              data: y
          },
          series: [
              {
                  name: '费用',
                  type: 'pie',
                  minAngle: 5,
                  avoidLabelOverlap: true,
                  center : [ '35%', '50%' ],
                  radius: ['50%', '70%'],
                  label: {
                      show: true,
                      position: 'outside',
                      normal:{
                        formatter: '{b}：{c}',
                      },
                  },
                  emphasis: {
                      label: {
                          show: true,
                          fontSize: '12',
                          fontWeight: 'bold'
                      }
                  },
                  labelLine: {
                    normal: {
                      show: true,
                      length: 10,
                      length2: 5,
                      lineStyle: {
                          color: '#333'
                      }
                    }
                  },
                  data: pro
              }
          ]
      };
      hw_payChart.setOption(opt,true);
    },
    // 年度账单图表
    allEchart(x,y,a,pro,all) {
      // 数据为空显示
      if(pro.length==0){
        this.all_hide = true
      }else{
        this.all_hide = false
      }
      all = Number(all).toFixed(2)
      if (allChart != null && allChart != "" && allChart != undefined) {
          allChart.dispose();//销毁
      }
      this.all_isshow1 = false
      this.all_isshow2 = false
      //获取DOM节点并初始化
      let allChart = echarts.init(document.getElementById('all'));
      let option = {
          tooltip: {
              trigger: 'axis',
              axisPointer: {            // 坐标轴指示器，坐标轴触发有效
                  type: 'shadow'        // 默认为直线，可选为：'line' | 'shadow'
              }
          },
          legend: {
              icon: "circle",
              itemWidth: 10,
              itemHeight: 10,
              data: y
          },
          grid: {
              left: '3%',
              right: '4%',
              bottom: '3%',
              containLabel: true
          },
          xAxis: {
              type: 'category',
               data: x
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
          series: a
      };
      // 设置图表的参数
      
      allChart.setOption(option,true);
      
      

      let all_payChart = echarts.init(document.getElementById('all_pay'));
      let opt = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              icon: "circle",
              itemWidth: 10,
              itemHeight: 10,
              orient: 'vertical',
              right: 40,
              top:100,
              data: y
          },
          series: [
              {
                  name: '费用',
                  type: 'pie',
                  minAngle: 5,
                  avoidLabelOverlap: true,
                  center : [ '35%', '50%' ],
                  radius: ['50%', '70%'],
                  label: {
                      show: true,
                      position: 'outside',
                      normal:{
                        formatter: '{b}：{c}',
                      },
                  },
                  emphasis: {
                      label: {
                          show: true,
                          fontSize: '12',
                          fontWeight: 'bold'
                      }
                  },
                  labelLine: {
                    normal: {
                      show: true,
                      length: 10,
                      length2: 5,
                      lineStyle: {
                          color: '#333'
                      }
                    }
                  },
                  data: pro
              }
          ]
      };
      all_payChart.setOption(opt,true);
    },
    // 搜索
    handleSearch () {
      if(this.searchKey==0){
        this.Aly()
        this.Qqy()
        this.Hwy()
        this.All()
        this.loading=true
        this.qloading=true
        this.hloading=true
        this.aloading=true
        this.al_isshow1 = true
        this.al_isshow2 = true
        this.qq_isshow1 = true
        this.qq_isshow2 = true
        this.hw_isshow1 = true
        this.hw_isshow2 = true
        this.all_isshow1 = true
        this.all_isshow2 = true
        this.is_show=true
        this.al_show=true
        this.qq_show=true
        this.hw_show=true
        this.aws_show=true
      }else{
        this.is_show=false
        if(this.type=='阿里云'){
          this.al_isshow1 = true
          this.al_isshow2 = true
          this.al_show=true
          this.qq_show=false
          this.hw_show=false
          this.aws_show=false
          this.loading=true
          this.Aly()
        }else if(this.type=='腾讯云'){
          this.qq_isshow1 = true
          this.qq_isshow2 = true
          this.al_show=false
          this.qq_show=true
          this.hw_show=false
          this.aws_show=false
          this.qloading=true
          this.Qqy()
        }else if(this.type=='华为云'){
          this.hw_isshow1 = true
          this.hw_isshow2 = true
          this.al_show=false
          this.qq_show=false
          this.hw_show=true
          this.aws_show=false
          this.hloading=true
          this.Hwy()
        }else if(this.type=='AWS'){
          this.al_show=false
          this.qq_show=false
          this.hw_show=false
          this.aws_show=true
        }else{
          this.$Message.error('资产信息不存在');
        }
      }
    },
  },
  mounted () {
    this.$nextTick(() => {
      this.Aly();
      this.Qqy();
      this.Hwy();
      this.All();
    });
    
    this.getIdclist();
    this.getLog();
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
