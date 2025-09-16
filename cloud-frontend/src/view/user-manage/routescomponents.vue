<template>
  <div style="height:100%">
      <Row :gutter="16">
        <Col span="12">
          <Card>
          <tables ref="tables"
                :height="700"
                editable
                searchable
                search-place="top"
                v-model="tableData"
                :columns="columns"
                @on-search-table="handleSearchTable"
              >
                <div slot="new_btn" class="search-con search-col">
                  <Button
                    type="info"
                    class="search-btn"
                    @click="showModal('', 'menu', 'post', '添加菜单')"
                  >添加菜单</Button>
                </div>
              </tables>
          </Card>
        </Col>

        <Col span="12">
        <Card>
        <tables
                ref="tables"
                :height="700"
                editable
                searchable
                search-place="top"
                v-model="tableData1"
                :columns="columns1"
                @on-search-table="handleSearchTable1"
              >
                <div
                  slot="new_btn"
                  class="search-con search-col"
                >
                  <Button
                    type="info"
                    class="search-btn"
                    @click="showModal('', 'component', 'post', '添加组件')"
                  >添加组件</Button>
                </div>
              </tables>
          </Card>
        </Col>
      </Row>
    <Modal v-model="modalMap.modalVisible" :title="modalMap.modalTitle" :loading=true :footer-hide=true>
      <form-group :list="formList" @on-submit-success="handleSubmit">

      </form-group>
    </Modal>
    <Modal v-model="addMenu" title="添加菜单"  :loading=true :footer-hide=true>
      <Form ref="formMenu" :model="formItem" :label-width="80" :rules="ruleMenu">
        <FormItem label="父级">
            <Select v-model="formItem.father" clearable filterable>
                <Option v-for="item in menu_f" :value="item.menu_id" :key="item.menu_id">{{ item.name }}</Option>
            </Select>
        </FormItem>
        <FormItem label="绑定功能">
            <Select v-model="formItem.funcs" clearable filterable>
                <Option v-for="item in func_info" :value="item.func_id" :key="item.func_id">{{ item.func_name }}</Option>
            </Select>
        </FormItem>
        <FormItem label="菜单名称" prop="name">
            <Input v-model="formItem.name" placeholder="请输入菜单名称"></Input>
        </FormItem>
        <FormItem label="菜单标识" prop="menu_name">
            <Input v-model="formItem.menu_name" placeholder="请输入菜单标识"></Input>
        </FormItem>
        <FormItem>
            <Button type="primary" @click = "add_Menu('formMenu')">提交</Button>
            <Button style="margin-left: 8px" @click = "rest_Menu('formMenu')">重置</Button>
        </FormItem>
      </Form>
    </Modal>
    <Modal v-model="editMenu" title="编辑菜单" :loading=true :footer-hide=true>
      <Form ref="formMenu_e" :model="formItem_e" :label-width="80" :rules="ruleMenu_e">
        <FormItem label="父级">
            <Select v-model="formItem_e.father" clearable filterable>
                <Option v-for="item in menu_f" :value="item.menu_id" :key="item.menu_id">{{ item.name }}</Option>
            </Select>
        </FormItem>
        <FormItem label="绑定功能">
            <Select v-model="formItem_e.funcs" clearable filterable>
                <Option v-for="item in func_info" :value="item.func_id" :key="item.func_id">{{ item.func_name }}</Option>
            </Select>
        </FormItem>
        <FormItem label="菜单名称" prop="name">
            <Input v-model="formItem_e.name" placeholder="请输入菜单名称"></Input>
        </FormItem>
        <FormItem label="菜单标识" prop="menu_name">
            <Input v-model="formItem_e.menu_name" placeholder="请输入菜单标识"></Input>
        </FormItem>
        <FormItem>
            <Button type="primary" @click = "edit_Menu">提交</Button>
            <Button style="margin-left: 8px" @click = "rest_Menu('formMenu_e')">重置</Button>
        </FormItem>
      </Form>
    </Modal>
  </div>
</template>

<script>
import Icons from "_c/icons";
import Tables from "_c/tables";
import FormGroup from "_c/form-group";
import {
  getMenuslist,
  getComponentslist,
  operationMenu,
  operationComponent,
  showMenu,
  getMenusListFather,
  getMenuInfo,
  getFuncListFather
} from "@/api/user";
export default {
  components: {
    Icons,
    Tables,
    FormGroup
  },
  data() {
    return {
      ruleMenu: {
        name: [
            { required: true, message: '请输入菜单名称', trigger: 'blur' },
        ],
        menu_name :[{ required: true, message: '请输入菜单标识', trigger: 'blur' }],
      },
      ruleMenu_e: {
        name: [
            { required: true, message: '请输入菜单名称', trigger: 'blur' },
        ],
        menu_name :[{ required: true, message: '请输入菜单标识', trigger: 'blur' }],
      },
      addMenu:false,
      editMenu:false,
      m_id:"",
      menu_f:[],
      func_info:[],
      formItem:{
        father:"",
        funcs:"",
        name:"",
        menu_name:"",
      },
      formItem_e:{
        father:"",
        funcs:"",
        name:"",
        menu_name:"",
      },
      // 分割
      offset: 0.5,
      // 弹出框
      modalMap: {
        modalVisible: false,
        modalTitle: "title"
      },
      tableData: [],
      tableData1: [],
      formList: [],
      newDataType: "",
      editModalData: "",
      columns: [
        { title: "菜单名称", key: "name",  sortable: true },
        { title: "菜单标识", key: "menu_name", sortable: true },
        {
          title: "开放状态",
          key: "status",
          // width: 80,
          align: "center",
          render: (h, params, vm) => {
            return h("div", [
              h("i-switch", {
                props: {
                  value: params.row.status === "0" // 控制开关的打开或关闭状态，官网文档属性是value
                },
                style: {
                  marginRight: "5px"
                },
                on: {
                  "on-change": () => {
                    this.onSwitch(params, "menu");
                  }
                }
              })
            ]);
          }
        },
        {
          title: "全局状态",
          key: "is_show",
          // width: 80,
          align: "center",
          render: (h, params, vm) => {
            return h("div", [
              h("i-switch", {
                props: {
                  value: params.row.is_show === 0 // 控制开关的打开或关闭状态，官网文档属性是value
                },
                style: {
                  marginRight: "5px"
                },
                on: {
                  "on-change": () => {
                    this.onShow(params, "menu");
                  }
                }
              })
            ]);
          }
        },
        {
          title: "操作",
          align: "center",
          key: "handle",
          button: [
            (h, params, vm) => {
              return h("div", [
                h(
                  "Button",
                  {
                    props: {
                      type: "success",
                      size: "small"
                    },
                    style: {
                      marginRight: "10px"
                    },
                    on: {
                      click: () => {
                        this.showModal(params.row.menu_id, "menu", "put", "编辑菜单");
                      }
                    }
                  },
                  "编辑"
                ),
                h(
                  "Button",
                  {
                    props: {
                      type: "error",
                      size: "small"
                    },
                    style: {
                      marginRight: "10px"
                    },
                    on: {
                      click: () => {
                        this.handleDelete(params, "menu");
                      }
                    }
                  },
                  "删除"
                )
              ]);
            }
          ]
        }
      ],
      columns1: [
        {
          title: "组件名称",
          key: "component_name",
          minWidth: 200,
          sortable: true
        },
        {
          title: "状态",
          key: "status",
          width: 80,
          align: "center",
          render: (h, params, vm) => {
            return h("div", [
              h("i-switch", {
                props: {
                  value: params.row.status === "0" // 控制开关的打开或关闭状态，官网文档属性是value
                },
                style: {
                  marginRight: "5px"
                },
                on: {
                  "on-change": () => {
                    this.onSwitch(params, "component");
                  }
                }
              })
            ]);
          }
        },
        {
          title: "操作",
          align: "center",
          key: "handle",
          button: [
            (h, params, vm) => {
              return h("div", [
                h(
                  "Button",
                  {
                    props: {
                      type: "success",
                      size: "small"
                    },
                    style: {
                      marginRight: "10px"
                    },
                    on: {
                      click: () => {
                        this.showModal(
                          params.index,
                          "component",
                          "put",
                          "编辑组件"
                        );
                      }
                    }
                  },
                  "编辑"
                ),
                h(
                  "Button",
                  {
                    props: {
                      type: "error",
                      size: "small"
                    },
                    style: {
                      marginRight: "10px"
                    },
                    on: {
                      click: () => {
                        this.handleDelete(params, "component");
                      }
                    }
                  },
                  "删除"
                )
              ]);
            }
          ]
        }
      ]
    };
  },
  methods: {
    // 获取菜单列表
    getMenusList(key, value) {
      getMenuslist(key, value).then(res => {
        if (res.data.code === 0) {
          this.tableData = res.data.data;
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 获取父级菜单列表
    getMenusListFather() {
      getMenusListFather().then(res => {
        if (res.data.code === 0) {
          this.menu_f = res.data.data;
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 获取功能列表
    getFuncListFather() {
      getFuncListFather().then(res => {
        if (res.data.code === 0) {
          this.func_info = res.data.data;
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 获取组件列表
    getComponentsList(key, value) {
      getComponentslist(key, value).then(res => {
        if (res.data.code === 0) {
          this.tableData1 = res.data.data;
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 添加菜单
    add_Menu(){
      this.$refs.formMenu.validate(valid => {
        if (valid) {
          const dataInfo = {
            c_id: this.formItem.father,
            func_id: this.formItem.funcs,
            name: this.formItem.name,
            menu_name: this.formItem.menu_name
          }
          operationMenu(dataInfo,'post').then(res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`);
              this.getMenusList();
              this.addMenu = false
              this.formItem.father = ""
              this.formItem.funcs = ""
              this.$refs['formMenu'].resetFields()
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          })
        }
      })
    },
    // 编辑菜单
    edit_Menu(){
      this.$refs.formMenu_e.validate(valid => {
        if (valid) {
          const dataInfo = {
            c_id: this.formItem_e.father,
            func_id: this.formItem_e.funcs,
            name: this.formItem_e.name,
            menu_name: this.formItem_e.menu_name,
            menu_id:this.m_id
          }
          operationMenu(dataInfo,'put').then(res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`);
              this.getMenusList();
              this.editMenu = false
              this.formItem_e.father = ""
              this.formItem_e.funcs = ""
              this.$refs['formMenu_e'].resetFields()
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          })
        }
      })
    },
    rest_Menu(name){
      this.formItem.father = ""
      this.formItem.funcs = ""
      this.formItem_e.father = ""
      this.formItem_e.funcs = ""
      this.$refs[name].resetFields()
    },
    // 添加 修改
    handleSubmit(value) {
      setTimeout(() => {
        if (this.newDataType === "menu") {
          operationMenu(value.data, this.editModalData).then(res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`);
              this.getMenusList();
              this.modalMap.modalVisible = false;
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          });
        } else if (this.newDataType === "component") {
          operationComponent(value.data, this.editModalData).then(res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`);
              this.getComponentsList();
              this.modalMap.modalVisible = false;
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          });
        } else {
          this.$Message.error("提交错误");
        }
      }, 1000);
    },
    // 弹出对话框
    showModal(index, value, meth, mtitle) {
      
      this.modalMap.modalTitle = mtitle;
      this.editModalData = meth;
      this.newDataType = value;
      if (value === "menu") {
        this.getMenusListFather()
        if(meth == "post"){
          this.addMenu = true
        }else{
          var m_id = index
          this.m_id = m_id
          getMenuInfo(m_id).then(res => {
            if (res.data.code === 0) {
              this.formItem_e = {
                father:res.data.data.c_id,
                funcs:res.data.data.func_id,
                name:res.data.data.name,
                menu_name:res.data.data.menu_name,
              }
              this.editMenu = true
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          });
        }
      } else {
        this.modalMap.modalVisible = true;
        this.formList = [
          {
            name: "comp_id",
            value: meth === "put" ? this.tableData1[index].comp_id : ""
          },
          {
            name: value === "menu" ? "menu_name" : "component_name",
            type: "i-input",
            value: meth === "put" ? this.tableData1[index].component_name : "",
            label: "组件名称",
            rule: [{ required: true, message: "名称不能为空", trigger: "blur" }]
          }
        ];
      }
    },
    // 删除
    handleDelete(params, value) {
      if (confirm(`确定要删除?`)) {
        if (value === "menu") {
          operationMenu({ menu_id: params.row.menu_id }, "delete").then(res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`);
              this.tableData.splice(params.index, 1);
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          });
        } else if (value === "component") {
          operationComponent({ comp_id: params.row.comp_id }, "delete").then(
            res => {
              if (res.data.code === 0) {
                this.$Message.success(`${res.data.msg}`);
                this.tableData1.splice(params.index, 1);
              } else {
                this.$Message.error(`${res.data.msg}`);
              }
            }
          );
        } else {
          this.$Message.error("删除错误");
        }
      }
    },
    handleSearchTable(key, val) {
      this.getMenusList(key, val);
    },
    handleSearchTable1(key, val) {
      this.getComponentsList(key, val);
    },
    // 调用开关
    onSwitch(params, value) {
      if (value === "menu") {
        operationMenu({ menu_id: params.row.menu_id }, "patch").then(res => {
          if (res.data.code === 0) {
            this.$Message.success(`${res.data.msg}`);
          } else {
            this.$Message.error(`${res.data.msg}`);
          }
        });
      } else if (value === "component") {
        operationComponent({ comp_id: params.row.comp_id }, "patch").then(
          res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`);
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          }
        );
      } else {
        this.$Message.error("禁用失败");
      }
    },
    // 
    onShow(params, value) {
      if (value === "menu") {
        showMenu({ menu_id: params.row.menu_id }, "post").then(res => {
          if (res.data.code === 0) {
            this.$Message.success(`${res.data.msg}`);
          } else {
            this.$Message.error(`${res.data.msg}`);
          }
        });
      } else if (value === "component") {
        operationComponent({ comp_id: params.row.comp_id }, "patch").then(
          res => {
            if (res.data.code === 0) {
              this.$Message.success(`${res.data.msg}`);
            } else {
              this.$Message.error(`${res.data.msg}`);
            }
          }
        );
      } else {
        this.$Message.error("禁用失败");
      }
    },
    //
    filterMethod(data, query) {
      return data.label.indexOf(query) > -1;
    }
  },
  mounted() {
    this.getMenusList();
    this.getComponentsList();
    this.getFuncListFather();
  }
};
</script>

<style>
.split {
  height: 100%;
  border: 1px solid #dcdee2;
}
.split-pane {
  padding: 10px;
}
</style>
