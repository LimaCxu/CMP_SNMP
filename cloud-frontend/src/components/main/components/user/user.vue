<style>
  .teams_list{
    width:100%;
  }
  .teams_list ul li span span{
    left: calc(33% - 0px) !important;
  }
  .container{
    color: #3c4353;
    padding: 4px;
  }
  .container .titleBox{
    margin-bottom: 10px;
  }
  .container .titleBox .titleBorder{
    width: 4px;
    background-color: #4e8bcb;
    margin-right: 8px;
    display: inline-block;
    height: 14px;
    line-height: 22px;
    vertical-align: middle;
    -webkit-transform: translateY(-2px);
    transform: translateY(-2px);
  }
  .container .titleBox .tt{
    font-size: 14px;
    font-weight: 500;
    color: #3c4353;
  }
  .form{
    margin-left: 30px;
    line-height: 30px;
  }
  .form .input{
    font-weight: 600;
    margin-top: 10px;
  }
  .form .inputText{
    margin-left: 30px;
    font-size: 12px;
  }
  .container .titleTip{
      margin-right: 20px;
  }
  .titleLeft{
    width: 80px;
    display: inline-block;
  }
</style>
<template>
  <div class="user-avator-dropdown">
    
    <Dropdown @on-click="aboutClick">
      <span class="ivu-avatar ivu-avatar-circle ivu-avatar-default" style="margin-right: 15px;margin-left: 5px;background: #203340">
        <span class="ivu-avatar-string" style="transform: scale(1); position: absolute; display: inline-block; left: calc(50% - 12px);">
          <i class="ivu-icon ivu-icon-md-help" style="font-size: 23px;"></i>
        </span>
      </span>
      <!-- <Avatar style="color: #fff;background-color: #;margin-right: 10px;"><Icon :size="23" type="md-help"></Icon></Avatar> -->
      <DropdownMenu slot="list">
        <DropdownItem name="about">关于</DropdownItem>
      </DropdownMenu>
    </Dropdown>
    <Dropdown @on-click="handleClick">
      <!-- <Avatar /> -->
      <Avatar style="color: #fff;background-color: #2b85e4;margin-right: 10px;">{{userAvator}}</Avatar>{{ nickName }}
      <!-- <p style="" >xxxx</p> -->
      <Icon :size="18" type="md-arrow-dropdown"></Icon>
      <DropdownMenu slot="list">
        <DropdownItem><router-link :to="{name: 'personal'}" style="color:#515a6e;">个人信息</router-link></DropdownItem>
        <DropdownItem>{{roleName}}</DropdownItem>
        <DropdownItem name="changepasswrod">修改密码</DropdownItem>
        <DropdownItem name="logout">退出登录</DropdownItem>
      </DropdownMenu>
    </Dropdown>
    <!-- <Dropdown style="margin-left: 10px" @on-click="changeTeam" transfer-class-name="teams_list"> -->
      <!-- <span><Icon type="ios-grid" color="#ed4014" size="20"/>{{teamInfo.name}}</span> -->
      <!-- <Icon :size="18" type="md-arrow-dropdown"></Icon> -->
      <!-- <DropdownMenu slot="list" v-for="i in teamList" style="width:100%">
        <DropdownItem :name="i.id" >
          <Avatar shape="square" :style="{color:'#fff' ,backgroundColor: i.color,marginRight: '10px'}">{{i.avator}}</Avatar>{{i.name}}
          <Icon type="md-checkmark-circle-outline" style="margin-left: 10px" color="#19be6b" size="20" v-if="i.active == 1"/>
        </DropdownItem>
      </DropdownMenu> -->
    <!-- </Dropdown> -->
    <Modal v-model="modalAbout" title="关于闲云CMP平台" :loading=true :footer-hide=true :width="700">
      <div class="container">
        <div class="titleBox">
          <span class="titleBorder"></span>
          <span class="tt">License</span>
        </div>
        <div class="form">
          <div class="input">序列号</div>
          <div class="inputText">
            <div>
              Y6 06 02 00 DF CB AB 1F - 42 24 66 c2 5e 35 93 5b-2a c6
            </div>
          </div>
          <div class="input">证书信息</div>
          <div class="inputText">
            <div>
              <span class="titleTip">证书状态:</span>
              <span>已激活</span>
              <i class="ivu-icon ivu-icon-md-checkmark-circle" style="font-size: 20px; color: rgb(112, 182, 3);"></i>
            </div>
            <div style="margin-bottom: 10px;">
              <div style="float: left;">
                <span class="titleTip">生效时间:</span>
                2021-01-01 12:00:00
              </div>
              <div style="margin-left: 50%;">
                <span class="titleTip">到期时间:</span>
                2026-01-01 12:00:00
              </div>
            </div>
          </div>
        </div>
        <div class="titleBox">
          <span class="titleBorder"></span>
          <span class="tt">版本信息</span>
        </div>
        <div class="form">
          <div>
            <span class="titleLeft">系统名称</span>
            LeisureCloud-闲云CMP平台
          </div>
          <div>
            <span class="titleLeft">公司名称</span>
            山东云管家数据科技有限公司
          </div> 
          <div>
            <span class="titleLeft">网址</span>
            <a href="http://www.chinaygj.com" target="_blank">www.chinaygj.com</a>
          </div>
          <div>
            <span class="titleLeft">系统版本</span> v1.1.0
          </div>
          <div>
            <span class="titleLeft">版权所有</span>
            Copyright © 2021山东云管家数据科技有限公司
          </div>
        </div>
      </div>
    </Modal>
    <Modal v-model="modalVisible" title="修改密码" :loading=true :footer-hide=true>
      <Form ref="formCustom" :model="form" :rules="ruleCustom" :label-width="80">
        <FormItem label="旧密码" prop="oldPasswd">
            <Input type="password" v-model="form.oldPasswd"></Input>
        </FormItem>
        <FormItem label="新密码" prop="newPasswd">
            <Input type="password" v-model="form.newPasswd"></Input>
        </FormItem>
        <FormItem label="确认密码" prop="passwdCheck">
            <Input type="password" v-model="form.passwdCheck"></Input>
        </FormItem>
        <FormItem>
            <Button type="primary" @click="handleSubmit('formCustom')">提交</Button>
            <Button @click="handleReset('formCustom')" style="margin-left: 8px">重置</Button>
        </FormItem>
      </Form>
    </Modal>
    <Modal v-model="modalTeam" title="创建团队" :loading=true :footer-hide=true>
      <Form ref="formTeame" :model="formteame" :rules="ruleTeam" :label-width="80">
        <FormItem label="团队名称" prop="teame_name">
            <Input type="text" maxlength="12" v-model="formteame.teame_name"></Input>
        </FormItem>
        <FormItem>
            <Button type="primary" @click="handleTeam('formTeame')">提交</Button>
            <Button @click="restTeam('formTeame')" style="margin-left: 8px">重置</Button>
        </FormItem>
      </Form>
    </Modal>
  </div>
</template>

<script>
import './user.less'
import { mapActions } from 'vuex'
import {createTeam,getTeam,getTeamList} from '@/api/dashboard/home.js'
export default {
  name: 'User',
  props: {
    userAvator: {
      type: String,
      default: ''
    },
    nickName: {
      type: String,
      default: 'cloud'
    },
    roleName:{},
    teamInfo:{},
    teamList:{},
  },
  data () {
    const validateOldPasswd = (rule, value, callback) => {
      if (!value) {
        return callback(new Error('密码不能为空'))
      } else {
        callback()
      }
    }
    const validateNewPasswd = (rule, value, callback) => {
      let regex = new RegExp(
        '(?=.*[0-9])(?=.*[a-zA-Z])(?=.*[^a-zA-Z0-9]).{8,30}'
      )
      if (value === '') {
        callback(new Error('新密码不能为空'))
      } else if (!regex.test(value)) {
        return callback(
          new Error('密码至少为8位的字母、数字和特殊符号的组合，请重新输入!')
        )
      } else {
        if (this.form.passwdCheck !== '') {
          // 对第二个密码框单独验证
          this.$refs.formCustom.validateField('passwdCheck')
        }
        callback()
      }
    }
    const validatePassCheck = (rule, value, callback) => {
      if (value === '') {
        callback(new Error('请再一次输入你的密码'))
      } else if (value !== this.form.newPasswd) {
        callback(new Error('两次密码输入不一致'))
      } else {
        callback()
      }
    }
    const validateName = (rule, value, callback) => {
      if (!value) {
        return callback(new Error('团队名称不能为空'))
      } else {
        callback()
      }
    }
    return {
      modalAbout:false,
      modalVisible: false,
      modalTeam: false,
      form: {
        newPasswd: '',
        passwdCheck: '',
        oldPasswd: ''
      },
      formteame: {
        teame_name: '',
      },
      ruleCustom: {
        newPasswd: [{ validator: validateNewPasswd, trigger: 'blur' }],
        passwdCheck: [{ validator: validatePassCheck, trigger: 'blur' }],
        oldPasswd: [{ validator: validateOldPasswd, trigger: 'blur' }]
      },
      ruleTeam: {
        teame_name: [{ validator: validateName, trigger: 'blur' }],
      }
    }
  },
  methods: {
    ...mapActions(['handleLogOut', 'handlePassword']),
    handleSubmit () {
      this.$refs.formCustom.validate(valid => {
        if (valid) {
          const dataInfo = {
            old_password: this.form.oldPasswd,
            new_password1: this.form.newPasswd,
            new_password2: this.form.passwdCheck
          }
          this.handlePassword(dataInfo).then(res => {
            if (res.code === 0) {
              this.$Message.success(`${res.msg}`)
              location.reload()
            } else {
              this.$Message.error(`${res.msg}`)
            }
          })
        } else {
          // this.$Message.error('验证失败!')
        }
      })
    },
    handleReset (name) {
      this.$refs[name].resetFields()
    },
    restTeam (name) {
      this.$refs[name].resetFields()
    },
    handleTeam(){
      this.$refs.formTeame.validate(valid => {
        if (valid) {
          let name = this.formteame.teame_name
          createTeam(name).then(res => {
            if (res.data.code === 0) {
              this.formteame.teame_name=""
              this.modalTeam = false
              let team_res = res.data.team_res
              this.$store.state.user.teamList = JSON.stringify(team_res)
              layer.alert('创建团队成功，是否切换到该团队中', { icon: 1, closeBtn: 1,btn: ['确定','取消'] }, function (index) {
                  //关闭弹窗
                  layer.close(index);     
              });
            }else if(res.data.code === 0){
              this.$Message.warning('该团队已存在');
            }else{
              this.$Message.error('创建失败');
            }
          })
        }
      })
    },
    handleClick (name) {
      switch (name) {
        case 'logout':
          this.handleLogOut().then(() => {
            this.$router.push({
              name: 'login'
            })
          })
          break
        case 'createteam':
          this.modalTeam = true
          break
        case 'changepasswrod':
          this.modalVisible = true
          break
      }
    },
    // 切换团队
    changeTeam(value){
      // console.log(value)
    },
    aboutClick(name){
      if(name=='about'){
        this.modalAbout = true
      }
    }
  },
}
</script>
