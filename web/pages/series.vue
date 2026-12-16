<script setup lang="ts">
import series from '~/data/series.json'

interface Volume {
  id: string
  title: string
  jurisdiction: string
  status: string
  jurisdiction_editor?: string | null
  proposal?: string
  books?: { id: string, slug: string, prefix: string, title: string, latex: string, chapters: number }[]
}

const volumes = series.volumes as Volume[]
const active = volumes.filter(v => v.books?.length)
const proposed = volumes.filter(v => !v.books?.length)

const proposalUrl = (v: Volume) => issueFormUrl('jurisdiction-proposal', { title: `[Volume] ${v.title}`, jurisdiction: v.jurisdiction })
const editorUrl = (v: Volume) => issueFormUrl('jurisdiction-editor', { title: `[Jurisdiction editor] ${v.title}`, jurisdiction: v.jurisdiction })
const newProposalUrl = issueFormUrl('jurisdiction-proposal')

useHead({ title: 'The series | Governed by Design' })
</script>

<template>
  <div>
    <section class="bg-ink text-white py-14">
      <div class="container-page">
        <p class="eyebrow text-gold-300 mb-3">{{ series.publisher }}</p>
        <h1 class="text-4xl md:text-5xl font-semibold text-white mb-4">The series</h1>
        <p class="text-ink-100 max-w-2xl">
          {{ series.series }} is published in volumes, one per jurisdiction. Each volume adapts the same
          governance, architecture and implementation material to local law and supervisory guidance,
          and is written and checked by people who work under that regime.
        </p>
      </div>
    </section>

    <section class="py-12">
      <div class="container-page space-y-6">
        <article v-for="v in active" :key="v.id" class="card p-6 md:p-8">
          <div class="flex flex-wrap items-center gap-3 mb-2">
            <h2 class="text-3xl">{{ v.title }}</h2>
            <StatusBadge :status="v.status" kind="volume" />
          </div>
          <p class="text-gray-600 mb-1">{{ v.jurisdiction }} &middot; {{ VOLUME_STATUS[v.status]?.description }}</p>
          <p class="text-sm text-gray-500 mb-6">
            Jurisdiction editor:
            <a v-if="v.jurisdiction_editor" :href="`https://github.com/${v.jurisdiction_editor}`" class="underline">{{ v.jurisdiction_editor }}</a>
            <template v-else>
              vacant. <a :href="editorUrl(v)" target="_blank" rel="noopener" class="text-ink underline decoration-gold">Volunteer</a>
            </template>
          </p>
          <div class="grid gap-4 md:grid-cols-3">
            <NuxtLink
              v-for="b in v.books"
              :key="b.id"
              :to="`/${b.id}`"
              class="block rounded-md border border-ink-100 bg-paper p-4 hover:border-gold transition-colors"
            >
              <span class="font-sans font-semibold tracking-wider text-lg text-gold-600">{{ b.prefix }}</span>
              <h3 class="font-sans font-semibold text-ink-900">{{ b.title }}</h3>
              <p class="text-sm text-gray-500">{{ b.chapters }} chapters</p>
            </NuxtLink>
          </div>
        </article>
      </div>
    </section>

    <section class="pb-16">
      <div class="container-page">
        <div class="flex flex-wrap items-end justify-between gap-4 mb-6">
          <div>
            <h2 class="text-3xl mb-2">Proposed volumes</h2>
            <p class="text-gray-600 max-w-2xl">
              These volumes will be written once a jurisdiction editor and a few practitioners take them on.
              A proposal sets out the regulators, the primary sources and the chapters that need local treatment.
            </p>
          </div>
          <a :href="newProposalUrl" target="_blank" rel="noopener" class="btn-outline">Propose another jurisdiction</a>
        </div>

        <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <article v-for="v in proposed" :key="v.id" class="card p-5 flex flex-col">
            <div class="flex items-start justify-between gap-3 mb-2">
              <h3 class="text-2xl">{{ v.title }}</h3>
              <StatusBadge :status="v.status" kind="volume" />
            </div>
            <p class="text-sm text-gray-600 mb-4">{{ v.jurisdiction }}</p>
            <p class="text-sm text-gray-500 mb-5">
              Jurisdiction editor: {{ v.jurisdiction_editor ?? 'vacant' }}
              <template v-if="v.proposal">
                &middot; <a :href="repoFileUrl(v.proposal)" target="_blank" rel="noopener" class="underline">proposal</a>
              </template>
            </p>
            <a :href="proposalUrl(v)" target="_blank" rel="noopener" class="btn-primary mt-auto self-start">Help write this volume</a>
          </article>
        </div>
      </div>
    </section>
  </div>
</template>
