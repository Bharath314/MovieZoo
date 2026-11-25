<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { Form } from '@openvue/forms'
import type { FormSubmitEvent } from '@openvue/forms'
import { valibotResolver } from '@openvue/forms/resolvers/valibot'
import * as v from 'valibot'
import { Button, InputText, Message, Password } from 'openvue'
import { useApi } from '@/api'

interface UserPublic {
  id: string
  email: string
  full_name: string | null
  is_active: boolean
}

interface SignupValues {
  fullName: string
  email: string
  password: string
  confirmPassword: string
}

function isSignupValues(
  values: Record<string, unknown>,
): values is Record<string, unknown> & SignupValues {
  return (
    typeof values.fullName === 'string' &&
    typeof values.email === 'string' &&
    typeof values.password === 'string' &&
    typeof values.confirmPassword === 'string'
  )
}

const router = useRouter()
const error = ref('')
const loading = ref(false)

const resolver = valibotResolver(
  v.pipe(
    v.object({
      fullName: v.pipe(v.string(), v.maxLength(255)),
      email: v.pipe(v.string(), v.nonEmpty('Please enter your email.'), v.email('Invalid email')),
      password: v.pipe(
        v.string(),
        v.nonEmpty('Please enter a password.'),
        v.minLength(8, 'Password must be at least 8 characters.'),
        v.maxLength(128),
      ),
      confirmPassword: v.pipe(
        v.string(),
        v.nonEmpty('Please confirm your password.'),
        v.minLength(8, 'Password must be at least 8 characters.'),
        v.maxLength(128),
      ),
    }),
    v.forward(
      v.check(
        ({ password, confirmPassword }) => password === confirmPassword,
        'Passwords do not match.',
      ),
      ['confirmPassword'],
    ),
  ),
)

async function onSubmit({ valid, values }: FormSubmitEvent) {
  if (!valid) return
  if (!isSignupValues(values)) {
    error.value = 'Please check the form and try again.'
    return
  }

  error.value = ''
  loading.value = true
  try {
    const { data, error: requestError } = await useApi<UserPublic>(
      '/users/signup',
      { updateDataOnError: true },
    ).post({
      email: values.email,
      password: values.password,
      full_name: values.fullName || null,
    }).json()

    if (requestError.value) {
      const responseData = data.value
      error.value =
        typeof responseData === 'object' &&
          responseData !== null &&
          'detail' in responseData &&
          typeof responseData.detail === 'string'
          ? responseData.detail
          : requestError.value.message
      return
    }

    await router.push('/login')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="auth">
    <h1>Sign Up</h1>
    <Form v-slot="$form" :resolver="resolver" @submit="onSubmit">
      <label for="full_name">Full name</label>
      <InputText name="fullName" id="full_name" placeholder="John Doe" maxlength="255" autocomplete="name" fluid />

      <label for="email">Email</label>
      <InputText name="email" id="email" type="email" placeholder="johndoe@example.com" maxlength="255"
        autocomplete="email" required fluid />
      <Message v-if="$form.email?.invalid" severity="error" size="small" variant="simple">
        {{ $form.email.error.message }}
      </Message>

      <label for="password">Password (min 8 characters)</label>
      <Password name="password" input-id="password" :feedback="false" toggle-mask required
        :input-props="{ minlength: 8, maxlength: 128, autocomplete: 'new-password' }" fluid />
      <Message v-if="$form.password?.invalid" severity="error" size="small" variant="simple">
        {{ $form.password.error.message }}
      </Message>

      <label for="confirm_password">Confirm password</label>
      <Password name="confirmPassword" input-id="confirm_password" :feedback="false" toggle-mask required
        :input-props="{ minlength: 8, maxlength: 128, autocomplete: 'new-password' }" fluid />
      <Message v-if="$form.confirmPassword?.invalid" severity="error" size="small" variant="simple">
        {{ $form.confirmPassword.error.message }}
      </Message>

      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <Button type="submit" label="Sign Up" :loading="loading" fluid />
    </Form>
    <p>
      Already have an account?
      <RouterLink to="/login">Login</RouterLink>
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
