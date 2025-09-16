<style>
  .avator{
    border-radius: 50%;
      width: 24px;
      height: 24px;
      background-color: #f5f5f5;
      margin: auto 5px;
  }
  .user-name{
    padding: 0 3px;
      flex: 1;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
  }
  .user{
    width: 140px;
      height: 40px;
      line-height: 40px;
      box-sizing: border-box;
      display: flex;
      flex-direction: row;
      margin: 7px 5px;
  }
  .title{
    color: #c7c0c0;
    margin-left: 10%;
  }
  .setting{
    float:right;
  }
  .left{margin-right: 10px}
  .right{margin-left: 10px}
  .role-group {
      margin-bottom: 20px;
      display: flex;
      border: 1px solid #e0e0e0;
  }
  .role-group .group-mid {
      flex: 0 0 210px;
      border-right: 1px solid #e0e0e0;
      background-color: #fff;
  }
  .role-group .group-right {
      flex: 1;
  }
  .role-group .group-left .group-name {
      width: 90%;
      margin: 0px auto 0;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
  }
  .role-group .group-mid .mid-head {
      height: 36px;
      line-height: 36px;
      text-indent: 8px;
      background-color: #fafafa;
      border-bottom: 1px solid #e0e0e0;
  }
  .role-group .group-mid .mid-body {
      height: 114px;
      line-height: 24px;
      font-size: 12px;
      color: #999;
  }
  .role-group .group-mid .mid-body .description {
      width: 190px;
      margin: 10px auto 0;
  }
  .role-group .group-right .right-head {
      height: 36px;
      line-height: 36px;
      text-indent: 8px;
      background-color: #fafafa;
      border-bottom: 1px solid #e0e0e0;
  }
  .role-group .group-right .right-body {
      height: 131px!important;
      background-color: #fff;
  }
  .role-group .group-right .right-body .nano-content.fake {
      height: 100%;
      overflow: hidden;
  }
  .role-group .group-right .right-head .count {
      color: #999;
  }
  .role-group .group-right .right-head .set-creator.disabled {
      filter: grayscale(1);
      opacity: .52;
      cursor: default;
  }
</style>
<style>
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
    border: 1px solid #dadada;
    padding: 8px 16px;
    text-align: left;
  }

  .tab th{
    background: #f7f7f7;
    white-space: nowrap;
    color: #5c6b77;
    font-weight: 600;

    border: 1px solid #dadada;
    padding: 8px 16px;
    text-align: left;
  }
  .host{
    color: #000 !important;
    font-size:15px;
  }
  .grid_border{
    background-color:#e8eaec70;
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
  <Card>
    <List>
      <Tabs name="tabs">
        <TabPane label="团队信息" name="team" icon="ios-list-box">
          <List >
              <ListItem>
                <Avatar shape="square" size="large" :style="{color:'#fff' ,backgroundColor: teamInfo.color,marginRight: '10px'}">{{teamInfo.avator}}</Avatar>
                <span style="font-size: 20px;color:#000">{{teamInfo.name}}</span>
              </ListItem>
              <ListItem><span style="color:#999">创始人　：</span><Avatar :style="{color:'#fff' ,backgroundColor: '#2b85e4',marginRight: '10px'}">{{teamInfo.c_avator}}</Avatar>{{teamInfo.c_nickname}}</ListItem>
              <ListItem><span style="color:#999">团队成员：</span>{{teamInfo.memberNum}}</ListItem>
              <ListItem><span style="color:#999">创建时间：</span>{{teamInfo.time}}</ListItem>
            </List>
        </TabPane>
        <TabPane label="团队成员" name="member" icon="md-contacts">
          <Row :gutter="16" >
              <Col span="4" style="margin-top:10px;" v-for="i in teamMember">
                  <Card :bordered="true" shadow style="border: 1px solid #ccc;">
                      <center slot="title" style="height:100%">
                        <Avatar size="large" :style="{color:'#fff' ,backgroundColor: '#2b85e4',marginRight: '10px'}">{{i.avator}}</Avatar>
                      </center>
                      <center><span>{{i.nickname}}</span></center>
                      <p style="margin-bottom: 10px;"><span style="color:#2b85e4"><Icon type="md-phone-portrait" size="18" style="margin-right: 5px"/>{{i.phone}}</span></p>
                      <p style="margin-bottom: 10px;"><span style="color:#2b85e4"><Icon type="md-mail" size="18" style="margin-right: 5px"/>{{i.email}}</span></p>
                  </Card>
              </Col>
              <Col span="4" style="margin-top:10px;">
                  <Card :bordered="true" shadow style="border: 1px dashed #ccc;cursor: pointer;" >
                      <center slot="title" style="height:100%" @click="add_member">
                        <Icon type="ios-add-circle-outline" color="#2b85e4" size="78"/>
                      </center>
                      <center><span style="color:#2b85e4;font-weight: 100;font-size: 30px;cursor:pointer" @click="add_member">添加成员</span></center>
                  </Card>
              </Col>
          </Row>
        </TabPane>
        <TabPane label="成员权限" name="memberqx" icon="md-unlock">
          <List>
            <Tabs type="card" name="qx">
                <TabPane label="角色管理" tab="qx" icon="md-contacts">
                  <Button icon="md-sync" style="margin-bottom: 10px;margin-right: 10px" title="刷新" @click="rest_mem"></Button>
                  <Button type="primary" icon="md-add" style="margin-bottom: 10px" @click="create_mem">新增角色</Button>
                  
                  <br/>
                  <!-- 角色组 -->
                  <div v-for="i in roleList">
                    <div class="role-group">
                      <div class="group-left creator" style="border-right: 1px solid #e0e0e0;width:7%">
                        <center style="margin-top: 50%;"><Icon type="md-person" size="30" color="#2b85e4"/></center>
                        <center class="group-name" :title="i.role_name">{{i.role_name}}</center>
                      </div>
                      <div class="group-mid">
                        <div class="mid-head">角色说明</div>
                        <div class="mid-body">
                          <div class="description">{{i.description}}</div>
                        </div>
                      </div>
                      <div class="group-right">
                        <div class="right-head">成员<span class="count">（{{i.member}}人）</span>
                          <span style="float: right;color:#2d8cf0;margin-right:10px;cursor:pointer;" @click="transfer(i.role_id)" v-if="i.is_admin==1"><Icon type="md-git-compare" size="18"/>转移身份</span>
                          <span style="float: right;color:#2d8cf0;margin-right:10px;cursor:pointer;" @click="add(i.role_id)" v-else><Icon type="ios-add-circle-outline" size="18"/>添加成员</span>
                        </div>
                        <div class="right-body" >
                          <div class="nano-content fake" >
                            <div class="user" style="float:left" v-for="j in i.user_info">
                              <Avatar size="large" :style="{color:'#fff' ,backgroundColor: '#2b85e4',marginRight: '10px'}">{{j.avator}}</Avatar>
                              <div class="user-name" :title="j.nickname">{{j.nickname}}</div>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </TabPane>
                <TabPane label="菜单授权" tab="qx" icon="ios-list-box">
                  <div>
                    <Button icon="md-sync" style="margin-bottom: 10px;margin-right: 10px" title="刷新" @click="rest_menu"></Button>
                    <div class="ivu-alert ivu-alert-info ivu-alert-with-icon" style="float: right;width: 96%;height: 32px">
                      <span class="ivu-alert-icon">
                        <i class="ivu-icon ivu-icon-ios-information-circle"></i>
                      </span>
                      <span class="ivu-alert-message">团队主管理默认拥有所有权限，不可剥夺</span>
                      <span class="ivu-alert-desc"></span>
                    </div>
                  </div>
                  <table class="tab">
                    <thead>
                      <tr>
                        <th>主菜单</th>
                        <th>子菜单</th>
                        <th>角色</th>
                        <th style="width: 5%;">操作</th>
                      </tr>
                    </thead>
                    <tbody v-for="i in menuList">
                        <tr v-if="i.count > 1">
                          <td :rowspan="i.count" style="background: #efefef;color:#000"><span class="host">{{i.name}}</span></td>
                        </tr>
                        <tr v-else>
                          <td colspan="2" :rowspan="i.count" style="background: #efefef;color:#000"><span class="host">{{i.name}}</span></td>
                          <td>
                            <div class="nano-content fake" >
                              <div class="user" style="float:left" v-for="f in i.r_list">
                                <Avatar size="large" :style="{color:'#fff' ,backgroundColor: '#2b85e4',marginRight: '10px'}">{{f.avator}}</Avatar>
                                <div class="user-name" :title="f.name">{{f.name}}</div>
                              </div>
                            </div>
                          </td>
                          <td style="text-align: center;cursor: pointer;" @click="menu_setting(i.menu_id)">
                            <a href="javascript:void(0)" style="color: #439fe0;font-size: 15px;">设置</a>
                          </td>
                        </tr>
                        <tr v-for="j in i.c_menu">
                          <td ><span class="host">{{j.name}}</span></td>
                          <td>
                            <div class="nano-content fake" >
                              <div class="user" style="float:left" v-for="k in j.role_list">
                                <Avatar size="large" :style="{color:'#fff' ,backgroundColor: '#2b85e4',marginRight: '10px'}">{{k.avator}}</Avatar>
                                <div class="user-name" :title="k.name">{{k.name}}</div>
                              </div>
                            </div>
                          </td>
                          <td style="text-align: center;cursor: pointer;"  @click="menu_setting(j.menu_id)">
                            <a href="javascript:void(0)" style="color: #439fe0;font-size: 15px;">设置</a>
                          </td>
                        </tr>
                    </tbody>
                  </table>
                </TabPane>
                <TabPane label="功能授权" tab="qx" icon="ios-options">
                  <div>
                    <Button icon="md-sync" style="margin-bottom: 10px;margin-right: 10px" title="刷新" @click="rest_menu"></Button>
                    <div class="ivu-alert ivu-alert-info ivu-alert-with-icon" style="float: right;width: 96%;height: 32px">
                      <span class="ivu-alert-icon">
                        <i class="ivu-icon ivu-icon-ios-information-circle"></i>
                      </span>
                      <span class="ivu-alert-message">团队主管理默认拥有所有权限，不可剥夺</span>
                      <span class="ivu-alert-desc"></span>
                    </div>
                  </div>
                  <table class="tab">
                    <thead>
                      <tr>
                        <th>主菜单</th>
                        <th>子菜单</th>
                        <!-- <th>角色</th> -->
                        <th style="width: 5%;">操作</th>
                      </tr>
                    </thead>
                    <tbody v-for="i in menuList">
                        <tr v-if="i.count > 1">
                          <td :rowspan="i.count" style="background: #efefef;color:#000"><span class="host">{{i.name}}</span></td>
                        </tr>
                        <tr v-else>
                          <td colspan="2" :rowspan="i.count" style="background: #efefef;color:#000"><span class="host">{{i.name}}</span></td>
                          <!-- <td>
                            <div class="nano-content fake" >
                              <div class="user" style="float:left" v-for="f in i.r_list">
                                <Avatar size="large" :style="{color:'#fff' ,backgroundColor: '#2b85e4',marginRight: '10px'}">{{f.avator}}</Avatar>
                                <div class="user-name" :title="f.name">{{f.name}}</div>
                              </div>
                            </div>
                          </td> -->
                          <td style="text-align: center;cursor: pointer;" @click="func_setting(i.menu_id)">
                            <a href="javascript:void(0)" style="color: #439fe0;font-size: 15px;">设置</a>
                          </td>
                        </tr>
                        <tr v-for="j in i.c_menu">
                          <td ><span class="host">{{j.name}}</span></td>
                          <!-- <td>
                            <div class="nano-content fake" >
                              <div class="user" style="float:left" v-for="k in j.role_list">
                                <Avatar size="large" :style="{color:'#fff' ,backgroundColor: '#2b85e4',marginRight: '10px'}">{{k.avator}}</Avatar>
                                <div class="user-name" :title="k.name">{{k.name}}</div>
                              </div>
                            </div>
                          </td> -->
                          <td style="text-align: center;cursor: pointer;"  @click="func_setting(j.menu_id)">
                            <a href="javascript:void(0)" style="color: #439fe0;font-size: 15px;">设置</a>
                          </td>
                        </tr>
                    </tbody>
                  </table>
                </TabPane>
            </Tabs>
          </List>
        </TabPane>
        <!-- <TabPane label="操作日志" name="log" icon="logo-buffer">
          
        </TabPane> -->
      </Tabs>
    </List>
    <Modal v-model="createMem" title="新增角色" :loading=true :footer-hide=true @on-cancel="cancel_mem">
      <Form ref="formMem_role" :model="mem" :rules="ruleMem" :label-width="80">
        <FormItem label="名称" prop="names">
            <Input type="text" v-model="mem.names" maxlength="12" placeholder="角色名称最多不可超过12个字符"></Input>
        </FormItem>
        <FormItem label="说明" prop="description">
            <Input v-model="mem.description" maxlength="100" type="textarea" :autosize="{minRows: 2,maxRows: 5}" placeholder="请输入角色的说明信息，最大长度不可超过100个字符"></Input>
        </FormItem>
        <FormItem>
            <Button type="primary" @click="addMember('formMem_role')">添加</Button>
            <Button @click="resetMember('formMem_role')" style="margin-left: 8px">重置</Button>
        </FormItem>
      </Form>
    </Modal>
    <Modal v-model="addMem" title="添加成员" :loading=true :footer-hide=true>
      <Transfer
        :titles="tranferTitles"
        :data="source"
        :target-keys="targetKeys"
        filterable
        :filter-method="filterMethod"
        @on-change="handleChange">
      </Transfer>
    </Modal>
    <Modal v-model="changeMem" title="转移身份" :loading=true :footer-hide=true>
      <Transfer
        :titles="memTitles"
        :data="left"
        :target-keys="right"
        filterable
        :filter-method="filterMethod"
        @on-change="memChange">
      </Transfer>
    </Modal>
    <Modal v-model="changeMenu" title="菜单授权" :loading=true :footer-hide=true>
      <Transfer
        :titles="menuTitles"
        :data="menuLeft"
        :target-keys="menuRight"
        filterable
        :filter-method="filterMethod"
        @on-change="menuChange">
      </Transfer>
    </Modal>
    <Modal v-model="changeFunc" title="功能授权" :loading=true :footer-hide=true>
      <Table border size="small" :columns="funcColumns" :data="func_list"/>
    </Modal>
    <Modal v-model="changeMember" title="添加成员" :loading=true :footer-hide=true>
      <Form ref="formMem" :model="formMember" :rules="ruleMember">
        <FormItem label="用户名" prop="username">
            <Input v-model="formMember.username"></Input>
        </FormItem>
        <FormItem label="昵称" prop="nickname">
            <Input v-model="formMember.nickname"></Input>
        </FormItem>
        <FormItem label="手机号码" prop="phone">
            <Input v-model="formMember.phone"></Input>
        </FormItem>
        <FormItem label="电子邮箱" prop="email">
            <Input v-model="formMember.email"></Input>
        </FormItem>
        <FormItem label="密码" prop="password">
            <Input password  type="password" v-model="formMember.password" placeholder="8-20位字母、数字和特殊符号组合"></Input>
        </FormItem>
        <FormItem label="确认密码" prop="repassword">
            <Input password  type="password" v-model="formMember.repassword"></Input>
        </FormItem>
        <FormItem label="角色组" prop="role">
            <Select v-model="formMember.role" filterable multiple>
                <Option v-for="i in u_list" :value="i.role_id" :key="i.role_id">{{i.name}}</Option>
            </Select>
        </FormItem>
        <FormItem>
            <Button type="primary" @click="handleMem('formMem')">添加</Button>
            <Button @click="memReset('formMem')" style="margin-left: 8px">重置</Button>
        </FormItem>
    </Form>
    </Modal>
  </Card>
  
</template>

<script>
import {getTeamList,getTeam,getTeamMember,getTeamRole,getRoleUser,getRoleAdmin,getMenus,giveMenu,operationMenuRole} from '@/api/dashboard/home.js'
import {operationRole,operationRoleUser,giveMenuFunc,getMem,MemFunc,createMember} from '@/api/user.js'
export default {
  data () {
    const validatePasswd = (rule, value, callback) => {
      let regex = new RegExp(
        '(?=.*[0-9])(?=.*[a-zA-Z])(?=.*[^a-zA-Z0-9]).{8,20}'
      )
      if (value === '') {
        callback(new Error('新密码不能为空'))
      } else if (!regex.test(value)) {
        return callback(
          new Error('密码为8-20位的字母、数字和特殊符号的组合，请重新输入!')
        )
      } else {
        if (this.formMember.repassword !== '') {
          // 对第二个密码框单独验证
          this.$refs.formMem.validateField('repassword')
        }
        callback()
      }
    }
    const validateUsername = (rule, value, callback) => {
      let regex = new RegExp(
        // '(?=.*[0-9])(?=.*[a-zA-Z])(?=.*[^a-zA-Z0-9]).{6,16}'
        '(?!^\d+$)(?!^[a-zA-Z]+$)[0-9a-zA-Z].{6,16}'
      )
      if (value === '') {
        callback(new Error('用户名不能为空'))
      } else if (!regex.test(value)) {
        return callback(
          new Error('用户名为6-16位的字母、数字组合，请重新输入!')
        )
      } else {
        callback()
      }
    }
    const validateRePass = (rule, value, callback) => {
      if (value === '') {
        callback(new Error('请再一次输密码'))
      } else if (value !== this.formMember.password) {
        callback(new Error('两次密码输入不一致'))
      } else {
        callback()
      }
    }
    return {
      tranferTitles: ['成员列表', '已有成员'],
      memTitles: ['团队成员', '主管理员'],
      menuTitles: ['角色组', '已授权角色'],
      source:[],
      func_list:[],
      u_list:[],
      role_model:[],
      left:[],
      menuLeft:[],
      menuRight:[],
      role_id:"",
      admin_id:"",
      menu_id:"",
      targetKeys:[],
      right:[],
      teamList: {},
      teamInfo: {},
      teamMember: {},
      createMem:false,
      changeMem:false,
      changeMenu:false,
      changeFunc:false,
      changeMember:false,
      addMem:false,
      roleList:{},
      menuList:[],
      mem: {
        names: '',
        description: ''
      },
      ruleMem: {
        names: [
            { required: true, message: '请输入名称', trigger: 'blur' }
        ],
        description :[
            { required: true, message: '请输入角色说明', trigger: 'blur' }
        ],
      },
      formMember:{
        username:"",
        nickname:"",
        password:"",
        repassword:"",
        phone:"",
        email:"",
        role:"",
      },
      ruleMember:{
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          { validator: validateUsername, trigger: 'blur' }
        ],
        nickname :[
            { required: true, message: '请输入昵称', trigger: 'blur' }
        ],
        phone :[
            { required: true, message: '请输入手机号码', trigger: 'blur' },
            { pattern: /^1[3456789]\d{9}$/, message: "手机号码格式不正确", trigger: "blur" }
        ],
        email :[
            { required: true, message: '请输入电子邮箱', trigger: 'blur' },
            { type: 'email', message: '邮箱格式错误,请重新输入', trigger: 'blur' }
        ],
        role :[
            {type: 'array', required: true, message: '请选择角色组', trigger: 'change' }
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { validator: validatePasswd, trigger: 'blur' }
        ],
        repassword: [
          { required: true, message: '请再次输入密码', trigger: 'blur' },
          { validator: validateRePass, trigger: 'blur' }
        ],
      },
      funcColumns: [
          { title: '功能', key: 'func_name'},
          { title: '角色', key: 'mem', minWidth: 250,
            render: (h, params) => {
              return h(
                'Select',
                {
                  props: {
                    value: params.row.mem.length > 0 ? params.row.mem : [],
                    multiple: true,
                    filterable: true,
                    transfer: true
                  },
                  on: {
                    'on-change': event => {
                      let user_list = params.row.mem.length > 0 ? params.row.mem : []
                      this.change_func(event, user_list, params.row.func_id)
                    }
                  }
                },
                this.u_list.map(item => {
                  return h('Option', {
                    props: {
                      value: item.role_id,
                      label: item.name
                    }
                  })
                })
              )
            }
          } 
      ],
    }
  },
  methods: {
    // 获取用户的团队列表
    getTeamList(){
      getTeamList().then(res => {
        if (res.data.code === 0) {
          this.teamList = res.data.data
        }
      })
    },
    getMenuFunc(){
      getMenuFunc().then(res => {
        if (res.data.code === 0) {
          this.func_list = res.data.data
        }
      })
    },
    // 添加成员
    add_member(){
      this.changeMember = true
    },
    // 获取当前所在的团队信息
    getTeam(){
      getTeam().then(res => {
        if (res.data.code === 0) {
          this.teamInfo = res.data.data
        }
      })
    },
    // 获取当前团队成员信息
    getTeamMember(){
      getTeamMember().then(res => {
        if (res.data.code === 0) {
          this.teamMember = res.data.data
        }
      })
    },
    // 获取当前团队非主管理员成员信息
    getMem(){
      getMem().then(res => {
        if (res.data.code === 0) {
          this.u_list = res.data.data
        }
      })
    },
    // 添加角色组
    create_mem(){
      this.createMem = true
    },
    // 添加角色提交按钮
    addMember(){
      var that = this
      that.$refs.formMem_role.validate(valid => {
        if (valid) {
          const dataInfo = {
            role_name: that.mem.names,
            description: that.mem.description
          }
          operationRole(dataInfo,'post').then(res => {
            if (res.data.code === 0) {
              that.$Message.success(res.data.msg)
              var role_id = res.data.new_id
              var arr = {'role_id':role_id,'role_name':that.mem.names,'description':that.mem.description,'member':0,'user_info':[],'is_admin':0}
              that.roleList.push(arr)
              that.mem.names = ""
              that.mem.description = ""
              that.createMem = false
              that.getMem()
            }else{
              that.$Message.warning(res.data.msg)
              that.mem.names = ""
              that.mem.description = ""
              that.createMem = false
            }
          })
        }
      })
    },
    resetMember (name) {
      this.$refs[name].resetFields()
    },
    cancel_mem(){
      var that = this
      that.mem.names = ""
      that.mem.description = ""
    },
    // 获取角色组
    getTeamRole(){
      getTeamRole().then(res => {
        if (res.data.code === 0) {
          this.roleList = res.data.data
        }
      })
    },
    rest_mem(){
      this.getTeamRole()
      this.$Message.success('刷新成功')
    },
    // 转移角色
    transfer(role_id){
      // console.log(role_id)
      getRoleAdmin(role_id).then(res => {
        let source = []
        let targetKeys = []
        if (res.data.code === 0) {
          var rights = res.data.data
          var lefts = res.data.mem
          lefts.forEach(item => {
            source.push({
              key: item.user_id.toString(),
              label: item.nickname.toString()
            })
          })
          rights.forEach(item => {
            targetKeys.push(item.user_id.toString())
          })
          this.left = source
          this.right = targetKeys
          this.changeMem = true
          this.admin_id = role_id
        }
      })
    },
    // 添加角色
    add(role_id){
      getRoleUser(role_id).then(res => {
        let source = []
        let targetKeys = []
        if (res.data.code === 0) {
          var right = res.data.data
          var left = res.data.mem
          left.forEach(item => {
            source.push({
              key: item.user_id.toString(),
              label: item.nickname.toString()
            })
          })
          right.forEach(item => {
            targetKeys.push(item.user_id.toString())
          })
          this.source = source
          this.targetKeys = targetKeys
          this.addMem = true
          this.role_id = role_id
        }
      })
    },
    filterMethod (data, query) {
      return data.label.indexOf(query) > -1
    },
    handleChange (newTargetKeys, direction, moveKeys) {
      this.targetKeys = newTargetKeys
      let methodType = "post"
      if (direction === "left") {
          methodType = "delete"
      }
      operationRoleUser( { role_id: this.role_id, user_list: moveKeys }, methodType
        ).then(res => {
        if (res.data.code === 0) {
          this.getTeamRole()
          this.$Message.success(`${res.data.msg}`)
        } else {
          this.$Message.error(`${res.data.msg}`)
        }
      })
    },
    memChange(newTargetKeys, direction, moveKeys){
      if(newTargetKeys.length>1){
        this.$Message.error('主管理员只允许有一个成员')
        return false
      }
      this.right = newTargetKeys
      let methodType = "post"
      if (direction === "left") {
          methodType = "delete"
      }
      operationRoleUser( { role_id: this.admin_id, user_list: moveKeys, is_admin:1 }, methodType
        ).then(res => {
        if (res.data.code === 0) {
          this.getTeamRole()
          this.$Message.success(`${res.data.msg}`)
        } else {
          this.$Message.error(`${res.data.msg}`)
        }
      })
    },
    // 获取当前团队菜单列表
    getMenus(){
      getMenus().then(res => {
        if (res.data.code === 0) {
          this.menuList = res.data.data
        }
      })
    },
    // 菜单设置
    menu_setting(menu_id){
      this.changeMenu = true
      giveMenu(menu_id).then(res => {
        let source = []
        let targetKeys = []
        if (res.data.code === 0) {
          var right = res.data.mem
          var left = res.data.data
          left.forEach(item => {
            source.push({
              key: item.id.toString(),
              label: item.name.toString()
            })
          })
          right.forEach(item => {
            targetKeys.push(item.id.toString())
          })
          this.menuLeft = source
          this.menuRight = targetKeys
          this.changeMenu = true
          this.menu_id = menu_id
        }
      })
    },
    menuChange(newTargetKeys, direction, moveKeys){
      this.menuRight = newTargetKeys
      let methodType = "post"
      if (direction === "left") {
          methodType = "delete"
      }
      operationMenuRole( { menu_id: this.menu_id, role_list: moveKeys}, methodType
        ).then(res => {
        if (res.data.code === 0) {
          this.getMenus()
          this.$Message.success(`${res.data.msg}`)
        } else {
          this.$Message.error(`${res.data.msg}`)
        }
      })
    },
    // 权限细分
    func_setting(menu_id){
      this.changeFunc = true
      giveMenuFunc(menu_id).then(res => {
        this.func_list = res.data.data
      })
    },
    // 移除角色
    change_func(event,value,func_id){
      if (event.join(",") != value.join(",")) {
        let user_list =  event ? event : []
        let data = {list:user_list,func_id:func_id,role:value}
        MemFunc(data).then(
          res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`);
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          }
        );
      }
    },
    // 刷新菜单
    rest_menu(){
      this.getMenus()
      this.$Message.success('刷新成功')
    },
    // 添加成员
    handleMem(){
      this.$refs.formMem.validate(valid => {
        if (valid) {
          const dataInfo = {
            username: this.formMember.username,
            nickname: this.formMember.nickname,
            phone: this.formMember.phone,
            email: this.formMember.email,
            password: this.formMember.password,
            role: this.formMember.role,
          }
          createMember(dataInfo).then(res => {
            if (res.data.code === 0) {
              this.getTeamMember()
              this.getTeamRole()
              this.$Message.success(`${res.data.msg}`)
              this.changeMember = false
            } else {
              this.$Message.error(`${res.data.msg}`)
            }
          })
        }
      })
    },
    // 重置
    memReset(value){
      this.$refs[value].resetFields()
    },
    // 取消
    cancel_member(){
      this.changeMember = false
      this.$refs['formMem'].resetFields()
    },
  },
  mounted () {
    this.getTeamList()
    this.getTeam()
    this.getTeamMember()
    this.getTeamRole()
    this.getMenus()
    this.getMem()
  },
}
</script>