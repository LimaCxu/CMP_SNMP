<template>
  <div>
    <Row :gutter="10">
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
            <DatePicker 
              :value="dateValue" 
              @on-change="changeDate" 
              :options="options3" 
              type="datetimerange" 
              format="yyyy-MM-dd HH:mm:ss" 
              placeholder="选择日期"
              :clearable="true"
              style=" margin-left: 2px; width: 330px">
            </DatePicker>

            <Button @click="handleSearch" class="search-btn" type="primary">搜索</Button>

            <Button type="primary" class="search-btn" @click="exportData(2)">
              <Icon type="ios-download-outline"></Icon>导出数据
            </Button>
            <Poptip trigger="hover"  content="只展示运行状态的实例">
                <Icon type="md-help-circle" color="#2d8cf0" />
            </Poptip>
          </div>
          <Table
            highlight-row
            size="small"
            ref="selection"
            :columns="columns"
            :data="tableData"
            :loading="loading"
            stripe 
            border
          ></Table>

        </Card>
      </i-col>
    </Row>
  </div>
</template>

<script>
import Detail from "./server_detail";
import {
  getTagtree,
  getAlyList
} from "@/api/cmdb2/server.js";
import { mapState } from "vuex";
import axios from '@/libs/api.request';
var data = new Date(); 
var start_day = data.getFullYear()+"-"+(data.getMonth()+1)+"-01"+" 00:00:00"
var end_day = data.getFullYear()+"-"+(data.getMonth()+1)+"-"+(data.getDate())+" 23:59:59"
export default {
  components: {
    Detail
  },
  data() {
    return {
      dateValue: [start_day, end_day],
      options3: {
        disabledDate (date) {
          return date && date.valueOf() > Date.now() ;
        }
      },
      selectTag:"",
      loading: true,
      selectTwo:"",
      tagTreeData: [],
      tableData: [],
      columns: [
        {
          title: "实例ID",
          key: "id",
          minWidth: 200,
          align: "center",
          sortable: true,
          fixed: 'left'
        },
        {
          title: "主机名(别名)",
          key: "host_name",
          minWidth: 140,
          align: "center",
          sortable: true
        },
        {
          title: "vCPU",
          key: "cpu",
          minWidth: 80,
          align: "center",
          sortable: true
        },
        {
          title: "系统盘(MB)",
          key: "disk",
          width: 100,
          align: "center",
          sortable: true
        },
        {
          title: "MEM(MB)",
          key: "mem",
          width: 100,
          align: "center",
          sortable: true
        },
        {
          title: "可用区",
          key: "zone",
          width: 100,
          align: "center",
          sortable: true
        },
        {
          title: "标签",
          key: "tag",
          width: 100,
          align: "center",
          sortable: true
        },
        {
          title: "资源组",
          key: "res",
          width: 100,
          align: "center",
          sortable: true
        },
        {
          title: "内网IP",
          key: "ip",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "CPUAVG",
          key: "cpuavg",
          width: 100,
          align: "center",
          sortable: true
        },
        {
          title: "CPUMAX",
          key: "cpumax",
          width: 100,
          align: "center",
          sortable: true
        },
        {
          title: "IOPSAVG(读，次/s)",
          key: "iopsavgr",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "IOPSMAX(读，次/s)",
          key: "iopsmaxr",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "IOPSAVG(写，次/s)",
          key: "iopsavgw",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "IOPSMAX(写，次/s)",
          key: "iopsmaxw",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "流量入AVG(私网，KBytes/minute)",
          key: "intinavg",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "流量入MAX(私网，KBytes/minute)",
          key: "intinmax",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "流量出AVG(私网，KBytes/minute)",
          key: "intoutavg",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "流量出MAX(私网，KBytes/minute)",
          key: "intoutmax",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "PPS入AVG",
          key: "ppsinavg",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "PPS入MAX",
          key: "ppsinmax",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "PPS出AVG",
          key: "ppsoutavg",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "PPS出MAX",
          key: "ppsoutmax",
          width: 120,
          align: "center",
          sortable: true
        },

        {
          title: "内存占用AVG",
          key: "memoryavg",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "内存占用MAX",
          key: "memorymax",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "系统盘占用AVG",
          key: "sysdiskavg",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "系统盘占用MAX",
          key: "sysdiskmax",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "数据盘占用AVG",
          key: "datadiskavg",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "数据盘占用MAX",
          key: "datadiskmax",
          width: 120,
          align: "center",
          sortable: true
        },
        {
          title: "Aliuid",
          key: "uid",
          width: 120,
          align: "center",
          sortable: true
        },
      ]
    };
  },
  methods: {

    // 导出数据、支持分页、过滤、搜索、排序后导出
    exportData(type) {
      if (type === 1) {
        this.$refs.selection.exportCsv({
          filename: "codo_cmdb_original_data"
        });
      } else if (type === 2) {
        var table_name = start_day+'-'+end_day+'阿里云ECS数据'
        this.$refs.selection.exportCsv({
          filename: table_name,
          original: false
        });
      } else if (type === 3) {
        this.$refs.selection.exportCsv({
          filename: "codo_cmdb_custom_data",
          columns: this.columns8.filter((col, index) => index < 4),
          data: this.data7.filter((data, index) => index < 4)
        });
      }
    },
    changeDate(value) {
      this.dateValue = value;
    },

    // 获取主机信息
    getAlyList(tag,start_time,end_time) {
      getAlyList(tag,start_time,end_time).then(res => {
        if (res.data.code === 0) {
          var that = this
          this.tableData = res.data.data;
          var list = res.data.data
          var start_time = res.data.start_time
          var end_time = res.data.end_time
          var count = res.data.count;
          var num = that.num
          for (var i = 0; i <count; i++) {
            var a_id = list[i]['a_id']
            var a_key = list[i]['a_key']
            var id = list[i]['id']
            var region = list[i]['region']
            var index = i
            var url = '/cmdb2//v1/cmdb/get_cpu_info/'
            // var url = '/cmdb2//v1/cmdb/get_cpu_info/?a_id='+a_id+'&a_key='+a_key+'&id='+id+'&region='+region+'&index='+index+'&start_time='+s_time+'&end_time='+e_time
            var iops_read = '/cmdb2//v1/cmdb/get_iops_read/'
            var iops_write = '/cmdb2//v1/cmdb/get_iops_write/'
            var int_in = '/cmdb2//v1/cmdb/get_int_in/'
            var int_out = '/cmdb2//v1/cmdb/get_int_out/'
            var pps_in = '/cmdb2//v1/cmdb/get_pps_in/'
            var pps_out = '/cmdb2//v1/cmdb/get_pps_out/'
            var memory = '/cmdb2//v1/cmdb/get_memory/'
            var sys_disk = '/cmdb2//v1/cmdb/get_sys_disk/'
            var data_disk = '/cmdb2//v1/cmdb/get_data_disk/'
            var disk = '/cmdb2//v1/cmdb/get_disk/'
            var uid = '/cmdb2//v1/cmdb/get_uid/'
            var disk_res = axios.request({
              url: disk,
              method: 'get',
              params: {
                a_id,a_key,id,region,index
              }
            });
            disk_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['disk'] = info['disk']
            })
            var result = axios.request({
              url: url,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            result.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['cpuavg'] = info['CPUAVG']
              list[dex]['cpumax'] = info['CPUMAX']
            })
            var iops_read_res = axios.request({
              url: iops_read,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            iops_read_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['iopsavgr'] = info['IOPSAVGR']
              list[dex]['iopsmaxr'] = info['IOPSMAXR']
            })
            
            var iops_write_res = axios.request({
              url: iops_write,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            iops_write_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['iopsavgw'] = info['IOPSAVGW']
              list[dex]['iopsmaxw'] = info['IOPSMAXW']
            })
            var int_in_res = axios.request({
              url: int_in,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            int_in_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['intinavg'] = info['INTINAVG']
              list[dex]['intinmax'] = info['INTINMAX']
            })
            var int_out_res = axios.request({
              url: int_out,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            int_out_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['intoutavg'] = info['INTOUTAVG']
              list[dex]['intoutmax'] = info['INTOUTMAX']
            })
            var pps_in_res = axios.request({
              url: pps_in,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            pps_in_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['ppsinavg'] = info['PPSINAVG']
              list[dex]['ppsinmax'] = info['PPSINMAX']
            })
            var pps_out_res = axios.request({
              url: pps_out,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            pps_out_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['ppsoutavg'] = info['PPSOUTAVG']
              list[dex]['ppsoutmax'] = info['PPSOUTMAX']
            })
            var memory_res = axios.request({
              url: memory,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            memory_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['memoryavg'] = info['MEMORYAVG']
              list[dex]['memorymax'] = info['MEMORYMAX']
            })
            var sys_disk_res = axios.request({
              url: sys_disk,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            sys_disk_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['sysdiskavg'] = info['SYSDISKAVG']
              list[dex]['sysdiskmax'] = info['SYSDISKMAX']
            })
            var data_disk_res = axios.request({
              url: data_disk,
              method: 'get',
              params: {
                a_id,a_key,id,region,index,start_time,end_time
              }
            });
            data_disk_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['datadiskavg'] = info['DATADISKAVG']
              list[dex]['datadiskmax'] = info['DATADISKMAX']
            })
            var uid_res = axios.request({
              url: uid,
              method: 'get',
              params: {
                a_id,a_key,id,region,index
              }
            });
            uid_res.then(res => {
              var info = res.data.data
              var dex = Number(res.data.index)
              list[dex]['uid'] = info['uid']
            })
          }
          this.tableData = list
          this.loading=false
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },
    // 获取TagTree
    getTagTree(key) {
      getTagtree(key).then(res => {
        if (res.data.code === 0) {
          this.tagTreeData = res.data.data;
        } else {
          this.$Message.error(`${res.data.msg}`);
        }
      });
    },

    handleSearch() {
      var tag = this.selectTag
      var start_time = this.dateValue[0]
      var end_time = this.dateValue[1]
      this.loading=true
      this.getAlyList(tag,start_time,end_time);
    },
    // 点击节点
    handlerTreeChange(obj) {
      if (obj.length !== 0) {
        const data = obj[0];
        this.pageNum = 1;
        if (data.title === "root") {
          this.selectTag = "";
          this.loading=true
          this.getAlyList();
        } else if (data.tag_name) {
          this.selectTwo = data.node;
          this.selectTag = data.tag_name;
          this.loading=true
          this.getAlyList(data.tag_name);
        } else if (data.title === "root" && !data.node) {
          this.selectTag = "";
          this.selectTwo = data.title;
          this.loading=true
          this.getAlyList();
        }
      }
    },
  },
  computed: {
    ...mapState({
      rules: state => state.user.rules
    })
  },
  mounted() {
    this.getAlyList("",start_day,end_day);
    this.getTagTree();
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
