<style lang="less">
  .demo-Circle-custom{
      & h1{
          color: #3f414d;
          font-size: 28px;
          font-weight: normal;
      }
      & p{
          color: #657180;
          font-size: 14px;
          margin: 10px 0 15px;
      }
      & span{
          display: block;
          padding-top: 15px;
          color: #657180;
          font-size: 14px;
          &:before{
              content: '';
              display: block;
              width: 50px;
              height: 1px;
              margin: 0 auto;
              background: #e0e3e6;
              position: relative;
              top: -15px;
          };
      }
      & span i{
          font-style: normal;
          color: #3f414d;
      }
  }
  .vertical-center-modal{
        display: flex;
        align-items: center;
        justify-content: center;

        .ivu-modal{
            top: 0;
        }
    }
</style>
<style>
  .y-title{
    font-size: 18px;
    color:#516b91;
    font-weight:bold;
  }
  .title{
    width: 120px;
    margin-top: 50px;
    float: left;
  }
  .title span{
    color: #0d67B7;
    font-size: 25px;
  }
  .addr{
    width:230px;
    overflow: hidden;
    text-overflow:ellipsis;
    white-space: nowrap;
  }
  .ivu-card-head p{
    color:#fff;
  }
  .bg_span{
    position: absolute;
    width: 35px;
    height: 63px;
    right: 8px;
    bottom: 82%;
    background:url(data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACMAAAA/CAYAAABqzXG5AAAFUklEQVRogd2Z63LbOAyFP1DyLZc2SZvNtLvdff/X6nbbZtJtc0+cWDz7A6CtpokbW/Z6ppjhyJZE6hAAwQPQJNFBauANsAdcAx+A8bKDpS5IgC3gpaS7+L3XZbCuYCyuitZJuoJ5CKIToK5gViq/FJiGmd8A5C6D1Uv0SUAvrlstABkYxr0GuGNBH7JnxplRtGEAKWASkCVhZgWoAsw9cAvcAJc8Q2vzwBjwItoIqIAklNF0xgIkhM2sZYBhpLhXgJ0Dp8BkUTC7wAEwEjJAkmSYgBRfToZloGlrRqgCMiLDFGUBdgcc45p6FpjDaJKUY/ZmZlU8H8dMx0Af2JaUzSzhZrnGzTkEepIaiolm2joDTh5qqe3ABhwBBzGAonP5yFW0uxhEwA7wMu7V8fwE950+MDSzYuaUlZuY2KsA+0/0/QHMYQEikxKpF7P/GjNpHtHsw9BQHCfHBG5xX9kF9pOlkaQs6c7MRsDbAHTfHmwXOBDKQkqkGrfrhwDzGJAiP1uOOSbzN3AR5jZJE1xjb8okEr5KXgFJUk6WqgDyPma2KmlwLZyZWYVh4Q7bwH4BswPsZOVJOOEE+PyMGS8jAj4Cp+GLCAl4DWwnXFUyjHjhKy2nWhOgT8CVmVWxYvvAfgKGkhqMFCAejQFrAHSCK6H4zzABg3hYwCxNGxeUG+BfM6uLU9cBoqyWdfjJPPmC++g2cLbMrr1KEfAt2lQrJVhtlGwlPPoZjrLG6cHGwIwxqthle/hS3xiY66AGZUUdbBLMBXBrZnVrvzjaFJgGj7qSySIiHgSgal7ndYABp4OniVQLSUwB/YXTznmgbM6zhaQdZ46BKll6Kek+k5tE6mO8xaPyFb6L3+Er0AnY99IpaD6knYXt7QX3dfLtjM+5rQOZRKuBgSTFjj/GaWd5fhcTeBbIpwj5Hs5x+kIJtbRgwf5nsalxlgxE+hJEXQG+sL5LXLsLZwfgfrKH7xsDPAZZi6TD46kKU2hxc3pxrZ7hPnq/CJi2jHDOMYhrL8BWeBbRTuJKIhfMSW3gZmY1bs5jPKwsDOa7PgEi4dz5SNIkPnKGh4miyQGeBdQU1J51VIYZzmlOysDL7NpiZvcxs/BQ+NBNtDbwbWDHzHYpKYsvisN47wS679Izk8w+/hjwM5yMfwTGyVIlKQs1OP99sQowi8o5nnVcByC1CHlvE/xlgmvp1sxSFBGGwO6myNQE+BrZSDHzziaZ3QUeravYCwft9PZPOtZxF5TM96aqa7zs9ZYob+Ab4MXTY6xUCv8WUCU81tRR5a7wdHcTolniNkvES8ls3WLAIPzFgEkpBI3Dsxs8hP8fvtMHthDT1Lo48DmxkcX+sR8vr1OOiAgeihgXMJfADRbVTN/kfmd9OdRrYDsr59DKBDgtYBrg2LDGzCxqbyPgHb7aViUJ18ihUDbMQivnwHU76N0AXwyrDbOsPMH95w/gN5526ucQ8lKUege8KrXkqD5c4NzmBwrxDehFNVJZuTGzZNhBDHYVndsVz7a0q+Cl3DLEg+qWEIXCmlkPd4/Ppd9T5Gofr35WsdxdA06KxKyS2QO2WnXgGzzE92OiQzyGTWvB8V4xzSdaxct5TG+A23dLyFRyPOe7KchRu0Iu3JR1LAJNq+RRVQ8uPMY58LeHmv0Z7SznB3sBrpIHynJ+8PTZgWuyAGgCxCVzzg8W4cAjfGUNmZkh8SMhBzfJhNnJSqmwzz1ZWYaQE0Bq3DEPW4T8HFd/G8xCgy4j7YyyTciLBpaSVRPyTuP9UgemK5VVnPjbg/9LyypO/AuIzkWjrmCu8SObfvw+7TLYf9DOaYiyH3xNAAAAAElFTkSuQmCC)
  }
  .bg_team{
    position: absolute;
    width: 35px;
    height: 63px;
    right: 8px;
    bottom: 76%;
    background: url(data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADQAAAA0CAYAAADFeBvrAAABnklEQVRoge2aS08CMRSFv5lUTFxoHDVxxf//Xa5MBBNZmABqXUxrLw8Vp/cyDfZLWFDanp62PO4Jjfce4Ay4AyZAA3iGE8evgCdgvfW6qZYLE98A16GDFj48HkmLboBbQ625EwLvwIeiSAt0wCvwEtouQ1vU0jDlhVbTko5e0wykBU9Em7mWQ/fo/0IDPABvGXM4YIq40o68N+VQ4iau6K/fUOJJx/l8mzGZBrn6O+PHNqRONVQ61VDpVEOlUw2VTjVUOtWQMrl10c74seohTyr+cuuhOB+MWA/FRUyV5vmipS+yYl2uSUtKZCLWWksHzMKTjnSEGnjgGViItkVos9KaNyGXA7hiM9DIZcmmGYmZljR0Eoz9sa2OvMfa12BFChi3MdOSUXCHfjx7wW4UfG+otTcK1o5naxSco7X908cinv0O8yjYKp7dx1GjYPV4VqnvQeNP7nuoGiqdaqh0qqHSqYZKpxoqnX9hSD2eVep70HhZD1nFs/s4WhRsEs/+0KdGwb9onV4U7Oh3bUZ/p89Fh6HIv03GzZLCllrrT/prncCJBRjRAAAAAElFTkSuQmCC)
  }
  .box{
    display:flex;
    align-items:center;
    /*margin: auto;*/
    margin-left:10%;
  }
  .text{
    margin:0 10px;
  }
  .amap-logo {
    display: none!important;
    visibility: hidden!important;
  }
  .amap-copyright {
    display: none!important;
    visibility: hidden!important;
  }
</style>
<template>
  <Row style="margin-top: 10px;">
    <Col span="10" style="margin-bottom: 10px;">
      <div class="ivu-card ivu-card-bordered" style="border-radius: 10px 10px 0px 0px;">
        <div class="ivu-card-head" style="background-color: #2a87e6; color: #fff;border-radius: 10px 10px 0px 0px;">
          <p>
            <Icon type="ios-albums" />
            <span style="margin-left: 5px">基础信息</span>
          </p>
          <!-- <div class="bg_team"></div> -->
        </div>
        <div class="ivu-card-body" style="height: 224px">
          <i-circle
            :size="140"
            :trail-width="4"
            :stroke-width="5"
            :percent="100"
            stroke-linecap="square"
            stroke-color="#43a3fb" style="margin-left: 38px;margin-top: 5%;" >
            <div class="demo-Circle-custom" @click="login_info" style="cursor:pointer;" title="登录历史信息">
                <h1>{{l_count}}</h1>
                <p>登录次数</p>
            </div>
          </i-circle>

          <i-circle
            :size="140"
            :trail-width="4"
            :stroke-width="5"
            :percent="100"
            stroke-linecap="square"
            stroke-color="#43a3fb" style="margin-left: 30px;margin-top: 5%;">
            <div class="demo-Circle-custom">
                <h1>{{o_count}}</h1>
                <p>轨迹</p>
            </div>
          </i-circle>
          <div style="float: right;margin-right: 8%;margin-top: 7%;font-size: 16px;">
            <List :split="false" size="small" >
                <ListItem><span style="color: #999"><i class="ivu-icon ivu-icon-md-person"></i>上次登录： {{time}}</span></ListItem>
                <ListItem><span style="color: #999"><i class="ivu-icon ivu-icon-md-globe"></i>上次登录IP： {{ip}}</span></ListItem>
                <ListItem><span style="color: #999" class="addr" :title="addr"><i class="ivu-icon ivu-icon-md-pin"></i>上次登录位置： {{addr}}</span></ListItem>
            </List>
          </div>
        </div>
      </div>
    </Col>
    <div class="ivu-col ivu-col-span-8" style="margin-bottom: 10px; margin-left: 10px;">
      <div class="ivu-card ivu-card-bordered" style="border-radius: 10px 10px 0px 0px;">
        <div class="ivu-card-head" style="background-color: #572ae6; color: #fff;border-radius: 10px 10px 0px 0px;">
          <p>
            <i class="ivu-icon ivu-icon-md-people"></i>
            <span style="margin-left: 5px">团队信息</span>
            <span style="margin-left: 20%">成员人数：{{teamCount}}人</span>
            <span style="margin-left: 20%;cursor:pointer;" @click="add_member"><i class="ivu-icon ivu-icon-md-add-circle"></i>添加成员</span>
          </p>
          <div class="bg_team"></div>
        </div>
        <div class="ivu-card-body">
          <Table :columns="teamCol" :data="teamData" :height="192"></Table>
        </div>
      </div>
    </div>
    <div class="ivu-col ivu-col-span-5" style="margin-bottom: 10px; margin-left: 10px;">
      <div class="ivu-card ivu-card-bordered" style="border-radius: 10px 10px 0px 0px;">
        <div class="ivu-card-head" style="background-color: #e62a49; color: #fff;border-radius: 10px 10px 0px 0px;">
          <p><i class="ivu-icon ivu-icon-logo-yen"></i> <span style="margin-left: 5px">当月花费统计</span></p>
          <div class="bg_span"></div>
        </div>
        <div class="ivu-card-body">
          <div class="box">
            <span class="text">{{ecs}} 元<br><span style="color:#808695">主机</span></span>
            <Divider type="vertical" />
            <span class="text">{{cdn}} 元<br><span style="color:#808695">CDN</span></span>
            <Divider type="vertical" />
            <span class="text">{{oss}} 元<br><span style="color:#808695">对象储存</span></span>
          </div>
          <div :style="{width: '80%', height: '150px'}" id="cost"></div>
        </div>
      </div>
    </div>
    <div id="login_info" style="display: none">
      <i-table border :columns="columns1" :data="l_info"></i-table>
      <div style="margin: 10px;overflow: hidden">
        <div style="float: center;">
          <Page :total="l_pageTotal" :current="l_pageNum" :page-size="l_pageSize" show-elevator  @on-change="l_changePage"></Page>
        </div>
      </div>
    </div>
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
    <Col span="23" style="width: 96.833333%;">
      <Card>
        <span class="y-title">宿主机性能</span>
        <Row>
          <Col span="6">
            <Col span="24" style="text-align:center">
              <i-circle
                :size="120"
                :percent="cpu_rate"
                stroke-color="#43a3fb" dashboard>
                <span class="demo-circle-inner" style="font-size:24px">{{cpu_rate}}%</span>
              </i-circle>
            </Col>
            <Col span="24" style="text-align:center"><span style="height: 30px;line-height: 30px;text-align: center;font-size: 18px;">CPU使用率</span></Col>
          </Col>
          <Col span="6">
            <Col span="24" style="text-align:center">
              <i-circle
                :size="120"
                :percent="mem_rate"
                stroke-color="#43a3fb" dashboard>
                <span class="demo-circle-inner" style="font-size:24px">{{mem_rate}}%</span>
              </i-circle>
            </Col>
            <Col span="24" style="text-align:center"><span style="height: 30px;line-height: 30px;text-align: center;font-size: 18px;">内存使用率</span></Col>
          </Col>
          <Col span="6">
            <Col span="24" style="text-align:center">
              <i-circle
                :size="120"
                :percent="100"
                stroke-color="#5cb85c" dashboard>
                <span class="demo-circle-inner" style="font-size:16px">{{net_i_rate}}Mb</span>
              </i-circle>
            </Col>
            <Col span="24" style="text-align:center"><span style="height: 30px;line-height: 30px;text-align: center;font-size: 18px;">接收流量</span></Col>
          </Col>
          <Col span="6">
            <Col span="24" style="text-align:center">
              <i-circle
                :size="120"
                :percent="100"
                stroke-color="#5cb85c" dashboard>
                <span class="demo-circle-inner" style="font-size:16px">{{net_o_rate}}Mb</span>
              </i-circle>
            </Col>
            <Col span="24" style="text-align:center"><span style="height: 30px;line-height: 30px;text-align: center;font-size: 18px;">发送流量</span></Col>
          </Col>
        </Row>
      </Card>
    </Col>
    <Col span="23" style="width: 96.833333%;margin-top: 10px">
      <Card>
        <span class="y-title">云账号分布</span>
        <Row>
          <div v-if="is_show_cloud>0">
            <Col span="7"><div :style="{width: '100%', height: '300px'}" id="public_cloud"></div></Col>
            <Col span="16"><div :style="{width: '100%', height: '300px'}" id="public_cloud_l"></div></Col>
          </div>
          <div v-else style="text-align: center;">
            <img :src="src" alt="暂无数据" style="height: 220px">
          </div>
        </Row>
      </Card>
    </Col>
    <Col span="23" style="width: 96.833333%;margin-top: 10px">
      <Card>
        <div v-if="task_count>0">
          <TaskInfo :data="taskInfoData"></TaskInfo>
        </div>
        <div v-else>
          <span class="y-title">进行中的任务</span>
          <div style="text-align: center;">
            <img :src="src" alt="暂无数据" style="height: 220px">
          </div>
        </div>
      </Card>
    </Col>
    <!-- 网络设备，阈值告警记录；显示当日 -->
    <Col span="23" style="width: 96.833333%;margin-top: 10px"v-show="is_snmp_alarm">
      <Card>
        <span class="y-title">今日告警</span>
        <Row>
          <Col span="7"><div :style="{width: '100%', height: '300px'}" id="alarm_chart"></div></Col>
          <Col span="16">
            <Table :columns="cus_alarm" border :data="snmp_alarm" height="300"></Table>
          </Col>
        </Row>
      </Card>
    </Col>
    <Modal
        v-model="load"
        title="分配团队权限"
        :closable="false"
        :mask-closable="false"
        class-name="vertical-center-modal"
    >
        <p>正在创建默认角色组
          <span v-if="role == 0">，请稍后...</span>
          <span v-else-if="role == 1" style="margin-left: %10"><i class="ivu-icon ivu-icon-md-checkmark-circle-outline" style="font-size:18px;color:#19be6b"></i>完成</span>
          <span v-else-if="role == 2" style="margin-left: %10"><i class="ivu-icon ivu-icon-md-close-circle" style="font-size:18px;color:#ed4014"></i>创建失败，请手动创建</span>
        </p>
        <p>授权角色组
          <span v-if="u_role == 0">，请稍后...</span>
          <span v-else-if="u_role == 1" style="margin-left: %10"><i class="ivu-icon ivu-icon-md-checkmark-circle-outline" style="font-size:18px;color:#19be6b"></i>完成</span>
          <span v-else-if="u_role == 2" style="margin-left: %10"><i class="ivu-icon ivu-icon-md-close-circle" style="font-size:18px;color:#ed4014"></i>创建失败，请手动创建</span>
        </p>
        <p>授权角色组菜单、功能权限
          <span v-if="m_role == 0">，请稍后...</span>
          <span v-else-if="m_role == 1" style="margin-left: %10"><i class="ivu-icon ivu-icon-md-checkmark-circle-outline" style="font-size:18px;color:#19be6b"></i>完成</span>
          <span v-else-if="m_role == 2" style="margin-left: %10"><i class="ivu-icon ivu-icon-md-close-circle" style="font-size:18px;color:#ed4014"></i>授权失败，请手动授权</span>
        </p>
        <p>授权角色组组件权限
          <span v-if="c_role == 0">，请稍后...</span>
          <span v-else-if="c_role == 1" style="margin-left: %10"><i class="ivu-icon ivu-icon-md-checkmark-circle-outline" style="font-size:18px;color:#19be6b"></i>完成</span>
          <span v-else-if="c_role == 2" style="margin-left: %10"><i class="ivu-icon ivu-icon-md-close-circle" style="font-size:18px;color:#ed4014"></i>授权失败，请手动授权</span>
        </p>
        <div slot="footer"></div>
    </Modal>
  </Row>
</template>

<script>
import InforCard from '_c/info-card'
import CountTo from '_c/count-to'
import axios from '@/libs/api.request';
import {getLoginInfo,getCost,getTeamMember,getCloud,getCloudDis,getTaskOrderlist,monitor} from '@/api/dashboard/home.js'
import {createMember,getMem,createRole,createUserRole,createMenuRole,createCompRole,haveTeam} from '@/api/user.js'
import { getDeviceList, getAlarm} from '@/api/cmdb2/snmp.js'
// import { getTaskCheckHistorylist } from '@/api/task'
import TaskInfo from './taskinfo'
import none404 from '@/assets/images/none.png'
export default {
  name: 'home',
  components: {
    InforCard,
    TaskInfo
  },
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
      cpu_rate:0,
      mem_rate:0,
      net_i_rate:0.00,
      net_o_rate:0.00,
      is_snmp_alarm:false,
      cus_alarm:[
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
      snmp_alarm:[],
      src: none404,
      user_name:"",
      role:0,
      u_role:0,
      m_role:0,
      c_role:0,
      load:false,
      l_count:0,
      o_count:0,
      addr:"",
      time:"",
      ip:"",
      teamCount:0,
      columns1: [
        {
            title: '登录时间',
            key: 'time'
        },
        {
            title: 'IP',
            key: 'ip'
        },
        {
            title: '登录位置',
            key: 'address'
        }
      ],
      l_info:[],
      l_pageNum: 1, // 当前页码
      l_pageTotal: 0, // 数据总数
      l_pageSize: 8, // 每页条数
      ecs:0,
      oss:0,
      cdn:0,
      teamCol: [
          {
            title: '成员',
            key: 'nickname',
            render: (h, params) => {
              const row = params.row;
              const avator = row.avator;
              const nickname = row.nickname;
              return h('span',{},
                [
                  h('span',{
                    class: {
                      'ivu-avatar ivu-avatar-circle ivu-avatar-default':true
                    },
                    style:{
                      color: "#fff",
                      backgroundColor:"#2b85e4"
                    }
                  },[
                  h('span',{
                    props:{
                      class:"ivu-avatar-string"
                    },
                    class:{
                      'ivu-avatar-string':true
                    },
                    style:{
                      transform: "scale(1)",
                      position:"absolute",
                      display:"inline-block",
                      left:"calc(50% - 7px)",
                    }
                  },avator)]),
                  h('span',{style:{'margin-left':'10px'}},nickname)
                ]); 
            }
          },
          {
              title: 'IP',
              key: 'ip',
              render: (h, params) => {
                const row = params.row;
                const ip = row.ip;
                const address = row.address;
                return h('span',{},
                  [
                    h('p',{
                      style:{
                        color: "#cacaca",
                      }
                    },[ip]),
                    h('p',{style:{color:'#000'}},address)
                ]); 
              }
          },
          {
              title: '登录时间',
              key: 'time'
          }
      ],
      teamData:[],
      changeMember:false,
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
      u_list:[],
      taskInfoData: [
      ],
      is_show_cloud:1,
      task_count:0
    }
  },
  methods: {
    // 宿主机监控
    monitor(){
      monitor().then(res => {
        if (res.data.code === 0) {
          var info = res.data.res
          this.cpu_rate = Number(info.cpu)
          this.mem_rate = Number(info.memory)
          this.net_i_rate = Number(info.in)
          this.net_o_rate = Number(info.out)
        }
      })
    },
    // 获取用户登录信息
    getLoginInfo(){
      getLoginInfo().then(res => {
        if (res.data.code === 0) {
          var info = res.data.data
          this.user_name = info.user_name
          this.l_count = info.l_count
          this.o_count = info.o_count
          this.ip = info.ip
          this.time = info.time
          this.addr = info.addr
        }
      })
    },
    // 团队成员信息
    getTeamMember(){
      getTeamMember().then(res => {
        if (res.data.code === 0) {
          this.teamData = res.data.data
          this.teamCount = res.data.data.length
        }
      })
    },
    // 获取当月花费
    getCost(){
      getCost().then(res => {
        if (res.data.code === 0) {
          this.ecs = res.data.ecs
          this.oss = res.data.oss
          this.cdn = res.data.cdn
          var ecs = res.data.ecs
          var oss = res.data.oss
          var cdn = res.data.cdn
          this.cost(ecs,oss,cdn)
        }
      })
    },
    cost(ecs,oss,cdn){
      var all = ecs+oss+cdn
      let Chart = echarts.init(document.getElementById('cost'));
      let option = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              orient: 'vertical',
              right:1,
              y: 'center',
              data: ['主机', 'CDN', '对象储存']
          },
          graphic: [{　　　　　　　　　　　　　
              type: 'text',
              left: '22%',　　　　　　　　　　
              top: '44%',
              style: {　　　　　　　　　　　　　　　　
                  text: [all,'元/月'].join('\n\n'),
                  textAlign: 'center',
                  fill: '#000',　　　　　　　　//文字的颜色
                  color: "#4d4f5c",
                  fontSize: 15,
                  fontFamily: "Microsoft YaHei"
              }
          }, 
          // {
          //     type: 'text',
          //     left: '22%',
          //     top: '53%',
          //     style: {
          //         text: '元/月',
          //         textAlign: 'center',
          //         fill: '#999',
          //         fontSize: 15,
          //     }
          // }
          ],
          color: ['#1790cf','#FF0033','#66CC66'], 
          series: [
              {
                  name: '成本支出',
                  type: 'pie',
                  center : [ '30%', '50%' ],
                  radius: ['70%', '83%'],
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
                      {value: ecs, name: '主机',label: { show: false }},
                      {value: cdn, name: 'CDN',label: { show: false }},
                      {value: oss, name: '对象储存',label: { show: false }},
                  ]
              }
          ]
      };
      Chart.setOption(option,true);
    },
    // 登录信息弹框
    login_info(){
      layer.open({
          title:"我的登录历史",
          type: 1, 
          area: ['500px','573px'],
          btn: ['关闭'],
          content: $('#login_info'),
      })
    },
    // 登录信息分页
    l_changePage(value){
      this.l_pageNum = value;
      let page = this.l_pageNum
      let limit = this.l_pageSize
      var that = this
      axios.request({
        url: '/mg/v2/accounts/login_list/',
        method: 'get',
        params: {
          page,limit
        }
      }).then(res => {
        if (res.data.code === 0) {
          that.l_pageTotal = res.data.count
          that.l_info = res.data.data
        }
      })
    },
    login_history(){
      let page = this.l_pageNum
      let limit = this.l_pageSize
      var that = this
      axios.request({
        url: '/mg/v2/accounts/login_list/',
        method: 'get',
        params: {
          page,limit
        }
      }).then(res => {
        if (res.data.code === 0) {
          that.l_pageTotal = res.data.count
          that.l_info = res.data.data
        }
      })
    },
    // 添加成员
    add_member(){
      this.changeMember = true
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
              this.$Message.success(`${res.data.msg}`)
              this.changeMember = false
            } else {
              this.$Message.error(`${res.data.msg}`)
            }
          })
        }
      })
    },
    // 取消
    cancel_member(){
      this.changeMember = false
      this.$refs['formMem'].resetFields()
    },
    // 获取当前团队非主管理员成员信息
    getMem(){
      getMem().then(res => {
        if (res.data.code === 0) {
          this.u_list = res.data.data
        }
      })
    },
    // 判断是否需要分配权限
    haveTeam(){
      haveTeam().then(res => {
        if (res.data.code === 0) {
          this.load = true
          // var index = layer.msg('首次登陆，创建默认团队，请稍后...', {
          //   icon: 16
          //   ,shade: 0.1
          //   ,time:0
          // });
          this.createRole()
          this.createUserRole()
          this.createMenuRole()
          this.createCompRole()
        }
      })
    },
    createRole(){
      createRole().then(res => {
        if (res.data.code === 0) {
          this.role = 1
        }else{
          this.role = 2
        }
      })
    },
    createUserRole(){
      createUserRole().then(res => {
        if (res.data.code === 0) {
          this.u_role = 1
        }else{
          this.u_role = 2
        }
      })
    },
    createMenuRole(){
      createMenuRole().then(res => {
        if (res.data.code === 0) {
          this.m_role = 1
        }else{
          this.m_role = 2
        }
      })
    },
    createCompRole(){
      createCompRole().then(res => {
        if (res.data.code === 0) {
          this.c_role = 1
        }else{
          this.c_role = 2
        }
        this.load = false
      })
    },
    // 公有云比例
    getCloud(){
      var that = this
      getCloud().then(res => {
        if (res.data.code === 0) {
          that.is_show_cloud = res.data.all
          var legend = res.data.legend
          var result = res.data.res
          var all = res.data.all
          this.chartCloud(legend,result,all)
        }
      })
    },
    chartCloud(l,r,all){
      let Chart = echarts.init(document.getElementById('public_cloud'),'light');
      let option = {
          // title:{
          //     text:'云账号分布图',
          //     // x:'20%',
          //     textAlign: "left",
          //     padding:[5,10],
          //     // y:'90%',
          //     textStyle:{fontWeight:'600',color:'#516b91',fontSize:'18'}
          // },
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              orient: 'vertical',
              right:1,
              y: 'center',
              data: l,
              show: false
          },
          graphic: [{　　　　　　　　　　　　　
              type: 'text',
              left: '25%',　　　　　　　　　　
              top: 'middle',
              style: {　　　　　　　　　　　　　　　　
                  text: [all,'总数'].join('\n\n'),
                  textAlign: 'center',
                  fill: '#000',　　　　　　　　//文字的颜色
                  color: "#4d4f5c",
                  fontSize: '20',
                  fontFamily: "Microsoft YaHei"
              }
            } 
          // {
          //     type: 'text',
          //     left: '27%',
          //     top: '53%',
          //     style: {
          //         text: '总数',
          //         textAlign: 'center',
          //         fill: '#999',
          //         fontSize: '20',
          //     }
          // }
          ],
          // color: ['#1790cf','#FF0033','#66CC66'], 
          series: [
              {
                  name: '数量',
                  type: 'pie',
                  center : [ '30%', '50%' ],
                  radius: ['70%', '83%'],
                  avoidLabelOverlap: false,
                  // label: {
                  //     show: false,
                  //     position: 'center'
                  // },
                  emphasis: {
                      label: {
                          show: false,
                          fontSize: '30',
                          fontWeight: 'bold'
                      }
                  },
                  label:{
                      show:false,
                  },
                  // labelLine: {
                  //     show: false
                  // },
                  data: r
              }
          ]
      };
      // console.log(option)
      Chart.setOption(option,true);
    },
    // 公有云主机分布
    getCloudDis(){
      getCloudDis().then(res => {
        if (res.data.code === 0) {
          var legend = res.data.legend
          var result = res.data.res
          var x = res.data.x
          this.chartDisCloud(legend,result,x)
        }
      })
    },
    chartDisCloud(l,r,x){
      let Chart = echarts.init(document.getElementById('public_cloud_l'),'light');
      let option = {
          title: {
              text: '云主机资源趋势图（云账号）',
              textStyle:{fontWeight:'20'},
              // x:'30%',
              // y:'100%',
          },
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
              data: l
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
                  type: 'value',
                  axisLine:{
                      show:true
                  },
                  axisTick:{ show:false },
                  splitLine:{ 
                    show:false, 
                    lineStyle:{ type:'dashed'}
                  },
                  minInterval: 1, //设置成1保证坐标轴分割刻度显示成整数。
              }
          ],
          series: r
      };
      // console.log(option)
      Chart.setOption(option,true);
    },
    // 初始化 [待处理任务订单]
    initTaskInfo () {
      var that = this
      getTaskOrderlist().then(res => {
        const data = res.data.data
        that.task_count = res.data.count
        for (var item in data) {
          this.taskInfoData.push({
            id: data[item].list_id,
            name: data[item].task_name + '-' + data[item].task_type,
            creator: data[item].creator,
            status: data[item].status
          })
        }
      })
    },
    // snmp设备告警信息
    getAlarm(){
      var that = this
      getAlarm().then(res => {
        if (res.data.code === 0) {
          that.snmp_alarm = res.data.data
          var alarm = res.data.data
          var same = 0
          var serious = 0
          var risk = 0
          that.is_snmp_alarm = true
          if(alarm.length>0){
            for (var f = 0; f < alarm.length; f++) {
              var status = alarm[f]['status']
              if(status==1){
                same+=1
              }else if(status==2){
                serious+=1
              }else if(status==3){
                risk+=1
              }
            }
          }

          that.same = same
          that.serious = serious
          that.risk = risk
          var all = parseInt(same)+parseInt(serious)+parseInt(risk)
          setTimeout(() => {
            that.alarmChart(all)
          },500)
        }
      })
    },
    alarmChart(all){
      var same = this.same
      var serious = this.serious
      var risk = this.risk

      let Chart = echarts.init(document.getElementById('alarm_chart'));
      let option = {
          tooltip: {
              trigger: 'item',
              formatter: '{a} <br/>{b}: {c} ({d}%)'
          },
          legend: {
              orient: 'vertical',
              right:1,
              y: 'center',
              data: ['一般','严重','危险'],
              show: false
          },
          graphic: [{　　　　　　　　　　　　　
              type: 'text',
              left: '24%',　　　　　　　　　　
              top: 'middle',
              style: {　　　　　　　　　　　　　　　　
                  text: [all,'条告警'].join('\n\n'),
                  textAlign: 'center',
                  fill: '#000',　　　　　　　　//文字的颜色
                  color: "#4d4f5c",
                  fontSize: '20',
                  fontFamily: "Microsoft YaHei"
              }
          }],
          color: ['#EEA456','#DCD360','#EE5656'], 
          series: [
              {
                  name: '告警信息',
                  type: 'pie',
                  center : [ '30%', '50%' ],
                  radius: ['70%', '83%'],
                  avoidLabelOverlap: false,
                  // label: {
                  //     show: false,
                  //     position: 'center'
                  // },
                  emphasis: {
                      label: {
                          show: false,
                          fontSize: '30',
                          fontWeight: 'bold'
                      }
                  },
                  label:{
                      show:false,
                  },
                  // labelLine: {
                  //     show: false
                  // },
                  data: [
                    {value: same, label: false, name: '一般告警'},
                    {value: serious, label: false,name: '严重告警'},
                    {value: risk, label: false,name: '危险告警'}
                  ]
              }
          ]
      };
      Chart.setOption(option,true);
    }
  },
  mounted () {
    this.getLoginInfo()
    this.login_history()
    this.getCost()
    this.getTeamMember()
    this.getMem()
    this.haveTeam()
    this.getCloud()
    this.getCloudDis()
    this.initTaskInfo()
    this.getAlarm()
    this.monitor()
  },
}
</script>

<style lang="less">
.count-style{
  font-size: 50px;
}
</style>