import axios from '@/libs/api.request'

export const login = (data) => {
    return axios.request({
        url: '/accounts/login/',
        data,
        method: 'post'
    })
}

export const logout = (token) => {
    return axios.request({
        url: 'logout',
        method: 'post'
    })
}

export const authorization = () => {
    return axios.request({
        url: '/accounts/authorization/',
        method: 'get'
    })
}

export const password = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/password/',
        method: 'patch',
        data
    })
}

export const register = (data) => {
    return axios.request({
        url: '/accounts/register/',
        method: 'post',
        data
    })
}

export const getuserlist = (page, limit, key, value) => {
    return axios.request({
        url: '/mg/v2/accounts/user/',
        method: 'get',
        params: {
            page,
            limit,
            key,
            value
        }
    })
}

export const getUsertree = () => {
    return axios.request({
        url: '/mg/v2/accounts/user/tree/',
        method: 'get'
    })
}

export const newuser = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/user/',
        method: 'post',
        data
    })
}

export const deluser = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/user/',
        method: 'delete',
        data
    })
}

export const updateuser = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/user/',
        method: 'put',
        data
    })
}

export const patchuser = (data) => {
        return axios.request({
            url: '/mg/v2/accounts/user/',
            method: 'patch',
            data
        })
    }
    // reset
export const resetMFA = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/reset_mfa/',
        method: 'put',
        data
    })
}

export const resetPassword = (data) => {
        return axios.request({
            url: '/mg/v2/accounts/reset_pw/',
            method: 'put',
            data
        })
    }
    // token
export const getToken = (data) => {
        return axios.request({
            url: '/mg/v2/accounts/token/',
            method: 'put',
            data
        })
    }
    // role
export const getrolelist = (page, limit, key, value) => {
    return axios.request({
        url: '/mg/v2/accounts/role/',
        method: 'get',
        params: {
            page,
            limit,
            key,
            value
        }
    })
}

export const operationRole = (data, meth) => {
    return axios.request({
        url: '/mg/v2/accounts/role/',
        method: meth,
        data
    })
}

export const getUserByRole = (roleId) => {
    return axios.request({
        url: '/mg/v2/accounts/role_user/',
        method: 'get',
        params: {
            role_id: roleId
        }
    })
}

export const operationRoleUser = (data, meth) => {
    return axios.request({
        url: '/mg/v2/accounts/role_user/',
        method: meth,
        data
    })
}

// 获取用户后端权限列表
export const getFuncslist = (page, limit, key, value) => {
    return axios.request({
        url: '/mg/v2/accounts/func/',
        method: 'get',
        params: {
            page,
            limit,
            key,
            value
        }
    })
}

export const getFuncsByRole = (roleId) => {
    return axios.request({
        url: '/mg/v2/accounts/role_func/',
        method: 'get',
        params: {
            role_id: roleId
        }
    })
}

export const operationFunc = (data, meth) => {
    return axios.request({
        url: '/mg/v2/accounts/func/',
        method: meth,
        data
    })
}

export const operationRoleFunc = (data, meth) => {
        return axios.request({
            url: '/mg/v2/accounts/role_func/',
            method: meth,
            data
        })
    }
    // 获取用户前端菜单
export const getMenuslist = (key, value) => {
    return axios.request({
        url: '/mg/v2/accounts/menus/',
        method: 'get',
        params: {
            key,
            value
        }
    })
}

export const getMenusByRole = (roleId) => {
    return axios.request({
        url: '/mg/v2/accounts/role_menu/',
        method: 'get',
        params: {
            role_id: roleId
        }
    })
}

export const operationMenu = (data, meth) => {
    return axios.request({
        url: '/mg/v2/accounts/menus/',
        method: meth,
        data
    })
}

export const operationRoleMenu = (data, meth) => {
        return axios.request({
            url: '/mg/v2/accounts/role_menu/',
            method: meth,
            data
        })
    }
    // 组件
export const getComponentslist = (key, value) => {
    return axios.request({
        url: '/mg/v2/accounts/components/',
        method: 'get',
        params: {
            key,
            value
        }
    })
}

export const getComponentByRole = (roleId) => {
    return axios.request({
        url: '/mg/v2/accounts/role_comp/',
        method: 'get',
        params: {
            role_id: roleId
        }
    })
}

export const operationComponent = (data, meth) => {
    return axios.request({
        url: '/mg/v2/accounts/components/',
        method: meth,
        data
    })
}

export const operationRoleComponent = (data, meth) => {
    return axios.request({
        url: '/mg/v2/accounts/role_comp/',
        method: meth,
        data
    })
}

export const showMenu = (data, meth) => {
    return axios.request({
        url: '/mg/v2/accounts/show_menu/',
        method: meth,
        data
    })
}

export const getMenusListFather = () => {
    return axios.request({
        url: '/mg/v2/accounts/get_menus_list_father/',
        method: 'get',
    })
}

export const getMenuInfo = (id) => {
    return axios.request({
        url: '/mg/v2/accounts/get_menu_info/',
        method: 'get',
        params:{
            id
        }
    })
}

export const getModule = () => {
    return axios.request({
        url: '/mg/v2/accounts/get_module/',
        method: 'get',
    })
}

export const getFuncListFather = () => {
    return axios.request({
        url: '/mg/v2/accounts/get_func/',
        method: 'get',
    })
}

export const giveMenuFunc = (menu_id) => {
    return axios.request({
        url: '/mg/v2/accounts/give_menu_func/',
        method: 'get',
        params:{
            menu_id
        }
    })
}
// 获取非主管理角色组
export const getMem = () => {
    return axios.request({
        url: '/mg/v2/accounts/get_mem/',
        method: 'get',
    })
}
// 授权角色组功能
export const MemFunc = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/change_mem/',
        method: 'post',
        data
    })
}
// 添加成员
export const createMember = (data) => {
    return axios.request({
        url: '/mg/v2/accounts/create_member/',
        method: 'post',
        data
    })
}
// 判断是否需要分配默认权限
export const haveTeam = () => {
    return axios.request({
        url: '/mg/v2/accounts/have_team/',
        method: 'get',
    })
}
// 权限分配
export const giveRole = () => {
    return axios.request({
        url: '/mg/v2/accounts/give_role/',
        method: 'get',
    })
}
// 创建默认角色组
export const createRole = () => {
    return axios.request({
        url: '/mg/v2/accounts/create_role/',
        method: 'get',
    })
}
// 角色组授权
export const createUserRole = () => {
    return axios.request({
        url: '/mg/v2/accounts/create_user_role/',
        method: 'get',
    })
}
// 角色组菜单授权
export const createMenuRole = () => {
    return axios.request({
        url: '/mg/v2/accounts/create_menu_role/',
        method: 'get',
    })
}
// 角色组组件授权
export const createCompRole = () => {
    return axios.request({
        url: '/mg/v2/accounts/create_comp_role/',
        method: 'get',
    })
}