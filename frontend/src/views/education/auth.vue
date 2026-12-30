<template>
  <div class="edu-auth-page">

    <el-card class="auth-card" shadow="never">
      <div class="auth-header">
        <h1>Pad 端登录</h1>
        <p>请选择身份后登录或注册，进入老师/学生工作台</p>
      </div>

      <el-radio-group v-model="roleType" class="role-switch" size="large">
        <el-radio-button label="teacher">老师端</el-radio-button>
        <el-radio-button label="student">学生端</el-radio-button>
      </el-radio-group>

      <el-tabs v-model="activeTab" stretch>
        <el-tab-pane label="登录" name="login">
          <el-form ref="loginRef" :model="loginForm" :rules="loginRules" label-position="top">
            <div style="margin-bottom: 12px; padding: 9px 11px; border-radius: 8px; background: var(--pad-primary-soft); color: var(--pad-text-main); font-size: 12px; line-height: 1.65;">
              面试演示账号：老师 <strong>t_g1c1 / 123456</strong>，学生 <strong>s_g1c1 / 123456</strong>（年级选 1、班级选 1）
              <div style="margin-top: 6px; display: flex; gap: 8px; flex-wrap: wrap;">
                <el-button size="small" @click="fillDemo('teacher')">填入老师演示账号</el-button>
                <el-button size="small" @click="fillDemo('student')">填入学生演示账号</el-button>
              </div>
            </div>
            <el-form-item label="账号" prop="username">
              <el-input v-model="loginForm.username" placeholder="请输入账号" clearable />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                show-password
                placeholder="请输入密码"
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            <el-row :gutter="12">
              <el-col :span="12">
                <el-form-item label="年级" prop="gradeNo">
                  <el-select v-model="loginForm.gradeNo" placeholder="请选择年级">
                    <el-option v-for="g in gradeOptions" :key="g" :label="`${g}年级`" :value="g" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="班级" prop="classNo">
                  <el-select v-model="loginForm.classNo" placeholder="请选择班级">
                    <el-option v-for="c in classOptions" :key="c" :label="`${c}班`" :value="c" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>
            <el-form-item>
              <el-button class="submit-btn" type="primary" :loading="loading" @click="handleLogin">登录</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="注册" name="register">
          <el-alert
            v-if="roleType === 'teacher'"
            type="warning"
            show-icon
            :closable="false"
            title="老师端注册后会自动绑定 teacher 角色。"
            class="role-tip"
          />
          <el-form ref="registerRef" :model="registerForm" :rules="registerRules" label-position="top">
            <el-form-item label="账号" prop="username">
              <el-input v-model="registerForm.username" placeholder="请输入账号" clearable />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input
                v-model="registerForm.password"
                type="password"
                show-password
                placeholder="请输入密码"
              />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input
                v-model="registerForm.confirmPassword"
                type="password"
                show-password
                placeholder="请再次输入密码"
                @keyup.enter="handleRegister"
              />
            </el-form-item>
            <el-row :gutter="12">
              <el-col :span="12">
                <el-form-item label="年级" prop="gradeNo">
                  <el-select v-model="registerForm.gradeNo" placeholder="请选择年级">
                    <el-option v-for="g in gradeOptions" :key="g" :label="`${g}年级`" :value="g" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="班级" prop="classNo">
                  <el-select v-model="registerForm.classNo" placeholder="请选择班级">
                    <el-option v-for="c in classOptions" :key="c" :label="`${c}班`" :value="c" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>
            <el-form-item>
              <el-button class="submit-btn" type="success" :loading="loading" @click="handleRegister">注册</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>

      <div class="extra-actions">
        <el-button link @click="goManagerLogin">返回管理端登录</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ElMessage, ElMessageBox } from 'element-plus'
import { loginEducationUser, registerEducationUser } from '@/api/education/auth'
import { getToken, setToken } from '@/utils/auth'
import useUserStore from '@/store/modules/user'

const userStore = useUserStore()
const route = useRoute()
const router = useRouter()

const activeTab = ref('login')
const roleType = ref('teacher')
const loading = ref(false)
const redirect = ref('/education/pad')

const loginRef = ref()
const registerRef = ref()

const loginForm = reactive({
  username: 't_g1c1',
  password: '123456',
  gradeNo: 1,
  classNo: 1
})

function fillDemo(type) {
  activeTab.value = 'login'
  roleType.value = type
  loginForm.gradeNo = 1
  loginForm.classNo = 1
  if (type === 'teacher') {
    loginForm.username = 't_g1c1'
    loginForm.password = '123456'
  } else {
    loginForm.username = 's_g1c1'
    loginForm.password = '123456'
  }
}

const registerForm = reactive({
  username: '',
  password: '',
  confirmPassword: '',
  roleKey: 'student',
  gradeNo: 1,
  classNo: 1
})
const gradeOptions = [1, 2, 3, 4, 5]
const classOptions = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

const validateConfirmPassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请再次输入密码'))
    return
  }
  if (registerForm.password !== value) {
    callback(new Error('两次密码不一致'))
    return
  }
  callback()
}

const loginRules = {
  username: [{ required: true, trigger: 'blur', message: '请输入账号' }],
  password: [{ required: true, trigger: 'blur', message: '请输入密码' }],
  gradeNo: [{ required: true, trigger: 'change', message: '请选择年级' }],
  classNo: [{ required: true, trigger: 'change', message: '请选择班级' }]
}

const registerRules = {
  username: [
    { required: true, trigger: 'blur', message: '请输入账号' },
    { min: 2, max: 20, trigger: 'blur', message: '账号长度需在 2-20 位之间' }
  ],
  password: [
    { required: true, trigger: 'blur', message: '请输入密码' },
    { min: 5, max: 20, trigger: 'blur', message: '密码长度需在 5-20 位之间' }
  ],
  confirmPassword: [{ validator: validateConfirmPassword, trigger: 'blur' }]
  ,
  gradeNo: [{ required: true, trigger: 'change', message: '请选择年级' }],
  classNo: [{ required: true, trigger: 'change', message: '请选择班级' }]
}

watch(
  () => route.query,
  (query) => {
    if (query && query.redirect) {
      redirect.value = String(query.redirect)
    }
    if (query && query.tab) {
      const tab = String(query.tab)
      activeTab.value = tab === 'register' ? 'register' : 'login'
    }
  },
  { immediate: true }
)

function normalizeRoles(roles = []) {
  return roles.map(role => String(role || '').toLowerCase())
}

function hasRoleByType(roles = []) {
  const roleKeys = normalizeRoles(roles)
  if (roleType.value === 'teacher') {
    return roleKeys.includes('teacher')
  }
  return roleKeys.includes('student') || roleKeys.includes('role_default')
}

async function handleLogin() {
  if (!loginRef.value) return
  const valid = await loginRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    if (getToken()) {
      await userStore.logOut()
    }

    const res = await loginEducationUser({
      username: loginForm.username,
      password: loginForm.password,
      gradeNo: loginForm.gradeNo,
      classNo: loginForm.classNo
    })
    setToken(res.token)
    userStore.token = res.token
    const info = await userStore.getInfo()

    if (!hasRoleByType(info.roles || [])) {
      await userStore.logOut()
      ElMessage.error(`当前账号不是${roleType.value === 'teacher' ? '老师' : '学生'}角色，请更换账号`)
      return
    }

    ElMessage.success('登录成功')
    const to = redirect.value && redirect.value.startsWith('/education') ? redirect.value : '/education/pad'
    router.push(to)
  } catch (error) {
    // 错误提示由全局 request 拦截器处理
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  if (!registerRef.value) return
  const valid = await registerRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await registerEducationUser({
      username: registerForm.username,
      password: registerForm.password,
      roleKey: roleType.value,
      gradeNo: registerForm.gradeNo,
      classNo: registerForm.classNo
    })

    await ElMessageBox.alert(
      `${roleType.value === 'teacher' ? '老师' : '学生'}账号注册成功，请登录后进入 Pad 端。`,
      '注册成功',
      { type: 'success' }
    )

    activeTab.value = 'login'
    loginForm.username = registerForm.username
    loginForm.password = ''
    registerForm.password = ''
    registerForm.confirmPassword = ''
  } catch (error) {
    // 错误提示由全局 request 拦截器处理
  } finally {
    loading.value = false
  }
}

function goManagerLogin() {
  router.push('/login')
}
</script>

<style scoped lang="scss">
.edu-auth-page {
  min-height: 100vh;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--pad-bg);
  overflow: hidden;
}

.auth-card {
  width: 500px;
  max-width: calc(100vw - 32px);
  border-radius: 16px;
  border: 1px solid var(--pad-card-border);
  position: relative;
  z-index: 2;
}

.auth-header {
  margin-bottom: 16px;

  h1 {
    margin: 0;
    font-size: 28px;
    color: var(--pad-title);
  }

  p {
    margin: 8px 0 0;
    color: var(--pad-text-sub);
  }
}

.role-switch {
  margin-bottom: 18px;
}

.role-tip {
  margin-bottom: 12px;
}

.submit-btn {
  width: 100%;
}

.extra-actions {
  margin-top: 6px;
  text-align: center;
}

@media (max-width: 640px) {
  .auth-card {
    width: calc(100vw - 20px);
    border-radius: 12px;
  }

  .auth-header h1 {
    font-size: 24px;
  }

}
</style>
