import axios from '@/libs/api.request'
import config from '@/config'


// 获取Tag，Home仪表盘拼图展示
export const getTagList = () => {
  return axios.request({
    url: '/cmdb2/v1/cmdb/tag/',
    method: 'get',
  })
}

// 任务订单
export const getTaskOrderlist = () => {
  return axios.request({
    url: '/task/v2/task/list/',
    method: 'get'
  })
}


// 历史任务订单状态+数量
export const getTaskStatementlist = () => {
  return axios.request({
    url: '/task/v2/task/statement/',
    method: 'get'
  })
}

// 获取用户登录信息
export const getLoginInfo = () => {
  return axios.request({
    url: '/mg/v2/accounts/login_info/',
    method: 'get'
  })
}
// 修改昵称
export const updateNickname = (data) => {
  return axios.request({
    url: '/mg/v2/accounts/update_nickname/',
    method: 'post',
    data
  })
}
// 验证密码
export const verificationPwd = (data) => {
  return axios.request({
    url: '/mg/v2/accounts/verification_pwd/',
    method: 'post',
    data
  })
}
// 获取用户信息
export const getUserInfo = () => {
  return axios.request({
    url: '/mg/v2/accounts/user_info/',
    method: 'get'
  })
}
// 发送验证码
export const sendEmail = (email) => {
  return axios.request({
    url: '/mg/v2/accounts/send_email/',
    method: 'get',
    params:{
      email
    }
  })
}
//获取当月花费
export const getCost = () => {
  return axios.request({
    url: '/cmdb2/v1/cmdb/get_cost/',
    method: 'get',
  });
};
//获取公有云比例
export const getCloud = () => {
  return axios.request({
    url: '/cmdb2/v1/cmdb/get_cloud/',
    method: 'get',
  });
};
//获取公有云分布
export const getCloudDis = () => {
  return axios.request({
    url: '/cmdb2/v1/cmdb/get_cloud_dis/',
    method: 'get',
  });
};
//创建团队
export const createTeam = (name) => {
  return axios.request({
    url: '/mg/v2/accounts/create_team/',
    method: 'get',
    params:{
      name
    }
  });
};
//我的团队列表
export const getTeamList = () => {
  return axios.request({
    url: '/mg/v2/accounts/get_team_list/',
    method: 'get',
  });
};
//当前所在的团队信息
export const getTeam = () => {
  return axios.request({
    url: '/mg/v2/accounts/get_team/',
    method: 'get',
  });
};
//当前所在的团队成员信息
export const getTeamMember = () => {
  return axios.request({
    url: '/mg/v2/accounts/get_team_member/',
    method: 'get',
  });
};
//查看当前团队的角色组
export const getTeamRole = () => {
  return axios.request({
    url: '/mg/v2/accounts/get_team_role/',
    method: 'get',
  });
};
//选定的角色组中成员信息
export const getRoleUser = (id) => {
  return axios.request({
    url: '/mg/v2/accounts/get_role_user/',
    method: 'get',
    params:{
      id
    }
  });
};
//选定的角色组中成员信息
export const getRoleAdmin = (id) => {
  return axios.request({
    url: '/mg/v2/accounts/get_role_admin/',
    method: 'get',
    params:{
      id
    }
  });
};
//获取团队角色组的菜单信息
export const getMenus = () => {
  return axios.request({
    url: '/mg/v2/accounts/get_menu/',
    method: 'get',
  });
};
//菜单授权
export const giveMenu = (id) => {
  return axios.request({
    url: '/mg/v2/accounts/give_menu/',
    method: 'get',
    params:{
      id
    }
  });
};
// 菜单授权角色
export const operationMenuRole = (data, meth) => {
    return axios.request({
        url: '/mg/v2/accounts/menu_role/',
        method: meth,
        data
    })
}
// 保存邮箱
export const saveEmail = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/save_email/',
        method: 'post',
        data
    })
}
// 保存手机号码
export const savePhone = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/save_phone/',
        method: 'post',
        data
    })
}
// 
export const monitor = () => {
    return axios.request({
        url: '/mg/v2/accounts/monitor/',
        method: 'get',
    })
}
// 重置auth——key
export const reToken = () => {
    return axios.request({
        url: '/mg/v2/accounts/reToken/',
        method: 'get',
    })
}