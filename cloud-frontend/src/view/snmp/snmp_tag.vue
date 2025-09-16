<template>
  <div>
    <Row :gutter="20">
      <Card shadow>
        <div class="search-con search-con-top">
            <Input @on-change="handleClear" clearableplaceholder="输入名称搜索" class="search-input" v-model="searchValue"/>
            <Button @click="handleSearch" class="search-btn" type="primary">搜索</Button>
            <slot name="new_btn"><Button
            type="primary"
            @click="handlerCategory('', 'post', '添加标签')"
            class="search-btn"
            >添加标签</Button></slot>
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
        <FormItem label="标签名称" prop="name">
          <Input v-model="formValidate.name" :maxlength="20" placeholder='请输入标签名称'></Input>
        </FormItem>
        <FormItem label="授权用户" prop="users">
          <Select class="search-input-long" v-model="formValidate.users" filterable multiple placeholder="请选择授权的用户">
            <Option v-for="item in allUser" :value="item.user_id" :key="item.user_id" >{{ item.nickname }}</Option>
          </Select>
        </FormItem>
        <FormItem>
          <Button type="primary" @click="handleSubmit('formValidate')">提交</Button>
          <Button @click="handleReset('formValidate')" style="margin-left: 8px">重置</Button>
        </FormItem>
      </Form>
    </Modal>
  </div>
</template>
<script>
  import { getTeamMember } from '@/api/dashboard/home.js'
  import { getTag,operationTag } from '@/api/cmdb2/snmp.js'
  export default {
    data () {
      return {
        allUser:[],
        formValidate: {
          id: null,
          name: '',
          users:[],
        },
        ruleValidate: {
          name: [{ required: true, message: "名称不能为空", trigger: "blur"}],
        },
        tableData: [],
        searchValue: "",
        modalCreate: {
          modalVisible: false,
          modalTitle: '新建标签',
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
                      this.handlerCategory(params.row, 'put', '更新标签')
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
        // 获取用户列表
        getTeamMember () {
          getTeamMember().then(res => {
            if (res.data.code === 0) {
              this.allUser = res.data.data
            } else {
              this.$Message.error(`${res.data.msg}`)
            }
          })
        },
        getTag (value) {
          getTag(this.pageNum, this.pageSize, value).then(res => {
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
          this.getTag()
        },
        // 检索事件
        handleSearch() {
          this.getTag(this.searchValue);
        },
        // 添加标签
        handlerCategory(paramsRow, meth, mtitle){
          this.modalCreate.modalVisible = true
          this.modalCreate.modalTitle = mtitle
          this.editModalData = meth

          if (paramsRow && paramsRow.id) {
            this.formValidate = {
              id: paramsRow.id,
              name: paramsRow.name,
              users: paramsRow.users,
            }
          }else{
            this.formValidate = {
              id: null,
              name: '',
              users:[],
            }
          }
        },
        // 提交
        handleSubmit(value) {
          this.$refs[value].validate((valid) => {
            if (valid) {
              setTimeout(() => {
                operationTag(this.formValidate, this.editModalData).then(
                  res => {
                    if (res.data.code === 0) {
                      this.$Message.success(`${res.data.msg}`);
                      this.getTag(this.searchVal);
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
              if (confirm(`确定要批量删除选中的标签`)) {
                operationTag({ 'id_list': this.tableSelectIdList }, 'delete').then(
                  res => {
                    if (res.data.code === 0) {
                      this.$Message.success(`${res.data.msg}`)
                      this.getTag(this.searchVal)
                    } else {
                      this.$Message.error(`${res.data.msg}`)
                    }
                  })
              }
          }else {
            this.$Message.info(`请选择标签`)
          }
        },
        // 删除
        categoryDelete(params) {
          if (confirm(`确定要删除标签 ${params.row.name}`)) {
            operationTag({ id: params.row.id }, 'delete').then(
              res => {
                if (res.data.code === 0) {
                  this.$Message.success(`${res.data.msg}`)
                  this.getTag(this.searchVal)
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
            this.getTag(this.searchValue)
          }else{
            this.getTag()
          }
        },
        // 切换分页
        handlePageSize(value){
          this.pageSize = value
          this.pageNum = 1
          if (this.searchValue) {
            this.getTag(this.searchValue)
          }else{
            this.getTag()
          }
        },
    },
    mounted(){
      this.getTag()
      this.getTeamMember()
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