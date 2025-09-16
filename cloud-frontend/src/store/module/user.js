import { login, authorization, password, register} from '@/api/user'
import { setToken, getToken,setNickname,setTeamlist,setTeaminfo,setAvator,getAvator,getNickname,getTeamlist,getTeaminfo } from '@/libs/util'

export default {
    state: {
        userName: '',
        roleName: '',
        nickName: getNickname(),
        userId: '',
        teamId: '',
        teamList: getTeamlist(),
        teamInfo: getTeaminfo(),
        avatorImgPath: getAvator(),
        token: getToken(),
        access: '',
        rules: {},
        hasGetInfo: false
    },
    mutations: {
        setAvator(state, avator) {
            state.avatorImgPath = avator
            setAvator(avator)
        },
        setUserId(state, id) {
            state.userId = id
        },
        setUserName(state, name) {
            state.userName = name
        },
        setNickName(state, nickname) {
            state.nickName = nickname
            setNickname(nickname)
        },
        setRoleName(state, name) {
            state.roleName = name
        },
        setTeam(state, id) {
            state.teamId = id
        },
        setTeamList(state, teamList) {
            state.teamList = JSON.stringify(teamList)
            setTeamlist(teamList)
        },
        setTeamInfo(state, teamInfo) {
            state.teamInfo = JSON.stringify(teamInfo)
            setTeaminfo(teamInfo)
        },
        setAccess(state, access) {
            state.access = access
        },
        setToken(state, token) {
            state.token = token
            setToken(token)
        },
        setHasGetInfo(state, status) {
            state.hasGetInfo = status
        },
        SET_RULES(state, rules) {
            state.rules = rules
        }
    },
    actions: {
        handleLogin({ commit }, { username, password, dynamic }) {
            username = username.trim()
            password = password.trim()
            return new Promise((resolve, reject) => {
                login({ username, password, dynamic }).then(res => {
                    const data = res.data
                    if (data.code === 0) {
                        let ava = data.nickname.substr(0, 1)
                        commit('setToken', data.auth_key)
                        commit('setUserName', data.username)
                        commit('setTeam', data.teams)
                        commit('setTeamList', data.teamList)
                        commit('setTeamInfo', data.teamInfo)
                        commit('setNickName', data.nickname)
                        commit('setRoleName', data.roleName)
                        commit('setAvator', ava)
                    }
                    resolve(data)
                }).catch(err => {
                    reject(err)
                })
            })
        },
        // 退出登录
        handleLogOut({ state, commit }) {
            return new Promise((resolve, reject) => {

                // logout(state.token).then(() => {
                //   commit('setToken', '')
                //   commit('setAccess', [])
                //   resolve()
                // }).catch(err => {
                //   reject(err)
                // })
                // 如果你的退出登录无需请求接口，则可以直接使用下面三行代码而无需使用logout调用接口
                commit('setToken', '')
                commit('setAccess', [])
                resolve()
            })
        },
        authorization({ commit }, token) {
            return new Promise((resolve, reject) => {
                authorization().then(res => {
                    if (parseInt(res.status) === 401) {
                        commit('setToken', '')
                        commit('setAccess', [])
                        reject(new Error('token error'))
                    } else {
                        resolve(res.data.data.rules.page)
                        commit('SET_RULES', res.data.data.rules.component)
                    }
                }).catch(error => {
                    reject(error)
                })
            })
        },
        handlePassword({ commit }, data) {
            return new Promise((resolve, reject) => {
                password(data).then(res => {
                    if (res.data.code === 0) {
                        commit('setToken', '')
                        commit('setAccess', [])
                    }
                    resolve(res.data)
                }).catch(error => {
                    reject(error)
                })
            })
        },
        handleRegister({ commit }, data) {
            return new Promise((resolve, reject) => {
                register(data).then(res => {
                    commit('setToken', '')
                    commit('setAccess', [])
                    resolve(res.data)
                }).catch(error => {
                    reject(error)
                })
            })
        }
    }
}