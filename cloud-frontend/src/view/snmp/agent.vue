<template>
  <div>
    <Row :gutter="20">
      <Card shadow>
        <div class="search-con search-con-top">
            <slot name="new_btn"><Button
            type="primary"
            @click="addAgent()"
            class="search-btn"
            >安装Agent</Button></slot>
        </div>
        <Table
        size="small"
        ref="selection"
        border
        :columns="columns"
        :data="tableData"
         ></Table>
        <div style="margin: 10px; overflow: hidden">
          <div style="float: left;">
              <Page :total="pageTotal" :current="pageNum" :page-size="pageSize" :page-size-opts=[15,35,50,100] show-sizer show-total @on-change="changePage" @on-page-size-change="handlePageSize">
              </Page>
          </div>
        </div>

      </Card>
    </Row>
    <Modal v-model="addModal" @on-cancel="close_agent()" :closable="true"  title="安装Agent" :loading=true :footer-hide=true width="640"  :mask-closable=false>
      <Row :gutter="20">
        <Col span="24">
          <Steps :current="add_ver">
              <Step title="Agent安装条件"></Step>
              <Step title="选择设备"></Step>
              <Step title="设置安装信息"></Step>
              <Step title="等待连接结果"></Step>
          </Steps>
          <div v-if="add_ver==0" style="margin-top: 15px">
            <Alert show-icon>
              <template slot="desc">
                <p>1、该主机和其它您需要管理的内网主机在同一个网络内，能够互相连接;</p>
                <p>2、该主机需为Linux操作系统，建议使用CentOS或RHEL 7.x版本;</p>
                <p>3、该主机不需要配置公网IP，但需要能够访问公网;</p>
              </template>
            </Alert>
          </div>
          <Table
          size="small"
          ref="selection"
          max-height="400"
          border
          :columns="device_columns"
          :data="device_list"
          style="margin-top: 15px"
          @on-selection-change="handleSelectChange"
          v-if="add_ver==1"
           ></Table>
          <div v-if="add_ver==2" style="margin-top: 15px">
            <p style="margin-bottom: 10px">门户接入地址：<span style="color:red">{{url}}</span></p>
            <!-- <p style="margin-bottom: 10px">Token<Poptip trigger="hover"  content="用户列表-获取长期Token"><Icon type="md-help-circle" color="#2d8cf0" /></Poptip>：<Input v-model="token" placeholder="填写Token"/></p> -->
            <Button type="primary" @click="getScript" v-if="is_script==0">生成脚本</Button>
            <div v-if="is_script==1">
              <Alert show-icon>
                安装遇到的问题
                <Icon type="md-help-circle" slot="icon"></Icon>
                <template slot="desc">
                  <p>1、安装脚本是否在所选的宿主机上执行</p>
                  <p>2、请以root身份执行此脚本</p>
                  <p>3、宿主机是否可以访问门户</p>
                  <p>4、安装脚本是否在所选的宿主机上执行</p>
                </template>
              </Alert>
              <p style="margin-top: 10px">请在您的主机中以root身份执行以下脚本：</p>
              <Input element-id="script" v-model="script" :autosize="true" type="textarea" style="width: 100%;margin-top: 10px" />
              <!-- <Button type="primary" @click="copy" style="float: right;">复制脚本内容</Button> -->
              <Button size="small" @click="copy" icon="md-copy" type="info" shape="circle" style="margin-right:0px;margin-top: 10px">复制脚本</Button>
            </div>
          </div>
          <div v-if="add_ver==3" style="margin-top: 15px">
            <Alert type="success" show-icon>
              <template slot="desc">
                <p>Agent安装成功后，将自动连接平台，您可在列表中查看连接状态。</p>
              </template>
            </Alert>
          </div>
          <div style="margin-top: 15px"></div>
          <div v-if="add_ver==3">
            <Button type="primary" @click="finash" style="float: right;">完成</Button>
          </div>
          <div v-else>
            <Button type="primary" @click="next" style="float: right;">下一步</Button>
          </div>
          <Button type="primary" @click="before" v-if="add_ver>0" style="float: right;margin-right: 5px">上一步</Button>
        </Col>
      </Row>
    </Modal>
    <Modal v-model="script_modal" :closable="true"  title="详情" :loading=true :footer-hide=true width="640"  :mask-closable=false>
      <div style="margin-top: 15px">
        <div>
          <p style="margin-top: 10px">请使用root或具有sudo权限的用户在主机中执行以下脚本：</p>
          <Input element-id="script" v-model="info_script" :autosize="true" type="textarea" style="width: 100%;margin-top: 10px" />
          <Button size="small" @click="copy" icon="md-copy" type="info" shape="circle" style="margin-right:0px;margin-top: 10px">复制脚本</Button>
        </div>
      </div>
    </Modal>
  </div>
</template>
<script>
  import {getToken} from '@/libs/util'
  import { assetAgent,getDeviceList,assetOpeAgent,addAgent} from '@/api/cmdb2/snmp.js'
  export default {
    data () {
      return {
        is_script:0,
        token:'',
        url:'',
        script:'',
        add_ver:0,
        tableData: [],
        addModal:false,
        tableSelectIdList: [],
        device_list:[],
        editModalData: null,
        // 分页
        pageTotal: 0, // 数据总数
        pageNum: 1, // 当前页码
        pageSize: 15, // 每页条数
        columns: [
          { title: 'ID',
            key: 'id',
            align: 'center',
            sortable: true
          },
          {
            title: '版本',
            key: 'version',
            align: 'center',
            sortable: true
          },
          {
            title: '内网IP',
            key: 'in_ip',
            align: 'center',
            sortable: true
          },
          {
            title: '公网IP',
            key: 'ou_ip',
            align: 'center',
            sortable: true
          },
          {
            title: '宿主机IP',
            key: 'ip',
            align: 'center',
            sortable: true
          },
          {
            title: '网段',
            key: 'network',
            align: 'center',
            sortable: true
          },
          {
            title: '状态',
            key: 'network',
            align: 'center',
            sortable: true,
            render: (h, params) => {
              let state = params.row.status;
              if (state === 1) {
                return h("div", [
                  h("Tag", { props: { color: "success" } }, '在线')
                ]);
              } else if (state === 2) {
                return h("div", [
                  h("Tag", { props: { color: "warning" } }, "离线")
                ]);
              } else {
                return h("div", [
                  h("Tag", { props: { color: "error" } }, '异常')
                ]);
              }
            },
          },
          { title: '操作', key: 'handle', width: 140, align: 'center',
            render: (h, params) => {
              return h('div', [
                h( 'Button',
                  {
                    props: {
                      type: 'success',
                      size: 'small'
                    },
                    style: {
                      marginRight: '2px'
                    },
                    on: {
                      click: () => {
                        this.handlerSelect(params.row)
                      }
                    }
                  },'详情'
                ),
              ])
            }
          }
        ],
        device_columns:[
          { type: 'selection', key: 'id', width: 80, align: 'center'},
          { title: '设备',
            key: 'name',
            align: 'center',
            sortable: true
          },
          {
            title: 'IP',
            key: 'ip',
            align: 'center',
            sortable: true
          },
        ],
        info_script:"",
        script_modal:false,
      }
    },
    methods: {
      // table选中事件
      handleSelectChange (val) {
        let SelectIdList = []
        val.forEach(item => {
          SelectIdList.push(item.id)
        })
        this.tableSelectIdList = SelectIdList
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
      handlerSelect(info){
        // console.log(info)
        this.info_script = info.script
        this.script_modal = true
      },
      addAgent(){
        this.addModal=true
      },
      getAgent () {
        assetAgent(this.pageNum, this.pageSize).then(res => {
          if (res.data.code === 0) {
             this.tableData = res.data.data
             this.pageTotal = res.data.count
          } else {
            this.$Message.error('暂无数据')
          }
        })
      },
      // 翻页
      changePage (value) {
        this.pageNum = value
        if (this.searchValue) {
          this.getAgent(this.searchValue)
        }else{
          this.getAgent()
        }
      },
      // 切换分页
      handlePageSize(value){
        this.pageSize = value
        this.pageNum = 1
        if (this.searchValue) {
          this.getAgent(this.searchValue)
        }else{
          this.getAgent()
        }
      },
      // 下一步
      next(){
        if(this.add_ver==1&&this.tableSelectIdList.length<=0){
          this.$Message.error('请选择设备')
          return false;
        }
        if(this.add_ver<3){
          this.add_ver+=1
        }
        if(this.add_ver==2){
          this.url = window.location.origin
        }
      },
      getScript(){
        let token = getToken()
        let device = this.tableSelectIdList
        var data = {device_id:device,url:this.url,token:token}
        assetOpeAgent(data).then(res => {
          if (res.data.code === -1) {
            this.$Message.error('请填入有效Token')
            this.is_script = 0
            // this.device_list = res.data.data
          }else if(res.data.code === 0){
            this.is_script = 1
            this.script = res.data.script
          } else {
            this.$Message.error('暂无数据')
          }
        })
      },
      // 上一部
      before(){
        if(this.add_ver!=0){
          this.add_ver-=1
        }
      },
      // 复制脚本
      copy(){
        var Url2=document.getElementById("script");
        Url2.select(); // 选择对象
        document.execCommand("Copy"); // 执行浏览器复制命令
        this.$Message.success('复制成功')
      },
      // 完成安装
      finash(){
        this.addModal=false
        this.close_agent()
        this.getAgent()
      },
      // 关闭窗口
      close_agent(){
        this.add_ver=0
        this.is_script = 0
        this.token = ""
        this.script = ""
        this.tableSelectIdList = []
      }
    },
    mounted(){
      this.getAgent()
      this.getDeviceList()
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