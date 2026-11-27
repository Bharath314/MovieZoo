<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import Button from 'openvue/button'
import InputText from 'openvue/inputtext'
import Password from 'openvue/password'
import { useAuthStore } from '@/stores/auth'
import { valibotResolver } from '@openvue/forms/resolvers/valibot'
import * as v from 'valibot'
import { Form } from '@openvue/forms'
import type { FormSubmitEvent } from '@openvue/forms'
import { useApi } from '@/api'
import { Message } from 'openvue'
interface Token {
  access_token: string
  token_type: string
}

interface LoginValues {
  username: string
  password: string
}

const router = useRouter()
const route = useRoute()
const error = ref('')
const loading = ref(false)

const resolver = valibotResolver(
  v.pipe(
    v.object({
      username: v.pipe(v.string(), v.nonEmpty('Please enter your email'), v.email('Invalid email')),
      password: v.pipe(v.string(), v.nonEmpty('Please enter your password'))
    })
  )
)

const authStore = useAuthStore();

async function onSubmit({ valid, values }: FormSubmitEvent) {
  if (!valid) return
  error.value = ''
  loading.value = true
  try {
    const { data, error: requestError } = await useApi<Token>(
      '/login/access-token',
      { updateDataOnError: true, },
    ).post(new URLSearchParams({
      username: values.username,
      password: values.password,
    })).json()

    if (requestError.value) {
      console.log("hello")
      const responseData = data.value
      error.value = responseData?.detail ?? requestError.value.message;
      return
    }
    authStore.access_token = data.value.access_token
    authStore.fetchMe()
    await redirect()
  } finally {
    loading.value = false
  }
}



async function redirect() {
  if (route.query.redirect) {
    router.push(route.query.redirect as string)
  } else if (authStore.role === 'user') {
    router.push('/')
  } else {
    router.push('/dashboard')
  }
}
</script>

<template>
  <main class="auth">
    <h1>Login</h1>
    <Form v-slot="$form" :resolver="resolver" @submit="onSubmit" novalidate>
      <label for="username">Email</label>
      <InputText name="username" id="username" placeholder="johndoe@example.com" autocomplete="email" required fluid />
      <Message v-if="$form.username?.invalid" severity="error" size="small" variant="simple">
        {{ $form.username.error.message }}</Message>
      <label for="password">Password (min 8 characters)</label>
      <Password name="password" input-id="password" :feedback="false" toggle-mask required
        :input-props="{ minlength: 8, maxlength: 128, autocomplete: 'new-password' }" fluid />
      <Message v-if="$form.password?.invalid" severity="error" size="small" variant="simple">
        {{ $form.password.error.message }}
      </Message>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <Button type="submit" label="Login" :loading="loading" fluid />
    </Form>
    <p>No account? <RouterLink to="/signup">Sign Up</RouterLink>
    </p>
  </main>
</template>

<style scoped>
.auth {
  max-width: 24rem;
  margin: 2rem auto;
  padding: 0 1rem;
}

.auth :deep(form) {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.error {
  color: var(--p-red-500, red);
}
</style>
