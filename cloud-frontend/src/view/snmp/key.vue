<template>
  <div>
    <Row :gutter="20">
      <Card shadow>
        <div class="search-con search-con-top">
            <Input @on-change="handleClear" clearableplaceholder="输入名称搜索" class="search-input" v-model="searchValue"/>
            <Button @click="handleSearch" class="search-btn" type="primary">搜索</Button>
            <slot name="new_btn"><Button
            type="primary"
            @click="handlerkey('', 'post', '添加凭证')"
            class="search-btn"
            >添加凭证</Button></slot>
            <Button type="error" class="search-btn"  @click="handlerDelete">批量删除</Button>
        </div>
        <Table
        size="small"
        ref="selection"
        border
        :columns="columns"
        :data="tableData"
        @on-selection-change="handleSelectChange"
         ></Table>
        <div style="margin: 10px; overflow: hidden">
          <div style="float: left;">
              <Page :total="pageTotal" :current="pageNum" :page-size="pageSize" :page-size-opts=[15,35,50,100] show-sizer show-total @on-change="changePage" @on-page-size-change="handlePageSize">
              </Page>
          </div>
        </div>
      </Card>
    </Row>
    <Modal v-model="modalCreate.modalVisible"  :title="modalCreate.modalTitle" :loading=true :footer-hide=true width="540" :mask-closable=false>
      <Form ref="formValidate" :model="formValidate" :rules="ruleValidate" :label-width="85">
        <FormItem label="凭证名称" prop="name">
          <Input v-model="formValidate.name" :maxlength="20" placeholder='请输入凭证名称'></Input>
        </FormItem>
        <FormItem label="描述" prop="describe">
          <Input v-model="formValidate.describe" type="textarea" :autosize="{minRows: 2,maxRows: 10}" :maxlength="300" placeholder="简单描述下吧"></Input>
        </FormItem>
        <FormItem label="凭证类型" prop="agreement">
          <Select v-model="formValidate.agreement" placeholder="选择凭证类型">
            <Option value="1">SNMP v1</Option>
            <Option value="2">SNMP v2c</Option>
            <Option value="3">SNMP v3</Option>
          </Select>
        </FormItem>
        <div v-if="formValidate.agreement != '3'">
          <FormItem label="SNMP读 密码" prop="community">
            <Input v-model="formValidate.community" :maxlength="50" placeholder='请输入密码'></Input>
          </FormItem>
        </div>
        <div v-else="formValidate.user == '3'">
          <FormItem label="用户名" prop="user">
            <Input v-model="formValidate.user" :maxlength="50" placeholder='请输入用户名'></Input>
          </FormItem>
          <FormItem label="认证方式" prop="authkey">
            <Select v-model="formValidate.authkey" placeholder="选择认证方式">
              <Option value="md5">md5</Option>
              <Option value="sha">sha</Option>
            </Select>
          </FormItem>
          <FormItem label="认证密码" prop="authpwd">
            <Input v-model="formValidate.authpwd" :maxlength="50" placeholder='请输入认证密码'></Input>
          </FormItem>
          <FormItem label="加密方式" prop="privkey">
            <Select v-model="formValidate.privkey" placeholder="选择加密方式">
              <Option value="des">des</Option>
              <Option value="3des">3des</Option>
              <Option value="aes128">aes128</Option>
              <Option value="aes192">aes192</Option>
              <Option value="aes256">aes256</Option>
            </Select>
          </FormItem>
          <FormItem label="加密密码" prop="privpwd">
            <Input v-model="formValidate.privpwd" :maxlength="50" placeholder='请输入加密密码'></Input>
          </FormItem>
        </div>
        <FormItem>
          <Button type="primary" @click="handleSubmit('formValidate')">提交</Button>
          <Button @click="handleReset('formValidate')" style="margin-left: 8px">重置</Button>
        </FormItem>
      </Form>
    </Modal>
  </div>
</template>
<script>
  import { getKey,operationKey } from '@/api/cmdb2/snmp.js'
  export default {
    data () {
      return {
        formValidate: {
          id: null,
          name: '',
          describe: '',
          agreement: '2',
          community: '',
          user: '',
          authkey: '',
          authpwd: '',
          privkey: '',
          privpwd: '',
        },
        ruleValidate: {
          name: [{ required: true, message: "名称不能为空", trigger: "blur"}],
          agreement: [{ required: true, message: "请选择凭证类型", trigger: "blur"}],
        },
        tableData: [],
        searchValue: "",
        modalCreate: {
          modalVisible: false,
          modalTitle: '新建凭证',
        },
        tableSelectIdList: [],
        editModalData: null,
        // 分页
        pageTotal: 0, // 数据总数
        pageNum: 1, // 当前页码
        pageSize: 15, // 每页条数
        columns: [
          { type: 'selection', key: 'id', width: 80, align: 'center'},
          {
            title: '名称',
            key: 'name',
            align: 'center',
          },
          {
            title: '凭证类型',
            key: 'agreement',
            align: 'center',
          },
          {
            title: '描述',
            key: 'describe',
            align: 'center',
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
                        this.handlerkey(params.row, 'put', '更新凭证')
                      }
                    }
                  },'更新'
                ),
                h(
                  'Button',
                  {
                    props: {
                      type: 'error',
                      size: 'small'
                    },
                    on: {
                      click: () => {
                        this.categoryDelete(params)
                      }
                    }
                  },
                  '删除'
                )
              ])
            }
          }
        ],

      }},
      methods: {
        getKey (value) {
          getKey(this.pageNum, this.pageSize, value).then(res => {
            if (res.data.code === 0) {
               this.tableData = res.data.data
               this.pageTotal = res.data.count
            } else {
              this.$Message.error('暂无数据')
            }
          })
        },
        // 清空搜索框
        handleClear(e) {
          this.getKey()
        },
        // 检索事件
        handleSearch() {
          this.getKey(this.searchValue);
        },
        // 添加凭证
        handlerkey(paramsRow, meth, mtitle){
          this.modalCreate.modalVisible = true
          this.modalCreate.modalTitle = mtitle
          this.editModalData = meth

          if (paramsRow && paramsRow.id) {
            this.formValidate = {
              id: paramsRow.id,
              name: paramsRow.name,
              describe: paramsRow.describe,
              agreement: paramsRow.agreement,
              community: paramsRow.community,
              user: paramsRow.user,
              authkey: paramsRow.authkey,
              authpwd: paramsRow.authpwd,
              privkey: paramsRow.privkey,
              privpwd: paramsRow.privpwd,
            }
          }else{
            this.formValidate = {
              id: null,
              name: '',
              describe: '',
              agreement: '2',
              community: '',
              user: '',
              authkey: '',
              authpwd: '',
              privkey: '',
              privpwd: '',
            }
          }
        },
        // 提交
        handleSubmit(value) {
          this.$refs[value].validate((valid) => {
            if (valid) {
              setTimeout(() => {
                operationKey(this.formValidate, this.editModalData).then(
                  res => {
                    if (res.data.code === 0) {
                      this.$Message.success(`${res.data.msg}`);
                      this.getKey(this.searchVal);
                      this.modalCreate.modalVisible = false;
                    } else {
                      this.$Message.error(`${res.data.msg}`);
                    }
                  }
                );
              }, 1000);
            } else {
              this.$Message.error('表单校验错误');
            }
          })
        },
        // 重置
        handleReset(name) {
          this.$refs[name].resetFields();
        },
        // table 选中的ID
        handleSelectChange (val) {
          let SelectIdList = []
          val.forEach(item => {
            SelectIdList.push(item.id)
          })
          this.tableSelectIdList = SelectIdList
        },
        // 批量删除
        handlerDelete(){
          if (this.tableSelectIdList.length > 0) {
              if (confirm(`确定要批量删除选中的凭证`)) {
                operationKey({ 'id_list': this.tableSelectIdList }, 'delete').then(
                  res => {
                    if (res.data.code === 0) {
                      this.$Message.success(`${res.data.msg}`)
                      this.getKey(this.searchVal)
                    } else {
                      this.$Message.error(`${res.data.msg}`)
                    }
                  })
              }
          }else {
            this.$Message.info(`请选择凭证`)
          }
        },
        // 删除
        categoryDelete(params) {
          if (confirm(`确定要删除凭证 ${params.row.name}`)) {
            operationKey({ id: params.row.id }, 'delete').then(
              res => {
                if (res.data.code === 0) {
                  this.$Message.success(`${res.data.msg}`)
                  this.getKey(this.searchVal)
                } else {
                  this.$Message.error(`${res.data.msg}`)
                }
              })
          }
        },
        // 翻页
        changePage (value) {
          this.pageNum = value
          if (this.searchValue) {
            this.getKey(this.searchValue)
          }else{
            this.getKey()
          }
        },
        // 切换分页
        handlePageSize(value){
          this.pageSize = value
          this.pageNum = 1
          if (this.searchValue) {
            this.getKey(this.searchValue)
          }else{
            this.getKey()
          }
        },
    },
    mounted(){
      this.getKey()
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