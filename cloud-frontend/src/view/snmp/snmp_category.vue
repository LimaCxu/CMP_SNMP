<template>
  <div>
    <Row :gutter="20">
      <Card shadow>
        <div class="search-con search-con-top">
            <Input @on-change="handleClear" clearableplaceholder="输入名称搜索" class="search-input" v-model="searchValue"/>
            <Button @click="handleSearch" class="search-btn" type="primary">搜索</Button>
            <slot name="new_btn"><Button
            type="primary"
            @click="handlerCategory('', 'post', '添加分类')"
            class="search-btn"
            >添加分类</Button></slot>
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
        <FormItem label="分类名称" prop="name">
          <Input v-model="formValidate.name" :maxlength="20" placeholder='请输入分类名称'></Input>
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
  import { getCategory,operationCategory } from '@/api/cmdb2/snmp.js'
  export default {
    data () {
      return {
        formValidate: {
          id: null,
          name: '',
        },
        ruleValidate: {
          name: [{ required: true, message: "分类不能为空", trigger: "blur"}],
        },
        tableData: [],
        searchValue: "",
        modalCreate: {
          modalVisible: false,
          modalTitle: '新建分类',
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
                        this.handlerCategory(params.row, 'put', '更新分类')
                      }
                    }
                  },'更新'
                ),
                (params.row.id===!1)&&h(
                  'Button',
                  {
                    props: {
                      type: 'error',
                      size: 'small',
                    },
                    on: {
                      click: () => {
                        if(params.row.id!=1){
                          this.categoryDelete(params)
                        }
                        
                      }
                    }
                  },
                  '删除'
                )
              ])
            }
          }
        ],
      }
    },
    methods: {
      getCategory (value) {
        getCategory(this.pageNum, this.pageSize, value).then(res => {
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
        this.getCategory()
      },
      // 检索事件
      handleSearch() {
        this.getCategory(this.searchValue);
      },
      // 添加分类
      handlerCategory(paramsRow, meth, mtitle){
        this.modalCreate.modalVisible = true
        this.modalCreate.modalTitle = mtitle
        this.editModalData = meth

        if (paramsRow && paramsRow.id) {
          this.formValidate = {
            id: paramsRow.id,
            name: paramsRow.name,
          }
        }else{
          this.formValidate = {
            id: null,
            name: '',
          }
        }
      },
      // 提交
      handleSubmit(value) {
        this.$refs[value].validate((valid) => {
          if (valid) {
            setTimeout(() => {
              operationCategory(this.formValidate, this.editModalData).then(
                res => {
                  if (res.data.code === 0) {
                    this.$Message.success(`${res.data.msg}`);
                    this.getCategory(this.searchVal);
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
            if (confirm(`确定要批量删除选中的分类`)) {
              operationCategory({ 'id_list': this.tableSelectIdList }, 'delete').then(
                res => {
                  if (res.data.code === 0) {
                    this.$Message.success(`${res.data.msg}`)
                    this.getCategory(this.searchVal)
                  } else {
                    this.$Message.error(`${res.data.msg}`)
                  }
                })
            }
        }else {
          this.$Message.info(`请选择分类`)
        }
      },
      // 删除
      categoryDelete(params) {
        if (confirm(`确定要删除分类 ${params.row.name}`)) {
          operationCategory({ id: params.row.id }, 'delete').then(
            res => {
              if (res.data.code === 0) {
                this.$Message.success(`${res.data.msg}`)
                this.getCategory(this.searchVal)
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
          this.getCategory(this.searchValue)
        }else{
          this.getCategory()
        }
      },
      // 切换分页
      handlePageSize(value){
        this.pageSize = value
        this.pageNum = 1
        if (this.searchValue) {
          this.getCategory(this.searchValue)
        }else{
          this.getCategory()
        }
      },
    },
    mounted(){
      this.getCategory()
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