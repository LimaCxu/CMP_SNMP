<style>
  .titles{
    color: #c7c0c0;
    margin-left: 10%;
  }
  .setting{
    float:right;
  }
  .left{margin-right: 10px}
  .right{margin-left: 10px}
  #nickname{
    border-style:none !important;
  }
</style>
<template>
  <Card style="height:100%;">
      <List >
        <Tabs>
          <TabPane label="个人信息" icon="md-person">
            <List >
              <ListItem>用户名：{{username}}</ListItem>
              <!-- @blur="blurEvent($event)" -->
              <ListItem>昵　称：
                <i-input element-id="nickname" v-model="nickname" maxlength="8" @on-focus="focusEvent" @on-blur="blurEvent($event)" style="width: 300px" />
                <span v-show="is_save" style="margin-left: 10px">
                  <Icon type="ios-checkmark" @click="yes" color="#ed4014" size="30"/>
                  <Icon type="ios-close" style="margin-left: 5px" @click="no" color="#19be6b" size="30"/>
                </span>
                <span v-show="is_save" style="margin-left: 10px;color: #c7c0c0">
                  昵称最多八个字符
                </span>
              </ListItem>
              <ListItem>AuthKey：
                <Button type="primary" @click="selectKey">查看</Button>
              </ListItem>
              <ListItem><Icon type="md-key" color="#2db7f5" size="22"/>&nbsp;登录密码 
                <div style="width: 80%;float: left">
                  <span class="titles">安全性高的密码可以使帐号更安全。建议您定期更换密码，设置一个长度为8至20位，必须包含英文字母与数字或特殊字符的密码。
                  </span>
                </div>
                <div class="setting">
                  <span class="left"><Icon type="md-checkmark-circle" color="#19be6b" size="20"/>&nbsp;已设置</span>|
                  <span class="right" style="cursor:pointer;" @click="update_pwd"><Icon type="ios-create" color="#19be6b" size="20"/>&nbsp;设置</span>
                </div>
              </ListItem>
              <ListItem><Icon type="ios-mail" color="#ff9900" size="22"/>&nbsp;邮箱配置
                <div style="width: 80%;float: left">
                  <span class="titles">
                    您已绑定邮箱 <span style="color:red">{{email}}</span> 将方便您获取系统消息、登录等。
                  </span>
                </div>
                <div class="setting">
                    <span class="left" v-if="email"><Icon type="md-checkmark-circle" color="#19be6b" size="20"/>&nbsp;已设置</span>
                    <span class="left" v-else><Icon type="md-close-circle" color="#ff9900" size="20"/>&nbsp;未设置</span>
                   |<span class="right" style="cursor:pointer;" @click="update_eml"><Icon type="ios-create" color="#19be6b" size="20"/>&nbsp;设置</span>
                </div>
              </ListItem>
              <ListItem><Icon type="ios-call" color="#19be6b" size="22"/>&nbsp;号码配置
                <div style="width: 80%;float: left">
                  <span class="titles">
                    您已绑定手机号码 <span style="color:red">{{phone}}</span> 将方便您获取系统消息、登录等。
                  </span>
                </div>
                <div class="setting">
                    <span class="left" v-if="phone"><Icon type="md-checkmark-circle" color="#19be6b" size="20"/>&nbsp;已设置</span>
                    <span class="left" v-else><Icon type="md-close-circle" color="#ff9900" size="20"/>&nbsp;未设置</span>
                   |<span class="right" style="cursor:pointer;" @click="update_tel"><Icon type="ios-create" color="#19be6b" size="20"/>&nbsp;设置</span>
                </div>
              </ListItem>
            </List>
          </TabPane>
          <!-- <TabPane label="我的团队" icon="md-contacts">
            <Row :gutter="16" >
                <Col span="8" style="margin-top:10px" v-for="i in teamList">
                    <Card :bordered="true" shadow style="border: 1px solid #ccc;">
                        <p slot="title" style="height:100%">
                          <Avatar shape="square" size="large" :style="{color:'#fff' ,backgroundColor: i.color,marginRight: '10px'}">{{i.avator}}</Avatar><span style="font-size: 20px;color:#000">{{i.name}}</span>
                        </p>
                        <p><span>成员人数：</span><span style="color:#999">{{i.member}}人</span></p>
                        <p style="margin-bottom: 10px;"><span>成立时间：</span><span style="color:#999">{{i.time}}</span></p>
                        <p v-if="i.is_admin==0">
                          <Button type="warning" @on-click="goin(i.id)">进入团队</Button>
                          <Button style="margin-left: 10px" type="error" @on-click="quit(i.id)">退出团队</Button>
                        </p>
                        <p v-else>
                          <div v-if="i.active==0">
                            <Button type="warning" @on-click="goin(i.id)">进入团队</Button>
                          </div>
                        </p>
                    </Card>
                </Col>
            </Row>
          </TabPane> -->
        </Tabs>
      </List>
      <Modal v-model="modalVisible" title="修改密码" :loading=true :footer-hide=true>
        <Form ref="formCustom" :model="form" :rules="ruleCustom" :label-width="80">
          <FormItem label="旧密码" prop="oldPasswd">
              <Input type="password" v-model="form.oldPasswd" password></Input>
          </FormItem>
          <FormItem label="新密码" prop="newPasswd">
              <Input type="password" v-model="form.newPasswd" password></Input>
          </FormItem>
          <FormItem label="确认密码" prop="passwdCheck">
              <Input type="password" v-model="form.passwdCheck" password></Input>
          </FormItem>
          <FormItem>
              <Button type="primary" @click="handleSubmit('formCustom')">提交</Button>
              <Button @click="handleReset('formCustom')" style="margin-left: 8px">重置</Button>
          </FormItem>
        </Form>
      </Modal>
      <Modal v-model="modalEmail" title="修改邮箱" :loading=true :footer-hide=true @on-cancel="cancel_eml">
        <Steps :current="current">
            <Step title="验证密码"></Step>
            <Step title="设置邮箱"></Step>
        </Steps>
        <div v-if="current==0">
          <Form ref="formEmail" :model="formEml" :rules="ruleEml" :label-width="80">
            <FormItem label="密码" prop="passwd" style="margin-top:20px;margin-left: -5%">
                <Input type="password" v-model="formEml.passwd" password  @on-blur="pwd($event)"></Input>
            </FormItem>
            <FormItem style="margin:0 25%">
                <Button type="primary" @click="next('formEmail')" id="next">下一步</Button>
            </FormItem>
          </Form>
        </div>
        <div v-if="current==1">
          <Form ref="formEmail2" :model="formEml2" :rules="ruleEml2" :label-width="60">
            <FormItem label="邮箱" prop="email" style="margin-top:20px;margin-left: -3%">
              <Input v-model="formEml2.email" @on-blur="eml($event)"></Input>
            </FormItem>

            <!-- <FormItem label="验证码" prop="v_code" style="margin-top:20px;margin-left: -3%">
              <Input v-model="formEml2.v_code" style="width:69%;" ></Input>
            </FormItem> -->

            <!-- <FormItem style="float: right;margin-top:-12%">
              <Button type="primary" :disabled="disabled" @click="getCode">获取邮箱验证码</Button>
            </FormItem> -->
            <FormItem style="margin:0 25%">
              <Button type="primary" @click="save">保存</Button>
            </FormItem>
          </Form>
        </div>
      </Modal>
      <Modal v-model="modalTel" title="修改号码" :loading=true :footer-hide=true @on-cancel="cancel_tel">
        <Steps :current="current2">
            <Step title="验证密码"></Step>
            <Step title="设置号码"></Step>
        </Steps>
        <div v-if="current2==0">
          <Form ref="formTel" :model="formTel" :rules="ruleTel" :label-width="80">
            <FormItem label="密码" prop="passwd" style="margin-top:20px;margin-left: -5%">
                <Input type="password" v-model="formTel.passwd" password  @on-blur="pwd($event)"></Input>
            </FormItem>
            <FormItem style="margin:0 25%">
                <Button type="primary" @click="next2('formTel')">下一步</Button>
            </FormItem>
          </Form>
        </div>
        <div v-if="current2==1">
          <Form ref="formTel2" :model="formTel2" :rules="ruleTel2" :label-width="60">
            <FormItem label="号码" prop="tel" style="margin-top:20px;margin-left: -3%">
              <Input v-model="formTel2.tel" @on-blur="tel($event)"></Input>
            </FormItem>
            <FormItem style="margin:0 25%">
              <Button type="primary" @click="savePhone">保存</Button>
            </FormItem>
          </Form>
        </div>
      </Modal>
      <Modal v-model="modalKey" title="AuthKey" :loading=true :footer-hide=true width="540">
        <div>
          <span style="word-break:normal; width:auto; white-space:pre-wrap;word-wrap : break-word ;overflow: hidden;padding: 5px;">{{authToken}}</span>
          <div style="float: right">
            <span style="margin-left: 10px;">
              <Icon type="ios-copy" v-clipboard:error="onError" v-clipboard:copy="authToken" v-clipboard:success="copy" title="复制" color="#ed4014" size="30"/>
            </span>
            <span style="margin-left: 10px;">
              <Icon type="ios-refresh-circle" @click="reToken" title="重新获取" color="#2d8cf0" size="30"/>
            </span>
          </div>
        </div>
      </Modal>
  </Card>
</template>

<script>
import { getSysconfig} from '@/api/app'
import {getUserInfo,updateNickname,verificationPwd,sendEmail,getTeamList,saveEmail,savePhone,reToken} from '@/api/dashboard/home.js'
import { mapActions } from 'vuex'

export default {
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
    const validatePasswd = (rule, value, callback) => {
      if (!value) {
        return callback(new Error('密码不能为空'))
      } else {
        callback()
      }
    }
    const validateCode = (rule, value, callback) => {
      if (!value) {
        return callback(new Error('请输入验证码'))
      } else {
        callback()
      }
    }
    return {
      modalKey:false,
      authToken:"",
      teamList:{},
      disabled: true,
      eml_num:"",
      tel_num:"",
      current: 0,
      current2: 0,
      is_pwd:false,
      e_code: false,
      nickname:'',
      names:"",
      email:'',
      phone:'',
      username:'',
      is_save: false,
      modalVisible: false,
      modalEmail: false,
      modalTel: false,
      t_code: false,
      form: {
        newPasswd: '',
        passwdCheck: '',
        oldPasswd: ''
      },
      formEml:{
        passwd: ''
      },
      formTel:{
        passwd: ''
      },
      formTel2:{
        tel: ''
      },
      formEml2:{
        email: '',
        // v_code:'',
      },
      ruleCustom: {
        newPasswd: [{ validator: validateNewPasswd, trigger: 'blur' }],
        passwdCheck: [{ validator: validatePassCheck, trigger: 'blur' }],
        oldPasswd: [{ validator: validateOldPasswd, trigger: 'blur' }]
      },
      ruleEml: {
        passwd: [{ validator: validatePasswd, trigger: 'blur' }]
      },
      ruleTel: {
        passwd: [{ validator: validatePasswd, trigger: 'blur' }]
      },
      ruleTel2: {
        tel :[
            { required: true, message: '请输入手机号码', trigger: 'blur' },
            { pattern: /^1[3456789]\d{9}$/, message: "手机号码格式不正确", trigger: "blur" }
        ],
      },
      ruleEml2: {
        email: [
            { required: true, message: '请输入邮箱', trigger: 'blur' },
            { type: 'email', message: '邮箱格式错误,请重新输入', trigger: 'blur' }
        ],
        // v_code : [{ validator: validateCode, trigger: 'blur' }],
        // v_code :[{ required: true, message: '请输入验证码', trigger: 'blur' }],
      },
    }
  },
  methods: {
    ...mapActions(['handlePassword']),
    // 获取用户信息
    getUserInfo(){
      getUserInfo().then(res => {
        if (res.data.code === 0) {
          var info = res.data.data
          this.nickname = info.nickname
          this.names = info.nickname
          this.email = info.email
          this.username = info.username
          this.phone = info.phone
          this.authToken = info.token
        }
      })
    },
    // 获取用户的团队列表
    getTeamList(){
      getTeamList().then(res => {
        if (res.data.code === 0) {
          this.teamList = res.data.data
        }
      })
    },
    // 发送邮件
    sendEmail(email){
      sendEmail(email).then(res => {
        if (res.data.code === 0) {
          
        }
      })
    },
    // 聚焦
    focusEvent(){
      this.is_save = true
    },
    // 失焦
    blurEvent(v){
      var value = v.target.value
      if(value){
        this.nickname=value
      }else{
        this.nickname=this.names
      }
    },
    yes(){
      var data = {'nickname':this.nickname}
      updateNickname(data).then(res => {
        if (res.data.code === 0) {
          this.names = this.nickname
          this.$store.state.user.nickName=this.nickname
          this.$store.state.user.avatorImgPath=this.nickname.substr(0, 1)
          this.is_save = false
        }
      })
    },
    no(){
      this.nickname = this.names
      this.is_save = false
    },
    // 修改密码
    update_pwd(){
      this.modalVisible=true
    },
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
        }
      })
    },
    handleReset (name) {
      this.$refs[name].resetFields()
    },
    // 设置邮箱
    update_eml(){
      this.modalEmail = true
    },
    // 设置号码
    update_tel(){
      this.modalTel = true
    },
    pwd(v){
      var value = v.target.value
      var data = {'password':value}
      verificationPwd(data).then(res => {
        if (res.data.code === 0) {
          this.is_pwd = true
        }else{
          this.is_pwd = false
        }
      })
    },
    next(){
      var is_pwd = this.is_pwd
      var that = this
      this.$refs.formEmail.validate(valid => {
        if (valid) {
          if(is_pwd){
            this.current = 1;
          }else{
            this.$Message.error('密码错误!')
          }
        }
      })
    },
    next2(){
      var is_pwd = this.is_pwd
      var that = this
      this.$refs.formTel.validate(valid => {
        if (valid) {
          if(is_pwd){
            this.current2 = 1;
          }else{
            this.$Message.error('密码错误!')
          }
        }
      })
    },
    cancel_eml(){
      this.current = 0
      this.is_pwd = false;
      this.formEml.passwd = ""
      this.formEml2.email = ""
      // this.formEml2.v_code = ""
      this.e_code=false
    },
    cancel_tel(){
      this.current2 = 0
      this.is_pwd = false;
      this.formTel.passwd = ""
      this.formTel2.tel = ""
      this.t_code=false
    },
    // 邮箱失焦
    eml(v){
      var value = v.target.value
      var that = this
      this.$refs.formEmail2.validate(valid => {
        if (valid) {
          that.e_code=true
          this.disabled = false
          that.eml_num = value
        }else{
          that.e_code=false
          this.disabled = true
        }
      })
    },
    // 号码失焦
    tel(v){
      var value = v.target.value
      var that = this
      this.$refs.formTel2.validate(valid => {
        if (valid) {
          that.t_code=true
          that.tel_num = value
        }else{
          that.t_code=false
        }
      })
    },
    // 获取邮箱验证码
    getCode(){
      let email = this.eml_num
      this.sendEmail(email)
    },
    // 保存
    save(){
      this.$refs.formEmail2.validate(valid => {
        if (valid) {
          const dataInfo = {
            email: this.formEml2.email,
          }
          saveEmail(dataInfo).then(res => {
            if (res.data.code === 0) {
              this.email = this.formEml2.email
              this.$Message.success(`${res.data.msg}`)
              this.current = 0
              this.is_pwd = false;
              this.formEml.passwd = ""
              this.formEml2.email = ""
              this.e_code=false
              this.modalEmail=false
            }else{
              this.$Message.error(`${res.data.msg}`)
            }
          })
        }
      })
    },
    // 保存
    savePhone(){
      this.$refs.formTel2.validate(valid => {
        if (valid) {
          const dataInfo = {
            phone: this.formTel2.tel,
          }
          savePhone(dataInfo).then(res => {
            if (res.data.code === 0) {
              this.phone = this.formTel2.tel
              this.$Message.success(`${res.data.msg}`)
              this.current2 = 0
              this.is_pwd = false;
              this.formTel.passwd = ""
              this.formTel2.tel = ""
              this.t_code=false
              this.modalTel=false
            }else{
              this.$Message.error(`${res.data.msg}`)
            }
          })
        }
      })
    },
    // 退出团队
    quit(id){

    },
    // 进入团队
    quit(id){

    },
    // 获取token
    selectKey(){
      this.modalKey = true
    },
    // 复制token
    copy(){
      this.$Message.success('复制成功')
    },
    onError(){
      this.$Message.success('复制失败，请手动复制')
    },
    // 重置token
    reToken(){
      reToken().then(res => {
        if (res.data.code === 0) {
          this.authToken = res.data.res
          this.$Message.success('获取成功')
        }
      })
    },
  },
  mounted () {
    this.getUserInfo()
    this.getTeamList()
  },
}
</script>