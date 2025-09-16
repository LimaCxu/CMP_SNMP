<template>
  <div>
    <Row :gutter="20">
      <Card shadow>
        <div class="search-con search-con-top">
            <Input @on-change="handleClear" clearableplaceholder="输入名称搜索" class="search-input" v-model="searchValue"/>
            <Button @click="handleSearch" class="search-btn" type="primary">搜索</Button>
            <slot name="new_btn"><Button
            type="primary"
            @click="handlertem('', 'post', '添加模板')"
            class="search-btn"
            >添加模板</Button></slot>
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
        <FormItem label="模板名称" prop="name">
          <Input v-model="formValidate.name" :maxlength="20" placeholder='请输入模板名称'></Input>
        </FormItem>
        <FormItem label="描述" prop="description">
          <Input v-model="formValidate.description" type="textarea" :autosize="{minRows: 2,maxRows: 10}" :maxlength="300" placeholder="简单描述下吧"></Input>
        </FormItem>
        <FormItem label="请求方式" prop="request_type">
          <Select v-model="formValidate.request_type" placeholder="选择请求方式">
            <Option value="GET">GET</Option>
            <Option value="WALK">WALK</Option>
          </Select>
        </FormItem>
        <FormItem label="OID" prop="type">
          <Select v-model="formValidate.type" placeholder="类型">
            <Option value="1">OID值</Option>
            <Option value="2">MIB对象</Option>
          </Select>
        </FormItem>
        <div v-if="formValidate.type == '2'">
          <FormItem label="MIB库" prop="mib_hub">
            <Select class="search-input-long" v-model="formValidate.mib_hub" filterable clearable placeholder="请选择MIB库">
              <Option v-for="item in mibList" :value="item.id" :key="item.id" >{{ item.name }}</Option>
            </Select>
          </FormItem>
          <FormItem label="值" prop="mib">
            <Poptip trigger="hover"  content="如：sysName、ifName等">
              <Input v-model="formValidate.mib" :maxlength="255" placeholder='请输入值'></Input>
            </Poptip>
          </FormItem>
        </div>
        <div v-if="formValidate.type == '1'">
          <FormItem label="值" prop="oid">
            <Poptip trigger="hover"  content="如：.1.3.6.1.2.1.1.1.0、1.3.6.1.2.1.1.3.0等">
              <Input v-model="formValidate.oid" :maxlength="255" placeholder='请输入值'></Input>
            </Poptip>
          </FormItem>
        </div>
        <FormItem label="一般">
          <Select class="search-input" style="width:40%" v-model="formValidate.same" filterable clearable placeholder="请选择阈值符号">
            <Option value=">">></Option>
            <Option value="=">=</Option>
            <Option value="<"><</Option>
          </Select>
          <InputNumber v-model="formValidate.same_data" style="width:40%;margin-left: 5px"></InputNumber>
        </FormItem>
        <FormItem label="严重">
          <Select class="search-input" style="width:40%" v-model="formValidate.serious" filterable clearable placeholder="请选择阈值符号">
            <Option value=">">></Option>
            <Option value="=">=</Option>
            <Option value="<"><</Option>
          </Select>
          <InputNumber v-model="formValidate.serious_data" style="width:40%;margin-left: 5px"></InputNumber>
        </FormItem>
        <FormItem label="危险">
          <Select class="search-input" style="width:40%" v-model="formValidate.risk" filterable clearable placeholder="请选择阈值符号">
            <Option value=">">></Option>
            <Option value="=">=</Option>
            <Option value="<"><</Option>
          </Select>
          <InputNumber v-model="formValidate.risk_data" style="width:40%;margin-left: 5px"></InputNumber>
        </FormItem>
        <FormItem label="数值类型" prop="data_type">
          <Select class="search-input-long" v-model="formValidate.data_type" filterable clearable placeholder="请选择数值类型">
            <Option value="str">字符串</Option>
            <Option value="int">整型</Option>
            <Option value="float">浮点型(保留后两位小数)</Option>
          </Select>
        </FormItem>
        <FormItem label="运算符" prop="symbol">
          <Select class="search-input-long" v-model="formValidate.symbol" filterable clearable placeholder="请选运算符">
            <Option value="+">+</Option>
            <Option value="-">-</Option>
            <Option value="*">*</Option>
            <Option value="/">/</Option>
            <Option value="%">%</Option>
          </Select>
        </FormItem>
        <FormItem label="运算值" prop="num">
          <Input v-model="formValidate.num" :maxlength="255" placeholder='请输入运算值'></Input>
          <!-- <Poptip trigger="hover"  content="例：({data}/1024)*10, {data}为值的固定格式，请勿修改">
            <Input v-model="formValidate.expression" :maxlength="50" placeholder='格式：({data}/1024)*10'></Input>
          </Poptip> -->
        </FormItem>
        <FormItem label="单位" prop="unit">
          <Input v-model="formValidate.unit" :maxlength="50" placeholder='请输入单位'></Input>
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
  import { getTemp,operationTemp,getMib } from '@/api/cmdb2/snmp.js'
  export default {
    data () {
      const isExpression = (rule, value, callback) => {
        if (value) {
          if(value.search("{data}")==-1){
            callback(new Error('函数表达缺少关键字 {data}'))
          }else {
            callback()
          }
        }else {
          callback()
        }
      }
      const isOid = (rule, value, callback) => {
        if(this.formValidate.type=='1'){
          if (value === '') {
            callback(new Error('值不能为空'))
          }else {
            callback()
          }
        }else {
          callback()
        }
      }
      const isMid = (rule, value, callback) => {
        if(this.formValidate.type=='2'){
          if (value === '') {
            callback(new Error('值不能为空'))
          }else {
            callback()
          }
        }else {
          callback()
        }
      }
      const isMidHub = (rule, value, callback) => {
        if(this.formValidate.type=='2'){
          if (value === '') {
            callback(new Error('请选择MIB库'))
          }else {
            callback()
          }
        }else {
          callback()
        }
      }
      return {
        mibList:[],
        formValidate: {
          id: null,
          name: '',
          description: '',
          request_type: 'GET',
          type: '1',
          mib_hub: '',
          mib: '',
          oid: '',
          unit: '',
          data_type:'',
          symbol:'',
          num:'',
          same:'',
          same_data:0,
          serious:'',
          serious_data:0,
          risk:'',
          risk_data:0,
        },
        ruleValidate: {
          name: [{ required: true, message: "名称不能为空", trigger: "blur"}],
          request_type: [{ required: true, message: "请选择请求类型", trigger: "change"}],
          type: [{ required: true, message: "请选择类型", trigger: "change"}],
          interval: [{ pattern: /^[1-9]\d*$/, message: "数值类型错误", trigger: "blur" }],
          // mib_hub: [{ validator: isMidHub, trigger: 'blur' }],
          // mib: [
          //   { validator: isMid, trigger: 'blur' }
          // ],
          oid: [
            // { validator: isOid, trigger: 'blur' },
            { pattern: /^[.0-9]+\d.+[.0-9]$/, message: "数值类型错误", trigger: "blur" }
          ],
          num:[
            { pattern: /^(([^0][0-9]+|0)\.([0-9]{1,2})$)|^(([^0][0-9]+|0)$)|^(([1-9]+)\.([0-9]{1,2})$)|^(([1-9]+)$)/, message: "运算之类型错误", trigger: "blur"}
          ],
          // expression:[{ validator: isExpression, trigger: 'blur' }]
        },
        tableData: [],
        searchValue: "",
        modalCreate: {
          modalVisible: false,
          modalTitle: '新建模板',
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
            title: '请求方式',
            key: 'request_type',
            align: 'center',
          },
          {
            title: '描述',
            key: 'description',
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
                        this.handlertem(params.row, 'put', '更新模板')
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
        getTemp (value) {
          getTemp(this.pageNum, this.pageSize, value).then(res => {
            if (res.data.code === 0) {
               this.tableData = res.data.data
               this.pageTotal = res.data.count
            } else {
              this.$Message.error('暂无数据')
            }
          })
        },
        getMib () {
          getMib().then(res => {
            if (res.data.code === 0) {
               this.mibList = res.data.data
            } else {
              this.$Message.error('暂无数据')
            }
          })
        },
        // 清空搜索框
        handleClear(e) {
          this.getTemp()
        },
        // 检索事件
        handleSearch() {
          this.getTemp(this.searchValue);
        },
        // 添加模板
        handlertem(paramsRow, meth, mtitle){
          this.modalCreate.modalVisible = true
          this.modalCreate.modalTitle = mtitle
          this.editModalData = meth
          if (paramsRow && paramsRow.id) {
            this.formValidate = {
              id: paramsRow.id,
              name: paramsRow.name,
              description: paramsRow.description,
              request_type: paramsRow.request_type,
              type: paramsRow.type,
              mib_hub: paramsRow.mib_hub,
              mib: paramsRow.mib,
              oid: paramsRow.oid,
              unit: paramsRow.unit,
              data_type:paramsRow.data_type,
              symbol:paramsRow.symbol,
              num:paramsRow.num,
              same:paramsRow.same,
              same_data:paramsRow.same_data,
              serious:paramsRow.serious,
              serious_data:paramsRow.serious_data,
              risk:paramsRow.risk,
              risk_data:paramsRow.risk_data,
            }
          }else{
            this.formValidate = {
              id: null,
              description: '',
              request_type: 'GET',
              type: '1',
              mib_hub: '',
              mib: '',
              oid: '',
              unit: '',
              data_type:'',
              symbol:'',
              num:'',
              same:'',
              same_data:0,
              serious:'',
              serious_data:0,
              risk:'',
              risk_data:0,
            }
          }
        },
        // 提交
        handleSubmit(value) {
          this.$refs[value].validate((valid) => {
            if (valid) {
              setTimeout(() => {
                operationTemp(this.formValidate, this.editModalData).then(
                  res => {
                    if (res.data.code === 0) {
                      this.$Message.success(`${res.data.msg}`);
                      this.getTemp(this.searchVal);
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
              if (confirm(`确定要批量删除选中的模板`)) {
                operationTemp({ 'id_list': this.tableSelectIdList }, 'delete').then(
                  res => {
                    if (res.data.code === 0) {
                      this.$Message.success(`${res.data.msg}`)
                      this.getTemp(this.searchVal)
                    } else {
                      this.$Message.error(`${res.data.msg}`)
                    }
                  })
              }
          }else {
            this.$Message.info(`请选择模板`)
          }
        },
        // 删除
        categoryDelete(params) {
          if (confirm(`确定要删除模板 ${params.row.name}`)) {
            operationTemp({ id: params.row.id }, 'delete').then(
              res => {
                if (res.data.code === 0) {
                  this.$Message.success(`${res.data.msg}`)
                  this.getTemp(this.searchVal)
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
            this.getTemp(this.searchValue)
          }else{
            this.getTemp()
          }
        },
        // 切换分页
        handlePageSize(value){
          this.pageSize = value
          this.pageNum = 1
          if (this.searchValue) {
            this.getTemp(this.searchValue)
          }else{
            this.getTemp()
          }
        },
    },
    mounted(){
      this.getTemp()
      this.getMib()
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