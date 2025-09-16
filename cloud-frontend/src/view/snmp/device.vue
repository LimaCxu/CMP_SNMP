<template>
  <div>
    <Row :gutter="10">
      <Spin fix v-if="client">连接中...</Spin>
      <i-col :md="24" :lg="5" style="margin-bottom: 20px;">
        <Card>
          <Tree
            ref="tree"
            :data="tagTreeData"
            @on-select-change="handlerTreeChange"
            getSelectedNodes
          ></Tree>
        </Card>
      </i-col>
      <i-col :md="24" :lg="19" style="margin-bottom: 10px;">
        <Card>
          <div class="search-con search-con-top">
            <Select v-model="searchKey" class="search-col">
              <Option
                v-for="item in searchColumns"
                :value="item.key"
                :key="`search-col-${item.key}`"
              >{{ item.title }}</Option>
            </Select>
            <Input
              @on-change="handleClear"
              clearable
              placeholder="输入关键字搜索"
              class="search-input"
              v-model="searchValue"
            />
            <Button @click="handleSearch" class="search-btn" type="primary">搜索</Button>
            <slot name="new_btn"><Button
              type="primary"
              @click="handlerDevice('', 'post', '添加设备')"
              class="search-btn"
            >添加设备</Button></slot>
            <!-- <Poptip trigger="hover"  content="每分钟轮询监测连接状态">
                <Icon type="md-help-circle" color="#2d8cf0" />
            </Poptip> -->
            <Button style="float: right" type="primary" title="刷新" shape="circle" icon="md-refresh" @click="refresh()"></Button>
          </div>
          <Table
            size="small"
            ref="selection"
            :columns="columns"
            :data="tableData"
            :loading="loading"
            border
            stripe
          ></Table>
          <div style="margin: 10px; overflow: hidden">
            <div style="float: left;">
                <Page :total="pageTotal" :current="pageNum" :page-size="pageSize" :page-size-opts=[15,35,50,100] show-sizer show-total @on-change="changePage" @on-page-size-change="handlePageSize">
                </Page>
            </div>
          </div>
        </Card>
      </i-col>
    </Row>
    <Modal v-model="modalCreate.modalVisible"  :title="modalCreate.modalTitle" :loading=true :footer-hide=true width="540" :mask-closable=false>
      <Form ref="formValidate" :model="formValidate" :rules="ruleValidate" :label-width="85">
        <FormItem label="设备别名" prop="name">
          <Input v-model="formValidate.name" :maxlength="20" placeholder='请输入设备别名'></Input>
        </FormItem>
        <FormItem label="IP" prop="ip">
          <Input v-model="formValidate.ip" :maxlength="20" placeholder='请输入IP'></Input>
        </FormItem>
        <FormItem label="端口号" prop="port">
          <Input v-model="formValidate.port" :maxlength="20" placeholder='请输入端口号'></Input>
        </FormItem>
        <FormItem label="设备分类" prop="category_id">
          <Select class="search-input-long" v-model="formValidate.category_id" filterable placeholder="请选择设备分类">
            <Option v-for="item1 in categoryData" :value="item1.id" :key="item1.id" >{{ item1.name }}</Option>
          </Select>
        </FormItem>
        <FormItem label="设备标签" prop="tag_id">
          <Select class="search-input-long" v-model="formValidate.tag_id" filterable placeholder="请选择设备标签">
            <Option v-for="item2 in tagTreeData" :value="item2.id" :key="item2.id" >{{ item2.tag }}</Option>
          </Select>
        </FormItem>
        <FormItem label="关联凭证" prop="key_id">
          <Select class="search-input-long" v-model="formValidate.key_id" filterable placeholder="请选择凭证">
            <Option v-for="item3 in keyData" :value="item3.id" :key="item3.id" >{{ item3.name }}</Option>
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
import { getTagtree, getDevice, getCategorytree, getKeytree, operationDevice } from "@/api/cmdb2/snmp.js";

export default {
  data() {
    return {
      client: false,
      searchKey:'',
      searchValue:'',
      selectTag:"",
      // 分类
      categoryData:[],
      // 凭证
      keyData:[],
      // 分页
      pageTotal: 0, // 数据总数
      pageNum: 1, // 当前页码
      pageSize: 15, // 每页条数
      loading: true,
      tagTreeData: [],
      tableData: [],
      searchColumns:[
        {
          title: "别名",
          key: "name",
        },
        {
          title: "设备名",
          key: "server_name",
        },
        {
          title: "分类",
          key: "category_id",
        },
        {
          title: "IP",
          key: "ip",
        },
        {
          title: "端口号",
          key: "port",
        }
      ],
      columns: [
        {
          title: "别名",
          key: "name",
          align: "center",
          sortable: true,
          render: (h, params) => {
            return h(
              "a",
              {
                on: {
                  click: () => {
                    this.details(params.row.id);
                  }
                }
              },
              params.row.name
            );
          }
        },
        {
          title: "设备名",
          key: "server_name",
          align: "center",
          sortable: true
        },
        {
          title: "分类",
          key: "category_name",
          align: "center",
          sortable: true
        },
        {
          title: "IP",
          key: "ip",
          align: "center",
          sortable: true
        },
        {
          title: "端口号",
          key: "port",
          align: "center",
          sortable: true
        },
        {
          title: "状态",
          key: "status",
          align: "center",
          sortable: true,
          render: (h, params) => {
            let state = params.row.status;
            // console.log(state)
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
                      this.handlerDevice(params.row, 'put', '更新')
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
                      this.deviceDelete(params)
                    }
                  }
                },
                '删除'
              )
            ])
          }
        }
      ],
      modalCreate: {
        modalVisible: false,
        modalTitle: '新建设备',
      },
      // 表单验证
      ruleValidate: {
        ip: [{ required: true, message: "IP不能为空", trigger: "blur"}],
      },
      formValidate: {
        id: null,
        name: null,
        ip: null,
        port: '161',
        category_id: null,
        tag_id: null,
        key_id: null,
      },
      editModalData: null,
    };
  },
  methods: {
    handleClear(e) {
      this.getDevice();
    },
    // 详情
    details(id){
      this.$router.push({name:"details",query:{id:id}})
    },
    // 获取设备信息
    getDevice() {
      getDevice(this.selectTag,this.pageNum, this.pageSize, this.searchKey, this.searchValue).then(res => {
        if (res.data.code === 0) {
          this.tableData = res.data.data
          this.pageTotal = res.data.count
          this.loading=false
        } else {
          this.loading=false
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 获取TagTree
    getTagTree() {
      getTagtree().then(res => {
        if (res.data.code === 0) {
          this.tagTreeData = res.data.data;
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 刷新
    refresh(){
      this.loading=true
      this.selectTag = ""
      this.pageNum = 1
      this.pageSize = 15
      this.searchKey = ""
      this.searchValue = ""
      this.getDevice()
      this.$Message.success('刷新成功');
    },
    getCategorytree () {
      getCategorytree().then(res => {
        if (res.data.code === 0) {
           this.categoryData = res.data.data
        } else {
          this.$Message.error('暂无数据')
        }
      })
    },
    getKeytree () {
      getKeytree().then(res => {
        if (res.data.code === 0) {
           this.keyData = res.data.data
        } else {
          this.$Message.error('暂无数据')
        }
      })
    },
    handleSearch() {
      this.loading=true
      this.getDevice();
    },
    // 点击节点
    handlerTreeChange(obj) {
      if (obj.length !== 0) {
        const data = obj[0];
        this.pageNum = 1;
        this.selectTag = data.id
        this.getDevice();
      }
    },
    // 翻页
    changePage (value) {
      this.pageNum = value
      this.getDevice()
    },
    // 切换分页
    handlePageSize(value){
      this.pageSize = value
      this.pageNum = 1
      this.getDevice()
    },
    // 添加设备
    handlerDevice(paramsRow, meth, mtitle){
      this.modalCreate.modalVisible = true
      this.modalCreate.modalTitle = mtitle
      this.editModalData = meth
      if (paramsRow && paramsRow.id) {
        this.formValidate = {
          id: paramsRow.id,
          name: paramsRow.name,
          ip: paramsRow.ip,
          port: paramsRow.port,
          tag_id: paramsRow.tag_id,
          category_id: paramsRow.category_id,
          key_id: paramsRow.key_id,
        }
      }else{
        this.formValidate = {
          id: null,
          name: null,
          ip: null,
          port: '161',
          tag_id: null,
          category_id: null,
          key_id: null,
        }
      }
    },
    // 提交
    handleSubmit(value) {
      this.$refs[value].validate((valid) => {
        if (valid) {
          setTimeout(() => {
            if(this.formValidate.key_id){
              this.client = true
              this.modalCreate.modalVisible = false;
            }else{
              this.client = false
            }
            operationDevice(this.formValidate, this.editModalData).then(
              res => {
                if (res.data.code === 0) {
                  this.client = false
                  this.$Message.success(`${res.data.msg}`);
                  this.getDevice();
                  this.getTagTree();
                  this.modalCreate.modalVisible = false;
                } else {
                  this.client = false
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
    // 删除
    deviceDelete(params) {
      if (confirm(`确定要删除设备 ${params.row.name}`)) {
        operationDevice({ id: params.row.id }, 'delete').then(
          res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`)
              this.getDevice()
            } else {
              this.$Message.error(`${res.data.msg}`)
            }
          })
      }
    }
  },
  mounted() {
    this.getDevice();
    this.getTagTree();
    this.getCategorytree();
    this.getKeytree();
  }
};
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
