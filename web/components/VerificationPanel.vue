<script setup lang="ts">
const props = defineProps<{
  chapterId: string | null
  verifyUrl: string
  errataUrl: string
}>()

const entry = computed(() => useVerification(props.chapterId))
const status = computed(() => entry.value?.status ?? 'unverified')

const open = ref(false)
</script>

<template>
  <aside class="card p-4 sm:p-5" aria-label="Verification status">
    <div class="flex flex-wrap items-center gap-3">
      <span class="text-xs font-semibold uppercase tracking-wider text-ink-400">Verification</span>
      <StatusBadge :status="status" />
      <span v-if="entry?.law_as_at" class="text-xs text-gray-500">Law as at {{ entry.law_as_at }}</span>
      <span v-if="entry?.verified_by?.length" class="text-xs text-gray-500">
        &middot; checked by {{ entry.verified_by.length }} reviewer{{ entry.verified_by.length > 1 ? 's' : '' }}
      </span>

      <div class="flex flex-wrap items-center gap-2 sm:ml-auto">
        <a :href="verifyUrl" target="_blank" rel="noopener" class="btn-primary">
          Verify this chapter
        </a>
        <a :href="errataUrl" target="_blank" rel="noopener" class="btn-outline">
          Report an error
        </a>
      </div>
    </div>

    <p class="mt-3 text-sm text-gray-600">
      {{ CHAPTER_STATUS[status]?.description }}
      <template v-if="status !== 'verified'">
        If you work in this area, you can help.
        <NuxtLink to="/contribute" class="text-ink underline decoration-gold underline-offset-2 hover:text-gold-600">How verification works</NuxtLink>.
      </template>
    </p>

    <div v-if="entry && (entry.sources.length || entry.claims_to_check.length || entry.verified_by.length)" class="mt-3">
      <button
        type="button"
        class="text-sm font-medium text-ink hover:text-gold-600"
        :aria-expanded="open"
        @click="open = !open"
      >
        {{ open ? 'Hide' : 'Show' }} sources and claims to check
        ({{ entry.sources.length }} source{{ entry.sources.length === 1 ? '' : 's' }}, {{ entry.claims_to_check.length }} claim{{ entry.claims_to_check.length === 1 ? '' : 's' }})
      </button>

      <div v-if="open" class="mt-3 grid gap-5 text-sm md:grid-cols-2">
        <div v-if="entry.sources.length">
          <h3 class="font-serif text-lg mb-2">Primary sources</h3>
          <ul class="space-y-2">
            <li v-for="source in entry.sources" :key="source.id ?? source.title">
              <a v-if="source.url" :href="source.url" target="_blank" rel="noopener" class="text-ink underline decoration-gold/60 underline-offset-2 hover:text-gold-600">{{ source.title }}</a>
              <span v-else>{{ source.title }}</span>
              <span v-if="source.version" class="block text-xs text-gray-500">{{ source.version }}</span>
            </li>
          </ul>
        </div>
        <div v-if="entry.claims_to_check.length">
          <h3 class="font-serif text-lg mb-2">Claims to check</h3>
          <ol class="list-decimal space-y-1 pl-5 text-gray-700">
            <li v-for="claim in entry.claims_to_check" :key="claim">{{ claim }}</li>
          </ol>
        </div>
        <div v-if="entry.verified_by.length" class="md:col-span-2">
          <h3 class="font-serif text-lg mb-2">Checked by</h3>
          <ul class="space-y-1 text-gray-700">
            <li v-for="(v, i) in entry.verified_by" :key="i">
              {{ v.credit_as || v.name || v.github || 'Anonymous reviewer' }}<span v-if="v.role">, {{ v.role }}</span><span v-if="v.date"> ({{ v.date }})</span>
            </li>
          </ul>
        </div>
        <p class="md:col-span-2 text-xs text-gray-500">
          Ledger: <a :href="repoFileUrl(entry.file)" target="_blank" rel="noopener" class="underline">{{ entry.file }}</a>
          <template v-if="entry.open_issues.length">
            &middot; open issues:
            <a
              v-for="n in entry.open_issues"
              :key="n"
              :href="`${REPO_URL}/issues/${n}`"
              target="_blank"
              rel="noopener"
              class="underline mr-1"
            >#{{ n }}</a>
          </template>
        </p>
      </div>
    </div>
  </aside>
</template>
