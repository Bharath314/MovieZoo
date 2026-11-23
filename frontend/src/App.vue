<script setup lang="ts">
import { RouterView } from 'vue-router'
import { useAuthStore } from './stores/auth';

const authStore = useAuthStore();
const access_token = localStorage.getItem('access_token')
if (access_token !== null) {
  authStore.access_token = access_token;
  authStore.fetchMe()
}



</script>

<template>
  <RouterView />
</template>
