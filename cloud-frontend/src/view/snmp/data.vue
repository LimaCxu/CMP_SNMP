<template>
  <Card>
    <Row :gutter="16" >
      <Col span="4" style="margin-top:10px;" v-for="i in dashboard_data">
        <Card :bordered="true"   style="border: 1px solid #ccc;cursor: pointer;" >
          <a href="#" slot="extra" style="color:#f02d2d" title="删除" @click="del(i.id)"><Icon type="md-close-circle" size="20"/></a>
          <div @click="details(i.id)">
            <center slot="title" style="height:100%;border-bottom: 1px solid #e8eaec;padding: 14px 16px;line-height: 1;">
              <Avatar size="large" :style="{color:'#fff' ,backgroundColor: '#2b85e4',marginRight: '10px'}">{{i.avator}}</Avatar>
            </center>
            <center><span>{{i.name}}</span></center>
            <Poptip word-wrap :content="i.describe" trigger="hover">
              <p style="margin-bottom: 10px;height:63px;display: -webkit-box;-webkit-box-orient: vertical;-webkit-line-clamp: 3;overflow: hidden;" ><span style="color:#2b85e4"><Icon type="md-albums" size="18" style="margin-right: 5px"/>{{i.describe}}</span></p>
            </Poptip>
          </div>
        </Card>
      </Col>
      <Col span="4" style="margin-top:10px;">
        <Card :bordered="true"  style="border: 1px dashed #ccc;cursor: pointer;height: 200px" >
          <div @click="add_dashboard">
            <center slot="title" style="height:100%">
              <Icon type="ios-add-circle-outline" color="#2b85e4" size="85"/>
            </center>
            <center><span style="color:#2b85e4;font-weight: 100;font-size: 32px;cursor:pointer">添加仪表盘</span></center>
          </div>
        </Card>
      </Col>
    </Row>
    <Modal v-model="modalCreate.modalVisible"  :title="modalCreate.modalTitle" :loading=true :footer-hide=true width="540" :mask-closable=false>
      <Form ref="formValidate" :model="formValidate" :rules="ruleValidate" :label-width="85">
        <FormItem label="面板名称" prop="name">
          <Input v-model="formValidate.name" :maxlength="20" placeholder='请输入面板名称'></Input>
        </FormItem>
        <FormItem label="描述" prop="describe">
          <Input v-model="formValidate.describe" type="textarea" :autosize="{minRows: 2,maxRows: 10}" :maxlength="300" placeholder="简单描述下吧"></Input>
        </FormItem>
        <FormItem>
          <Button type="primary" @click="handleSubmit('formValidate')">提交</Button>
          <Button @click="handleReset('formValidate')" style="margin-left: 8px">重置</Button>
        </FormItem>
      </Form>
    </Modal>
    <Modal v-model="show_delete_dash" width="360">
      <p slot="header" style="color:#f60;text-align:center">
          <Icon type="ios-information-circle"></Icon>
          <span>删除确认</span>
      </p>
      <div style="text-align:center">
          <p>确定删除该仪表盘？</p>
      </div>
      <div slot="footer">
          <Button type="error" size="large" long @click="is_del">删除</Button>
      </div>
    </Modal>
  </Card>
</template>
<script>
  import { getDashboards,operationDashboard,delDashboards } from '@/api/cmdb2/snmp.js'
  export default {
    data () {
      return {
        show_delete_dash:false,
        del_id:'',
        dashboard_data:[],
        formValidate: {
          id: null,
          name: '',
          describe: '',
        },
        ruleValidate: {
          name: [{ required: true, message: "名称不能为空", trigger: "blur"}],
          describe: [{ required: true, message: "描述信息不可为空", trigger: "blur"}],
        },
        modalCreate: {
          modalVisible: false,
          modalTitle: '新建看板',
        },
        editModalData: null,
      }
    },
    methods: {
      getDashboards () {
        getDashboards().then(res => {
          if (res.data.code === 0) {
             this.dashboard_data = res.data.data
          } else {
            this.$Message.error('暂无数据')
          }
        })
      },
      // 删除仪表盘
      del(id){
        this.del_id = id
        this.show_delete_dash = true
        
      },
      is_del(){
        delDashboards({id:this.del_id}).then(res => {
          if (res.data.code === 0) {
            this.$Message.success('删除成功')
            this.del_id = ""
            this.show_delete_dash = false
            this.getDashboards()
          } else {
            this.$Message.error('暂无数据')
          }
        })
      },
      // 重置
      handleReset(name) {
        this.$refs[name].resetFields();
      },
      // 添加仪表盘
      add_dashboard(){
        this.modalCreate.modalVisible = true
        this.modalCreate.modalTitle = '新建看板'
        this.editModalData = 'post'
      },
      handleSubmit(){
        var that = this
        that.$refs.formValidate.validate(valid => {
          if (valid) {
            const dataInfo = {
              name: that.formValidate.name,
              describe: that.formValidate.describe
            }
            operationDashboard(dataInfo,'post').then(res => {
              if (res.data.code === 0) {
                that.$Message.success('新建成功')
                that.formValidate.name = ""
                that.formValidate.describe = ""
                that.modalCreate.modalVisible = false
                that.getDashboards()
              }else{
                that.$Message.warning(res.data.msg)
                that.formValidate.name = ""
                that.formValidate.describe = ""
                that.modalCreate.modalVisible = false
              }
            })
          }
        })
      },
      // 查看仪表盘
      details(id){
        this.$router.push({name:"snmp_dashboards",query:{id:id}})
      }
    },
    mounted(){
      this.getDashboards()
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